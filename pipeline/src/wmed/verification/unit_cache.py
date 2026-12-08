"""Incremental re-verification: reuse a unit's disposition while nothing it
depends on has changed.

Verifier-stability review, 2026-09-15. Repairing one helicopter-hems finding
re-paid a full verifier call that then re-sampled every other requirement,
and five passes cost $6.47 in verifier calls alone while resolved areas were
re-read and unresolved ones were skipped at random. A disposition is a claim
about specific inputs; when those inputs are byte-identical, the claim does
not need buying again.

WHAT A UNIT DEPENDS ON
    * the unit's DEFINITION (`VerificationUnit.definition_sha256`: requirement
      prose, group definition, facet text) — a contract change invalidates
      the requirement's units and nothing else;
    * the draft SECTIONS its disposition names (heading path -> content
      digest) — an edit elsewhere in the chapter does not touch it;
    * the packet CLAIMS it names (canonical JSON digest) and the SOURCES those
      claims cite (content digest where known, else the packet's source
      record) — a changed claim or re-extracted source invalidates it;
    * the matrix schema version, the prompt template and the model.

WHAT IS NEVER REUSED
    * a FAILING disposition: a failure is the repair target, and "still
      failing" is exactly what the next run must re-establish;
    * a PASS that names no draft section — its dependency on the draft cannot
      be bounded, so it is bounded by the whole draft (any change invalidates);
    * a disposition whose named section no longer exists, or whose named
      claim is no longer in the packet;
    * anything from a matrix that was incomplete.

This module is the data model and the decision; it performs no model call.
Wiring reuse into a live `wmed verify` is a policy decision for David (see
docs/verifier-stability-engineering-review-2026-09-15.md §11) and is not
switched on here.
"""

from __future__ import annotations

import hashlib
import json
import re

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket
from wmed.verification.units import (
    MATRIX_SCHEMA_VERSION,
    SATISFIED_STATES,
    UnitDisposition,
    VerificationMatrix,
    VerificationUnit,
)

_HEADING_RE = re.compile(r"^(#{2,6})\s+(.+?)\s*#*\s*$")
_NOISE = re.compile(r"[^a-z0-9 ]+")
#: Dependency key for "the whole draft" when a disposition names no section.
WHOLE_DRAFT = "*"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _norm(title: str) -> str:
    return " ".join(_NOISE.sub(" ", title.lower()).split())


def section_digests(markdown: str) -> dict[str, str]:
    """Heading path -> sha256 of that section's own text (to the next heading
    of the same or higher level), for `##`..`######` headings in the body.

    Paths are normalised (`management/landing zone operations`) so a
    verifier's "Management/Landing-zone operations" resolves to them.
    """
    from wmed.publication.identity import split_frontmatter

    _, body = split_frontmatter(markdown)
    lines = body.splitlines()
    heads: list[tuple[int, int, str]] = []
    for n, line in enumerate(lines):
        m = _HEADING_RE.match(line)
        if m:
            heads.append((n, len(m.group(1)), m.group(2)))
    out: dict[str, str] = {}
    stack: list[tuple[int, str]] = []
    for idx, (line_no, level, title) in enumerate(heads):
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, _norm(title)))
        end = len(lines)
        for later_line, later_level, _ in heads[idx + 1:]:
            if later_level <= level:
                end = later_line
                break
        path = "/".join(t for _, t in stack)
        out[path] = _sha("\n".join(lines[line_no:end]))
    out[WHOLE_DRAFT] = _sha(body)
    return out


def resolve_section(name: str, digests: dict[str, str]) -> str | None:
    """The section path a verifier's free-text section name refers to.

    Exact normalised path first; then a unique path ending with it; then a
    unique path whose last element equals its last element. Ambiguity
    resolves to nothing — an unresolvable dependency is never reusable.
    """
    target = "/".join(_norm(p) for p in re.split(r"\s*[/>›]\s*", name) if _norm(p))
    if not target:
        return None
    if target in digests:
        return target
    ends = [p for p in digests if p != WHOLE_DRAFT and p.endswith("/" + target)]
    if len(ends) == 1:
        return ends[0]
    leaf = target.split("/")[-1]
    leaves = [p for p in digests if p != WHOLE_DRAFT and p.split("/")[-1] == leaf]
    return leaves[0] if len(leaves) == 1 else None


