"""Build a physician review package for ONE candidate chapter (offline, $0, deterministic).

The package composes the existing checks. No check logic is re-implemented here:

| stage | function | covers |
|---|---|---|
| quantity reading | `numeric.extract_mentions` (the production normaliser) | every high-risk quantity |
| quantity vs packet | `numeric.check_numeric_preservation` (the production gate's check) | every quantity |
| dose binding | `numeric_strict.check_strict(structural=True)` | dose ownership, value, unit, role, population, route, frequency, regimen order, continuation |
| advisory gate | `strict_gate.evaluate_strict` under the documented `proposed` policy | what the disabled strict gate WOULD do (never enforced here) |
| guidance sentences | `recommendation_coverage.audit_recommendation_coverage` | instruction-like text with no quantity |
| draft integrity | `verification.preflight.run_preflight` | citations, unrepresented claims, attribution |
| source locations | `evidence.passage_links.verify_link` | exact, re-verified source passages |

Every quantity the normaliser reads becomes exactly one finding. A quantity no check evaluated is reported
`not_evaluated`: unread or empty output NEVER becomes support (fail closed). Each finding keeps three separate
statuses:

- `interpretation`: explicit / inherited / derived / ambiguous / not_evaluated;
- `evidence`: supported_for_checked_attributes / conflicting / not_established / not_evaluated, with the attributes
  actually checked;
- `review.disposition`: what the finding needs (no_action, physician_question, evidence_work, engineering_repair,
  physician_review_unchecked).

The workflow status (ready for physician review, requires engineering repair, requires evidence work, accepted for
an exact version, published) belongs to the package, not to a finding. Passing every check is not clinical
correctness.
"""

from __future__ import annotations

import bisect
import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

SCHEMA = "wmos-review-package/v1"

INTERPRETATION = ("explicit", "inherited", "derived", "ambiguous", "not_evaluated")
EVIDENCE = ("supported_for_checked_attributes", "conflicting", "not_established", "not_evaluated")
DISPOSITION = ("no_action", "partially_checked", "physician_question", "evidence_work", "engineering_repair",
               "physician_review_unchecked")
WORKFLOW = ("ready_for_physician_review", "requires_engineering_repair", "requires_evidence_work",
            "accepted_for_exact_version", "published")

#: The documented proposed strict-gate policy (structural-checks 2026-10-10), evaluated as advisory only.
ADVISORY_POLICY = {"indeterminate": "block", "population_unverified": "report", "frequency_equivalence": "same_form",
                   "drug_dictionary": "rxnorm-prescribable-2026-10-05"}

#: Strict reasons whose INTERPRETATION is ambiguous (the text supports more than one reading).
_AMBIGUOUS = {"ambiguous_multiple_candidates", "ambiguous_value_unit_pairing", "regimen_order_unresolved",
              "regimen_step_unresolved", "continuation_attribution_uncertain", "context_drug_unconfirmed"}
#: Strict reasons where part of the statement could not be read at all.
_UNREAD = {"frequency_unrecognized", "unparseable_dose_like", "unrecognized_intervention"}
#: Strict reasons that mean the packet holds no claim for this drug or value (evidence work, not a conflict).
_NO_EVIDENCE = {"no_matching_intervention"}
#: Attribute states that mean "checked and compatible" (numeric_strict.ATTRIBUTE_STATES).
_CHECKED_OK = {"verified", "verified_verbatim", "paired", "single_step", "paired_step"}

#: Negation / exclusion wording near a bound dose (routing only: it never creates support or a conflict; it sends the
#: statement to the physician because polarity is not interpreted). Stage B's legitimate counterexamples are excluded.
_NEGATION = re.compile(r"\b(?:not|never|no|no longer|avoid\w*|without|instead of|contraindicat\w*|do not|"
                       r"\w+n[’']t|must not|should not|cannot|withhold\w*|unless|omit\w*|stop\w*|"
                       r"discontinu\w*|hold)\b", re.I)
_NEGATION_OK = re.compile(r"\b(?:not to exceed|do not exceed|don[’']t exceed|no more than|without delay|"
                          r"must not be delayed|should not be delayed|not exceed)\b", re.I)
#: Packet recommendation states a prose dose may be bound to without being presented as current guidance.
_NON_CURRENT = {"superseded", "against", "conflicting"}

_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")
_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")


class PackageError(Exception):
    """The package could not be built: missing or unreadable input, or an internal consistency failure.
    Reported as a TOOL failure (exit 2), never as a verification outcome."""


@dataclass
class Inputs:
    topic_id: str
    candidate_path: Path
    packet_path: Path
    evidence_dir: Path
    link_files: list[Path] = field(default_factory=list)
    data_root: Path | None = None
    behavior_root: Path | None = None
    #: Operator triage notes keyed by finding id (attribution checks and the like). Shown beside each finding and
    #: NEVER recorded as a physician decision; ids that match no finding are reported, not dropped.
    triage_file: Path | None = None
    #: The canonical verification of THIS candidate+packet and its pair binding. A binding that names other bytes is
    #: a tool error (stale verification), never displayed against this version.
    verification_file: Path | None = None
    binding_file: Path | None = None


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _finding_id(topic: str, kind: str, sentence: str, token: str, occurrence: int) -> str:
    norm = " ".join(sentence.split()).lower()
    h = hashlib.sha256(f"{topic}\x1f{kind}\x1f{norm}\x1f{token}\x1f{occurrence}".encode()).hexdigest()
    prefix = re.sub(r"[^a-z0-9]", "", topic.lower())[:3].upper() or "WMS"
    return f"{prefix}-{h[:8]}"


class _Doc:
    """Positions, lines, headings and sentences of the candidate body."""

    def __init__(self, text: str, body: str):
        from wmed.publication.numeric import sentences_with_spans

        self.text, self.body = text, body
        self.body_offset = len(text) - len(body)
        if text[self.body_offset:] != body:
            raise PackageError("the chapter body is not a suffix of the candidate file")
        self.line_starts = [0] + [i + 1 for i, ch in enumerate(text) if ch == "\n"]
        self.headings: list[tuple[int, str]] = []
        pos = 0
        for line in body.split("\n"):
            m = _HEADING.match(line)
            if m:
                self.headings.append((pos, m.group(2).strip()))
            pos += len(line) + 1
        self.heading_pos = [p for p, _ in self.headings]
        self.sentences = [(s, idx) for s, idx in sentences_with_spans(body) if idx]
        self.tables = self._tables()

    def _tables(self) -> list[tuple[int, int]]:
        spans, pos, lines = [], 0, self.body.split("\n")
        starts = []
        for line in lines:
            starts.append(pos)
            pos += len(line) + 1
        i = 0
        while i < len(lines):
            if i + 1 < len(lines) and "|" in lines[i] and _TABLE_SEP.match(lines[i + 1]):
                j = i + 2
                while j < len(lines) and "|" in lines[j] and lines[j].strip():
                    j += 1
                spans.append((starts[i], starts[j - 1] + len(lines[j - 1])))
                i = j
            else:
                i += 1
        return spans

    def section(self, pos: int) -> str:
        k = bisect.bisect_right(self.heading_pos, pos) - 1
        return self.headings[k][1] if k >= 0 else ""

    def line(self, body_pos: int) -> int:
        return bisect.bisect_right(self.line_starts, body_pos + self.body_offset)

    def in_table(self, pos: int) -> bool:
        return any(a <= pos <= b for a, b in self.tables)

    def sentence_index(self, pos: int) -> int | None:
        for k, (_, idx) in enumerate(self.sentences):
            if idx[0] <= pos <= idx[-1]:
                return k
        return None

    def context(self, pos: int) -> dict:
        k = self.sentence_index(pos)
        if k is None:
            return {"before": "", "after": ""}
        return {"before": self.sentences[k - 1][0] if k > 0 else "",
                "after": self.sentences[k + 1][0] if k + 1 < len(self.sentences) else ""}


