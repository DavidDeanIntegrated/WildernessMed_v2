"""Deterministic publication gate (spec §22, Stage 5).

This is the ONLY code path that may declare a report publishable. No model
output can flip these booleans directly — they are set by deterministic
validation code, and the gate is pure logic over them.

INVARIANT (Stage 5)
    Publication authorization does not require the verifier to have emitted
    PASS. It requires that the governance process REACHED A TERMINAL STATE on
    the exact artifact in hand. Those are different propositions, and conflating
    them left the system able to establish that a chapter was medically
    complete, fully adjudicated, editorially intact and physician-approved
    while having no honest way to publish it.

So there are exactly two publication bases:

* **VERIFIER_DIRECT** — the verifier said the draft was publishable. Unchanged,
  and `PUBLISHABLE_VERDICTS` is untouched.
* **ADJUDICATED_FINAL_ACCEPTANCE** — the verifier did not, and a
  `FinalAcceptanceRecord` bound by digest to this exact candidate proves that
  every blocking finding was terminally adjudicated, that the deterministic
  acceptance criteria passed, that contracted coverage is complete, that
  editorial integrity is resolved, and that a physician approved these bytes.

Path B is NOT an override. Nothing in the record is taken on its word: the
identity checks are recomputed from the live artifact, and the reconciliation
is recomputed from the live verification record using the SAME implementation
final acceptance uses. A record cannot assert anything the gate does not
independently verify. The verifier's verdict is never rewritten — it is carried
into the decision, and into the published frontmatter, as provenance.
"""

from __future__ import annotations

from typing import Any

from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.acceptance import FinalAcceptanceRecord, VerificationDimension
from wmed.models.run import PUBLISHABLE_VERDICTS, ReportMeta, VerificationRecord
from wmed.publication.identity import candidate_digest, packet_digest, verification_digest
from wmed.verification.acceptance import reconcile_issues


class PublicationBasis(str, Enum):
    """WHY publication is authorized. A decision that cannot name its basis is
    not an authorization."""

    VERIFIER_DIRECT = "verifier_direct"
    ADJUDICATED_FINAL_ACCEPTANCE = "adjudicated_final_acceptance"


class PublicationDecision(BaseModel):
    """The gate's answer, with its reasoning.

    A bare boolean cannot distinguish "the verifier passed it" from "a
    physician finished it", and the published record has to be able to say
    which. Every field beyond `allowed`/`reasons` is defaulted, so existing
    callers and records constructed before Stage 5 stay valid.
    """

    allowed: bool
    reasons: list[str] = Field(default_factory=list)
    basis: PublicationBasis | None = None
    verification_verdict: str | None = None
    acceptance_status: str | None = None
    candidate_digest: str | None = None
    #: Derived, never supplied: the count of things still outstanding under the
    #: basis being claimed. None when Path B was not evaluated.
    unresolved_blockers: int | None = None


#: The pre-Stage-5 name. Kept because ~30 call sites and tests construct and
#: read it, and because the shape did not change — it only grew.
GateResult = PublicationDecision


class PublicationContext(BaseModel):
    """Everything the gate is allowed to consider, in one object.

    Grouped rather than passed as four parameters because Path B's checks are
    almost entirely cross-field identity comparisons, and those read as
    nonsense spread across a parameter list.
    """

    report: ReportMeta
    verification: VerificationRecord
    final_acceptance: FinalAcceptanceRecord | None = None
    #: The exact candidate bytes being published. Required for Path B: an
    #: acceptance record cannot be bound to an artifact nobody hashed.
    candidate_text: str | None = None
    #: The exact frozen evidence-packet bytes. Required for Path B for the same
    #: reason: a candidate can keep its digest while the evidence under it
    #: changes, and the gate re-runs the deterministic bases against THIS packet
    #: rather than trusting what a stored resolution says about some other one.
    packet_text: str | None = None
    #: The topic's mechanism contract, when the caller has it. Supplied,
    #: coverage is RECOMPUTED here; absent, the acceptance record's coverage
    #: summary is used and is trustworthy only because the packet it describes
    #: is digest-bound.
    contract: object | None = None
    #: (kind, detail) when the evaluated-pair binding could not be established
    #: for this candidate/packet/verification triple. None means it was proven.
    pair_binding_error: tuple[str, str] | None = None
    #: Digest of the binding publication actually resolved, so a supplied
    #: acceptance record can be held to naming that same one.
    pair_binding_sha256: str | None = None
    #: The numeric strict dose gate policy (`strict_gate.StrictGatePolicy`),
    #: when the caller knows its repository; None resolves it like the CLI.
    strict_policy: Any = None


