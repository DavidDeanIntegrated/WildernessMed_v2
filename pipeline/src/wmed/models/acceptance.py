"""Acceptance records: what the governance process concluded (Stage 3, Stage 5).

Two different things live here and the distinction is the whole point.

`AcceptanceResult` is the output of the FINITE acceptance criteria — is this
chapter finished? It is recomputed from the artifact every time and belongs to
no particular moment.

`FinalAcceptanceRecord` is a durable statement about ONE EXACT ARTIFACT: the
complete governance process concluded, on this date, that this candidate is
finished and that a physician approved it. It is the only thing that can
authorize publication of a chapter whose verifier verdict was not publishable —
and it can do that only because it is bound by digest to the artifact it
describes. Every field defaults to the refusing value: an acceptance record
that omits something has not established it.

A verifier verdict is never rewritten by any of this. What the verifier
concluded is immutable provenance; whether the process as a whole authorized
publication is a separate question with a separate record.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.run import (
    TERMINAL_DISPOSITIONS,
    ArtifactBinding,
    IssueAdjudication,
    Verdict,
)


class Blocker(BaseModel):
    criterion: str
    detail: str


class AcceptanceResult(BaseModel):
    topic_id: str
    accepted: bool
    blockers: list[Blocker] = Field(default_factory=list)
    advisories: list[str] = Field(default_factory=list)
    #: Criteria that were not evaluated because their input was absent. These
    #: BLOCK: an unevaluated criterion is not a passed one.
    not_evaluated: list[str] = Field(default_factory=list)
    #: Dimension resolutions acceptance DERIVED deterministically for this exact
    #: candidate (see `derive_reference_resolution`). Recorded beside the human
    #: ones so the publication gate re-runs the same basis; never a human
    #: decision, and never a rewrite of the verifier's own boolean.
    derived_dimension_resolutions: list[DimensionResolution] = Field(default_factory=list)

    @property
    def summary(self) -> str:
        if self.accepted:
            return "ACCEPTED — every acceptance criterion is satisfied"
        return f"NOT ACCEPTED — {len(self.blockers)} blocker(s)"


class VerificationDimension(str, Enum):
    """The verifier's three dimension judgements, named so a later, exact
    artifact can be spoken about separately from the one the verifier saw."""

    NUMERIC_CLAIMS = "numeric_claims"
    REFERENCES = "references"
    GUIDELINE_CURRENCY = "guideline_currency"


class ResolutionBasis(str, Enum):
    """HOW a dimension is satisfied for the CURRENT candidate.

    An allowlist, like PUBLISHABLE_VERDICTS and TERMINAL_DISPOSITIONS: a basis
    invented later resolves nothing until someone deliberately adds it here.
    """

    #: Code re-ran the check against THESE bytes and it passed. The resolution
    #: asserts no fact of its own — it only says which evaluation is
    #: authoritative, and the check must actually pass in the same evaluation.
    DETERMINISTIC_CURRENT_STATE = "deterministic_current_state"
    #: No deterministic check exists, so a named human decided — but only on
    #: the back of specific verifier findings that are themselves terminally
    #: adjudicated in the same evaluation.
    EVIDENCE_CLOSURE_PLUS_PHYSICIAN_ADJUDICATION = "evidence_closure_plus_physician_adjudication"


class DimensionResolution(BaseModel):
    """One verification dimension, resolved for ONE exact candidate.

    The verifier's `references_verified` / `guideline_currency_verified` /
    `numeric_claims_verified` describe the artifact the verifier read. They are
    immutable provenance and this never rewrites them. What it adds is the
    other half of the sentence: whether the dimension holds for the artifact in
    front of us NOW, and on what basis.

    It works in one direction only. A resolution can say a stale FALSE no
    longer describes this candidate; nothing here can excuse a check that fails
    against these bytes, and a stale TRUE never survives one either — the
    deterministic criteria block on their own terms regardless.
    """

    dimension: VerificationDimension
    #: Defaults to the refusing value, like every other field in this module.
    resolved: bool = False
    basis: ResolutionBasis | None = None
    binding: ArtifactBinding | None = None
    #: For EVIDENCE_CLOSURE_PLUS_PHYSICIAN_ADJUDICATION: the verifier findings
    #: this resolution rests on. Each must terminally reconcile in the same
    #: evaluation, so the resolution falls with them.
    supporting_issue_ids: list[str] = Field(default_factory=list)
    #: For DETERMINISTIC_CURRENT_STATE: which checks were re-run, for a reader.
    supporting_checks: list[str] = Field(default_factory=list)
    #: Evidence the resolution RESTS ON, named so publication can check it is
    #: still there. A currency decision made because two guidelines were
    #: retrieved is not a decision about a packet those guidelines left.
    supporting_source_ids: list[str] = Field(default_factory=list)
    decided_by: str = ""
    reason: str = ""


class EditorialIntegrityStatus(str, Enum):
    """Did the chapter's medical semantics survive editorial transformation?"""

    #: The deterministic comparator found nothing blocking.
    PASSED = "passed"
    #: It found something, and every finding was terminally adjudicated by a
    #: human — the authorized-correction case. The finding STAYS on the record.
    ADJUDICATED = "adjudicated"
    #: Anything else, including "we never ran the comparison".
    UNRESOLVED = "unresolved"


