"""Evidence atomicity and source-completeness audit (Phase 3, 2026-09-06).

MEASURE → VALIDATE → HARDEN THE CONTRACT → DESIGN. This module measures.
It never rewrites, splits or deletes anything in a packet, calls no model,
and changes nothing any Sol stage reads. It uses the Phase 2 excerpt
mapper (``wmed.evidence.excerpts``) as evidence and adds deterministic
structural signals on top:

* per claim: how many independent propositions the text likely carries
  (semicolons, sentences, contrast conjunctions, several regimen elements,
  several quantities, historical + current guidance in one statement) and
  how its cited sources support it clause by clause;
* per multi-source claim: whether every source supports the full claim,
  sources split the clauses between them, one source carries it and the
  rest are background, or a citation is unsupported — and, for the
  unsupported, whether the stored source text was even sufficient;
* per source: how complete the stored text is (full text, substantial,
  abstract only, short excerpt, unknown) from metadata and length cues;
* guideline provenance: which cited guidelines are current or superseded
  within one lineage, and claims that mix, misattribute or co-cite them;
* corpus caps: which packet-cited sources the current corpus policy drops
  or truncates, and which mapped passages the Sol stages never read;
* a clause-level estimate of how much excerpt coverage atomic claims
  could reach.

Every rule is a heuristic and is labelled as such in the output; nothing
here is a gate.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from enum import Enum

from pydantic import BaseModel, Field

from wmed.evidence.excerpts import (
    ClaimKindLabel,
    ExcerptArtifact,
    SourceIndex,
    WindowConfig,
    claim_quantities,
    claim_sentences,
    clause_support,
)
from wmed.models.evidence import EvidencePacket

AUDIT_VERSION = "atomicity-v1"

# ----------------------------------------------------------- completeness


class SourceCompleteness(str, Enum):
    FULL_TEXT = "full_text"          # ≥ 15k chars, or declared full text with ≥ 8k
    SUBSTANTIAL = "substantial"      # 6k–15k chars, or declared partial text
    ABSTRACT_ONLY = "abstract_only"  # declared abstract, or 1.5k–6k chars
    SHORT_EXCERPT = "short_excerpt"  # < 1.5k chars, or a "full text" that is not
    UNKNOWN = "unknown"              # no extractable text


_ABSTRACT_MARKERS = re.compile(r"\b(abstract|background:|methods:|results:|conclusion)", re.IGNORECASE)


def classify_source(chars: int, packet_type: str = "", metadata: Mapping | None = None) -> tuple[SourceCompleteness, str]:
    """(class, cue). Metadata declared by the retriever wins, then the
    researcher's own type string, then length and abstract markers."""
    declared = str(((metadata or {}).get("artifact") or {}).get("completeness") or "")
    if chars <= 0:
        return SourceCompleteness.UNKNOWN, "no extractable text"
    if declared == "full_text":
        if chars >= 8000:
            return SourceCompleteness.FULL_TEXT, "metadata artifact.completeness=full_text"
        return SourceCompleteness.SHORT_EXCERPT, f"metadata says full_text but only {chars} chars extracted"
    if declared == "abstract":
        return SourceCompleteness.ABSTRACT_ONLY, "metadata artifact.completeness=abstract"
    if declared == "partial_text":
        return SourceCompleteness.SUBSTANTIAL, "metadata artifact.completeness=partial_text"
    t = packet_type.lower()
    if "abstract" in t:
        return SourceCompleteness.ABSTRACT_ONLY, f"packet type says abstract ({packet_type!r})"
    if "full" in t and "text" in t:
        if chars >= 8000:
            return SourceCompleteness.FULL_TEXT, f"packet type says full text ({packet_type!r})"
        return SourceCompleteness.SHORT_EXCERPT, f"packet type says full text but only {chars} chars"
    if chars < 1500:
        return SourceCompleteness.SHORT_EXCERPT, f"{chars} chars"
    if chars < 6000:
        return SourceCompleteness.ABSTRACT_ONLY, f"{chars} chars, abstract-length"
    if chars < 15000:
        return SourceCompleteness.SUBSTANTIAL, f"{chars} chars"
    return SourceCompleteness.FULL_TEXT, f"{chars} chars"


#: Text classes that can reasonably be expected to hold a specific claim.
EVALUABLE = frozenset({SourceCompleteness.FULL_TEXT, SourceCompleteness.SUBSTANTIAL})


# ---------------------------------------------------------- guidelines


