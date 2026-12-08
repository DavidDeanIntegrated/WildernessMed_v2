"""Guarded adoption of an externally assembled candidate as the canonical draft
(2026-09-07).

THE GAP THIS CLOSES
    A chapter assembled side by side — `wmed draft --no-state`, summary repair,
    packet normalization, hand corrections — and cleared by a verifier-direct
    PASS had no route into the lifecycle. `researched → drafted` is written only
    by the writer commands, so a validated artifact that the writer did not
    produce could be verified, accepted and approved and still have no
    lifecycle state that could publish it. The alternatives were a writer call
    that would replace the artifact, or editing the state file by hand.

WHAT ADOPTION IS
    A deterministic, guarded way to say: THIS validated artifact is the topic's
    canonical draft. It takes the ordinary, legal `researched → drafted` edge
    through `TopicState.advance`, installs the exact candidate bytes at the
    canonical draft path, freezes the exact evidence packet it was validated
    against as that run's `final-evidence-packet.json` (so `verify`, `accept`
    and `publish` resolve the same packet by their normal rule), and writes a
    provenance record naming the source path, both digests, the timestamp, the
    basis and every deterministic result.

WHAT ADOPTION IS NOT
    It does not verify, approve, promote or publish. It creates no
    verification record, no pair binding, no acceptance, no state beyond
    DRAFTED. Only the normal verifier may establish that these exact bytes are
    verified; only the publication guard may authorize publication. Every
    deterministic publication check must already pass — a candidate that would
    be refused at publication is refused here, before it becomes canonical.

RECOVERY EDGES
    The same guarded machinery serves two resubmission edges, each behind its
    own explicit flag: `--from-quarantine` (quarantined → drafted) and
    `--from-failed` (failed → drafted). Both exist for the same reason: A
    PHYSICIAN MUST BE ABLE TO CORRECT A DRAFT WITHOUT FORCING A MODEL TO
    REWRITE IT. Both are RESUBMISSION edges, not approval edges — they record
    what evaluation the replacement supersedes, refuse a byte-identical no-op,
    leave every historical artifact intact, and still end at DRAFTED with a
    fresh canonical verification mandatory before publication.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket, validate_packet
from wmed.models.topic import LEGAL_TRANSITIONS, TopicState, TopicStatus
from wmed.publication.physician_statements import statements_for

ADOPTION_BASIS = "externally_assembled_candidate"
#: Basis recorded when the topic re-enters DRAFTED from QUARANTINED with a
#: corrected candidate: the human-decision twin of `revise --from-quarantine`.
QUARANTINE_RESUBMISSION_BASIS = "physician_corrected_quarantine_resubmission"
#: Basis recorded when the topic re-enters DRAFTED from FAILED with a corrected
#: candidate: the human-decision twin of `revise` on a revisable failure. A
#: verification that did not authorize publication is a REASON TO CORRECT, not
#: a reason to force a model to rewrite the chapter.
FAILED_RESUBMISSION_BASIS = "physician_corrected_failed_resubmission"
#: Bases recorded when the corrected candidate was PREPARED by an authorized
#: operator (for example an assistant working from admitted evidence) and no
#: physician has corrected or approved it. The two `physician_corrected_*`
#: labels keep their historical meaning; they are only written when the
#: operator states that a physician made the correction. Neither label is an
#: approval: the resubmission ends at DRAFTED either way, and publication still
#: needs a fresh verification and a physician final acceptance bound to these
#: bytes (`wmed.publication.gate`).
OPERATOR_QUARANTINE_RESUBMISSION_BASIS = "operator_prepared_quarantine_resubmission_unapproved"
#: Bases for replacing an UNPUBLISHED VERIFIED candidate (2026-09-17). The
#: successor starts at DRAFTED with nothing inherited from the predecessor's
#: verification or acceptance.
VERIFIED_REPLACEMENT_BASIS = "physician_corrected_unpublished_verified_replacement"
OPERATOR_VERIFIED_REPLACEMENT_BASIS = "operator_prepared_unpublished_verified_replacement_unapproved"
REPLACEMENT_JOURNAL = "verified-replacement.json"
OPERATOR_FAILED_RESUBMISSION_BASIS = "operator_prepared_failed_resubmission_unapproved"
#: Who prepared a resubmitted correction. Stated by the operator on every
#: resubmission, never defaulted: a default would put a physician's name on
#: work a physician never did, or hide one who did.
PREPARED_BY_PHYSICIAN = "physician"
PREPARED_BY_OPERATOR = "operator"
PREPARED_BY_CHOICES = (PREPARED_BY_PHYSICIAN, PREPARED_BY_OPERATOR)
_RESUBMISSION_BASES = {
    ("quarantine", PREPARED_BY_PHYSICIAN): QUARANTINE_RESUBMISSION_BASIS,
    ("quarantine", PREPARED_BY_OPERATOR): OPERATOR_QUARANTINE_RESUBMISSION_BASIS,
    ("failed", PREPARED_BY_PHYSICIAN): FAILED_RESUBMISSION_BASIS,
    ("failed", PREPARED_BY_OPERATOR): OPERATOR_FAILED_RESUBMISSION_BASIS,
}
ADOPTION_RECORD_KIND = "draft adoption"
ADOPTION_SCHEMA_VERSION = 1
ADOPTION_SIDECAR_SUFFIX = ".adoption.json"

_ADVISORY_DRIFT_RE = re.compile(
    r"^semantic drift in \S+: (negation_added|modality_weakened|modality_escalated)\b"
)


class AdoptionValidation(BaseModel):
    """Every deterministic result the adoption rests on, as recorded."""

    draft_problems: list[str] = Field(default_factory=list)
    clinical_summary_problems: list[str] = Field(default_factory=list)
    packet_problems: list[str] = Field(default_factory=list)
    reference_problems: list[str] = Field(default_factory=list)
    numeric_blocking: list[str] = Field(default_factory=list)
    numeric_manual_review: int = 0
    semantic_critical: list[str] = Field(default_factory=list)
    semantic_advisories: int = 0
    report_meta: dict[str, bool] = Field(default_factory=dict)
    report_meta_problems: list[str] = Field(default_factory=list)
    coverage_counts: dict[str, int] = Field(default_factory=dict)
    coverage_unbound: list[str] = Field(default_factory=list)
    #: Recorded physician statements found verbatim in the body (reported, not blocking).
    coverage_physician_judgement: list[str] = Field(default_factory=list)
    label_enumeration_counts: dict[str, int] = Field(default_factory=dict)
    label_enumeration_partial: list[str] = Field(default_factory=list)
    label_enumeration_checked: bool = False
    recommendation_scope: list[str] = Field(default_factory=list)
    recommendation_scope_checked: bool = False
    frontmatter_problems: list[str] = Field(default_factory=list)
    #: Issue #84 (2): regimens whose bound claims share no source (advisory, not blocking).
    hybrid_regimens: list[str] = Field(default_factory=list)
    #: Issue #84 (1): actionable prose Field-Summary lines with no structured
    #: counterpart (the site will not show them). Advisory, not blocking.
    lost_summary_instructions: list[dict] = Field(default_factory=list)
    #: What the #84 advisories were computed on (advisory evaluation 2026-10-08):
    #: a stale draft and the published artifact give different advisories, so
    #: each record names its input. `candidate_sha256` hashes the candidate TEXT
    #: as validated, UTF-8 encoded (after any newline translation by the
    #: reader); `packet_content_sha256` hashes the packet model's JSON, NOT the
    #: packet file's bytes.
    advisory_inputs: dict[str, str] = Field(default_factory=dict)

    @property
    def blocking(self) -> list[str]:
        out: list[str] = []
        out += [f"frontmatter: {p}" for p in self.frontmatter_problems]
        out += [f"draft: {p}" for p in self.draft_problems]
        out += [f"clinical summary: {p}" for p in self.clinical_summary_problems]
        out += [f"packet: {p}" for p in self.packet_problems]
        out += [f"references: {p}" for p in self.reference_problems]
        out += [f"unsupported number: {p}" for p in self.numeric_blocking]
        out += [f"meaning changed: {p}" for p in self.semantic_critical]
        out += [f"report meta {k} is false" for k, v in self.report_meta.items() if not v]
        out += [f"report: {p}" for p in self.report_meta_problems]
        out += [f"unbound active recommendation: {p}" for p in self.coverage_unbound]
        out += [f"label enumeration PARTIAL: {p}" for p in self.label_enumeration_partial]
        out += [f"recommendation scope: {p}" for p in self.recommendation_scope]
        return out

    @property
    def ok(self) -> bool:
        return not self.blocking


class _FailedEvaluation(BaseModel):
    """The canonical verification record and pair binding for a topic whose
    last evaluation did not authorize publication.

    Shared by both recovery edges — quarantine resubmission and failed
    resubmission — because both must answer the same question before a
    replacement may be adopted: WHICH evaluation, of WHICH bytes, is being
    superseded. Read from disk, never asserted by the operator.
    """

    verification_path: str
    verification_sha256: str
    verdict: str
    critical: int
    major: int
    minor: int
    findings: list[str] = Field(default_factory=list)
    binding_path: str | None = None
    binding_sha256: str | None = None
    candidate_bytes_sha256: str | None = None
    candidate_identity_sha256: str | None = None
    packet_sha256: str | None = None
    run_id: str | None = None


def _resolve_failed_evaluation(
    paths, topic_id: str, *, missing_record_detail: str
) -> tuple[_FailedEvaluation | None, list[str]]:
    """The canonical verification record, its pair binding and the run that
    produced it. Missing provenance is a refusal, not a blank: a resubmission
    must be able to say exactly what it replaces."""
    from wmed.models.run import VerificationRecord
    from wmed.publication.identity import verification_digest
    from wmed.verification.binding import binding_digest, binding_path, parse_binding

    problems: list[str] = []
    vfile = paths.verification / f"{topic_id}.json"
    if not vfile.is_file():
        return None, [f"no canonical verification record at {vfile}; {missing_record_detail}"]
    try:
        record = VerificationRecord.model_validate_json(vfile.read_text())
    except ValueError as exc:
        return None, [f"the canonical verification record does not parse: {str(exc)[:120]}"]
    vdigest = verification_digest(record)
    ev = _FailedEvaluation(
        verification_path=str(vfile),
        verification_sha256=vdigest,
        verdict=record.verdict.value,
        critical=len(record.critical_errors),
        major=len(record.major_errors),
        minor=len(record.minor_errors),
        findings=[*record.critical_errors, *record.major_errors, *record.minor_errors],
    )
    bpath = binding_path(vfile)
    if bpath.is_file():
        try:
            b = parse_binding(bpath)
        except Exception as exc:  # noqa: BLE001 - an unreadable binding is a refusal below
            return None, [f"the failed verification's pair binding does not parse: {str(exc)[:120]}"]
        if b.verification_sha256 != vdigest:
            problems.append(
                f"the pair binding beside {vfile.name} names verification {b.verification_sha256[:12]}…, "
                f"but the record hashes to {vdigest[:12]}…"
            )
        ev.binding_path = str(bpath)
        ev.binding_sha256 = binding_digest(b)
        ev.candidate_bytes_sha256 = b.candidate_bytes_sha256
        ev.candidate_identity_sha256 = b.candidate_identity_sha256
        ev.packet_sha256 = b.evidence_packet_sha256
    else:
        problems.append(
            f"no pair binding beside {vfile.name}; the failed evaluation cannot say which bytes it read, "
            "so a resubmission cannot show what it replaces"
        )
    if paths.runs.is_dir():
        for cand in sorted(paths.runs.glob(f"*-{topic_id}/verification-*.json")):
            if cand.name.endswith(".binding.json"):
                continue
            try:
                if verification_digest(VerificationRecord.model_validate_json(cand.read_text())) == vdigest:
                    ev.run_id = cand.parent.name
            except ValueError:
                continue
    return ev, problems


class QuarantineProvenance(BaseModel):
    """WHAT FAILED, so the record can say what bytes replaced it. Read from the
    quarantine directory, the canonical verification record and its pair
    binding — never asserted by the operator."""

    quarantine_dir: str
    quarantine_reasons: list[str] = Field(default_factory=list)
    quarantining_run_id: str | None = None
    failed_verification_path: str
    failed_verification_sha256: str
    failed_verdict: str
    failed_critical: int
    failed_major: int
    failed_minor: int
    failed_findings: list[str] = Field(default_factory=list)
    failed_binding_path: str | None = None
    failed_binding_sha256: str | None = None
    failed_candidate_bytes_sha256: str | None = None
    failed_candidate_identity_sha256: str | None = None
    failed_packet_sha256: str | None = None


class FailedVerificationProvenance(BaseModel):
    """WHAT FAILED VERIFICATION, so the record can say what bytes replaced it.

    The twin of `QuarantineProvenance` for the FAILED state: a topic whose
    canonical verification returned a verdict that did not authorize
    publication, and which a physician corrected by hand instead of paying a
    reviser. Read from the canonical verification record and its pair binding
    — never asserted by the operator. The failed record, its binding and the
    superseded draft bytes are preserved, never rewritten.
    """

    failed_topic_status: str
    failed_verification_path: str
    failed_verification_sha256: str
    failed_verdict: str
    failed_critical: int
    failed_major: int
    failed_minor: int
    failed_findings: list[str] = Field(default_factory=list)
    failed_binding_path: str | None = None
    failed_binding_sha256: str | None = None
    failed_candidate_bytes_sha256: str | None = None
    failed_candidate_identity_sha256: str | None = None
    failed_packet_sha256: str | None = None
    failing_run_id: str | None = None
    #: Byte-for-byte copy of the canonical draft this adoption replaced, kept
    #: beside the new run so the failed candidate survives the overwrite.
    superseded_draft_path: str = ""
    superseded_draft_sha256: str | None = None


def resolve_failed_provenance(paths, topic_id: str) -> tuple[FailedVerificationProvenance | None, list[str]]:
    """The failed evaluation a FAILED resubmission supersedes."""
    ev, problems = _resolve_failed_evaluation(
        paths, topic_id,
        missing_record_detail="the failed topic has no evaluation to supersede",
    )
    if ev is None:
        return None, problems
    prov = FailedVerificationProvenance(
        failed_topic_status=TopicStatus.FAILED.value,
        failed_verification_path=ev.verification_path,
        failed_verification_sha256=ev.verification_sha256,
        failed_verdict=ev.verdict,
        failed_critical=ev.critical,
        failed_major=ev.major,
        failed_minor=ev.minor,
        failed_findings=ev.findings,
        failed_binding_path=ev.binding_path,
        failed_binding_sha256=ev.binding_sha256,
        failed_candidate_bytes_sha256=ev.candidate_bytes_sha256,
        failed_candidate_identity_sha256=ev.candidate_identity_sha256,
        failed_packet_sha256=ev.packet_sha256,
        failing_run_id=ev.run_id,
    )
    return prov, problems


class VerifiedReplacementProvenance(BaseModel):
    """What an unpublished VERIFIED candidate was, recorded before it is replaced.

    Read from disk under the replacement lock: the canonical draft, the canonical
    verification record and its pair binding, the frozen packet that binding
    names, and every final-acceptance record on file for the topic. Each
    preserved copy is written and re-hashed before any active file changes.
    """

    reason: str
    expected_candidate_identity_sha256: str
    predecessor_candidate_bytes_sha256: str
    predecessor_candidate_identity_sha256: str
    predecessor_packet_sha256: str | None = None
    predecessor_verification_sha256: str
    predecessor_verdict: str
    predecessor_binding_sha256: str | None = None
    predecessor_last_verified: str | None = None
    predecessor_verification_basis: str | None = None
    #: name -> {"path", "sha256"} of the byte copies kept under the new run.
    preserved: dict[str, dict] = Field(default_factory=dict)
    #: Final-acceptance records present at replacement time (left in place):
    #: path, file sha256, and the candidate identity each one approved. None of
    #: them can authorize the successor (`replacement_acceptance_problems`).
    acceptance_records: list[dict] = Field(default_factory=list)
    replaced_at: datetime | None = None


class AdoptionRecord(BaseModel):
    kind: str = ADOPTION_RECORD_KIND
    schema_version: int = ADOPTION_SCHEMA_VERSION
    topic_id: str
    adopted_at: datetime
    basis: str = ADOPTION_BASIS
    #: Who prepared a resubmitted correction (`physician` / `operator`); None on
    #: ordinary adoption and on records written before the field existed.
    prepared_by: str | None = None
    source_candidate_path: str
    candidate_bytes_sha256: str
    candidate_identity_sha256: str
    source_packet_path: str
    packet_sha256: str
    installed_draft_path: str = ""
    installed_packet_path: str = ""
    from_status: str
    to_status: str = TopicStatus.DRAFTED.value
    validation: AdoptionValidation
    #: Present only for a quarantine resubmission: the failed evaluation this
    #: candidate supersedes for lifecycle progression. The failed record, its
    #: binding and the quarantine directory are never deleted.
    quarantine: QuarantineProvenance | None = None
    #: Present only for a FAILED resubmission: the failed verification this
    #: candidate supersedes for lifecycle progression. The failed record, its
    #: binding and the superseded draft bytes are never destroyed.
    failed: FailedVerificationProvenance | None = None
    #: Present only for an unpublished VERIFIED replacement.
    verified_replacement: VerifiedReplacementProvenance | None = None
    #: Non-empty means the adoption was refused and nothing was written.
    problems: list[str] = Field(default_factory=list)
    dry_run: bool = False


class AdoptionResult(BaseModel):
    adopted: bool
    record: AdoptionRecord
    state: TopicState | None = None
    run_dir: str | None = None

    @property
    def summary(self) -> str:
        if self.adopted:
            return (
                f"ADOPTED — {self.record.from_status} -> {self.record.to_status}; candidate "
                f"{self.record.candidate_bytes_sha256[:12]}… is the canonical draft, packet "
                f"{self.record.packet_sha256[:12]}… frozen beside it. Not verified, not published."
            )
        if self.record.dry_run and not self.record.problems:
            # A clean dry run is a PASS that deliberately wrote nothing.
            # Calling it "REFUSED — 0 problem(s)" (the wording before
            # 2026-09-11, backlog item 28) read as a refusal nobody could
            # explain, on a command that exits 0.
            return "DRY RUN — every check passed; nothing written"
        if self.record.dry_run:
            return f"DRY RUN — {len(self.record.problems)} problem(s) would block adoption; nothing written"
        return f"REFUSED — {len(self.record.problems)} problem(s); nothing written"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def resolve_quarantine_provenance(paths, topic_id: str) -> tuple[QuarantineProvenance | None, list[str]]:
    """The failed evaluation a quarantine resubmission supersedes.

    Requires the artifacts the quarantine path writes: the newest quarantine
    directory for the topic (with its reasons), the canonical verification
    record `knowledge/verification/<topic>.json` and its pair binding. Missing
    provenance is a refusal, not a blank: a resubmission must be able to say
    exactly what it replaces.
    """
    qdirs = sorted(paths.quarantine.glob(f"*-{topic_id}")) if paths.quarantine.is_dir() else []
    if not qdirs:
        return None, [f"no quarantine directory for {topic_id} under {paths.quarantine}"]
    qdir = qdirs[-1]
    reasons_file = qdir / "reasons.txt"
    reasons = [r for r in reasons_file.read_text().splitlines() if r.strip()] if reasons_file.is_file() else []
    ev, problems = _resolve_failed_evaluation(
        paths, topic_id,
        missing_record_detail="the quarantine has no evaluation to supersede",
    )
    if ev is None:
        return None, problems
    prov = QuarantineProvenance(
        quarantine_dir=str(qdir),
        quarantine_reasons=reasons,
        quarantining_run_id=ev.run_id,
        failed_verification_path=ev.verification_path,
        failed_verification_sha256=ev.verification_sha256,
        failed_verdict=ev.verdict,
        failed_critical=ev.critical,
        failed_major=ev.major,
        failed_minor=ev.minor,
        failed_findings=ev.findings,
        failed_binding_path=ev.binding_path,
        failed_binding_sha256=ev.binding_sha256,
        failed_candidate_bytes_sha256=ev.candidate_bytes_sha256,
        failed_candidate_identity_sha256=ev.candidate_identity_sha256,
        failed_packet_sha256=ev.packet_sha256,
    )
    return prov, problems


def _strict_policy(paths):
    """The numeric strict dose gate policy of THIS repository (paths.config)."""
    from wmed.publication.strict_gate import load_policy as _load_strict

    return _load_strict(paths.config)


def validate_for_adoption(
    topic_id: str,
    candidate_text: str,
    packet: EvidencePacket,
    *,
    store_ids: set[str],
    policy,
    contract=None,
    texts: Mapping[str, str | None] | None = None,
    source_metadata: Mapping[str, Mapping] | None = None,
    summary_required: bool = False,
    physician_statements: Sequence[str] = (),
    strict_policy=None,
) -> AdoptionValidation:
    """Every deterministic publication check, run on these bytes now.

    `physician_statements`: the topic's recorded physician statements
    (`wmed.publication.physician_statements.statements_for`)."""
    from wmed.publication.label_enumeration import audit_label_enumerations
    from wmed.publication.numeric import check_numeric_preservation
    from wmed.publication.publish import (
        build_report_meta,
        clinical_summary_problems,
        split_frontmatter,
    )
    from wmed.publication.recommendation_coverage import audit_recommendation_coverage
    from wmed.publication.recommendation_scope import audit_recommendation_scope
    from wmed.publication.references import integrity_reasons
    from wmed.publication.semantics import check_semantic_preservation
    from wmed.writing.writer import validate_draft

    v = AdoptionValidation()
    fm, body = split_frontmatter(candidate_text)
    if fm is None:
        v.frontmatter_problems.append("the candidate has no parseable frontmatter")
        return v
    if fm.get("id") != topic_id:
        v.frontmatter_problems.append(f"frontmatter id {fm.get('id')!r} is not {topic_id!r}")
    if packet.topic_id != topic_id:
        v.frontmatter_problems.append(f"packet is for topic {packet.topic_id!r}, not {topic_id!r}")
    fm_sources = list(fm.get("sources") or [])
    pkt_sources = [s.source_id for s in packet.sources]
    if sorted(fm_sources) != sorted(pkt_sources):
        missing = sorted(set(pkt_sources) - set(fm_sources))
        extra = sorted(set(fm_sources) - set(pkt_sources))
        v.frontmatter_problems.append(
            "frontmatter sources are not the packet's sources"
            + (f"; missing {missing}" if missing else "")
            + (f"; not in packet {extra}" if extra else "")
        )
    if str(fm.get("evidence_through")) != packet.evidence_through.isoformat():
        v.frontmatter_problems.append(
            f"frontmatter evidence_through {fm.get('evidence_through')!r} is not the packet's "
            f"{packet.evidence_through.isoformat()!r}"
        )

    v.draft_problems = validate_draft(body, packet)
    v.clinical_summary_problems = clinical_summary_problems(fm, packet, body, required=summary_required)
    if fm.get("clinical_summary") and not v.clinical_summary_problems:
        import hashlib

        from wmed.models.clinical import ClinicalSummary
        from wmed.publication.clinical import hybrid_regimen_advisories

        try:  # advisory bookkeeping never blocks validation
            v.advisory_inputs = {
                "topic_id": topic_id,
                "candidate_sha256": hashlib.sha256(candidate_text.encode("utf-8")).hexdigest(),
                "packet_content_sha256": hashlib.sha256(packet.model_dump_json().encode("utf-8")).hexdigest(),
            }
        except Exception as exc:  # noqa: BLE001 - say it could not be recorded
            v.advisory_inputs = {"topic_id": topic_id, "error": f"advisory identity could not be recorded: {exc}"[:200]}
        try:
            v.hybrid_regimens = hybrid_regimen_advisories(ClinicalSummary.model_validate(fm["clinical_summary"]), packet)
        except Exception as exc:  # noqa: BLE001 - an advisory never blocks; say it could not run
            v.hybrid_regimens = [f"hybrid-regimen advisory could not run: {exc}"[:200]]
        from wmed.publication.clinical import lost_field_summary_instructions

        try:
            v.lost_summary_instructions = lost_field_summary_instructions(
                ClinicalSummary.model_validate(fm["clinical_summary"]), body)
        except Exception as exc:  # noqa: BLE001 - an advisory never blocks; say it could not run
            v.lost_summary_instructions = [{"prose": f"lost-instruction advisory could not run: {exc}"[:200]}]
    v.packet_problems = validate_packet(packet, store_ids)
    v.reference_problems = integrity_reasons(body)
    num = check_numeric_preservation(packet, body)
    v.numeric_blocking = [f.describe() for f in num.blocking]
    # Numeric gate PR 2 (off unless config/numeric-strict-gate.yaml enables it).
    from wmed.publication.strict_gate import strict_gate_reasons

    v.numeric_blocking.extend(strict_gate_reasons(packet, body, policy=strict_policy, topic_id=topic_id))
    v.numeric_manual_review = len(num.manual_review)
    sem = check_semantic_preservation(packet, body)
    v.semantic_critical = [f"{f.claim_id} {f.kind}: {f.detail}" for f in sem.critical]
    v.semantic_advisories = len(sem.findings) - len(sem.critical)
    meta, _, _, problems = build_report_meta(topic_id, candidate_text, packet, store_ids, policy)
    v.report_meta = {k: bool(val) for k, val in meta.model_dump().items() if isinstance(val, bool)}
    v.report_meta_problems = [p for p in problems if not _ADVISORY_DRIFT_RE.match(p)]
    cov = audit_recommendation_coverage(packet, body, physician_statements)
    v.coverage_counts = cov.counts
    v.coverage_unbound = [f"{f.section}: {f.sentence[:120]}" for f in cov.unbound]
    v.coverage_physician_judgement = [f"{f.section}: {f.sentence[:120]}" for f in cov.physician_judgement]
    if texts is not None:
        rep = audit_label_enumerations(packet, texts, source_metadata)
        v.label_enumeration_checked = True
        v.label_enumeration_counts = rep.counts
        v.label_enumeration_partial = [f.describe() for f in rep.partial]
        scope = audit_recommendation_scope(packet, texts)
        v.recommendation_scope_checked = True
        v.recommendation_scope = scope.blocking
    if contract is not None:
        from wmed.curriculum.coverage import check_coverage

        coverage = check_coverage(contract, packet)
        v.report_meta_problems += [
            f"contracted mechanism coverage incomplete: {req.requirement_id}" for req in coverage.uncovered
        ]
    return v


def adopt_candidate(
    paths,
    topic_id: str,
    state: TopicState,
    candidate_path: Path,
    packet_path: Path,
    *,
    store_ids: set[str],
    policy,
    contract=None,
    texts: Mapping[str, str | None] | None = None,
    source_metadata: Mapping[str, Mapping] | None = None,
    run_dir: Path | None = None,
    replace_existing: bool = False,
    from_quarantine: bool = False,
    from_failed: bool = False,
    prepared_by: str | None = None,
    dry_run: bool = False,
    summary_required: bool = False,
    now: datetime | None = None,
) -> AdoptionResult:
    """Validate, then install the candidate as the canonical draft and take the
    legal `researched → drafted` edge — or one of the two guarded recovery
    edges, each requiring its own explicit flag:

      * `from_quarantine` — the legal `quarantined → drafted` edge, the twin of
        `revise --from-quarantine`.
      * `from_failed` — the legal `failed → drafted` edge, the human-decision
        twin of the reviser's revision path: a physician corrected the draft by
        hand rather than paying a model to rewrite it.

    Refuses before writing anything when a check fails; the caller persists
    `result.state`. Passing both flags is refused rather than resolved by
    precedence: they are different edges out of different states.

    Either resubmission additionally requires the superseded evaluation's
    provenance (for quarantine, the quarantine directory; for both, the
    canonical verification record and its pair binding), records it, and
    refuses a no-op: the replacement candidate or packet must differ from the
    pair the failed verification read. The failed record, its binding and the
    quarantine artifacts are never touched, and a `failed` resubmission keeps a
    copy of the draft bytes it overwrites as `<run_dir>/superseded-draft.md`.
    They are superseded for lifecycle progression only.

    Either resubmission also requires `prepared_by` (`physician` or
    `operator`), which selects the recorded basis. It is refused when absent
    rather than defaulted, and ordinary adoption refuses it.

    NEITHER recovery edge is an approval edge. Adoption still establishes only
    DRAFTED: no verification record, no pair binding, no acceptance, no
    publication authorization. Only a FRESH canonical verification of the
    corrected bytes can move them forward.

    Writes, on success: `<drafts>/<topic>.md` (exact candidate bytes),
    `<drafts>/<topic>.adoption.json`, `<run_dir>/final-evidence-packet.json`
    (exact packet bytes) and `<run_dir>/adoption.json`. Nothing else.
    """
    from wmed.ioutil import atomic_write_text
    from wmed.publication.identity import candidate_digest, packet_digest

    now = now or datetime.now(UTC)
    candidate_text = candidate_path.read_text()
    packet_text = packet_path.read_text()
    problems: list[str] = []
    try:
        packet = EvidencePacket.model_validate_json(packet_text)
    except ValueError as exc:
        packet = None
        problems.append(f"the packet does not parse: {str(exc)[:160]}")

    # Lifecycle: the legal edge this command may take, checked against the
    # state machine's own table before anything else is computed. Ordinary
    # adoption is researched -> drafted; a quarantine resubmission is the
    # explicitly flagged quarantined -> drafted recovery edge. Nothing else.
    quarantine: QuarantineProvenance | None = None
    failed: FailedVerificationProvenance | None = None
    basis = ADOPTION_BASIS
    resubmission = "quarantine" if from_quarantine else "failed" if from_failed else None
    if resubmission is None and prepared_by is not None:
        problems.append("--prepared-by applies only to --from-quarantine or --from-failed resubmissions")
    elif resubmission is not None and prepared_by not in PREPARED_BY_CHOICES:
        problems.append(
            "a resubmission must state who prepared the correction: pass --prepared-by "
            f"{' or '.join(PREPARED_BY_CHOICES)} (operator = not corrected or approved by a physician)"
            + ("" if prepared_by is None else f"; {prepared_by!r} is not one of them")
        )
    if from_quarantine and from_failed:
        # Two different recovery edges out of two different states. Which one
        # the operator means is not inferable, so nothing is inferred.
        problems.append(
            "--from-quarantine and --from-failed are different recovery edges; pass exactly one"
        )
    elif from_quarantine:
        basis = _RESUBMISSION_BASES.get(("quarantine", prepared_by), "unstated_quarantine_resubmission_refused")
        if state.status is not TopicStatus.QUARANTINED:
            problems.append(
                f"--from-quarantine given but the topic is {state.status.value}, not quarantined"
            )
        else:
            quarantine, qproblems = resolve_quarantine_provenance(paths, topic_id)
            problems.extend(qproblems)
    elif from_failed:
        basis = _RESUBMISSION_BASES.get(("failed", prepared_by), "unstated_failed_resubmission_refused")
        if state.status is not TopicStatus.FAILED:
            problems.append(
                f"--from-failed given but the topic is {state.status.value}, not failed"
            )
        else:
            failed, fproblems = resolve_failed_provenance(paths, topic_id)
            problems.extend(fproblems)
    elif state.status is TopicStatus.QUARANTINED:
        problems.append(
            "topic is quarantined; resubmitting a corrected candidate is an explicit human decision — "
            "pass --from-quarantine"
        )
    elif state.status is TopicStatus.FAILED:
        problems.append(
            "topic failed verification; resubmitting a corrected candidate is an explicit human "
            "decision — pass --from-failed"
        )
    elif state.status is not TopicStatus.RESEARCHED:
        problems.append(
            f"topic is {state.status.value}, not researched; adoption takes only the "
            "researched -> drafted edge"
        )
    if TopicStatus.DRAFTED not in LEGAL_TRANSITIONS.get(state.status, frozenset()):
        problems.append(f"{state.status.value} -> drafted is not a legal transition")
    canonical = paths.drafts / f"{topic_id}.md"
    if canonical.is_file() and not replace_existing and not from_quarantine and not from_failed:
        problems.append(
            f"a canonical draft already exists at {canonical}; pass --replace-existing to adopt over it"
        )
    # A resubmission must be a NEW candidate: the exact failed pair may not be
    # pushed back through a fresh lifecycle event. Identical for both recovery
    # edges — at least one of candidate/packet must differ.
    superseded = quarantine or failed
    if superseded is not None and packet is not None:
        cand_sha = _sha(candidate_text)
        pkt_sha = hashlib.sha256(packet_text.encode("utf-8")).hexdigest()
        if (
            superseded.failed_candidate_bytes_sha256 == cand_sha
            and superseded.failed_packet_sha256 == pkt_sha
        ):
            problems.append(
                "no-op resubmission: the replacement candidate and packet are byte-identical to the "
                f"pair the failed verification read (candidate {cand_sha[:12]}…, packet {pkt_sha[:12]}…)"
            )

    validation = AdoptionValidation()
    if packet is not None:
        validation = validate_for_adoption(
            topic_id, candidate_text, packet,
            store_ids=store_ids, policy=policy, contract=contract,
            texts=texts, source_metadata=source_metadata,
            summary_required=summary_required,
            physician_statements=statements_for(paths, topic_id),
            strict_policy=_strict_policy(paths),
        )
        problems.extend(validation.blocking)

    record = AdoptionRecord(
        topic_id=topic_id,
        adopted_at=now,
        basis=basis,
        prepared_by=prepared_by if resubmission is not None else None,
        quarantine=quarantine,
        failed=failed,
        source_candidate_path=str(candidate_path),
        candidate_bytes_sha256=_sha(candidate_text),
        candidate_identity_sha256=candidate_digest(candidate_text),
        source_packet_path=str(packet_path),
        packet_sha256=packet_digest(packet_text),
        from_status=state.status.value,
        validation=validation,
        problems=problems,
        dry_run=dry_run,
    )
    if problems or dry_run:
        return AdoptionResult(adopted=False, record=record)

    # Install. The legal edge is taken through the state machine; the caller
    # saves it. Files first, so a refused transition leaves no half-state —
    # and `advance` on a legal edge cannot refuse, which the checks above
    # already established.
    if run_dir is None:
        stamp = now.strftime("%Y-%m-%dT%H%M%S")
        run_dir = paths.runs / f"{stamp}-{topic_id}"
    run_dir.mkdir(parents=True, exist_ok=True)
    installed_packet = run_dir / "final-evidence-packet.json"
    atomic_write_text(installed_packet, packet_text)
    paths.drafts.mkdir(parents=True, exist_ok=True)
    if record.failed is not None and canonical.is_file():
        # The bytes about to be overwritten ARE the candidate the failed
        # verification read. Quarantine keeps its own copy; FAILED has no such
        # directory, so keep one here before the replacement lands.
        superseded_text = canonical.read_text()
        superseded_path = run_dir / "superseded-draft.md"
        atomic_write_text(superseded_path, superseded_text)
        record.failed.superseded_draft_path = str(superseded_path)
        record.failed.superseded_draft_sha256 = _sha(superseded_text)
    atomic_write_text(canonical, candidate_text)
    record.installed_draft_path = str(canonical)
    record.installed_packet_path = str(installed_packet)
    new_state = state.advance(TopicStatus.DRAFTED)
    record_text = record.model_dump_json(indent=2)
    atomic_write_text(run_dir / "adoption.json", record_text)
    atomic_write_text(canonical.with_name(canonical.stem + ADOPTION_SIDECAR_SUFFIX), record_text)
    return AdoptionResult(adopted=True, record=record, state=new_state, run_dir=str(run_dir))


def parse_adoption_record(path: Path) -> AdoptionRecord:
    data = json.loads(path.read_text())
    if data.get("kind") != ADOPTION_RECORD_KIND:
        raise ValueError(f"{path} is not a {ADOPTION_RECORD_KIND} record")
    return AdoptionRecord.model_validate(data)


# ---------------------------------------------------------------------------
# Unpublished VERIFIED candidate replacement (2026-09-17)
# ---------------------------------------------------------------------------


class ReplacementJournal(BaseModel):
    """Write-ahead record of one replacement. `prepared` is written after every
    check passed and every preserved copy was verified, and before any active
    file changes; `completed` after the state is saved. A `prepared` journal on
    disk means an interrupted replacement: only the SAME request may resume it."""

    kind: str = "unpublished verified replacement journal"
    topic_id: str
    status: str  # prepared | completed
    run_dir: str
    successor_candidate_bytes_sha256: str
    successor_candidate_identity_sha256: str
    successor_packet_sha256: str
    expected_candidate_identity_sha256: str
    record: AdoptionRecord


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _open_journals(paths, topic_id: str) -> list[tuple[Path, ReplacementJournal]]:
    out = []
    if paths.runs.is_dir():
        for j in sorted(paths.runs.glob(f"*-{topic_id}/{REPLACEMENT_JOURNAL}")):
            try:
                journal = ReplacementJournal.model_validate_json(j.read_text())
            except ValueError:
                out.append((j, None))
                continue
            if journal.status != "completed":
                out.append((j, journal))
    return out


def _acceptance_inventory(paths, topic_id: str) -> list[dict]:
    rows = []
    patterns = [f"*-{topic_id}/final-acceptance*.json"]
    files = [f for pat in patterns for f in (sorted(paths.runs.glob(pat)) if paths.runs.is_dir() else [])]
    published = paths.knowledge / "published" / topic_id / "final-acceptance.json"
    if published.is_file():
        files.append(published)
    for f in files:
        try:
            data = json.loads(f.read_text())
        except (OSError, ValueError):
            data = {}
        rows.append({"path": str(f), "sha256": _file_sha(f), "candidate_sha256": data.get("candidate_sha256"),
                     "recorded_at": data.get("recorded_at")})
    return rows


def _has_publication_history(paths, topic_id: str, state: TopicState) -> list[str]:
    reasons = []
    if state.last_published is not None:
        reasons.append(f"state records last_published {state.last_published}")
    if (paths.reports / f"{topic_id}.md").is_file():
        reasons.append(f"a published report exists at {paths.reports / f'{topic_id}.md'}")
    if (paths.knowledge / "published" / topic_id).is_dir():
        reasons.append(f"a publication bundle exists at {paths.knowledge / 'published' / topic_id}")
    return reasons


def replace_verified_candidate(
    paths,
    topic_id: str,
    candidate_path: Path,
    packet_path: Path,
    *,
    expected_candidate_identity: str,
    reason: str,
    prepared_by: str | None,
    load_state,
    save_state,
    store_ids: set[str],
    policy,
    contract=None,
    texts: Mapping[str, str | None] | None = None,
    source_metadata: Mapping[str, Mapping] | None = None,
    summary_required: bool = False,
    dry_run: bool = False,
    now: datetime | None = None,
    run_dir: Path | None = None,
    _fail_after: str | None = None,
) -> AdoptionResult:
    """Replace a VERIFIED candidate that was NEVER published with a validated
    successor, which starts at DRAFTED with no inherited verification or
    acceptance.

    Guards, all checked under an exclusive per-topic lock before any write:

      * `prepared_by` (physician | operator) and a non-empty `reason`;
      * the topic is VERIFIED and has no publication history (published
        replacement keeps `promote-replacement`'s rules);
      * the canonical draft's identity equals `expected_candidate_identity`
        (a stale or concurrent request is refused), and the canonical
        verification's pair binding names exactly that identity;
      * the successor differs from the predecessor (candidate or packet) and
        passes every deterministic adoption check against its packet;
      * no other replacement for the topic is half-done.

    Then, in order: byte copies of the predecessor draft, adoption sidecar,
    verification record, binding and frozen packet are written under the new run
    and re-hashed; a `prepared` journal is written; the successor packet and
    draft and the adoption records are installed; the DRAFTED state (verification
    fields cleared) is saved; the journal is marked `completed`. Canonical
    verification, bindings and every acceptance record stay where they are.

    An interrupted replacement leaves a `prepared` journal. Re-running the SAME
    request (same successor bytes, packet and expected identity) finishes it
    idempotently; any other request is refused until it is finished.
    `_fail_after` exists for tests of interruption only.
    """
    import fcntl

    from wmed.ioutil import atomic_write_text
    from wmed.models.run import VerificationRecord
    from wmed.publication.identity import candidate_digest, packet_digest, verification_digest
    from wmed.verification.binding import binding_digest, binding_path, parse_binding

    now = now or datetime.now(UTC)
    candidate_text = candidate_path.read_text()
    packet_text = packet_path.read_text()
    succ_bytes = _sha(candidate_text)
    succ_identity = candidate_digest(candidate_text)
    succ_packet = packet_digest(packet_text)
    paths.drafts.mkdir(parents=True, exist_ok=True)
    lock_path = paths.drafts / f".{topic_id}.replacement.lock"
    lock_fd = open(lock_path, "a+")  # noqa: SIM115 - held for the whole operation
    try:
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return _refused(topic_id, candidate_path, packet_path, candidate_text, packet_text, now, dry_run,
                            ["another replacement for this topic is in progress (lock held); nothing written"])
        state = load_state()
        canonical = paths.drafts / f"{topic_id}.md"
        sidecar = canonical.with_name(canonical.stem + ADOPTION_SIDECAR_SUFFIX)
        problems: list[str] = []
        journals = _open_journals(paths, topic_id)
        resume: tuple[Path, ReplacementJournal] | None = None
        for jpath, journal in journals:
            if journal is None:
                problems.append(f"an unreadable replacement journal exists at {jpath}; resolve it first")
            elif (journal.successor_candidate_bytes_sha256 == succ_bytes
                  and journal.successor_packet_sha256 == succ_packet
                  and journal.expected_candidate_identity_sha256 == expected_candidate_identity):
                resume = (jpath, journal)
            else:
                problems.append(
                    f"an interrupted replacement to a DIFFERENT successor is recorded at {jpath}; "
                    "re-run that exact request to finish it before starting another"
                )
        if problems:
            return _refused(topic_id, candidate_path, packet_path, candidate_text, packet_text, now, dry_run, problems)
        if resume is not None:
            return _finish_replacement(paths, topic_id, resume[0], resume[1], candidate_text, packet_text,
                                       state, load_state, save_state, dry_run, _fail_after)

        if prepared_by not in PREPARED_BY_CHOICES:
            problems.append(f"a replacement must state who prepared it: --prepared-by {' or '.join(PREPARED_BY_CHOICES)}")
        if not (reason or "").strip():
            problems.append("a replacement must state its reason (--reason)")
        if state.status is not TopicStatus.VERIFIED:
            problems.append(f"topic is {state.status.value}, not verified; this operation replaces only a verified, unpublished candidate")
        problems.extend(f"topic has publication history ({r}); published replacement uses promote-replacement"
                        for r in _has_publication_history(paths, topic_id, state))
        if not canonical.is_file():
            problems.append(f"no canonical draft at {canonical}")
            return _refused(topic_id, candidate_path, packet_path, candidate_text, packet_text, now, dry_run, problems)
        pred_text = canonical.read_text()
        pred_identity = candidate_digest(pred_text)
        if pred_identity != expected_candidate_identity:
            problems.append(
                f"stale request: the canonical candidate is {pred_identity[:12]}…, not the expected "
                f"{expected_candidate_identity[:12]}…; nothing written"
            )
        vfile = paths.verification / f"{topic_id}.json"
        bfile = binding_path(vfile)
        record = binding = None
        if not vfile.is_file() or not bfile.is_file():
            problems.append("the verified candidate has no canonical verification record and pair binding to preserve")
        else:
            try:
                record = VerificationRecord.model_validate_json(vfile.read_text())
                binding = parse_binding(bfile)
            except Exception as exc:  # noqa: BLE001 - unreadable provenance is a refusal
                problems.append(f"the canonical verification or binding does not parse: {str(exc)[:120]}")
        if binding is not None and binding.candidate_identity_sha256 != pred_identity:
            problems.append("the canonical verification binding does not name the canonical candidate; refusing to replace an inconsistent pair")
        if binding is not None and binding.candidate_identity_sha256 == succ_identity and binding.evidence_packet_sha256 == succ_packet:
            problems.append("no-op replacement: the successor candidate and packet are the verified pair")
        if pred_identity == succ_identity and binding is not None and binding.evidence_packet_sha256 == succ_packet:
            problems.append("no-op replacement: the successor is byte-identical to the verified candidate and packet")
        packet = None
        try:
            packet = EvidencePacket.model_validate_json(packet_text)
        except ValueError as exc:
            problems.append(f"the successor packet does not parse: {str(exc)[:160]}")
        validation = AdoptionValidation()
        if packet is not None:
            validation = validate_for_adoption(topic_id, candidate_text, packet, store_ids=store_ids, policy=policy,
                                               contract=contract, texts=texts, source_metadata=source_metadata,
                                               summary_required=summary_required,
                                               physician_statements=statements_for(paths, topic_id),
                                               strict_policy=_strict_policy(paths))
            problems.extend(validation.blocking)

        prov = VerifiedReplacementProvenance(
            reason=(reason or "").strip(), expected_candidate_identity_sha256=expected_candidate_identity,
            predecessor_candidate_bytes_sha256=_sha(pred_text), predecessor_candidate_identity_sha256=pred_identity,
            predecessor_packet_sha256=binding.evidence_packet_sha256 if binding else None,
            predecessor_verification_sha256=verification_digest(record) if record else "",
            predecessor_verdict=record.verdict.value if record else "",
            predecessor_binding_sha256=binding_digest(binding) if binding else None,
            predecessor_last_verified=state.last_verified.isoformat() if state.last_verified else None,
            predecessor_verification_basis=state.verification_basis.value if state.verification_basis else None,
            acceptance_records=_acceptance_inventory(paths, topic_id),
        )
        basis = OPERATOR_VERIFIED_REPLACEMENT_BASIS if prepared_by == PREPARED_BY_OPERATOR else VERIFIED_REPLACEMENT_BASIS
        rec = AdoptionRecord(
            topic_id=topic_id, adopted_at=now, basis=basis,
            prepared_by=prepared_by if prepared_by in PREPARED_BY_CHOICES else None,
            source_candidate_path=str(candidate_path), candidate_bytes_sha256=succ_bytes,
            candidate_identity_sha256=succ_identity, source_packet_path=str(packet_path), packet_sha256=succ_packet,
            from_status=state.status.value, validation=validation, verified_replacement=prov,
            problems=problems, dry_run=dry_run,
        )
        if problems or dry_run:
            return AdoptionResult(adopted=False, record=rec)

        # Preserve the predecessor, verified byte for byte, before anything changes.
        run_dir = run_dir or paths.runs / f"{now.strftime('%Y-%m-%dT%H%M%S')}-{topic_id}"
        keep = run_dir / "superseded-verified"
        to_keep = {"draft": canonical, "verification": vfile, "binding": bfile}
        if sidecar.is_file():
            to_keep["adoption_sidecar"] = sidecar
        if binding is not None and paths.runs.is_dir():
            for f in sorted(paths.runs.glob(f"*-{topic_id}/final-evidence-packet.json")):
                if packet_digest(f.read_text()) == binding.evidence_packet_sha256:
                    to_keep["packet"] = f
                    break
        if "packet" not in to_keep:
            return AdoptionResult(adopted=False, record=rec.model_copy(update={"problems": [
                "the frozen packet the verified binding names was not found under runs/; refusing to replace "
                "without preserving it"]}))
        keep.mkdir(parents=True, exist_ok=True)
        for name, src in to_keep.items():
            dst = keep / f"{name}-{src.name}"
            dst.write_bytes(src.read_bytes())
            if _file_sha(dst) != _file_sha(src):
                return AdoptionResult(adopted=False, record=rec.model_copy(update={"problems": [f"preserved copy of {src} did not verify"]}))
            prov.preserved[name] = {"path": str(dst), "sha256": _file_sha(dst), "source": str(src)}
        prov.replaced_at = now
        rec.installed_draft_path = str(canonical)
        rec.installed_packet_path = str(run_dir / "final-evidence-packet.json")
        journal = ReplacementJournal(
            topic_id=topic_id, status="prepared", run_dir=str(run_dir),
            successor_candidate_bytes_sha256=succ_bytes, successor_candidate_identity_sha256=succ_identity,
            successor_packet_sha256=succ_packet, expected_candidate_identity_sha256=expected_candidate_identity,
            record=rec,
        )
        jpath = run_dir / REPLACEMENT_JOURNAL
        atomic_write_text(jpath, journal.model_dump_json(indent=2))
        if _fail_after == "journal":
            raise RuntimeError("simulated interruption after the journal")
        return _finish_replacement(paths, topic_id, jpath, journal, candidate_text, packet_text,
                                   state, load_state, save_state, dry_run, _fail_after)
    finally:
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
        finally:
            lock_fd.close()


def _refused(topic_id, candidate_path, packet_path, candidate_text, packet_text, now, dry_run, problems) -> AdoptionResult:
    from wmed.publication.identity import candidate_digest, packet_digest

    rec = AdoptionRecord(
        topic_id=topic_id, adopted_at=now, basis="unpublished_verified_replacement_refused",
        source_candidate_path=str(candidate_path), candidate_bytes_sha256=_sha(candidate_text),
        candidate_identity_sha256=candidate_digest(candidate_text), source_packet_path=str(packet_path),
        packet_sha256=packet_digest(packet_text), from_status="unknown", validation=AdoptionValidation(),
        problems=problems, dry_run=dry_run,
    )
    return AdoptionResult(adopted=False, record=rec)


def _finish_replacement(paths, topic_id, jpath: Path, journal: ReplacementJournal, candidate_text: str,
                        packet_text: str, state: TopicState, load_state, save_state, dry_run: bool,
                        _fail_after: str | None) -> AdoptionResult:
    """Install from a `prepared` journal. Every step is idempotent, so a resumed
    run repeats only what an interruption left undone."""
    from wmed.ioutil import atomic_write_text

    rec = journal.record
    if dry_run:
        return AdoptionResult(adopted=False, record=rec.model_copy(update={
            "dry_run": True, "problems": [f"an interrupted replacement is recorded at {jpath}; run without --dry-run to finish it"]}))
    for name, info in (rec.verified_replacement.preserved if rec.verified_replacement else {}).items():
        p = Path(info["path"])
        if not p.is_file() or _file_sha(p) != info["sha256"]:
            return AdoptionResult(adopted=False, record=rec.model_copy(update={
                "problems": [f"preserved {name} copy is missing or changed ({p}); refusing to continue"]}))
    run_dir = Path(journal.run_dir)
    canonical = paths.drafts / f"{topic_id}.md"
    atomic_write_text(run_dir / "final-evidence-packet.json", packet_text)
    atomic_write_text(canonical, candidate_text)
    if _fail_after == "draft":
        raise RuntimeError("simulated interruption after installing the draft")
    record_text = rec.model_dump_json(indent=2)
    atomic_write_text(run_dir / "adoption.json", record_text)
    atomic_write_text(canonical.with_name(canonical.stem + ADOPTION_SIDECAR_SUFFIX), record_text)
    current = load_state()
    if current.status is TopicStatus.VERIFIED:
        new_state = current.advance_unpublished_replacement(TopicStatus.DRAFTED)
        save_state(new_state)
    elif current.status is TopicStatus.DRAFTED:
        new_state = current  # saved before an interruption
    else:
        return AdoptionResult(adopted=False, record=rec.model_copy(update={
            "problems": [f"topic moved to {current.status.value} while a replacement was pending; resolve by hand"]}))
    if _fail_after == "state":
        raise RuntimeError("simulated interruption after saving state")
    atomic_write_text(jpath, journal.model_copy(update={"status": "completed"}).model_dump_json(indent=2))
    return AdoptionResult(adopted=True, record=rec, state=new_state, run_dir=str(run_dir))


def replacement_acceptance_problems(paths, topic_id: str, draft_text: str, final_acceptance) -> list[str]:
    """A final acceptance recorded for a replaced predecessor, or before the
    replacement, can never authorize the successor's bytes — even if a later
    change made digests collide in some unforeseen way. Refusal reasons, empty
    when the canonical draft is not a replacement successor."""
    from wmed.publication.identity import candidate_digest

    sidecar = paths.drafts / f"{topic_id}{ADOPTION_SIDECAR_SUFFIX}"
    if not sidecar.is_file() or final_acceptance is None:
        return []
    try:
        record = parse_adoption_record(sidecar)
    except ValueError as exc:
        return [f"REPLACEMENT_RECORD_UNREADABLE: {str(exc)[:120]}"]
    prov = record.verified_replacement
    if prov is None or record.candidate_identity_sha256 != candidate_digest(draft_text):
        return []
    problems = []
    if final_acceptance.candidate_sha256 == prov.predecessor_candidate_identity_sha256:
        problems.append("ACCEPTANCE_FOR_REPLACED_CANDIDATE: the final acceptance approves the replaced predecessor, not these bytes")
    recorded = getattr(final_acceptance, "recorded_at", None)
    replaced = prov.replaced_at or record.adopted_at
    if recorded is not None and replaced is not None and recorded <= replaced:
        problems.append("ACCEPTANCE_PREDATES_REPLACEMENT: the final acceptance was recorded before this candidate replaced its verified predecessor")
    return problems
