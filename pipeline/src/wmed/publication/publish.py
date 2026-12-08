"""Atomic publication, quarantine routing, and run manifests (spec §22, §32,
§33, §41).

Invariants:
- Only this deterministic code path moves a report into knowledge/reports/.
- A failed publication cannot alter the previously published corpus: all
  writes are atomic, and every path touched after the report write is rolled
  back to HEAD if any later step fails.
- Quarantined artifacts are copies; quarantine never deletes evidence.
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from wmed.ioutil import atomic_write_bytes, atomic_write_text
from wmed.models.acceptance import FinalAcceptanceRecord
from wmed.models.evidence import EvidencePacket, validate_packet
from wmed.models.run import ReportMeta, VerificationRecord
from wmed.models.topic import Topic, TopicState, TopicStatus
from wmed.paths import RepoPaths
from wmed.publication import gitops
from wmed.publication.gate import PublicationBasis, PublicationDecision, can_publish

# Re-exported: identity owns the frontmatter split so the gate can compute an
# artifact digest without importing this module (which imports the gate).
from wmed.publication.identity import (
    candidate_digest,
    packet_digest,
    split_frontmatter,
    verification_digest,
)
from wmed.publication.lineage import LineageError, resolve_verification_lineage
from wmed.publication.mechanism import validate_mechanism, validate_mechanistic_claims
from wmed.publication.policy import TierAdjustment, TierPolicy, apply_tier_policy
from wmed.publication.semantics import check_semantic_preservation
from wmed.writing.writer import validate_draft


class PublishOutcome(BaseModel):
    topic_id: str
    published: bool
    report_path: str | None = None
    quarantine_path: str | None = None
    gate: PublicationDecision
    tier_adjustments: list[TierAdjustment] = Field(default_factory=list)
    git_commit: str | None = None
    rolled_back: bool = False
    #: The revision directory holding the SUPERSEDED active bundle, when this
    #: publication replaced one. None for a first publication and for a
    #: republication of the same packet.
    archived_revision: str | None = None
    #: True when that revision already held the superseded bundle byte for
    #: byte (a retried replacement), so nothing new was written there.
    archive_reused: bool = False


def clinical_summary_problems(
    fm: dict | None, packet: EvidencePacket, body: str, *, required: bool = False
) -> list[str]:
    """Every reason the frontmatter's structured clinical summary may not
    publish against this packet.

    Absence is valid by default and malformation never is. ``required=True``
    (``config/publication.yaml: clinical_summary_required``) makes absence
    blocking too, so a block that disappears between a writer retry and a
    published chapter is reported rather than tolerated (item 26)."""
    from pydantic import ValidationError

    from wmed.publication.clinical import (
        clinical_summary_from_frontmatter,
        validate_clinical_summary,
    )

    try:
        summary = clinical_summary_from_frontmatter(fm)
    except ValidationError as exc:
        return [f"clinical_summary: {e['loc']}: {e['msg']}" for e in exc.errors()[:8]]
    if summary is None:
        if required:
            return [
                (
                    "clinical_summary: required by config/publication.yaml "
                    "(clinical_summary_required) but the chapter carries no block"
                )
            ]
        return []
    sources = list((fm or {}).get("sources") or [])
    return [f"clinical_summary: {p}" for p in validate_clinical_summary(summary, packet, body, sources)]


def build_report_meta(
    topic_id: str,
    draft_text: str,
    packet: EvidencePacket,
    available_source_ids: set[str],
    policy: TierPolicy,
) -> tuple[ReportMeta, EvidencePacket, list[TierAdjustment], list[str]]:
    """Derive every ReportMeta boolean from actual deterministic checks.
    Returns (meta, policy-adjusted packet, tier adjustments, problem list)."""
    problems: list[str] = []
    fm, body = split_frontmatter(draft_text)
    schema_problems = validate_draft(body, packet)
    problems.extend(schema_problems)
    packet_problems = validate_packet(packet, available_source_ids)
    problems.extend(packet_problems)
    mechanism_problems = validate_mechanism(body) + validate_mechanistic_claims(packet)
    problems.extend(mechanism_problems)
    # Semantic preservation of actionable claims. Only CRITICAL findings
    # (connective and negation reversals) gate: those change who gets treated.
    # Modality and stratum drift is reported for the verifier and the human.
    semantics = check_semantic_preservation(packet, body)
    problems.extend(
        f"semantic drift in {f.claim_id}: {f.kind} — {f.detail}" for f in semantics.findings
    )
    clinical_problems = clinical_summary_problems(fm, packet, body)
    problems.extend(clinical_problems)
    adjusted, tier_adjustments = apply_tier_policy(packet, policy)
    meta = ReportMeta(
        topic_id=topic_id,
        schema_valid=not schema_problems,
        has_frontmatter=fm is not None,
        evidence_packet_valid=not packet_problems,
        mechanism_ok=not mechanism_problems,
        semantics_ok=not semantics.critical,
        clinical_summary_ok=not clinical_problems,
        # Over-claimed tiers were deterministically downgraded above, so the
        # adjusted packet always satisfies the policy; the flag exists to
        # block any code path that never ran this check.
        tier_policy_ok=True,
    )
    return meta, adjusted, tier_adjustments, problems


def input_snapshot_problems(
    *,
    record: VerificationRecord,
    verification_text: str | None,
    packet: EvidencePacket,
    packet_text: str | None,
    final_acceptance: FinalAcceptanceRecord | None,
    final_acceptance_text: str | None,
    pair_binding_sha256: str | None,
    verification_binding_text: str | None,
    draft_text: str | None = None,
    raw_verification_text: str | None = None,
    raw_verification_binding_text: str | None = None,
) -> list[str]:
    """Why the texts a publication would persist are not the inputs it checked.

    A caller hands this module each input twice: as the model the gate
    evaluates and as the text the provenance bundle persists, plus the digest
    of the pair binding it resolved. When the caller read them from disk at
    different moments, a file replaced in between (a concurrent session, an
    editor save) was published under a binding naming other bytes. Found
    2026-10-07 (verification-discipline brief, no substitution after checking).

    Only pairs where both sides are present are compared, so a legacy caller
    that supplies no text is refused nowhere it was not refused before.
    """
    from wmed.verification.binding import VerificationPairBinding

    problems: list[str] = []

    def changed(what: str, detail: str) -> None:
        problems.append(
            f"INPUT_CHANGED_DURING_PUBLICATION ({what}): {detail}; nothing was published. "
            "Find what modified the file, then rerun `wmed publish`."
        )

    def parsed(model, text, what):
        try:
            return model.model_validate_json(text)
        except ValueError as exc:
            changed(what, f"the text to persist no longer parses ({type(exc).__name__})")
            return None

    if verification_text is not None:
        persisted = parsed(VerificationRecord, verification_text, "verification record")
        if persisted is not None and persisted.model_dump(mode="json") != record.model_dump(mode="json"):
            changed(
                "verification record",
                f"the gate evaluated {verification_digest(record)[:12]}…, the text to persist "
                f"is {verification_digest(persisted)[:12]}…",
            )
    if packet_text is not None:
        persisted_packet = parsed(EvidencePacket, packet_text, "evidence packet")
        if persisted_packet is not None and persisted_packet.model_dump(mode="json") != packet.model_dump(mode="json"):
            changed("evidence packet", "the packet the report was built from differs from the text to persist")
    if final_acceptance is not None and final_acceptance_text is not None:
        persisted_fa = parsed(FinalAcceptanceRecord, final_acceptance_text, "final acceptance")
        if persisted_fa is not None and persisted_fa.model_dump(mode="json") != final_acceptance.model_dump(mode="json"):
            changed("final acceptance", "the acceptance the gate checked differs from the text to persist")
    # The binding sidecars persisted as provenance must describe THIS
    # publication: the record they bind and the pair it evaluated (closeout C,
    # 2026-10-07; was compared only when the persisted binding happened to be
    # the resolved one, F-7). Identities follow the existing digests: the
    # verification record is canonical (`verification_digest`), the candidate
    # canonical (`candidate_digest`), the packet its exact bytes
    # (`packet_digest`). A binding text that does not parse is left to the
    # existing provenance checks, as before.
    from wmed.publication.identity import candidate_digest

    def binding_problems(what: str, text: str | None, rec: VerificationRecord | None) -> None:
        if text is None:
            return
        try:
            b = VerificationPairBinding.model_validate_json(text)
        except ValueError:
            return
        if rec is not None and b.verification_sha256 != verification_digest(rec):
            changed(what, f"it binds verification {b.verification_sha256[:12]}…, the record to persist "
                          f"is {verification_digest(rec)[:12]}…")
        if packet_text is not None and b.evidence_packet_sha256 != packet_digest(packet_text):
            changed(what, f"it names packet {b.evidence_packet_sha256[:12]}…, the packet to persist "
                          f"hashes to {packet_digest(packet_text)[:12]}…")
        if draft_text is not None and b.candidate_identity_sha256 != candidate_digest(draft_text):
            changed(what, f"it names candidate {b.candidate_identity_sha256[:12]}…, the report is built "
                          f"from {candidate_digest(draft_text)[:12]}…")

    binding_problems("verification binding", verification_binding_text, record)
    # The binding persisted must be the one the gate checked, field for field:
    # acceptance records name it by digest, and a different binding of the same
    # record (another evaluation run or context) would make the published
    # bundle fail its own provenance audit (closeout review, 2026-10-07).
    from wmed.verification.binding import binding_digest

    if pair_binding_sha256 and verification_binding_text is not None:
        try:
            persisted_b = VerificationPairBinding.model_validate_json(verification_binding_text)
        except ValueError:
            persisted_b = None
        if persisted_b is not None and binding_digest(persisted_b) != pair_binding_sha256:
            changed("verification binding",
                    f"the gate checked binding {pair_binding_sha256[:12]}…, the binding to persist hashes to "
                    f"{binding_digest(persisted_b)[:12]}…; pass --verification-binding-file with the binding "
                    "this verification's sidecar holds")
    # An acceptance text with no acceptance object was never checked by the gate.
    if final_acceptance is None and final_acceptance_text is not None:
        changed("final acceptance", "an acceptance text was supplied without the acceptance the gate checked")
    raw_record = None
    if raw_verification_text is not None and raw_verification_binding_text is not None:
        raw_record = parsed(VerificationRecord, raw_verification_text, "raw verification record")
        if raw_record is not None:
            binding_problems("raw verification binding", raw_verification_binding_text, raw_record)
    return problems


def operator_preparation_problems(
    paths: RepoPaths,
    topic_id: str,
    draft_text: str,
    final_acceptance: FinalAcceptanceRecord | None,
) -> list[str]:
    """Refusal reasons when the canonical draft is an operator-prepared,
    physician-unapproved resubmission and no physician approved these bytes.

    Read from the drafts adoption sidecar, and only when that record describes
    exactly these bytes: a later draft written by the normal writer/reviser
    path is not this adoption's candidate. An unreadable sidecar is refused
    rather than ignored."""
    from wmed.publication.adoption import (
        ADOPTION_SIDECAR_SUFFIX,
        PREPARED_BY_OPERATOR,
        parse_adoption_record,
    )
    from wmed.publication.identity import candidate_digest

    sidecar = paths.drafts / f"{topic_id}{ADOPTION_SIDECAR_SUFFIX}"
    if not sidecar.is_file():
        return []
    try:
        record = parse_adoption_record(sidecar)
    except ValueError as exc:
        return [f"OPERATOR_PREPARATION_UNREADABLE: the adoption record {sidecar.name} does not parse ({str(exc)[:120]})"]
    digest = candidate_digest(draft_text)
    # An unpublished VERIFIED replacement: no acceptance of the predecessor, and
    # none recorded before the replacement, may authorize the successor.
    from wmed.publication.adoption import replacement_acceptance_problems

    replaced = replacement_acceptance_problems(paths, topic_id, draft_text, final_acceptance)
    if record.prepared_by != PREPARED_BY_OPERATOR or record.candidate_identity_sha256 != digest:
        return replaced
    if physician_reviewed_for(digest, final_acceptance):
        return replaced
    return replaced + [(
        f"OPERATOR_PREPARED_UNAPPROVED: this candidate ({digest[:12]}…) was prepared by an operator "
        f"and adopted as {record.basis}; it publishes only with a physician final acceptance "
        "approving exactly these bytes"
    )]


def physician_reviewed_for(digest: str, final_acceptance: FinalAcceptanceRecord | None) -> bool:
    """Has a physician approved EXACTLY the artifact with this digest?

    The single derivation of "physician reviewed". Publication writes its
    result into the frontmatter; `check_published_review_state` recomputes it
    from the durable acceptance record and refuses to let the two drift. It
    is digest-bound on both sides: the approval must name this candidate and
    the acceptance must be for this candidate. Approval of an earlier draft is
    not approval of this one.
    """
    if final_acceptance is None:
        return False
    physician = final_acceptance.physician
    return bool(
        physician
        and physician.approved
        and physician.candidate_sha256
        and physician.candidate_sha256 == digest
        and final_acceptance.candidate_sha256 == digest
    )


def publication_review_note(
    basis: PublicationBasis | None, digest: str | None, final_acceptance: FinalAcceptanceRecord | None
) -> str:
    """The one sentence the changelog and the CLI use to say how a chapter was
    published and whether a physician reviewed it.

    Three truthful states, none hardcoded:
      adjudicated       the verifier's verdict was not publishable; a physician-
                        approved final acceptance bound to these bytes authorized it
      verifier-direct + a clean verifier pass, AND a physician approved exactly
      physician         these bytes in a bound final acceptance (a replacement of a
                        published chapter takes this form)
      verifier-direct   a clean verifier pass with no physician approval on record
    It used to say "human review pending" for every verifier-direct publication,
    which was false of the second case and contradicted the frontmatter.
    """
    if basis is PublicationBasis.ADJUDICATED_FINAL_ACCEPTANCE:
        return (
            "verifier verdict not publishable; authorized by physician-approved "
            "final acceptance bound to this exact candidate"
        )
    if digest and physician_reviewed_for(digest, final_acceptance):
        return (
            "automated verification passed; physician reviewed (final acceptance "
            "bound to this exact candidate)"
        )
    return "automated verification passed, human review pending"


def finalize_frontmatter(
    draft_text: str,
    record: VerificationRecord,
    published_on: str,
    *,
    final_acceptance: FinalAcceptanceRecord | None = None,
    basis: PublicationBasis | None = None,
    raw_record: VerificationRecord | None = None,
) -> str:
    """Rewrite the code-generated frontmatter for publication.

    Two things the published file must never do, both of which it used to.

    It must not claim a verdict the verifier did not give: `verdict` is
    whatever the record says, PASS or not, and an acceptance that superseded a
    non-publishable verdict for AUTHORIZATION is recorded beside it rather than
    laundered into it.

    And it must not report a human review that did not happen — nor deny one
    that did. `human_reviewed` used to be hardcoded false, which was wrong in
    the only case that mattered. It is now DERIVED, and derived here rather
    than trusted from the draft: this function re-checks the digest itself, so
    a physician approval of some earlier draft cannot follow an edited one into
    publication.
    """
    fm, body = split_frontmatter(draft_text)
    if fm is None:
        raise ValueError("draft has no frontmatter; refusing to publish")
    digest = candidate_digest(draft_text)
    human_reviewed = physician_reviewed_for(digest, final_acceptance)
    fm["status"] = "published"
    fm["last_updated"] = published_on
    fm["published"] = published_on
    # Two DIFFERENT objects, and the page must be able to tell them apart. The
    # `verdict` key keeps its meaning — the PUBLICATION-BOUND verification, the
    # record whose digest authorized publication. `raw_*` is the originating
    # adversarial verifier call. For a chapter published straight off the
    # verifier they are the same record and the digests say so; for one that
    # went through routing they differ, and calling the routed verdict "the
    # verifier's verdict" is the ambiguity this closes.
    raw = raw_record if raw_record is not None else record
    fm["verification"] = {
        "automated": True,
        "verdict": record.verdict.value,
        "sha256": verification_digest(record),
        "raw_verdict": raw.verdict.value,
        "raw_sha256": verification_digest(raw),
        "verified_on": published_on,
        "human_reviewed": human_reviewed,
    }
    # The acceptance block exists only when publication rested on one. Absent,
    # the file looks exactly as it did before Stage 5.
    if basis is PublicationBasis.ADJUDICATED_FINAL_ACCEPTANCE and final_acceptance is not None:
        fm["acceptance"] = {
            "status": "accepted",
            "physician_reviewed": human_reviewed,
            "publication_basis": basis.value,
            "candidate_sha256": digest,
        }
    else:
        fm.pop("acceptance", None)
    return "---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True) + "---\n\n" + body


def quarantine_artifacts(
    paths: RepoPaths, topic_id: str, reasons: list[str], now: datetime | None = None
) -> Path:
    """Copy the failed draft + verification record into a timestamped
    quarantine directory. Copies only — evidence and drafts stay in place."""
    stamp = (now or datetime.now(UTC)).strftime("%Y-%m-%dT%H%M%S")
    qdir = paths.quarantine / f"{stamp}-{topic_id}"
    qdir.mkdir(parents=True, exist_ok=True)
    draft = paths.drafts / f"{topic_id}.md"
    if draft.is_file():
        shutil.copy2(draft, qdir / "draft.md")
    verification = paths.verification / f"{topic_id}.json"
    if verification.is_file():
        shutil.copy2(verification, qdir / "verification.json")
    atomic_write_text(qdir / "reasons.txt", "\n".join(reasons) + "\n")
    return qdir


#: The publication-bound provenance bundle. A published chapter names digests —
#: of the candidate, of the evidence packet, of the verification record it was
#: authorized against — and those names are worth nothing if the objects they
#: name live only in `runs/`, which is gitignored. Following the quarantine
#: precedent: the publisher copies the artifacts it depended on into
#: `knowledge/`, byte for byte, so a clean clone of the release commit can
#: recompute every identity the release asserts.
#:
#: `knowledge/verification/<topic>.json` is deliberately NOT reused. That path
#: already means "the latest CANONICAL verification for this topic", written by
#: `wmed verify`; the record a publication is bound to may be a verification of
#: a different draft entirely. Conflating the two is what produced the defect
#: this bundle exists to close.
PROVENANCE_VERIFICATION = "verification.json"
#: The ORIGINATING adversarial verifier call, when the publication was bound to
#: something else. Written only when the two differ: a chapter published
#: straight off its verifier would otherwise carry the same bytes twice, and the
#: frontmatter digests already say when raw and bound are one record.
PROVENANCE_RAW_VERIFICATION = "raw-verification.json"
#: The evaluated-pair binding for the publication-bound record, and for the raw
#: one when they differ. A published chapter names a verification by digest;
#: without the binding a clean clone cannot say WHICH candidate and packet that
#: verification read, which is the whole point of keeping the bundle.
PROVENANCE_VERIFICATION_BINDING = "verification-binding.json"
PROVENANCE_RAW_VERIFICATION_BINDING = "raw-verification-binding.json"
PROVENANCE_PACKET = "evidence-packet.json"
PROVENANCE_ACCEPTANCE = "final-acceptance.json"


def provenance_dir(paths: RepoPaths, topic_id: str) -> Path:
    return paths.knowledge / "published" / topic_id


def same_verification(a: str | None, b: str | None) -> bool:
    """Do these two texts carry the SAME verification record?

    By DIGEST, not by bytes. `verification_digest` canonicalises — issue ids
    assigned, model form re-emitted — so two files differing only in indentation
    or key order are one object, and the validator below already compares them
    that way. Comparing bytes here wrote a "raw" copy of the bound record that
    `bundle_problems` then rejected as a bundle that keeps one object twice.
    """
    if a is None or b is None:
        return a is b
    if a == b:
        return True
    from wmed.models.run import VerificationRecord

    try:
        return verification_digest(
            VerificationRecord.model_validate_json(a)
        ) == verification_digest(VerificationRecord.model_validate_json(b))
    except Exception:  # noqa: BLE001
        return False


def persist_publication_provenance(
    paths: RepoPaths,
    topic_id: str,
    *,
    verification_text: str | None,
    packet_text: str | None,
    final_acceptance_text: str | None,
    raw_verification_text: str | None = None,
    verification_binding_text: str | None = None,
    raw_verification_binding_text: str | None = None,
) -> list[Path]:
    """Copy the publication-bound artifacts into durable repository storage.

    BYTE copies, never re-serializations: `packet_digest` hashes raw bytes, so
    a re-emitted packet is a different object however equal its meaning.
    """
    out: list[Path] = []
    written = {
        PROVENANCE_VERIFICATION: verification_text,
        PROVENANCE_PACKET: packet_text,
        PROVENANCE_ACCEPTANCE: final_acceptance_text,
    }
    if verification_binding_text is not None:
        written[PROVENANCE_VERIFICATION_BINDING] = verification_binding_text
    if raw_verification_text is not None and not same_verification(
        raw_verification_text, verification_text
    ):
        written[PROVENANCE_RAW_VERIFICATION] = raw_verification_text
        if raw_verification_binding_text is not None:
            written[PROVENANCE_RAW_VERIFICATION_BINDING] = raw_verification_binding_text
    d = provenance_dir(paths, topic_id)
    d.mkdir(parents=True, exist_ok=True)
    for name, text in written.items():
        if text is None:
            continue
        atomic_write_text(d / name, text)
        out.append(d / name)
    return out


# ---------------------------------------------------------------------------
# PUBLICATION HISTORY
#
# INVARIANT
#     Before a replacement publication supersedes the active durable bundle,
#     the exact superseded bundle is preserved in tracked revision history — and
#     a clean clone of any release can load both the current provenance and
#     every bundle a supported replacement ever superseded.
#
# `persist_publication_provenance` writes the active bundle to FIXED paths and
# used to be the whole story: a replacement overwrote the previous packet,
# acceptance and verification in place, and the only copy of what had backed
# the published chapter was a git commit. Git history is audit history; it is
# not application provenance, and `check_published_provenance` deliberately
# reads nothing from it.
#
# The archive is keyed by the superseded PACKET's digest, in the same
# `revisions/<12-hex-prefix>/` namespace the reconciliation flow already uses,
# and it is byte-preserving: the files are copied, never re-emitted, so every
# digest the historical publication asserted still recomputes from the copy. A
# small manifest — new metadata, not a re-serialization of anything historical —
# records the full digests so the 12-character directory name is a locator and
# never the identity.
# ---------------------------------------------------------------------------

PROVENANCE_REVISIONS = "revisions"
#: Written by the archiver into a revision directory that holds a SUPERSEDED
#: publication bundle. Its presence is what distinguishes archived history from
#: a working revision (a reconciled packet awaiting replacement), and its
#: full digests are what make the directory name safe to be a prefix.
PROVENANCE_REVISION_MANIFEST = "publication-revision.json"
REVISION_PREFIX_LEN = 12
#: Every file the publisher owns in an active bundle, in archive order.
PROVENANCE_BUNDLE_FILES = (
    PROVENANCE_PACKET,
    PROVENANCE_ACCEPTANCE,
    PROVENANCE_VERIFICATION,
    PROVENANCE_RAW_VERIFICATION,
    PROVENANCE_VERIFICATION_BINDING,
    PROVENANCE_RAW_VERIFICATION_BINDING,
)


class PublicationHistoryError(Exception):
    """The superseded bundle could not be preserved. Raised BEFORE anything
    active is touched, so the publication is refused and the corpus is exactly
    as it was.

    `kind` is one of: "conflict" (the revision directory already holds
    different bytes under a bundle filename — history is never overwritten),
    "invalid_active" (the active bundle does not reproduce its own identities,
    so there is nothing coherent to preserve), "unverifiable" (the archive was
    written and did not read back identical; it has been removed).
    """

    def __init__(self, kind: str, detail: str):
        super().__init__(f"{kind}: {detail}")
        self.kind = kind
        self.detail = detail


class ArchivePlan(BaseModel):
    """What archiving the active bundle WOULD do. Read-only; nothing here
    touches the filesystem, so a dry run can show it."""

    #: False when there is nothing to archive: no active bundle, or the
    #: superseding packet IS the active packet.
    needed: bool
    reason: str = ""
    packet_sha256: str | None = None
    path: str | None = None
    #: Files the active bundle holds, i.e. what history must preserve.
    files: list[str] = Field(default_factory=list)
    #: Of those, the ones the revision directory already holds byte-identically.
    already_archived: list[str] = Field(default_factory=list)
    #: Of those, the ones that would be written.
    to_write: list[str] = Field(default_factory=list)
    #: Bundle filenames the revision directory holds with DIFFERENT bytes.
    conflicts: list[str] = Field(default_factory=list)
    #: Why the active bundle is not internally coherent, if it is not.
    active_problems: list[str] = Field(default_factory=list)


class ArchiveOutcome(BaseModel):
    archived: bool
    path: str | None = None
    packet_sha256: str | None = None
    #: True when every file was already there, byte for byte.
    reused: bool = False
    written: list[str] = Field(default_factory=list)
    reason: str = ""


def revision_dir(paths: RepoPaths, topic_id: str, packet_sha256: str) -> Path:
    return provenance_dir(paths, topic_id) / PROVENANCE_REVISIONS / packet_sha256[:REVISION_PREFIX_LEN]


def _read_bundle(d: Path) -> dict[str, bytes]:
    """The bundle files a directory holds, by name, byte for byte."""
    return {name: (d / name).read_bytes() for name in PROVENANCE_BUNDLE_FILES if (d / name).is_file()}


def bundle_problems(
    d: Path,
    *,
    topic_id: str,
    report_text: str | None = None,
    manifest: dict | None = None,
) -> list[str]:
    """Is a provenance bundle internally coherent?

    One implementation for the ACTIVE bundle (before it is archived), for a
    freshly written archive (read back before the active bundle may change),
    and for every revision directory a clean clone holds. Each identity the
    bundle asserts is recomputed from the bytes in the directory; nothing is
    taken from a name.
    """
    problems: list[str] = []
    files = _read_bundle(d)
    packet = files.get(PROVENANCE_PACKET)
    if packet is None:
        return [f"{d}: no evidence packet"]
    pdigest = packet_digest(packet)

    acc = None
    if PROVENANCE_ACCEPTANCE in files:
        try:
            acc = FinalAcceptanceRecord.model_validate_json(files[PROVENANCE_ACCEPTANCE])
        except Exception as exc:  # noqa: BLE001 - a record that will not parse is reported, not raised
            problems.append(f"{d}: final acceptance does not parse ({type(exc).__name__})")
        else:
            if acc.topic_id != topic_id:
                problems.append(f"{d}: final acceptance is for topic {acc.topic_id!r}, not {topic_id!r}")
            if acc.evidence_packet_sha256 and acc.evidence_packet_sha256 != pdigest:
                problems.append(
                    f"{d}: acceptance names packet {acc.evidence_packet_sha256[:12]}…, the packet "
                    f"beside it hashes to {pdigest[:12]}…"
                )
            if report_text is not None and acc.candidate_sha256:
                got = candidate_digest(report_text)
                if got != acc.candidate_sha256:
                    problems.append(
                        f"{d}: acceptance names candidate {acc.candidate_sha256[:12]}…, the "
                        f"published report hashes to {got[:12]}…"
                    )

    vdigest = None
    if PROVENANCE_VERIFICATION in files:
        try:
            vdigest = verification_digest(
                VerificationRecord.model_validate_json(files[PROVENANCE_VERIFICATION])
            )
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{d}: verification record does not parse ({type(exc).__name__})")
        else:
            if acc is not None and acc.verification_sha256 and acc.verification_sha256 != vdigest:
                problems.append(
                    f"{d}: acceptance names verification {acc.verification_sha256[:12]}…, the "
                    f"record beside it hashes to {vdigest[:12]}…"
                )

    rdigest = None
    if PROVENANCE_RAW_VERIFICATION in files:
        try:
            rdigest = verification_digest(
                VerificationRecord.model_validate_json(files[PROVENANCE_RAW_VERIFICATION])
            )
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{d}: raw verification record does not parse ({type(exc).__name__})")
        else:
            if vdigest is not None and rdigest == vdigest:
                problems.append(
                    f"{d}: raw-verification.json is the bound record; the convention keeps "
                    "one copy when raw and bound are the same object"
                )

    if manifest is not None:
        expected_files = list(manifest.get("files") or [])
        for name in expected_files:
            if name not in PROVENANCE_BUNDLE_FILES:
                problems.append(f"{d}: manifest lists {name!r}, which is not a bundle file")
            elif name not in files:
                problems.append(f"{d}: manifest lists {name}, which is missing")
        if manifest.get("topic_id") != topic_id:
            problems.append(f"{d}: manifest is for topic {manifest.get('topic_id')!r}, not {topic_id!r}")
        if manifest.get("packet_sha256") != pdigest:
            problems.append(
                f"{d}: manifest names packet {str(manifest.get('packet_sha256'))[:12]}…, the "
                f"packet hashes to {pdigest[:12]}…"
            )
        want_v = manifest.get("verification_sha256")
        if want_v is not None and want_v != vdigest:
            problems.append(
                f"{d}: manifest names verification {str(want_v)[:12]}…, the record "
                + ("is missing" if vdigest is None else f"hashes to {vdigest[:12]}…")
            )
        want_r = manifest.get("raw_verification_sha256")
        if want_r is None and rdigest is not None:
            problems.append(f"{d}: manifest records no raw verifier, but raw-verification.json exists")
        if want_r is not None and want_r != rdigest:
            problems.append(
                f"{d}: manifest names raw verification {str(want_r)[:12]}…, the record "
                + ("is missing" if rdigest is None else f"hashes to {rdigest[:12]}…")
            )
        # An archived acceptance must still name the archived binding: history
        # that cannot say which evaluation backed it is not history.
        if PROVENANCE_VERIFICATION_BINDING in files and acc is not None:
            from wmed.verification.binding import BindingError, binding_digest
            from wmed.verification.binding import parse_binding as _pb

            tmp = d / PROVENANCE_VERIFICATION_BINDING
            try:
                archived_b = _pb(tmp)
            except BindingError as exc:
                problems.append(f"{d}: archived verification binding does not parse ({exc.kind})")
            else:
                named = acc.verification_pair_binding_sha256
                if named and named != binding_digest(archived_b):
                    problems.append(
                        f"{d}: the archived acceptance names binding {named[:12]}…, the archived "
                        f"binding hashes to {binding_digest(archived_b)[:12]}…"
                    )
        want_c = manifest.get("candidate_sha256")
        if want_c and acc is not None and acc.candidate_sha256 and acc.candidate_sha256 != want_c:
            problems.append(
                f"{d}: manifest names candidate {want_c[:12]}…, the acceptance names "
                f"{acc.candidate_sha256[:12]}…"
            )
    return problems


def _manifest_for(
    topic_id: str,
    active: dict[str, bytes],
    *,
    report_text: str | None,
    superseding_packet_sha256: str,
    now: datetime,
) -> dict:
    acc = (
        FinalAcceptanceRecord.model_validate_json(active[PROVENANCE_ACCEPTANCE])
        if PROVENANCE_ACCEPTANCE in active
        else None
    )
    candidate = candidate_digest(report_text) if report_text is not None else (
        acc.candidate_sha256 if acc is not None else None
    )
    vdigest = (
        verification_digest(VerificationRecord.model_validate_json(active[PROVENANCE_VERIFICATION]))
        if PROVENANCE_VERIFICATION in active
        else None
    )
    rdigest = (
        verification_digest(VerificationRecord.model_validate_json(active[PROVENANCE_RAW_VERIFICATION]))
        if PROVENANCE_RAW_VERIFICATION in active
        else None
    )
    return {
        "record": "superseded publication provenance bundle",
        "topic_id": topic_id,
        "packet_sha256": packet_digest(active[PROVENANCE_PACKET]),
        "candidate_sha256": candidate,
        "verification_sha256": vdigest,
        "raw_verification_sha256": rdigest,
        "files": [name for name in PROVENANCE_BUNDLE_FILES if name in active],
        "superseded_at": now.isoformat(),
        "superseded_by_packet_sha256": superseding_packet_sha256,
    }


#: Manifest fields that identify the archived bundle. Two manifests describing
#: the same bundle agree on these; `superseded_at` may differ between a run
#: and its retry and is deliberately not compared.
_MANIFEST_IDENTITY = (
    "topic_id", "packet_sha256", "candidate_sha256", "verification_sha256",
    "raw_verification_sha256", "files",
)


def plan_archive(
    paths: RepoPaths, topic_id: str, *, superseding_packet_sha256: str
) -> ArchivePlan:
    """What `archive_active_provenance` would do. Reads only."""
    d = provenance_dir(paths, topic_id)
    active = _read_bundle(d)
    if PROVENANCE_PACKET not in active:
        return ArchivePlan(needed=False, reason="no active durable evidence packet; a first publication has no history")
    pdigest = packet_digest(active[PROVENANCE_PACKET])
    if pdigest == superseding_packet_sha256:
        return ArchivePlan(
            needed=False, packet_sha256=pdigest,
            reason="the superseding packet is the active packet; a republication creates no history",
        )
    report = paths.reports / f"{topic_id}.md"
    report_text = report.read_text() if report.is_file() else None
    problems = bundle_problems(d, topic_id=topic_id, report_text=report_text)
    target = revision_dir(paths, topic_id, pdigest)
    existing = _read_bundle(target) if target.is_dir() else {}
    already = [n for n, b in active.items() if existing.get(n) == b]
    conflicts = [n for n, b in active.items() if n in existing and existing[n] != b]
    mpath = target / PROVENANCE_REVISION_MANIFEST
    manifest_conflict = False
    if mpath.is_file():
        try:
            found = json.loads(mpath.read_text())
        except ValueError:
            found, manifest_conflict = None, True
        if found is not None:
            want = _manifest_for(
                topic_id, active, report_text=report_text,
                superseding_packet_sha256=superseding_packet_sha256, now=datetime.now(UTC),
            )
            manifest_conflict = any(found.get(k) != want.get(k) for k in _MANIFEST_IDENTITY)
    if manifest_conflict:
        conflicts.append(PROVENANCE_REVISION_MANIFEST)
    to_write = [n for n in active if n not in already and n not in conflicts]
    if not mpath.is_file():
        to_write.append(PROVENANCE_REVISION_MANIFEST)
    return ArchivePlan(
        needed=True, packet_sha256=pdigest, path=str(target), files=list(active),
        already_archived=already, to_write=to_write, conflicts=conflicts,
        active_problems=problems,
    )


def archive_active_provenance(
    paths: RepoPaths,
    topic_id: str,
    *,
    superseding_packet_sha256: str,
    now: datetime | None = None,
) -> ArchiveOutcome:
    """Preserve the active bundle in revision history, or refuse.

    Order, and it matters: validate the active bundle → write what the revision
    directory lacks → read the whole revision back and validate it → only then
    return, so the caller may overwrite. A revision directory that already
    holds the bundle byte for byte is reused (a retry writes nothing); one that
    holds DIFFERENT bytes under a bundle filename is a conflict and blocks —
    history is never overwritten, and no `-2` directory is invented to hide the
    collision. Anything this call wrote is removed again if the read-back
    fails, so a failed archive leaves no half-written history behind.
    """
    now = now or datetime.now(UTC)
    plan = plan_archive(paths, topic_id, superseding_packet_sha256=superseding_packet_sha256)
    if not plan.needed:
        return ArchiveOutcome(archived=False, packet_sha256=plan.packet_sha256, reason=plan.reason)
    if plan.active_problems:
        raise PublicationHistoryError(
            "invalid_active",
            "the active publication bundle does not reproduce its own identities, so it "
            "cannot be preserved as history: " + "; ".join(plan.active_problems[:3]),
        )
    if plan.conflicts:
        raise PublicationHistoryError(
            "conflict",
            f"{plan.path} already holds different bytes for "
            + ", ".join(plan.conflicts)
            + "; publication history is never overwritten",
        )
    d = provenance_dir(paths, topic_id)
    active = _read_bundle(d)
    target = Path(plan.path)
    report = paths.reports / f"{topic_id}.md"
    report_text = report.read_text() if report.is_file() else None
    written: list[Path] = []
    try:
        for name in plan.to_write:
            if name == PROVENANCE_REVISION_MANIFEST:
                continue
            atomic_write_bytes(target / name, active[name])
            written.append(target / name)
        mpath = target / PROVENANCE_REVISION_MANIFEST
        if PROVENANCE_REVISION_MANIFEST in plan.to_write:
            manifest = _manifest_for(
                topic_id, active, report_text=report_text,
                superseding_packet_sha256=superseding_packet_sha256, now=now,
            )
            atomic_write_text(mpath, json.dumps(manifest, indent=2) + "\n")
            written.append(mpath)
        # Read back. The archive is trusted only after the bytes on disk, not
        # the bytes in memory, reproduce every identity.
        stored = _read_bundle(target)
        mismatched = [n for n, b in active.items() if stored.get(n) != b]
        problems = bundle_problems(
            target, topic_id=topic_id, manifest=json.loads(mpath.read_text())
        )
        if mismatched or problems:
            raise PublicationHistoryError(
                "unverifiable",
                "the archived bundle did not read back as written: "
                + "; ".join([*(f"{n} differs" for n in mismatched), *problems][:3]),
            )
    except BaseException:
        for p in written:
            p.unlink(missing_ok=True)
        if target.is_dir() and not any(target.iterdir()):
            target.rmdir()
        raise
    return ArchiveOutcome(
        archived=True, path=str(target), packet_sha256=plan.packet_sha256,
        reused=not written, written=[p.name for p in written],
    )


def revision_problems(paths: RepoPaths, topic_id: str) -> list[str]:
    """Every revision directory a topic holds must be internally coherent.

    A directory carrying the archive manifest is a SUPERSEDED publication
    bundle and must reproduce every identity the manifest names. One without
    it is a working revision — a reconciled packet awaiting replacement — and
    only what it holds is checked. A topic with no revisions has no history to
    check, which is the normal state of a chapter published once.
    """
    root = provenance_dir(paths, topic_id) / PROVENANCE_REVISIONS
    if not root.is_dir():
        return []
    problems: list[str] = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        packet = d / PROVENANCE_PACKET
        if not packet.is_file():
            problems.append(f"revision {d.name}: no evidence packet")
            continue
        pdigest = packet_digest(packet.read_bytes())
        if d.name != pdigest[:REVISION_PREFIX_LEN]:
            problems.append(
                f"revision {d.name}: directory is named for a different packet; the packet "
                f"it holds hashes to {pdigest[:12]}…"
            )
        manifest = None
        mpath = d / PROVENANCE_REVISION_MANIFEST
        if mpath.is_file():
            try:
                manifest = json.loads(mpath.read_text())
            except ValueError:
                problems.append(f"revision {d.name}: archive manifest does not parse")
                continue
            for required in (PROVENANCE_ACCEPTANCE, PROVENANCE_VERIFICATION):
                if required in (manifest.get("files") or []) and not (d / required).is_file():
                    problems.append(f"revision {d.name}: archived bundle is missing {required}")
        problems.extend(bundle_problems(d, topic_id=topic_id, manifest=manifest))
    return problems


def check_published_review_state(
    paths: RepoPaths, topic_id: str, state: TopicState | None
) -> list[str]:
    """Does what the published chapter SAYS about itself agree with the durable
    record and with the lifecycle state? Returns the disagreements.

    Three artifacts describe one publication and each is authoritative for a
    different thing:

      final-acceptance.json   WHO approved WHICH bytes (digest-bound)   → review
      report frontmatter      what the site shows, derived at publication
      topics-state.yaml       lifecycle: status, dates, next review

    The frontmatter's `human_reviewed` and `acceptance.physician_reviewed` are
    derivations of the first; the state's `status` / `last_published` /
    `evidence_through` must describe the same publication as the frontmatter.
    Anything here that disagrees is a defect in the pipeline, never something
    to reconcile by editing a value.
    """
    problems: list[str] = []
    report = paths.reports / f"{topic_id}.md"
    if not report.is_file():
        return [f"no published report at {report}"]
    text = report.read_text()
    fm, _ = split_frontmatter(text)
    if fm is None:
        return [f"{topic_id}: published report has no frontmatter"]
    verification = fm.get("verification") or {}
    claimed = verification.get("human_reviewed")
    if not isinstance(claimed, bool):
        problems.append(f"{topic_id}: frontmatter verification.human_reviewed is not a boolean")
        claimed = None

    acc_path = provenance_dir(paths, topic_id) / PROVENANCE_ACCEPTANCE
    acceptance = (
        FinalAcceptanceRecord.model_validate_json(acc_path.read_text())
        if acc_path.is_file()
        else None
    )
    derived = physician_reviewed_for(candidate_digest(text), acceptance)
    if claimed is not None and claimed != derived:
        problems.append(
            f"{topic_id}: frontmatter says human_reviewed={claimed} but the durable acceptance "
            f"{'has no' if not derived else 'has a'} physician approval bound to these bytes"
            + ("" if acceptance is not None else f" (no acceptance record at {acc_path})")
        )
    acc_block = fm.get("acceptance")
    if isinstance(acc_block, dict) and "physician_reviewed" in acc_block:
        if acc_block.get("physician_reviewed") != derived:
            problems.append(
                f"{topic_id}: frontmatter acceptance.physician_reviewed="
                f"{acc_block.get('physician_reviewed')} disagrees with the durable approval ({derived})"
            )
        if claimed is not None and acc_block.get("physician_reviewed") != claimed:
            problems.append(
                f"{topic_id}: frontmatter states two different physician-review values"
            )

    # Lifecycle state must describe this same publication.
    if state is None:
        problems.append(f"{topic_id}: published report has no lifecycle state")
        return problems
    if state.status is not TopicStatus.PUBLISHED:
        problems.append(
            f"{topic_id}: report is published but state is {state.status.value}"
        )
    published_on = str(fm.get("published") or "")
    if state.last_published is None or state.last_published.isoformat() != published_on:
        problems.append(
            f"{topic_id}: state.last_published={state.last_published} but frontmatter "
            f"published={published_on!r}"
        )
    evidence_through = str(fm.get("evidence_through") or "")
    if state.evidence_through is None or state.evidence_through.isoformat() != evidence_through:
        problems.append(
            f"{topic_id}: state.evidence_through={state.evidence_through} but frontmatter "
            f"evidence_through={evidence_through!r}"
        )
    return problems


def check_published_clinical_summary(paths: RepoPaths, topic_id: str, *, required: bool = False) -> list[str]:
    """Does the published chapter's structured summary still validate against
    the DURABLE packet it was published with? Empty when the chapter carries
    no block."""
    report = paths.reports / f"{topic_id}.md"
    if not report.is_file():
        return [f"no published report at {report}"]
    text = report.read_text()
    fm, body = split_frontmatter(text)
    if not fm or fm.get("clinical_summary") is None:
        if required:
            return [
                f"{topic_id}: required clinical summary is missing from the published chapter"
            ]
        return []
    packet_path = provenance_dir(paths, topic_id) / PROVENANCE_PACKET
    if not packet_path.is_file():
        return [f"{topic_id}: carries a clinical summary but no durable packet at {packet_path}"]
    packet = EvidencePacket.model_validate_json(packet_path.read_text())
    return [f"{topic_id}: {p}" for p in clinical_summary_problems(fm, packet, body)]


def check_published_provenance(paths: RepoPaths, topic_id: str) -> list[str]:
    """Can every identity this publication asserts be recomputed from the
    repository alone? Returns the reasons it cannot.

    Deliberately reads only durable paths. A `runs/` artifact that happens to
    exist on the machine running this proves nothing about a clean clone.
    """
    problems: list[str] = []
    d = provenance_dir(paths, topic_id)
    report = paths.reports / f"{topic_id}.md"
    if not report.is_file():
        return [f"no published report at {report}"]

    acc_path = d / PROVENANCE_ACCEPTANCE
    if not acc_path.is_file():
        return [
            (
                f"no durable final acceptance at {acc_path}; the digests this publication "
                "asserts cannot be recovered from the repository"
            )
        ]
    acc = FinalAcceptanceRecord.model_validate_json(acc_path.read_text())

    digest = candidate_digest(report.read_text())
    if acc.candidate_sha256 != digest:
        problems.append(
            f"candidate identity unreproducible: acceptance names {acc.candidate_sha256[:12]}…, "
            f"the published report hashes to {digest[:12]}…"
        )

    bound_claim = ((split_frontmatter(report.read_text())[0] or {}).get("verification") or {}).get(
        "sha256"
    )
    vpath = d / PROVENANCE_VERIFICATION
    if not vpath.is_file():
        problems.append(f"no durable verification record at {vpath}")
    else:
        got = verification_digest(VerificationRecord.model_validate_json(vpath.read_text()))
        if bound_claim and got != bound_claim:
            problems.append(
                f"publication-bound identity unreproducible: the report names "
                f"{bound_claim[:12]}…, the durable record hashes to {got[:12]}…"
            )
        if acc.verification_sha256 and got != acc.verification_sha256:
            problems.append(
                f"verification identity unreproducible: acceptance names "
                f"{acc.verification_sha256[:12]}…, the durable record hashes to {got[:12]}…"
            )

    # LINEAGE. The published page shows a raw-verifier verdict; it has to
    # resolve to a durable record. When raw and bound are the same object the
    # frontmatter digests say so and one file serves both.
    fm, _ = split_frontmatter(report.read_text())
    v = (fm or {}).get("verification") or {}
    raw_sha, bound_sha = v.get("raw_sha256"), v.get("sha256")
    rawpath = d / PROVENANCE_RAW_VERIFICATION
    if raw_sha and bound_sha:
        if raw_sha == bound_sha:
            if rawpath.is_file():
                problems.append(
                    f"{rawpath} exists although the report says the raw verifier IS the "
                    "publication-bound record; one of the two is wrong"
                )
        elif not rawpath.is_file():
            problems.append(
                f"the report shows a raw verifier verdict {v.get('raw_verdict')!r} distinct "
                f"from the publication-bound one, and there is no durable record at {rawpath}"
            )
        else:
            got = verification_digest(
                VerificationRecord.model_validate_json(rawpath.read_text())
            )
            if got != raw_sha:
                problems.append(
                    f"raw-verifier identity unreproducible: the report names {raw_sha[:12]}…, "
                    f"the durable record hashes to {got[:12]}…"
                )
    elif rawpath.is_file():
        problems.append(
            f"{rawpath} exists but the report records no raw-verifier identity to check it "
            "against"
        )

    ppath = d / PROVENANCE_PACKET
    if not ppath.is_file():
        problems.append(f"no durable evidence packet at {ppath}")
    elif acc.evidence_packet_sha256:
        got = packet_digest(ppath.read_bytes())
        if got != acc.evidence_packet_sha256:
            problems.append(
                f"evidence-packet identity unreproducible: acceptance names "
                f"{acc.evidence_packet_sha256[:12]}…, the durable packet hashes to {got[:12]}…"
            )
    # THE EVALUATED PAIR. A bundle that cannot say which candidate and packet
    # its verification read is not reproducible provenance, however well its
    # other digests check out. Chapters published before bindings existed carry
    # none, and that is reported as the LEGACY condition it is rather than
    # quietly passing — publishing them again requires a real binding.
    bpath = d / PROVENANCE_VERIFICATION_BINDING
    if not bpath.is_file():
        problems.append(
            f"LEGACY_VERIFICATION_PAIR_UNBOUND: no {PROVENANCE_VERIFICATION_BINDING} in {d}; "
            "this publication predates evaluated-pair binding, so which candidate and packet "
            "its verification actually read cannot be proven from the bundle"
        )
    else:
        from wmed.verification.binding import BindingError, parse_binding

        try:
            b = parse_binding(bpath)
        except BindingError as exc:
            problems.append(f"{d}: verification binding does not parse ({exc.kind})")
        else:
            if bound_claim and b.verification_sha256 != bound_claim:
                problems.append(
                    f"{d}: the binding names verification {b.verification_sha256[:12]}…, the "
                    f"report names {bound_claim[:12]}…"
                )
            if b.candidate_identity_sha256 != digest:
                problems.append(
                    f"{d}: the binding names candidate {b.candidate_identity_sha256[:12]}…, the "
                    f"published report hashes to {digest[:12]}…"
                )
            # And the durable acceptance must name THIS binding, by digest —
            # not by sitting in the same directory as it.
            from wmed.verification.binding import binding_digest

            named = acc.verification_pair_binding_sha256
            got_b = binding_digest(b)
            if not named:
                problems.append(
                    f"{d}: the durable acceptance names no verification pair binding, so the "
                    "bundle cannot show which evaluation was accepted"
                )
            elif named != got_b:
                problems.append(
                    f"{d}: the acceptance names binding {named[:12]}…, the binding beside it "
                    f"hashes to {got_b[:12]}…"
                )
            if ppath.is_file() and b.evidence_packet_sha256 != packet_digest(ppath.read_bytes()):
                problems.append(
                    f"{d}: the binding names a different evidence packet from the durable one"
                )

    # HISTORY. Every bundle a replacement superseded must still reproduce from
    # the tree, exactly as the active one must.
    problems.extend(revision_problems(paths, topic_id))
    return problems


def _append_changelog(paths: RepoPaths, line: str) -> Path:
    log = paths.knowledge / "changelog" / "CHANGELOG.md"
    prior = log.read_text() if log.is_file() else "# Publication changelog\n\n"
    atomic_write_text(log, prior + line + "\n")
    return log


def _strict_policy_for(paths):
    """The strict dose gate policy from THIS repository's config (not the
    working directory's)."""
    from wmed.publication.strict_gate import load_policy

    return load_policy(paths.config)


