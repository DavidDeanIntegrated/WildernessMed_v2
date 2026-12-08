"""Finite verifier acceptance semantics.

INVARIANT UNDER TEST
    A final verifier must have a finite specification. "Acceptable" is a
    property of the CHAPTER against written criteria, not a property of a
    particular verifier call. Otherwise the only strategy is to keep calling a
    fresh verifier until one says PASS, which is sampling until you get the
    answer you want.

Built on a HYPOTHERMIA record throughout. Acceptance policy is not about
altitude, and the AMS runs are what showed it was missing — a suite written on
the AMS record would prove nothing about the policy's generality.

No model or network calls anywhere in this file.
"""

from __future__ import annotations

import pytest

from wmed.models.run import (
    FindingClass,
    IssueAdjudication,
    IssueDisposition,
    IssueType,
    Verdict,
    VerificationRecord,
    VerifierIssue,
)
from wmed.verification.acceptance import evaluate


class FakeSemanticReport:
    def __init__(self, critical=(), advisory=()):
        self.critical = list(critical)
        self.findings = list(critical) + list(advisory)


class FakeFinding:
    def __init__(self, claim_id, kind, is_critical):
        self.claim_id = claim_id
        self.kind = kind
        self.detail = f"{kind} on {claim_id}"
        self.is_critical = is_critical


class FakeCoverage:
    def __init__(self, uncovered=()):
        self.uncovered = list(uncovered)


class FakeReq:
    def __init__(self, rid, missing):
        self.requirement_id = rid
        self.missing_concepts = list(missing)


def record(**kw) -> VerificationRecord:
    base = {
        "topic_id": "hypothermia",
        "verdict": Verdict.PASS,
        "critical_errors": [],
        "major_errors": [],
        "minor_errors": [],
        "numeric_claims_verified": True,
        "references_verified": True,
        "guideline_currency_verified": True,
        "publication_allowed": False,
        "issues": [],
    }
    base.update(kw)
    return VerificationRecord.model_validate(base)


def issue(**kw) -> VerifierIssue:
    base = {
        "issue_type": IssueType.WRITING,
        "severity": "major",
        "description": "a finding",
        "finding_class": FindingClass.UNCLASSIFIED,
    }
    base.update(kw)
    return VerifierIssue.model_validate(base)


class FakeNumericReport:
    def __init__(self, blocking=(), manual=()):
        self.blocking = list(blocking)
        self.manual_review = list(manual)


#: A minimal chapter whose bibliography matches its citations, so reference
#: integrity is satisfied and the test is about the criterion it names.
CLEAN_CHAPTER = (
    "## Management\n\nText. [@s1]\n\n## References\n\n- **s1.** *A study.*\n"
)


def full(rec, **kw):
    """Evaluate with every optional input supplied, so `not_evaluated` is empty
    and the test is about the criterion it names."""
    defaults = {
        "semantic_report": FakeSemanticReport(),
        "numeric_report": FakeNumericReport(),
        "coverage_report": FakeCoverage(),
        "unlinked_citation_ids": [],
        "candidate_markdown": CLEAN_CHAPTER,
        "pair_binding_sha256": "0" * 64,
    }
    defaults.update(kw)
    return evaluate(rec, **defaults)


# ---------------------------------------------------------------------------
# The baseline: a clean record accepts
# ---------------------------------------------------------------------------


def test_a_clean_record_with_every_criterion_evaluated_is_accepted():
    assert full(record()).accepted


def test_acceptance_is_a_property_of_the_chapter_not_of_the_call():
    """Same inputs, same answer, every time. This is the whole point: a second
    opinion cannot be obtained by asking again."""
    rec = record(major_errors=["m"], issues=[issue(finding_class=FindingClass.FACTUAL_ERROR)])
    first = full(rec)
    for _ in range(5):
        again = full(rec)
        assert again.accepted == first.accepted
        assert [b.criterion for b in again.blockers] == [b.criterion for b in first.blockers]


# ---------------------------------------------------------------------------
# The advisory allowlist, and its direction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "cls",
    [
        FindingClass.STYLISTIC_PREFERENCE,
        FindingClass.OUT_OF_CONTRACT_DEPTH,
        FindingClass.NEWER_REVIEW_PREFERENCE,
        FindingClass.CITATION_PLACEMENT_UNAMBIGUOUS,
    ],
)
def test_an_editorial_major_does_not_block(cls):
    """'More depth would be nice' and 'a newer review exists' are preferences.
    They are recorded as advisories and do not stop a finished chapter."""
    result = full(record(major_errors=["m"], issues=[issue(finding_class=cls)]))
    assert result.accepted, result.blockers
    assert any(cls.value in a for a in result.advisories)


@pytest.mark.parametrize(
    "cls",
    [
        FindingClass.FACTUAL_ERROR,
        FindingClass.UNSUPPORTED_RECOMMENDATION,
        FindingClass.NUMERIC_DISCREPANCY,
        FindingClass.CITATION_MISATTRIBUTION,
        FindingClass.OMITTED_CONTRAINDICATION,
        FindingClass.EPISTEMIC_OVERSTATEMENT,
        FindingClass.LOST_QUALIFICATION,
        FindingClass.MISSING_CONTRACT_CONCEPT,
        FindingClass.EVIDENCE_INADEQUATE,
    ],
)
def test_a_medical_major_blocks(cls):
    """It blocks as UNRECONCILED: since reconciliation became identity-based, a
    medical finding blocks because nothing adjudicated it, and the blocker
    names the finding and its class."""
    result = full(record(major_errors=["m"], issues=[issue(finding_class=cls)]))
    assert not result.accepted
    assert any(b.criterion == "unreconciled_issue" for b in result.blockers)
    assert any(cls.value in b.detail for b in result.blockers)


