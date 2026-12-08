"""Finite acceptance: when is a chapter FINISHED? (Stage 3)

INVARIANT
    A final verifier must have a finite specification. "Acceptable" is a
    property of the CHAPTER against written criteria, not a property of a
    particular verifier call. Without that, the only strategy available is to
    keep calling a fresh verifier until one says PASS — which is sampling until
    you get the answer you want, and is strictly weaker than one honest
    verification.

The criteria are enumerated below in `evaluate` and each produces a named
blocker, so a failure says WHICH criterion failed rather than "not yet".

Two design decisions carry the weight.

**The allowlist is of ADVISORY classes, not blocking ones.** Enumerating what
blocks would make any class nobody thought of silently non-blocking — a verifier
inventing a finding type would weaken the gate by accident. Enumerating what is
advisory means an unrecognised class blocks. Same direction of failure as
`PUBLISHABLE_VERDICTS`, for the same reason.

**Every critical/major finding is reconciled BY IDENTITY.** Each carries an
`issue_id` stable within its record, and each must be named by an
`IssueAdjudication`. Counting was the earlier design and it was fail-open:
counting cannot tell you WHICH finding was addressed, so any two findings of
the same severity became interchangeable and two adjudications of one finding
silently reconciled another. Acceptance now fails closed on an unadjudicated
finding, an adjudication naming an unknown finding, incompatible duplicate
adjudications for one finding, and any non-terminal disposition.

The free-text `major_errors` list is still reconciled by count, because nothing
links `major_errors[i]` to an issue and only the verifier could supply that
linkage. It is a second, weaker check layered under the identity one, not the
mechanism itself.

Nothing here publishes. Acceptance says a chapter is finished; the publication
gate decides separately whether it may go on the site, and still refuses
everything it refused before.
"""

from __future__ import annotations

from wmed.models.acceptance import (
    AcceptanceResult,
    Blocker,
    DimensionResolution,
    ResolutionBasis,
    VerificationDimension,
)
from wmed.models.run import (
    NON_BLOCKING_FINDING_CLASSES,
    TERMINAL_DISPOSITIONS,
    ArtifactBinding,
    FindingClass,
    IssueAdjudication,
    IssueType,
    VerificationRecord,
    assign_issue_ids,
)

#: Re-exported: the models moved to `wmed.models.acceptance` so a durable
#: acceptance RECORD could embed a result without the models package importing
#: verification logic. Every existing caller keeps importing them from here.
__all__ = [
    "AcceptanceResult",
    "Blocker",
    "bind_human_adjudications",
    "evaluate",
    "reconcile_issues",
]


def bind_human_adjudications(
    adjudications: list[IssueAdjudication],
    *,
    topic_id: str | None,
    candidate_sha256: str | None,
    verification_sha256: str | None,
    evidence_packet_sha256: str | None = None,
) -> tuple[list[IssueAdjudication], list[Blocker]]:
    """Accept only the RECORDED decisions that describe THIS artifact.

    A human adjudication is durable: it is written once and read later, so it
    can outlive the candidate it was written about. Every one must therefore
    name what it was about, and every one that names something else — a
    different chapter, a different draft, a different verification record — is
    refused rather than applied to whatever happens to be in front of us.

    Fails closed in both directions: an unbound decision is refused, and so is
    a bound one the caller cannot check because it did not say which artifact
    it is evaluating.
    """
    accepted: list[IssueAdjudication] = []
    blockers: list[Blocker] = []
    for adj in adjudications:
        if adj.binding is None:
            blockers.append(
                Blocker(
                    criterion="unbound_human_adjudication",
                    detail=(
                        f"the recorded decision about {adj.source_issue_id!r} names no "
                        "artifact; a durable adjudication must be bound to a topic, a "
                        "candidate digest and a verification record"
                    ),
                )
            )
            continue
        why = adj.binding.mismatch(
            topic_id=topic_id,
            candidate_sha256=candidate_sha256,
            verification_sha256=verification_sha256,
            evidence_packet_sha256=evidence_packet_sha256,
        )
        if why is not None:
            blockers.append(
                Blocker(
                    criterion="stale_human_adjudication",
                    detail=f"the recorded decision about {adj.source_issue_id!r} does not apply: {why}",
                )
            )
            continue
        if not adj.decided_by:
            blockers.append(
                Blocker(
                    criterion="unattributed_human_adjudication",
                    detail=f"the decision about {adj.source_issue_id!r} names nobody who made it",
                )
            )
            continue
        accepted.append(adj)
    return accepted, blockers