def _advisory_policy():
    from wmed.publication.strict_gate import policy_from_mapping
    from wmed.publication.structural_checks import STRUCTURAL_VERSION

    pol = policy_from_mapping({"enabled": True, "decided_by": "review package (advisory, not enforced)",
                               "decided_on": "2026-10-12",
                               "policies": ADVISORY_POLICY | {"structural_checks": STRUCTURAL_VERSION}},
                              source="advisory: documented proposed policy (not the configured gate)")
    if pol.problems:
        raise PackageError(f"advisory policy invalid: {pol.problems}")
    return pol


def _locate_mentions(doc: _Doc, mentions) -> list[tuple[int, int]]:
    """Exact [start, end) body offsets of each mention, matched sentence by sentence in order."""
    out, k, last_off = [], 0, None
    for q in mentions:
        if q.offset is None:
            raise PackageError(f"quantity {q.raw!r} has no offset (mention identity)")
        # A mention at or before the previous one's offset in the SAME sentence text is the next occurrence of an
        # identical sentence (the same line repeated in another section): move past the current one.
        if k < len(doc.sentences) and doc.sentences[k][0] == q.sentence and last_off is not None \
                and q.offset <= last_off:
            k += 1
        while k < len(doc.sentences) and doc.sentences[k][0] != q.sentence:
            k += 1
            last_off = None
        if k >= len(doc.sentences):
            raise PackageError(f"could not locate quantity {q.raw!r} in its sentence (mention identity)")
        s, idx = doc.sentences[k]
        off = q.offset
        sign = getattr(q, "sign", "") or ""
        if sign and off >= len(sign) and s[off - len(sign):].startswith(q.raw):
            off -= len(sign)  # `raw` includes the sign; `offset` points at the number
        end = min(off + len(q.raw), len(idx)) - 1
        out.append((idx[off], idx[end] + 1))
        last_off = q.offset
    return out


def _strict_view(f) -> dict:
    result = f.result.value
    reason = f.reason.value
    est = dict(f.established)
    rules = sorted({r.get("rule", "") for r in f.structural if r.get("rule")})
    rel = [r.get("relationship") for r in f.structural if r.get("relationship")]
    if result == "pass":
        interp = "inherited" if est.get("drug") in ("context", "context_after_multi", "heading") else "explicit"
        if est.get("regimen_step") == "paired_step" or any(r.get("status") == "pass" for r in f.structural):
            interp = "derived"
        supported = [k for k, v in est.items() if k in ("drug", "value_unit", "role") or v in _CHECKED_OK]
        not_est = [f"{k}: {v}" for k, v in est.items() if k not in supported]
        ev = {"status": "supported_for_checked_attributes", "supported_for": supported,
              "not_established_for": not_est, "conflicting_on": []}
    elif result == "fail":
        interp = "not_evaluated" if reason == "unparseable_dose_like" else "explicit"
        ev = {"status": "conflicting", "supported_for": [], "not_established_for": [], "conflicting_on": [reason]}
    else:
        interp = "ambiguous" if reason in _AMBIGUOUS else "not_evaluated" if reason in _UNREAD else "explicit"
        ev = {"status": "not_established", "supported_for": [], "not_established_for": [reason],
              "conflicting_on": []}
    basis = {"sentence": "the drug is named in the sentence", "context": "drug from an earlier sentence of the section",
             "context_after_multi": "drug from an earlier sentence, past a multi-drug sentence",
             "heading": "drug from the section heading"}.get(est.get("drug", ""), "")
    return {"result": result, "reason": reason, "detail": f.detail, "intervention": f.intervention,
            "matched_claim_ids": list(f.matched_claim_ids), "established": est,
            "candidates": [{"claim_id": c.claim_id, "claim_quantity": c.claim_quantity,
                            "failed": c.failed.value if c.failed else None} for c in f.candidates][:8],
            "population_matters": bool(getattr(f, "population_matters", False)),
            "structural_rules": rules, "relationships": rel, "parse": f.parse,
            "interpretation": interp, "interpretation_basis": basis or (f"rule {', '.join(rules)}" if rules else ""),
            "evidence": ev}


def _preservation_view(pf) -> dict:
    from wmed.publication.numeric import BLOCKING_STATUSES, MismatchKind, NumericStatus

    st = pf.status
    if st in BLOCKING_STATUSES:
        # A conflict needs a claim to conflict WITH; an unsupported number with no comparable claim is a gap.
        status = "conflicting" if pf.nearest_claim_id or pf.mismatch == MismatchKind.FORMAT else "not_established"
    elif st is NumericStatus.MANUAL_REVIEW:
        status = "not_established"
    else:
        status = "supported_for_checked_attributes"
    return {"status": st.value, "evidence_status": status, "matched_claim_id": pf.matched_claim_id,
            "nearest_claim_id": pf.nearest_claim_id, "nearest_values": list(pf.nearest_values),
            "mismatch": pf.mismatch.value if pf.mismatch else None, "dimension": pf.dimension, "detail": pf.detail}


_RANK = {"conflicting": 3, "not_established": 2, "not_evaluated": 1, "supported_for_checked_attributes": 0}