def _artifact_reasons(ctx: PublicationContext) -> list[str]:
    """Conditions every publication must satisfy, whatever its basis.

    Deliberately excludes only the two verdict conditions. Path B relaxes what
    the VERIFIER concluded about publishability; it relaxes nothing about
    whether the artifact itself is well-formed, whether its claims survived
    into the prose, or whether critical errors are outstanding.
    """
    report, verification = ctx.report, ctx.verification
    reasons: list[str] = []
    if not report.schema_valid:
        reasons.append("report schema invalid")
    if not report.has_frontmatter:
        reasons.append("report frontmatter missing")
    if not report.evidence_packet_valid:
        reasons.append("evidence packet invalid or missing")
    if not report.tier_policy_ok:
        reasons.append("packet evidence tiers violate the evidence policy")
    if not report.mechanism_ok:
        reasons.append("mechanistic-reasoning blocks are malformed or contain dosing")
    if not report.semantics_ok:
        reasons.append("an actionable claim's meaning was altered in the draft")
    if not report.clinical_summary_ok:
        reasons.append("the structured clinical summary is not bound to the evidence packet")
    if report.topic_id != verification.topic_id:
        reasons.append("verification record is for a different topic")

    # THE EVALUATED PAIR. Recomputed here rather than trusted from the
    # acceptance record: an acceptance record restates digits an operator
    # supplied, so a self-consistent one proves only that someone wrote three
    # digests down together. This refuses unless a verification-time binding
    # says the verifier read these exact bytes.
    if ctx.pair_binding_error is not None:
        reasons.append(
            f"VERIFICATION_PAIR_BINDING ({ctx.pair_binding_error[0]}): "
            f"{ctx.pair_binding_error[1]}"
        )
    # And the acceptance record must name THAT binding. Candidate, packet and
    # verification agreeing is not enough: clean PASS records share a
    # verification digest, so an acceptance built against a different
    # evaluation of different artifacts would satisfy all three and still be
    # about something else entirely.
    acc_named = getattr(ctx.final_acceptance, "verification_pair_binding_sha256", None)
    if ctx.final_acceptance is not None and ctx.pair_binding_sha256 is not None:
        if not acc_named:
            reasons.append(
                "ACCEPTANCE_VERIFICATION_BINDING_MISSING: the acceptance record names no "
                "verification pair binding, so it cannot show which evaluation it accepted"
            )
        elif acc_named != ctx.pair_binding_sha256:
            reasons.append(
                f"ACCEPTANCE_VERIFICATION_BINDING_MISMATCH: the acceptance names binding "
                f"{acc_named[:12]}…, publication resolved {ctx.pair_binding_sha256[:12]}…"
            )

    # READER REFERENCE INTEGRITY, both directions, deterministically. This sits
    # among the artifact conditions on purpose: it is a property of the bytes,
    # not of what a verifier concluded, so no basis and no acceptance record
    # relaxes it. The verifier's `references_verified` is consulted separately
    # below and can only ADD a reason, never remove this one — a passing model
    # boolean used to skip the reference criterion entirely, which is how a
    # bibliography could list an entry the chapter never cited.
    if ctx.candidate_text is not None:
        from wmed.publication.references import integrity_reasons

        reasons.extend(integrity_reasons(ctx.candidate_text))

    # The verifier's dimension judgements are about the draft the verifier
    # read. When a bound final acceptance says how a dimension stands for THESE
    # bytes, that statement is consulted — and only then. Path A supplies no
    # acceptance record, so the direct-verifier route is untouched: every
    # dimension it relies on must be true on the record itself.
    resolved, resolution_refusals = _resolved_dimensions(ctx)
    for dimension, verified, label in (
        (VerificationDimension.REFERENCES, verification.references_verified,
         "references not verified"),
        (VerificationDimension.NUMERIC_CLAIMS, verification.numeric_claims_verified,
         "numeric/high-risk claims not verified"),
        (VerificationDimension.GUIDELINE_CURRENCY, verification.guideline_currency_verified,
         "guideline currency not verified"),
    ):
        if not verified and dimension not in resolved:
            refusal = next(
                (r for r in resolution_refusals if r.startswith(f"dimension {dimension.value}:")),
                None,
            )
            reasons.append(f"{label}; {refusal.split(': ', 1)[1]}" if refusal else label)

    if verification.critical_errors:
        reasons.append(f"{len(verification.critical_errors)} critical error(s) outstanding")

    # A criteria-engine record's unresolved criteria, contract ambiguities and
    # incomplete runs block on EVERY path, recomputed from the live record: no
    # acceptance record can publish past a verification that did not finish.
    if getattr(verification, "criteria_evaluation", None) is not None:
        import hashlib

        from wmed.verification.acceptance import criteria_blockers

        raw_sha = (
            hashlib.sha256(ctx.candidate_text.encode("utf-8")).hexdigest() if ctx.candidate_text is not None else None
        )
        criteria_digest = None
        if ctx.contract is not None and any(getattr(r, "criteria", None) for r in getattr(ctx.contract, "requirements", [])):
            from wmed.verification.criteria import prepare_criteria

            prep = prepare_criteria(ctx.contract)
            criteria_digest = prep.criteria_set.digest if prep.criteria_set is not None else ""
        for b in criteria_blockers(verification, criteria_set_digest=criteria_digest, candidate_sha256_raw=raw_sha):
            if b.criterion == "criteria_finding_without_issue":
                continue  # findings are reconciled by identity on their own path
            reasons.append(f"CRITERIA [{b.criterion}] {b.detail[:200]}")

    # Current deterministic state ALWAYS wins negatively. No adjudication, no
    # resolution and no physician approval can waive a check that fails against
    # the bytes in hand; these run whenever the caller supplies enough to run
    # them, on both paths.
    reasons.extend(_current_state_failures(ctx))
    return reasons