def reconcile_issues(
    record: VerificationRecord,
    adjudications: list[IssueAdjudication],
    *,
    topic_id: str | None = None,
    candidate_sha256: str | None = None,
    verification_sha256: str | None = None,
    evidence_packet_sha256: str | None = None,
    require_packet: bool = False,
) -> tuple[list[Blocker], list[str]]:
    """Account for every blocking verifier finding BY IDENTITY.

    The one implementation of "is each finding dealt with?", shared by final
    acceptance and by the publication gate's adjudicated-acceptance path. A
    second implementation would be a second opinion, and the two would drift
    until one of them let something through.

    Returns (blockers, advisories). Fails closed on: an unadjudicated blocking
    finding, an adjudication naming a finding this record does not contain,
    incompatible duplicate adjudications, any non-terminal disposition, and a
    free-text major/critical error carrying no typed issue at all.
    """
    record = assign_issue_ids(record)
    blockers: list[Blocker] = []
    advisories: list[str] = []

    known_ids = {i.issue_id for i in record.issues}
    by_issue: dict[str, list[IssueAdjudication]] = {}
    for adj in adjudications:
        # A decision carrying a binding is a RECORDED one, and it is checked
        # here as well as where it entered — the gate reconciles from a stored
        # list and must not inherit a decision about different bytes.
        if adj.binding is not None:
            why = adj.binding.mismatch(
                topic_id=topic_id if topic_id is not None else record.topic_id,
                candidate_sha256=candidate_sha256,
                verification_sha256=verification_sha256,
                evidence_packet_sha256=evidence_packet_sha256,
                require_packet=require_packet,
            )
            if why is not None:
                blockers.append(
                    Blocker(
                        criterion=(
                            "revalidation_required"
                            if require_packet and not adj.binding.packet_bound
                            else "stale_human_adjudication"
                        ),
                        detail=(
                            f"the recorded decision about {adj.source_issue_id!r} does not "
                            f"apply: {why}"
                        ),
                    )
                )
                continue
        if adj.source_issue_id not in known_ids:
            blockers.append(
                Blocker(
                    criterion="adjudication_unknown_issue",
                    detail=(
                        f"adjudication names issue {adj.source_issue_id!r}, which this "
                        "verification record does not contain"
                    ),
                )
            )
            continue
        by_issue.setdefault(adj.source_issue_id, []).append(adj)

    # An advisory finding class is self-adjudicating: the policy already says
    # such a finding does not block, so requiring a human to say so again would
    # be ceremony. Anything else needs an explicit decision.
    for issue in record.issues:
        if issue.severity == "minor":
            continue
        decided = by_issue.get(issue.issue_id, [])
        if not decided and issue.finding_class in NON_BLOCKING_FINDING_CLASSES:
            advisories.append(
                f"[{issue.issue_id} {issue.finding_class.value}] {issue.description[:180]}"
            )
            continue
        if not decided:
            blockers.append(
                Blocker(
                    criterion="unreconciled_issue",
                    detail=(
                        f"{issue.issue_id} ({issue.severity}/{issue.finding_class.value}) "
                        f"has no adjudication: {issue.description[:180]}"
                    ),
                )
            )
            continue
        kinds = {a.disposition for a in decided}
        terminal = kinds & TERMINAL_DISPOSITIONS
        if len(kinds) > 1 and terminal and kinds - TERMINAL_DISPOSITIONS:
            blockers.append(
                Blocker(
                    criterion="incompatible_adjudication",
                    detail=(
                        f"{issue.issue_id} is adjudicated both terminally and non-terminally ("
                        + ", ".join(sorted(k.value for k in kinds))
                        + "); a finding cannot be both finished and outstanding"
                    ),
                )
            )
            continue
        outstanding = sorted(k for k in kinds if k not in TERMINAL_DISPOSITIONS)
        if outstanding:
            blockers.append(
                Blocker(
                    criterion=f"disposition:{outstanding[0].value}",
                    detail=f"{issue.issue_id}: {issue.description[:220]}",
                )
            )
            continue
        advisories.append(f"[{issue.issue_id} {min(terminal).value}] {issue.description[:180]}")

    # The free-text lists get a weaker COUNT check layered underneath, to catch
    # a verifier that records an error and types no issue at all. It cannot be
    # identity-based: nothing links `major_errors[i]` to an issue.
    untyped = len(record.critical_errors) + len(record.major_errors) - len(record.blocking_issues)
    if untyped > 0:
        blockers.append(
            Blocker(
                criterion=f"finding:{FindingClass.UNCLASSIFIED.value}",
                detail=(
                    f"{untyped} major/critical error(s) carry no typed issue at all, so they "
                    "cannot be reconciled by identity"
                ),
            )
        )
    return blockers, advisories