class GuidelineRole(str, Enum):
    CURRENT = "current"
    SUPERSEDED = "superseded"  # an older edition of the same lineage
    DATED = "dated"            # a different lineage, ≥ DATED_YEARS older than the newest current guideline
    OTHER = "other"


#: Guidance this much older than the newest current guideline in the packet
#: is treated as historical even when no newer edition of ITS lineage is
#: cited (the 2011 unified algorithm next to the 2026 WMS guideline), while
#: a current guideline of another body a few years older (WMS 2019 next to
#: ERC 2025 on hypothermia) stays current. Calibrated on those two cases.
DATED_YEARS = 10
NON_CURRENT_ROLES = frozenset({GuidelineRole.SUPERSEDED, GuidelineRole.DATED})

#: Title-word overlap that makes two records the SAME WORK (a full text and
#: its abstract, a DOI record and a publisher HTML copy).
SAME_WORK_OVERLAP = 0.8
#: Title-word overlap that puts two DIFFERENT works in one lineage — i.e.
#: makes one a superseded EDITION of the other. Editions of one guideline
#: share only part of their wording ("Pit Viper" became "Pitviper"), so this
#: cannot be raised to the same-work threshold without breaking real
#: lineages; the discriminator added on 2026-09-12 is the year instead
#: (see ``_edition_of``, backlog item 13).
LINEAGE_OVERLAP = 0.5


class GuidelineInfo(BaseModel):
    source_id: str
    year: int | None = None
    lineage: str
    role: GuidelineRole


_YEAR_RE = re.compile(r"\b(19|20)\d\d\b")
_GUIDELINE_WORDS = ("guideline", "consensus", "algorithm", "practice guidelines", "position statement")
_TITLE_STOP = frozenset(
    ["the", "of", "for", "and", "in", "a", "an", "to", "on", "with", "at", "by", "update", "updated", "guidelines",
     "guideline", "practice", "clinical", "society", "medical", "wilderness", "consensus", "recommendations",
     "treatment", "prevention", "management", "evaluation", "out", "hospital", "evidence", "based", "full", "text",
     "version", "revised", "revision", "part", "section"]
    + [str(y) for y in range(1990, 2040)]
)
#: Issuing bodies, recognised in a title or a source id. A lineage never
#: spans two bodies: the ERC does not supersede the WMS.
_BODIES: tuple[tuple[str, re.Pattern], ...] = (
    ("wms", re.compile(r"\bwilderness medical society\b|\bwms\b", re.IGNORECASE)),
    ("erc", re.compile(r"\beuropean resuscitation council\b|\berc\b", re.IGNORECASE)),
    ("elso", re.compile(r"\bextracorporeal life support organization\b|\belso\b", re.IGNORECASE)),
    ("icar", re.compile(r"\bicar\b|\bmedcom\b|international commission for mountain emergency", re.IGNORECASE)),
    ("aha", re.compile(r"\bamerican heart association\b|\baha\b", re.IGNORECASE)),
    ("ilcor", re.compile(r"\bilcor\b", re.IGNORECASE)),
    ("who", re.compile(r"\bworld health organization\b|\bwho\b", re.IGNORECASE)),
    ("acep", re.compile(r"\bamerican college of emergency physicians\b|\bacep\b", re.IGNORECASE)),
)


def _body_of(source_id: str, title: str, packet_type: str) -> str:
    for name, rx in _BODIES:
        if rx.search(title) or rx.search(source_id) or rx.search(packet_type):
            return name
    return "unknown"


def _lineage_key(title: str) -> frozenset[str]:
    return frozenset(w for w in re.findall(r"[a-z]+", title.lower()) if w not in _TITLE_STOP and len(w) > 3)


def _year_of(source_id: str, metadata: Mapping) -> int | None:
    for text in (str(metadata.get("published") or ""), str(metadata.get("title") or ""), source_id):
        m = _YEAR_RE.search(text)
        if m:
            return int(m.group(0))
    return None


def _edition_of(c: dict, group: list[dict]) -> bool:
    """Could this work be a different EDITION of the group's guideline?

    Backlog item 13. Two editions of one guideline are never published in
    the same year, so a same-body, same-year, partly-overlapping title is
    two distinct papers — which is exactly what merged "Termination of
    Cardiopulmonary Resuscitation in Mountain Rescue" into "Resuscitation of
    Avalanche Victims" (both ICAR, both 2023) and demoted one to SUPERSEDED.
    An unknown year cannot establish a succession either way, so it does not
    join a lineage.
    """
    if c["year"] is None:
        return False
    return all(x["year"] != c["year"] for x in group)


