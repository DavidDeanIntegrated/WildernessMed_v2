"""Topic definition, lifecycle state machine, and per-topic machine state.

Design note (deviation from spec §7, documented in docs/implementation-plan.md):
the human-authored curriculum (curriculum/topics.yaml) carries NO status field.
Machine-owned lifecycle state lives in state/topics-state.yaml so that hand
edits to the curriculum never collide with pipeline state transitions. Only
``transition()`` may produce a new status value.
"""

from __future__ import annotations

from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


PRIORITY_WEIGHT = {Priority.HIGH: 3, Priority.MEDIUM: 2, Priority.LOW: 1}


class Difficulty(str, Enum):
    FOUNDATIONAL = "foundational"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class TopicStatus(str, Enum):
    PENDING = "pending"
    RESEARCHING = "researching"
    RESEARCHED = "researched"
    DRAFTED = "drafted"
    VERIFICATION_PENDING = "verification_pending"
    FAILED = "failed"
    QUARANTINED = "quarantined"
    VERIFIED = "verified"
    PUBLISHED = "published"
    STALE = "stale"
    REVISION_PENDING = "revision_pending"


# The only legal lifecycle edges (spec §7). Anything not listed is rejected.
LEGAL_TRANSITIONS: dict[TopicStatus, frozenset[TopicStatus]] = {
    TopicStatus.PENDING: frozenset({TopicStatus.RESEARCHING}),
    TopicStatus.RESEARCHING: frozenset({TopicStatus.RESEARCHED, TopicStatus.FAILED}),
    TopicStatus.RESEARCHED: frozenset({TopicStatus.DRAFTED, TopicStatus.RESEARCHING}),
    TopicStatus.DRAFTED: frozenset({TopicStatus.VERIFICATION_PENDING}),
    TopicStatus.VERIFICATION_PENDING: frozenset({TopicStatus.VERIFIED, TopicStatus.FAILED}),
    # FAILED -> DRAFTED is the revision path: a verification failure with no
    # critical errors is revisable in place (Sol reviser produces a corrected
    # draft, which then re-enters verification). Unrevisable failures go to
    # QUARANTINED; a full redo goes back to RESEARCHING.
    TopicStatus.FAILED: frozenset(
        {TopicStatus.QUARANTINED, TopicStatus.RESEARCHING, TopicStatus.DRAFTED}
    ),
    # QUARANTINED exits require an explicit human decision: RESEARCHING for a
    # full redo (`wmed requeue`), DRAFTED when a human sanctions revising the
    # quarantined draft in place (`wmed revise --from-quarantine`). Publication
    # still requires a full verification pass either way.
    TopicStatus.QUARANTINED: frozenset({TopicStatus.RESEARCHING, TopicStatus.DRAFTED}),
    TopicStatus.VERIFIED: frozenset({TopicStatus.PUBLISHED}),
    TopicStatus.PUBLISHED: frozenset({TopicStatus.STALE}),
    TopicStatus.STALE: frozenset({TopicStatus.REVISION_PENDING}),
    TopicStatus.REVISION_PENDING: frozenset({TopicStatus.RESEARCHING}),
}