def _live_packet(ctx: PublicationContext):
    if ctx.packet_text is None:
        return None
    from wmed.models.evidence import EvidencePacket

    try:
        return EvidencePacket.model_validate_json(ctx.packet_text)
    except Exception:  # noqa: BLE001 - a packet that will not parse is not a packet
        return None


def _current_state_failures(ctx: PublicationContext) -> list[str]:
    """Deterministic checks re-run against the artifact in hand, right now.

    Deliberately not "did someone check this once": a stored PASS describes the
    moment it was written. Each check runs only when its inputs are present,
    so a caller that supplies nothing new behaves exactly as before.
    """
    out: list[str] = []
    packet = _live_packet(ctx)
    if ctx.packet_text is not None and packet is None:
        return ["the supplied evidence packet does not parse"]
    # Numeric gate PR 2: strict dose binding, OFF unless
    # config/numeric-strict-gate.yaml enables it. When it is on (or its config
    # is unreadable), a caller that supplies no packet or no candidate does not
    # skip it: the check could not run, so publication refuses.
    from wmed.publication.strict_gate import load_policy, strict_gate_reasons

    strict_policy = ctx.strict_policy if ctx.strict_policy is not None else load_policy()
    if packet is None or ctx.candidate_text is None:
        missing = "no evidence packet supplied" if packet is None else "no candidate text supplied"
        out.extend(strict_gate_reasons(None, None, policy=strict_policy, inputs_missing=missing))
        return out

    from wmed.publication.numeric import check_numeric_preservation
    from wmed.publication.publish import split_frontmatter
    from wmed.writing.writer import draft_citations

    _, body = split_frontmatter(ctx.candidate_text)
    source_ids = {s.source_id for s in packet.sources}
    unlinked = sorted(set(draft_citations(body)) - source_ids)
    out.extend(
        f"candidate cites {sid}, which is not in the bound evidence packet" for sid in unlinked
    )
    blocking = check_numeric_preservation(packet, body).blocking
    out.extend(
        f"unsupported number in the candidate: {f.describe()[:160]}" for f in blocking
    )
    out.extend(strict_gate_reasons(packet, body, policy=strict_policy, topic_id=ctx.report.topic_id))
    if ctx.contract is not None:
        from wmed.curriculum.coverage import check_coverage

        coverage = check_coverage(ctx.contract, packet)
        out.extend(
            f"contracted mechanism coverage is incomplete: {req.requirement_id} is not covered"
            for req in coverage.uncovered
        )
    return out