def guideline_lineages(
    packet: EvidencePacket,
    metadata: Mapping[str, Mapping],
    protected_ids: Iterable[str] = (),
) -> dict[str, GuidelineInfo]:
    """Guideline-type packet sources grouped into lineages by issuing body
    and subject (title word overlap); the newest of a lineage is CURRENT,
    the rest SUPERSEDED; a different lineage far older than the newest
    current guideline is DATED. Two records of one work (same DOI: a full
    text and its abstract record) share one role. The researcher's own type
    words ("authoritative", "superseded") override. Deterministic heuristic.

    Two lineage rules are deliberately conservative (backlog item 13).
    A multi-work lineage needs a POSITIVE issuing body — two works whose
    body is merely unrecognized are not thereby the same body, and treating
    ``unknown == unknown`` as a match merged an ACSM consensus statement into
    a Faculty of Pre-Hospital Care one and demoted it to SUPERSEDED. And a
    lineage merge needs the same title overlap a same-work match needs
    (0.8), because half-shared vocabulary is shared subject matter, not a
    shared work: two distinct 2023 ICAR papers were merged at 0.5.

    ``protected_ids`` are sources the CALLER knows to be this topic's own
    declared current authority (``curriculum/topics.yaml: expected_sources``,
    resolved to stored ids). They are never demoted to DATED by an unrelated
    newer guideline (item 14): DATED compares across the whole packet on
    purpose — a 2011 unified algorithm beside a 2026 guideline of another
    body IS historical — but a topic's own declared guideline being
    reclassified by a newer guideline about something else is the failure
    that blocked five correct lightning claims. Supersession WITHIN a
    lineage is untouched; a protected source that a newer edition of its own
    lineage supersedes is still SUPERSEDED."""
    cands = []
    for s in packet.sources:
        t = s.type.lower()
        meta = metadata.get(s.source_id, {}) or {}
        title = str(meta.get("title") or "")
        if not any(w in t for w in _GUIDELINE_WORDS) and not any(w in title.lower() for w in _GUIDELINE_WORDS):
            continue
        work = str(meta.get("doi") or "").lower() or s.source_id
        cands.append({"sid": s.source_id, "type": t, "title": title, "year": _year_of(s.source_id, meta),
                      "key": _lineage_key(title), "body": _body_of(s.source_id, title, s.type), "work": work})
    groups: list[list[dict]] = []
    for c in cands:
        for g in groups:
            k = g[0]["key"]
            same_work = any(
                c["work"] == x["work"]
                or (c["body"] == x["body"] and c["year"] == x["year"] and c["key"] and x["key"]
                    and len(c["key"] & x["key"]) / max(1, min(len(c["key"]), len(x["key"]))) >= SAME_WORK_OVERLAP)
                for x in g
            )
            overlap = k and c["key"] and len(k & c["key"]) / max(1, min(len(k), len(c["key"]))) >= LINEAGE_OVERLAP
            same_body = g[0]["body"] == c["body"] != "unknown"
            if same_work or (same_body and overlap and _edition_of(c, g)):
                g.append(c)
                break
        else:
            groups.append([c])
    out: dict[str, GuidelineInfo] = {}
    for gi, g in enumerate(groups):
        # A title of nothing but stopwords yields an empty key, and
        # "wms:" + "" is a lineage name two unrelated groups can share —
        # which matters because packet rule H2 keys on this string. Fall
        # back to the group's own first source id, which is unique.
        subject = "-".join(sorted(g[0]["key"]))[:50] or f"src-{g[0]['sid']}"[:50]
        lineage = f"{g[0]['body']}:{subject}"
        works: dict[str, list[dict]] = {}
        for c in g:
            for w, ws in works.items():
                x = ws[0]
                if c["work"] == w or (c["body"] == x["body"] and c["year"] == x["year"] and c["key"] and x["key"]
                                      and len(c["key"] & x["key"]) / max(1, min(len(c["key"]), len(x["key"]))) >= 0.8):
                    ws.append(c)
                    break
            else:
                works[c["work"]] = [c]
        # Role per WORK, newest work current (a declared 'authoritative' work
        # wins; a declared 'superseded' work never is current).
        def work_year(ws: list[dict]) -> int:
            return max((c["year"] or 0) for c in ws)
        declared_current = [w for w, ws in works.items() if any("authoritative" in c["type"] or "current" in c["type"] for c in ws)]
        declared_super = {w for w, ws in works.items() if any("superseded" in c["type"] for c in ws)}
        eligible = [w for w in works if w not in declared_super]
        current = declared_current[0] if declared_current else (max(eligible, key=lambda w: work_year(works[w])) if eligible else None)
        for w, ws in works.items():
            if w == current:
                role = GuidelineRole.CURRENT
            elif len(works) == 1 and w not in declared_super:
                role = GuidelineRole.OTHER
            else:
                role = GuidelineRole.SUPERSEDED
            for c in ws:
                out[c["sid"]] = GuidelineInfo(source_id=c["sid"], year=c["year"], lineage=lineage, role=role)
    newest = max((g.year for g in out.values() if g.role is GuidelineRole.CURRENT and g.year), default=None)
    protected = set(protected_ids)
    if newest is not None:
        for g in out.values():
            if g.source_id in protected:
                continue  # the topic's own declared guideline (item 14)
            if g.role is GuidelineRole.CURRENT and g.year and newest - g.year >= DATED_YEARS:
                g.role = GuidelineRole.DATED
    return out


