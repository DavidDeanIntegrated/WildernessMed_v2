"""Summary-only repair for writer drafts (Phase 8, 2026-09-07).

The writer returns a chapter (`markdown`) AND a structured 30-second block
(`clinical_summary`). Both are validated deterministically; until Phase 8 any
problem in either sent the WHOLE request back for a full regeneration —
~110k input tokens and ~11k output tokens to fix a claim binding in a block
the size of a page. In the 2026-09-07 paired tox benchmark every writer retry
(3 of 3) was triggered by clinical-summary problems alone; the markdown had
passed every check it is given.

Decision tree (docs/phase8-summary-repair-and-cache.md §4):

    first attempt -> full validation
      body/prose/citation problem?  -> existing full writer retry
      summary-only problems?        -> SUMMARY REPAIR PATH
           A. deterministic repair (code only, no model)
           B. one small summary-repair call on the writer model (optional)
           merge repaired block into the FROZEN draft
           run the ENTIRE deterministic writer validation again
           pass -> done; fail -> existing full retry / hard failure

Invariants: the chapter markdown is never touched on this path (it is not
even sent to the model as something to return); a repaired block binds only
packet claims, cites no source the chapter does not cite, carries no number
the draft or packet does not carry, changes nothing the validator did not
complain about, and must pass the same validator as a first-attempt block.
"""

from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass, field
from enum import Enum

from wmed.costing import StageUsage
from wmed.models.evidence import EvidencePacket, RecommendationStatus
from wmed.models.topic import Topic
from wmed.prompting import CHARS_PER_TOKEN_ESTIMATE
from wmed.publication import numeric
from wmed.publication.clinical import (
    ACTIVE_FIELDS,
    CAUTION_FIELDS,
    ITEM_FIELDS,
    RETIRED,
    PacketIndex,
    Resolved,
    _clean,
    _is_anchor,
    _status,
    markdown_summary_labels,
    regimen_claim_mentions,
)
from wmed.publication.semantics import STRONG_OVERLAP, _tokens, match_window
from wmed.writing.writer import accept_clinical_summary, draft_citations

SUMMARY_PREFIX = "clinical_summary: "
#: Rebinding: the best candidate must render at least this much of the
#: claim's vocabulary AND lead the runner-up by DOMINANCE_MARGIN. The floor is
#: deliberately below the fingerprint's STRONG_OVERLAP because the FULL
#: validator (V7: "does not render", clause and conjunction checks) is run on
#: every candidate rebinding and refuses a poor rendering on its own; the
#: floor only stops code from proposing a claim that is nothing like the
#: item. Calibrated on the 2026-09-07 benchmark's residual failure, where
#: the one diagnosis claim covering the clue scored 0.47 and every other
#: diagnosis claim scored under 0.1.
REBIND_MIN_OVERLAP = 0.35
DOMINANCE_MARGIN = 0.15
#: How many candidate claims per failing item the model-repair input carries.
CANDIDATES_PER_ITEM = 5

_REPAIR_SCHEMA = {
    "type": "object",
    "properties": {"clinical_summary": {"type": "object"}},
    "required": ["clinical_summary"],
}


class RetryClass(str, Enum):
    NONE = "none"
    BODY = "body"
    SUMMARY_ONLY = "summary_only"
    MIXED = "mixed"


class RepairRoute(str, Enum):
    DETERMINISTIC = "A"  # code repaired it, no model
    MODEL = "B"  # needs clinical judgment on the block only
    FULL_WRITER = "C"  # cannot be fixed without touching the prose


def classify_problems(problems: list[str]) -> RetryClass:
    """Which validator complained: the body/citation checks, the summary
    contract, or both. The summary validator prefixes every problem."""
    if not problems:
        return RetryClass.NONE
    summary = [p for p in problems if p.startswith(SUMMARY_PREFIX)]
    if len(summary) == len(problems):
        return RetryClass.SUMMARY_ONLY
    if not summary:
        return RetryClass.BODY
    return RetryClass.MIXED