def test_an_unrecognised_finding_class_blocks():
    """The direction that matters. A verifier inventing a finding type must not
    weaken the gate by accident, so anything not on the advisory allowlist
    blocks — including the default."""
    result = full(record(major_errors=["m"], issues=[issue()]))
    assert not result.accepted
    assert any("unclassified" in b.detail for b in result.blockers)


def test_a_minor_finding_never_blocks_whatever_its_class():
    result = full(
        record(
            minor_errors=["m"],
            issues=[issue(severity="minor", finding_class=FindingClass.FACTUAL_ERROR)],
        )
    )
    assert result.accepted, result.blockers


# ---------------------------------------------------------------------------
# The two lists cannot diverge silently
# ---------------------------------------------------------------------------


def test_a_major_error_with_no_typed_issue_blocks_as_unclassified():
    """Otherwise a verifier could park a real defect in the free-text list,
    type nothing, and be accepted."""
    result = full(record(major_errors=["something is wrong and nobody typed it"]))
    assert not result.accepted
    assert any("unclassified" in b.criterion for b in result.blockers)


def test_a_critical_error_blocks_even_when_typed_as_advisory():
    """A critical is a critical. No class waves one through."""
    result = full(
        record(
            critical_errors=["a critical"],
            issues=[
                issue(severity="critical", finding_class=FindingClass.STYLISTIC_PREFERENCE)
            ],
        )
    )
    assert not result.accepted
    assert any(b.criterion == "no_critical_errors" for b in result.blockers)


# ---------------------------------------------------------------------------
# Unevaluated is not passed
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "omit",
    ["semantic_report", "numeric_report", "coverage_report", "unlinked_citation_ids"],
)
def test_an_unevaluated_criterion_blocks(omit):
    """'We did not check' and 'we checked and it was fine' must never look the
    same to a caller."""
    kwargs = {
        "semantic_report": FakeSemanticReport(),
        "numeric_report": FakeNumericReport(),
        "coverage_report": FakeCoverage(),
        "unlinked_citation_ids": [],
        "candidate_markdown": CLEAN_CHAPTER,
        "pair_binding_sha256": "0" * 64,
    }
    kwargs[omit] = None
    result = evaluate(record(), **kwargs)
    assert not result.accepted
    assert result.not_evaluated


# ---------------------------------------------------------------------------
# The individual criteria
# ---------------------------------------------------------------------------


def test_a_high_risk_semantic_failure_blocks_and_an_advisory_one_does_not():
    blocking = full(
        record(),
        semantic_report=FakeSemanticReport(critical=[FakeFinding("C1", "negation_lost", True)]),
    )
    assert not blocking.accepted
    advisory = full(
        record(),
        semantic_report=FakeSemanticReport(advisory=[FakeFinding("C2", "modality", False)]),
    )
    assert advisory.accepted, advisory.blockers


def test_an_uncovered_contract_requirement_blocks():
    result = full(
        record(), coverage_report=FakeCoverage(uncovered=[FakeReq("rewarming", ["afterdrop"])])
    )
    assert not result.accepted
    assert any(b.criterion == "coverage_contract" for b in result.blockers)


def test_a_citation_that_does_not_resolve_to_the_packet_blocks():
    result = full(record(), unlinked_citation_ids=["doi-10-1234-not-held"])
    assert not result.accepted
    assert any(b.criterion == "evidence_linkage" for b in result.blockers)


@pytest.mark.parametrize(
    "dimension",
    ["numeric_claims_verified", "references_verified", "guideline_currency_verified"],
)
def test_a_failed_verification_dimension_blocks(dimension):
    result = full(record(**{dimension: False}))
    assert not result.accepted
    assert any(b.criterion == dimension for b in result.blockers)


# Reconciliation by IDENTITY — including the disposition rules that used to
# live here as separate research/challenge maps — now has its own suite in
# tests/test_issue_reconciliation.py. Two cases stay here because they are
# about the ACCEPTANCE CRITERIA rather than about reconciliation.


def test_an_unadjudicated_medical_finding_blocks():
    rec = record(
        major_errors=["m"],
        issues=[issue(finding_class=FindingClass.EVIDENCE_INADEQUATE, description="corpus thin")],
    )
    assert not full(rec).accepted


def test_genuine_scientific_uncertainty_is_a_legitimate_end_state():
    """A chapter that names what the field does not know is finished, not
    deficient."""
    rec = record(
        major_errors=["m"],
        issues=[issue(finding_class=FindingClass.EVIDENCE_INADEQUATE, description="corpus thin")],
    )
    result = full(
        rec,
        adjudications=[
            IssueAdjudication(
                source_issue_id="I01",
                disposition=IssueDisposition.GENUINE_SCIENTIFIC_UNCERTAINTY,
                reason="searched; the field has not settled it",
            )
        ],
    )
    assert result.accepted, result.blockers


# ---------------------------------------------------------------------------
# Acceptance is not publication
# ---------------------------------------------------------------------------


def test_acceptance_does_not_grant_publication():
    """Acceptance says a chapter is finished. The publication gate decides
    separately whether it may go on the site, and still refuses what it always
    refused."""
    rec = record(verdict=Verdict.PASS_WITH_REVISIONS, publication_allowed=False)
    result = full(rec)
    assert result.accepted
    from wmed.models.run import PUBLISHABLE_VERDICTS

    assert rec.verdict not in PUBLISHABLE_VERDICTS
    assert rec.publication_allowed is False