def _claim_index(packet: EvidencePacket) -> dict[str, object]:
    idx: dict[str, object] = {}
    for c in packet.claims:
        idx[c.id] = c
    for c in packet.numeric_claims:
        idx[c.claim_id] = c
    for c in packet.mechanistic_claims:
        idx[c.id] = c
    return idx


class UnitDependencies(BaseModel):
    matrix_schema_version: int = MATRIX_SCHEMA_VERSION
    definition_sha256: str
    prompt_sha256: str = ""
    model: str = ""
    sections: dict[str, str] = Field(default_factory=dict)
    claims: dict[str, str] = Field(default_factory=dict)
    sources: dict[str, str] = Field(default_factory=dict)
    #: Why this dependency set cannot support reuse, when it cannot.
    unresolved: list[str] = Field(default_factory=list)


class UnitResult(BaseModel):
    """One disposition, with everything it was established against."""

    unit_id: str
    disposition: UnitDisposition
    dependencies: UnitDependencies
    verification_sha256: str
    candidate_identity: str = ""


class ReuseDecision(BaseModel):
    unit_id: str
    reusable: bool
    reasons: list[str] = Field(default_factory=list)


def compute_dependencies(
    unit: VerificationUnit,
    disposition: UnitDisposition,
    *,
    markdown: str,
    packet: EvidencePacket,
    prompt_sha256: str = "",
    model: str = "",
    source_digests: dict[str, str] | None = None,
) -> UnitDependencies:
    digests = section_digests(markdown)
    claims = _claim_index(packet)
    by_source = {s.source_id: s for s in packet.sources}
    dep = UnitDependencies(
        definition_sha256=unit.definition_sha256, prompt_sha256=prompt_sha256, model=model
    )
    if disposition.draft_sections:
        for name in disposition.draft_sections:
            path = resolve_section(name, digests)
            if path is None:
                dep.unresolved.append(f"section {name!r} does not resolve to one heading")
            else:
                dep.sections[path] = digests[path]
    else:
        dep.sections[WHOLE_DRAFT] = digests[WHOLE_DRAFT]
    for cid in sorted({*disposition.claim_ids, *unit.claim_ids}):
        claim = claims.get(cid)
        if claim is None:
            dep.unresolved.append(f"claim {cid} is not in the packet")
            continue
        dep.claims[cid] = _sha(claim.model_dump_json())
        for sid in getattr(claim, "source_ids", []) or []:
            if source_digests and sid in source_digests:
                dep.sources[sid] = source_digests[sid]
            elif sid in by_source:
                dep.sources[sid] = _sha(by_source[sid].model_dump_json())
            else:
                dep.unresolved.append(f"source {sid} (cited by {cid}) is not in the packet")
    return dep


def results_from_matrix(
    matrix: VerificationMatrix | dict,
    units: list[VerificationUnit],
    *,
    markdown: str,
    packet: EvidencePacket,
    verification_sha256: str,
    candidate_identity: str = "",
    prompt_sha256: str = "",
    model: str = "",
    source_digests: dict[str, str] | None = None,
) -> list[UnitResult]:
    """Unit results for every disposition of a matrix, dependencies computed
    from the exact draft and packet the run read. An incomplete matrix yields
    nothing: a run that did not finish establishes no reusable result."""
    matrix = VerificationMatrix.model_validate(matrix)
    if not matrix.complete:
        return []
    by_id = {u.unit_id: u for u in units}
    out: list[UnitResult] = []
    for d in matrix.dispositions:
        unit = by_id.get(d.unit_id)
        if unit is None:
            continue
        out.append(
            UnitResult(
                unit_id=d.unit_id,
                disposition=d,
                dependencies=compute_dependencies(
                    unit, d, markdown=markdown, packet=packet, prompt_sha256=prompt_sha256,
                    model=model, source_digests=source_digests,
                ),
                verification_sha256=verification_sha256,
                candidate_identity=candidate_identity,
            )
        )
    return out