def _dimension_resolution(
    dimension: VerificationDimension,
    resolutions: list[DimensionResolution],
    *,
    topic_id: str,
    candidate_sha256: str | None,
    verification_sha256: str | None,
    deterministic_ok: bool | None,
    terminal_issue_ids: set[str],
    known_issue_ids: set[str],
    evidence_packet_sha256: str | None = None,
    packet_source_ids: set[str] | None = None,
    require_packet: bool = False,
) -> tuple[bool, str]:
    """Does a valid resolution cover this dimension for THESE bytes?

    Returns (resolved, why) — `why` explains a refusal, or describes the basis
    when it holds, so the acceptance result can say which evaluation it is
    trusting rather than silently trusting one.
    """
    for res in resolutions:
        if res.dimension is not dimension:
            continue
        if not res.resolved or res.basis is None:
            return False, "a resolution for this dimension does not itself claim to resolve it"
        if res.binding is None:
            return False, "the resolution names no artifact; it must be bound to these bytes"
        why = res.binding.mismatch(
            topic_id=topic_id,
            candidate_sha256=candidate_sha256,
            verification_sha256=verification_sha256,
            evidence_packet_sha256=evidence_packet_sha256,
            require_packet=require_packet,
        )
        if why is not None:
            return False, f"the resolution does not apply: {why}"
        if not res.decided_by:
            return False, "the resolution names nobody who decided it"
        if res.basis is ResolutionBasis.DETERMINISTIC_CURRENT_STATE:
            if deterministic_ok is None:
                return False, (
                    "no deterministic check backs this dimension, so it cannot be "
                    "resolved by deterministic current state"
                )
            if not deterministic_ok:
                return False, (
                    "the deterministic check for this dimension FAILS against this "
                    "candidate; a resolution cannot excuse it"
                )
            return True, "deterministic re-check of this candidate passed"
        if res.basis is ResolutionBasis.EVIDENCE_CLOSURE_PLUS_PHYSICIAN_ADJUDICATION:
            if not res.supporting_issue_ids:
                return False, (
                    "a human resolution must name the verifier findings it rests on; "
                    "a chapter-wide assertion resolves nothing"
                )
            unknown = [i for i in res.supporting_issue_ids if i not in known_issue_ids]
            if unknown:
                return False, (
                    "it rests on finding(s) this verification record does not contain: "
                    + ", ".join(unknown)
                )
            outstanding = [i for i in res.supporting_issue_ids if i not in terminal_issue_ids]
            if outstanding:
                return False, (
                    "the finding(s) it rests on are not terminally resolved: "
                    + ", ".join(outstanding)
                )
            # The evidence the decision was made ON must still be in the packet.
            # A currency decision taken because two guidelines were retrieved is
            # not a decision about a packet those guidelines have left.
            if res.supporting_source_ids:
                if packet_source_ids is None:
                    return False, (
                        "it rests on named sources and no packet was supplied to check "
                        "they are still present"
                    )
                gone = [s for s in res.supporting_source_ids if s not in packet_source_ids]
                if gone:
                    return False, (
                        "the evidence it rests on is no longer in the packet: "
                        + ", ".join(gone)
                    )
            return True, (
                "resolved by "
                + ", ".join(res.supporting_issue_ids)
                + f" plus a named human decision ({res.decided_by})"
            )
        return False, f"unrecognised resolution basis {res.basis!r}"
    return False, ""