# ---------------------------------------------------------------- locating


@dataclass(frozen=True)
class Location:
    entry: str
    field: str | None = None  # item field, "medications", or None (entry-level)
    text: str | None = None  # item text[:40] as the validator printed it, or drug
    claim: str | None = None  # regimen numeric_claim_id
    message: str = ""


_LOC_RE = re.compile(
    r"^(E\d{2})(?:\.(\w+))?(?:\[(.*?)\](?=(?:\.[^\s:]+)?: ))?(?:\.([^\s:]+))?: (.*)$", re.DOTALL
)


def parse_location(problem: str) -> Location | None:
    if not problem.startswith(SUMMARY_PREFIX):
        return None
    m = _LOC_RE.match(problem[len(SUMMARY_PREFIX):])
    if not m:
        return None
    entry, fld, text, claim, msg = m.groups()
    if text is not None:
        text = text[1:-1] if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"" else text
    return Location(entry, fld, text, claim, msg)


def _entry(raw: dict, eid: str) -> dict | None:
    for e in raw.get("entries") or []:
        if isinstance(e, dict) and e.get("id") == eid:
            return e
    return None


def _item(entry: dict, fld: str, text40: str) -> dict | None:
    for it in entry.get(fld) or []:
        if isinstance(it, dict) and repr(str(it.get("text", ""))[:40])[1:-1] == text40:
            return it
    return None


def _regimen(entry: dict, drug: str, claim: str) -> dict | None:
    for med in entry.get("medications") or []:
        if isinstance(med, dict) and str(med.get("drug")) == drug:
            for reg in med.get("regimens") or []:
                if isinstance(reg, dict) and reg.get("numeric_claim_id") == claim:
                    return reg
    return None


# ---------------------------------------------------------------- rules


#: An item must have at least this many content tokens before a candidate
#: below the strong threshold may be considered at all: two shared words
#: ("drug", "given") say nothing about which drug.
REBIND_MIN_ITEM_TOKENS = 4
#: ...and the claim must cover at least this share of the item's own words.
REBIND_MIN_ITEM_COVERAGE = 0.6


def _score(claim_text: str, item_text: str) -> float:
    """How much of the claim's vocabulary the item renders, gated both ways.

    Below the fingerprint's strong threshold a candidate counts only when the
    item is long enough to be distinctive AND most of the item's own words
    come from the claim — the same coverage test the validator applies to a
    weakly matched item. Otherwise the score is reported as 0 so the
    candidate can never win. Two short lines sharing "drug" and "given" while
    naming different drugs must not rebind."""
    claim_tokens, item_tokens = _tokens(_clean(claim_text)), _tokens(_clean(item_text))
    score = match_window(_clean(claim_text), [_clean(item_text)])[1]
    if score >= STRONG_OVERLAP:
        return score
    if len(item_tokens) < REBIND_MIN_ITEM_TOKENS:
        return 0.0
    coverage = len(item_tokens & claim_tokens) / len(item_tokens)
    return score if coverage >= REBIND_MIN_ITEM_COVERAGE else 0.0


def _dominant(scored: list[tuple[float, Resolved]], floor: float = REBIND_MIN_OVERLAP) -> Resolved | None:
    """One clearly best candidate, or none. Fail closed on a near tie."""
    ranked = sorted(scored, key=lambda sc: -sc[0])
    if not ranked or ranked[0][0] < floor:
        return None
    if len(ranked) > 1 and ranked[0][0] - ranked[1][0] < DOMINANCE_MARGIN:
        return None
    return ranked[0][1]


def _anchor_candidates(idx: PacketIndex, fld: str, cited: set[str] | None) -> list[Resolved]:
    out = []
    for r in idx.by_id.values():
        if not _is_anchor(r, idx, field=fld):
            continue
        if fld not in CAUTION_FIELDS and _status(r) in RETIRED:
            continue
        if fld in ACTIVE_FIELDS and _status(r) is not RecommendationStatus.CURRENT:
            continue
        if cited is not None and not set(r.source_ids) <= cited:
            continue
        out.append(r)
    return out


