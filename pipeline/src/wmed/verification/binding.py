"""What a verification actually evaluated, bound by content.

INVARIANT
    A verification artifact used for acceptance or publication carries an
    immutable, content-addressed statement of the EXACT candidate bytes and
    evidence-packet bytes it was run against. Path identity, filename identity,
    run-directory identity and acceptance-time association are all insufficient.

WHY A SIDECAR RATHER THAN A FIELD
    `verification_digest` is the digest of the verifier's CONCLUSIONS, and two
    evaluations that reach identical conclusions are legitimately the same
    record. That is not a defect to engineer away: a clean PASS with no findings
    says the same thing whatever it read. The defect was that nothing else said
    what it read.

    So the pair identity lives beside the record instead of inside it. The
    verifier's schema stays model-authored and unchanged, historical records
    keep their meaning, and the question "which artifacts did this evaluate?"
    gets its own artifact with its own digest.

THE HOLE THIS CLOSES
    `FinalAcceptanceRecord` already carried candidate, packet and verification
    digests — but it is built at ACCEPTANCE time from whatever the operator
    supplies, so it can only ever restate a triple, never prove one. Publication
    then re-checked the acceptance record against the artifacts in hand, which
    catches a mismatched acceptance record and not a mis-attributed
    verification. Demonstrated generically: a stubbed PASS produced against one
    candidate/packet pair accepted and cleared publication for a different pair
    whose chapter had gained the sentence "Drug A may be given to any patient
    regardless of contraindications" — invisible to every deterministic check,
    and never read by any verifier.

TWO DIGESTS FOR THE CANDIDATE, ON PURPOSE
    `candidate_digest` is a CANONICAL identity: it deliberately excludes the
    frontmatter publication rewrites, so an approval survives publication. That
    is the right identity for acceptance to bind, and the wrong one for "these
    are the exact bytes the model read". The binding carries both, and the
    byte digest is what makes the evaluation input provable.

RAW AND BOUND
    This answers a different question from `wmed.publication.lineage`, which
    says which raw verifier call a routed record derives from. Both are needed
    when they differ: lineage relates two verifications to each other, and a
    binding relates one verification to the artifacts it read. A routed record
    is not a new evaluation, so its binding is DERIVED from the source binding
    and never re-inferred from whatever happens to be on disk.

EVALUATION IDENTITY (schema 2, 2026-09-17)
    Schema-1 bindings identify a PAIR, not an evaluation: two verifier calls on
    the same candidate and packet that conclude the same thing produce
    byte-identical bindings. Schema 2 adds the evaluation's own identity — the
    run record it was written as (`evaluation_run`) and, where the stage
    records one, the digest of the exact verifier request
    (`evaluation_input_sha256`) — so an acceptance names ONE evaluation and
    cannot be carried over to a later one. Schema-1 bindings keep their exact
    digest (the added fields are not part of a schema-1 identity), so every
    historical acceptance and published bundle still verifies.

RESOLUTION
    Discovery is by content, twice over: a binding must name the verification
    digest AND the candidate/packet bytes in hand. Clean PASS records share a
    verification digest across different pairs, so filtering on the pair is
    what lets canonical accept/publish find the intended evaluation without an
    explicit file. When several DIFFERENT evaluations of the same pair remain,
    the canonical sidecar (`knowledge/verification/<topic>.binding.json`,
    written with the canonical record) is the intended one; with no canonical
    sidecar among them the resolution is genuinely ambiguous and fails closed.
"""

from __future__ import annotations

import hashlib
import json
import re
from enum import Enum
from pathlib import Path

from pydantic import BaseModel

from wmed.ioutil import atomic_write_text

#: Suffix of a binding sidecar. Discovery uses it to find candidates; the
#: record's CONTENT decides whether it applies, exactly as lineage records work.
BINDING_SUFFIX = ".binding.json"
BINDING_RECORD_KIND = "verification pair binding"
BINDING_SCHEMA_VERSION = 2
#: Schema 3 (D-14, 2026-09-18): the binding names the frozen verification context.
CONTEXT_BINDING_SCHEMA_VERSION = 3
#: The pair-only schema written before evaluation identity. Still accepted.
LEGACY_BINDING_SCHEMA_VERSION = 1
_SHA_RE = re.compile(r"^[0-9a-f]{64}$")