#: Edges that exist ONLY for an ADJUDICATED REPLACEMENT, and are unreachable
#: through `advance()`.
#:
#: VERIFIED used to mean, operationally, "the last verifier emitted a
#: publishable verdict". Its real lifecycle meaning is "this exact artifact has
#: completed the medical governance process required for publication", and a
#: physician-adjudicated replacement satisfies that without a publishable
#: verdict. Rather than widen `LEGAL_TRANSITIONS` — which would let ANY caller
#: mark a published topic verified — the edge lives in its own table, reachable
#: only through `TopicState.advance_adjudicated`, whose only caller is the
#: guarded promotion in `wmed.publication.promotion`. That function refuses
#: unless the publication decision for the exact candidate is recomputed as
#: ALLOWED on the ADJUDICATED_FINAL_ACCEPTANCE basis.
ADJUDICATED_TRANSITIONS: dict[TopicStatus, frozenset[TopicStatus]] = {
    TopicStatus.PUBLISHED: frozenset({TopicStatus.VERIFIED}),
    # The symmetric edge for a chapter that has NEVER published. Path B lets an
    # initially non-publishable verdict become publication-authorized through
    # deterministic reconciliation plus physician adjudication — but the only
    # ordinary route into VERIFIED runs through `wmed verify`, which takes it
    # only on a publishable verdict. Without this edge a first chapter could
    # complete every governance step and have no lifecycle state that said so.
    #
    # It is NOT "accepted means verified": like the replacement edge it is
    # unreachable through `advance()`, and its only caller recomputes the whole
    # publication decision for the exact candidate, packet and verification
    # record before taking it.
    TopicStatus.DRAFTED: frozenset({TopicStatus.VERIFIED}),
    # ...and the state that verification ACTUALLY leaves such a chapter in.
    # The DRAFTED edge above cannot serve the case it was written for on its
    # own: `wmed verify` moves a drafted topic through VERIFICATION_PENDING to
    # FAILED whenever the verdict is not publishable, which is precisely the
    # verdict Path B exists to adjudicate. So the chapter Path B describes is
    # never sitting in DRAFTED by the time there is anything to adjudicate, and
    # without this edge it would, in the words above, "complete every
    # governance step and have no lifecycle state that said so".
    #
    # FAILED only, deliberately. QUARANTINED is the unrevisable failure and
    # keeps its human-decision exits; this edge is for the revisable one, and
    # like the others it is unreachable through `advance()` and refused unless
    # its caller recomputes the whole publication decision as ALLOWED on the
    # ADJUDICATED_FINAL_ACCEPTANCE basis for these exact bytes.
    TopicStatus.FAILED: frozenset({TopicStatus.VERIFIED}),
    # QUARANTINED (2026-09-28), for ONE case only: the verifier's own, finished
    # `human_review_required` on the topic's canonical verification. That
    # verdict is not revisable, so `wmed verify` quarantines it — yet it is the
    # verdict that asks for a human decision, and Path B is where that decision
    # is recorded. Without this edge a candidate the gate authorizes on an
    # adjudicated final acceptance could never reach VERIFIED, and the same
    # bytes cannot be re-adopted. Every other quarantine (fail, research
    # required, code-produced or incomplete verdicts) is refused by the only
    # caller, `promotion.promote_adjudicated_candidate`, and keeps its
    # human-decision exits.
    TopicStatus.QUARANTINED: frozenset({TopicStatus.VERIFIED}),
}


#: Edges that exist ONLY for a CLEAN VERIFIER-DIRECT REPLACEMENT of an already
#: published chapter, and are unreachable through `advance()` and through
#: `advance_adjudicated()`.
#:
#: The adjudicated table above covers a replacement whose verifier verdict was
#: NOT publishable and whose authorization comes from a bound final acceptance.
#: A replacement the verifier passed outright had no route at all: the
#: ordinary edges out of PUBLISHED re-derive the artifact through research,
#: drafting and a fresh verification, and the adjudicated edge refuses a
#: verifier-direct decision on purpose. This table is the third route and it
#: is as narrow as the second: its only caller is
#: `wmed.publication.promotion.promote_verified_replacement`, which recomputes
#: the publication decision from the exact candidate, packet, verification
#: record and pair binding, requires it to come back ALLOWED on the
#: VERIFIER_DIRECT basis with DIRECT lineage, AND requires a physician-approved
#: final acceptance bound to those exact bytes. It never relabels the decision
#: as adjudicated: `verification_basis` stays VERIFIER and the physician
#: approval travels separately in `TopicState.replacement`.
VERIFIED_REPLACEMENT_TRANSITIONS: dict[TopicStatus, frozenset[TopicStatus]] = {
    TopicStatus.PUBLISHED: frozenset({TopicStatus.VERIFIED}),
}

