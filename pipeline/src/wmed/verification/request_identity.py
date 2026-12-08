"""Canonical verifier request identity (D-13, cycle 010, 2026-09-18).

Every semantic input that can change the canonical verifier's judgment, in one
record, separated from the incidental fields (run ids, timestamps, paths,
ledger ids) that cannot. Two verifier stages are *semantically equivalent*
when their `semantic` sections are equal — which is exactly when their
request bytes are equal too, because `build_verifier_request` is a pure
function of these inputs.

Why a record beyond `input_sha256`: the dev-4 disagreement audit found that the
same candidate+packet pair received different verifier requests because the
relevance corpus's tier 3 reads every topic-tagged source in the evidence
store AT CALL TIME (an investigation between two calls changed it), and
because a code change altered the rendered scope block. Neither difference was
visible in the pair's identity; both are visible here, source by source.

NOTHING here changes what is sent. This module only names it.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from pydantic import BaseModel, Field

IDENTITY_SCHEMA_VERSION = 1

_SOURCE_HEADER_RE = re.compile(r'^<source id="([^"]+)" tier="([^"]*)" representation="([^"]*)"[^>]*>$', re.M)


def _sha(text: str | bytes) -> str:
    return hashlib.sha256(text if isinstance(text, bytes) else text.encode("utf-8")).hexdigest()


class CorpusSource(BaseModel):
    source_id: str
    tier: str
    representation: str
    chars: int = 0
    block_sha256: str = ""


class SemanticIdentity(BaseModel):
    """Inputs that can change the judgment. Equal sections ⇒ equal request bytes."""

    topic_id: str
    #: D-14: the frozen verification context this request was built from.
    verification_context_id: str | None = None
    candidate_sha256: str
    candidate_chars: int
    packet_sha256: str
    packet_identity: dict = Field(default_factory=dict)
    corpus_sha256: str
    corpus_chars: int
    corpus_policy_version: str | None = None
    corpus_composition: list[CorpusSource] = Field(default_factory=list)
    prompt_template_name: str
    prompt_template_sha256: str
    instructions_sha256: str
    input_sha256: str
    schema_sha256: str
    schema_name: str = "verification"
    verifier_engine: str = "legacy"
    verifier_matrix: bool = False
    unit_ids: list[str] = Field(default_factory=list)
    scope_text_sha256: str
    scope_text_chars: int
    contract_id: str | None = None
    contract_sha256: str | None = None
    finding_history_supplied: str = "none"
    previous_verification_supplied: str = "none"
    repair_metadata_supplied: str = "none"
    provider: str
    model: str
    max_output_tokens: int
    reasoning_effort: str | None = None
    temperature: str = "not_sent (provider default)"
    top_p: str = "not_sent (provider default)"
    seed: str = "not_sent"
    tools: list[str] = Field(default_factory=list)
    response_format: str = "json_schema"
    prompt_cache: str = "provider automatic; no cache key sent"
    behavior_identity: dict = Field(default_factory=dict)

    @property
    def digest(self) -> str:
        return _sha(json.dumps(self.model_dump(mode="json"), sort_keys=True))


class IncidentalIdentity(BaseModel):
    """Cannot change the judgment; recorded for the audit trail."""

    run_id: str | None = None
    verification_file: str | None = None
    candidate_path: str | None = None
    packet_path: str | None = None
    started_at: str | None = None
    ledger_entry: str | None = None
    code_commit: str | None = None
    usage: dict = Field(default_factory=dict)
    cost_usd: float | None = None
    deterministic_overrides: list[str] = Field(default_factory=list)


class VerifierRequestIdentity(BaseModel):
    record: str = "verifier request identity"
    schema_version: int = IDENTITY_SCHEMA_VERSION
    semantic: SemanticIdentity
    incidental: IncidentalIdentity = Field(default_factory=IncidentalIdentity)

    @property
    def semantic_digest(self) -> str:
        return self.semantic.digest


#: Field → class. Every semantic field is semantic; the incidental record is
#: incidental; anything else is unknown (reported, never assumed harmless).
SEMANTIC_FIELDS = frozenset(SemanticIdentity.model_fields)
INCIDENTAL_FIELDS = frozenset(IncidentalIdentity.model_fields)


def corpus_composition(corpus_text: str, plan=None) -> list[CorpusSource]:
    """Per-source composition of the rendered corpus: from the corpus plan when
    the caller has it, else parsed from the `<source …>` block headers."""
    blocks: dict[str, str] = {}
    heads = list(_SOURCE_HEADER_RE.finditer(corpus_text))
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(corpus_text)
        # the separator between blocks belongs to neither: an unchanged last
        # block must hash the same whether or not a block follows it
        blocks[m.group(1)] = corpus_text[m.start():end].rstrip()
    out: list[CorpusSource] = []
    if plan:
        for p in plan:
            rep = getattr(p.representation, "value", str(p.representation))
            tier = getattr(p.tier, "value", str(p.tier))
            block = blocks.get(p.source_id, "")
            out.append(CorpusSource(source_id=p.source_id, tier=tier, representation=rep, chars=len(block) if block else int(p.chars or 0),
                                    block_sha256=_sha(block) if block else ""))
        return sorted(out, key=lambda s: s.source_id)
    for m in heads:
        block = blocks[m.group(1)]
        out.append(CorpusSource(source_id=m.group(1), tier=m.group(2), representation=m.group(3), chars=len(block), block_sha256=_sha(block)))
    return sorted(out, key=lambda s: s.source_id)


def build_identity(
    *,
    topic_id: str,
    draft_markdown: str,
    packet_text: str,
    packet,
    corpus_text: str,
    corpus_plan=None,
    corpus_policy_version: str | None,
    prompt_template: str,
    prompt_template_name: str,
    request,
    scope_text: str,
    contract=None,
    engine: str,
    use_matrix: bool,
    provider: str,
    model: str,
    max_output_tokens: int,
    reasoning_effort: str | None = None,
    behavior_identity: dict | None = None,
    incidental: IncidentalIdentity | None = None,
    verification_context_id: str | None = None,
) -> VerifierRequestIdentity:
    """The identity of one canonical verifier request, from the SAME inputs
    `build_verifier_request` consumed (`request` is its result)."""
    d = request.digests
    contract_id = getattr(contract, "topic_id", None) or getattr(contract, "id", None) if contract is not None else None
    contract_sha = _sha(json.dumps(json.loads(contract.model_dump_json()), sort_keys=True)) if contract is not None and hasattr(contract, "model_dump_json") else None
    sem = SemanticIdentity(
        topic_id=topic_id, verification_context_id=verification_context_id,
        candidate_sha256=_sha(draft_markdown), candidate_chars=len(draft_markdown),
        packet_sha256=_sha(packet_text),
        packet_identity={"topic_id": getattr(packet, "topic_id", None), "evidence_through": str(getattr(packet, "evidence_through", "") or ""),
                         "sources": len(getattr(packet, "sources", []) or []), "claims": len(getattr(packet, "claims", []) or []),
                         "numeric_claims": len(getattr(packet, "numeric_claims", []) or [])},
        corpus_sha256=_sha(corpus_text), corpus_chars=len(corpus_text), corpus_policy_version=corpus_policy_version,
        corpus_composition=corpus_composition(corpus_text, corpus_plan),
        prompt_template_name=prompt_template_name, prompt_template_sha256=_sha(prompt_template),
        instructions_sha256=d["instructions_sha256"], input_sha256=d["input_sha256"], schema_sha256=d["schema_sha256"],
        verifier_engine=engine, verifier_matrix=use_matrix, unit_ids=[u.unit_id for u in (request.units or [])],
        scope_text_sha256=_sha(scope_text), scope_text_chars=len(scope_text),
        contract_id=str(contract_id) if contract_id else None, contract_sha256=contract_sha,
        provider=provider, model=model, max_output_tokens=int(max_output_tokens), reasoning_effort=reasoning_effort,
        behavior_identity={k: v for k, v in (behavior_identity or {}).items() if k in ("combined", "code", "config", "prompts", "schemas", "curriculum", "behavior_root")},
    )
    return VerifierRequestIdentity(semantic=sem, incidental=incidental or IncidentalIdentity())


class Difference(BaseModel):
    field: str
    a: Any = None
    b: Any = None
    classification: str  # semantic | incidental | unknown
    note: str = ""


def _flatten(prefix: str, value: Any, out: dict[str, Any]) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _flatten(f"{prefix}.{k}", v, out)
    else:
        out[prefix] = value


def compare(a: VerifierRequestIdentity, b: VerifierRequestIdentity) -> list[Difference]:
    """Every field that differs, classified. The corpus composition is compared
    source by source (added / removed / representation changed) so the
    difference is nameable, not just a moved hash."""
    diffs: list[Difference] = []
    sa, sb = a.semantic.model_dump(mode="json"), b.semantic.model_dump(mode="json")
    for key in SemanticIdentity.model_fields:
        if key == "corpus_composition":
            ca = {s["source_id"]: s for s in sa[key]}
            cb = {s["source_id"]: s for s in sb[key]}
            for sid in sorted(set(ca) - set(cb)):
                diffs.append(Difference(field=f"corpus_composition[{sid}]", a=ca[sid], b=None, classification="semantic", note="source supplied only in A"))
            for sid in sorted(set(cb) - set(ca)):
                diffs.append(Difference(field=f"corpus_composition[{sid}]", a=None, b=cb[sid], classification="semantic", note="source supplied only in B"))
            for sid in sorted(set(ca) & set(cb)):
                if ca[sid] != cb[sid]:
                    diffs.append(Difference(field=f"corpus_composition[{sid}]", a=ca[sid], b=cb[sid], classification="semantic", note="representation or bytes changed"))
            continue
        if key == "behavior_identity":
            fa, fb = {}, {}
            _flatten("behavior_identity", sa[key], fa)
            _flatten("behavior_identity", sb[key], fb)
            for k in sorted(set(fa) | set(fb)):
                if fa.get(k) != fb.get(k):
                    # the code hash alone cannot change a request whose every other semantic field is equal;
                    # config/prompts/schemas/curriculum hashes are the request's inputs and stay semantic
                    cls = "incidental" if k.endswith((".code", ".combined", ".behavior_root")) else "semantic"
                    diffs.append(Difference(field=k, a=fa.get(k), b=fb.get(k), classification=cls,
                                            note="code/root identity: incidental unless another semantic field moved with it" if cls == "incidental" else ""))
            continue
        if sa[key] != sb[key]:
            diffs.append(Difference(field=key, a=sa[key], b=sb[key], classification="semantic"))
    ia, ib = a.incidental.model_dump(mode="json"), b.incidental.model_dump(mode="json")
    for key in IncidentalIdentity.model_fields:
        if ia[key] != ib[key]:
            diffs.append(Difference(field=f"incidental.{key}", a=ia[key], b=ib[key], classification="incidental"))
    return diffs


def semantically_equivalent(a: VerifierRequestIdentity, b: VerifierRequestIdentity) -> bool:
    return not any(d.classification == "semantic" for d in compare(a, b))


def render_comparison(label_a: str, label_b: str, diffs: list[Difference]) -> str:
    lines = [f"| field | {label_a} | {label_b} | class | note |", "|---|---|---|---|---|"]
    for d in diffs:
        fa = json.dumps(d.a, default=str)[:80] if d.a is not None else "—"
        fb = json.dumps(d.b, default=str)[:80] if d.b is not None else "—"
        lines.append(f"| `{d.field}` | {fa} | {fb} | **{d.classification}** | {d.note} |")
    if not diffs:
        lines.append("| (no difference) | | | | |")
    return "\n".join(lines)