class BindingKind(str, Enum):
    #: A verifier read these exact artifacts and produced this record.
    DIRECT_EVALUATION = "direct_evaluation"
    #: A record deterministically derived from another verification — routing,
    #: adjudication — which inherits the source's pair and never invents one.
    DERIVED_VERIFICATION = "derived_verification"


class BindingError(Exception):
    """The evaluated pair could not be established. Fails closed.

    `kind` is one of: "missing", "candidate_mismatch", "packet_mismatch",
    "verification_mismatch", "malformed", "ambiguous", "unbound_source".
    """

    def __init__(self, kind: str, detail: str) -> None:
        super().__init__(f"{kind}: {detail}")
        self.kind = kind
        self.detail = detail


class VerificationPairBinding(BaseModel):
    """The artifacts one verification evaluated."""

    record: str = BINDING_RECORD_KIND
    schema_version: int = BINDING_SCHEMA_VERSION
    topic_id: str
    verification_sha256: str
    #: The EXACT draft bytes handed to the verifier.
    candidate_bytes_sha256: str
    #: The canonical candidate identity acceptance binds, from the same bytes.
    candidate_identity_sha256: str
    #: The EXACT packet bytes handed to the verifier. `packet_digest` already
    #: hashes raw bytes, so one field carries both meanings.
    evidence_packet_sha256: str
    binding_kind: BindingKind = BindingKind.DIRECT_EVALUATION
    source_verification_sha256: str | None = None
    source_binding_sha256: str | None = None
    #: Schema 2: the run record this evaluation was written as
    #: (`<run dir>/<record file>`). Distinguishes two evaluations of the same
    #: pair that reached the same conclusions.
    evaluation_run: str | None = None
    #: Schema 2: digest of the exact verifier request, when the stage records one.
    evaluation_input_sha256: str | None = None
    #: Schema 3 (D-14): the content-addressed verification context (packet,
    #: frozen corpus, scope, contract) this evaluation judged against.
    verification_context_id: str | None = None


#: Fields that IDENTIFY a binding — which is every field it has. The record
#: carries no timestamp on purpose: a binding is a pure function of the
#: artifacts it describes, so the same evaluation always produces the same
#: bytes. That makes it content-addressed in the fullest sense, and it means a
#: republication writing "the same" binding really does write the same bytes.
_IDENTITY_FIELDS = (
    "schema_version", "topic_id", "verification_sha256", "candidate_bytes_sha256",
    "candidate_identity_sha256", "evidence_packet_sha256", "binding_kind",
    "source_verification_sha256", "source_binding_sha256",
)
#: Added to the identity from schema 2 on. Never part of a schema-1 identity, so
#: a legacy binding's digest is exactly what it was when it was written.
_EVALUATION_IDENTITY_FIELDS = ("evaluation_run", "evaluation_input_sha256")
#: Added to the identity from schema 3 on (D-14).
_CONTEXT_IDENTITY_FIELDS = ("verification_context_id",)