def evaluate(
    record: VerificationRecord,
    *,
    adjudications: list[IssueAdjudication] | None = None,
    human_adjudications: list[IssueAdjudication] | None = None,
    dimension_resolutions: list[DimensionResolution] | None = None,
    candidate_sha256: str | None = None,
    verification_sha256: str | None = None,
    evidence_packet_sha256: str | None = None,
    packet_source_ids: set[str] | None = None,
    semantic_report=None,
    numeric_report=None,
    strict_dose_reasons: list[str] | None = None,
    coverage_report=None,
    coverage_contract_declared: bool | None = None,
    unlinked_citation_ids: list[str] | None = None,
    candidate_markdown: str | None = None,
    pair_binding_sha256: str | None = None,
    pair_binding_error: tuple[str, str] | None = None,
    verification_unit_ids: list[str] | None = None,
    require_verification_matrix: bool = False,
    verification_optional_unit_ids: list[str] | None = None,
    criteria_set_digest: str | None = None,
    candidate_sha256_raw: str | None = None,
) -> AcceptanceResult:
    """Apply the finite acceptance criteria. No model call; pure over inputs.

    Every keyword input is optional so callers can evaluate what they have —
    but an absent input is recorded in `not_evaluated` and BLOCKS. "We did not
    check" and "we checked and it was fine" must never look the same.

    `adjudications` are DERIVED in-process from live artifacts and need no
    binding. `human_adjudications` and `dimension_resolutions` are RECORDED
    decisions, and each must be bound to this topic, this candidate digest and
    this verification record or it is refused.
    """
    record = assign_issue_ids(record)
    blockers: list[Blocker] = []
    advisories: list[str] = []
    not_evaluated: list[str] = []

    bound_human, binding_blockers = bind_human_adjudications(
        human_adjudications or [],
        topic_id=record.topic_id,
        candidate_sha256=candidate_sha256,
        verification_sha256=verification_sha256,
        evidence_packet_sha256=evidence_packet_sha256,
    )
    blockers.extend(binding_blockers)

    # 1. Zero critical errors.
    for err in record.critical_errors:
        blockers.append(Blocker(criterion="no_critical_errors", detail=err[:300]))

    # 2-3. Reconcile every critical/major finding BY IDENTITY, plus the weaker
    # count check underneath it. Shared with the publication gate: one
    # reconciliation implementation, or the two disagree about what "every
    # finding is accounted for" means.
    all_adjudications = list(adjudications or []) + bound_human
    issue_blockers, issue_advisories = reconcile_issues(
        record,
        all_adjudications,
        topic_id=record.topic_id,
        candidate_sha256=candidate_sha256,
        verification_sha256=verification_sha256,
        evidence_packet_sha256=evidence_packet_sha256,
    )
    blockers.extend(issue_blockers)
    advisories.extend(issue_advisories)

    # 6. The verifier's dimension checks — as PROVENANCE about the artifact the
    # verifier read, plus, where that artifact is no longer the candidate, an
    # exact-artifact-bound statement of how the dimension stands NOW. A stale
    # false does not condemn a later draft forever; a stale true does not
    # rescue one either, because the deterministic criteria below block on
    # their own terms whatever the record says.
    resolutions = dimension_resolutions or []
    known_ids = {i.issue_id for i in record.issues}
    #: Findings this evaluation actually finished with — every decision about
    #: them terminal, exactly as `reconcile_issues` requires. A human
    #: resolution that rests on a finding falls with that finding.
    decided: dict[str, list[IssueAdjudication]] = {}
    for adj in all_adjudications:
        decided.setdefault(adj.source_issue_id, []).append(adj)
    terminal_ids = {
        iid
        for iid, adjs in decided.items()
        if iid in known_ids and all(a.is_terminal for a in adjs)
    }

    deterministic = {
        VerificationDimension.NUMERIC_CLAIMS: (
            None if numeric_report is None
            else not numeric_report.blocking and not strict_dose_reasons
        ),
        VerificationDimension.REFERENCES: (
            None if unlinked_citation_ids is None else not unlinked_citation_ids
        ),
        # No deterministic check establishes that a chapter reflects CURRENT
        # guidance: a source's year does not say a recommendation was read.
        VerificationDimension.GUIDELINE_CURRENCY: None,
    }
    # THE EVALUATED PAIR. A verifier's conclusions apply to the artifacts it
    # read and to nothing else. Two clean PASS records share a digest, so the
    # record alone cannot say which candidate and packet were evaluated — and
    # this record's own triple, restated here, would only be self-consistent.
    # The binding is made at verification time from the exact inputs, so it can
    # prove what a later assembly of digests cannot.
    if pair_binding_error is not None:
        blockers.append(
            Blocker(
                criterion={
                    "missing": "verification_pair_binding_missing",
                    "candidate_mismatch": "verification_candidate_mismatch",
                    "packet_mismatch": "verification_packet_mismatch",
                    "verification_mismatch": "verification_binding_mismatch",
                    "malformed": "verification_binding_malformed",
                    "ambiguous": "verification_binding_ambiguous",
                    "unbound_source": "verification_binding_missing",
                }.get(pair_binding_error[0], "verification_binding_invalid"),
                detail=pair_binding_error[1],
            )
        )
    elif pair_binding_sha256 is None:
        not_evaluated.append("verification pair binding (not supplied to acceptance)")

    # DETERMINISTIC REFERENCE INTEGRITY. Evaluated before the dimension flags
    # and outside them: the loop below SKIPS a criterion whose verifier flag is
    # true, so a passing `references_verified` made unused reader references
    # unreachable. A model's opinion may confirm reference quality; it may not
    # overrule arithmetic on the chapter's own text.
    integrity_clean: bool | None = None
    if candidate_markdown is not None:
        from wmed.publication.references import check_reference_integrity

        integrity = check_reference_integrity(candidate_markdown)
        integrity_clean = not (
            integrity.empty_bibliography
            or integrity.unused
            or integrity.unresolved
            or integrity.duplicates
        )
        if integrity.empty_bibliography:
            blockers.append(
                Blocker(
                    criterion="empty_reader_bibliography",
                    detail="the References section carries no parseable entry, so these "
                    "citations resolve to nothing a reader can look up: "
                    + ", ".join(integrity.cited),
                )
            )
        if integrity.unused:
            blockers.append(
                Blocker(
                    criterion="unused_reader_references",
                    detail="listed in the bibliography but never cited: "
                    + ", ".join(integrity.unused),
                )
            )
        if integrity.unresolved:
            blockers.append(
                Blocker(
                    criterion="unresolved_reader_citations",
                    detail="cited in the prose but not listed in the bibliography: "
                    + ", ".join(integrity.unresolved),
                )
            )
        if integrity.duplicates:
            blockers.append(
                Blocker(
                    criterion="duplicate_reader_references",
                    detail="listed more than once: " + ", ".join(integrity.duplicates),
                )
            )
    else:
        not_evaluated.append("reader reference integrity (no candidate markdown supplied)")

    # An UNEXPLAINED `references_verified: false` is reconciled here, once,
    # deterministically — not left for a governance record to restate every
    # time (frostbite, heat illness, drowning all needed one).
    derived = derive_reference_resolution(
        record,
        supplied=resolutions,
        deterministic_ok=deterministic[VerificationDimension.REFERENCES],
        integrity_clean=integrity_clean,
        terminal_issue_ids=terminal_ids,
        candidate_sha256=candidate_sha256,
        verification_sha256=verification_sha256,
        evidence_packet_sha256=evidence_packet_sha256,
    )
    derived_resolutions: list[DimensionResolution] = []
    if derived is not None:
        resolutions = [*resolutions, derived]
        derived_resolutions.append(derived)
        advisories.append(
            "[dimension:references] the verifier's FALSE is unexplained by any outstanding "
            "citation finding; resolved deterministically for this candidate (derived by "
            "acceptance, not a governance decision; the verifier's boolean is unchanged)"
        )

    dimension_flags = (
        (VerificationDimension.NUMERIC_CLAIMS, "numeric_claims_verified",
         record.numeric_claims_verified, "numeric verification did not pass"),
        (VerificationDimension.REFERENCES, "references_verified",
         record.references_verified, "reference verification did not pass"),
        (VerificationDimension.GUIDELINE_CURRENCY, "guideline_currency_verified",
         record.guideline_currency_verified, "guideline currency verification did not pass"),
    )
    for dimension, criterion, flag, detail in dimension_flags:
        if flag:
            continue
        resolved, why = _dimension_resolution(
            dimension,
            resolutions,
            topic_id=record.topic_id,
            candidate_sha256=candidate_sha256,
            verification_sha256=verification_sha256,
            deterministic_ok=deterministic[dimension],
            terminal_issue_ids=terminal_ids,
            known_issue_ids=known_ids,
            evidence_packet_sha256=evidence_packet_sha256,
            packet_source_ids=packet_source_ids,
        )
        if resolved:
            advisories.append(
                f"[dimension:{dimension.value}] the verifier recorded FALSE for the draft it "
                f"read; for this candidate, {why}"
            )
            continue
        blockers.append(
            Blocker(criterion=criterion, detail=detail + (f"; {why}" if why else ""))
        )

    # 7. Semantic preservation: no unresolved HIGH-RISK failure. Advisory
    # findings are reported and do not block — that distinction is the semantic
    # layer's own, and is what stopped it being noise.
    if semantic_report is None:
        not_evaluated.append("semantic_preservation")
    else:
        for finding in semantic_report.critical:
            blockers.append(
                Blocker(
                    criterion="semantic_preservation",
                    detail=f"{finding.claim_id}: {finding.kind} — {finding.detail[:200]}",
                )
            )
        advisories.extend(
            f"[semantic:{f.kind}] {f.claim_id}"
            for f in semantic_report.findings
            if not f.is_critical
        )

    # 8. Every contracted concept is adequately represented.
    #
    # Three outcomes, and the difference between the first two is the whole
    # point. A topic the curriculum declares NO mechanism contract for has
    # promised nothing specific, so there is nothing to cover and nothing to
    # check: the criterion does not apply. A topic that HAS a contract whose
    # coverage was not computed is unchecked, and unchecked still blocks.
    # Callers that do not say which case they are in keep the old, stricter
    # reading, so nothing silently relaxes.
    if coverage_report is None and coverage_contract_declared is False:
        advisories.append(
            "[coverage_contract:not_applicable] the curriculum declares no mechanism "
            "contract for this topic, so no mechanistic coverage was promised"
        )
    elif coverage_report is None:
        not_evaluated.append("coverage_contract")
    else:
        for req in coverage_report.uncovered:
            blockers.append(
                Blocker(
                    criterion="coverage_contract",
                    detail=(
                        f"{req.requirement_id} is not covered; missing "
                        + ", ".join(req.missing_concepts[:6])
                    ),
                )
            )

    # 9. No unsupported numeric assertion (checked BEFORE any paid verifier).
    if numeric_report is None:
        not_evaluated.append("numeric_preservation")
    else:
        for f in numeric_report.blocking:
            blockers.append(
                Blocker(criterion="numeric_preservation", detail=f.describe()[:300])
            )
        advisories.extend(
            f"[numeric:{f.status.value}] {f.quantity}" for f in numeric_report.manual_review
        )
    # Numeric gate PR 2: strict dose binding. The caller passes the gate's
    # reasons (empty while config/numeric-strict-gate.yaml leaves it off).
    for reason in strict_dose_reasons or []:
        blockers.append(Blocker(criterion="numeric_dose_binding", detail=reason[:300]))

    # 10. Every actionable claim's citations resolve to the packet.
    if unlinked_citation_ids is None:
        not_evaluated.append("evidence_linkage")
    else:
        for sid in unlinked_citation_ids:
            blockers.append(
                Blocker(
                    criterion="evidence_linkage",
                    detail=f"draft cites {sid}, which is not in the evidence packet",
                )
            )

    # 11. Every required verification unit was disposed of in ONE run
    # (verifier-stability review 2026-09-15). A record without a matrix was
    # written before matrices existed: it stays acceptable — republication of
    # published chapters must not break — but it is named as carrying no
    # per-unit evidence of evaluation, and a deployment may require one.
    blockers.extend(
        _matrix_blockers(
            record,
            advisories,
            verification_unit_ids=verification_unit_ids,
            optional_unit_ids=verification_optional_unit_ids,
            require=require_verification_matrix,
            contract_declared=coverage_contract_declared,
            terminal_issue_ids=terminal_ids,
        )
    )

    # 12. The criteria engine's own evaluation (verifier contract/evidence
    # redesign 2026-09-15), recomputed from its stored leaves: an unresolved
    # criterion, a contract ambiguity or an incomplete run blocks. Findings
    # are reconciled above by issue identity like any other finding.
    blockers.extend(
        criteria_blockers(
            record,
            criteria_set_digest=criteria_set_digest,
            candidate_sha256_raw=candidate_sha256_raw,
            advisories=advisories,
        )
    )

    for name in not_evaluated:
        blockers.append(
            Blocker(
                criterion=name,
                detail="not evaluated — an unevaluated criterion is not a passed one",
            )
        )

    return AcceptanceResult(
        topic_id=record.topic_id,
        accepted=not blockers,
        blockers=blockers,
        advisories=advisories,
        not_evaluated=not_evaluated,
        derived_dimension_resolutions=derived_resolutions,
    )