def _resolved_dimensions(ctx: PublicationContext) -> tuple[set[VerificationDimension], list[str]]:
    """Dimensions a bound acceptance record resolves for the LIVE candidate.

    Two things are recomputed here, and the second is the point. The BINDING is
    rechecked against the live artifact, the live verification record and the
    live packet — the stored record's own say-so is not evidence about the thing
    it claims to describe. And the BASIS is re-run: a resolution whose basis was
    "code checked this and it passed" only holds if the code still passes now,
    and one whose basis was a physician decision resting on named findings and
    named evidence only holds while those findings are still terminally
    reconciled and that evidence is still in the packet.

    Returns (resolved dimensions, refusal reasons for the ones that failed).
    """
    acc = ctx.final_acceptance
    if acc is None or ctx.candidate_text is None:
        return set(), []
    digest = candidate_digest(ctx.candidate_text)
    vdigest = verification_digest(ctx.verification)
    pdigest = packet_digest(ctx.packet_text) if ctx.packet_text is not None else None
    packet = _live_packet(ctx)
    source_ids = {s.source_id for s in packet.sources} if packet is not None else None

    out: set[VerificationDimension] = set()
    reasons: list[str] = []
    for res in acc.dimension_resolutions:
        label = f"dimension {res.dimension.value}"
        if not res.resolved or res.basis is None:
            reasons.append(f"{label}: the recorded resolution does not claim to resolve it")
            continue
        if res.binding is None:
            reasons.append(f"{label}: the resolution names no artifact")
            continue
        if not res.decided_by:
            reasons.append(f"{label}: the resolution names nobody who decided it")
            continue
        why = res.binding.mismatch(
            topic_id=ctx.verification.topic_id,
            candidate_sha256=digest,
            verification_sha256=vdigest,
            evidence_packet_sha256=pdigest,
            require_packet=True,
        )
        if why is not None:
            reasons.append(f"{label}: {why}")
            continue
        ok, detail = _basis_still_holds(ctx, res, packet=packet, source_ids=source_ids)
        if not ok:
            reasons.append(f"{label}: {detail}")
            continue
        out.add(res.dimension)
    return out, reasons