# ----------------------------------------------------------- claim audit


class SupportPattern(str, Enum):
    SINGLE_SOURCE = "single_source"                 # not a multi-source claim
    EACH_SUPPORTS_FULL = "each_supports_full"       # A: every source A/B for the whole claim
    SPLIT_SUPPORT = "split_support"                 # B: different sources carry different clauses
    SINGLE_PRIMARY = "single_primary"               # C: one source carries it, the rest are background
    NONE_SUPPORTS = "none_supports"                 # no source reaches even C


class ClaimAudit(BaseModel):
    claim_id: str
    claim_kind: ClaimKindLabel
    text: str
    source_count: int
    quantity_count: int
    clause_count: int
    clauses: list[str]
    signals: list[str] = Field(default_factory=list)
    likely_compound: bool = False
    regimen_elements: list[str] = Field(default_factory=list)
    #: Whole-claim mapping grade per cited source (Phase 2).
    mapping_grades: dict[str, str] = Field(default_factory=dict)
    best_grade: str = "D"
    partial_support: bool = False
    multi_excerpt_required: bool = False
    #: Per source, the grade of each clause on its own.
    clause_grades: dict[str, list[str]] = Field(default_factory=dict)
    #: Clauses (indexes) that reach A/B in at least one cited source.
    clauses_supported: list[int] = Field(default_factory=list)
    support_pattern: SupportPattern = SupportPattern.SINGLE_SOURCE
    #: Cited sources whose whole-claim mapping is D, split by whether the
    #: stored text could have held the claim at all.
    unsupported_in_full_text: list[str] = Field(default_factory=list)
    insufficient_source_text: list[str] = Field(default_factory=list)
    background_sources: list[str] = Field(default_factory=list)
    provenance_flags: list[str] = Field(default_factory=list)
    beyond_cap_sources: list[str] = Field(default_factory=list)
    dropped_sources: list[str] = Field(default_factory=list)
    #: Numeric claims: quantities absent from some cited source's passage.
    quantities_missing_by_source: dict[str, list[str]] = Field(default_factory=dict)


_CONTRAST_RE = re.compile(r"\b(whereas|while|although|however|instead|rather than|but)\b", re.IGNORECASE)
_COORD_RE = re.compile(r",\s+(?:and|or)\s+", re.IGNORECASE)
_HISTORICAL_RE = re.compile(
    r"\b(previously|formerly|historically|superseded|no longer|older|earlier|prior guideline|prior guidelines|"
    r"used to|was recommended|were recommended|has been replaced|replaced by|outdated|legacy)\b", re.IGNORECASE)
_CURRENT_RE = re.compile(r"\b(current|currently|now|updated|latest|newest|present-day|today)\b", re.IGNORECASE)
#: Wording that makes a claim an explicit comparison of editions. "former"
#: and "replaced" were added 2026-09-06 after the first Sol run under the
#: Phase 4 contract: "the former practice ... has been replaced by ..." is a
#: comparison and was wrongly rejected as co-citation.
_COMPARISON_RE = re.compile(
    r"\b(previously|formerly|former|historically|superseded|updated?|versus|vs\.?|compared|comparison|changed|change|"
    r"differs?|differen(?:t|ce)|earlier|prior|no longer|whereas|while|instead|shift(?:ed)?|revised|replaced|replaces|"
    r"used to|has been replaced|was replaced|older|newer)\b", re.IGNORECASE)