#: The ONE edge for replacing a candidate that is VERIFIED but was never
#: published (2026-09-17). A physician's review can ask for wording changes to
#: bytes the verifier already passed; the ordinary table has no way back from
#: VERIFIED except publication, so the only honest route is to take the
#: successor to DRAFTED with nothing inherited: it must be verified afresh and
#: accepted afresh. Unreachable through `advance()`, `advance_adjudicated()`
#: and `advance_verified_replacement()`; its only intended caller is
#: `wmed.publication.adoption.replace_verified_candidate`, which refuses any
#: topic with publication history (published replacement keeps its own rules).
UNPUBLISHED_REPLACEMENT_TRANSITIONS: dict[TopicStatus, frozenset[TopicStatus]] = {
    TopicStatus.VERIFIED: frozenset({TopicStatus.DRAFTED}),
}

#: The edge name recorded in provenance for the verifier-direct route.
VERIFIER_DIRECT_REPLACEMENT_EDGE = "verifier_direct_replacement"


class VerificationBasis(str, Enum):
    """WHY a topic is in VERIFIED. Provenance, never a claim about the verifier.

    `ADJUDICATED_FINAL_ACCEPTANCE` deliberately does not say "verifier pass":
    the verifier's own verdict stays whatever it was, on the verification
    record and in the published frontmatter.
    """

    VERIFIER = "verifier"
    ADJUDICATED_FINAL_ACCEPTANCE = "adjudicated_final_acceptance"


class IllegalTransitionError(ValueError):
    def __init__(self, current: TopicStatus, new: TopicStatus):
        super().__init__(f"illegal topic state transition: {current.value} -> {new.value}")
        self.current = current
        self.new = new


def transition(current: TopicStatus, new: TopicStatus) -> TopicStatus:
    """Validate and return the new status. The single choke point for state."""
    if new not in LEGAL_TRANSITIONS.get(current, frozenset()):
        raise IllegalTransitionError(current, new)
    return new


def transition_verified_replacement(current: TopicStatus, new: TopicStatus) -> TopicStatus:
    """Validate the verifier-direct replacement edge. Accepts ONLY that edge:
    it cannot walk the ordinary lifecycle and cannot take the adjudicated
    table's DRAFTED edge."""
    if new not in VERIFIED_REPLACEMENT_TRANSITIONS.get(current, frozenset()):
        raise IllegalTransitionError(current, new)
    return new


def transition_unpublished_replacement(current: TopicStatus, new: TopicStatus) -> TopicStatus:
    """Validate the unpublished-verified replacement edge (VERIFIED -> DRAFTED) only."""
    if new not in UNPUBLISHED_REPLACEMENT_TRANSITIONS.get(current, frozenset()):
        raise IllegalTransitionError(current, new)
    return new


def transition_adjudicated(current: TopicStatus, new: TopicStatus) -> TopicStatus:
    """Validate an adjudicated edge. Never a substitute for `transition`: it
    accepts ONLY the extra edges, so it cannot be used to walk the ordinary
    lifecycle, and the ordinary walk cannot reach these."""
    if new not in ADJUDICATED_TRANSITIONS.get(current, frozenset()):
        raise IllegalTransitionError(current, new)
    return new


class ReviewPolicy(BaseModel):
    interval_months: int = 12
    next_review: date | None = None


class Topic(BaseModel):
    """One curriculum entry (human-authored; no lifecycle state here)."""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    title: str
    domain: str
    category: str = "illness"
    priority: Priority = Priority.MEDIUM
    difficulty: Difficulty = Difficulty.INTERMEDIATE
    # Short search vocabulary for retrieval (e.g. "acute mountain sickness");
    # falls back to the title when empty. Long composite titles make poor
    # exact-phrase queries.
    search_terms: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    related: list[str] = Field(default_factory=list)
    expected_sources: list[str] = Field(default_factory=list)
    pinned: bool = False
    # Human editorial guidance passed verbatim to the writer/reviser (e.g.
    # "expand pathophysiology depth"). Style and emphasis only — it can never
    # override evidence constraints; every claim still needs corpus support
    # and full verification.
    guidance: str | None = None
    human_review_required: bool = False
    review: ReviewPolicy = Field(default_factory=ReviewPolicy)

    @field_validator("prerequisites", "related")
    @classmethod
    def _no_self_reference_dupes(cls, v: list[str]) -> list[str]:
        if len(v) != len(set(v)):
            raise ValueError("duplicate entries")
        return v