def _rule_anchor(loc: Location, raw: dict, idx: PacketIndex, cited: set[str] | None = None) -> tuple[str, str] | None:
    """A diagnostic clue bound to a treatment claim (the benchmark's residual
    failure): rebind to the ONE anchoring claim that clearly renders the
    item's text. With ``cited`` set, only claims whose every source the
    chapter already cites are eligible (the V6 route)."""
    if loc.field not in ITEM_FIELDS or loc.text is None:
        return None
    entry = _entry(raw, loc.entry)
    item = _item(entry, loc.field, loc.text) if entry else None
    if item is None:
        return None
    scored = [(_score(r.text, item["text"]), r) for r in _anchor_candidates(idx, loc.field, cited)]
    best = _dominant(scored)
    if best is None:
        return None
    old = list(item.get("claim_ids") or [])
    item["claim_ids"] = [best.id]
    return RepairRoute.DETERMINISTIC.value, f"{loc.entry}.{loc.field}: rebound {old} -> [{best.id}]"


_QUANTITY_RE = re.compile(r"quantity '(.+?)' is not a quantity claim (\S+) asserts")


def _rule_regimen_support(loc: Location, raw: dict, idx: PacketIndex) -> tuple[str, str] | None:
    """A regimen quantity the primary claim does not assert: bind the one
    numeric claim for the same drug that asserts it as a supporting claim."""
    if loc.field != "medications" or loc.text is None or loc.claim is None:
        return None
    m = _QUANTITY_RE.search(loc.message)
    entry = _entry(raw, loc.entry)
    reg = _regimen(entry, loc.text, loc.claim) if entry else None
    if not m or reg is None:
        return None
    primary = idx.get(loc.claim)
    wanted = numeric.extract_mentions(m.group(1), idx.count_units)
    if primary is None or primary.numeric is None or not wanted:
        return None
    bound = {loc.claim, *(reg.get("supporting_claim_ids") or [])}
    candidates = []
    for r in idx.by_id.values():
        if r.kind != "numeric" or r.id in bound or _status(r) is not RecommendationStatus.CURRENT:
            continue
        if r.drug and r.drug.strip().lower() != loc.text.strip().lower():
            continue
        if all(any(numeric.mentions_compatible(q, cm) for cm in regimen_claim_mentions(r, idx.count_units)) for q in wanted):
            candidates.append(r)
    same_indication = [
        r for r in candidates
        if (r.numeric.indication or "").strip().lower() == (primary.numeric.indication or "").strip().lower()
    ]
    pick = same_indication if same_indication else candidates
    if len(pick) != 1:
        return None
    reg.setdefault("supporting_claim_ids", []).append(pick[0].id)
    return RepairRoute.DETERMINISTIC.value, f"{loc.entry}.medications[{loc.text}].{loc.claim}: supporting claim {pick[0].id} for {m.group(1)!r}"


_UNCITED_RE = re.compile(r"source (\S+) is not cited inline anywhere in the chapter")