def _combine(strict: dict | None, pres: dict | None, limits: list[str]) -> tuple[dict, dict]:
    """(interpretation, evidence) for one quantity, worst-first across the checks that read it."""
    if strict is None and pres is None:
        return ({"status": "not_evaluated", "basis": "no check read this quantity"},
                {"status": "not_evaluated", "supported_for": [], "not_established_for": ["all attributes"],
                 "conflicting_on": [], "claim_ids": []})
    claim_ids: list[str] = []
    if strict is not None:
        ev = dict(strict["evidence"])
        interp = {"status": strict["interpretation"], "basis": strict["interpretation_basis"]}
        claim_ids += strict["matched_claim_ids"]
    else:
        ev = {"status": pres["evidence_status"], "supported_for": [], "not_established_for": [], "conflicting_on": []}
        if pres["evidence_status"] == "supported_for_checked_attributes":
            ev["supported_for"] = ["value", "unit", "dimension"]
            ev["not_established_for"] = ["which intervention, population or condition the number belongs to "
                                         "(no ownership check for this dimension)"]
        elif pres["evidence_status"] == "conflicting":
            ev["conflicting_on"] = [f"value ({pres['status']}{', ' + pres['mismatch'] if pres['mismatch'] else ''})"]
        else:
            ev["not_established_for"] = [f"value ({pres['status']})"]
        interp = {"status": "explicit", "basis": "quantity read by the production normaliser; its relationship to "
                                                 "the rest of the sentence is not evaluated"}
    if pres is not None:
        for cid in (pres["matched_claim_id"], pres["nearest_claim_id"]):
            if cid and cid not in claim_ids:
                claim_ids.append(cid)
        if strict is not None and pres["status"] == "manual_review":
            # The dose check is the specific binder for doses; the value check's lexical-context hold
            # (manual_review) is recorded, not used to downgrade a binding the dose check established.
            ev["not_established_for"] = ev.get("not_established_for", []) + [
                f"value check: {pres['status']} ({pres['detail']})"]
        elif _RANK[pres["evidence_status"]] > _RANK[ev["status"]]:
            if ev.get("supported_for"):
                ev["not_established_for"] = ev.get("not_established_for", []) + [
                    f"(the dose check alone supported: {', '.join(ev['supported_for'])})"]
                ev["supported_for"] = []
            ev["status"] = pres["evidence_status"]
            key = "conflicting_on" if pres["evidence_status"] == "conflicting" else "not_established_for"
            ev[key] = ev.get(key, []) + [f"value against the packet ({pres['status']}): {pres['detail']}"]
    if limits and ev["status"] == "supported_for_checked_attributes":
        ev["not_established_for"] = ev.get("not_established_for", []) + limits
    ev["claim_ids"] = claim_ids
    return interp, ev


def _question(kind: str, f: dict, claims: dict) -> tuple[str, str, dict | None]:
    """(disposition, question, proposed_correction) for one finding."""
    ev, it = f["evidence"], f["interpretation"]
    q, sent = f.get("quantity") or "", f["sentence"]
    strict = f["checks"].get("strict_dose")
    drug = (strict or {}).get("intervention") or "this intervention"

    def proposal(cids):
        # Only a binding the dose check made for THIS drug supports a proposed correction; a loose lexical
        # neighbour never does (it is shown as "nearest packet claim" instead).
        if not strict or not strict.get("intervention"):
            return None
        same_drug = {c["claim_id"] for c in strict.get("candidates", [])} | set(strict.get("matched_claim_ids", []))
        cids = [c for c in cids if c in same_drug]
        for cid in cids:
            c = claims.get(cid)
            if c is not None:
                return {"basis_claim_id": cid, "claim_statement": c.statement,
                        "text": f"Align the sentence with packet claim {cid}: “{c.statement}”"}
        return None

    if kind == "instruction":
        if f["checks"]["recommendation"]["status"] == "unbound_active_recommendation":
            return ("physician_review_unchecked", "Instruction without a checkable quantity, and no packet claim "
                    "resembles it (lexical match only). Please confirm it is supported by a held source or labelled "
                    "as clinical judgement.", None)
        return ("physician_review_unchecked", "Instruction without a checkable quantity: its clinical content was "
                "not machine-verified. Please read it in context.", None)
    if kind == "table":
        return ("physician_review_unchecked", "Table: row and column relationships are not machine-verified. "
                "Please confirm each row against its source.", None)
    if kind in ("summary_regimen", "summary_item"):
        if ev["status"] == "conflicting":
            return ("physician_question", f"Structured summary problem: {'; '.join(ev['conflicting_on'])}",
                    proposal(ev.get("claim_ids", [])))
        return ("no_action", "", None)
    if kind == "verifier":
        sev = f.get("severity", "minor")
        if not f.get("blocking", True):
            return ("partially_checked", f"Canonical verifier {sev} finding (does not block acceptance).", None)
        if sev == "critical":
            return ("engineering_repair", "Canonical verifier CRITICAL finding: a critical error blocks acceptance "
                    "whatever is adjudicated; it needs a corrected, re-verified candidate (or a policy decision).", None)
        return ("physician_question", f"Canonical verifier {sev} finding (blocks acceptance until adjudicated): "
                "accept and correct, or dispute with reasons.", None)
    if kind == "omission":
        return ("physician_review_unchecked", f.get("question", ""), None)
    if kind == "preflight":
        return ("engineering_repair" if f.get("blocking") else "physician_question", f.get("question", ""), None)
    routing = f.get("routing", [])
    if "R-guidance-status" in routing or "R-negation-unread" in routing:
        why_r = "; ".join(x for x in ev["not_established_for"] if "R-guidance-status" in x or "R-negation-unread" in x)
        return ("physician_question", f"{q} for {drug} matches the packet for the checked attributes "
                f"({', '.join(ev.get('supported_for', []))}), but {why_r}. Is the sentence's reading (current vs "
                "historical; give vs withhold) correct?", proposal(
                    [c["claim_id"] for c in (strict or {}).get("candidates", [])] + ev.get("claim_ids", [])))
    if "R-duration-unread" in routing:
        return ("physician_question", f"{q}: the value appears in the packet, but its relationship to the dose in "
                "this sentence (administration or treatment duration, or a time window) is not machine-checked. "
                "Is it the duration or window the source states for this dose?", None)
    status = ev["status"]
    reason = (strict or {}).get("reason", "")
    pres = f["checks"].get("numeric_preservation") or {}
    why = (strict or {}).get("detail") or pres.get("detail") or ""
    cand_ids = [c["claim_id"] for c in (strict or {}).get("candidates", [])] + ev.get("claim_ids", [])
    if status == "conflicting":
        if reason in ("value_not_in_intervention_claims", "value_matches_only_other_intervention"):
            vals = sorted({c["claim_quantity"] for c in strict["candidates"] if c.get("claim_quantity")})
            return ("physician_question", f"The chapter gives {q} for {drug}; the packet's claims for {drug} give "
                    f"{', '.join(vals) or 'other values'}. Which is intended, and which source supports it?",
                    proposal(cand_ids))
        return ("physician_question", f"{q}: the evidence packet states this relationship differently ({reason or ', '.join(ev['conflicting_on'])}). "
                "Should the sentence be corrected to the source?", proposal(cand_ids))
    if status == "not_established":
        if reason in _NO_EVIDENCE or (not strict and not ev.get("claim_ids")):
            return ("evidence_work", f"No packet claim supports {q} here ({why}). Is there a held source for it, or "
                    "should it be removed or qualified?", None)
        if it["status"] == "ambiguous":
            return ("physician_question", f"{q}: the text supports more than one reading — {why}. Which reading is "
                    "intended?", proposal(cand_ids))
        if pres.get("status") == "manual_review" and not strict:
            return ("physician_question", f"{q}: {why}. Is this number supported by the cited source in this "
                    "context?", proposal(cand_ids))
        return ("physician_question", f"{q}: not established — {why}. Please check it against the source.",
                proposal(cand_ids))
    if status == "not_evaluated":
        return ("physician_question", f"{q} was not evaluated by any check. Please confirm it against its source.",
                None)
    if strict and strict.get("population_matters") and status == "supported_for_checked_attributes":
        return ("physician_question", f"{q} for {drug} is supported, but the population was not checked and the "
                "packet holds both adult and paediatric claims for this drug. Which population is intended?",
                proposal(cand_ids))
    if ev.get("not_established_for") or f.get("coverage_limits"):
        return ("partially_checked", "Supported for " + (", ".join(ev.get("supported_for", [])) or "nothing")
                + "; not checked: " + "; ".join(ev.get("not_established_for", []) + f.get("coverage_limits", []))
                + ". Read in context.", None)
    return ("no_action", "", None)