def _matrix_blockers(
    record: VerificationRecord,
    advisories: list[str],
    *,
    verification_unit_ids: list[str] | None,
    require: bool,
    optional_unit_ids: list[str] | None = None,
    contract_declared: bool | None,
    terminal_issue_ids: set[str],
) -> list[Blocker]:
    from wmed.verification.units import BLOCKING_STATES, VerificationMatrix

    if record.verification_matrix is None and getattr(record, "criteria_evaluation", None) is not None:
        # A criteria-engine record carries its per-obligation evidence in
        # `criteria_evaluation` (checked by `criteria_blockers`); a matrix is
        # present only when preflight raised attention units.
        return []
    if record.verification_matrix is None:
        if require:
            return [
                Blocker(
                    criterion="verification_matrix_missing",
                    detail="the verification record carries no per-unit dispositions; this "
                    "deployment requires every contract unit to be disposed of in one run",
                )
            ]
        if contract_declared:
            advisories.append(
                "[verification_matrix:legacy_record] the verification record predates per-unit "
                "dispositions, so nothing on it shows that every contract requirement was "
                "evaluated — absence of a finding is not evidence of a pass"
            )
        return []
    try:
        matrix = VerificationMatrix.model_validate(record.verification_matrix)
    except ValueError as exc:
        return [
            Blocker(
                criterion="verification_matrix_malformed",
                detail=str(exc).splitlines()[0][:200],
            )
        ]
    out: list[Blocker] = []
    disposed = [d.unit_id for d in matrix.dispositions]
    expected = list(matrix.expected_unit_ids)
    # Recomputed from the stored dispositions, never read off the stored flag.
    missing = [u for u in expected if u not in set(disposed)]
    duplicates = sorted({u for u in disposed if disposed.count(u) > 1})
    if missing or duplicates or not matrix.complete:
        out.append(
            Blocker(
                criterion="verification_matrix_incomplete",
                detail=f"{len(missing)} of {len(expected)} required unit(s) undisposed"
                + (f" (e.g. {', '.join(missing[:4])})" if missing else "")
                + (f"; duplicated: {', '.join(duplicates[:4])}" if duplicates else "")
                + ("; the run recorded itself incomplete" if not matrix.complete else ""),
            )
        )
    if verification_unit_ids is not None:
        absent = [u for u in verification_unit_ids if u not in set(expected)]
        if absent:
            out.append(
                Blocker(
                    criterion="verification_matrix_contract_mismatch",
                    detail=f"{len(absent)} unit(s) the current contract requires were not in the "
                    f"run's checklist (e.g. {', '.join(absent[:4])}); the run verified a "
                    "different contract",
                )
            )
    # A unit is optional only if the run recorded it optional AND (when the
    # caller supplies the current contract's optional ids) the current
    # contract still says so: a record cannot make content optional that the
    # contract now requires.
    optional = set(matrix.optional_unit_ids)
    if optional_unit_ids is not None:
        optional &= set(optional_unit_ids)
    for d in matrix.dispositions:
        blocking = (d.state in BLOCKING_STATES and d.unit_id not in optional) or d.unit_id in matrix.blocking_unit_ids
        if not blocking:
            if d.state in BLOCKING_STATES:
                advisories.append(
                    f"[verification_unit:{d.unit_id}] {d.state.value}; optional contract content, "
                    "does not block"
                )
            continue
        if d.issue_ids and all(i in terminal_issue_ids for i in d.issue_ids):
            advisories.append(
                f"[verification_unit:{d.unit_id}] {d.state.value}; every finding it names is "
                "terminally dispositioned"
            )
            continue
        out.append(
            Blocker(
                criterion="verification_unit_blocking",
                detail=f"{d.unit_id} disposed {d.state.value}"
                + (f" (findings {', '.join(d.issue_ids)})" if d.issue_ids else ""),
            )
        )
    return out


