"""Investigation tasks, diagnoses, attempts and checkpointed state.

One question, followed from "what is missing" to a supported, unresolved or
routed outcome. The records here are what makes the controller resumable and
auditable: every attempt says why it was chosen, what it sent, what came back
and what changed, and every paid step is bound to the question, the packet
version and the configuration it ran under.

Nothing here spends money or decides clinical meaning.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, model_validator

SCHEMA_VERSION = 1


def _digest(payload) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()


class EvidenceNeed(str, Enum):
    """What kind of source can answer the question (routes discovery)."""

    CLINICAL_GUIDANCE = "clinical_guidance"
    DRUG_SAFETY = "drug_safety"
    MECHANISM = "mechanism"
    OPERATIONAL = "operational"
    EFFECTIVENESS = "effectiveness"
    EPIDEMIOLOGY = "epidemiology"


class OriginKind(str, Enum):
    CONTRACT_REQUIREMENT = "contract_requirement"
    VERIFIER_FINDING = "verifier_finding"
    RESEARCHER_GAP = "researcher_gap"
    OPERATOR = "operator"


class Diagnosis(str, Enum):
    """Why the question is not (yet) answered. Each maps to a different repair."""

    SUPPORTED = "supported"
    NOT_DISCOVERED = "evidence_not_discovered"
    INACCESSIBLE = "source_discovered_but_inaccessible"
    ARTIFACT_INCOMPLETE = "stored_artifact_incomplete"
    EXTRACTION_FAILED = "extraction_failed"
    PASSAGE_OVERLOOKED = "relevant_passage_overlooked"
    PACKET_OMITTED = "packet_omitted_or_misrepresented_passage"
    CONTEXT_OMITTED = "outgoing_context_omitted_support"
    ARTICLE_DEFECT = "article_omitted_or_distorted_supported_content"
    SCIENTIFIC_UNCERTAINTY = "genuine_scientific_uncertainty"
    CONFLICTING_EVIDENCE = "conflicting_evidence"
    EDITORIAL_JUDGMENT = "requires_unsupported_specificity_or_editorial_judgment"


class Strategy(str, Enum):
    LOCAL_REREAD = "local_reread"  # assess passages already in the store
    EXPAND_CONTEXT = "expand_context"  # re-extract / widen a passage or table
    UPGRADE_ARTIFACT = "upgrade_artifact"  # official cascade for a held work
    EXTERNAL_SEARCH = "external_search"  # relationship-focused discovery
    ISSUER_SEARCH = "issuer_search"  # search the issuing authority directly
    BROADENED_SEARCH = "broadened_search"  # drop setting qualifiers, synonyms
    CONTEXT_REPAIR = "context_repair"  # pin the supporting passage in the request
    ROUTE_REVISION = "route_revision"  # writing-only defect
    RECORD_OUTCOME = "record_outcome"  # terminal record, no work


class TaskStatus(str, Enum):
    OPEN = "open"
    SUPPORTED = "supported"
    UNRESOLVED_UNCERTAINTY = "unresolved_scientific_uncertainty"
    UNRESOLVED_CONFLICT = "unresolved_conflicting_evidence"
    UNRESOLVED_LIMIT = "unresolved_attempt_or_budget_limit"
    UNRESOLVED_INACCESSIBLE = "unresolved_inaccessible"
    NEEDS_JUDGMENT = "needs_clinical_or_editorial_judgment"
    ROUTED_TO_REVISION = "routed_to_revision"
    NEEDS_RECONCILIATION = "needs_reconciliation"  # an interrupted paid step
    #: The assessment found nothing worth adding (redundant, irrelevant,
    #: insufficiently supported or out of scope): a legitimate end, not a failure.
    NO_USEFUL_ADDITION = "no_useful_addition"
    #: An assessment called the question uncertain but quoted no passage that
    #: establishes the uncertainty (#51 P7): a finite search did not establish
    #: an answer, which is not a finding that science lacks one.
    NOT_ESTABLISHED = "not_established_from_retrieved_corpus"


TERMINAL = frozenset(s for s in TaskStatus if s is not TaskStatus.OPEN)


class StopReason(str, Enum):
    """Why a task stopped, typed (#51 P8). `unresolved_attempt_or_budget_limit`
    covers several different stops; this field says which."""

    ANSWERED = "answered"
    ARTICLE_DEFECT = "article_defect_routed_to_revision"
    CONFLICT = "conflicting_evidence"
    UNCERTAINTY_STATED = "uncertainty_stated_by_a_source"
    UNCERTAINTY_UNQUOTED = "uncertainty_flag_without_a_quoted_passage"
    #: The originating question recorded the uncertainty (a disposition); not searched.
    UNCERTAINTY_DECLARED = "uncertainty_declared_by_the_question"
    ACCESS_BARRIER = "access_barrier"
    JUDGMENT_REQUIRED = "judgment_required"
    NO_USEFUL_ADDITION = "no_useful_addition"
    RECONCILIATION = "interrupted_paid_step"
    ATTEMPT_LIMIT = "attempt_limit"
    ASSESSMENT_LIMIT = "assessment_limit"
    NETWORK_BUDGET = "network_allowance_refused"
    PAID_STEP_REFUSED = "paid_step_refused"
    STRATEGIES_EXHAUSTED = "search_strategies_exhausted"
    LOCAL_FOLLOWUP_EXHAUSTED = "local_followup_exhausted"
    #: A limit stop whose site named no reason (a test asserts none exists).
    LIMIT_UNSPECIFIED = "limit_unspecified"


#: The stop a status implies when the controller gives none.
STATUS_STOP = {
    TaskStatus.SUPPORTED: StopReason.ANSWERED,
    TaskStatus.ROUTED_TO_REVISION: StopReason.ARTICLE_DEFECT,
    TaskStatus.UNRESOLVED_CONFLICT: StopReason.CONFLICT,
    TaskStatus.UNRESOLVED_UNCERTAINTY: StopReason.UNCERTAINTY_STATED,
    TaskStatus.NOT_ESTABLISHED: StopReason.UNCERTAINTY_UNQUOTED,
    TaskStatus.UNRESOLVED_INACCESSIBLE: StopReason.ACCESS_BARRIER,
    TaskStatus.NEEDS_JUDGMENT: StopReason.JUDGMENT_REQUIRED,
    TaskStatus.NO_USEFUL_ADDITION: StopReason.NO_USEFUL_ADDITION,
    TaskStatus.NEEDS_RECONCILIATION: StopReason.RECONCILIATION,
}


class Origin(BaseModel):
    kind: OriginKind
    id: str
    requirement_id: str | None = None
    finding_id: str | None = None
    finding_class: str | None = None  # e.g. evidence_inadequate / missing_contract_concept / writing
    #: Verifier lineage (closure repair, 2026-09-27), carried automatically
    #: from the finding so the operator need not remember it: why the
    #: verifier raised it, which claims it found inadequate for THIS
    #: obligation, and which candidate/verification it came from. The
    #: rejected claims stay usable as background evidence; they are shown to
    #: the assessment with the verifier's reason, never as an answer.
    reason: str | None = None
    rejected_claim_ids: list[str] = Field(default_factory=list)
    lineage: dict[str, str] = Field(default_factory=dict)


class ConceptGroup(BaseModel):
    """A facet of the question; a passage answers it when it matches ANY term.

    ``role`` says which part of the relationship the facet is: the question is
    answered only when every ``required`` group is matched in one passage.
    """

    role: str  # condition | population | intervention | setting | relationship
    terms: list[str]
    required: bool = True


class PassageRef(BaseModel):
    passage_id: str
    source_id: str
    start: int
    end: int
    text: str
    score: float = 0.0
    matched_roles: list[str] = Field(default_factory=list)
    completeness: str | None = None
    heading: str | None = None
    #: Page locator for a page-marked rendition (a book chapter), e.g.
    #: "PDF p.6 (printed p.1381)"; None for sources without page markers.
    locator: str | None = None
    #: The passage's section ancestry, root first, as the rendition's own
    #: heading levels establish it ("Electrical and Lightning Injuries",
    #: "ELECTRICAL INJURIES", ..., "COAGULATION DISORDERS"). Empty when the
    #: source has no heading structure: never guessed from keywords.
    section_path: list[str] = Field(default_factory=list)
    #: Confirmed copies of this passage in other stored records (same stored
    #: text of the same work) that share this assessment slot:
    #: [{"source_id", "passage_id", "locator", "basis"}]. Citations use the
    #: canonical ``source_id``; the aliases stay in provenance.
    aliases: list[dict] = Field(default_factory=list)
    #: "direct" / "comparison" / "" (unscoped) relative to the question's
    #: subject, read from ``section_path`` only (wmed.investigation.coverage).
    scope: str = ""


class AttemptOutcome(BaseModel):
    sources_found: list[str] = Field(default_factory=list)
    relevant_sources: list[str] = Field(default_factory=list)
    new_usable_passages: list[str] = Field(default_factory=list)
    artifact_upgrades: list[str] = Field(default_factory=list)
    admitted_claims: list[str] = Field(default_factory=list)
    corrected_claims: list[str] = Field(default_factory=list)
    resolved: bool = False
    #: Why the attempt did not answer the question (drives adaptation).
    failure: str | None = None
    detail: str = ""

    @property
    def progressed(self) -> bool:
        return bool(self.new_usable_passages or self.artifact_upgrades or self.admitted_claims
                    or self.corrected_claims or self.resolved)


class Attempt(BaseModel):
    index: int
    strategy: Strategy
    diagnosis: Diagnosis
    reason: str
    step_key: str
    inputs: dict = Field(default_factory=dict)
    outcome: AttemptOutcome = Field(default_factory=AttemptOutcome)
    cost_usd: float = 0.0
    cost_certain: bool = True
    packet_sha256_before: str | None = None
    packet_sha256_after: str | None = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ArticleContext(BaseModel):
    """Why an article needs this question answered (article-driven tasks)."""

    need: str  # the specific unanswered question or explanatory weakness
    established: str = ""  # what existing evidence already establishes
    wanted: str = ""  # what additional information would materially help
    intended_use: str = ""  # e.g. "field treatment paragraph for trek leaders"
    existing_passage: str = ""  # the article's current wording, if any


class InvestigationTask(BaseModel):
    task_id: str
    question: str
    origin: Origin
    population: str | None = None
    condition: str | None = None
    intervention: str | None = None
    setting: str | None = None
    relationship: str | None = None
    concepts: list[ConceptGroup] = Field(default_factory=list)
    #: query_version v1+v2: the facets main's (v1) derivation gives, used only to
    #: build the v1 half of the plan ([] = same as `concepts`).
    v1_concepts: list[ConceptGroup] = Field(default_factory=list)
    blocking: bool = True
    evidence_need: EvidenceNeed = EvidenceNeed.CLINICAL_GUIDANCE
    evidence_role: str = "direct_answer"
    acceptable_source_types: list[str] = Field(default_factory=list)
    #: The originating gap marked this as genuine uncertainty / conflict.
    declared_uncertainty: bool = False
    declared_conflict: bool = False
    #: Explicitly an editorial or clinical judgment the evidence cannot settle.
    declared_judgment: bool = False
    #: Facets were derived from free text, not authored: a lexical match of a
    #: packet claim is then not trusted as support for a verifier-raised question.
    facets_derived: bool = False
    #: Packet claims examined and found not to carry visible support for this
    #: question (so diagnosis moves on to evidence routes).
    discounted_claim_ids: list[str] = Field(default_factory=list)
    existing_claim_ids: list[str] = Field(default_factory=list)
    existing_source_ids: list[str] = Field(default_factory=list)
    existing_passage_ids: list[str] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.OPEN
    diagnosis: Diagnosis | None = None
    remaining_uncertainty: str = ""
    next_action: str = ""
    #: Typed reason the task stopped (None on records written before #51 P8).
    stop_reason: StopReason | None = None
    attempts: list[Attempt] = Field(default_factory=list)
    supporting_claim_ids: list[str] = Field(default_factory=list)
    supporting_passages: list[PassageRef] = Field(default_factory=list)
    associated_sources: list[str] = Field(default_factory=list)
    #: Premises for a judgment the evidence cannot make (claim ids).
    judgment_premises: list[str] = Field(default_factory=list)
    #: Operator actions this task still needs (never silently skipped).
    manual_actions: list[str] = Field(default_factory=list)
    #: A proposed answer that needs a NOVEL extrapolation (support assessor):
    #: recorded for physician review, never admitted to the packet.
    review_proposal: dict | None = None
    #: Contradictions the assessment found between inspected sources.
    contradictions: list[dict] = Field(default_factory=list)
    #: Which sources the question is ABOUT (textbook integration pass,
    #: 2026-09-26): "general" (any suitable evidence), "source" (what one
    #: named source says) or "comparison" (each named source, separately).
    #: For the last two, only ``required_source_ids`` may support the answer;
    #: other sources are context, never a substitute.
    source_scope: Literal["general", "source", "comparison"] = "general"
    required_source_ids: list[str] = Field(default_factory=list)
    #: Article-driven work: the article's specific need, what existing evidence
    #: already establishes, what would materially help, and the intended use.
    article_context: ArticleContext | None = None
    #: What the task is FOR. "evidence_gap" (the default, and what every task
    #: built from a gap is): a required question; it is resolved only by
    #: admitted, supported evidence. "enrichment": an optional article
    #: improvement, which may legitimately end with no useful addition. Never
    #: inferred from article_context: an article-driven task is optional only
    #: when it says so.
    purpose: Literal["evidence_gap", "enrichment"] = "evidence_gap"
    #: The assessment's disposition of the evidence it read (see support_assessor).
    disposition: str = ""
    #: What the last assessment actually inspected, per source, and the
    #: relevant material it did NOT (withheld tables, unshown matching
    #: sections): an absence conclusion is qualified by the latter.
    inspection_coverage: list[str] = Field(default_factory=list)
    inspection_coverage_limits: list[str] = Field(default_factory=list)
    #: Explicit parts of the question (operator spec) that the selected
    #: passages should cover together; empty = read from the question's
    #: enumeration, if any (wmed.investigation.coverage).
    components: list[ConceptGroup] = Field(default_factory=list)
    #: Per-component coverage of the last selection (selected /
    #: found_not_selected / extraction_blocked / not_found, then the
    #: assessment's own findings).
    component_coverage: list[dict] = Field(default_factory=list)
    #: Packet claims whose words match the question. Word overlap only
    #: NOMINATES them: their passages go to the bounded assessment, and they
    #: never close a required gap on their own (closure repair, 2026-09-27).
    candidate_claim_ids: list[str] = Field(default_factory=list)
    #: Private-book LEADS (wmed.evidence.book_reference.task_leads), one
    #: ``kind: "book_lead"`` record per configured rendition, looked up once
    #: when nothing local answers the question. Discovery only: kept apart from
    #: ``attempts`` so a lead never counts as an attempt, search or assessment,
    #: never steers strategy, never closes a gap and never enters a packet.
    book_leads: list[dict] = Field(default_factory=list)
    #: #51 P8: works cited by the held passages closest to the question
    #: (origin source, reference number, DOI/PMID, operator command). Leads
    #: only, recorded once per task like ``book_leads``: never evidence, never
    #: an attempt, never retrieved automatically.
    citation_leads: list[dict] = Field(default_factory=list)
    citation_leads_checked: bool = False
    #: Components the latest PARTIAL assessment left open, recorded when the
    #: controller routes the task to discovery for them (after the local
    #: route was tried); recorded for audit and for any provider that can
    #: focus a query on them. The original diagnosis stays on the attempts.
    open_components: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _scope_needs_sources(self):
        need = {"source": 1, "comparison": 2}.get(self.source_scope, 0)
        if len(set(self.required_source_ids)) < need:
            raise ValueError(f"source_scope {self.source_scope!r} needs at least {need} required_source_ids")
        return self

    @staticmethod
    def make_id(origin: Origin, question: str) -> str:
        # The identity uses the origin fields that existed when task ids were
        # first minted; the lineage fields (reason, rejected_claim_ids,
        # lineage; 2026-09-27) are provenance and must not change the id of a
        # task a stored investigation already knows.
        ident = origin.model_dump(mode="json", exclude={"reason", "rejected_claim_ids", "lineage"})
        return "q-" + _digest({"origin": ident, "question": " ".join(question.split())})[:12]

    @property
    def terminal(self) -> bool:
        return self.status in TERMINAL


class Budget(BaseModel):
    max_attempts_per_task: int = 4
    max_external_searches_per_task: int = 2
    max_assessments_per_task: int = 2
    max_new_sources_per_attempt: int = 3
    max_passages_per_assessment: int = 12
    #: After a partial answer: at most this many targeted LOCAL follow-ups
    #: for the components the assessment left open (wmed.investigation.followup).
    #: Each follow-up's assessment counts toward max_assessments_per_task (one
    #: hard total); this is a cap on how many of that total may be follow-ups.
    max_targeted_followups_per_task: int = 1
    #: Stage limit for this investigation run, checked BEFORE each paid step
    #: against settled + uncertain spend plus the step's own bound.
    max_cost_usd: float = 5.0


class PacketVersion(BaseModel):
    version: int
    sha256: str
    path: str
    produced_by: str
    task_ids: list[str] = Field(default_factory=list)
    publishable: bool = False


class StepRecord(BaseModel):
    """A checkpointed step. ``dispatching`` without ``settled`` on resume means
    a paid call may have been sent: it is never re-sent automatically."""

    step_key: str
    task_id: str
    strategy: Strategy
    state: str  # dispatching | settled | refused
    result: dict = Field(default_factory=dict)
    cost_usd: float = 0.0
    cost_certain: bool = True
    at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class InvestigationState(BaseModel):
    schema_version: int = SCHEMA_VERSION
    investigation_id: str
    topic_id: str
    purpose: str  # pre_draft_readiness | post_verification_repair | operator
    config_digest: str
    base_packet_sha256: str
    packets: list[PacketVersion] = Field(default_factory=list)
    tasks: list[InvestigationTask] = Field(default_factory=list)
    #: source id -> every task the source is relevant to (never first-owner).
    associations: dict[str, list[str]] = Field(default_factory=dict)
    steps: dict[str, StepRecord] = Field(default_factory=dict)
    budget: Budget = Field(default_factory=Budget)
    spent_usd: float = 0.0
    uncertain_spend: bool = False
    stopped_reason: str | None = None
    #: Set when the campaign's network allowance refused a request (or was
    #: already exhausted): later network steps are not attempted, local work
    #: continues. Distinct from ``stopped_reason`` (a paid-step refusal).
    network_budget_refused: str | None = None

    @property
    def working_packet(self) -> PacketVersion | None:
        return self.packets[-1] if self.packets else None

    def task(self, task_id: str) -> InvestigationTask:
        for t in self.tasks:
            if t.task_id == task_id:
                return t
        raise KeyError(task_id)

    def associate(self, source_id: str, task_id: str) -> None:
        ids = self.associations.setdefault(source_id, [])
        if task_id not in ids:
            ids.append(task_id)
        t = self.task(task_id)
        if source_id not in t.associated_sources:
            t.associated_sources.append(source_id)


def step_key(task_id: str, strategy: Strategy, inputs: dict, packet_sha256: str | None, config_digest: str) -> str:
    """Identity of one step: the question, what it does, with what, on which
    packet version under which configuration. A resumed run that reaches the
    same key reuses the settled result instead of paying again."""
    return "s-" + _digest({
        "task": task_id, "strategy": strategy.value, "inputs": inputs,
        "packet": packet_sha256, "config": config_digest,
    })[:16]