def reuse_decision(
    prior: UnitResult,
    unit: VerificationUnit,
    *,
    markdown: str,
    packet: EvidencePacket,
    prompt_sha256: str = "",
    model: str = "",
    source_digests: dict[str, str] | None = None,
    blocking_unit_ids: set[str] | None = None,
) -> ReuseDecision:
    """May `prior` stand for `unit` against THIS draft and packet?"""
    reasons: list[str] = []
    d = prior.disposition
    if d.state not in SATISFIED_STATES:
        reasons.append(f"prior state {d.state.value} is not reusable; failures are always re-verified")
    if prior.dependencies.unresolved:
        reasons.extend(f"prior dependency unresolved: {r}" for r in prior.dependencies.unresolved)
    if blocking_unit_ids and unit.unit_id in blocking_unit_ids:
        reasons.append("a blocking finding names this unit")
    current = compute_dependencies(
        unit, d, markdown=markdown, packet=packet, prompt_sha256=prompt_sha256,
        model=model, source_digests=source_digests,
    )
    old = prior.dependencies
    if old.matrix_schema_version != current.matrix_schema_version:
        reasons.append("matrix schema version changed")
    if old.definition_sha256 != current.definition_sha256:
        reasons.append("unit definition changed (contract requirement, group or facet text)")
    if old.prompt_sha256 != current.prompt_sha256:
        reasons.append("verifier prompt changed")
    if old.model != current.model:
        reasons.append("verifier model changed")
    reasons.extend(f"now unresolved: {r}" for r in current.unresolved)
    for label, a, b in (
        ("section", old.sections, current.sections),
        ("claim", old.claims, current.claims),
        ("source", old.sources, current.sources),
    ):
        for key in sorted(set(a) | set(b)):
            if a.get(key) != b.get(key):
                reasons.append(f"{label} {key} changed")
    return ReuseDecision(unit_id=unit.unit_id, reusable=not reasons, reasons=reasons)


def plan_reverification(
    prior_results: list[UnitResult],
    units: list[VerificationUnit],
    *,
    markdown: str,
    packet: EvidencePacket,
    prompt_sha256: str = "",
    model: str = "",
    source_digests: dict[str, str] | None = None,
) -> tuple[list[UnitDisposition], list[VerificationUnit], list[ReuseDecision]]:
    """Split the required units into (reused dispositions, units to verify).

    A unit with no prior result is always verified. The reused dispositions
    carry `reused_from_verification` so a record built from them says which
    run established each one.
    """
    prior = {r.unit_id: r for r in prior_results}
    reused: list[UnitDisposition] = []
    to_verify: list[VerificationUnit] = []
    decisions: list[ReuseDecision] = []
    for unit in units:
        p = prior.get(unit.unit_id)
        if p is None:
            to_verify.append(unit)
            decisions.append(ReuseDecision(unit_id=unit.unit_id, reusable=False, reasons=["no prior result"]))
            continue
        dec = reuse_decision(
            p, unit, markdown=markdown, packet=packet, prompt_sha256=prompt_sha256,
            model=model, source_digests=source_digests,
        )
        decisions.append(dec)
        if dec.reusable:
            reused.append(
                p.disposition.model_copy(update={"reused_from_verification": p.verification_sha256})
            )
        else:
            to_verify.append(unit)
    return reused, to_verify, decisions


def dump_results(results: list[UnitResult]) -> str:
    return json.dumps([json.loads(r.model_dump_json()) for r in results], indent=2)
