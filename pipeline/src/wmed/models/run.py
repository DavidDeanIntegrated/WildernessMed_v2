"""Run manifest and verification models (spec §21, §33). No secrets ever."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class RunStatus(str, Enum):
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    QUARANTINED = "quarantined"


class RunManifest(BaseModel):
    run_id: str
    topic: str
    started_at: datetime
    finished_at: datetime | None = None
    pipeline_version: str
    git_commit_before: str | None = None
    research_model: str | None = None
    writer_model: str | None = None
    verifier_model: str | None = None
    # Which provider served each role (benchmark comparison across runs).
    # Optional so manifests written before per-role providers existed load.
    research_provider: str | None = None
    writer_provider: str | None = None
    verifier_provider: str | None = None
    status: RunStatus = RunStatus.RUNNING


class Verdict(str, Enum):
    PASS = "pass"
    PASS_WITH_CORRECTIONS = "pass_with_corrections"
    FAIL = "fail"
    HUMAN_REVIEW_REQUIRED = "human_review_required"
    # Research-depth upgrade §13: the draft's problem is the CORPUS, not the
    # prose. Editing cannot fix it, so it routes back to the gap loop rather
    # than to the reviser. Like every other non-PASS verdict it cannot publish.
    RESEARCH_REQUIRED = "research_required"
    # The medicine is sound and the evidence is adequate, but real errors remain
    # that editing can fix. Added 2026-08-28 after the AMS v3 cycles kept
    # landing on 0 criticals with reviser-class majors: FAIL routed that to
    # quarantine and RESEARCH_REQUIRED sent it back to a gap loop with nothing
    # to search, when the reviser was the obvious destination. NOT publishable
    # — "revisions required" is the point of the name.
    PASS_WITH_REVISIONS = "pass_with_revisions"


#: The ONLY verdicts under which a report may ever be published. Fail-closed
#: on purpose: a verdict added later is non-publishable until someone
#: deliberately adds it here, rather than publishable until someone remembers
#: to block it. PASS_WITH_REVISIONS is deliberately absent: it means the draft
#: needs work before it is fit to publish, not that the work is optional.
PUBLISHABLE_VERDICTS = frozenset({Verdict.PASS, Verdict.PASS_WITH_CORRECTIONS})

#: Verdicts the automated revise->reverify loop may act on. A verdict here is
#: still only revisable when no CRITICAL error is outstanding — that check
#: lives in `is_revisable` and is not negotiable per verdict.
REVISABLE_VERDICTS = frozenset(
    {Verdict.PASS, Verdict.PASS_WITH_CORRECTIONS, Verdict.PASS_WITH_REVISIONS}
)


class IssueType(str, Enum):
    """What KIND of problem a verifier finding is (§14) — which decides where
    it gets routed: prose problems to the reviser, corpus problems to the
    evidence-gap loop."""

    WRITING = "writing"
    EVIDENCE = "evidence"
    CLINICAL = "clinical"
    CITATION = "citation"
    RESEARCH_GAP = "research_gap"
    #: Stage 2: a claim that the COVERAGE CONTRACT itself omitted something
    #: materially important — as distinct from RESEARCH_GAP, which means a
    #: concept already in scope is inadequately evidenced. Deliberately NOT in
    #: RESEARCH_ISSUE_TYPES: a challenge is adjudicated against the contract
    #: before anything is searched, and widening a human-authored contract is
    #: a human act.
    CONTRACT_CHALLENGE = "contract_challenge"


#: Issue types that no amount of rewriting can fix — they need more evidence.
RESEARCH_ISSUE_TYPES = frozenset({IssueType.EVIDENCE, IssueType.RESEARCH_GAP})


class FindingClass(str, Enum):
    """WHY a finding is a finding — the typed reason acceptance reads (Stage 3).

    `issue_type` says which STAGE a finding routes to. This says whether the
    finding is a defect in the medicine or a preference about the prose, which
    is a different question and the one that decides whether a chapter is
    finished. Deliberately open at the bottom: `UNCLASSIFIED` is the default,
    and it BLOCKS.
    """

    # --- medical defects: these block -------------------------------------
    FACTUAL_ERROR = "factual_error"
    UNSUPPORTED_RECOMMENDATION = "unsupported_recommendation"
    NUMERIC_DISCREPANCY = "numeric_discrepancy"
    CITATION_MISATTRIBUTION = "citation_misattribution"
    OMITTED_CONTRAINDICATION = "omitted_contraindication"
    EPISTEMIC_OVERSTATEMENT = "epistemic_overstatement"
    LOST_QUALIFICATION = "lost_qualification"
    MISSING_CONTRACT_CONCEPT = "missing_contract_concept"
    EVIDENCE_INADEQUATE = "evidence_inadequate"

    # --- editorial preferences: these do not block -------------------------
    STYLISTIC_PREFERENCE = "stylistic_preference"
    OUT_OF_CONTRACT_DEPTH = "out_of_contract_depth"
    NEWER_REVIEW_PREFERENCE = "newer_review_preference"
    CITATION_PLACEMENT_UNAMBIGUOUS = "citation_placement_unambiguous"
    #: Assigned by CODE, never offered to the verifier (tuning cycle v2): an
    #: absence finding (missing concept, inadequate evidence) whose every
    #: verification unit is content the contract marks optional. The contract
    #: allows the chapter to omit it, so it cannot block publication.
    OPTIONAL_CONTRACT_CONTENT = "optional_contract_content"

    #: Nothing said which kind this is. Blocks, on purpose.
    UNCLASSIFIED = "unclassified"


#: The ONLY finding classes that do not block final acceptance.
#:
#: An ALLOWLIST OF ADVISORY classes, not a blocklist of medical ones — and the
#: direction matters. Enumerating what blocks would make a class nobody
#: enumerated silently non-blocking, so a verifier inventing a new finding type
#: would weaken the gate by accident. Enumerating what is advisory means an
#: unrecognised class blocks, which fails the same way PUBLISHABLE_VERDICTS
#: does. Adding to this set is a deliberate policy decision.
NON_BLOCKING_FINDING_CLASSES = frozenset(
    {
        FindingClass.STYLISTIC_PREFERENCE,
        FindingClass.OUT_OF_CONTRACT_DEPTH,
        FindingClass.NEWER_REVIEW_PREFERENCE,
        FindingClass.CITATION_PLACEMENT_UNAMBIGUOUS,
        FindingClass.OPTIONAL_CONTRACT_CONTENT,
    }
)


class IssueDisposition(str, Enum):
    """How one verifier finding was accounted for.

    Acceptance reconciles findings by IDENTITY, and this is what an
    adjudication says about the finding it names. Everything not on
    `TERMINAL_DISPOSITIONS` blocks — including the absence of an adjudication
    altogether, which is the common case and the one that matters.
    """

    #: Terminal: the finding is dealt with and the chapter may proceed.
    RESOLVED = "resolved"
    NON_BLOCKING_ADVISORY = "non_blocking_advisory"
    ALREADY_COVERED_BY_CONTRACT = "already_covered_by_contract"
    GENUINE_SCIENTIFIC_UNCERTAINTY = "genuine_scientific_uncertainty"

    #: Blocking: real work is outstanding, and each names WHO must do it.
    CONTRACT_DEFICIENCY = "contract_deficiency"
    RESEARCH_REQUIRED = "research_required"
    REVISION_REQUIRED = "revision_required"
    HUMAN_REVIEW_REQUIRED = "human_review_required"


#: Dispositions under which a finding is finished with.
#:
#: An allowlist, like PUBLISHABLE_VERDICTS and NON_BLOCKING_FINDING_CLASSES
#: before it: a disposition added later blocks until someone deliberately adds
#: it here. GENUINE_SCIENTIFIC_UNCERTAINTY is terminal on purpose — a chapter
#: that says plainly what the field does not know is finished, not deficient.
TERMINAL_DISPOSITIONS = frozenset(
    {
        IssueDisposition.RESOLVED,
        IssueDisposition.NON_BLOCKING_ADVISORY,
        IssueDisposition.ALREADY_COVERED_BY_CONTRACT,
        IssueDisposition.GENUINE_SCIENTIFIC_UNCERTAINTY,
    }
)


class ArtifactBinding(BaseModel):
    """What a DURABLE decision is about: this topic, these candidate bytes,
    this verification record.

    A decision derived in-process from live artifacts needs no binding — it is
    recomputed every run and cannot go stale. A decision a human wrote down and
    stored can outlive the thing it was written about, and the binding is what
    stops it being applied to a later artifact nobody reviewed. Every field
    defaults to empty and an incomplete binding is refused: a decision that
    cannot say what it was about has not established anything.
    """

    topic_id: str = ""
    candidate_sha256: str = ""
    verification_sha256: str = ""
    #: The exact frozen evidence packet the decision was established against.
    #: Empty on records written before packet binding existed: those still LOAD
    #: and remain readable provenance, but `require_packet` refuses them for a
    #: NEW adjudicated publication authorization rather than assuming a packet
    #: nobody named.
    evidence_packet_sha256: str = ""

    @property
    def complete(self) -> bool:
        return bool(self.topic_id and self.candidate_sha256 and self.verification_sha256)

    @property
    def packet_bound(self) -> bool:
        return bool(self.evidence_packet_sha256)

    def mismatch(
        self,
        *,
        topic_id: str | None,
        candidate_sha256: str | None,
        verification_sha256: str | None,
        evidence_packet_sha256: str | None = None,
        require_packet: bool = False,
    ) -> str | None:
        """Why this binding does NOT describe the artifact being evaluated.

        Returns None when it does. An absent expectation is a mismatch, not a
        pass: if the caller cannot say which bytes it is evaluating, a bound
        decision cannot be checked against them.

        `require_packet` is the publication-time rule. A candidate can keep its
        digest while the evidence under it changes, so an adjudicated
        publication authorization must name the packet too — but demanding that
        everywhere would invalidate decisions recorded before the field
        existed. Acceptance therefore checks a packet digest when one is
        present; publication additionally requires that one BE present.
        """
        if not self.complete:
            return "the binding is incomplete (topic, candidate digest and verification digest are all required)"
        if not (topic_id and candidate_sha256 and verification_sha256):
            return "the evaluation supplied no artifact identity to check the binding against"
        if self.topic_id != topic_id:
            return f"it was recorded for topic {self.topic_id!r}, not {topic_id!r}"
        if self.candidate_sha256 != candidate_sha256:
            return (
                f"it was recorded for candidate {self.candidate_sha256[:12]}…, "
                f"this artifact hashes to {candidate_sha256[:12]}…"
            )
        if self.verification_sha256 != verification_sha256:
            return (
                f"it was recorded against verification record {self.verification_sha256[:12]}…, "
                f"this one is {verification_sha256[:12]}…"
            )
        if self.packet_bound:
            if not evidence_packet_sha256:
                return (
                    "the evaluation supplied no evidence-packet identity to check the "
                    "binding against"
                )
            if self.evidence_packet_sha256 != evidence_packet_sha256:
                return (
                    f"it was established against evidence packet "
                    f"{self.evidence_packet_sha256[:12]}…, this one is "
                    f"{evidence_packet_sha256[:12]}…"
                )
        elif require_packet:
            return (
                "it predates evidence-packet binding and names no packet; it must be "
                "revalidated against the packet it was established on before it can "
                "authorize publication"
            )
        return None


class IssueAdjudication(BaseModel):
    """One decision about one verifier finding, naming the finding by id.

    The whole point of the id: counting how many findings were addressed
    cannot tell you WHICH, so any two findings of the same severity become
    interchangeable and one can silently stand in for another.
    """

    source_issue_id: str
    disposition: IssueDisposition
    reason: str = ""
    decided_by: str = ""
    #: Present on a decision a human RECORDED; absent on one derived in-process
    #: from live artifacts. When present it is enforced, so a stored decision
    #: cannot follow a chapter into its next revision.
    binding: ArtifactBinding | None = None

    @property
    def is_terminal(self) -> bool:
        return self.disposition in TERMINAL_DISPOSITIONS


class VerifierIssue(BaseModel):
    """One structured verifier finding.

    Additive to the existing severity lists: `critical_errors` and friends
    stay the authority for gating (deterministic code reads them, and every
    published record already has them), while these carry the routing
    metadata the closure loop needs.
    """

    #: Stable WITHIN one verification record — that is all it needs to be, and
    #: all it can honestly claim. Assigned by `assign_issue_ids` when the model
    #: leaves it blank, so records written before this field still reconcile.
    issue_id: str = ""
    issue_type: IssueType
    severity: str = "major"  # "critical" | "major" | "minor"
    description: str
    location: str | None = None
    related_claim_ids: list[str] = Field(default_factory=list)
    suggested_gap_question: str | None = None
    # Stage 2 justification fields, meaningful only on a CONTRACT_CHALLENGE.
    # Absent ones make the challenge INSUFFICIENT rather than rejected, so the
    # omission is visible on the record.
    why_material: str | None = None
    why_not_already_covered: str | None = None
    evidence_needed: str | None = None
    #: Stage 3: the typed reason acceptance reads. Defaults to UNCLASSIFIED,
    #: which BLOCKS — a finding that does not say what kind it is cannot be
    #: waved through.
    finding_class: FindingClass = FindingClass.UNCLASSIFIED
    #: CONTENT-DERIVED identity, stable across verification passes (backlog
    #: item 22). ``issue_id`` is positional and therefore stable only within
    #: one record: pass 2 returning the same findings in a different order
    #: reassigns I01 to a different finding, which is exactly the collision
    #: an id exists to prevent. The fingerprint is a digest of what the
    #: finding is ABOUT — its type, class, the claims it names, and the
    #: normalized substance of its description and location — so the same
    #: complaint about the same sentence keeps one identity across passes and
    #: two different complaints never merge. Derived, never authored;
    #: ``issue_id`` remains the human-facing label every adjudication names.
    fingerprint: str = ""
    #: The coverage-contract requirement this finding is about, named by the
    #: verifier in a structured field (verifier-stability review 2026-09-15).
    #: Until then the id could only be scraped out of free text
    #: (`contract_remedy_problems`), and five helicopter-hems passes showed
    #: why that was not enough: rewording one complaint minted a new
    #: fingerprint every pass. None on every record written before it, and
    #: excluded from `verification_digest` while None so those records keep
    #: their bindings.
    requirement_id: str | None = None
    #: The verification units (see `wmed.verification.units`) this finding
    #: answers for. Empty on legacy records; digest-excluded while empty.
    unit_ids: list[str] = Field(default_factory=list)

    @property
    def needs_research(self) -> bool:
        return self.issue_type in RESEARCH_ISSUE_TYPES

    @property
    def is_contract_challenge(self) -> bool:
        return self.issue_type is IssueType.CONTRACT_CHALLENGE

    @property
    def blocks_acceptance(self) -> bool:
        """Minor findings never block; everything else blocks unless its class
        is on the advisory allowlist."""
        if self.severity == "minor":
            return False
        return self.finding_class not in NON_BLOCKING_FINDING_CLASSES


class VerificationRecord(BaseModel):
    """Machine-readable output of the independent verifier (spec §21).

    On the two lists: `critical_errors` / `major_errors` / `minor_errors` are
    free text and remain the authority for the PUBLICATION gate, which is
    deliberately crude and unchanged. `issues` are typed and are the authority
    for FINAL ACCEPTANCE (Stage 3), which needs to know why a finding is a
    finding. They are not redundant, and they are not allowed to diverge
    silently — but be precise about how far that goes: `acceptance.evaluate`
    reconciles the COUNTS, blocking when there are more critical/major errors
    than typed issues. It cannot reconcile them item by item, because nothing
    links `major_errors[i]` to a particular issue. Two typed issues that both
    describe the SAME major therefore let a genuinely untyped major through.
    Closing that needs the verifier to emit the linkage, which is a schema and
    prompt change, not a change here.
    """

    topic_id: str
    verdict: Verdict
    critical_errors: list[str] = Field(default_factory=list)
    major_errors: list[str] = Field(default_factory=list)
    minor_errors: list[str] = Field(default_factory=list)
    numeric_claims_verified: bool = False
    references_verified: bool = False
    guideline_currency_verified: bool = False
    publication_allowed: bool = False
    # Research-depth upgrade §14. Empty on every record written before it.
    issues: list[VerifierIssue] = Field(default_factory=list)
    #: The exhaustive verification matrix (verifier-stability review
    #: 2026-09-15): one disposition per required verification unit, and the
    #: deterministic completeness check over it. A plain dict here so this
    #: module stays free of the unit machinery; `wmed.verification.units`
    #: owns and validates its shape. None on every record written before it
    #: — those records have no per-unit evidence of evaluation and acceptance
    #: says so — and excluded from `verification_digest` while None.
    verification_matrix: dict | None = None
    #: The criteria-engine evaluation (verifier contract/evidence redesign
    #: 2026-09-15): per-criterion validated leaf decisions, code-derived
    #: conclusions, routing, and the identity of every frozen input. A plain
    #: dict for the same reason as `verification_matrix`;
    #: `wmed.verification.criteria_engine.CriteriaEvaluation` owns its shape.
    #: None on every record the criteria engine did not write, and excluded
    #: from `verification_digest` while None, so no stored binding moves.
    criteria_evaluation: dict | None = None

    @property
    def research_issues(self) -> list[VerifierIssue]:
        return [i for i in self.issues if i.needs_research]

    @property
    def contract_challenges(self) -> list[VerifierIssue]:
        return [i for i in self.issues if i.is_contract_challenge]

    @property
    def blocking_issues(self) -> list[VerifierIssue]:
        """Findings that must each be individually accounted for."""
        return [i for i in self.issues if i.severity in ("critical", "major")]


_FINGERPRINT_NOISE = re.compile(r"[^a-z0-9 ]+")


def finding_fingerprint(issue: VerifierIssue) -> str:
    """Twelve hex characters naming WHAT this finding is about.

    Deliberately built from substance, not prose style: the issue type, the
    finding class, the claims it names, and a normalized form of its
    location and description. Two passes that phrase the same complaint
    slightly differently still collide only if the normalized text matches —
    so this UNDER-merges rather than over-merges, which is the safe
    direction: a missed link leaves a finding open, while a false link would
    silently close one.
    """
    def norm(text: str | None) -> str:
        return " ".join(_FINGERPRINT_NOISE.sub(" ", (text or "").lower()).split())

    material = "|".join(
        [
            issue.issue_type.value,
            issue.finding_class.value,
            ",".join(sorted(issue.related_claim_ids)),
            norm(issue.location),
            norm(issue.description),
        ]
    )
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:12]


def assign_issue_ids(record: VerificationRecord) -> VerificationRecord:
    """Give every issue a stable id, preserving any the verifier supplied.

    Positional and deterministic, so the same record always yields the same
    ids and an adjudication written against it stays valid. A duplicate id
    from the model is renamed rather than trusted: two findings sharing an id
    is exactly the collision the id exists to prevent.
    """
    seen: set[str] = set()
    out: list[VerifierIssue] = []
    for n, issue in enumerate(record.issues, start=1):
        candidate = (issue.issue_id or "").strip()
        if not candidate or candidate in seen:
            candidate = f"I{n:02d}"
        while candidate in seen:
            n += 1
            candidate = f"I{n:02d}"
        seen.add(candidate)
        out.append(
            issue.model_copy(
                update={
                    "issue_id": candidate,
                    # ALWAYS recomputed from the finding's own content, never
                    # read back from the record. The fingerprint is excluded
                    # from ``verification_digest``, so a value carried in from
                    # disk is unauthenticated: an edited record could set it to
                    # collide with an adjudicated ledger entry and the binding
                    # would still verify. Recomputing closes that path. A
                    # future change to the fingerprint algorithm is declared
                    # through ``LedgerEntry.supersedes``, which a human writes,
                    # never by trusting an authored value.
                    "fingerprint": finding_fingerprint(issue),
                }
            )
        )
    return record.model_copy(update={"issues": out})


class ReportMeta(BaseModel):
    """The deterministic facts about a draft the publication gate consults."""

    topic_id: str
    schema_valid: bool = False
    has_frontmatter: bool = False
    evidence_packet_valid: bool = False
    # Packet evidence-tier assignments are consistent with the configured
    # evidence policy (after any deterministic downgrades). Defaults False:
    # a report is untrusted until code has actually run the check.
    tier_policy_ok: bool = False
    # Labeled mechanistic-reasoning blocks are well-formed and carry no
    # dosing. Defaults False for the same reason as tier_policy_ok.
    mechanism_ok: bool = False
    # The structured clinical summary, when present, binds every item to
    # packet claims, every dose to a compatible NumericClaim, and respects
    # recommendation status. True when absent (nothing to check) or checked
    # clean; defaults False so an unchecked block cannot pass.
    clinical_summary_ok: bool = False
    # Actionable claims still MEAN what the packet says they mean: no OR
    # narrowed to AND, no altered risk stratum, route, negation or
    # recommendation strength. Defaults False — untrusted until code checked.
    semantics_ok: bool = False