def _rule_uncited(loc: Location, raw: dict, idx: PacketIndex, cited: set[str]) -> tuple[str, str] | None:
    """An item's derived provenance names a source the chapter never cites.
    Code may narrow the binding to claims whose sources ARE cited when an
    anchoring one remains, or rebind to a clearly-rendering cited claim;
    otherwise the prose needs a citation and only the writer can add one."""
    m = _UNCITED_RE.search(loc.message)
    if not m or loc.field not in ITEM_FIELDS:
        return RepairRoute.FULL_WRITER.value, "" if m else None
    sid = m.group(1)
    entry = _entry(raw, loc.entry)
    if entry is None:
        return None
    # V6 is reported per field, not per item: repair every item in the field
    # that carries the uncited source.
    changed = []
    for item in entry.get(loc.field) or []:
        ids = list(item.get("claim_ids") or [])
        resolved = [idx.get(c) for c in ids]
        if not any(r and sid in r.source_ids for r in resolved):
            continue
        keep = [c for c, r in zip(ids, resolved, strict=True) if r and sid not in r.source_ids]
        if keep and any(_is_anchor(idx.get(c), idx, field=loc.field) for c in keep):
            item["claim_ids"] = keep
            changed.append(f"narrowed {ids} -> {keep}")
            continue
        scored = [(_score(r.text, item["text"]), r) for r in _anchor_candidates(idx, loc.field, cited)]
        best = _dominant(scored)
        if best is None:
            return RepairRoute.FULL_WRITER.value, ""
        item["claim_ids"] = [best.id]
        changed.append(f"rebound {ids} -> [{best.id}]")
    if not changed:
        return None
    return RepairRoute.DETERMINISTIC.value, f"{loc.entry}.{loc.field}: " + "; ".join(changed)


_LABEL_RE = re.compile(r"label '(.+?)' (?:does not appear in the chapter|matches no bullet of the markdown field summary \((.*)\))")


def _rule_label(loc: Location, raw: dict, body: str) -> tuple[str, str] | None:
    """An entry label that is not a field-summary bullet: rename to the ONE
    unused bullet label that clearly matches it."""
    m = _LABEL_RE.search(loc.message)
    entry = _entry(raw, loc.entry)
    if not m or entry is None:
        return None
    labels = markdown_summary_labels(body) or []
    used = {str(e.get("label", "")).lower() for e in raw.get("entries") or [] if e is not entry}
    free = [lab for lab in labels if lab.lower() not in used]
    target = _tokens(m.group(1))
    scored = [(len(target & _tokens(lab)) / len(target) if target else 0.0, lab) for lab in free]
    ranked = sorted(scored, key=lambda s: -s[0])
    if not ranked or ranked[0][0] < STRONG_OVERLAP:
        return None
    if len(ranked) > 1 and ranked[0][0] - ranked[1][0] < DOMINANCE_MARGIN:
        return None
    old = entry.get("label")
    entry["label"] = ranked[0][1]
    return RepairRoute.DETERMINISTIC.value, f"{loc.entry}: label {old!r} -> {ranked[0][1]!r}"


# ---------------------------------------------------------------- driver


@dataclass
class DeterministicRepair:
    summary: dict | None
    applied: list[str] = field(default_factory=list)
    #: problem -> route ("A" applied, "B" model, "C" full writer)
    routes: dict[str, str] = field(default_factory=dict)
    remaining: list[str] = field(default_factory=list)

    @property
    def resolved(self) -> bool:
        return self.summary is not None and not self.remaining

    @property
    def needs_prose(self) -> bool:
        return any(r == RepairRoute.FULL_WRITER.value for r in self.routes.values())


def _try_rules(problem: str, raw: dict, idx: PacketIndex, body: str, cited: set[str]) -> tuple[str, str] | None:
    loc = parse_location(problem)
    if loc is None:
        return None
    if "can anchor a" in loc.message and loc.message.startswith("none of"):
        return _rule_anchor(loc, raw, idx)
    if _QUANTITY_RE.search(loc.message) and loc.field == "medications":
        return _rule_regimen_support(loc, raw, idx)
    if _UNCITED_RE.search(loc.message):
        return _rule_uncited(loc, raw, idx, cited)
    if _LABEL_RE.search(loc.message):
        return _rule_label(loc, raw, body)
    return None