def _route_unsupported_constructions(findings: list[dict], claims: dict, doc: _Doc) -> None:
    """Monotone routing for constructions the checks do not interpret (independent probes, 2026-10-12). Each rule only
    adds a 'not established' item and sends the finding to review; none creates support or removes a conflict.

    - R-guidance-status: a dose bound ONLY to claims whose recommendation is superseded/against/conflicting. Whether
      the sentence presents it as historical or current is not checked (the summary validator's rule R covers the
      structured summary only).
    - R-negation-unread: negation or exclusion wording in a bound dose's sentence; polarity is not interpreted.
    - R-duration-unread: a time quantity in a bound dose's sentence that is not that dose's verified frequency (an
      administration or treatment duration, or a time window): its relationship to the dose is not checked.
    """
    by_sentence: dict[int, list[dict]] = {}
    for f in findings:
        if f["kind"] == "quantity" and f["start"] >= 0:
            k = doc.sentence_index(f["start"])
            if k is not None:
                by_sentence.setdefault(k, []).append(f)
    for fs in by_sentence.values():
        bound = [f for f in fs if (f["checks"].get("strict_dose") or {}).get("result") == "pass"]
        if not bound:
            continue
        sentence = fs[0]["sentence"]
        neg = [m.group(0) for m in _NEGATION.finditer(_NEGATION_OK.sub(" ", sentence))]
        for f in bound:
            if f["evidence"]["status"] != "supported_for_checked_attributes":
                continue
            ids = f["checks"]["strict_dose"]["matched_claim_ids"]
            recs = {str(getattr(r, "value", r) or "") for r in (getattr(claims.get(c), "recommendation", None)
                                                                  for c in ids)}
            if ids and recs and recs <= _NON_CURRENT:
                f["evidence"]["status"] = "not_established"
                f["evidence"]["not_established_for"].append(
                    f"guidance status: every bound claim is {'/'.join(sorted(recs))}; whether the sentence presents "
                    "it as historical or current is not checked (R-guidance-status)")
                f.setdefault("routing", []).append("R-guidance-status")
            if neg:
                f["interpretation"] = {"status": "ambiguous", "basis": f"R-negation-unread: the sentence contains "
                                       f"negation or exclusion wording ({', '.join(dict.fromkeys(neg))}); whether it "
                                       "gives, withholds or excludes this dose is not interpreted"}
                f["evidence"]["not_established_for"].append("polarity of the statement (R-negation-unread)")
                f["evidence"]["status"] = "not_established"
                f.setdefault("routing", []).append("R-negation-unread")
        for f in fs:
            if f["dimension"] == "time" and "strict_dose" not in f["checks"] and "linked_dose" not in f["checks"] \
                    and f["evidence"]["status"] == "supported_for_checked_attributes":
                f["evidence"]["not_established_for"].append(
                    "its relationship to the dose in this sentence (administration or treatment duration, or a "
                    "time window) is not checked (R-duration-unread)")
                f["evidence"]["status"] = "not_established"
                f.setdefault("routing", []).append("R-duration-unread")


def _clinical_summary(fm: dict | None, packet, body: str, add) -> list[dict] | None:
    """The structured summary the site renders (frontmatter `clinical_summary`), checked by the publication gate's
    own validator (`validate_clinical_summary`). One finding per regimen and per item; validator problems attach to
    the item they name. A malformed block is an engineering repair."""
    from pydantic import ValidationError

    from wmed.publication.clinical import clinical_summary_from_frontmatter, validate_clinical_summary

    try:
        summary = clinical_summary_from_frontmatter(fm)
    except ValidationError as exc:
        add("summary_item", f"clinical_summary is malformed: {exc}"[:600], "", -1, -1,
            interpretation={"status": "not_evaluated", "basis": "malformed structured summary"},
            evidence={"status": "conflicting", "supported_for": [], "not_established_for": [],
                      "conflicting_on": ["malformed clinical_summary"], "claim_ids": []},
            advisory_gate="not_in_scope", blocking=True)
        return None
    if summary is None:
        return None
    problems = validate_clinical_summary(summary, packet, body, list((fm or {}).get("sources") or []))
    view = []
    used: set[int] = set()

    def mine(prefix: str) -> list[str]:
        out = []
        for i, p in enumerate(problems):
            if i not in used and p.startswith(prefix):
                used.add(i)
                out.append(p)
        return out

    for entry in summary.entries:
        ev_entry = {"id": entry.id, "label": entry.label, "kind": entry.kind.value,
                    "urgency": entry.urgency.value if entry.urgency else None, "items": [], "medications": []}
        for field_name, item in entry.items():
            where = f"{entry.id}.{field_name}[{item.text[:40]!r}]"
            probs = mine(where) + mine(f"{entry.id}.{field_name}:") + mine(f"{entry.id}.{field_name} ")
            text = item.text + (f" ({item.qualifier})" if item.qualifier else "")
            f = add("summary_item", text, field_name, -1, -1, section=f"Summary: {entry.label}",
                    interpretation={"status": "explicit", "basis": "structured summary item"},
                    evidence={"status": "conflicting" if probs else "supported_for_checked_attributes",
                              "supported_for": [] if probs else [
                                  "declared claim binding", "quantities in the text asserted by the bound claims"],
                              "not_established_for": [] if probs else [
                                  "whether the wording faithfully renders the claim (not machine-checked)"],
                              "conflicting_on": probs, "claim_ids": list(item.claim_ids)},
                    advisory_gate="not_in_scope")
            ev_entry["items"].append({"field": field_name, "text": text, "finding_id": f["finding_id"]})
        for med in entry.medications:
            meds = {"drug": med.drug, "role": med.role.value if med.role else None, "regimens": []}
            for reg in med.regimens:
                where = f"{entry.id}.medications[{med.drug}]"
                probs = mine(f"{where}.{reg.numeric_claim_id}") + [p for p in mine(where) if
                                                                   not p.startswith(f"{where}.")]
                text = (f"{med.drug}: {reg.dose}" + (f" {reg.route}" if reg.route else "")
                        + (f", {reg.frequency}" if reg.frequency else "") + f" — {reg.indication}"
                        + (f"; {reg.population}" if reg.population else "")
                        + (f" ({reg.qualifier})" if reg.qualifier else ""))
                f = add("summary_regimen", text, reg.numeric_claim_id, -1, -1, section=f"Summary: {entry.label}",
                        interpretation={"status": "explicit", "basis": "structured regimen bound to "
                                                                       f"{reg.numeric_claim_id}"},
                        evidence={"status": "conflicting" if probs else "supported_for_checked_attributes",
                                  "supported_for": [] if probs else [
                                      "regimen bound to its numeric claim (indication, dose, frequency and "
                                      "qualifier quantities validated by the publication summary check)"],
                                  "not_established_for": [], "conflicting_on": probs,
                                  "claim_ids": [reg.numeric_claim_id, *reg.supporting_claim_ids]},
                        advisory_gate="not_in_scope")
                meds["regimens"].append({"text": text, "finding_id": f["finding_id"]})
            ev_entry["medications"].append(meds)
        # Entry-level problems (label absent, label not among the summary bullets, duplicate label, urgency, a
        # medication role) and anything not attached above: one entry finding, never dropped.
        rest = mine(f"{entry.id}")
        f = add("summary_item", f"{entry.label} (entry {entry.id})", "entry", -1, -1, section=f"Summary: {entry.label}",
                interpretation={"status": "explicit", "basis": "structured summary entry"},
                evidence={"status": "conflicting" if rest else "supported_for_checked_attributes",
                          "supported_for": [] if rest else ["entry label, urgency and roles validated"],
                          "not_established_for": [], "conflicting_on": rest,
                          "claim_ids": list(entry.urgency_claim_ids)},
                advisory_gate="not_in_scope")
        ev_entry["finding_id"] = f["finding_id"]
        view.append(ev_entry)
    unattached = [p for i, p in enumerate(problems) if i not in used]
    for p in unattached:
        add("summary_item", p, "", -1, -1, interpretation={"status": "explicit", "basis": "summary validator"},
            evidence={"status": "conflicting", "supported_for": [], "not_established_for": [],
                      "conflicting_on": [p], "claim_ids": []}, advisory_gate="not_in_scope")
    return view