def publish_report(
    paths: RepoPaths,
    topic: Topic,
    state: TopicState,
    draft_text: str,
    packet: EvidencePacket,
    record: VerificationRecord,
    available_source_ids: set[str],
    policy: TierPolicy,
    save_state,
    git_commit: bool = True,
    now: datetime | None = None,
    final_acceptance: FinalAcceptanceRecord | None = None,
    packet_text: str | None = None,
    contract: object | None = None,
    verification_text: str | None = None,
    final_acceptance_text: str | None = None,
    raw_verification_text: str | None = None,
    pair_binding_error: tuple[str, str] | None = None,
    pair_binding_sha256: str | None = None,
    verification_binding_text: str | None = None,
    raw_verification_binding_text: str | None = None,
) -> PublishOutcome:
    """The single deterministic path from a verified draft to a published
    report. ``save_state(new_state)`` persists topic state atomically."""
    # A recorded publication hold refuses here, before anything is computed
    # or written: no report, no state change, no quarantine, no commit.
    from wmed.publication.holds import PublicationHeld, publication_hold_reasons

    held = publication_hold_reasons(paths.config, topic.id)
    if held:
        raise PublicationHeld("; ".join(held))
    now = now or datetime.now(UTC)
    today = now.date()
    meta, _adjusted_packet, tier_adjustments, problems = build_report_meta(
        topic.id, draft_text, packet, available_source_ids, policy
    )
    # The candidate bytes go to the gate as well as the disk: an acceptance
    # record authorizes the artifact it was bound to, or nothing.
    gate = can_publish(
        meta,
        record,
        final_acceptance=final_acceptance,
        candidate_text=draft_text,
        packet_text=packet_text,
        contract=contract,
        pair_binding_error=pair_binding_error,
        pair_binding_sha256=pair_binding_sha256,
        strict_policy=_strict_policy_for(paths),
    )
    # An ADJUDICATED authorization names three objects by digest. If those
    # objects are not in the repository, the release asserts identities a clean
    # clone cannot check — which is how a published chapter ends up depending on
    # gitignored `runs/`. Refused before anything is written.
    durability: list[str] = []
    # LINEAGE. Which verifier call this publication's bound record came from is
    # established from content and explicit input, never from the pathname the
    # operator happened to pass. Resolved HERE as well as in the CLI so that a
    # caller who supplies no raw record cannot publish a routed record as if it
    # were the verifier's own — the defect this closes reached the point of
    # writing a false `raw_verdict` into a published chapter.
    lineage = None
    if verification_text is not None:
        try:
            lineage = resolve_verification_lineage(
                paths, topic.id, bound_text=verification_text, raw_text=raw_verification_text
            )
        except LineageError as exc:
            durability.append(
                f"RAW_VERIFICATION_LINEAGE_UNRESOLVED ({exc.kind}): {exc.detail}"
            )
        else:
            # DIRECT publication keeps one copy of one record; a routed one
            # carries the raw call's exact bytes.
            raw_verification_text = lineage.raw_text
    if final_acceptance is not None:
        missing = [
            name
            for name, text in (
                ("verification record", verification_text),
                ("evidence packet", packet_text),
                ("final acceptance record", final_acceptance_text),
            )
            if text is None
        ]
        if missing:
            durability.append(
                "publication provenance would not be durable: no "
                + ", ".join(missing)
                + " supplied to persist, so the digests this publication asserts could not "
                "be recomputed from the repository"
            )

    # PREPARATION PROVENANCE. A candidate an operator prepared and adopted as a
    # resubmission (`adopt-draft --prepared-by operator`) was never corrected
    # or approved by a physician. The verifier's verdict cannot supply that, so
    # it publishes only with a physician final acceptance bound to these bytes,
    # on either gate path.
    durability.extend(operator_preparation_problems(paths, topic.id, draft_text, final_acceptance))
    durability.extend(
        input_snapshot_problems(
            record=record,
            verification_text=verification_text,
            packet=packet,
            packet_text=packet_text,
            final_acceptance=final_acceptance,
            final_acceptance_text=final_acceptance_text,
            pair_binding_sha256=pair_binding_sha256,
            verification_binding_text=verification_binding_text,
            draft_text=draft_text,
            raw_verification_text=raw_verification_text,
            raw_verification_binding_text=raw_verification_binding_text,
        )
    )

    if not gate.allowed or durability:
        qdir = quarantine_artifacts(
            paths, topic.id, gate.reasons + durability + problems, now=now
        )
        return PublishOutcome(
            topic_id=topic.id,
            published=False,
            quarantine_path=str(qdir),
            gate=gate,
            tier_adjustments=tier_adjustments,
        )

    report_path = paths.reports / f"{topic.id}.md"
    is_update = report_path.is_file()
    git_ok = git_commit and gitops.is_repo(paths.root)
    bundle_dir = provenance_dir(paths, topic.id)
    log_file = paths.knowledge / "changelog" / "CHANGELOG.md"

    # Everything after this point must either complete or roll back. Prior
    # bytes are snapshotted in memory so rollback needs nothing but the
    # filesystem — a failed publication cannot alter the published corpus, and
    # that now includes the ACTIVE PROVENANCE BUNDLE. The shared topic-state
    # file is NOT snapshotted: restoring its old bytes would also revert every
    # other topic changed meanwhile (#122). This topic's own state is undone
    # through `save_state` instead, only if it was saved.
    snapshots: dict[Path, bytes | None] = {
        p: (p.read_bytes() if p.is_file() else None)
        for p in (
            report_path,
            log_file,
            *(bundle_dir / name for name in PROVENANCE_BUNDLE_FILES),
        )
    }
    state_saved = False

    # HISTORY FIRST. When this publication will write a packet into the active
    # bundle, whatever bundle is there now is about to be superseded, and it is
    # preserved — validated, copied byte for byte, read back — before a single
    # active byte changes. A refusal here is a refusal to publish; the corpus
    # is untouched.
    archive: ArchiveOutcome | None = None
    if packet_text is not None:
        try:
            archive = archive_active_provenance(
                paths, topic.id, superseding_packet_sha256=packet_digest(packet_text), now=now
            )
        except PublicationHistoryError as exc:
            qdir = quarantine_artifacts(
                paths, topic.id, [f"publication history not preserved ({exc.kind}): {exc.detail}"], now=now
            )
            return PublishOutcome(
                topic_id=topic.id,
                published=False,
                quarantine_path=str(qdir),
                gate=gate,
                tier_adjustments=tier_adjustments,
            )

    touched = [report_path, paths.topic_state_file]
    try:
        # The active bundle is EXACTLY this publication's artifacts. A file the
        # superseded bundle carried and this one does not (a raw verifier copy
        # when raw and bound are now one record) would otherwise linger and
        # describe a publication that is no longer the active one. Safe only
        # because the superseded bundle was archived above.
        if packet_text is not None:
            carried = {PROVENANCE_PACKET}
            if verification_text is not None:
                carried.add(PROVENANCE_VERIFICATION)
            if final_acceptance_text is not None:
                carried.add(PROVENANCE_ACCEPTANCE)
            if verification_binding_text is not None:
                carried.add(PROVENANCE_VERIFICATION_BINDING)
            if raw_verification_text is not None and not same_verification(
                raw_verification_text, verification_text
            ):
                carried.add(PROVENANCE_RAW_VERIFICATION)
                if raw_verification_binding_text is not None:
                    carried.add(PROVENANCE_RAW_VERIFICATION_BINDING)
            for name in PROVENANCE_BUNDLE_FILES:
                if name not in carried:
                    (bundle_dir / name).unlink(missing_ok=True)
        persisted = persist_publication_provenance(
            paths,
            topic.id,
            verification_text=verification_text,
            packet_text=packet_text,
            final_acceptance_text=final_acceptance_text,
            raw_verification_text=raw_verification_text,
            verification_binding_text=verification_binding_text,
            raw_verification_binding_text=raw_verification_binding_text,
        )
        touched.extend(persisted)
        if archive is not None and archive.archived:
            touched.extend(
                p for p in Path(archive.path).iterdir()
                if p.name in (*PROVENANCE_BUNDLE_FILES, PROVENANCE_REVISION_MANIFEST)
            )
        raw_record = (
            VerificationRecord.model_validate_json(raw_verification_text)
            if raw_verification_text is not None
            else None
        )
        final_text = finalize_frontmatter(
            draft_text,
            record,
            today.isoformat(),
            final_acceptance=final_acceptance,
            basis=gate.basis,
            raw_record=raw_record,
        )
        atomic_write_text(report_path, final_text)
        new_state = state.advance(TopicStatus.PUBLISHED).model_copy(
            update={
                "last_published": today,
                # The evidence cutoff of the packet being published. Only
                # `wmed research` used to set it, so a chapter whose packet was
                # later amended to a newer cutoff published with a stale state
                # value and failed `check_published_review_state` (found on the
                # GI release rehearsal, 2026-09-17).
                "evidence_through": packet.evidence_through,
                "next_review": today + timedelta(days=30 * topic.review.interval_months),
                "stale_reason": None,
            }
        )
        save_state(new_state)
        state_saved = True
        adj = (
            f" (tier downgrades: {', '.join(a.source_id for a in tier_adjustments)})"
            if tier_adjustments
            else ""
        )
        # The changelog says which basis published the chapter and whether a
        # physician reviewed THESE bytes — derived, never hardcoded.
        basis_note = publication_review_note(gate.basis, gate.candidate_digest, final_acceptance)
        log_path = _append_changelog(
            paths,
            f"- {today.isoformat()} — {topic.id}: "
            f"{'updated' if is_update else 'published'} "
            f"(verdict {record.verdict.value}, {basis_note}){adj}",
        )
        touched.append(log_path)
        commit = None
        if git_ok:
            verification_path = paths.verification / f"{topic.id}.json"
            # The canonical record AND its evaluated-pair binding sidecar: the
            # record says what the verifier concluded, the binding says which
            # candidate and packet it read. A publication commit that carried
            # one without the other left a clone unable to prove the pair
            # (drowning-submersion, 2026-09-08: the binding needed a follow-up
            # commit by hand).
            from wmed.verification.binding import binding_path

            commit_files = [
                p
                for p in [*touched, verification_path, binding_path(verification_path)]
                if p.is_file()
            ]
            verb = "update" if is_update else "research"
            commit = gitops.commit_paths(
                paths.root,
                f"{verb}({topic.id}): "
                f"{'revise' if is_update else 'add'} verified {topic.title} chapter",
                commit_files,
            )
    except BaseException as exc:
        # The archive is NOT rolled back: it is a true copy of what was active
        # before this attempt, and a retry reuses it. Only the active files
        # return to their prior bytes.
        for p, prior in snapshots.items():
            if prior is None:
                p.unlink(missing_ok=True)
            else:
                atomic_write_bytes(p, prior)
        if state_saved:
            # Back to the prior state, committed against the state this
            # attempt wrote, so a newer change by someone else is not undone.
            # A failure here must not replace the original error.
            try:
                save_state(state)
            except BaseException as revert_exc:  # noqa: BLE001
                exc.add_note(
                    f"topic state for {topic.id} was NOT restored to {state.status.value} after the failed "
                    f"publication ({type(revert_exc).__name__}: {revert_exc}); inspect `wmed status`"
                )
        raise
    return PublishOutcome(
        topic_id=topic.id,
        published=True,
        report_path=str(report_path),
        gate=gate,
        tier_adjustments=tier_adjustments,
        git_commit=commit,
        archived_revision=archive.path if archive is not None and archive.archived else None,
        archive_reused=bool(archive is not None and archive.archived and archive.reused),
    )