def deterministic_repair(raw_summary: object, packet: EvidencePacket, body: str, max_rounds: int = 20) -> DeterministicRepair:
    """Repair what code can repair with high confidence; route the rest.

    Every candidate edit is applied to a copy and kept only if the FULL block
    validator then reports strictly fewer problems and no problem it did not
    report before — a repair may never trade one defect for another.
    """
    if not isinstance(raw_summary, dict):
        return DeterministicRepair(summary=None, remaining=["no clinical_summary block to repair"])
    raw = copy.deepcopy(raw_summary)
    idx = PacketIndex(packet)
    cited = set(draft_citations(body))
    _, problems = accept_clinical_summary(raw, packet, body)
    applied: list[str] = []
    routes: dict[str, str] = {}
    for _ in range(max_rounds):
        progressed = False
        for problem in list(problems):
            if problem in routes:
                continue
            trial = copy.deepcopy(raw)
            result = _try_rules(problem, trial, idx, body, cited)
            if result is None:
                routes[problem] = RepairRoute.MODEL.value
                continue
            route, note = result
            if route != RepairRoute.DETERMINISTIC.value:
                routes[problem] = route
                continue
            _, after = accept_clinical_summary(trial, packet, body)
            if len(after) < len(problems) and not (set(after) - set(problems)):
                raw, problems = trial, after
                applied.append(note)
                routes[problem] = RepairRoute.DETERMINISTIC.value
                progressed = True
                break
            routes[problem] = RepairRoute.MODEL.value
        if not progressed:
            break
    remaining = [p for p in problems]
    return DeterministicRepair(summary=raw, applied=applied, routes={p: r for p, r in routes.items() if p in remaining or r == "A"}, remaining=remaining)


# ---------------------------------------------------------------- model input


@dataclass
class RepairInput:
    instructions: str
    input_text: str
    relevant_claim_ids: list[str]
    chars: dict[str, int]

    @property
    def tokens_est(self) -> dict[str, int]:
        return {k: round(v / CHARS_PER_TOKEN_ESTIMATE) for k, v in self.chars.items()}


def _claim_view(r: Resolved) -> dict:
    d: dict = {"id": r.id, "kind": r.kind, "text": r.text, "source_ids": list(r.source_ids)}
    if r.category:
        d["category"] = r.category.value
    if r.numeric_type:
        d["type"] = r.numeric_type.value
    if r.recommendation:
        d["recommendation"] = r.recommendation.value
        d["recommendation_source_ids"] = list(r.recommendation_source_ids)
    if r.numeric is not None:
        for k in ("drug", "population", "value", "unit", "route", "frequency", "indication"):
            v = getattr(r.numeric, k)
            if v:
                d[k] = v
    return d


def _ids_in(raw: dict) -> list[str]:
    out: list[str] = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("claim_ids", "urgency_claim_ids", "role_claim_ids", "supporting_claim_ids") and isinstance(v, list):
                    out.extend(str(x) for x in v)
                elif k == "numeric_claim_id":
                    out.append(str(v))
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    walk(raw)
    return list(dict.fromkeys(out))


def relevant_claims(raw: dict, problems: list[str], packet: EvidencePacket, body: str) -> list[Resolved]:
    """The packet subset a summary repair needs: every claim the block binds,
    the best anchoring candidates for each failing item, every numeric claim
    of each medication's drug, and any claim a problem names by id. Never the
    corpus, never unrelated claims, never Tier-3 evidence."""
    idx = PacketIndex(packet)
    cited = set(draft_citations(body))
    chosen: dict[str, Resolved] = {}
    for cid in _ids_in(raw):
        r = idx.get(cid)
        if r:
            chosen[cid] = r
    drugs = {
        str(m.get("drug", "")).strip().lower()
        for e in raw.get("entries") or []
        for m in e.get("medications") or []
    }
    for r in idx.by_id.values():
        if r.kind == "numeric" and r.drug and r.drug.strip().lower() in drugs:
            chosen[r.id] = r
    for problem in problems:
        for cid in idx.by_id:
            if re.search(rf"(?<![\w-]){re.escape(cid)}(?![\w-])", problem):
                chosen[cid] = idx.by_id[cid]
        loc = parse_location(problem)
        if loc and loc.field in ITEM_FIELDS and loc.text:
            entry = _entry(raw, loc.entry)
            item = _item(entry, loc.field, loc.text) if entry else None
            if item is None:
                continue
            scored = sorted(
                ((_score(r.text, item["text"]), r) for r in _anchor_candidates(idx, loc.field, None)),
                key=lambda sc: -sc[0],
            )
            for score, r in scored[:CANDIDATES_PER_ITEM]:
                if score > 0:
                    chosen[r.id] = r
            # Prefer candidates the chapter can cite, listed too.
            for score, r in scored:
                if score > 0 and set(r.source_ids) <= cited:
                    chosen[r.id] = r
                    break
    return [chosen[k] for k in chosen]