def _verification(inputs: Inputs, cand_bytes: bytes, packet_bytes: bytes, add) -> dict | None:
    """The canonical verifier's result for this exact pair: its verdict, and each issue as a finding (an AI result
    that a physician adjudicates; never a physician decision)."""
    if inputs.verification_file is None:
        return None
    from wmed.models.run import VerificationRecord
    from wmed.publication.identity import candidate_digest, packet_digest, verification_digest
    from wmed.verification.binding import binding_digest, parse_binding

    if inputs.binding_file is None:
        raise PackageError("--verification needs its pair binding (--binding)")
    for p in (inputs.verification_file, inputs.binding_file):
        if not p.is_file():
            raise PackageError(f"verification input missing: {p}")
    try:
        rec = VerificationRecord.model_validate_json(inputs.verification_file.read_text())
        b = parse_binding(inputs.binding_file)
    except Exception as exc:  # noqa: BLE001 - unreadable verification inputs are a tool failure
        raise PackageError(f"verification inputs unreadable: {type(exc).__name__}: {exc}") from exc
    problems = []
    if b.topic_id != inputs.topic_id or rec.topic_id != inputs.topic_id:
        problems.append(f"the binding/record names topic {b.topic_id!r}/{rec.topic_id!r}, not {inputs.topic_id!r}")
    if b.candidate_bytes_sha256 != sha256_bytes(cand_bytes):
        problems.append("the binding names other candidate bytes")
    if b.candidate_identity_sha256 != candidate_digest(cand_bytes.decode("utf-8")):
        problems.append("the binding names another candidate identity")
    if b.evidence_packet_sha256 != packet_digest(packet_bytes):
        problems.append("the binding names another packet")
    if b.verification_sha256 != verification_digest(rec):
        problems.append("the binding names another verification record")
    if problems:
        raise PackageError("stale or mismatched verification binding: " + "; ".join(problems))
    from wmed.models.run import assign_issue_ids

    issues = assign_issue_ids(rec).issues     # the same ids acceptance adjudications are written against
    for i in issues:
        sev = str(getattr(i.severity, "value", i.severity) or "").strip().lower() or "unspecified"
        blocking = bool(i.blocks_acceptance)      # the acceptance rule itself, not a severity guess
        text = f"[{sev}] {getattr(i.issue_type, 'value', i.issue_type)}/{getattr(i.finding_class, 'value', i.finding_class)}" \
               f" @ {i.location or '—'}: {i.description}"
        f = add("verifier", text, i.issue_id, -1, -1, section=f"Canonical verifier: {i.location or ''}"[:120],
                interpretation={"status": "explicit", "basis": "canonical verifier (model) finding"},
                evidence={"status": "conflicting" if blocking else "not_established", "supported_for": [],
                          "not_established_for": [] if blocking else [i.description[:200]],
                          "conflicting_on": [i.description[:300]] if blocking else [],
                          "claim_ids": list(i.related_claim_ids or [])},
                advisory_gate="not_in_scope", verifier_issue_id=i.issue_id, severity=sev, blocking=blocking)
        f["checks"]["verifier"] = {"issue_id": i.issue_id, "severity": sev, "blocks_acceptance": blocking,
                                   "finding_class": str(i.finding_class),
                                   "note": "an AI verifier result; a physician adjudicates it, it decides nothing"}
    if rec.critical_errors and not any(str(getattr(i.severity, "value", i.severity)).lower() == "critical"
                                       for i in issues):
        for n, err in enumerate(rec.critical_errors, start=1):   # the gating list itself, when no issue carries it
            f = add("verifier", f"[critical] record-level critical error: {err}", f"critical-{n}", -1, -1,
                    section="Canonical verifier: record-level critical error",
                    interpretation={"status": "explicit", "basis": "canonical verifier (model) critical error"},
                    evidence={"status": "conflicting", "supported_for": [], "not_established_for": [],
                              "conflicting_on": [err[:300]], "claim_ids": []},
                    advisory_gate="not_in_scope", verifier_issue_id=f"critical-{n}", severity="critical",
                    blocking=True)
            f["checks"]["verifier"] = {"issue_id": f"critical-{n}", "severity": "critical", "blocks_acceptance": True}
    return {"verdict": getattr(rec.verdict, "value", rec.verdict), "publication_allowed": rec.publication_allowed,
            "numeric_claims_verified": rec.numeric_claims_verified,
            "critical": len(rec.critical_errors), "issues": len(rec.issues),
            "verification_file": str(inputs.verification_file), "verification_sha256": verification_digest(rec),
            "binding_file": str(inputs.binding_file), "binding_digest": binding_digest(b)}


TRIAGE_DISPOSITIONS = ("attribution_confirmed", "correction_applied", "physician_decision", "note")


