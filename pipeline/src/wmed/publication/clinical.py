"""Deterministic validation of the structured clinical summary.

The block is a VIEW of the frozen evidence packet. These checks are the floor
under the verifier: anything a packet's own machine-readable fields are
sufficient to reject is rejected here, in code, before any model reads the
chapter and again at the publication gate against the digest-bound packet.

Rule families (docs/structured-clinical-summary.md §5, refined 2026-09-04):

  V  structure and binding      ids resolve, sources derived, doses covered
  E  evidence-role compatibility what KIND of claim may anchor what kind of item
                                 (evacuation criteria: explicit disposition only)
  R  recommendation status       superseded / against / conflicting / unset
  Q  qualifier hygiene           clinical text only, never block mechanics

What is deliberately NOT decided here: whether an item is FAITHFUL to its
claim in any sense the fingerprint cannot see. That is the verifier's job and
the reason it still reads the block.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from wmed.models.clinical import (
    ITEM_FIELDS,
    ClinicalEntry,
    ClinicalSummary,
    DoseRegimen,
    MedicationEntry,
    StructuredClaim,
    Urgency,
)
from wmed.models.evidence import (
    Claim,
    ClaimCategory,
    EvidencePacket,
    MechanisticClaim,
    NumericClaim,
    NumericClaimType,
    RecommendationStatus,
)
from wmed.models.source import EvidenceRole
from wmed.publication import numeric
from wmed.publication.semantics import (
    STRONG_OVERLAP,
    _tokens,
    compare_semantics,
    has_negation,
    match_window,
    risk_strata,
)

CLINICAL_SUMMARY_KEY = "clinical_summary"

_CITE_RE = re.compile(r"\[@([a-z0-9][a-z0-9-]*)\]")
_FS_HEADING_RE = re.compile(r"^##\s+30[-\s]second field summary\s*$", re.I | re.M)
_NEXT_H2_RE = re.compile(r"^##\s+", re.M)
_BOLD_LABEL_RE = re.compile(r"^\s*[-*]\s+\*\*(.+?):\*\*", re.M)

# ---------------------------------------------------------------------------
# E-rules: which packet claims may ANCHOR which item kind. An item needs at
# least one anchor; further claim ids may accompany it as context. No rule
# here is stricter than the packet's own vocabulary (ClaimCategory,
# NumericClaimType, EvidenceRole) can express.
# ---------------------------------------------------------------------------

DOSE_TYPES = frozenset({NumericClaimType.MEDICATION_DOSE, NumericClaimType.MEDICATION_CONCENTRATION})
ACTION_CATEGORIES = frozenset({ClaimCategory.TREATMENT, ClaimCategory.EVACUATION, ClaimCategory.PREVENTION})

ANCHOR_CATEGORIES: dict[str, frozenset[ClaimCategory]] = {
    "diagnostic_clues": frozenset({ClaimCategory.DIAGNOSIS}),
    "immediate_actions": ACTION_CATEGORIES,
    # evacuation_criteria: see `_is_evacuation_anchor` — an `evacuation` claim
    # is explicit; a `treatment` claim anchors only when its own text states a
    # descent / evacuation / escalation / transfer / disposition decision.
    "evacuation_criteria": frozenset({ClaimCategory.EVACUATION}),
    "treatment_targets": frozenset({ClaimCategory.TREATMENT}),
    # contraindications / warnings: see `_is_caution_anchor`
    "contraindications": frozenset(),
    "warnings": frozenset(),
}
#: Claim kinds that may anchor an evacuation criterion ONLY when the claim's
#: own text connects them to a disposition decision (`states_disposition`).
EVACUATION_CONDITIONAL_CATEGORIES = frozenset({ClaimCategory.TREATMENT})
EVACUATION_CONDITIONAL_NUMERIC_TYPES = frozenset(
    {
        NumericClaimType.TIMING_CRITERION,
        NumericClaimType.RESUSCITATION_CRITERION,
        NumericClaimType.OXYGEN_TARGET,
        NumericClaimType.TEMPERATURE,
        NumericClaimType.DIAGNOSTIC_THRESHOLD,
    }
)
ANCHOR_NUMERIC_TYPES: dict[str, frozenset[NumericClaimType]] = {
    "diagnostic_clues": frozenset({NumericClaimType.DIAGNOSTIC_THRESHOLD}),
    "immediate_actions": frozenset(
        {
            NumericClaimType.RESUSCITATION_CRITERION,
            NumericClaimType.TIMING_CRITERION,
            NumericClaimType.EVACUATION_THRESHOLD,
            NumericClaimType.OXYGEN_TARGET,
            NumericClaimType.FLUID_VOLUME,
            NumericClaimType.MEDICATION_DOSE,
        }
    ),
    # Only the explicit type. A physiologic threshold (oxygen target,
    # temperature, diagnostic threshold) or a timing / resuscitation criterion
    # may anchor an evacuation criterion ONLY when the claim itself ties the
    # threshold to descent / evacuation / escalation / transfer / disposition
    # (`_is_evacuation_anchor`). "Target SpO₂ > 90 %" is a treatment target; it
    # never becomes "evacuate below 90 %" by inference. Tightened 2026-09-04.
    "evacuation_criteria": frozenset({NumericClaimType.EVACUATION_THRESHOLD}),
    "treatment_targets": frozenset(
        {
            NumericClaimType.OXYGEN_TARGET,
            NumericClaimType.TEMPERATURE,
            NumericClaimType.PRESSURE,
            NumericClaimType.FLUID_VOLUME,
            NumericClaimType.MEDICATION_CONCENTRATION,
            NumericClaimType.DIAGNOSTIC_THRESHOLD,
            NumericClaimType.TIMING_CRITERION,
            NumericClaimType.RESUSCITATION_CRITERION,
            NumericClaimType.DURATION,
        }
    ),
    "contraindications": frozenset(),
    "warnings": frozenset(),
}
ROLE_CATEGORIES = frozenset({ClaimCategory.TREATMENT, ClaimCategory.PREVENTION})
URGENCY_CATEGORIES = frozenset({ClaimCategory.EVACUATION, ClaimCategory.TREATMENT, ClaimCategory.DIAGNOSIS})
URGENCY_NUMERIC_TYPES = frozenset(
    {
        NumericClaimType.EVACUATION_THRESHOLD,
        NumericClaimType.RESUSCITATION_CRITERION,
        NumericClaimType.TIMING_CRITERION,
    }
)

#: Item kinds that are ACTIVE instructions: their anchors must be CURRENT.
ACTIVE_FIELDS = frozenset({"immediate_actions", "evacuation_criteria", "treatment_targets"})
#: The only item kinds a SUPERSEDED or AGAINST claim may appear in at all.
CAUTION_FIELDS = frozenset({"contraindications", "warnings"})

RETIRED = frozenset({RecommendationStatus.SUPERSEDED, RecommendationStatus.AGAINST})


@dataclass(frozen=True)
class Resolved:
    """One packet claim, whatever model it lives in."""

    id: str
    kind: str  # "claim" | "numeric" | "mechanistic"
    text: str
    source_ids: tuple[str, ...]
    category: ClaimCategory | None
    numeric_type: NumericClaimType | None
    recommendation: RecommendationStatus | None
    drug: str | None
    numeric: NumericClaim | None
    recommendation_source_ids: tuple[str, ...] = ()


class PacketIndex:
    """Claim lookup plus the source-role table, built once per validation."""

    def __init__(self, packet: EvidencePacket):
        self.packet = packet
        self.by_id: dict[str, Resolved] = {}
        for c in packet.claims:
            self.by_id[c.id] = Resolved(
                c.id, "claim", c.claim, tuple(c.source_ids), c.category, None, c.recommendation, None, None,
                tuple(c.recommendation_source_ids),
            )
        for n in packet.numeric_claims:
            self.by_id[n.claim_id] = Resolved(
                n.claim_id, "numeric", n.statement, tuple(n.source_ids), None, n.type,
                n.recommendation, n.drug, n, tuple(n.recommendation_source_ids),
            )
        for m in packet.mechanistic_claims:
            self.by_id[m.id] = Resolved(
                m.id, "mechanistic", m.claim, tuple(m.source_ids), None, None, None, None, None
            )
        self.safety_sources = {
            s.source_id for s in packet.sources if EvidenceRole.PRESCRIBING_SAFETY in s.evidence_roles
        }
        self.count_units = numeric.count_units_of(packet)

    def get(self, cid: str) -> Resolved | None:
        return self.by_id.get(cid)

    def sources_of(self, claim_ids: list[str]) -> list[str]:
        out: list[str] = []
        for cid in claim_ids:
            r = self.by_id.get(cid)
            if r is None:
                continue
            for sid in r.source_ids:
                if sid not in out:
                    out.append(sid)
        return out


# ---------------------------------------------------------------------------
# Derivation: source ids are computed, never authored
# ---------------------------------------------------------------------------


#: The site's rule (site/src/lib/remark-structure.mjs): a depth-2 heading whose
#: PLAIN text is "30-second field summary" (emphasis markers do not count).
_FIELD_SUMMARY_HEADING_RE = re.compile(
    r"^##[ \t]+(?:\*\*|__|\*|_)?30[-\s]second field summary(?:\*\*|__|\*|_)?[ \t]*$", re.IGNORECASE | re.MULTILINE
)
#: ...and the section ends at the next heading of depth <= 2, as on the site.
_SECTION_END_RE = re.compile(r"^#{1,2}[ \t]", re.MULTILINE)
#: Instruction verbs. A clause is also examined whenever it holds a number (a
#: split-off "hyperbaric referral within 6 hours" has no verb). Review of
#: d6aa0097 finding 5: the first list missed maintain/target/immerse/control and
#: others, and their numbers went unchecked.
_ACTION_RE = re.compile(
    r"\b(?:give|administer|start|stop|repeat|re-?examine|reassess|monitor|check|evacuate|descend|avoid|do not|don't|"
    r"never|consider|keep|remove|apply|call|transport|treat|withhold|limit|use|begin|continue|perform|assess\w*|"
    r"maintain|target|immerse|control|rewarm|warm|cool|splint|elevate|place|insulate|establish|measure|protect|"
    r"obtain|resuscitate|locate|observe|pack|irrigate|immobili[sz]e|restrict|ventilate|intubate|refer|"
    r"titrate|infuse|insert|request|arrange|prepare|ensure|seek|stabili[sz]e|position|cover|dress)\b",
    re.IGNORECASE,
)
_LOST_STOP = frozenset("the a an and or of to in for with by on at as is are be was were that this it its from "
                       "than into within should may can if when not".split())
#: A prohibition in the prose ("Do not give aspirin") whose nearest structured
#: item carries no negation at all is reported (finding 7). One direction only:
#: the page shows the structured item, so the risk is a prose prohibition the
#: structured summary lost; the item side accepts any negating word, so "avoid
#: X" vs "do not X" is not flagged (re-review of 704586ce: the two-way signal
#: was all noise on the corpus).
_PROSE_NEGATION_RE = re.compile(r"\b(?:not|never|don't|do\s+not|avoid)\b", re.IGNORECASE)
_ITEM_NEGATION_RE = re.compile(r"\b(?:not|never|don't|no|avoid|without|withhold|contraindicated|against)\b",
                               re.IGNORECASE)
#: A number with its unit. An identifier's number after LETTER-hyphen
#: ("CRASH-2") is skipped; a range's upper bound after DIGIT-hyphen ("37-39 °C")
#: is read. A year-like number is a quantity only when a unit follows ("2000 mL").
_QTY_RE = re.compile(r"(?<![A-Za-z]-)(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*"
                     r"(%|°\s*[cf]\b|[a-zµ]+(?:/[a-zµ]+)*)?", re.IGNORECASE)
_YEAR_RE = re.compile(r"^(?:19|20)\d\d$")
_UNIT_WORDS = {"hours": "h", "hour": "h", "hrs": "h", "hr": "h", "minutes": "min", "minute": "min", "mins": "min",
               "days": "day", "d": "day", "seconds": "s", "sec": "s", "litres": "l", "liters": "l", "litre": "l",
               "liter": "l", "°c": "°c", "°f": "°f"}
_NOT_UNITS = frozenset("to and or of the in at for with every per mg/kg".split()[:-1])


def _norm_unit(u: str) -> str:
    u = (u or "").lower().replace(" ", "")
    parts = [_UNIT_WORDS.get(p, p) for p in u.split("/")]
    return "/".join(parts)


def _quantities(text: str) -> set[tuple[str, str]]:
    """(number, unit) pairs: "15 mL/kg" is not "15 minutes"; "6 h" is "6 hours";
    "mg/kg per day" is "mg/kg/day"; "1,000 mg" is "1000 mg"."""
    text = re.sub(r"\s+per\s+", "/", text)
    out = set()
    for n, u in _QTY_RE.findall(text):
        unit = "" if (u or "").lower() in _NOT_UNITS else _norm_unit(u)
        if _YEAR_RE.match(n) and not unit:
            continue
        if _YEAR_RE.match(n) and unit.isalpha() and unit not in _KNOWN_QTY_UNITS:
            continue  # "2005 ICAR": a year, not a quantity
        out.add((n.replace(",", ""), unit))
    return out


_KNOWN_QTY_UNITS = frozenset("ml l dl mg g kg mcg µg ug iu units unit mmol meq m km ft mmhg h min s day kcal j".split())


def _missing_quantities(line: str, items: list[str]) -> list[str]:
    """Quantities of the prose found in NO structured item (with its unit). The
    nearest item by words is often not where a regimen states its numbers
    (re-review of 704586ce), so every item counts."""
    have: set[tuple[str, str]] = set()
    for it in items:
        have |= _quantities(it)
    have_numbers = {n for n, _ in have}
    # Same number and same base unit ("100 mL" / "100 mL per bolus"); "15 mL/kg"
    # is still not "15 min", nor "1 mg" "1 g".
    have_base = {(n, u.split("/")[0]) for n, u in have}
    out = []
    for n, u in sorted(_quantities(line)):
        if (n, u) in have or (not u and n in have_numbers) or (u and "/" not in u and (n, u) in have_base):
            continue
        out.append(f"{n} {u}".strip())
    return out


#: A leading label ("First actions:", "Post-thaw care:") and a leading
#: attribution ("the 2023 Brain Trauma Foundation guideline recommends",
#: "WMS advises", "whereas 2024 UK grassroots-sport guidance advises") carry no
#: instruction; they lowered the word overlap on 14 of the 31 corpus flags
#: (advisory evaluation 2026-10-08). Stripped before comparison only, and only
#: when the prefix cannot itself be an instruction (review of efc84bfa: a label
#: rule of "anything before a colon" hid "Remove the tourniquet: keep warm"):
#: a label is at most five words with no instruction verb and no number; an
#: attribution is an issuer (capitalised or a year), optionally a word from a
#: closed list, then a document noun and a reporting verb, case-sensitive
#: except for those keywords, and holds no instruction verb.
_LEADING_LABEL_RE = re.compile(r"^\s*([A-Z][\w'’ -]{0,60}?):\s+")
_ATTRIBUTION_RE = re.compile(
    r"^\s*(?:(?i:whereas|and|but)\s+)?(?:(?i:the)\s+)?(?:\d{4}\s+)?(?:[A-Z][\w/&-]*\s+){0,6}?"
    r"(?:(?:grassroots-sport|clinical|practice|consensus|current|updated|international|national|joint|"
    r"position|expert)\s+){0,2}"
    r"(?i:guideline|guidance|review|consensus|statement|label|society|commission|recommendations?|wms|icar[\w/]*)"
    r"\s+(?i:recommends|advises|suggests|states|gives|specifies|describes)\s+")


def _strip_framing(text: str) -> str:
    m = _LEADING_LABEL_RE.match(text)
    if m and len(m.group(1).split()) <= 5 and not _ACTION_RE.search(m.group(1)) and not re.search(r"\d", m.group(1)):
        text = text[m.end():]
    m = _ATTRIBUTION_RE.match(text)
    if m and not _ACTION_RE.search(m.group(0)):
        text = text[m.end():]
    return text


def _lost_words(text: str) -> set[str]:
    def stem(w: str) -> str:
        # Plural and verb forms ("administer"/"administered", "monitoring").
        for suffix in ("ing", "ed"):
            if len(w) > 6 and w.endswith(suffix):
                return w[: -len(suffix)]
        return w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w

    return {stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) >= 3 and w not in _LOST_STOP}


def lost_field_summary_instructions(summary: ClinicalSummary, body: str, *, threshold: float = 0.6) -> list[dict]:
    """Issue #84 (1): actionable prose Field-Summary lines that the rendered
    page will NOT show.

    The site removes the markdown "30-second field summary" whenever the
    chapter has a structured `clinical_summary` (site/src/lib/remark-structure.mjs),
    so an instruction that exists only in that prose never reaches readers
    (2026-09-30: diving's "repeat neurological examinations"). For each
    actionable prose line, the structured item sharing the most content words
    is found; below `threshold`, or when a number in the line appears in no
    structured item, the line is reported with that nearest item and its claim
    bindings. LEXICAL: a reported line may be represented in other words, and an
    unreported one may still differ in meaning — a reviewer decides.
    """
    m = _FIELD_SUMMARY_HEADING_RE.search(body or "")
    if m is None:
        return []
    rest = body[m.end():]
    nxt = _SECTION_END_RE.search(rest)
    prose = rest[: nxt.start()] if nxt else rest
    items: list[tuple[str, list[str], str]] = []  # (text, claim ids, where)
    for entry in summary.entries:
        for field in ("diagnostic_clues", "immediate_actions", "evacuation_criteria", "treatment_targets",
                      "contraindications", "warnings"):
            for c in getattr(entry, field):
                items.append((f"{c.text} {c.qualifier or ''}", list(c.claim_ids), f"{entry.id} {field}"))
        for med in entry.medications:
            for reg in med.regimens:
                txt = " ".join(x for x in (med.drug, reg.dose, reg.route or "", reg.frequency or "", reg.qualifier or "",
                                           reg.population or "", reg.indication) if x)
                items.append((txt, [reg.numeric_claim_id, *reg.supporting_claim_ids], f"{entry.id} medication"))
    out: list[dict] = []
    lines: list[tuple[str, bool]] = []  # (clause, negated by its own words or earlier in its line)
    for raw in re.split(r"\n\s*[-*+]\s+|\n{2,}|(?<=[.!?])\s+(?=[A-Z])", prose):
        line = re.sub(r"\[@[^\]]+\]", "", raw).replace("**", "").strip(" -*\n")
        # A compound line ("Immobilize, avoid …, place …") is several
        # instructions; each clause is compared on its own.
        carry = ""
        for c in re.split(r";|,(?=\s+(?:and\s+)?[a-z]+\b)|\b(and)\b(?=\s+[a-z]+\s)", line):
            c = f"{carry} {(c or '').strip()}".strip()
            if not c:
                continue
            if len(_lost_words(c)) < 2:  # "Perform" of "Perform and repeat …" joins the next clause
                carry = c
                continue
            carry = ""
            # A clause's OWN negation only; carrying "not" into later clauses
            # flagged 20+ benign clauses on the published corpus.
            lines.append((c, bool(_PROSE_NEGATION_RE.search(c))))
        if carry:
            lines.append((carry, bool(_PROSE_NEGATION_RE.search(carry))))
    for line, negated in lines:
        if not line or not (_ACTION_RE.search(line) or re.search(r"\d", line)):
            continue
        words = _lost_words(_strip_framing(line))
        if not words:
            continue
        best, best_item = 0.0, None
        for item in items:
            score = len(words & _lost_words(item[0])) / len(words)
            if score > best:
                best, best_item = score, item
        # Quantities with their units, against every structured item (finding 6:
        # "Give 15 mL/kg" was cleared by "Reassess every 15 minutes").
        missing_numbers = _missing_quantities(line, [it[0] for it in items])
        negation_differs = bool(best_item) and negated and not _ITEM_NEGATION_RE.search(best_item[0])
        if best < threshold or missing_numbers or negation_differs:
            out.append({
                "prose": line[:300],
                "nearest_structured": (best_item[0].strip()[:200] if best_item else None),
                "nearest_where": best_item[2] if best_item else None,
                "nearest_claim_ids": best_item[1] if best_item else [],
                "overlap": round(best, 2),
                "numbers_not_in_structured": missing_numbers,
                "negation_differs": negation_differs,
            })
    return out


def hybrid_regimen_advisories(summary: ClinicalSummary, packet: EvidencePacket) -> list[str]:
    """Issue #84 (2): regimens assembled from claims that share no source.

    Supporting claims may legitimately complete a regimen from another source
    (`test_clinical_summary.py`: the FabAV interval and count), so this is an
    ADVISORY for the reviewer, never a refusal: no single source is shown to
    state the whole regimen, and the reviewer should confirm one does, or that
    the combination is stated with attribution. Lexical/structural only.
    """
    idx = PacketIndex(packet)
    out: list[str] = []
    for entry in summary.entries:
        for med in entry.medications:
            for reg in med.regimens:
                ids = [reg.numeric_claim_id, *reg.supporting_claim_ids]
                if len(ids) < 2:
                    continue
                per = {cid: set(idx.by_id[cid].source_ids) for cid in ids if cid in idx.by_id}
                if len(per) < 2 or set.intersection(*per.values()):
                    continue
                rendered = " ".join(x for x in (med.drug, reg.dose, reg.route or "", reg.frequency or "",
                                                 f"[{reg.qualifier}]" if reg.qualifier else "") if x)
                comps = []
                for cid in per:
                    n = idx.by_id[cid].numeric
                    attrs = {k: getattr(n, k, None) for k in ("value", "unit", "route", "frequency", "population",
                                                               "indication")} if n is not None else {}
                    shown = ", ".join(f"{k}={v!r}" for k, v in attrs.items() if v not in (None, ""))
                    comps.append(f"{cid} [{'/'.join(sorted(per[cid]))}] {shown}")
                out.append(f"{med.drug}: rendered regimen {rendered!r} is bound to claims with no common source — "
                           + "; ".join(comps)
                           + ". No single source is shown to state this combination: confirm one does, or state the "
                             "synthesis with attribution (not by itself an error)")
    return out


def derive_source_ids(summary: ClinicalSummary, packet: EvidencePacket) -> ClinicalSummary:
    """Return a copy whose every `source_ids` is the union of its claims'
    sources. `display_source_ids` is left as supplied (and validated below).
    Unknown claim ids contribute nothing; validation reports them."""
    idx = PacketIndex(packet)
    data = summary.model_dump(mode="json")
    for entry in data["entries"]:
        for field in ITEM_FIELDS:
            for item in entry[field]:
                item["source_ids"] = idx.sources_of(item["claim_ids"])
        for med in entry["medications"]:
            for reg in med["regimens"]:
                reg["source_ids"] = idx.sources_of([reg["numeric_claim_id"], *reg.get("supporting_claim_ids", [])])
    return ClinicalSummary.model_validate(data)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def _status(r: Resolved) -> RecommendationStatus | None:
    """A status counts only when it is evidence-bound: read from a non-empty
    subset of the claim's own sources. The packet model refuses anything else
    at load; this is the gate's own restatement so a status can never be
    honoured on trust."""
    if r.recommendation is None:
        return None
    prov = set(r.recommendation_source_ids)
    if not prov or not prov <= set(r.source_ids):
        return None
    return r.recommendation


def _is_caution_anchor(r: Resolved, idx: PacketIndex, *, field: str) -> bool:
    """E-rule for cautions.

    contraindications: a recommendation AGAINST, or a CURRENT claim whose
                       status was read from a prescribing-safety (drug label)
                       source.
    warnings:          any claim that carries a recommendation status at all
                       (guidance, whatever its direction — superseded and
                       against guidance belongs here).
    An unset status can anchor neither, label-backed or not: a caution the
    page shows is active guidance, and the packet has not said it is guidance
    until a status is bound to the source it was read from. Tightened
    2026-09-05; a label source used to bypass the status requirement.
    """
    st = _status(r)
    if st is None:
        return False
    if field == "contraindications":
        if st is RecommendationStatus.AGAINST:
            return True
        label_provenance = any(sid in idx.safety_sources for sid in r.recommendation_source_ids)
        return st is RecommendationStatus.CURRENT and label_provenance
    return True


# ---------------------------------------------------------------------------
# Evacuation anchors. A criterion that moves a patient may rest only on a
# claim that is ITSELF about moving the patient. The packet's own vocabulary
# says so for `evacuation` claims and `evacuation_threshold` numbers; any
# other candidate must state the decision in its own words. The deterministic
# proxy is lexical and narrow — a disposition term AND a directive or
# conditional cue in the same claim — and it fails closed: a claim that only
# mentions descent in passing ("maintain SpO₂ during descent") is refused, and
# the verifier's W1 still judges the ones that pass.
# ---------------------------------------------------------------------------

_DISPOSITION_RE = re.compile(
    r"\b(descen(?:d|ds|ded|ding|t)|evacuat\w*|escalat\w*|transfer\w*|disposition|"
    r"hospital\w*|admit\w*|admission|discharg\w*|transport\w*|relocat\w*|"
    r"(?:higher|definitive) level of care|definitive care)\b",
    re.I,
)
_DIRECTIVE_RE = re.compile(
    r"\b(should|must|warrant\w*|indicat\w*|requir\w*|prompt\w*|mandat\w*|need\w*|"
    r"consider\w*|if|when|unless|until|despite|fail\w*|persist\w*|remain\w*|worsen\w*|"
    r"not improv\w*|refractory|initiat\w*|begin\w*)\b",
    re.I,
)


def states_disposition(text: str) -> bool:
    """Does this claim, in its own words, connect to a descent / evacuation /
    escalation / transfer / disposition decision? Both a disposition term and
    an action or condition cue must be present; either alone is not enough."""
    return bool(_DISPOSITION_RE.search(text) and _DIRECTIVE_RE.search(text))


def _is_evacuation_anchor(r: Resolved) -> bool:
    if r.kind == "claim":
        if r.category is ClaimCategory.EVACUATION:
            return True
        return r.category in EVACUATION_CONDITIONAL_CATEGORIES and states_disposition(r.text)
    if r.kind == "numeric":
        if r.numeric_type is NumericClaimType.EVACUATION_THRESHOLD:
            return True
        return r.numeric_type in EVACUATION_CONDITIONAL_NUMERIC_TYPES and states_disposition(r.text)
    return False


# ---------------------------------------------------------------------------
# `qualifier` is clinician-facing text: a condition, restriction, population,
# timing, severity or prerequisite that changes when or how the item applies.
# It renders on the page beside the item, so text about the block's own
# mechanics — what it renders, which claim it chose, ids, citations, the
# validator — must never reach it. This is a narrow lexical refusal for the
# obvious forms, not a classifier; ordinary clinical words ("evidence of
# shock", "claim" in no meta sense) are deliberately left alone.
# ---------------------------------------------------------------------------

_META_QUALIFIER_RES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\brender(?:s|ed|ing)?\b", re.I), "talks about rendering"),
    (re.compile(r"\bthis (?:item|claim|summary|block|entry|regimen|line)\b", re.I), "refers to the item itself"),
    (re.compile(r"\bthe (?:structured summary|structured block|summary block|block|summary|validator|verifier|packet|pipeline)\b", re.I),
     "refers to the structured summary or the pipeline"),
    (re.compile(r"\b(?:claim|source|packet)[- ]ids?\b", re.I), "refers to claim or source ids"),
    (re.compile(r"\bclaims? (?:[A-Z]+-?\d+|gap-[a-z0-9-]+|mech-[a-z0-9-]+)\b"), "refers to a packet claim by id"),
    (re.compile(r"\b(?:gap|mech)-[a-z0-9]+(?:-[a-z0-9]+)+\b"), "refers to a packet claim by id"),
    (re.compile(r"\bcit(?:ation|ations|ed|es|e|ing)\b", re.I), "talks about citations"),
    (re.compile(r"\b(?:validator|verifier|provenance|evidence packet)\b", re.I), "talks about the pipeline"),
    (re.compile(r"\bclauses?\b", re.I), "talks about claim clauses"),
    (re.compile(r"\b(?:included|selected|chosen|omitted|bound) (?:because|since|to|as)\b", re.I),
     "explains why the item was included"),
)
_ID_TOKEN_RE = re.compile(r"\b[A-Za-z]{1,4}-?\d{1,4}\b")


def meta_qualifier_problems(qualifier: str | None, packet_claim_ids=()) -> list[str]:
    """Reasons a qualifier is implementation or provenance text rather than
    a clinical condition. Empty when it reads as clinical text. A bare token
    that equals one of THIS packet's claim ids ("C18 also states…") counts as
    an id reference; "N95" in a packet with no claim N95 does not."""
    if not qualifier or not qualifier.strip():
        return []
    reasons: list[str] = []
    for rx, why in _META_QUALIFIER_RES:
        if rx.search(qualifier):
            reasons.append(why)
    ids = set(packet_claim_ids)
    if ids and any(tok in ids for tok in _ID_TOKEN_RE.findall(qualifier)):
        reasons.append("refers to a packet claim by id")
    # de-duplicate, keep order
    return list(dict.fromkeys(reasons))


_QUALIFIER_CONTRACT = (
    "a qualifier is a clinical condition, restriction, population, timing, severity or "
    "prerequisite that changes when or how the recommendation applies"
)


def _check_qualifier(where: str, qualifier: str | None, idx: PacketIndex, problems: list[str]) -> None:
    for why in meta_qualifier_problems(qualifier, idx.by_id.keys()):
        problems.append(f"{where}: qualifier {qualifier!r} is not clinical text ({why}); {_QUALIFIER_CONTRACT}")


def _is_anchor(r: Resolved, idx: PacketIndex, *, field: str) -> bool:
    if field in CAUTION_FIELDS:
        return _is_caution_anchor(r, idx, field=field)
    if field == "evacuation_criteria":
        return _is_evacuation_anchor(r)
    if r.kind == "claim":
        return r.category in ANCHOR_CATEGORIES[field]
    if r.kind == "numeric":
        return r.numeric_type in ANCHOR_NUMERIC_TYPES[field]
    return False


def _check_item(
    where: str, field: str, item: StructuredClaim, idx: PacketIndex, problems: list[str]
) -> None:
    resolved: list[Resolved] = []
    for cid in item.claim_ids:
        r = idx.get(cid)
        if r is None:
            problems.append(f"{where}: claim id {cid!r} is not in the evidence packet")  # V2
        else:
            resolved.append(r)
    if not resolved:
        return
    # V3 sources derived and complete; display is a subset.
    expected = idx.sources_of(item.claim_ids)
    if list(item.source_ids) != expected:
        problems.append(
            f"{where}: source_ids {list(item.source_ids)} are not the derived evidence context "
            f"{expected}; sources are computed from claim_ids, never authored"
        )
    extra_display = set(item.display_source_ids) - set(expected)
    if extra_display:
        problems.append(f"{where}: display_source_ids {sorted(extra_display)} are not among its sources")
    # E: at least one anchor of the right kind.
    if not any(_is_anchor(r, idx, field=field) for r in resolved):
        hint = (
            "; an evacuation criterion needs an evacuation claim / evacuation_threshold, or a claim "
            "whose own text ties the threshold to descent, evacuation, escalation, transfer or disposition"
            if field == "evacuation_criteria"
            else ""
        )
        problems.append(
            f"{where}: none of {list(item.claim_ids)} can anchor a {field.replace('_', ' ')} item "
            f"({', '.join(_describe(r) for r in resolved)}){hint}"
        )
    # Q: the qualifier is clinical text, never block mechanics.
    _check_qualifier(where, item.qualifier, idx, problems)
    # R1: retired guidance only in cautions.
    if field not in CAUTION_FIELDS:
        for r in resolved:
            if _status(r) in RETIRED:
                problems.append(
                    f"{where}: {r.id} is a {_status(r).value} recommendation and may not support "
                    f"a {field.replace('_', ' ')} item"
                )
    # R2: active instructions need CURRENT anchors; unset is not current.
    if field in ACTIVE_FIELDS:
        anchors = [r for r in resolved if _is_anchor(r, idx, field=field)]
        if anchors and not any(_status(r) is RecommendationStatus.CURRENT for r in anchors):
            problems.append(
                f"{where}: no anchoring claim is marked recommendation=current "
                f"({', '.join(f'{r.id}={_status(r).value if _status(r) else 'unset'}' for r in anchors)})"
            )
    # R3: conflicting guidance must be qualified.
    if any(_status(r) is RecommendationStatus.CONFLICTING for r in resolved) and not (item.qualifier or "").strip():
        problems.append(f"{where}: references conflicting guidance and carries no qualifier")
    # V5: high-risk quantities in the text must be covered by a referenced numeric claim.
    _check_quantities(where, item.text + (f" {item.qualifier}" if item.qualifier else ""), resolved, idx, problems)
    # V7: semantic fingerprint against each referenced claim, fail-closed.
    subjects = set().union(*(_content_tokens(r.drug) for r in resolved if r.drug)) if resolved else set()
    for r in resolved:
        for d in _semantic_problems(r, item.text, item.qualifier, idx, subjects):
            problems.append(f"{where}: {d}")


_CLAUSE_SPLIT = re.compile(r";|\bbut\b|\bwhereas\b|\balthough\b")
#: Second-best clause must trail the best by at least this much to count as
#: "clearly dominant"; closer than this is ambiguous.
_DOMINANCE_MARGIN = 0.15
#: Fraction of an item's content words that must come from the claim for a
#: weakly clause-matched item to be checked against the WHOLE claim instead
#: of being refused outright.
_WHOLE_CLAIM_COVERAGE = 0.6
_POPULATION_RE = re.compile(
    r"\b(adults?|child(?:ren)?|p(?:a)?ediatric|infants?|neonat\w*|pregnan\w*|breastfeed\w*|"
    r"lactat\w*|elderly|older adults?|geriatric)\b",
    re.I,
)
_SEVERITY_RE = re.compile(r"\b(mild|moderate|severe|minimal|critical|life-threatening)\b", re.I)
_DIRECTION_RE = re.compile(
    r"\b(instead of|rather than|preferred|first[- ]line|second[- ]line|alternative|only (?:when|if)|"
    r"no longer|historical\w*|superseded|withdrawn)\b",
    re.I,
)
_TIMING_RE = re.compile(r"\b(within|after|before|until|delay\w*|immediately|early|late)\b", re.I)


def _material_features(clause: str, count_units) -> list[str]:
    """What a clause carries that could change what an item means if the
    clause were dropped: the six dimensions David named."""
    feats = []
    if has_negation(clause):
        feats.append("negation")
    if _POPULATION_RE.search(clause):
        feats.append("population")
    if _SEVERITY_RE.search(clause) or risk_strata(clause):
        feats.append("severity")
    if _DIRECTION_RE.search(clause):
        feats.append("recommendation direction")
    if numeric.extract_mentions(clause, count_units):
        feats.append("dose/quantity")
    elif _TIMING_RE.search(clause):
        feats.append("timing")
    return feats


_TRAILING_PUNCT = re.compile(r"[.,;:!?]+(?=\s|$)")


def _clean(text: str) -> str:
    """The fingerprint tokenizer keeps a trailing period on a word, so
    "envenomation." never matches "envenomation". Strip sentence punctuation
    before any comparison in this module."""
    return _TRAILING_PUNCT.sub("", text)


def _content_tokens(text: str) -> set[str]:
    """Words that identify WHAT a clause is about: alphabetic, not units or
    numbers. Used to decide whether a dropped clause is about the same thing
    as the item."""
    return {t for t in _tokens(_clean(text)) if t.isalpha()}


def _related(clause: str, item_text: str, subjects: set[str] = frozenset()) -> bool:
    """Is a dropped clause about the same thing as the item? Two shared content
    words, one distinctive (≥ 6 letters) shared word, or a mention of the drug
    behind any numeric claim the item cites (`subjects`) — so a clause about
    the item's own drug is never dismissed on a short name."""
    shared = _content_tokens(clause) & _content_tokens(item_text)
    if len(shared) >= 2 or any(len(t) >= 6 for t in shared):
        return True
    return bool(subjects and subjects & _content_tokens(clause))


def _critical(claim_id: str, packet_text: str, item_text: str) -> list[str]:
    return [
        f.detail
        for f in compare_semantics(claim_id, packet_text, item_text, confident=True)
        if getattr(f, "is_critical", False)
    ]


def _rendered(clause: str, others: list[str], item_text: str) -> bool:
    """Does the item carry what makes THIS clause different from the others?
    A clause with no distinctive word (a restatement) counts as rendered."""
    distinct = _content_tokens(clause) - set().union(*(_content_tokens(o) for o in others))
    return not distinct or bool(distinct & _content_tokens(item_text))


_AND_OR_RE = re.compile(r"\band/or\b", re.I)
_OR_RE = re.compile(r"\b(?:and/or|or|either|whichever)\b", re.I)


def conjunction_problems(claim_text: str, item_text: str) -> list[str]:
    """An item that renders a phrase the claim joins with "and/or" must keep
    the disjunction. "Off oxygen and/or vasodilator therapy" covers a patient
    on either; "off oxygen and vasodilator therapy" requires both, which
    narrows who the condition applies to. Checked only when the item actually
    renders the words around the "and/or" (a content word within three words
    on either side), so an item that simply leaves that phrase out is not
    accused of collapsing it. General: nothing here knows any topic."""
    if _OR_RE.search(item_text):
        return []
    item_words = _content_tokens(item_text)
    problems = []
    for m in _AND_OR_RE.finditer(claim_text):
        before = _content_tokens(" ".join(claim_text[: m.start()].split()[-3:]))
        after = _content_tokens(" ".join(claim_text[m.end():].split()[:3]))
        if (before & item_words) and (after & item_words):
            problems.append(
                f"collapses the claim's \"and/or\" ({claim_text[max(0, m.start()-40): m.end()+40].strip()!r}) "
                "into a conjunction; keep \"and/or\" or bind to a narrower claim"
            )
    return problems


def _semantic_problems(
    r: Resolved, item_text: str, qualifier: str | None, idx: PacketIndex, subjects: set[str] = frozenset()
) -> list[str]:
    """V7, fail-closed. An item is short and usually renders ONE clause of a
    compound packet claim, so:

      every clause rendered        → compared against the WHOLE claim
      one clearly dominant clause  → compared against that clause; every
                                     OTHER clause that is about the same thing
                                     and carries a material feature (negation,
                                     population, severity, direction, dose,
                                     timing) must be acknowledged by a
                                     `qualifier`, or the item is refused
      several similar clauses      → refused unless qualified
      no strong clause             → checked against the WHOLE claim when most
                                     of the item's words come from the claim;
                                     otherwise refused as not rendering it

    Silence is never "verified"; the verifier's W1 still reads every item.
    """
    item_text = _clean(item_text)
    with_q = item_text + (f" {_clean(qualifier)}" if qualifier else "")
    claim_text = _clean(r.text)
    conj = [f"meaning differs from {r.id} — {d}" for d in conjunction_problems(claim_text, with_q)]
    return conj + _clause_problems(r, item_text, with_q, claim_text, qualifier, idx, subjects)


def _clause_problems(r, item_text, with_q, claim_text, qualifier, idx, subjects) -> list[str]:
    # Split BEFORE cleaning: the cleaner removes the semicolons the splitter keys on.
    clauses = [_clean(c).strip() for c in _CLAUSE_SPLIT.split(r.text) if _clean(c).strip()] or [claim_text]
    whole = lambda tag="": [f"meaning differs from {r.id}{tag} — {d}" for d in _critical(r.id, claim_text, with_q)]  # noqa: E731
    if len(clauses) == 1:
        return whole()

    scored = [(c, match_window(c, [item_text])[1]) for c in clauses]
    strong = [c for c, sc in scored if sc >= STRONG_OVERLAP]
    if strong and all(_rendered(c, [o for o in clauses if o is not c], item_text) for c in clauses):
        return whole(" (whole claim)")
    ranked = sorted(scored, key=lambda cs: -cs[1])
    (best, s1), s2 = ranked[0], ranked[1][1]
    if s1 >= STRONG_OVERLAP and (s1 - s2 >= _DOMINANCE_MARGIN or len(strong) == 1):
        problems = [f"meaning differs from {r.id} — {d}" for d in _critical(r.id, best, with_q)]
        for clause, sc in ranked[1:]:
            if sc >= STRONG_OVERLAP and _rendered(clause, [o for o in clauses if o is not clause], item_text):
                continue
            feats = _material_features(clause, idx.count_units)
            if feats and _related(clause, item_text, subjects) and not (qualifier or "").strip():
                problems.append(
                    f"renders one clause of {r.id} and silently drops another that carries "
                    f"{', '.join(feats)} ({clause[:90]!r}); add a qualifier or bind to a narrower claim"
                )
        return problems
    if s1 >= STRONG_OVERLAP:
        if not (qualifier or "").strip():
            return [
                f"matches several clauses of {r.id} similarly ({s1:.2f} vs {s2:.2f}); add a qualifier "
                "naming what it renders, or bind to a narrower claim"
            ]
        return [f"meaning differs from {r.id} — {d}" for d in _critical(r.id, " ".join(strong), with_q)]
    item_words = _content_tokens(item_text)
    coverage = len(item_words & _content_tokens(claim_text)) / len(item_words) if item_words else 0.0
    if coverage >= _WHOLE_CLAIM_COVERAGE:
        return whole(" (whole claim)")
    return [
        f"does not render {r.id}: no clause overlaps strongly (best {s1:.2f}) and only "
        f"{coverage:.0%} of its words come from the claim; bind it to the claim it renders"
    ]


def _check_quantities(
    where: str, text: str, resolved: list[Resolved], idx: PacketIndex, problems: list[str]
) -> None:
    malformed: list[numeric.MalformedQuantity] = []
    mentions = numeric.extract_mentions(text, idx.count_units, malformed)
    _malformed_problems(where, malformed, problems)
    if not mentions:
        return
    packet_mentions = [
        m for r in resolved if r.numeric is not None for m in numeric.claim_mentions(r.numeric, idx.count_units)
    ]
    for q in mentions:
        if not any(numeric.mentions_compatible(q, m) for m in packet_mentions):
            problems.append(
                f"{where}: quantity {q.raw!r} is not covered by a referenced numeric claim"
            )


def _malformed_problems(where: str, malformed: list, problems: list[str]) -> None:
    """A dose-like number in a form the checker does not read (".4 mg",
    "1 000 mg", "1,000,5 mg") is refused, never skipped or partly read."""
    for bad in malformed:
        problems.append(f"{where}: quantity {bad.raw!r} is written in a form the numeric check does not read "
                        "(leading decimal point, space or irregular thousands separator); write it plainly")


def regimen_claim_mentions(r: Resolved, count_units: frozenset[str]) -> list:
    """Every quantity a numeric claim asserts FOR A REGIMEN: its value/unit and
    statement (`numeric.claim_mentions`) plus the quantities in its own
    structured `frequency` field. A packet claim stored as value "2", unit
    "vials", frequency "every 6 h for 3 doses" asserts the interval and the
    count as much as the dose — the researcher wrote them into the claim — so
    a regimen bound to it may render them. Nothing outside the bound claim is
    consulted; V4 still refuses a quantity no bound claim asserts."""
    mentions = list(numeric.claim_mentions(r.numeric, count_units))
    if r.numeric.frequency:
        mentions.extend(numeric.extract_mentions(r.numeric.frequency, count_units))
    return mentions


def _regimen_status_problems(
    where: str, r: Resolved, reg: DoseRegimen, problems: list[str], med: MedicationEntry | None = None
) -> None:
    """R1/R2 for any claim a regimen rests on (primary or supporting).

    R2 has one principled exception (2026-09-07): a LABEL-NATIVE regimen — the
    official label's own labeled regimen — carries no recommendation status
    by design, so it may populate a medication only when that medication's
    role rests on a current guideline claim (`role_claim_ids`, checked by
    `_check_role`). The guideline positions the drug; the label supplies how
    the approved product is labeled to be given. A labeled regimen with no
    guideline behind the drug is still refused: approval is not guidance.
    """
    st = _status(r)
    if st in RETIRED:  # R1
        problems.append(f"{where}: {r.id} is a {st.value} regimen and may not populate an active medication")
    elif st is not RecommendationStatus.CURRENT:  # R2
        if st is RecommendationStatus.CONFLICTING:
            if not (reg.qualifier or "").strip():
                problems.append(f"{where}: {r.id} is conflicting guidance and the regimen carries no qualifier")
        elif r.numeric is not None and getattr(r.numeric, "label_native", None) is not None:
            if med is None or not med.role_claim_ids:
                problems.append(
                    f"{where}: {r.id} is a labeled regimen (regulatory label, no guidance status); it may "
                    "populate a medication only when the medication's role rests on a current guideline claim"
                )
        else:
            problems.append(f"{where}: {r.id} is not marked recommendation=current (unset)")


#: A numeral anywhere in the field. `extract_mentions` is the authority on
#: what a quantity MEANS, but it deliberately declines strings whose unit it
#: does not know — "100 mL per bolus, up to 3 boluses" parses to nothing when
#: the packet declares no `bolus` count unit, and that is a real published
#: dose. So V14 asks the weaker question the failure mode actually needs: does
#: this field state a number at all? "at doubled dosing intervals" does not.
_HAS_NUMERAL = re.compile(r"\d")


def _check_regimen_fields(
    where: str,
    reg: DoseRegimen,
    bound: list[Resolved],
    idx: PacketIndex,
    problems: list[str],
) -> None:
    """V14-V16: a populated regimen field must say the KIND of thing it is for.

    V4 already binds every quantity a regimen states. What it cannot see is a
    field that states no quantity at all: the loop over its mentions runs zero
    times and the field passes vacuously. Avalanche published-blocked on exactly
    that — a `dose` reading "at doubled dosing intervals", which is a timing
    rule wearing a dose's clothes, invisible to every check until the second
    verifier read the block by hand.

    The remedy is the module's own doctrine: a dose is a NumericClaim or it does
    not exist, and a route or an interval the evidence never stated is not
    completed from clinical convention. Empty beats invented — every field but
    `dose` may be unset, and unset is always allowed.
    """
    # V14. A dose states a quantity, or it is narrative in a dose field.
    if not _HAS_NUMERAL.search(reg.dose) and not numeric.extract_mentions(reg.dose, idx.count_units):
        problems.append(
            f"{where}: dose {reg.dose!r} states no quantity; a dose is a numeric claim or it does "
            "not exist. Put timing in `frequency`, conditions in `qualifier`, and if the evidence "
            "states no amount, do not render a regimen at all"
        )
    # V15. A route the bound claims never state is inferred, and routes are not
    # inferred here: 1 mg of adrenaline is IV/IO by universal ALS convention and
    # the packet still may not say so unless a cited source did. Only the
    # EXISTENCE of a route on some bound claim is required — the wording is not
    # matched, because "IV" against a claim's "IV bolus" and "intravenous"
    # against "IV" are the same route written two ways, and a matcher strict
    # enough to relate them is strict enough to reject correct rewordings.
    if reg.route and not any((b.numeric.route or "").strip() for b in bound):
        problems.append(
            f"{where}: route {reg.route!r} is not stated by any bound claim "
            f"({', '.join(b.id for b in bound)}); leave it unset rather than completing it "
            "from clinical convention"
        )
    # V16. Same for an interval. A frequency that states a quantity is already
    # bound by V4; one that states none ("as needed for refractory cases") has
    # nothing holding it to the evidence, so a bound claim must carry a
    # frequency of its own.
    if (
        reg.frequency
        and not _HAS_NUMERAL.search(reg.frequency)
        and not any((b.numeric.frequency or "").strip() for b in bound)
    ):
        problems.append(
            f"{where}: frequency {reg.frequency!r} states no quantity and no bound claim "
            f"({', '.join(b.id for b in bound)}) states a frequency; leave it unset"
        )


def _check_regimen(where: str, med: MedicationEntry, reg: DoseRegimen, idx: PacketIndex, problems: list[str]) -> None:
    r = idx.get(reg.numeric_claim_id)
    if r is None:
        problems.append(f"{where}: numeric_claim_id {reg.numeric_claim_id!r} is not in the evidence packet")
        return
    if r.kind != "numeric" or r.numeric_type not in DOSE_TYPES:  # V4
        problems.append(f"{where}: {r.id} is not a medication dose/concentration claim ({_describe(r)})")
        return
    if (r.drug or "").strip().lower() != med.drug.strip().lower():
        problems.append(f"{where}: drug {med.drug!r} does not match the claim's drug {r.drug!r}")
    if (r.numeric.indication or "").strip().lower() != reg.indication.strip().lower():
        problems.append(
            f"{where}: indication {reg.indication!r} must be copied from the claim ({r.numeric.indication!r})"
        )
    # Supporting claims (coherent regimen, 2026-09-07): numeric claims for the
    # same drug that complete the regimen. Same status rules as the primary;
    # a claim for another drug, a non-numeric claim or an unknown id is refused.
    supporting: list[Resolved] = []
    for cid in reg.supporting_claim_ids:
        sr = idx.get(cid)
        if sr is None:
            problems.append(f"{where}: supporting claim id {cid!r} is not in the evidence packet")
            continue
        if sr.kind != "numeric":
            problems.append(f"{where}: supporting claim {cid} is not a numeric claim ({_describe(sr)})")
            continue
        if sr.drug and sr.drug.strip().lower() != med.drug.strip().lower():
            problems.append(f"{where}: supporting claim {cid} is about {sr.drug!r}, not {med.drug!r}")
            continue
        _regimen_status_problems(where, sr, reg, problems, med)
        supporting.append(sr)
    expected = idx.sources_of([reg.numeric_claim_id, *reg.supporting_claim_ids])
    if list(reg.source_ids) != expected:
        problems.append(f"{where}: source_ids {list(reg.source_ids)} are not the derived {expected}")
    if set(reg.display_source_ids) - set(expected):
        problems.append(f"{where}: display_source_ids are not among its sources")
    _regimen_status_problems(where, r, reg, problems, med)
    _check_qualifier(where, reg.qualifier, idx, problems)
    _check_regimen_fields(where, reg, [r, *supporting], idx, problems)
    # V4 quantities: every number in the regimen must be a quantity the bound
    # claims assert — the primary claim (value/unit, statement, its own
    # `frequency` field) or a supporting claim. Never any other packet claim.
    reg_text = " ".join(x for x in (reg.dose, reg.frequency or "", reg.qualifier or "") if x)
    bound = [r, *supporting]
    claim_mentions = [m for b in bound for m in regimen_claim_mentions(b, idx.count_units)]
    malformed: list[numeric.MalformedQuantity] = []
    reg_mentions = numeric.extract_mentions(reg_text, idx.count_units, malformed)
    _malformed_problems(where, malformed, problems)
    for q in reg_mentions:
        if not any(numeric.mentions_compatible(q, m) for m in claim_mentions):
            bound_desc = ", ".join(
                f"{b.id}: {b.numeric.value!r} {b.numeric.unit!r}"
                + (f" {b.numeric.frequency!r}" if b.numeric.frequency else "")
                for b in bound
            )
            problems.append(
                f"{where}: quantity {q.raw!r} is not a quantity claim {r.id} asserts "
                f"(bound claims: {bound_desc}); bind a supporting numeric claim that asserts it"
            )


def _check_role(where: str, med: MedicationEntry, idx: PacketIndex, problems: list[str]) -> None:
    if med.role is None:
        return
    if not med.role_claim_ids:
        problems.append(f"{where}: role {med.role.value} names no supporting claim")
        return
    anchored = False
    for cid in med.role_claim_ids:
        r = idx.get(cid)
        if r is None:
            problems.append(f"{where}: role claim id {cid!r} is not in the evidence packet")
            continue
        if _status(r) in RETIRED:
            problems.append(f"{where}: role rests on {r.id}, a {_status(r).value} recommendation")
        if r.kind == "claim" and r.category in ROLE_CATEGORIES and _status(r) is RecommendationStatus.CURRENT:
            anchored = True
    if not anchored:
        problems.append(
            f"{where}: role {med.role.value} needs a current treatment/prevention claim among {med.role_claim_ids}"
        )


def _check_urgency(where: str, entry: ClinicalEntry, idx: PacketIndex, problems: list[str]) -> None:
    if entry.urgency not in (Urgency.EMERGENCY, Urgency.URGENT):
        return
    ok = False
    for cid in entry.urgency_claim_ids:
        r = idx.get(cid)
        if r is None:
            problems.append(f"{where}: urgency claim id {cid!r} is not in the evidence packet")
            continue
        if _status(r) in RETIRED:
            problems.append(f"{where}: urgency rests on {r.id}, a {_status(r).value} recommendation")
            continue
        if (r.kind == "claim" and r.category in URGENCY_CATEGORIES) or (
            r.kind == "numeric" and r.numeric_type in URGENCY_NUMERIC_TYPES
        ):
            if _status(r) is RecommendationStatus.CURRENT:
                ok = True
    if not ok:
        problems.append(
            f"{where}: urgency {entry.urgency.value} needs a current evacuation/treatment/diagnosis "
            f"claim among {entry.urgency_claim_ids}"
        )


def _describe(r: Resolved) -> str:
    kind = r.category.value if r.category else (r.numeric_type.value if r.numeric_type else r.kind)
    return f"{r.id}:{kind}"


def markdown_summary_labels(body: str) -> list[str] | None:
    """Bold run-in labels of the markdown field summary, or None when the
    chapter has no such section."""
    m = _FS_HEADING_RE.search(body)
    if not m:
        return None
    rest = body[m.end():]
    nxt = _NEXT_H2_RE.search(rest)
    section = rest[: nxt.start()] if nxt else rest
    return [x.strip() for x in _BOLD_LABEL_RE.findall(section)]


def duplicate_label_problems(summary: ClinicalSummary) -> list[str]:
    """V13 (2026-09-07): entry labels IDENTIFY distinct entries — the page
    renders one heading per entry and a verifier issue names an entry by it
    — so two entries may not share a label (case- and whitespace-
    insensitive). Item TEXT is not constrained: a clinical term may recur in
    as many items as the evidence warrants. Added after a model repair
    renamed an entry to a label another entry already carried; the
    published altitude chapter (AMS / HACE / HAPE) is unaffected."""
    seen: dict[str, str] = {}
    problems: list[str] = []
    for entry in summary.entries:
        key = " ".join(entry.label.split()).lower()
        if key in seen:
            problems.append(
                f"{entry.id}: label {entry.label!r} is also the label of {seen[key]}; "
                "entry labels identify distinct entries and must be unique"
            )
        else:
            seen[key] = entry.id
    return problems


def validate_clinical_summary(
    summary: ClinicalSummary,
    packet: EvidencePacket,
    body: str,
    frontmatter_sources: list[str] | None = None,
) -> list[str]:
    """Every reason this block may not publish against THIS packet and body."""
    problems: list[str] = duplicate_label_problems(summary)  # V13
    idx = PacketIndex(packet)
    cited = set(_CITE_RE.findall(body))
    fm_sources = set(frontmatter_sources or [])
    labels = markdown_summary_labels(body)
    body_lower = body.lower()

    for entry in summary.entries:
        e = entry.id
        if entry.label.lower() not in body_lower:  # V10
            problems.append(f"{e}: label {entry.label!r} does not appear in the chapter")
        if labels is not None and labels and entry.label.lower() not in {l.lower() for l in labels}:  # V11
            problems.append(
                f"{e}: label {entry.label!r} matches no bullet of the markdown field summary "
                f"({', '.join(labels)})"
            )
        _check_urgency(e, entry, idx, problems)
        for field, item in entry.items():
            _check_item(f"{e}.{field}[{item.text[:40]!r}]", field, item, idx, problems)
            _check_sources_cited(f"{e}.{field}", item.source_ids, cited, fm_sources, problems)
        for i, med in enumerate(entry.medications):
            where = f"{e}.medications[{med.drug}]"
            _check_role(where, med, idx, problems)
            for reg in med.regimens:
                _check_regimen(f"{where}.{reg.numeric_claim_id}", med, reg, idx, problems)
                _check_sources_cited(where, reg.source_ids, cited, fm_sources, problems)
    return problems


def _check_sources_cited(where, source_ids, cited, fm_sources, problems) -> None:
    for sid in source_ids:
        if fm_sources and sid not in fm_sources:
            problems.append(f"{where}: source {sid} is not among the chapter's sources")
        if sid not in cited:  # V6
            problems.append(f"{where}: source {sid} is not cited inline anywhere in the chapter")


def clinical_summary_from_frontmatter(fm: dict | None) -> ClinicalSummary | None:
    """Parse the block if present. Raises pydantic ValidationError on a
    malformed block — a malformed block is a publication blocker, not an
    absent one."""
    if not fm or CLINICAL_SUMMARY_KEY not in fm or fm[CLINICAL_SUMMARY_KEY] is None:
        return None
    return ClinicalSummary.model_validate(fm[CLINICAL_SUMMARY_KEY])


def clinical_summary_unchanged(before_fm: dict | None, after_fm: dict | None) -> bool:
    """V12: an editorial pass may not touch the block."""
    return (before_fm or {}).get(CLINICAL_SUMMARY_KEY) == (after_fm or {}).get(CLINICAL_SUMMARY_KEY)