_NAMED_YEAR_RE = re.compile(
    r"\b((?:19|20)\d\d)\s+(?:wms\s+|unified\s+)?(?:guidelines?|update|algorithm|consensus|recommendations?|version|cpg)\b"
    r"|\b(?:guidelines?|update|algorithm|consensus)\s*\(?\s*((?:19|20)\d\d)\)?", re.IGNORECASE)
_NEG_REC_RE = re.compile(r"\b(not recommended|recommend(?:s|ed)? against|should not|do not|contraindicated|no longer)\b", re.IGNORECASE)
_POS_REC_RE = re.compile(r"\b(recommend(?:s|ed)?|should|advise[sd]?)\b", re.IGNORECASE)

#: Regimen elements a treatment claim may carry; two or more in one claim
#: is a signal that several separately citable facts were packed together.
_REGIMEN_ELEMENTS: dict[str, re.Pattern] = {
    "initial_dose": re.compile(r"\b(initial|loading|starting|first)\s+(dose|bolus)\b|\binitial\s+\w+\s+dose\b", re.IGNORECASE),
    "repeat_dose": re.compile(r"\b(repeat|additional|further|second)\s+(dose|dosing|vials?)\b", re.IGNORECASE),
    "maintenance": re.compile(r"\bmaintenance\b", re.IGNORECASE),
    "infusion_rate": re.compile(r"\b(infusion rate|rate of infusion|ml\s*[·/]\s*h|ml/h|per hour|over \d+\s*(min|h)\b)", re.IGNORECASE),
    "reconstitution": re.compile(r"\b(reconstitut|dilut)\w*", re.IGNORECASE),
    "observation": re.compile(r"\b(observ(?:e|ed|ation)|monitor(?:ed|ing)?)\b.{0,40}\b\d+\s*(h|hours?|d|days?)\b", re.IGNORECASE),
    "follow_up": re.compile(r"\b(follow-?up|repeat (?:labs|laboratory))\b", re.IGNORECASE),
    "restriction": re.compile(r"\b(avoid|restrict|refrain)\w*\b", re.IGNORECASE),
    "threshold": re.compile(r"\b(threshold|cutoff|cut-off|below|above|greater than|less than|<|>)\b", re.IGNORECASE),
}


def _grade_order(g: str) -> int:
    return "ABCD".index(g)


def _regimen_elements(text: str) -> list[str]:
    return [name for name, rx in _REGIMEN_ELEMENTS.items() if rx.search(text)]


def compound_signals(
    text: str,
    quantities: int,
    clause_grades: Mapping[str, Sequence[str]] | None = None,
    guideline_roles: Mapping[str, GuidelineRole] | None = None,
    source_ids: Sequence[str] = (),
) -> tuple[list[str], list[str]]:
    """(signals, regimen_elements). Each signal is a named heuristic."""
    signals: list[str] = []
    clauses = claim_sentences(text) or [text]
    if ";" in text:
        signals.append("semicolon_clauses")
    if len(re.findall(r"(?<=[.!?])\s+(?=[A-Z(\"'])", text)) >= 1:
        signals.append("multiple_sentences")
    if _CONTRAST_RE.search(text):
        signals.append("contrast_conjunction")
    if len(_COORD_RE.findall(text)) >= 2:
        signals.append("enumeration")  # weak: lists are often one proposition
    elements = _regimen_elements(text)
    if len(elements) >= 2:
        signals.append("multiple_regimen_elements")
    if quantities >= 3:
        signals.append("multiple_quantities")
    years = sorted(set(_YEAR_RE.findall(text) and [m.group(0) for m in _YEAR_RE.finditer(text)]))
    if (_HISTORICAL_RE.search(text) and _CURRENT_RE.search(text)) or len(years) >= 2:
        signals.append("historical_and_current")
    if _NEG_REC_RE.search(text) and _POS_REC_RE.search(text) and len(clauses) >= 2:
        signals.append("mixed_recommendation_language")
    if guideline_roles:
        roles = {guideline_roles.get(s) for s in source_ids}
        if GuidelineRole.CURRENT in roles and roles & NON_CURRENT_ROLES:
            signals.append("cites_current_and_superseded_guideline")
    if clause_grades and len(clauses) >= 2:
        carriers: dict[int, set[str]] = {}
        for sid, grades in clause_grades.items():
            for i, g in enumerate(grades):
                if g in ("A", "B"):
                    carriers.setdefault(i, set()).add(sid)
        if len(carriers) >= 2 and not any(set.intersection(*carriers.values())):
            signals.append("sources_split_by_clause")
    return signals, elements