def build_repair_input(
    topic: Topic, body: str, packet: EvidencePacket, raw_summary: dict, problems: list[str], prompt_template: str
) -> RepairInput:
    claims = relevant_claims(raw_summary, problems, packet, body)
    cited = sorted(set(draft_citations(body)))
    instructions = prompt_template.format(topic_title=topic.title, topic_id=topic.id)
    sections = {
        "chapter": "## The chapter (frozen; it is NOT returned and must not be changed)\n" + body,
        "cited_sources": "\n\n## Sources the chapter cites inline (the only provenance an item may carry)\n- "
        + "\n- ".join(cited),
        "claims": "\n\n## Evidence packet claims relevant to this repair (bind ONLY to these ids)\n"
        + json.dumps([_claim_view(r) for r in claims], indent=1, ensure_ascii=False),
        "summary": "\n\n## Current clinical_summary (failed validation)\n" + json.dumps(raw_summary, indent=1, ensure_ascii=False),
        "problems": "\n\n## Validation problems to fix (exactly these, nothing else)\n- " + "\n- ".join(p[:300] for p in problems),
    }
    input_text = "".join(sections.values())
    chars = {k: len(v) for k, v in sections.items()}
    chars["instructions"] = len(instructions)
    chars["schema"] = len(json.dumps(_REPAIR_SCHEMA))
    chars["total"] = len(instructions) + len(input_text) + chars["schema"]
    return RepairInput(instructions, input_text, [r.id for r in claims], chars)


# ---------------------------------------------------------------- relocation


def relocation_candidates(claim_ids: list[str], current_field: str, idx: PacketIndex) -> list[str]:
    """Item fields, other than ``current_field``, in which at least one of the
    item's bound claims can ANCHOR it under the E/R rules. An item whose
    claims can anchor another field is supported content in the wrong role
    — it should be relocated, not deleted (the 2026-09-07 model repair
    deleted two observation items whose `duration` claims anchor
    `treatment_targets`)."""
    resolved = [idx.get(c) for c in claim_ids]
    resolved = [r for r in resolved if r is not None]
    out: list[str] = []
    for fld in ITEM_FIELDS:
        if fld == current_field:
            continue
        anchors = [r for r in resolved if _is_anchor(r, idx, field=fld)]
        if not anchors:
            continue
        if fld not in CAUTION_FIELDS and any(_status(r) in RETIRED for r in resolved):
            continue
        if fld in ACTIVE_FIELDS and not any(_status(r) is RecommendationStatus.CURRENT for r in anchors):
            continue
        out.append(fld)
    return out


# ---------------------------------------------------------------- invariants


def _items_of(raw: dict) -> dict[tuple, str]:
    """Every item / regimen keyed by (entry, field, text40 | drug+claim), as
    canonical JSON, so 'unchanged' can be checked byte for byte."""
    out: dict[tuple, str] = {}
    for e in raw.get("entries") or []:
        eid = e.get("id")
        for fld in ITEM_FIELDS:
            for it in e.get(fld) or []:
                out[(eid, fld, repr(str(it.get("text", ""))[:40])[1:-1])] = json.dumps(it, sort_keys=True)
        for med in e.get("medications") or []:
            for reg in med.get("regimens") or []:
                out[(eid, "medications", str(med.get("drug")), str(reg.get("numeric_claim_id")))] = json.dumps(reg, sort_keys=True)
    return out