def _apply_triage(path: Path | None, findings: list[dict]) -> list[str]:
    if path is None:
        return []
    if not path.is_file():
        raise PackageError(f"triage file missing: {path}")
    try:
        doc = json.loads(path.read_text())
        by, items = str(doc["by"]), dict(doc["items"])
    except Exception as exc:  # noqa: BLE001 - an unreadable triage file is a tool failure
        raise PackageError(f"triage file unreadable: {path}: {type(exc).__name__}: {exc}") from exc
    if "physician" in by.lower() or "david" in by.lower():
        raise PackageError("a triage file records operator notes; physician decisions are never recorded here")
    by_id = {f["finding_id"]: f for f in findings}
    unmatched = []
    for fid, item in items.items():
        if item.get("proposed_disposition") not in TRIAGE_DISPOSITIONS:
            raise PackageError(f"triage {fid}: proposed_disposition must be one of {TRIAGE_DISPOSITIONS}")
        f = by_id.get(fid)
        if f is None:
            unmatched.append(fid)
            continue
        f["operator_triage"] = {"by": by, "assessment": str(item.get("assessment", "")),
                                "proposed_disposition": item["proposed_disposition"],
                                "claim_ids": list(item.get("claim_ids", [])),
                                "note": "operator triage: a proposal, not a physician decision"}
    return sorted(unmatched)


def _links_for(inputs: Inputs, topic: str) -> tuple[list, list[dict]]:
    from wmed.evidence.passage_links import load_links, verify_link

    links, checks = [], []
    for lf in inputs.link_files:
        if not lf.is_file():
            raise PackageError(f"passage-link file missing: {lf}")
        try:
            loaded = load_links(lf)
        except Exception as exc:  # noqa: BLE001 - an unreadable link file is a tool failure
            raise PackageError(f"passage-link file unreadable: {lf}: {type(exc).__name__}: {exc}") from exc
        for link in loaded:
            if link.topic != topic:
                continue
            r = verify_link(link, inputs.evidence_dir)
            links.append((link, r))
            checks.append({"link_id": link.link_id, "claim_id": link.claim_id, "status": r.status,
                           "detail": r.detail, "file": str(lf)})
    return links, checks