def binding_digest(b: VerificationPairBinding) -> str:
    """sha256 of the binding's identity, canonically ordered."""
    d = json.loads(b.model_dump_json())
    fields = _IDENTITY_FIELDS
    if b.schema_version >= 2:
        fields = fields + _EVALUATION_IDENTITY_FIELDS
    if b.schema_version >= 3:
        fields = fields + _CONTEXT_IDENTITY_FIELDS
    payload = {k: d.get(k) for k in fields}
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def direct_binding(
    topic_id: str, *, candidate_text: str, packet_text: str, record,
    evaluation_run: str | None = None, evaluation_input_sha256: str | None = None,
    verification_context_id: str | None = None,
) -> VerificationPairBinding:
    """The binding for an evaluation, computed from the SNAPSHOTS that were fed
    to the verifier — never by re-reading a path afterwards.

    With `evaluation_run` it is a schema-2 binding of ONE evaluation; without
    it, the legacy schema-1 pair binding (kept for callers and records that
    predate evaluation identity)."""
    from wmed.publication.identity import candidate_digest, packet_digest, verification_digest

    if evaluation_input_sha256 is not None and not evaluation_run:
        raise ValueError("an evaluation input digest needs the evaluation run it belongs to")
    if verification_context_id is not None and not evaluation_run:
        raise ValueError("a verification context id needs the evaluation run it belongs to")
    schema = LEGACY_BINDING_SCHEMA_VERSION
    if evaluation_run:
        schema = CONTEXT_BINDING_SCHEMA_VERSION if verification_context_id else BINDING_SCHEMA_VERSION
    return VerificationPairBinding(
        schema_version=schema,
        evaluation_run=evaluation_run or None,
        evaluation_input_sha256=evaluation_input_sha256 or None,
        verification_context_id=verification_context_id or None,
        topic_id=topic_id,
        verification_sha256=verification_digest(record),
        candidate_bytes_sha256=hashlib.sha256(candidate_text.encode("utf-8")).hexdigest(),
        candidate_identity_sha256=candidate_digest(candidate_text),
        evidence_packet_sha256=packet_digest(packet_text),
        binding_kind=BindingKind.DIRECT_EVALUATION,
    )


def derived_binding(source: VerificationPairBinding, derived_record) -> VerificationPairBinding:
    """The binding for a record DERIVED from an already-bound verification.

    The pair is inherited, never re-inferred: routing does not read a chapter or
    a packet, so it is in no position to say what was evaluated. Without a valid
    source binding there is nothing to inherit and the caller must fail closed.
    """
    from wmed.publication.identity import verification_digest

    return VerificationPairBinding(
        # A derived record is not a new evaluation: its identity is the source
        # binding it names, whose digest already carries any evaluation identity.
        schema_version=source.schema_version,
        topic_id=source.topic_id,
        verification_sha256=verification_digest(derived_record),
        candidate_bytes_sha256=source.candidate_bytes_sha256,
        candidate_identity_sha256=source.candidate_identity_sha256,
        evidence_packet_sha256=source.evidence_packet_sha256,
        binding_kind=BindingKind.DERIVED_VERIFICATION,
        source_verification_sha256=source.verification_sha256,
        source_binding_sha256=binding_digest(source),
        verification_context_id=source.verification_context_id,
    )


def binding_path(verification_file: Path) -> Path:
    """Where a binding sits beside its verification, for a human reading the
    directory. Resolution never trusts this: bindings are matched on content."""
    return verification_file.with_name(
        verification_file.name.removesuffix(".json") + BINDING_SUFFIX
    )


def write_binding(path: Path, b: VerificationPairBinding) -> Path:
    atomic_write_text(path, b.model_dump_json(indent=2) + "\n")
    return path


def parse_binding(path: Path) -> VerificationPairBinding:
    try:
        text = path.read_text()
    except Exception as exc:
        raise BindingError("malformed", f"{path.name} is not readable JSON ({type(exc).__name__})") from exc
    return parse_binding_text(text, path.name)