def repair_invariant_problems(
    before: dict, after: object, packet: EvidencePacket, body: str, problems: list[str], allowed_claim_ids: set[str]
) -> list[str]:
    """§9 safety invariants a model-repaired block must satisfy BEFORE the
    ordinary validator runs. Each is checkable in code; what is not (a subtly
    new medical claim in unchanged words) stays the verifier's job."""
    out: list[str] = []
    if not isinstance(after, dict):
        return ["repair returned no clinical_summary object"]
    b_ids = [e.get("id") for e in before.get("entries") or []]
    a_ids = [e.get("id") for e in after.get("entries") or []]
    if a_ids != b_ids:
        out.append(f"entries changed: {b_ids} -> {a_ids}")
    failing = {parse_location(p) for p in problems}
    failing_keys = set()
    label_entries = set()
    field_level = set()
    for loc in failing:
        if loc is None:
            continue
        if loc.field is None:
            label_entries.add(loc.entry)
        elif loc.field == "medications" and loc.claim:
            failing_keys.add((loc.entry, "medications", loc.text, loc.claim))
        elif loc.text is not None:
            failing_keys.add((loc.entry, loc.field, loc.text))
        else:
            field_level.add((loc.entry, loc.field))  # e.g. V6 reported per field
    b_items, a_items = _items_of(before), _items_of(after)
    idx = PacketIndex(packet)
    for key, blob in b_items.items():
        if key in failing_keys or (key[0], key[1]) in field_level:
            # A failing item may be rebound, relocated, REPHRASED or (last
            # resort) removed — but not removed while its own claims can
            # anchor another field: that is supported content in the wrong
            # role.
            if key[1] in ITEM_FIELDS and not _survived_repair(key, blob, a_items, b_items, after):
                ids = list(json.loads(blob).get("claim_ids") or [])
                fields = relocation_candidates(ids, key[1], idx)
                if fields:
                    out.append(
                        f"removed {key[0]}.{key[1]} item {key[2]!r} although its claims {ids} can anchor "
                        f"{fields}; relocate it instead of deleting it"
                    )
            continue
        if key not in a_items:
            out.append(f"item removed or rewritten although it had no problem: {key}")
        elif a_items[key] != blob:
            out.append(f"item changed although it had no problem: {key}")
    labels = [" ".join(str(e.get("label", "")).split()).lower() for e in after.get("entries") or []]
    for lab in sorted({x for x in labels if labels.count(x) > 1}):
        out.append(f"entry label {lab!r} is used by more than one entry; labels must be unique")
    for be, ae in zip(before.get("entries") or [], after.get("entries") or [], strict=False):
        if be.get("id") == ae.get("id") and be.get("label") != ae.get("label") and be.get("id") not in label_entries:
            out.append(f"{be.get('id')}: label changed although it had no problem")
    packet_ids = set(PacketIndex(packet).by_id)
    for cid in _ids_in(after):
        if cid not in packet_ids:
            out.append(f"binds {cid}, which is not in the evidence packet")
        elif cid not in allowed_claim_ids:
            out.append(f"binds {cid}, which was not among the claims provided for repair")
    # No new number: every quantity in the repaired block must already exist
    # in the frozen draft or in a packet numeric claim.
    counts = numeric.count_units_of(packet)
    known = list(numeric.extract_mentions(body, counts))
    for c in packet.numeric_claims:
        known.extend(numeric.claim_mentions(c, counts))
        if c.frequency:
            known.extend(numeric.extract_mentions(c.frequency, counts))
    for text in _texts_of(after):
        unreadable: list = []
        found = numeric.extract_mentions(text, counts, unreadable)
        out.extend(f"introduces quantity {bad.raw!r} in a form the numeric check does not read" for bad in unreadable)
        for q in found:
            if not any(numeric.mentions_compatible(q, k) for k in known):
                out.append(f"introduces quantity {q.raw!r} absent from the draft and the packet")
    return out


