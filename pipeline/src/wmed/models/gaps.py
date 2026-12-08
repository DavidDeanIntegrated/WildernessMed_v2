"""Structured evidence gaps and gap-closure records (research-depth upgrade §3).

The pipeline's original notion of a gap was a free-text line in
``EvidencePacket.knowledge_gaps``: enough for a human to read, not enough for
code to act on. This module gives a gap the structure the evidence-closure
loop needs, and the single distinction the whole upgrade turns on:

    likely_resolvable_with_search

    True  -> "OUR CORPUS does not know this." A retrieval failure. Search.
    False -> "SCIENCE does not know this well." A genuine uncertainty. Say so
             in the chapter; do not burn API calls pretending otherwise.

Nothing here searches, spends money, or changes what gets published. These are
data structures plus deterministic invariants over them; the stages that
populate them arrive in later phases (B: analyzer, C: search, D: closure).

Importance grading exists so that curiosity does not become spend: only
CRITICAL and HIGH gaps are meant to force a closure attempt (§4), and that
policy is enforced by the loop, not by this module.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, model_serializer, model_validator

from wmed.costing import StageUsage

# Source-id-shaped: gap ids end up in filenames, run records and prompts.
ID_PATTERN = r"^[a-z0-9][a-z0-9-]*$"


class GapType(str, Enum):
    RETRIEVAL_GAP = "retrieval_gap"
    SCIENTIFIC_UNCERTAINTY = "scientific_uncertainty"
    SOURCE_QUALITY_GAP = "source_quality_gap"
    MECHANISM_GAP = "mechanism_gap"
    CLINICAL_GUIDANCE_GAP = "clinical_guidance_gap"
    POPULATION_GAP = "population_gap"
    CONFLICTING_EVIDENCE = "conflicting_evidence"


class GapOrigin(str, Enum):
    """WHY this gap exists — which part of the system noticed it.

    Additive: gaps written before this field carry RESEARCHER_REPORTED, which
    is what every gap was. A single question can be noticed by more than one
    part of the system, and all of them are kept: a gap the researcher raised
    AND deterministic coverage proves is one question with two witnesses, not
    two questions.
    """

    RESEARCHER_REPORTED = "researcher_reported"
    #: Deterministic: the mechanism contract requires a concept group the
    #: current claim state does not satisfy. Not a model's opinion.
    CONTRACT_COVERAGE_DEFICIT = "contract_coverage_deficit"
    VERIFIER_FINDING = "verifier_finding"
    NUMERIC_GATE = "numeric_gate"
    AUTHORITY_GATE = "authority_gate"
    PHYSICIAN_ADJUDICATION = "physician_adjudication"


class GapImportance(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"


class GapResolution(str, Enum):
    OPEN = "open"  # identified, no search attempted yet
    CLOSED = "closed"  # new evidence answers the question
    PARTIAL = "partial"  # materially better, still incomplete
    #: Searched within budget and not established from the retrieved corpus.
    #: Never a statement that the evidence does not exist (#51 P7).
    UNRESOLVED = "unresolved"


#: Gaps whose closure must be attempted before the corpus is frozen (§4).
#: A CRITICAL gap touches a treatment, dose, contraindication, diagnostic
#: threshold, evacuation trigger, resuscitation step, or central safety claim.
IMPORTANT_IMPORTANCES = frozenset({GapImportance.CRITICAL, GapImportance.HIGH})

#: Resolution states that mean the loop is done with a gap.
TERMINAL_RESOLUTIONS = frozenset(
    {GapResolution.CLOSED, GapResolution.PARTIAL, GapResolution.UNRESOLVED}
)


class EvidenceGap(BaseModel):
    """One important question the current corpus cannot answer well."""

    id: str = Field(pattern=ID_PATTERN)
    question: str
    type: GapType
    importance: GapImportance

    why_it_matters: str
    current_evidence_summary: str
    missing_information: str

    # The load-bearing field: retrieval failure vs. genuine scientific
    # uncertainty. The analyzer must commit to an answer.
    likely_resolvable_with_search: bool

    desired_source_types: list[str] = Field(default_factory=list)
    suggested_queries: list[str] = Field(default_factory=list)
    related_claim_ids: list[str] = Field(default_factory=list)

    #: Which parts of the system noticed this question. Defaults to the
    #: researcher, which is what every gap written before this was.
    origins: list[GapOrigin] = Field(default_factory=lambda: [GapOrigin.RESEARCHER_REPORTED])
    #: Set on a gap derived from the mechanism contract: which requirement and
    #: which concept group is unsatisfied. This is the traceability that lets a
    #: physician answer "why did the system search for this?" without reading
    #: model prose.
    requirement_id: str | None = None
    concept_group: str | None = None
    deficit_kind: str | None = None

    #: The verifier issue this gap was minted from, when it came from routing.
    #: Without it the chain issue -> gap -> adjudication loses its first link,
    #: and an adjudication of the gap cannot be tied back to the finding it
    #: settles — which is exactly what identity-based reconciliation needs.
    origin_issue_id: str | None = None
    #: The originating finding's class, its reason as the verifier wrote it,
    #: and the candidate/verification it was raised against (closure repair,
    #: 2026-09-27). Optional: gaps written before this carry none.
    origin_finding_class: str | None = None
    origin_reason: str | None = None
    origin_lineage: dict[str, str] = Field(default_factory=dict)

    search_rounds_completed: int = Field(default=0, ge=0)
    resolution_status: GapResolution = GapResolution.OPEN
    resolution_summary: str | None = None
    source_ids_added: list[str] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _omit_unset_lineage(self, handler):
        # The origin lineage fields (2026-09-27) are left out while unset, so a
        # gap written before them serializes byte-identically: frozen,
        # reviewed request inputs that embed gaps keep their hashes.
        data = handler(self)
        if isinstance(data, dict):
            for key in ("origin_finding_class", "origin_reason", "origin_lineage"):
                if key in data and not data[key]:
                    del data[key]
        return data

    @property
    def is_important(self) -> bool:
        """CRITICAL or HIGH — the loop must attempt closure (§4)."""
        return self.importance in IMPORTANT_IMPORTANCES

    @property
    def is_resolved(self) -> bool:
        return self.resolution_status in TERMINAL_RESOLUTIONS

    @model_validator(mode="after")
    def _closure_must_be_explained(self) -> EvidenceGap:
        # A gap cannot claim to be settled without saying how. This keeps a
        # later stage from quietly marking gaps closed to end the loop.
        if self.resolution_status is not GapResolution.OPEN and not self.resolution_summary:
            raise ValueError(
                f"gap {self.id}: resolution_status "
                f"{self.resolution_status.value!r} requires a resolution_summary"
            )
        if self.resolution_status is GapResolution.OPEN and self.source_ids_added:
            raise ValueError(
                f"gap {self.id}: sources were added but the gap is still marked open"
            )
        return self


class GapSearchRound(BaseModel):
    """One search round against one gap — the §11 per-round record.

    ``sources_found`` is what retrieval turned up; ``sources_retained`` is what
    survived dedupe and quality review and actually entered the corpus. The two
    being equal-and-empty across consecutive rounds is the runaway-loop signal.
    """

    gap_id: str = Field(pattern=ID_PATTERN)
    round_index: int = Field(ge=1)
    queries_run: list[str] = Field(default_factory=list)
    sources_found: list[str] = Field(default_factory=list)
    sources_retained: list[str] = Field(default_factory=list)
    resolution: GapResolution = GapResolution.OPEN
    reason: str = ""

    @model_validator(mode="after")
    def _retained_must_be_found(self) -> GapSearchRound:
        stray = sorted(set(self.sources_retained) - set(self.sources_found))
        if stray:
            raise ValueError(
                f"gap {self.gap_id} round {self.round_index}: retained sources that "
                f"this round did not find: {', '.join(stray)}"
            )
        return self


class ClosureStop(str, Enum):
    """Why the closure loop stopped — recorded, never inferred later."""

    NO_IMPORTANT_GAPS = "no_important_gaps"
    ALL_GAPS_RESOLVED = "all_gaps_resolved"
    MAX_ROUNDS = "max_rounds"
    BUDGET_EXHAUSTED = "budget_exhausted"
    NO_NEW_SOURCES = "no_new_sources"
    NO_HIGH_QUALITY_SOURCES = "no_high_quality_sources"
    SCIENTIFIC_UNCERTAINTY = "scientific_uncertainty"
    ERROR = "error"


class GapClosureRecord(BaseModel):
    """The full provenance of one topic's evidence-closure phase.

    Written per run alongside the evidence packet so that "why does this
    chapter say the mechanism is uncertain?" is answerable from artifacts
    rather than from a model's recollection.
    """

    topic_id: str
    generated_at: datetime
    gaps: list[EvidenceGap] = Field(default_factory=list)
    rounds: list[GapSearchRound] = Field(default_factory=list)
    rounds_completed: int = Field(default=0, ge=0)
    search_requests: int = Field(default=0, ge=0)
    new_source_ids: list[str] = Field(default_factory=list)
    stop_reason: ClosureStop = ClosureStop.NO_IMPORTANT_GAPS
    stop_detail: str = ""
    #: Metered spend of the closure loop (2026-09-07): every gap-review call's
    #: usage and the cost at the pricing version named. Absent on records
    #: written before this field (their spend was printed but never recorded);
    #: the ledger reads only records that carry `cost_usd`.
    usage: list[StageUsage] = Field(default_factory=list)
    cost_usd: float | None = None
    pricing_version: str | None = None
    model: str | None = None
    #: The reviewer's own output for each round, verbatim, as loosely typed
    #: dicts. Kept because a model call is expensive and NOT reproducible: when
    #: the all-or-nothing merge refuses, the round's paid output was previously
    #: gone for good and the only way forward was to pay for it again. Untyped
    #: on purpose — this is an archival record of what a model returned, not a
    #: second schema to keep in step with the reviewer's.
    reviews: list[dict] = Field(default_factory=list)

    @model_validator(mode="after")
    def _rounds_reference_known_gaps(self) -> GapClosureRecord:
        known = {g.id for g in self.gaps}
        for r in self.rounds:
            if r.gap_id not in known:
                raise ValueError(f"search round references unknown gap id: {r.gap_id}")
        return self

    @property
    def important_gaps(self) -> list[EvidenceGap]:
        return [g for g in self.gaps if g.is_important]

    def important_gap_closure_rate(self) -> float | None:
        """The §23 headline metric: of the gaps that mattered, how many ended
        up materially better evidenced? ``None`` when there were none to close
        (an empty rate is not a 0% rate)."""
        important = self.important_gaps
        if not important:
            return None
        improved = sum(
            1
            for g in important
            if g.resolution_status in (GapResolution.CLOSED, GapResolution.PARTIAL)
        )
        return improved / len(important)


def validate_closure_record(
    record: GapClosureRecord, available_source_ids: set[str]
) -> list[str]:
    """Deterministic cross-checks over a closure record; empty list means OK.

    Mirrors ``validate_packet``: no model output is trusted to be internally
    consistent, and a gap may not claim sources the evidence store does not
    actually hold.
    """
    problems: list[str] = []

    seen: set[str] = set()
    for gap in record.gaps:
        if gap.id in seen:
            problems.append(f"duplicate gap id: {gap.id}")
        seen.add(gap.id)
        for sid in gap.source_ids_added:
            if sid not in available_source_ids:
                problems.append(f"gap {gap.id}: added source not in local corpus: {sid}")
        if gap.search_rounds_completed == 0 and gap.resolution_status is GapResolution.UNRESOLVED:
            problems.append(
                f"gap {gap.id}: marked unresolved without a single search round"
            )

    rounds_by_gap: dict[str, set[int]] = {}
    for r in record.rounds:
        if r.round_index in rounds_by_gap.setdefault(r.gap_id, set()):
            problems.append(f"gap {r.gap_id}: duplicate search round {r.round_index}")
        rounds_by_gap[r.gap_id].add(r.round_index)
        for sid in r.sources_retained:
            if sid not in available_source_ids:
                problems.append(
                    f"gap {r.gap_id} round {r.round_index}: retained source not in "
                    f"local corpus: {sid}"
                )

    for sid in record.new_source_ids:
        if sid not in available_source_ids:
            problems.append(f"closure record claims a source not in local corpus: {sid}")

    return problems