def parse_binding_text(text: str, name: str = "binding") -> VerificationPairBinding:
    """`parse_binding` on bytes already read, so a caller can validate and
    persist the same read (closeout C, 2026-10-07)."""
    try:
        raw = json.loads(text)
    except Exception as exc:
        raise BindingError("malformed", f"{name} is not readable JSON ({type(exc).__name__})") from exc
    if not isinstance(raw, dict) or raw.get("record") != BINDING_RECORD_KIND:
        raise BindingError("malformed", f"{name} is not a {BINDING_RECORD_KIND} record")
    try:
        b = VerificationPairBinding.model_validate(raw)
    except Exception as exc:
        raise BindingError("malformed", f"{name} does not validate ({type(exc).__name__})") from exc
    if b.schema_version not in (LEGACY_BINDING_SCHEMA_VERSION, BINDING_SCHEMA_VERSION, CONTEXT_BINDING_SCHEMA_VERSION):
        raise BindingError("malformed", f"{name}: unknown binding schema_version {b.schema_version}")
    if b.schema_version < CONTEXT_BINDING_SCHEMA_VERSION and b.verification_context_id:
        raise BindingError("malformed", f"{name}: a schema-{b.schema_version} binding carries a context id its digest would ignore")
    if b.schema_version >= CONTEXT_BINDING_SCHEMA_VERSION and b.binding_kind is BindingKind.DIRECT_EVALUATION and not b.verification_context_id:
        raise BindingError("malformed", f"{name}: a schema-3 direct binding must name its verification context")
    if b.verification_context_id is not None and not _SHA_RE.match(b.verification_context_id):
        raise BindingError("malformed", f"{name}: verification_context_id is not a sha256 digest")
    if b.schema_version == LEGACY_BINDING_SCHEMA_VERSION and (b.evaluation_run or b.evaluation_input_sha256):
        raise BindingError(
            "malformed",
            f"{name}: a schema-1 binding carries evaluation identity its digest would ignore",
        )
    if (
        b.schema_version >= 2
        and b.binding_kind is BindingKind.DIRECT_EVALUATION
        and not b.evaluation_run
    ):
        raise BindingError("malformed", f"{name}: a schema-2 direct binding must name its evaluation run")
    if b.evaluation_input_sha256 is not None and not _SHA_RE.match(b.evaluation_input_sha256):
        raise BindingError("malformed", f"{name}: evaluation_input_sha256 is not a sha256 digest")
    for field in ("verification_sha256", "candidate_bytes_sha256",
                  "candidate_identity_sha256", "evidence_packet_sha256"):
        if not _SHA_RE.match(getattr(b, field)):
            raise BindingError("malformed", f"{name}: {field} is not a sha256 digest")
    if b.binding_kind is BindingKind.DERIVED_VERIFICATION and not (
        b.source_verification_sha256 and b.source_binding_sha256
    ):
        raise BindingError(
            "malformed",
            f"{name}: a derived binding must name the source verification and binding it "
            "inherited its pair from",
        )
    return b


def find_bindings(paths, topic_id: str, verification_sha256: str) -> list[tuple[Path, VerificationPairBinding]]:
    """Every binding on disk that claims THIS verification, found by content.

    The filename is a navigation convenience; what selects a binding is the
    verification digest it names. A malformed sidecar for this topic is an
    error rather than something to skip — an unreadable provenance record is
    exactly the state this module exists to refuse to publish through.
    """
    found: list[Path] = []
    if paths.runs.is_dir():
        found.extend(sorted(paths.runs.glob(f"*-{topic_id}/*{BINDING_SUFFIX}")))
    if paths.verification.is_dir():
        found.extend(sorted(paths.verification.glob(f"*{BINDING_SUFFIX}")))
    pub = paths.knowledge / "published" / topic_id
    if pub.is_dir():
        found.extend(sorted(pub.glob(f"*{BINDING_SUFFIX}")))
    out = []
    for p in found:
        b = parse_binding(p)
        if b.topic_id == topic_id and b.verification_sha256 == verification_sha256:
            out.append((p, b))
    return out


def _pair_mismatch(
    b: VerificationPairBinding, cand_bytes: str, cand_identity: str, pkt: str
) -> BindingError | None:
    """Why binding `b` did not evaluate the artifacts in hand, or None if it did."""
    if b.candidate_bytes_sha256 != cand_bytes:
        return BindingError(
            "candidate_mismatch",
            f"the verification evaluated candidate bytes {b.candidate_bytes_sha256[:12]}…; the "
            f"candidate in hand hashes to {cand_bytes[:12]}…",
        )
    if b.candidate_identity_sha256 != cand_identity:
        return BindingError(
            "candidate_mismatch",
            f"the binding names candidate identity {b.candidate_identity_sha256[:12]}…, the "
            f"candidate in hand computes {cand_identity[:12]}…",
        )
    if b.evidence_packet_sha256 != pkt:
        return BindingError(
            "packet_mismatch",
            f"the verification evaluated packet {b.evidence_packet_sha256[:12]}…; the packet in "
            f"hand hashes to {pkt[:12]}…",
        )
    return None