def _text_present(raw: dict, text40: str) -> bool:
    """Did an item with this text[:40] survive in ANY field (i.e. was it
    relocated rather than deleted)?"""
    return any(k[2] == text40 for k in _items_of(raw) if k[1] in ITEM_FIELDS)


def _survived_repair(key: tuple, blob: str, a_items: dict[tuple, str], b_items: dict[tuple, str], after: dict) -> bool:
    """Did a FAILING item survive the repair — as itself, relocated, or
    rephrased in place?

    Item identity elsewhere is ``text[:40]``, which is exactly right for a
    relocation or a rebinding (the text does not move) and exactly wrong for
    a REPHRASE. Conjunction fidelity ("the packet joins these with OR") and a
    dropped negation have no non-textual remedy: the words must change, and
    the change lands in the first clause. Byte identity therefore reported
    the intended repair as a deletion (2026-09-07, frostbite E01.c11).

    Admitting a rephrase opens no unchecked path: the replacement's text is
    held to the FULL semantic validator (`accept_clinical_summary`) against
    its bound claim, the same gate that flagged the defect and that every
    first-attempt item passes. This check is only about content SURVIVING.

    So a replacement counts only if the repair actually introduced it — an
    item this block did not already contain — in the SAME entry, binding at
    least one of the original's claims. A pre-existing sibling that happens
    to share a binding does not absolve a deletion.
    """
    if key in a_items or _text_present(after, key[2]):
        return True
    ids = set(json.loads(blob).get("claim_ids") or [])
    if not ids:
        return False
    carried_over = set(b_items.values())
    for a_key, a_blob in a_items.items():
        if a_key[0] != key[0] or a_key[1] not in ITEM_FIELDS:
            continue
        if a_key in b_items or a_blob in carried_over:
            continue  # an item that was already there, not this one's replacement
        if ids & set(json.loads(a_blob).get("claim_ids") or []):
            return True
    return False


def _texts_of(raw: dict) -> list[str]:
    out = []
    for e in raw.get("entries") or []:
        for fld in ITEM_FIELDS:
            for it in e.get(fld) or []:
                out.extend(str(x) for x in (it.get("text"), it.get("qualifier")) if x)
        for med in e.get("medications") or []:
            for reg in med.get("regimens") or []:
                out.extend(str(x) for x in (reg.get("dose"), reg.get("frequency"), reg.get("qualifier")) if x)
    return out


# ---------------------------------------------------------------- the call


@dataclass
class RepairOutcome:
    summary: dict | None  # validated block, or None
    raw: object = None  # what the model returned
    usage: list[StageUsage] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    invariant_problems: list[str] = field(default_factory=list)
    input: RepairInput | None = None


def run_summary_repair(
    topic: Topic,
    body: str,
    packet: EvidencePacket,
    raw_summary: dict,
    problems: list[str],
    client,
    model: str,
    prompt_template: str,
    max_output_tokens: int = 12_000,
) -> RepairOutcome:
    """ONE structured-output call on the production writer model that returns
    a corrected `clinical_summary` only. The chapter is frozen: it is sent as
    context and never returned. No retry here — failure falls back to the
    caller's existing full writer retry."""
    req = build_repair_input(topic, body, packet, raw_summary, problems, prompt_template)
    raw, usage = client.respond_json(
        model=model,
        instructions=req.instructions,
        input_text=req.input_text,
        max_output_tokens=max_output_tokens,
        schema_name="clinical_summary_repair",
        schema=_REPAIR_SCHEMA,
    )
    proposed = raw.get("clinical_summary") if isinstance(raw, dict) else None
    invariants = repair_invariant_problems(raw_summary, proposed, packet, body, problems, set(req.relevant_claim_ids))
    block, after = accept_clinical_summary(proposed, packet, body)
    if block is None and not after:
        after = ["repair returned no clinical_summary"]
    ok = block is not None and not after and not invariants
    return RepairOutcome(
        summary=block if ok else None, raw=proposed, usage=[usage], problems=after,
        invariant_problems=invariants, input=req,
    )