def derive_reference_resolution(
    record: VerificationRecord,
    *,
    supplied: list[DimensionResolution],
    deterministic_ok: bool | None,
    integrity_clean: bool | None,
    terminal_issue_ids: set[str],
    candidate_sha256: str | None,
    verification_sha256: str | None,
    evidence_packet_sha256: str | None,
) -> DimensionResolution | None:
    """A deterministic resolution of the REFERENCES dimension for THIS
    candidate, when the verifier's `references_verified: false` is explained
    by nothing the record contains.

    WHAT WAS HAPPENING
        The verifier prompt says "set the relevant *_verified booleans false
        until fixed" for any major finding. The model's `references_verified`
        therefore tracks citation-class findings — a claim id anchoring the
        wrong clause of a summary entry, a citation on a neater sentence — and
        sometimes nothing at all. The gate's REFERENCES dimension means reader
        reference integrity: every inline citation resolves to a packet source
        and the bibliography lists exactly what is cited. Both are checked in
        code, on the bytes in hand, and no basis relaxes them. Across
        frostbite, heat illness and drowning the same FALSE arrived with no
        reference-integrity finding, the deterministic checks passed, and a
        physician had to author a `deterministic_current_state` resolution by
        hand for the record to accept. That resolution asserted no fact a human
        knew and code did not.

    WHAT THIS DOES
        Derives that same resolution, on the same basis, under conditions
        stricter than the human one needed:
          * the deterministic citation check ran and passed (no unlinked id);
          * the reader-integrity check ran and passed;
          * every citation-class finding on the record is terminally
            adjudicated — an outstanding one still blocks through
            `reconcile_issues`, and while it stands the boolean is NOT
            unexplained;
          * the candidate, verification and packet identities are all known,
            because the resolution is durable and the gate refuses an unbound
            one.
        A supplied (human) resolution for the dimension takes precedence and
        nothing is derived. The verifier's boolean is never rewritten.

    WHAT THIS DOES NOT DO
        It never resolves NUMERIC_CLAIMS or GUIDELINE_CURRENCY, never excuses
        a check that fails against these bytes, and never touches a finding.
        The publication gate re-runs the basis against the live candidate
        (`_basis_still_holds`) and applies reader-reference integrity on its
        own terms regardless.
    """
    if record.references_verified:
        return None
    if any(r.dimension is VerificationDimension.REFERENCES for r in supplied):
        return None
    if deterministic_ok is not True or integrity_clean is not True:
        return None
    if not (candidate_sha256 and verification_sha256 and evidence_packet_sha256):
        return None
    citation_ids = sorted(
        i.issue_id for i in record.issues if i.issue_type is IssueType.CITATION
    )
    outstanding = [i for i in citation_ids if i not in terminal_issue_ids]
    if outstanding:
        return None
    findings_note = (
        "citation-class findings on the record, each terminally adjudicated: "
        + ", ".join(citation_ids)
        if citation_ids
        else "no citation-class finding on the record"
    )
    return DimensionResolution(
        dimension=VerificationDimension.REFERENCES,
        resolved=True,
        basis=ResolutionBasis.DETERMINISTIC_CURRENT_STATE,
        binding=ArtifactBinding(
            topic_id=record.topic_id,
            candidate_sha256=candidate_sha256,
            verification_sha256=verification_sha256,
            evidence_packet_sha256=evidence_packet_sha256,
        ),
        supporting_checks=[
            "every inline [@id] citation resolves to a packet source (0 unlinked)",
            (
                "reader reference integrity: no empty bibliography, no unused, no unresolved "
                "and no duplicate entries"
            ),
            findings_note,
        ],
        supporting_issue_ids=citation_ids,
        decided_by="wmed accept (deterministic reference reconciliation)",
        reason=(
            "the verifier recorded references_verified=false for the draft it read and "
            "attached no outstanding citation finding; the deterministic reference checks "
            "pass on this exact candidate. Derived by code; the verifier's boolean is "
            "preserved unchanged as provenance."
        ),
    )