STRONG_SIGNALS = frozenset(
    {"semicolon_clauses", "multiple_sentences", "contrast_conjunction", "multiple_regimen_elements",
     "multiple_quantities", "historical_and_current", "sources_split_by_clause"}
)


def provenance_flags(
    text: str,
    source_ids: Sequence[str],
    recommendation: str | None,
    recommendation_source_ids: Sequence[str],
    guideline: Mapping[str, GuidelineInfo],
    mapping_grades: Mapping[str, str],
    quantities: Sequence,
) -> list[str]:
    """Guideline-provenance heuristics (Phase 3 §6). Names, never rewrites."""
    flags: list[str] = []
    roles = {s: guideline[s].role for s in source_ids if s in guideline}
    current = [s for s, r in roles.items() if r is GuidelineRole.CURRENT]
    superseded = [s for s, r in roles.items() if r in NON_CURRENT_ROLES]
    compares = bool(_COMPARISON_RE.search(text)) or len({m.group(0) for m in _YEAR_RE.finditer(text)}) >= 2
    if current and superseded and not compares:
        flags.append("co_cites_current_and_superseded_without_comparison")
    cited_years = {guideline[s].year for s in source_ids if s in guideline and guideline[s].year}
    for m in _NAMED_YEAR_RE.finditer(text):
        y = int(m.group(1) or m.group(2))
        if y not in cited_years:
            flags.append(f"names_{y}_guidance_but_cites_no_{y}_source")
    if recommendation == "current" and recommendation_source_ids and all(
        roles.get(s) in NON_CURRENT_ROLES for s in recommendation_source_ids
    ):
        flags.append("current_status_sourced_only_to_superseded_guideline")
    if recommendation == "current" and _HISTORICAL_RE.search(text) and not current:
        flags.append("historical_wording_marked_current")
    if superseded and current and any(mapping_grades.get(s) in ("A", "B") for s in superseded) and all(
        mapping_grades.get(s) == "D" for s in current
    ):
        flags.append("supported_by_superseded_not_by_current_guideline")
    units = Counter(q.unit for q in quantities if q.unit)
    if any(n >= 2 for n in units.values()) and (_HISTORICAL_RE.search(text) or _CONTRAST_RE.search(text) or len(
        set(_YEAR_RE.findall(text))) >= 2):
        flags.append("two_values_same_unit_across_periods")
    return sorted(set(flags))


# ----------------------------------------------------------- source audit


class SourceAudit(BaseModel):
    source_id: str
    chars: int
    completeness: SourceCompleteness
    cue: str
    packet_type: str
    guideline_role: GuidelineRole | None = None
    guideline_year: int | None = None
    cited_by: int = 0
    #: Position under the CURRENT corpus policy for the stage that reads
    #: all topic-tagged sources (draft/verify/revise): included, truncated
    #: at the per-source cap, or dropped by the total budget.
    corpus_status: str = "unknown"


class CorpusCapAudit(BaseModel):
    per_source_cap: int
    total_cap: int
    #: How the writer/verifier/reviser corpus is built today.
    policy: str = "all topic-tagged sources, priority-ordered (declared expected sources, then manual full texts, then the rest), truncated at the per-source cap, dropped once the total budget is spent"
    corpus_sources: int = 0
    packet_sources: int = 0
    packet_sources_included: int = 0
    packet_sources_truncated: list[str] = Field(default_factory=list)
    packet_sources_dropped: list[str] = Field(default_factory=list)
    uncited_sources_included: int = 0
    uncited_chars_included: int = 0
    #: (claim, source) pairs whose supporting passage the stage never read:
    #: beyond the per-source cap or in a dropped source.
    claims_relying_on_unread_text: list[dict] = Field(default_factory=list)


class ClauseEstimate(BaseModel):
    claims: int = 0
    claims_ab: int = 0
    clauses: int = 0
    clauses_ab: int = 0
    claims_all_clauses_ab: int = 0
    claims_some_clause_ab: int = 0