def build(inputs: Inputs) -> dict:
    """The complete package result (not yet written). Raises PackageError for a tool failure."""
    from wmed.models.evidence import EvidencePacket
    from wmed.publication.identity import candidate_digest, packet_digest, split_frontmatter
    from wmed.publication.numeric import check_numeric_preservation, count_units_of, extract_mentions
    from wmed.publication.numeric_strict import check_strict
    from wmed.publication.recommendation_coverage import audit_recommendation_coverage
    from wmed.publication.strict_gate import evaluate_strict
    from wmed.verification.preflight import load_source_metadata, run_preflight

    topic = inputs.topic_id
    for p, what in ((inputs.candidate_path, "candidate"), (inputs.packet_path, "evidence packet")):
        if not p.is_file():
            raise PackageError(f"{what} not found: {p}")
    cand_bytes = inputs.candidate_path.read_bytes()
    packet_bytes = inputs.packet_path.read_bytes()
    try:
        text = cand_bytes.decode("utf-8")
        packet = EvidencePacket.model_validate_json(packet_bytes)
    except Exception as exc:  # noqa: BLE001 - an unreadable input is a tool failure, never an outcome
        raise PackageError(f"unreadable input: {type(exc).__name__}: {exc}") from exc
    if packet.topic_id != topic:
        raise PackageError(f"packet topic {packet.topic_id!r} is not {topic!r}")
    fm, body = split_frontmatter(text)
    if fm is None and text.startswith("---\n"):
        raise PackageError("candidate frontmatter is present but unreadable")
    if fm and fm.get("id") not in (None, topic):
        raise PackageError(f"candidate frontmatter id {fm.get('id')!r} is not {topic!r}")
    doc = _Doc(text, body)
    claims = {c.claim_id: c for c in packet.numeric_claims}

    counts = count_units_of(packet)
    malformed: list = []
    mentions = extract_mentions(body, counts, malformed)
    pres = check_numeric_preservation(packet, body)
    if len(pres.findings) != len(mentions) + len(malformed) or any(
            pres.findings[i].quantity != mentions[i].raw for i in range(len(mentions))):
        raise PackageError("numeric preservation and mention extraction disagree (mention identity)")
    spans = _locate_mentions(doc, mentions)
    strict = check_strict(packet, body, topic, structural=True)
    advisory = evaluate_strict(packet, body, _advisory_policy(), topic)
    adv_at: dict[int, str] = {}
    for item in advisory:
        if item.source_start is not None:
            prev = adv_at.get(item.source_start)
            adv_at[item.source_start] = "would_block" if item.blocking or prev == "would_block" else "would_report"
    strict_at = {f.source_start: f for f in strict if f.source_start is not None}
    unlocated_strict = [f for f in strict if f.source_start is None]

    links, link_checks = _links_for(inputs, topic)
    links_by_claim: dict[str, list[dict]] = {}
    for link, r in links:
        links_by_claim.setdefault(link.claim_id, []).append({
            "link_id": link.link_id, "status": r.status, "source_id": link.source_id, "artifact": link.artifact,
            "locator": link.locator.model_dump(exclude_none=True), "excerpt": link.excerpt if r.status == "located"
            else "", "table_inspection": link.table_inspection, "notes": link.notes})

    findings: list[dict] = []
    seen_ids: dict[str, int] = {}

    def add(kind: str, sentence: str, token: str, start: int, end: int, **kw) -> dict:
        base = _finding_id(topic, kind, sentence, token, 0)
        n = seen_ids.get(base, 0)
        seen_ids[base] = n + 1
        fid = base if n == 0 else _finding_id(topic, kind, sentence, token, n)
        located = start >= 0
        f = {"finding_id": fid, "kind": kind, "section": doc.section(start) if located else "",
             "sentence": sentence, "quantity": token if kind == "quantity" else None, "start": start, "end": end,
             "line": doc.line(start) if located else None,
             "context": doc.context(start) if located else {"before": "", "after": ""},
             "checks": {}, "coverage_limits": []} | kw
        findings.append(f)
        return f

    used_strict: set[int] = set()
    all_q = [(q, spans[i], pres.findings[i]) for i, q in enumerate(mentions)]
    for q, (a, b), pf in all_q:
        sf = strict_at.get(a)
        if sf is not None:
            used_strict.add(a)
        limits = []
        if doc.in_table(a):
            limits.append("table: row/column relationship not evaluated")
        if q.dimension in ("fraction", "percent", "ratio") or q.unit_raw.strip() == "%":
            limits.append("percent or concentration: what the percentage applies to is not evaluated")
        if q.dimension == "volume" and sf is None:
            limits.append("volume: dose ownership not evaluated for volumes")
        s_view = _strict_view(sf) if sf is not None else None
        p_view = _preservation_view(pf)
        interp, ev = _combine(s_view, p_view, limits)
        f = add("quantity", q.sentence, q.raw, a, b, dimension=q.dimension, interpretation=interp, evidence=ev,
                coverage_limits=limits, advisory_gate=adv_at.get(a, "pass" if sf is not None else "not_in_scope"))
        f["checks"]["numeric_preservation"] = p_view
        if s_view is not None:
            f["checks"]["strict_dose"] = s_view
    # Doses the strict checker read that the normaliser did not (spelled numbers, hyphenated forms, malformed):
    for start, sf in sorted(strict_at.items()):
        if start in used_strict:
            continue
        s_view = _strict_view(sf)
        interp, ev = _combine(s_view, None, [])
        f = add("quantity", sf.sentence, sf.quantity, start, sf.source_end or start, dimension=sf.dimension,
                interpretation=interp, evidence=ev, advisory_gate=adv_at.get(start, "pass"))
        f["checks"]["strict_dose"] = s_view
        f["coverage_limits"].append(f"read by the dose check only (parse: {sf.parse}); the production normaliser "
                                    "did not read this quantity")
    for sf in unlocated_strict:
        f = add("quantity", sf.sentence, sf.quantity, 0, 0, dimension=sf.dimension,
                interpretation={"status": "not_evaluated", "basis": "position not established"},
                evidence={"status": "not_evaluated", "supported_for": [], "not_established_for": ["position"],
                          "conflicting_on": [], "claim_ids": []}, advisory_gate="unknown")
        f["checks"]["strict_dose"] = _strict_view(sf)
    for bad in malformed:
        k = next((i for i, (s, _) in enumerate(doc.sentences) if s == bad.sentence), None)
        start = doc.sentences[k][1][0] if k is not None else 0
        add("quantity", bad.sentence, bad.raw, start, start, dimension=bad.dimension,
            interpretation={"status": "not_evaluated", "basis": "malformed number"},
            evidence={"status": "conflicting", "supported_for": [], "not_established_for": [],
                      "conflicting_on": ["the number is not one readable value"], "claim_ids": []},
            advisory_gate="unknown")

    # A time quantity that IS the frequency of a dose the dose check bound in the same sentence, with the
    # frequency verified: link it (rule R-freq-of-bound-dose) instead of reporting it as an unattributed number.
    bound_freq = [(f, sf) for a_, sf in strict_at.items() for f in [None]
                  if sf.result.value == "pass" and sf.established.get("frequency", "").startswith("verified")]
    for f in findings:
        if f["kind"] != "quantity" or f["dimension"] != "time" or "strict_dose" in f["checks"]:
            continue
        if f["evidence"]["status"] == "conflicting":
            continue
        if f["checks"].get("numeric_preservation", {}).get("status") in ("unsupported_addition",
                                                                       "unsupported_modification"):
            continue
        # The quantity itself must be written as the interval: "every N h" immediately before it in the body.
        if not re.search(r"\bevery\s+$", doc.body[max(0, f["start"] - 12):f["start"]], re.I):
            continue
        k_f = doc.sentence_index(f["start"])
        for _, sf in bound_freq:
            freq = (sf.frequency or "").lower()
            m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hours?)", f["quantity"].strip().lower())
            same = sf.source_start is not None and doc.sentence_index(sf.source_start) == k_f
            if same and m and re.search(rf"\bevery {re.escape(m.group(1))} h\b", freq):
                f["interpretation"] = {"status": "derived", "basis": f"R-freq-of-bound-dose: the frequency "
                                       f"'{sf.frequency}' of {sf.quantity} {sf.intervention}, read by the dose check"}
                f["evidence"] = {"status": "supported_for_checked_attributes",
                                 "supported_for": [f"frequency of {sf.quantity} {sf.intervention} "
                                                   f"({sf.established.get('frequency')}) against "
                                                   f"{', '.join(sf.matched_claim_ids)}"],
                                 "not_established_for": [], "conflicting_on": [],
                                 "claim_ids": list(sf.matched_claim_ids)}
                f["checks"]["linked_dose"] = {"quantity": sf.quantity, "source_start": sf.source_start,
                                              "rule": "R-freq-of-bound-dose"}
                break

    _route_unsupported_constructions(findings, claims, doc)

    # Instruction-like sentences that carry no quantity: listed for the physician, never counted as checked.
    q_sentences = {f["sentence"] for f in findings}
    rec = audit_recommendation_coverage(packet, body)
    for cf in rec.findings:
        if cf.status.value in ("background", "physician_judgement") or cf.sentence in q_sentences:
            continue
        k = next((i for i, (s, _) in enumerate(doc.sentences) if " ".join(s.split()) == " ".join(cf.sentence.split())),
                 None)
        start = doc.sentences[k][1][0] if k is not None else 0
        f = add("instruction", cf.sentence, "", start, start,
                interpretation={"status": "not_evaluated", "basis": "instruction text is not machine-interpreted"},
                evidence={"status": "not_evaluated", "supported_for": [], "not_established_for": ["clinical content"],
                          "conflicting_on": [], "claim_ids": [cf.best_claim_id] if cf.best_claim_id else []},
                advisory_gate="not_in_scope")
        f["checks"]["recommendation"] = {"status": cf.status.value, "cues": cf.cues,
                                         "nearest_claim_id": cf.best_claim_id,
                                         "note": "nearest claim is a lexical match, not evidence of support"}
    for a, b in doc.tables:
        add("table", doc.body[a:b], "", a, b,
            interpretation={"status": "not_evaluated", "basis": "table structure is not machine-interpreted"},
            evidence={"status": "not_evaluated", "supported_for": [], "not_established_for": ["row/column relations"],
                      "conflicting_on": [], "claim_ids": []}, advisory_gate="not_in_scope",
            coverage_limits=["table: row/column relationships not evaluated"])

    summary_view = _clinical_summary(fm, packet, body, add)
    verification_view = _verification(inputs, cand_bytes, packet_bytes, add)

    meta = load_source_metadata(inputs.evidence_dir, [s.source_id for s in packet.sources])
    pre = run_preflight(topic, body, packet, meta)
    for msg in pre.blocking:
        add("preflight", msg, "", -1, -1, blocking=True, question=msg,
            interpretation={"status": "explicit", "basis": "deterministic preflight"},
            evidence={"status": "conflicting", "supported_for": [], "not_established_for": [],
                      "conflicting_on": [msg], "claim_ids": []}, advisory_gate="not_in_scope")
    for u in pre.attention_units:
        desc = getattr(u, "description", None) or getattr(u, "text", None) or str(u)
        kind = "omission" if u.attention_kind == "numeric_unrepresented" else "preflight"
        add(kind, desc, getattr(u, "unit_id", ""), -1, -1, blocking=False,
            question=(f"Packet claim not stated in the chapter ({desc}). Intended omission?" if kind == "omission"
                      else f"Preflight attention item: {desc}"),
            interpretation={"status": "explicit", "basis": "deterministic preflight"},
            evidence={"status": "not_established", "supported_for": [], "not_established_for": [desc],
                      "conflicting_on": [], "claim_ids": list(getattr(u, "claim_ids", []) or [])},
            advisory_gate="not_in_scope")

    for f in findings:
        disp, question, proposal = _question(f["kind"], f, claims)
        f["review"] = {"disposition": disp, "question": question, "proposed_correction": proposal,
                       "physician_decision": None}
        f["source_gap"] = disp == "evidence_work" or (
            f["kind"] == "instruction" and f["checks"]["recommendation"]["status"] == "unbound_active_recommendation")
        f["sources"] = []
        for cid in f["evidence"].get("claim_ids", []):
            c = claims.get(cid)
            if c is None:
                continue
            f["sources"].append({"claim_id": cid, "statement": c.statement, "source_ids": list(c.source_ids),
                                 "source_location": c.source_location, "recommendation": c.recommendation,
                                 "passages": links_by_claim.get(cid, [])})
        assert f["interpretation"]["status"] in INTERPRETATION, f
        assert f["evidence"]["status"] in EVIDENCE, f
        assert f["review"]["disposition"] in DISPOSITION, f

    triage_unmatched = _apply_triage(inputs.triage_file, findings)
    findings.sort(key=lambda f: (f["start"], f["kind"]))
    link_failures = [c for c in link_checks if c["status"] != "located"]
    disp = [f["review"]["disposition"] for f in findings]
    workflow = ("requires_engineering_repair" if "engineering_repair" in disp or link_failures
                else "requires_evidence_work" if "evidence_work" in disp else "ready_for_physician_review")
    store = {s.source_id: any((inputs.evidence_dir / s.source_id).glob("source*.*")) for s in packet.sources}
    summary = {
        "quantities": sum(f["kind"] == "quantity" for f in findings),
        "instructions_unchecked": sum(f["kind"] == "instruction" for f in findings),
        "tables": len(doc.tables),
        "by_evidence": {k: sum(f["evidence"]["status"] == k for f in findings if f["kind"] == "quantity")
                        for k in EVIDENCE},
        "by_interpretation": {k: sum(f["interpretation"]["status"] == k for f in findings
                                     if f["kind"] == "quantity") for k in INTERPRETATION},
        "by_disposition": {k: disp.count(k) for k in DISPOSITION},
        "advisory_gate_would_block": sum(f.get("advisory_gate") == "would_block" for f in findings),
        "links": {"total": len(link_checks), "located": len(link_checks) - len(link_failures)},
        "sources": {"total": len(store), "stored": sum(store.values())},
    }
    coverage = {
        "normaliser_quantities": len(mentions), "malformed": len(malformed), "strict_dose_findings": len(strict),
        "strict_only_quantities": len([s for s in strict_at if s not in used_strict]) + len(unlocated_strict),
        "every_quantity_has_a_finding": True,
        "limits": [
            "Only quantities the production normaliser or the dose check reads are findings; other wording "
            "(numbers as words outside dose context, unusual units) may be unread. The complete chapter is shown "
            "for physician reading.",
            "Dose ownership, population, route, frequency, regimen order and continuation are checked only for "
            "dose-dimension quantities of packet drugs; other quantities are checked for value and unit only.",
            "Instruction sentences without a quantity are listed but not interpreted.",
            "Table row/column relationships, percent concentrations and volume dosing are not interpreted.",
            "Unit equivalence across mass units in regimen steps (for example 1,000 mg against a claim of 1 g) is "
            "held, not passed.",
            "Negation, conditions and speech acts are not interpreted beyond the existing checks (Stage B rules "
            "are not integrated).",
        ],
    }
    return {
        "schema": SCHEMA, "topic_id": topic,
        "execution": {"status": "completed", "errors": []},
        "workflow_status": workflow,
        "candidate": {"path": str(inputs.candidate_path), "sha256": sha256_bytes(cand_bytes),
                      "candidate_digest": candidate_digest(text), "frontmatter_keys": sorted((fm or {}).keys())},
        "packet": {"path": str(inputs.packet_path), "sha256": packet_digest(packet_bytes),
                   "claims": len(packet.numeric_claims), "sources": len(packet.sources)},
        "summary": summary, "coverage": coverage, "link_checks": link_checks,
        "source_store": store, "findings": findings, "clinical_summary": summary_view,
        "verification": verification_view,
        "triage": {"file": str(inputs.triage_file) if inputs.triage_file else None,
                   "unmatched_ids": triage_unmatched},
        "advisory_policy": ADVISORY_POLICY | {"note": "evaluated as advisory only; config/numeric-strict-gate.yaml "
                                                      "is unchanged and not enforced by this command"},
        "body_markdown": body,
    }