def criteria_blockers(
    record: VerificationRecord,
    *,
    criteria_set_digest: str | None = None,
    candidate_sha256_raw: str | None = None,
    advisories: list[str] | None = None,
) -> list[Blocker]:
    """Blockers from a criteria-engine evaluation stored on the record.

    Never trusts the stored `certified` flag: conclusions are re-read from the
    stored per-criterion results. No adjudication path clears an unresolved
    criterion or a contract ambiguity — the first needs a valid verification,
    the second an author. Records the criteria engine did not write are
    unaffected.
    """
    from wmed.verification.criteria_engine import (
        FINDING_CONCLUSIONS,
        SATISFIED_CONCLUSIONS,
        Conclusion,
        CriteriaEvaluation,
    )

    raw = getattr(record, "criteria_evaluation", None)
    if raw is None:
        return []
    try:
        evaluation = CriteriaEvaluation.model_validate(raw)
    except ValueError as exc:
        return [Blocker(criterion="criteria_evaluation_malformed", detail=str(exc).splitlines()[0][:200])]
    out: list[Blocker] = []
    if evaluation.run_validity != "valid":
        out.append(
            Blocker(
                criterion="criteria_run_incomplete",
                detail=f"the criteria verification run is {evaluation.run_validity}: "
                + "; ".join(evaluation.structural_problems[:3]),
            )
        )
    known = {i.issue_id for i in assign_issue_ids(record).issues}
    recomputed_certified = evaluation.run_validity == "valid"
    for ev in evaluation.criteria:
        if ev.conclusion is Conclusion.UNRESOLVED:
            recomputed_certified = False
            out.append(
                Blocker(
                    criterion="criteria_unresolved",
                    detail=f"{ev.criterion_id} was not validly verified ({ev.derivation[:160]}); a new "
                    "verification is required — this is not an article defect",
                )
            )
        elif ev.conclusion is Conclusion.CONTRACT_AMBIGUITY:
            recomputed_certified = False
            out.append(
                Blocker(
                    criterion="criteria_contract_ambiguity",
                    detail=f"{ev.criterion_id}: the contract obligation is unclear; the contract author must "
                    "clarify it",
                )
            )
        elif ev.conclusion in FINDING_CONCLUSIONS:
            recomputed_certified = False
            if not any(i in known for i in ev.issue_ids):
                out.append(
                    Blocker(
                        criterion="criteria_finding_without_issue",
                        detail=f"{ev.criterion_id} concluded {ev.conclusion.value} but names no finding on the "
                        "record, so it cannot be reconciled by identity",
                    )
                )
        elif ev.conclusion not in SATISFIED_CONCLUSIONS:
            recomputed_certified = False
    if evaluation.certified and not recomputed_certified:
        out.append(
            Blocker(
                criterion="criteria_evaluation_inconsistent",
                detail="the stored evaluation claims certification its own criterion results do not support",
            )
        )
    identity = evaluation.identity or {}
    if criteria_set_digest is not None and identity.get("criteria_set_digest") != criteria_set_digest:
        out.append(
            Blocker(
                criterion="criteria_binding_mismatch",
                detail="the run verified criteria set "
                f"{str(identity.get('criteria_set_digest'))[:12]}…, the current contract's is {criteria_set_digest[:12]}…",
            )
        )
    got_candidate = (identity.get("candidate") or {}).get("candidate_sha256")
    if candidate_sha256_raw is not None and got_candidate != candidate_sha256_raw:
        out.append(
            Blocker(
                criterion="criteria_binding_mismatch",
                detail=f"the run indexed candidate {str(got_candidate)[:12]}…, this candidate is "
                f"{candidate_sha256_raw[:12]}…",
            )
        )
    if advisories is not None and not out and evaluation.certified:
        advisories.append(
            f"[criteria_engine] {len(evaluation.criteria)} criteria certified by {evaluation.engine_version} "
            "(identity and structure checked by code; semantic judgement is the verifier's)"
        )
    return out