def _basis_still_holds(ctx, res, *, packet, source_ids) -> tuple[bool, str]:
    """Is the reason this dimension was resolved still true at publication?"""
    from wmed.models.acceptance import ResolutionBasis
    from wmed.publication.numeric import check_numeric_preservation
    from wmed.publication.publish import split_frontmatter
    from wmed.verification.acceptance import reconcile_issues
    from wmed.writing.writer import draft_citations

    if res.basis is ResolutionBasis.DETERMINISTIC_CURRENT_STATE:
        if packet is None:
            return False, (
                "its basis is a deterministic check and no evidence packet was supplied "
                "to re-run it against"
            )
        _, body = split_frontmatter(ctx.candidate_text or "")
        if res.dimension is VerificationDimension.REFERENCES:
            unlinked = sorted(set(draft_citations(body)) - (source_ids or set()))
            if unlinked:
                return False, (
                    "its basis was that citations resolve, and against this candidate they "
                    "do not: " + ", ".join(unlinked[:4])
                )
            return True, "citation resolution re-run against this candidate"
        if res.dimension is VerificationDimension.NUMERIC_CLAIMS:
            blocking = check_numeric_preservation(packet, body).blocking
            if blocking:
                return False, (
                    "its basis was that no number is unsupported, and against this candidate "
                    f"{len(blocking)} is"
                )
            from wmed.publication.strict_gate import strict_gate_reasons

            strict = strict_gate_reasons(packet, body, policy=ctx.strict_policy, topic_id=ctx.report.topic_id)
            if strict:
                return False, (
                    "its basis was that no number is unsupported, and against this candidate "
                    f"the strict dose gate refuses {len(strict)}: {strict[0][:160]}"
                )
            return True, "numeric preservation re-run against this candidate"
        return False, "no deterministic check backs this dimension"

    if res.basis is ResolutionBasis.EVIDENCE_CLOSURE_PLUS_PHYSICIAN_ADJUDICATION:
        # The physician's decision rested on named findings and named evidence.
        # Nothing here re-decides the medicine; it checks that what the decision
        # rested on has not moved. Whether a NEWER guideline now exists is
        # surveillance's question, not the gate's.
        acc = ctx.final_acceptance
        phys = acc.physician if acc else None
        if phys is None or not phys.approved:
            return False, "its basis is a physician decision and no approval is recorded"
        if phys.candidate_sha256 != candidate_digest(ctx.candidate_text or ""):
            return False, "the physician approval names a different artifact"
        if not res.supporting_issue_ids:
            return False, (
                "a human resolution must name the verifier findings it rests on; a "
                "chapter-wide assertion resolves nothing"
            )
        blockers, _ = reconcile_issues(
            ctx.verification,
            acc.adjudications,
            topic_id=ctx.verification.topic_id,
            candidate_sha256=candidate_digest(ctx.candidate_text or ""),
            verification_sha256=verification_digest(ctx.verification),
            evidence_packet_sha256=(
                packet_digest(ctx.packet_text) if ctx.packet_text is not None else None
            ),
            require_packet=True,
        )
        if blockers:
            return False, (
                "the finding(s) it rests on no longer reconcile: "
                + "; ".join(b.detail[:90] for b in blockers[:2])
            )
        known = {i.issue_id for i in _with_ids(ctx.verification).issues}
        unknown = [i for i in res.supporting_issue_ids if i not in known]
        if unknown:
            return False, "it rests on finding(s) this record does not contain: " + ", ".join(unknown)
        if res.supporting_source_ids:
            if source_ids is None:
                return False, (
                    "it rests on named evidence and no packet was supplied to check that "
                    "evidence is still present"
                )
            gone = [s for s in res.supporting_source_ids if s not in source_ids]
            if gone:
                return False, (
                    "the evidence it rests on is no longer in the bound packet: "
                    + ", ".join(gone)
                )
        return True, "the findings and evidence it rests on are unchanged"

    return False, f"unrecognised resolution basis {res.basis!r}"


def _with_ids(record):
    from wmed.models.run import assign_issue_ids

    return assign_issue_ids(record)


def _verdict_reasons(ctx: PublicationContext) -> list[str]:
    """The two conditions Path B may supersede, and only these."""
    reasons: list[str] = []
    # Allowlist, not a blocklist: any verdict not explicitly declared
    # publishable blocks, including verdicts added after this code was written.
    if ctx.verification.verdict not in PUBLISHABLE_VERDICTS:
        reasons.append(f"verifier verdict: {ctx.verification.verdict.value.upper()}")
    if not ctx.verification.publication_allowed:
        reasons.append("verifier did not allow publication")
    return reasons