def _git_revision(root: Path | None) -> dict:
    import subprocess

    if root is None:
        return {"revision": None, "dirty": None}
    try:
        rev = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                             timeout=10).stdout.strip() or None
        dirty = bool(subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", "pipeline", "config"],
                                    capture_output=True, text=True, timeout=30).stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return {"revision": None, "dirty": None}
    return {"revision": rev, "dirty": dirty}


def manifest(inputs: Inputs, result: dict, command: list[str]) -> dict:
    import platform
    import sys
    from importlib import metadata

    import wmed

    files = {"candidate": inputs.candidate_path, "packet": inputs.packet_path}
    if inputs.behavior_root is not None:
        for name in ("numeric-strict-gate.yaml", "system.yaml"):
            files[f"config/{name}"] = inputs.behavior_root / "config" / name
    for i, lf in enumerate(inputs.link_files):
        files[f"links[{i}]"] = lf
    hashed = {k: {"path": str(p), "sha256": sha256_bytes(p.read_bytes()) if p.is_file() else None}
              for k, p in files.items()}
    # The candidate and packet hashes are the ones the result was BUILT from (never a re-read).
    hashed["candidate"]["sha256"] = result["candidate"]["sha256"]
    hashed["packet"]["sha256"] = result["packet"]["sha256"]
    artifacts = {}
    for c in result["link_checks"]:
        artifacts[c["link_id"]] = c["status"]
    versions = {}
    for pkg in ("pydantic", "markdown-it-py", "pymupdf"):
        try:
            versions[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            versions[pkg] = None
    from wmed.publication.structural_checks import STRUCTURAL_VERSION

    return {"schema": "wmos-review-manifest/v1", "topic_id": inputs.topic_id, "command": command,
            "code": {"wmed_file": wmed.__file__, **_git_revision(inputs.behavior_root),
                     "structural_version": STRUCTURAL_VERSION},
            "python": platform.python_version(), "executable": sys.executable, "packages": versions,
            "data_root": str(inputs.data_root) if inputs.data_root else None,
            "evidence_dir": str(inputs.evidence_dir), "inputs": hashed, "link_verification": artifacts,
            "result_sha256": None}


def write(out_dir: Path, result: dict, man: dict, report_md: str, preview_html: str | None) -> dict[str, str]:
    """Write the package atomically; the manifest records the result's hash. Returns {name: sha256}."""
    from wmed.ioutil import atomic_write_text, sanitize_text

    out_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=1, ensure_ascii=False, default=str) + "\n"
    written = {"result.json": payload, "report.md": report_md}
    if preview_html is not None:
        written["preview.html"] = preview_html
    written = {k: sanitize_text(v) for k, v in written.items()}  # hash exactly what is written
    hashes = {k: sha256_bytes(v.encode("utf-8", errors="replace")) for k, v in written.items()}
    man = man | {"result_sha256": hashes["result.json"], "outputs": hashes}
    written["manifest.json"] = sanitize_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    for name, content in written.items():
        atomic_write_text(out_dir / name, content)
    return hashes