class EditorialIntegrity(BaseModel):
    """The integrity state of the candidate's prose, and what was decided.

    An authorized physician correction is an expected semantic change, not the
    absence of one. Recording it as ADJUDICATED with the finding still listed
    keeps that honest: the system never pretends the comparator found nothing.
    """

    status: EditorialIntegrityStatus = EditorialIntegrityStatus.UNRESOLVED
    #: What was compared with what, in words, for the human reading this later.
    comparison: str = ""
    blocking_finding_ids: list[str] = Field(default_factory=list)
    adjudications: list[IssueAdjudication] = Field(default_factory=list)

    @property
    def unresolved_finding_ids(self) -> list[str]:
        terminal = {
            a.source_issue_id for a in self.adjudications if a.disposition in TERMINAL_DISPOSITIONS
        }
        return [i for i in self.blocking_finding_ids if i not in terminal]

    @property
    def resolved(self) -> bool:
        if self.status is EditorialIntegrityStatus.PASSED:
            return not self.blocking_finding_ids
        if self.status is EditorialIntegrityStatus.ADJUDICATED:
            return bool(self.blocking_finding_ids) and not self.unresolved_finding_ids
        return False


class CoverageSummary(BaseModel):
    """Contracted mechanistic coverage, as counts.

    Counts, not a boolean, so the record says how much of what was required —
    and generically: no topic's numbers are written into any policy.
    """

    #: False ONLY when the curriculum declares no mechanism contract for the
    #: topic, so nothing specific was ever promised and there is nothing to
    #: cover. Recorded rather than inferred: "no contract was declared" and
    #: "a contract was declared and we did not check it" must never look the
    #: same, and the second still blocks.
    #:
    #: Defaults to True so every record written before this field describes a
    #: real contract, which is what those records meant. It is not a bypass:
    #: when the curriculum HAS a contract, the publication gate recomputes
    #: coverage from that contract and the packet (`_current_state_failures`)
    #: instead of trusting this record, so a record claiming inapplicability
    #: for a contracted topic fails there regardless.
    applicable: bool = True
    contract_domain: str = ""
    requirements_total: int = 0
    requirements_covered: int = 0
    groups_total: int = 0
    groups_covered: int = 0
    #: Groups the contract declares OPTIONAL that this packet does not
    #: satisfy. Reported, never blocking: the writer preflight has excused
    #: them since optional groups existed, and `complete` used to disagree
    #: because it compared raw group counts (backlog item 15). Empty for
    #: every record written before this field, so their meaning is unchanged.
    groups_optional_unsatisfied: list[str] = Field(default_factory=list)
    uncovered_requirement_ids: list[str] = Field(default_factory=list)

    @property
    def complete(self) -> bool:
        if not self.applicable:
            return True
        if self.requirements_total <= 0:
            return False
        return (
            self.requirements_covered == self.requirements_total
            and self.groups_covered + len(self.groups_optional_unsatisfied) == self.groups_total
            and not self.uncovered_requirement_ids
        )

    @property
    def describe(self) -> str:
        if not self.applicable:
            return "no mechanism contract is declared for this topic"
        return (
            f"{self.requirements_covered}/{self.requirements_total} requirements, "
            f"{self.groups_covered}/{self.groups_total} groups"
        )


class PhysicianApproval(BaseModel):
    """A named human approving a NAMED artifact.

    `candidate_sha256` is what makes this different from a boolean: it records
    which bytes were read. Approval of one draft is not approval of a later
    one, however small the change looked to whoever made it.
    """

    approved: bool = False
    reviewer: str = ""
    decided_on: date | None = None
    candidate_sha256: str = ""
    statement: str = ""


class FinalAcceptanceRecord(BaseModel):
    """The completed governance process, bound to one exact artifact.

    Supplying this to the publication gate is not an override. Every field is
    re-checked against the live verification record and the live candidate
    bytes; the record cannot assert anything the gate does not verify.
    """

    topic_id: str
    candidate_path: str = ""
    #: Digest of the canonicalized candidate (`publication.identity`).
    candidate_sha256: str = ""
    #: Digest of the verification record this acceptance reconciles, taken
    #: after issue-id assignment — the form adjudications are written against.
    verification_sha256: str = ""
    #: Digest of the exact frozen evidence packet this acceptance was decided
    #: against. Empty on records written before packet binding: they load and
    #: stay readable, and the publication gate refuses them for a NEW
    #: adjudicated authorization rather than assuming which packet they meant.
    evidence_packet_sha256: str = ""
    #: Digest of the VerificationPairBinding that proved the verification above
    #: actually evaluated the candidate and packet above.
    #:
    #: The three digests before this one are necessary and NOT sufficient. A
    #: verification digest covers the verifier's conclusions, so several clean
    #: PASS records legitimately share one; restating candidate, packet and
    #: verification together therefore says only that someone wrote three
    #: digests down at acceptance time. This names the immutable
    #: verification-time proof instead, and publication refuses unless the
    #: binding it resolves is this one.
    #:
    #: None on records written before pair binding existed. They stay readable
    #: and are never given a fabricated value; publication refuses them for a
    #: NEW authorization rather than assuming which evaluation they meant.
    verification_pair_binding_sha256: str | None = None
    #: Immutable provenance: what the verifier actually concluded. Recorded so
    #: a reader can see that acceptance did not require a PASS, and never
    #: rewritten to one.
    verification_verdict: Verdict | None = None
    verification_run: str = ""
    #: The finite acceptance criteria, as evaluated against this candidate.
    medical_acceptance: AcceptanceResult
    #: Human decisions about the verifier's blocking findings, by issue id.
    adjudications: list[IssueAdjudication] = Field(default_factory=list)
    #: How each verifier dimension stands for THIS candidate, where the
    #: verifier's own judgement was made about an earlier one.
    dimension_resolutions: list[DimensionResolution] = Field(default_factory=list)
    coverage: CoverageSummary | None = None
    editorial: EditorialIntegrity | None = None
    physician: PhysicianApproval | None = None
    recorded_at: datetime | None = None
    recorded_by: str = ""
    notes: str = ""


# `AcceptanceResult` references `DimensionResolution`, defined after it.
AcceptanceResult.model_rebuild()