def resolve_binding(
    paths,
    topic_id: str,
    *,
    candidate_text: str,
    packet_text: str,
    record,
    explicit: Path | None = None,
) -> VerificationPairBinding:
    """The binding proving this verification evaluated THESE artifacts.

    Every identity is recomputed from the bytes in hand and compared. Nothing
    falls back to a pathname, a run directory or a `draft_file` field.

    Without `explicit`, bindings are selected by content: the verification
    digest AND the candidate/packet bytes in hand. Several DIFFERENT
    evaluations of this same pair resolve to the canonical sidecar when it is
    one of them, and are refused as ambiguous otherwise.
    """
    from wmed.publication.identity import candidate_digest, packet_digest, verification_digest

    vdigest = verification_digest(record)
    cand_bytes = hashlib.sha256(candidate_text.encode("utf-8")).hexdigest()
    cand_identity = candidate_digest(candidate_text)
    pkt = packet_digest(packet_text)
    if explicit is not None:
        b = parse_binding(explicit)
        if b.topic_id != topic_id:
            raise BindingError(
                "malformed", f"{explicit.name} is for topic {b.topic_id!r}, not {topic_id!r}"
            )
        if b.verification_sha256 != vdigest:
            raise BindingError(
                "verification_mismatch",
                f"{explicit.name} binds verification {b.verification_sha256[:12]}…, but the "
                f"record supplied hashes to {vdigest[:12]}…",
            )
        problem = _pair_mismatch(b, cand_bytes, cand_identity, pkt)
        if problem is not None:
            raise problem
        return b

    found = find_bindings(paths, topic_id, vdigest)
    if not found:
        raise BindingError(
            "missing",
            f"no verification pair binding names verification {vdigest[:12]}… for {topic_id}. "
            "A verification with no binding cannot be shown to have evaluated these "
            "artifacts, whatever its verdict.",
        )
    unique: dict[str, VerificationPairBinding] = {}
    locations: dict[str, list[Path]] = {}
    for p, b in found:
        d = binding_digest(b)
        unique.setdefault(d, b)
        locations.setdefault(d, []).append(p)
    matching = {
        d: b for d, b in unique.items() if _pair_mismatch(b, cand_bytes, cand_identity, pkt) is None
    }
    if not matching:
        # Nothing on disk says this verification read these bytes. Report the
        # most specific reason: a binding for this candidate with another
        # packet is a packet mismatch; otherwise the candidate differs.
        problems = [_pair_mismatch(b, cand_bytes, cand_identity, pkt) for b in unique.values()]
        packet_only = [e for e in problems if e is not None and e.kind == "packet_mismatch"]
        first = packet_only[0] if packet_only else next(e for e in problems if e is not None)
        if len(unique) == 1:
            raise first
        raise BindingError(
            first.kind,
            f"none of the {len(unique)} bindings naming verification {vdigest[:12]}… evaluated the "
            f"artifacts in hand (candidate bytes {cand_bytes[:12]}…, packet {pkt[:12]}…); "
            f"for example {first.detail}",
        )
    if len(matching) == 1:
        return next(iter(matching.values()))
    canonical = binding_path(paths.verification / f"{topic_id}.json")
    at_canonical = [d for d in matching if any(same_file(p, canonical) for p in locations[d])]
    if len(at_canonical) == 1:
        return matching[at_canonical[0]]
    raise BindingError(
        "ambiguous",
        f"several DIFFERENT evaluations of these exact artifacts name this verification "
        f"({', '.join(sorted(d[:12] + '…' for d in matching))}) and none is the canonical "
        f"sidecar; name the intended one with --verification-binding-file",
    )


def same_file(a: Path, b: Path) -> bool:
    try:
        return a.resolve() == b.resolve()
    except OSError:
        return False