class ReplacementPromotion(BaseModel):
    """Provenance of the last guarded replacement promotion.

    Written only by `wmed.publication.promotion.promote_verified_replacement`.
    It exists so the verifier-direct route stays distinguishable forever from
    the adjudicated one without falsifying `verification_basis`: the basis
    says the verifier passed these bytes, and this record says a physician
    also approved exactly these bytes, which evaluation proved it, and which
    active publication the promotion was made against.
    """

    model_config = ConfigDict(extra="forbid")

    edge: str
    from_status: TopicStatus
    to_status: TopicStatus
    promoted_on: date
    publication_decision: str
    verification_basis: str
    verification_lineage: str
    candidate_sha256: str
    evidence_packet_sha256: str
    verification_sha256: str
    verification_pair_binding_sha256: str
    final_acceptance_sha256: str
    physician_approved: bool
    physician_reviewer: str
    physician_decided_on: date | None = None
    #: The packet digest of the active published bundle at promotion time —
    #: the publication this candidate replaces. The bundle itself is untouched
    #: here; the publisher archives it at publication.
    superseded_packet_sha256: str


class TopicState(BaseModel):
    """Machine-owned lifecycle record for one topic.

    What is NOT here, on purpose: physician review. Review is a property of
    one exact published artifact — a physician approves BYTES, bound by digest
    in the final-acceptance record — not of the topic's lifecycle. A
    `human_reviewed` flag lived here from the first schema and was never
    written by any code path, so every published chapter carried `false` in
    state beside `true` in its frontmatter. The published frontmatter is
    derived from the digest-bound approval at publication (`publication.
    publish.physician_reviewed_for`) and is the only place the fact is stated;
    `check_published_review_state` re-derives it from durable provenance.

    Unknown keys are rejected so a retired field cannot linger in the YAML and
    read as live state.
    """

    model_config = ConfigDict(extra="forbid")

    status: TopicStatus = TopicStatus.PENDING
    last_researched: date | None = None
    last_verified: date | None = None
    last_published: date | None = None
    evidence_through: date | None = None
    next_review: date | None = None
    stale_reason: str | None = None
    #: Why this topic last entered VERIFIED. None on states written before the
    #: adjudicated route existed, which is honest: unrecorded, not "verifier".
    verification_basis: VerificationBasis | None = None
    #: The exact artifact that basis refers to, when it was digest-bound.
    verified_candidate_sha256: str | None = None
    #: Provenance of the last verifier-direct replacement promotion, if the
    #: topic ever took that edge. None otherwise, and never invented.
    replacement: ReplacementPromotion | None = None

    def advance(self, new: TopicStatus) -> TopicState:
        return self.model_copy(update={"status": transition(self.status, new)})

    def advance_verified_replacement(self, new: TopicStatus) -> TopicState:
        """Take the verifier-direct replacement edge. Callers must have
        established every guard themselves — `wmed.publication.promotion.
        promote_verified_replacement` is the only intended caller."""
        return self.model_copy(update={"status": transition_verified_replacement(self.status, new)})

    def advance_unpublished_replacement(self, new: TopicStatus) -> TopicState:
        """Take the unpublished-verified replacement edge. The successor
        inherits NO verification: last_verified, verification_basis,
        verified_candidate_sha256 and replacement provenance are cleared.
        `wmed.publication.adoption.replace_verified_candidate` is the only
        intended caller; it establishes every guard first."""
        if self.last_published is not None:
            raise IllegalTransitionError(self.status, new)
        return self.model_copy(update={
            "status": transition_unpublished_replacement(self.status, new),
            "last_verified": None, "verification_basis": None,
            "verified_candidate_sha256": None, "replacement": None,
        })

    def advance_adjudicated(self, new: TopicStatus) -> TopicState:
        """Take an adjudicated-replacement edge. Callers must have established
        the governance precondition themselves — `wmed.publication.promotion`
        is the only place that does, and the only intended caller."""
        return self.model_copy(update={"status": transition_adjudicated(self.status, new)})