def _acceptance_reasons(ctx: PublicationContext) -> tuple[list[str], int]:
    """Validate a FinalAcceptanceRecord against the live artifact and record.

    Returns (reasons, unresolved_blocker_count). Fails closed on every missing
    input: an acceptance record that omits a section has not established it.
    """
    acc = ctx.final_acceptance
    reasons: list[str] = []
    if acc is None:  # pragma: no cover - callers check first
        return ["no final acceptance record supplied"], 1

    # 1. EXACT ARTIFACT IDENTITY. The approval binds to bytes or to nothing.
    digest: str | None = None
    if ctx.candidate_text is None:
        reasons.append(
            "no candidate artifact supplied; a final acceptance cannot be bound "
            "to bytes nobody hashed"
        )
    else:
        digest = candidate_digest(ctx.candidate_text)
        if not acc.candidate_sha256:
            reasons.append("final acceptance records no candidate digest")
        elif acc.candidate_sha256 != digest:
            reasons.append(
                "candidate identity mismatch: final acceptance was recorded for "
                f"{acc.candidate_sha256[:12]}…, this artifact hashes to {digest[:12]}…"
            )

    # 2. TOPIC AND RUN IDENTITY.
    if acc.topic_id != ctx.report.topic_id:
        reasons.append(
            f"final acceptance is for topic {acc.topic_id!r}, not {ctx.report.topic_id!r}"
        )
    # 2b. EXACT EVIDENCE-PACKET IDENTITY. A candidate can keep its digest while
    # the evidence under it changes, so an adjudicated authorization has to name
    # the packet it was decided against — and a record written before that field
    # existed is not refused as corrupt, it is refused as needing revalidation.
    pdigest: str | None = None
    if ctx.packet_text is None:
        reasons.append(
            "no evidence packet supplied; an adjudicated authorization cannot be bound "
            "to evidence nobody hashed"
        )
    else:
        pdigest = packet_digest(ctx.packet_text)
        if not acc.evidence_packet_sha256:
            reasons.append(
                "final acceptance predates evidence-packet binding: revalidation required "
                "against the packet it was decided on before it may authorize publication"
            )
        elif acc.evidence_packet_sha256 != pdigest:
            reasons.append(
                "evidence-packet identity mismatch: final acceptance was decided against "
                f"{acc.evidence_packet_sha256[:12]}…, this packet hashes to {pdigest[:12]}…"
            )

    if not acc.verification_sha256:
        reasons.append("final acceptance records no verification-record digest")
    elif acc.verification_sha256 != verification_digest(ctx.verification):
        reasons.append(
            "final acceptance was recorded against a different verification record"
        )
    if acc.verification_verdict is None:
        reasons.append("final acceptance does not record which verdict it superseded")
    elif acc.verification_verdict is not ctx.verification.verdict:
        reasons.append(
            f"final acceptance recorded verdict {acc.verification_verdict.value}, "
            f"the record says {ctx.verification.verdict.value}"
        )

    # 3. MEDICAL ACCEPTANCE, as the acceptance model evaluated it.
    med = acc.medical_acceptance
    if med.topic_id != acc.topic_id:
        reasons.append("medical acceptance result is for a different topic")
    if not med.accepted:
        reasons.append(f"medical acceptance was not granted ({len(med.blockers)} blocker(s))")
    reasons.extend(f"acceptance blocker [{b.criterion}] {b.detail[:160]}" for b in med.blockers)
    reasons.extend(
        f"acceptance criterion not evaluated: {name}" for name in med.not_evaluated
    )

    # 4. EXACT ISSUE RECONCILIATION, recomputed from the LIVE record with the
    # same implementation acceptance uses. The record's own say-so is not
    # evidence about the record it claims to reconcile.
    issue_blockers, _ = reconcile_issues(
        ctx.verification,
        acc.adjudications,
        topic_id=ctx.verification.topic_id,
        candidate_sha256=digest,
        verification_sha256=verification_digest(ctx.verification),
        evidence_packet_sha256=pdigest,
        require_packet=True,
    )
    reasons.extend(f"unreconciled finding [{b.criterion}] {b.detail[:160]}" for b in issue_blockers)

    # 5. COVERAGE, generically: complete against whatever the contract required.
    if acc.coverage is None:
        reasons.append("final acceptance records no mechanism coverage")
    elif not acc.coverage.applicable:
        # No contract was declared for this topic, so nothing was promised.
        # Not trusted blindly: when the curriculum DOES carry a contract, the
        # caller supplies it and coverage is recomputed below against the real
        # packet, which is what would catch a record claiming this wrongly.
        pass
    elif not acc.coverage.complete:
        reasons.append(f"contracted mechanism coverage is incomplete ({acc.coverage.describe})")
    # When the contract is in hand, coverage is RECOMPUTED in
    # `_current_state_failures` rather than taken from the record. When it is
    # not, the stored summary is trusted only because the packet it describes
    # is digest-bound above.

    # 6. EDITORIAL INTEGRITY, including any authorized physician correction.
    if acc.editorial is None:
        reasons.append("final acceptance records no editorial integrity state")
    elif not acc.editorial.resolved:
        outstanding = ", ".join(acc.editorial.unresolved_finding_ids[:4])
        reasons.append(
            f"editorial integrity is {acc.editorial.status.value}"
            + (f"; unadjudicated: {outstanding}" if outstanding else "")
        )

    # 7. FINAL PHYSICIAN APPROVAL of THESE bytes. `human_reviewed` in
    # frontmatter is display metadata and is never consulted here.
    phys = acc.physician
    if phys is None or not phys.approved:
        reasons.append("no final physician approval recorded for this candidate")
    else:
        if not phys.reviewer:
            reasons.append("physician approval names no reviewer")
        if not phys.candidate_sha256:
            reasons.append("physician approval is not bound to a candidate digest")
        elif phys.candidate_sha256 != acc.candidate_sha256 or (
            digest is not None and phys.candidate_sha256 != digest
        ):
            reasons.append(
                "physician approved a different artifact than this acceptance record binds"
            )

    unresolved = len(med.blockers) + len(med.not_evaluated) + len(issue_blockers)
    if acc.editorial is not None:
        unresolved += len(acc.editorial.unresolved_finding_ids)
    return reasons, unresolved


