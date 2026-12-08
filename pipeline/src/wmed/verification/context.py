"""Frozen canonical verification context (D-14, cycle 011, 2026-09-18 — David's resolution of F-057).

The canonical verifier judges against an IMMUTABLE, EXPLICIT verification
context: the evidence/scope environment — packet, the exact corpus bytes the
corpus policy selected (source by source), the scope block, the rendered
contract and its candidate-independent units, and the behaviour identities
that shaped them — materialized BEFORE canonical verification and
content-addressed. It is never rebuilt from the mutable evidence store at call
time. Tier-3 background evidence is not abolished: whatever the policy
selected is snapshotted here.

    verification context  = evidence/scope environment (constant across an
                            article-only repair)
    verifier request      = verification context + the specific candidate +
                            verifier prompt/model/settings

Semantics (tested in tests/test_verification_context.py):
  A. initial canonical verification materializes the context first and the
     verifier consumes it;
  B. an article-only repair (packet unchanged) re-verifies under the SAME
     context — the candidate digest changes, the context id does not;
  C. an evidence successor (packet changed, or an explicit operator reason)
     creates a NEW context with predecessor + reason; nothing is overwritten;
  D. a source added to the global store never alters an existing context;
  E. a frozen context keeps the scope/contract bytes it was created with,
     whatever the code renders today.

Identity: sha256 over the SEMANTIC fields only. Run ids, paths, timestamps,
ledger ids and cost are provenance, never identity.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pydantic import BaseModel, Field

from wmed.ioutil import atomic_write_bytes, atomic_write_text
from wmed.verification.request_identity import CorpusSource, corpus_composition

CONTEXT_SCHEMA_VERSION = 1
CONTEXT_RECORD = "verification context"
CONTEXTS_DIRNAME = "contexts"

REASON_INITIAL = "initial_canonical_verification"
REASON_EVIDENCE_SUCCESSOR = "evidence_successor"
REASON_EXPLICIT = "explicit_operator_request"
REASON_EXPERIMENT = "isolated_experiment"

#: Provenance fields: recorded, never part of the identity.
PROVENANCE_FIELDS = ("created_at", "created_by", "packet_path", "note")


def _sha(text: str | bytes) -> str:
    return hashlib.sha256(text if isinstance(text, bytes) else text.encode("utf-8")).hexdigest()


class ContextError(ValueError):
    pass


class VerificationContext(BaseModel):
    record: str = CONTEXT_RECORD
    schema_version: int = CONTEXT_SCHEMA_VERSION
    topic_id: str
    packet_sha256: str
    packet_identity: dict = Field(default_factory=dict)
    corpus_policy_version: str | None = None
    corpus_sha256: str
    corpus_chars: int
    corpus_manifest: list[CorpusSource] = Field(default_factory=list)
    scope_text: str = ""
    scope_text_sha256: str = ""
    contract_id: str | None = None
    contract_sha256: str | None = None
    #: The contract exactly as the verifier reads it (rendered once, frozen).
    contract_text: str = ""
    #: Candidate-independent units (the contract's), frozen as dicts.
    units: list[dict] = Field(default_factory=list)
    verifier_engine: str = "legacy"
    verifier_matrix: bool = False
    #: config / prompts / schemas / curriculum identities that shaped the context.
    behavior_identity: dict = Field(default_factory=dict)
    created_reason: str = REASON_INITIAL
    predecessor_context_id: str | None = None
    successor_reason: str | None = None
    # ---- provenance (not identity)
    created_at: str | None = None
    created_by: str | None = None
    packet_path: str | None = None
    note: str = ""

    @property
    def semantic(self) -> dict:
        d = json.loads(self.model_dump_json())
        for k in PROVENANCE_FIELDS:
            d.pop(k, None)
        return d

    @property
    def context_id(self) -> str:
        return _sha(json.dumps(self.semantic, sort_keys=True, ensure_ascii=False))

    def with_scope_digest(self) -> VerificationContext:
        return self.model_copy(update={"scope_text_sha256": _sha(self.scope_text)})


def build_context(
    *,
    topic_id: str,
    packet_text: str,
    packet,
    corpus_text: str,
    corpus_plan=None,
    corpus_policy_version: str | None,
    scope_text: str,
    contract=None,
    contract_text: str | None = None,
    units: list | None = None,
    verifier_engine: str = "legacy",
    verifier_matrix: bool = False,
    behavior_identity: dict | None = None,
    created_reason: str = REASON_INITIAL,
    predecessor_context_id: str | None = None,
    successor_reason: str | None = None,
    created_at: str | None = None,
    created_by: str | None = None,
    packet_path: str | None = None,
    note: str = "",
) -> tuple[VerificationContext, str]:
    """Materialize a context from what the corpus policy selected. Returns
    (context, corpus_text) — the corpus bytes travel beside the record."""
    from wmed.verification.verifier import render_contract

    contract_id = (getattr(contract, "topic_id", None) or getattr(contract, "id", None)) if contract is not None else None
    contract_sha = (_sha(json.dumps(json.loads(contract.model_dump_json()), sort_keys=True))
                    if contract is not None and hasattr(contract, "model_dump_json") else None)
    unit_dicts = [json.loads(u.model_dump_json()) if hasattr(u, "model_dump_json") else dict(u) for u in (units or [])]
    ctx = VerificationContext(
        topic_id=topic_id,
        packet_sha256=_sha(packet_text),
        packet_identity={"topic_id": getattr(packet, "topic_id", None), "evidence_through": str(getattr(packet, "evidence_through", "") or ""),
                         "sources": len(getattr(packet, "sources", []) or []), "claims": len(getattr(packet, "claims", []) or []),
                         "numeric_claims": len(getattr(packet, "numeric_claims", []) or [])},
        corpus_policy_version=corpus_policy_version,
        corpus_sha256=_sha(corpus_text), corpus_chars=len(corpus_text),
        corpus_manifest=corpus_composition(corpus_text, corpus_plan),
        scope_text=scope_text, scope_text_sha256=_sha(scope_text),
        contract_id=str(contract_id) if contract_id else None, contract_sha256=contract_sha,
        contract_text=render_contract(contract) if contract_text is None else contract_text,
        units=unit_dicts, verifier_engine=verifier_engine, verifier_matrix=verifier_matrix,
        behavior_identity={k: v for k, v in (behavior_identity or {}).items() if k in ("config", "prompts", "schemas", "curriculum")},
        created_reason=created_reason, predecessor_context_id=predecessor_context_id, successor_reason=successor_reason,
        created_at=created_at, created_by=created_by, packet_path=packet_path, note=note,
    )
    return ctx, corpus_text


# --------------------------------------------------------------------------- storage (write-once, content-addressed)


def contexts_dir(verification_dir: Path) -> Path:
    return Path(verification_dir) / CONTEXTS_DIRNAME


def context_paths(verification_dir: Path, context_id: str) -> tuple[Path, Path]:
    d = contexts_dir(verification_dir)
    return d / f"{context_id}.json", d / f"{context_id}.corpus.txt"


def save_context(verification_dir: Path, ctx: VerificationContext, corpus_text: str) -> str:
    """Write the context and its corpus bytes under their content address.
    Idempotent for identical bytes; REFUSES to overwrite different bytes at
    the same address (a context is never silently rewritten)."""
    if _sha(corpus_text) != ctx.corpus_sha256:
        raise ContextError("corpus bytes do not match the context's corpus_sha256")
    cid = ctx.context_id
    jpath, cpath = context_paths(verification_dir, cid)
    jpath.parent.mkdir(parents=True, exist_ok=True)
    record_text = ctx.model_dump_json(indent=2) + "\n"
    # The corpus is stored BYTE-EXACTLY (no newline translation, no surrogate
    # substitution): its identity is a digest of these bytes. Text that cannot
    # be encoded is refused, never silently altered.
    try:
        corpus_bytes = corpus_text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ContextError(f"corpus text is not encodable byte-exactly ({exc.reason}); refusing to freeze an altered corpus") from exc
    if cpath.is_file():
        if cpath.read_bytes() != corpus_bytes:
            raise ContextError(f"refusing to overwrite {cpath.name}: different corpus bytes at the same content address")
    else:
        atomic_write_bytes(cpath, corpus_bytes)
    if jpath.is_file():
        try:
            old = VerificationContext.model_validate_json(jpath.read_bytes().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            raise ContextError(f"refusing to overwrite {jpath.name}: existing record unreadable ({type(exc).__name__})") from exc
        if old.semantic != ctx.semantic:
            raise ContextError(f"refusing to overwrite {jpath.name}: a different context at the same address")
        return cid  # identical semantics: keep the first provenance
    atomic_write_text(jpath, record_text)
    return cid


def load_context(verification_dir: Path, context_id: str) -> tuple[VerificationContext, str]:
    """Load and VERIFY: the record's recomputed id must equal its address and
    the corpus bytes must hash to the record's corpus_sha256. Tampering with
    either refuses."""
    jpath, cpath = context_paths(verification_dir, context_id)
    if not jpath.is_file() or not cpath.is_file():
        raise ContextError(f"no verification context {context_id[:12]}… under {contexts_dir(verification_dir)}")
    try:
        ctx = VerificationContext.model_validate_json(jpath.read_bytes().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise ContextError(f"context {context_id[:12]}… does not validate ({type(exc).__name__})") from exc
    if ctx.record != CONTEXT_RECORD or ctx.schema_version != CONTEXT_SCHEMA_VERSION:
        raise ContextError(f"context {context_id[:12]}…: unknown record kind or schema")
    if ctx.context_id != context_id:
        raise ContextError(f"context {context_id[:12]}… has been altered: its content hashes to {ctx.context_id[:12]}…")
    corpus_text = cpath.read_bytes().decode("utf-8")  # byte-exact: no newline translation
    if _sha(corpus_text) != ctx.corpus_sha256:
        raise ContextError(f"context {context_id[:12]}…: corpus bytes have been altered")
    if len(corpus_text) != ctx.corpus_chars:
        raise ContextError(f"context {context_id[:12]}…: corpus length differs from the record")
    if _sha(ctx.scope_text) != ctx.scope_text_sha256:
        raise ContextError(f"context {context_id[:12]}…: scope text differs from its digest")
    return ctx, corpus_text


def list_contexts(verification_dir: Path, topic_id: str | None = None) -> list[VerificationContext]:
    out = []
    for f in sorted(contexts_dir(verification_dir).glob("*.json")):
        try:
            ctx = VerificationContext.model_validate_json(f.read_bytes().decode("utf-8"))
        except Exception:  # noqa: BLE001
            continue
        if topic_id is None or ctx.topic_id == topic_id:
            out.append(ctx)
    return out


def successor_decision(current: VerificationContext | None, packet_sha256: str, *, explicit_reason: str | None = None) -> tuple[str, str | None]:
    """What the next canonical verification must do about its context.
    Returns (action, reason): ("reuse", None) when the bound context judges the
    same packet and no explicit reason was given; ("initial", reason) when the
    topic has no context; ("successor", reason) when the packet changed or an
    operator asked for a new context by reason."""
    if current is None:
        return "initial", REASON_INITIAL
    if explicit_reason:
        return "successor", f"{REASON_EXPLICIT}: {explicit_reason}"
    if current.packet_sha256 != packet_sha256:
        return "successor", f"{REASON_EVIDENCE_SUCCESSOR}: packet {current.packet_sha256[:12]}… → {packet_sha256[:12]}…"
    return "reuse", None