class AtomicityAudit(BaseModel):
    audit_version: str = AUDIT_VERSION
    topic_id: str
    packet_file: str
    packet_sha256: str
    excerpt_algorithm: str
    guidelines: list[GuidelineInfo]
    sources: list[SourceAudit]
    claims: list[ClaimAudit]
    corpus: CorpusCapAudit | None = None
    summary: dict[str, dict[str, int]] = Field(default_factory=dict)
    clause_estimate: dict[str, ClauseEstimate] = Field(default_factory=dict)
    multi_source_patterns: dict[str, int] = Field(default_factory=dict)


def _items(packet: EvidencePacket):
    for c in packet.claims:
        yield c.id, ClaimKindLabel.CLINICAL, c.claim, "", "", list(c.source_ids), c.recommendation, list(c.recommendation_source_ids)
    for n in packet.numeric_claims:
        yield n.claim_id, ClaimKindLabel.NUMERIC, n.statement, n.value or "", n.unit or "", list(n.source_ids), n.recommendation, list(n.recommendation_source_ids)
    for m in packet.mechanistic_claims:
        yield m.id, ClaimKindLabel.MECHANISTIC, m.claim, "", "", list(m.source_ids), None, []


def audit_packet(
    packet: EvidencePacket,
    artifact: ExcerptArtifact,
    texts: Mapping[str, str | None],
    metadata: Mapping[str, Mapping] | None = None,
    *,
    corpus: CorpusCapAudit | None = None,
    corpus_entries: Mapping[str, tuple[int, bool]] | None = None,
    window: WindowConfig | None = None,
) -> AtomicityAudit:
    """``artifact`` is the Phase 2 mapping of the same packet; ``texts`` the
    extracted source texts it was built from; ``corpus_entries`` maps the
    ids the current corpus policy includes to (chars included, truncated)."""
    metadata = metadata or {}
    window = window or WindowConfig()
    guideline = guideline_lineages(packet, metadata)
    roles = {s: g.role for s, g in guideline.items()}
    indexes = {sid: SourceIndex(sid, t) for sid, t in texts.items() if t}
    by_map = {(m.claim_id, m.source_id): m for m in artifact.mappings}
    excerpts = {e.excerpt_id: e for e in artifact.excerpts}
    cited_by: Counter = Counter()

    src_audits: dict[str, SourceAudit] = {}
    for s in packet.sources:
        chars = len(texts.get(s.source_id) or "")
        cls, cue = classify_source(chars, s.type, metadata.get(s.source_id))
        g = guideline.get(s.source_id)
        status = "unknown"
        if corpus_entries is not None:
            if s.source_id in corpus_entries:
                status = "truncated" if corpus_entries[s.source_id][1] else "included"
            else:
                status = "dropped"
        src_audits[s.source_id] = SourceAudit(
            source_id=s.source_id, chars=chars, completeness=cls, cue=cue, packet_type=s.type,
            guideline_role=g.role if g else None, guideline_year=g.year if g else None, corpus_status=status,
        )

    claims: list[ClaimAudit] = []
    unread: list[dict] = []
    for cid, kind, text, value, unit, sids, rec, rec_sids in _items(packet):
        cited_by.update(sids)
        qs = claim_quantities(text)
        clauses = claim_sentences(text) or [text]
        clause_grades: dict[str, list[str]] = {}
        grades: dict[str, str] = {}
        q_missing: dict[str, list[str]] = {}
        beyond: list[str] = []
        dropped: list[str] = []
        partial = False
        multi = False
        for sid in sids:
            m = by_map.get((cid, sid))
            grades[sid] = m.grade.value if m else "D"
            if m is not None:
                partial |= m.partial_support
                multi |= m.multiple_excerpts_required
                if m.quantities_missing:
                    q_missing[sid] = list(m.quantities_missing)
                if any(excerpts[e].within_corpus_cap is False for e in m.excerpt_ids if e in excerpts):
                    beyond.append(sid)
            if corpus_entries is not None and sid not in corpus_entries:
                dropped.append(sid)
            idx = indexes.get(sid)
            clause_grades[sid] = [c.grade.value for c in clause_support(text, idx, window)] if idx else ["D"] * len(clauses)
        for sid in beyond:
            unread.append({"claim_id": cid, "source_id": sid, "reason": "passage beyond per-source cap"})
        for sid in dropped:
            if grades.get(sid) in ("A", "B", "C"):
                unread.append({"claim_id": cid, "source_id": sid, "reason": "source dropped by total corpus budget"})
        signals, elements = compound_signals(text, len(qs), clause_grades, roles, sids)
        supported = sorted({i for g in clause_grades.values() for i, x in enumerate(g) if x in ("A", "B")})
        ab = [s for s in sids if grades[s] in ("A", "B")]
        d_full = [s for s in sids if grades[s] == "D" and src_audits[s].completeness in EVALUABLE]
        d_insuff = [s for s in sids if grades[s] == "D" and src_audits[s].completeness not in EVALUABLE]
        if len(sids) <= 1:
            pattern = SupportPattern.SINGLE_SOURCE
        elif len(ab) == len(sids):
            pattern = SupportPattern.EACH_SUPPORTS_FULL
        elif "sources_split_by_clause" in signals and len(supported) == len(clauses):
            pattern = SupportPattern.SPLIT_SUPPORT
        elif len(ab) >= 1:
            pattern = SupportPattern.SINGLE_PRIMARY
        elif any(grades[s] == "C" for s in sids):
            pattern = SupportPattern.SINGLE_PRIMARY  # a C carrier: weak, still one primary
        else:
            pattern = SupportPattern.NONE_SUPPORTS
        best = min((grades[s] for s in sids), key=_grade_order, default="D")
        claims.append(ClaimAudit(
            claim_id=cid, claim_kind=kind, text=text, source_count=len(sids), quantity_count=len(qs),
            clause_count=len(clauses), clauses=clauses, signals=signals,
            likely_compound=any(s in STRONG_SIGNALS for s in signals), regimen_elements=elements,
            mapping_grades=grades, best_grade=best, partial_support=partial, multi_excerpt_required=multi,
            clause_grades=clause_grades, clauses_supported=supported, support_pattern=pattern,
            unsupported_in_full_text=d_full, insufficient_source_text=d_insuff,
            background_sources=[s for s in sids if grades[s] == "C" and len(ab) >= 1],
            provenance_flags=provenance_flags(text, sids, rec.value if rec else None, rec_sids, guideline, grades, qs),
            beyond_cap_sources=beyond, dropped_sources=dropped, quantities_missing_by_source=q_missing,
        ))
    for sid, a in src_audits.items():
        a.cited_by = cited_by[sid]
    if corpus is not None:
        corpus.claims_relying_on_unread_text = unread

    summary: dict[str, dict[str, int]] = {}
    estimate: dict[str, ClauseEstimate] = {}
    for kind in (*ClaimKindLabel, "all"):
        rows = [c for c in claims if kind == "all" or c.claim_kind is kind]
        key = kind if isinstance(kind, str) else kind.value
        summary[key] = {
            "claims": len(rows),
            "likely_atomic": sum(1 for c in rows if not c.likely_compound),
            "likely_compound": sum(1 for c in rows if c.likely_compound),
            "multi_source": sum(1 for c in rows if c.source_count > 1),
            "best_grade_ab": sum(1 for c in rows if c.best_grade in ("A", "B")),
            "partial_excerpt_support": sum(1 for c in rows if c.partial_support),
            "unsupported_citation_in_full_text": sum(1 for c in rows if c.unsupported_in_full_text),
            "citation_with_insufficient_source_text": sum(1 for c in rows if c.insufficient_source_text),
            "all_sources_full_or_substantial": sum(1 for c in rows if c.source_count and all(
                src_audits[s].completeness in EVALUABLE for s in c.mapping_grades)),
            "relies_on_unread_text": sum(1 for c in rows if c.beyond_cap_sources or c.dropped_sources),
            "provenance_flagged": sum(1 for c in rows if c.provenance_flags),
        }
        est = ClauseEstimate(claims=len(rows), claims_ab=sum(1 for c in rows if c.best_grade in ("A", "B")))
        for c in rows:
            est.clauses += c.clause_count
            est.clauses_ab += len(c.clauses_supported)
            est.claims_all_clauses_ab += len(c.clauses_supported) == c.clause_count and c.clause_count > 0
            est.claims_some_clause_ab += bool(c.clauses_supported)
        estimate[key] = est
    patterns = Counter(c.support_pattern.value for c in claims if c.source_count > 1)
    return AtomicityAudit(
        topic_id=packet.topic_id, packet_file=artifact.packet_file, packet_sha256=artifact.packet_sha256,
        excerpt_algorithm=artifact.algorithm_version, guidelines=sorted(guideline.values(), key=lambda g: g.source_id),
        sources=[src_audits[s.source_id] for s in packet.sources], claims=claims, corpus=corpus, summary=summary,
        clause_estimate=estimate, multi_source_patterns=dict(sorted(patterns.items())),
    )