def decide(ctx: PublicationContext) -> PublicationDecision:
    """The publication decision, with its basis and its reasoning."""
    artifact = _artifact_reasons(ctx)
    verdict = _verdict_reasons(ctx)
    verdict_value = ctx.verification.verdict.value
    digest = candidate_digest(ctx.candidate_text) if ctx.candidate_text is not None else None

    # PATH A — the verifier authorized publication. Untouched, and evaluated
    # first so an acceptance record can never make Path A stricter.
    if not verdict:
        return PublicationDecision(
            allowed=not artifact,
            reasons=artifact,
            basis=PublicationBasis.VERIFIER_DIRECT if not artifact else None,
            verification_verdict=verdict_value,
            candidate_digest=digest,
        )

    # PATH B — the verifier did not, and a bound final acceptance may.
    if ctx.final_acceptance is None:
        return PublicationDecision(
            allowed=False,
            reasons=artifact + verdict,
            verification_verdict=verdict_value,
            candidate_digest=digest,
        )

    acceptance, unresolved = _acceptance_reasons(ctx)
    status = "accepted" if not acceptance else "not_accepted"
    if artifact or acceptance:
        return PublicationDecision(
            allowed=False,
            reasons=artifact + verdict + acceptance,
            verification_verdict=verdict_value,
            acceptance_status=status,
            candidate_digest=digest,
            unresolved_blockers=unresolved,
        )
    return PublicationDecision(
        allowed=True,
        reasons=[
            (
                f"verifier verdict {verdict_value.upper()} superseded for PUBLICATION "
                "AUTHORIZATION by an exact-artifact-bound final acceptance; the verdict "
                "itself stands as provenance"
            )
        ],
        basis=PublicationBasis.ADJUDICATED_FINAL_ACCEPTANCE,
        verification_verdict=verdict_value,
        acceptance_status=status,
        candidate_digest=digest,
        unresolved_blockers=0,
    )


def can_publish(
    report: ReportMeta,
    verification: VerificationRecord,
    *,
    final_acceptance: FinalAcceptanceRecord | None = None,
    candidate_text: str | None = None,
    pair_binding_error: tuple[str, str] | None = None,
    pair_binding_sha256: str | None = None,
    packet_text: str | None = None,
    contract: object | None = None,
    strict_policy: Any = None,
) -> PublicationDecision:
    """May this report be published, and on what basis?

    Called with two arguments it behaves exactly as it did before Stage 5.
    """
    return decide(
        PublicationContext(
            report=report,
            verification=verification,
            final_acceptance=final_acceptance,
            candidate_text=candidate_text,
            pair_binding_error=pair_binding_error,
            pair_binding_sha256=pair_binding_sha256,
            packet_text=packet_text,
            contract=contract,
            strict_policy=strict_policy,
        )
    )
