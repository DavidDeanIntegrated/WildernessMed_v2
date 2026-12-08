"""The criteria verifier engine: request, validation, derivation and routing.

Verifier contract/evidence redesign (2026-09-15). Keeps the exhaustive matrix
idea — every obligation positively disposed of in one run — but changes its
inputs and its accounting:

* obligations are AUTHORED criteria frozen per contract version
  (`wmed.verification.criteria`), not facets parsed out of prose;
* evidence is SELECTED by passage id and RENDERED by code
  (`wmed.verification.passages`), never copied by the model;
* the model returns LEAF decisions only (per component: taught / partial /
  absent / contradicted / obligation unclear / not assessed; scope; source
  support; applicability for conditional criteria). Code validates them and
  DERIVES each criterion's conclusion, so no aggregate can disagree with its
  own parts;
* a verifier failure is recorded as a verifier failure. An unresolved
  criterion blocks certification and publication, and routes to operator
  attention — never to the reviser as a synthesized writing defect.

What code proves here is identity and structure: ids resolve to the frozen
candidate and corpus, required fields are present, states are consistent,
applicability has a basis, links are real. It does NOT prove that a cited
passage teaches what the model says it teaches, or that a source supports a
sentence. Those remain model judgements, to be measured by a separately
authorized live evaluation (`docs/verifier-redesign-2026-09-15/`).

The existing whole-article review is kept: the same verifier prompt, the typed
issues and error lists, the deterministic overrides, and the preflight
attention units (numeric / attribution), which are disposed of exactly as on
the matrix path.
"""

from __future__ import annotations

import hashlib
import json
from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.criteria import Applicability, CriteriaSet, Criterion, Operation, SourceSupport
from wmed.verification.passages import CandidateIndex, CorpusIndex, PassageKind, render_quotes

ENGINE_VERSION = "criteria-engine-v1"
ENGINE_NAME = "criteria"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ------------------------------------------------------------ vocabularies


class ComponentStatus(str, Enum):
    TAUGHT = "taught"
    PARTIAL = "partial"
    ABSENT = "absent"
    CONTRADICTED = "contradicted"
    OBLIGATION_UNCLEAR = "obligation_unclear"
    NOT_ASSESSED = "not_assessed"


class ScopeMatch(str, Enum):
    MATCHES = "matches"
    NARROWER = "narrower"
    BROADER = "broader"
    DIFFERENT = "different"
    NOT_APPLICABLE = "not_applicable"


class SupportStatus(str, Enum):
    SUPPORTED = "supported"
    NARROWER_THAN_DRAFT = "narrower_than_draft"
    CONTRADICTED = "contradicted"
    UNSUPPORTED_AFTER_SEARCH = "unsupported_after_search"
    NOT_ASSESSED = "not_assessed"
    NOT_REQUIRED = "not_required"


class ApplicabilityDecision(str, Enum):
    APPLIES = "applies"
    CONDITION_MET = "condition_met"
    CONDITION_NOT_MET = "condition_not_met"
    INDETERMINATE = "indeterminate"


class Conclusion(str, Enum):
    SATISFIED = "satisfied"
    NOT_APPLICABLE = "not_applicable"
    OPTIONAL_OMISSION = "optional_omission"
    ARTICLE_GAP = "article_gap"
    ARTICLE_ERROR = "article_error"
    EVIDENCE_GAP = "evidence_gap"
    CONTRACT_AMBIGUITY = "contract_ambiguity"
    UNRESOLVED = "unresolved"


class RoutedAction(str, Enum):
    NONE = "none"
    REVISION = "revision"
    RESEARCH = "research"
    CONTRACT_CLARIFICATION = "contract_clarification"
    VERIFICATION_ATTENTION = "verification_attention"


CONCLUSION_ROUTE = {
    Conclusion.SATISFIED: RoutedAction.NONE,
    Conclusion.NOT_APPLICABLE: RoutedAction.NONE,
    Conclusion.OPTIONAL_OMISSION: RoutedAction.NONE,
    Conclusion.ARTICLE_GAP: RoutedAction.REVISION,
    Conclusion.ARTICLE_ERROR: RoutedAction.REVISION,
    Conclusion.EVIDENCE_GAP: RoutedAction.RESEARCH,
    Conclusion.CONTRACT_AMBIGUITY: RoutedAction.CONTRACT_CLARIFICATION,
    Conclusion.UNRESOLVED: RoutedAction.VERIFICATION_ATTENTION,
}

#: Conclusions under which the criterion is finished with for THIS candidate.
SATISFIED_CONCLUSIONS = frozenset({Conclusion.SATISFIED, Conclusion.NOT_APPLICABLE, Conclusion.OPTIONAL_OMISSION})
#: Conclusions that are article/evidence findings (typed issues, routed).
FINDING_CONCLUSIONS = frozenset({Conclusion.ARTICLE_GAP, Conclusion.ARTICLE_ERROR, Conclusion.EVIDENCE_GAP})


# ------------------------------------------------------------------ request


def render_criteria(criteria_set: CriteriaSet) -> str:
    lines = [
        "\n\n## Criteria to verify — return one `criterion_results` entry per criterion id\n",
        (
            f"(criteria set {criteria_set.digest[:12]}…, schema v{criteria_set.schema_version}; "
            "components are evaluated one by one)\n"
        ),
    ]
    current = None
    for c in criteria_set.criteria:
        if c.requirement_id != current:
            current = c.requirement_id
            lines.append(f"\n### requirement {c.requirement_id}")
        head = f"- `{c.criterion_id}` [{c.operation.value}; {c.applicability.value}; source support {c.source_support.value}]"
        lines.append(head)
        lines.append(f"  statement: {c.statement}")
        if c.applicability is Applicability.CONDITIONAL:
            lines.append(f"  condition: {c.condition}")
        scope = [f"{k}: {v}" for k, v in json.loads(c.scope.model_dump_json()).items() if v]
        if scope:
            lines.append("  scope: " + "; ".join(scope))
        if c.evidence_restrictions:
            lines.append(f"  evidence restrictions: {c.evidence_restrictions}")
        for comp in c.components:
            alt = f" (alternatives: {'; '.join(comp.alternatives)})" if comp.alternatives else ""
            lines.append(f"  - component `{comp.id}`: {comp.text}{alt}")
    return "\n".join(lines) + "\n"


def criteria_response_schema(criteria_set: CriteriaSet, *, with_attention_units: bool) -> dict:
    """The structured-output schema: the historical verifier record plus
    `criterion_results` (and attention-unit dispositions when preflight raised
    any). Enumerations here and in `validate_criterion_results` are the same
    Python enums, so the schema and the validator cannot disagree."""
    from wmed.verification.verifier import verifier_schema

    base = verifier_schema(None)
    ids = [c.criterion_id for c in criteria_set.criteria]
    passage_list = {"type": "array", "items": {"type": "string"}}
    base["properties"]["criterion_results"] = {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "criterion_id": {"type": "string", "enum": ids},
                "applicability": {
                    "type": "object",
                    "properties": {
                        "decision": {"type": "string", "enum": [d.value for d in ApplicabilityDecision]},
                        "basis_passage_ids": passage_list,
                        "justification": {"type": "string"},
                    },
                    "required": ["decision"],
                },
                "components": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "component_id": {"type": "string"},
                            "status": {"type": "string", "enum": [s.value for s in ComponentStatus]},
                            "draft_passage_ids": passage_list,
                            "scope": {"type": "string", "enum": [s.value for s in ScopeMatch]},
                            "justification": {"type": "string"},
                        },
                        "required": ["component_id", "status", "scope", "justification"],
                    },
                },
                "source_support": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "enum": [s.value for s in SupportStatus]},
                        "source_passage_ids": passage_list,
                        "claim_ids": passage_list,
                        "justification": {"type": "string"},
                    },
                    "required": ["status", "justification"],
                },
                "issue_ids": passage_list,
            },
            "required": ["criterion_id", "components"],
        },
    }
    base["required"] = [*base["required"], "criterion_results"]
    if with_attention_units:
        from wmed.verification.units import DispositionState

        base["properties"]["unit_dispositions"] = {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "unit_id": {"type": "string"},
                    "state": {"type": "string", "enum": [s.value for s in DispositionState]},
                    "draft_sections": {"type": "array", "items": {"type": "string"}},
                    "claim_ids": {"type": "array", "items": {"type": "string"}},
                    "issue_ids": {"type": "array", "items": {"type": "string"}},
                    "note": {"type": "string"},
                },
                "required": ["unit_id", "state"],
            },
        }
        base["required"] = [*base["required"], "unit_dispositions"]
    return base


class CriteriaRequest(BaseModel):
    """Exactly what one criteria-engine call sends, and the identity of every
    frozen input behind it. Built by ONE function, used by the CLI, replay and
    the evaluation harness alike."""

    instructions: str
    input_text: str
    schema_: dict = Field(alias="schema")
    identity: dict
    attention_unit_ids: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True}

    @property
    def digests(self) -> dict[str, str]:
        return {
            "instructions_sha256": _sha(self.instructions),
            "input_sha256": _sha(self.input_text),
            "schema_sha256": _sha(json.dumps(self.schema_, sort_keys=True)),
        }


def build_criteria_request(
    topic_id: str,
    candidate: str,
    packet,
    corpus: str,
    prompt_template: str,
    appendix: str,
    criteria_set: CriteriaSet,
    *,
    packet_text: str | None = None,
    attention_units=None,
    model: str = "",
    max_output_tokens: int = 0,
) -> CriteriaRequest:
    from wmed.prompting import CORPUS_HEADER, packet_prompt_json
    from wmed.verification.units import render_unit_checklist, units_digest

    attention_units = list(attention_units or [])
    cidx = CandidateIndex(candidate)
    ridx = CorpusIndex(corpus, {s.source_id for s in packet.sources})
    instructions = prompt_template.format(topic_id=topic_id) + "\n" + appendix
    # Cache-friendly order, as on the legacy path: packet, corpus and criteria
    # are stable across a revise -> re-verify loop; the draft changes, so it
    # comes after them; the attention checklist closes the input.
    input_text = (
        "## Evidence packet\n"
        + packet_prompt_json(packet)
        + CORPUS_HEADER
        + ridx.render()
        + render_criteria(criteria_set)
        + "\n\n## Draft under review (passage-indexed)\n"
        + cidx.render()
        + render_unit_checklist(attention_units)
    )
    schema = criteria_response_schema(criteria_set, with_attention_units=bool(attention_units))
    packet_bytes = packet_text if packet_text is not None else packet.model_dump_json()
    identity = {
        "engine_version": ENGINE_VERSION,
        "topic_id": topic_id,
        "candidate": cidx.identity(),
        "corpus": ridx.identity(),
        "packet_sha256": _sha(packet_bytes),
        "criteria_set_digest": criteria_set.digest,
        "criteria_schema_version": criteria_set.schema_version,
        "contract_sha256": criteria_set.contract_sha256,
        "prompt_template_sha256": _sha(prompt_template),
        "appendix_sha256": _sha(appendix),
        "attention_units_sha256": units_digest(attention_units) if attention_units else "",
        "model": model,
        "max_output_tokens": max_output_tokens,
    }
    req = CriteriaRequest(
        instructions=instructions, input_text=input_text, schema=schema, identity=identity,
        attention_unit_ids=[u.unit_id for u in attention_units],
    )
    req.identity.update(req.digests)
    return req


# --------------------------------------------------------------- validation


class ComponentLeaf(BaseModel):
    component_id: str
    status: str = ""
    scope: str = ""
    draft_passage_ids: list[str] = Field(default_factory=list)
    justification: str = ""
    draft_evidence: list[dict] = Field(default_factory=list)


class SupportLeaf(BaseModel):
    status: str = ""
    source_passage_ids: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)
    justification: str = ""
    source_evidence: list[dict] = Field(default_factory=list)


class ApplicabilityLeaf(BaseModel):
    decision: str = ""
    basis_passage_ids: list[str] = Field(default_factory=list)
    justification: str = ""


class CriterionEvaluation(BaseModel):
    criterion_id: str
    requirement_id: str
    parent_group_id: str = ""
    applicability: str
    operation: str
    conclusion: Conclusion
    routed_action: RoutedAction
    #: Every reason validation refused the model's decisions. Non-empty
    #: exactly when the result is invalid, and an invalid result is UNRESOLVED.
    validation_reasons: list[str] = Field(default_factory=list)
    #: Why the conclusion is what it is, in code's words.
    derivation: str = ""
    components: list[ComponentLeaf] = Field(default_factory=list)
    source_support: SupportLeaf | None = None
    applicability_decision: ApplicabilityLeaf | None = None
    #: Issue ids on the final record that answer for this criterion.
    issue_ids: list[str] = Field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not self.validation_reasons


class CriteriaEvaluation(BaseModel):
    engine_version: str = ENGINE_VERSION
    identity: dict = Field(default_factory=dict)
    #: "valid" | "structurally_incomplete" | "unparseable"
    run_validity: str = "valid"
    structural_problems: list[str] = Field(default_factory=list)
    criteria: list[CriterionEvaluation] = Field(default_factory=list)
    counts: dict[str, int] = Field(default_factory=dict)
    requirement_summary: dict[str, dict] = Field(default_factory=dict)
    group_summary: dict[str, dict] = Field(default_factory=dict)
    unresolved_criterion_ids: list[str] = Field(default_factory=list)
    contract_ambiguity_ids: list[str] = Field(default_factory=list)
    finding_criterion_ids: list[str] = Field(default_factory=list)
    routed_actions: list[str] = Field(default_factory=list)
    #: True only when the run is structurally valid and every criterion is
    #: satisfied, not applicable or an optional omission. Findings, unresolved
    #: criteria and contract ambiguity all make it False.
    certified: bool = False

    def by_id(self) -> dict[str, CriterionEvaluation]:
        return {c.criterion_id: c for c in self.criteria}


class ValidationContext(BaseModel):
    """What validation checks a response against. Rebuilt from frozen inputs."""

    criteria_set: CriteriaSet
    candidate_index: object
    corpus_index: object
    packet_source_ids: set[str]
    packet_claim_ids: set[str]
    #: claim id -> its source ids, to tell a claim whose evidence nobody could
    #: read from one whose sources are in the corpus.
    claim_sources: dict[str, list[str]] = Field(default_factory=dict)

    model_config = {"arbitrary_types_allowed": True}

    @classmethod
    def build(cls, criteria_set: CriteriaSet, candidate: str, corpus: str, packet) -> ValidationContext:
        claim_sources: dict[str, list[str]] = {}
        for c in packet.claims:
            claim_sources[c.id] = list(c.source_ids)
        for c in packet.numeric_claims:
            claim_sources[c.claim_id] = list(c.source_ids)
        for c in packet.mechanistic_claims:
            claim_sources[c.id] = list(c.source_ids)
        packet_ids = {s.source_id for s in packet.sources}
        return cls(
            criteria_set=criteria_set,
            candidate_index=CandidateIndex(candidate),
            corpus_index=CorpusIndex(corpus, packet_ids),
            packet_source_ids=packet_ids,
            packet_claim_ids=set(claim_sources),
            claim_sources=claim_sources,
        )


def _as_list(value) -> tuple[list[str], bool]:
    if value is None:
        return [], True
    if isinstance(value, list) and all(isinstance(v, str) for v in value):
        return list(value), True
    return [], False


def _enum(enum_cls, value):
    try:
        return enum_cls(value)
    except ValueError:
        return None


def _check_draft_ids(ctx: ValidationContext, ids: list[str], *, need_eligible: bool, where: str, reasons: list[str]):
    idx: CandidateIndex = ctx.candidate_index
    for pid in ids:
        p = idx.get(pid)
        if p is None:
            reasons.append(f"{where}: draft passage id {pid!r} does not resolve in candidate index {idx.tag}")
        elif need_eligible and not p.eligible:
            reasons.append(f"{where}: draft passage {pid} is {p.kind.value} (not eligible article teaching)")


def _check_source_ids(ctx: ValidationContext, ids: list[str], *, where: str, reasons: list[str]):
    idx: CorpusIndex = ctx.corpus_index
    for pid in ids:
        p = idx.get(pid)
        if p is None:
            reasons.append(f"{where}: source passage id {pid!r} does not resolve in corpus index {idx.tag}")
        elif p.kind is not PassageKind.SOURCE_TEXT:
            reasons.append(f"{where}: source passage {pid} is a {p.kind.value}, not source text")
        elif p.source_id not in ctx.packet_source_ids:
            reasons.append(f"{where}: source passage {pid} belongs to {p.source_id}, which is not admitted in the packet")


def _evaluate_one(crit: Criterion, raw: dict, ctx: ValidationContext, issues_by_id: dict) -> CriterionEvaluation:
    reasons: list[str] = []
    cid = crit.criterion_id
    comp_by_id = {c.id: c for c in crit.components}
    leaves: list[ComponentLeaf] = []
    raw_components = raw.get("components")
    if not isinstance(raw_components, list):
        reasons.append("components missing or not a list")
        raw_components = []
    seen: dict[str, int] = {}
    statuses: dict[str, ComponentStatus] = {}
    scopes: dict[str, ScopeMatch] = {}
    for n, rc in enumerate(raw_components):
        if not isinstance(rc, dict):
            reasons.append(f"component #{n} is not an object")
            continue
        comp_id = rc.get("component_id")
        if comp_id not in comp_by_id:
            reasons.append(f"component #{n}: unknown component id {comp_id!r}")
            continue
        seen[comp_id] = seen.get(comp_id, 0) + 1
        status = _enum(ComponentStatus, rc.get("status"))
        scope = _enum(ScopeMatch, rc.get("scope"))
        ids, ok = _as_list(rc.get("draft_passage_ids"))
        justification = rc.get("justification") if isinstance(rc.get("justification"), str) else ""
        where = f"component {comp_id}"
        if status is None:
            reasons.append(f"{where}: unknown status {rc.get('status')!r}")
        if scope is None:
            reasons.append(f"{where}: unknown scope {rc.get('scope')!r}")
        if not ok:
            reasons.append(f"{where}: draft_passage_ids is not a list of strings")
        if not justification.strip():
            reasons.append(f"{where}: no justification")
        if status in (ComponentStatus.TAUGHT, ComponentStatus.PARTIAL, ComponentStatus.CONTRADICTED):
            if not ids:
                reasons.append(f"{where}: {status.value} names no draft passage")
            _check_draft_ids(ctx, ids, need_eligible=True, where=where, reasons=reasons)
            if scope is ScopeMatch.NOT_APPLICABLE:
                reasons.append(f"{where}: {status.value} needs a scope decision, got not_applicable")
        else:
            _check_draft_ids(ctx, ids, need_eligible=False, where=where, reasons=reasons)
        if status is not None:
            statuses[comp_id] = status
        if scope is not None:
            scopes[comp_id] = scope
        leaves.append(
            ComponentLeaf(
                component_id=comp_id, status=getattr(status, "value", str(rc.get("status"))),
                scope=getattr(scope, "value", str(rc.get("scope"))), draft_passage_ids=ids,
                justification=justification, draft_evidence=render_quotes(ctx.candidate_index, ids),
            )
        )
    for comp_id, count in seen.items():
        if count > 1:
            reasons.append(f"component {comp_id} answered {count} times")
    missing = [c for c in comp_by_id if c not in seen]
    if missing:
        reasons.append("component(s) without a result: " + ", ".join(missing))

    # Applicability.
    app_leaf = None
    raw_app = raw.get("applicability")
    decision = None
    if raw_app is not None:
        if not isinstance(raw_app, dict):
            reasons.append("applicability is not an object")
        else:
            decision = _enum(ApplicabilityDecision, raw_app.get("decision"))
            basis, ok = _as_list(raw_app.get("basis_passage_ids"))
            just = raw_app.get("justification") if isinstance(raw_app.get("justification"), str) else ""
            app_leaf = ApplicabilityLeaf(decision=getattr(decision, "value", str(raw_app.get("decision"))),
                                         basis_passage_ids=basis, justification=just)
            if decision is None:
                reasons.append(f"applicability: unknown decision {raw_app.get('decision')!r}")
            if not ok:
                reasons.append("applicability: basis_passage_ids is not a list of strings")
            if crit.applicability is Applicability.CONDITIONAL and decision in (
                ApplicabilityDecision.CONDITION_MET, ApplicabilityDecision.CONDITION_NOT_MET
            ):
                if not basis:
                    reasons.append(f"applicability: {decision.value} cites no basis passage")
                if not just.strip():
                    reasons.append(f"applicability: {decision.value} gives no justification")
                for pid in basis:
                    d = ctx.candidate_index.get(pid)
                    s = ctx.corpus_index.get(pid)
                    if d is None and s is None:
                        reasons.append(f"applicability: basis passage {pid!r} resolves to nothing")
                    elif s is not None and s.kind is not PassageKind.SOURCE_TEXT:
                        reasons.append(f"applicability: basis passage {pid} is not source text")
    if crit.applicability is not Applicability.CONDITIONAL and decision not in (None, ApplicabilityDecision.APPLIES):
        reasons.append(
            f"applicability: {crit.applicability.value} criterion answered {decision.value}; only a "
            "conditional criterion can be decided inapplicable"
        )
    if crit.applicability is Applicability.CONDITIONAL and decision is None:
        reasons.append("applicability: conditional criterion without a decision")

    # Source support.
    support_leaf = None
    support = None
    raw_support = raw.get("source_support")
    teaches = any(s in (ComponentStatus.TAUGHT, ComponentStatus.PARTIAL, ComponentStatus.CONTRADICTED)
                  for s in statuses.values())
    if raw_support is not None:
        if not isinstance(raw_support, dict):
            reasons.append("source_support is not an object")
        else:
            support = _enum(SupportStatus, raw_support.get("status"))
            sids, ok = _as_list(raw_support.get("source_passage_ids"))
            claims, ok2 = _as_list(raw_support.get("claim_ids"))
            just = raw_support.get("justification") if isinstance(raw_support.get("justification"), str) else ""
            support_leaf = SupportLeaf(
                status=getattr(support, "value", str(raw_support.get("status"))), source_passage_ids=sids,
                claim_ids=claims, justification=just, source_evidence=render_quotes(ctx.corpus_index, sids),
            )
            if support is None:
                reasons.append(f"source_support: unknown status {raw_support.get('status')!r}")
            if not (ok and ok2):
                reasons.append("source_support: id lists are not lists of strings")
            if not just.strip():
                reasons.append("source_support: no justification")
            unknown_claims = [c for c in claims if c not in ctx.packet_claim_ids]
            if unknown_claims:
                reasons.append("source_support: claim id(s) not in the packet: " + ", ".join(unknown_claims[:4]))
            _check_source_ids(ctx, sids, where="source_support", reasons=reasons)
            needs_passage = (SupportStatus.SUPPORTED, SupportStatus.NARROWER_THAN_DRAFT, SupportStatus.CONTRADICTED)
            if support in needs_passage and not sids:
                unreadable = [
                    c for c in claims
                    if c in ctx.claim_sources
                    and all(s in ctx.corpus_index.unavailable_source_ids for s in ctx.claim_sources[c])
                ]
                reasons.append(
                    f"source_support: {support.value} cites no source passage"
                    + (f" (claim(s) {', '.join(unreadable)} have no readable source text in this corpus)"
                       if unreadable else "")
                )
            if support is SupportStatus.NOT_REQUIRED and crit.source_support is SourceSupport.REQUIRED:
                reasons.append("source_support: not_required answered for a criterion whose policy requires support")
    if teaches and crit.source_support is SourceSupport.REQUIRED and support is None and raw_support is None:
        reasons.append("source_support missing although the draft is said to teach a component")
    if ComponentStatus.CONTRADICTED in statuses.values() and support not in (SupportStatus.CONTRADICTED,):
        reasons.append("a contradicted component needs source_support contradicted with source passages")

    # Issue links.
    raw_issue_ids, ok = _as_list(raw.get("issue_ids"))
    if not ok:
        reasons.append("issue_ids is not a list of strings")
    unknown_issues = [i for i in raw_issue_ids if i not in issues_by_id]
    if unknown_issues:
        reasons.append("issue_ids name no issue in this record: " + ", ".join(unknown_issues))

    ev = CriterionEvaluation(
        criterion_id=cid, requirement_id=crit.requirement_id, parent_group_id=crit.parent_group_id,
        applicability=crit.applicability.value, operation=crit.operation.value,
        conclusion=Conclusion.UNRESOLVED, routed_action=RoutedAction.VERIFICATION_ATTENTION,
        validation_reasons=reasons, components=leaves, source_support=support_leaf,
        applicability_decision=app_leaf, issue_ids=[i for i in raw_issue_ids if i in issues_by_id],
    )
    _derive(ev, crit, statuses, scopes, support, decision, issues_by_id)
    return ev


def _derive(ev: CriterionEvaluation, crit: Criterion, statuses, scopes, support, decision, issues_by_id) -> None:
    """Conclusion from validated leaves, in a fixed order. See design note §4."""

    def done(conclusion: Conclusion, why: str) -> None:
        ev.conclusion = conclusion
        ev.routed_action = CONCLUSION_ROUTE[conclusion]
        ev.derivation = why

    if ev.validation_reasons:
        return done(Conclusion.UNRESOLVED, "invalid result: " + "; ".join(ev.validation_reasons[:3]))
    values = list(statuses.values())
    if ComponentStatus.NOT_ASSESSED in values:
        return done(Conclusion.UNRESOLVED, "a component was not assessed")
    if ComponentStatus.OBLIGATION_UNCLEAR in values:
        return done(Conclusion.CONTRACT_AMBIGUITY, "the verifier reports the obligation itself is unclear")
    if crit.applicability is Applicability.CONDITIONAL:
        if decision is ApplicabilityDecision.INDETERMINATE:
            return done(Conclusion.UNRESOLVED, "conditional applicability is indeterminate")
        if decision is ApplicabilityDecision.CONDITION_NOT_MET:
            return done(Conclusion.NOT_APPLICABLE, "condition not met, with a cited basis")
    teaching = {k: s for k, s in statuses.items() if s in (ComponentStatus.TAUGHT, ComponentStatus.PARTIAL, ComponentStatus.CONTRADICTED)}
    # A blocking model finding that names this criterion outranks any
    # satisfied derivation (the finding wins, as on the matrix path).
    blocking_named = [
        i for i in issues_by_id.values()
        if ev.criterion_id in (i.unit_ids or []) and i.blocks_acceptance
    ]
    error_why = []
    if ComponentStatus.CONTRADICTED in values:
        error_why.append("a component is contradicted by admitted evidence")
    bad_scope = [k for k in teaching if scopes.get(k) in (ScopeMatch.BROADER, ScopeMatch.DIFFERENT)]
    if bad_scope:
        error_why.append("taught outside the criterion's scope: " + ", ".join(bad_scope))
    if teaching and support in (SupportStatus.CONTRADICTED, SupportStatus.NARROWER_THAN_DRAFT):
        error_why.append(f"source support {support.value}")
    optional = crit.applicability is Applicability.OPTIONAL
    if teaching and optional and support is SupportStatus.UNSUPPORTED_AFTER_SEARCH and crit.source_support is SourceSupport.REQUIRED:
        error_why.append("optional content asserted without admitted support")
    gaps = [k for k, s in statuses.items() if s in (ComponentStatus.ABSENT, ComponentStatus.PARTIAL)]
    narrow = [k for k in teaching if scopes.get(k) is ScopeMatch.NARROWER]
    gap_parts = []
    if gaps:
        gap_parts.append("not (fully) taught: " + ", ".join(gaps))
    if narrow:
        gap_parts.append("taught only for a narrower scope: " + ", ".join(narrow))
    if error_why:
        # An error outranks a gap in the conclusion, but every defect found is
        # named: the reviser must see the gaps beside the error.
        return done(Conclusion.ARTICLE_ERROR, "; ".join([*error_why, *gap_parts]))
    if optional and all(s is ComponentStatus.ABSENT for s in values):
        if blocking_named:
            return done(Conclusion.UNRESOLVED, "optional criterion absent, yet a blocking finding names it: "
                        + ", ".join(i.issue_id for i in blocking_named))
        return done(Conclusion.OPTIONAL_OMISSION, "optional content not taught; allowed")
    if gap_parts:
        return done(Conclusion.ARTICLE_GAP, "; ".join(gap_parts))
    if crit.source_support is SourceSupport.REQUIRED:
        if support is SupportStatus.UNSUPPORTED_AFTER_SEARCH:
            return done(Conclusion.EVIDENCE_GAP, "taught, but no admitted source supports it after search")
        if support in (None, SupportStatus.NOT_ASSESSED):
            return done(Conclusion.UNRESOLVED, "source support not assessed")
    if blocking_named:
        research = all(i.needs_research for i in blocking_named)
        return done(
            Conclusion.EVIDENCE_GAP if research else Conclusion.ARTICLE_ERROR,
            "leaves satisfied, but blocking finding(s) name this criterion and the finding wins: "
            + ", ".join(i.issue_id for i in blocking_named),
        )
    return done(Conclusion.SATISFIED, "every component taught within scope" + (
        ", with source support" if crit.source_support is SourceSupport.REQUIRED else ""))


def evaluate_criteria(raw_results, record_issues, ctx: ValidationContext, identity: dict | None = None) -> CriteriaEvaluation:
    """Validate the model's `criterion_results` against the frozen criteria and
    indexes and derive every conclusion. Pure over its inputs."""
    issues_by_id = {i.issue_id: i for i in record_issues if i.issue_id}
    out = CriteriaEvaluation(identity=dict(identity or {}))
    criteria = ctx.criteria_set.criteria
    by_id = ctx.criteria_set.by_id()
    grouped: dict[str, list[dict]] = {}
    if not isinstance(raw_results, list):
        out.structural_problems.append("criterion_results missing or not a list")
        raw_results = []
    for n, item in enumerate(raw_results):
        if not isinstance(item, dict) or not isinstance(item.get("criterion_id"), str):
            out.structural_problems.append(f"criterion_results #{n} is malformed")
            continue
        if item["criterion_id"] not in by_id:
            out.structural_problems.append(f"criterion_results #{n} names unknown criterion {item['criterion_id']!r}")
            continue
        grouped.setdefault(item["criterion_id"], []).append(item)
    for crit in criteria:
        items = grouped.get(crit.criterion_id, [])
        if len(items) != 1:
            why = "no result returned" if not items else f"{len(items)} results returned"
            out.structural_problems.append(f"{crit.criterion_id}: {why}")
            ev = CriterionEvaluation(
                criterion_id=crit.criterion_id, requirement_id=crit.requirement_id,
                parent_group_id=crit.parent_group_id, applicability=crit.applicability.value,
                operation=crit.operation.value, conclusion=Conclusion.UNRESOLVED,
                routed_action=RoutedAction.VERIFICATION_ATTENTION, validation_reasons=[why], derivation=why,
            )
        else:
            ev = _evaluate_one(crit, items[0], ctx, issues_by_id)
        out.criteria.append(ev)
    _summarize(out)
    return out


def _summarize(out: CriteriaEvaluation) -> None:
    counts: dict[str, int] = {}
    for ev in out.criteria:
        counts[ev.conclusion.value] = counts.get(ev.conclusion.value, 0) + 1
        for key, table in ((ev.requirement_id, out.requirement_summary), (ev.parent_group_id, out.group_summary)):
            if not key:
                continue
            row = table.setdefault(key, {"criteria": 0, "conclusions": {}, "finished": True})
            row["criteria"] += 1
            row["conclusions"][ev.conclusion.value] = row["conclusions"].get(ev.conclusion.value, 0) + 1
            if ev.conclusion not in SATISFIED_CONCLUSIONS:
                row["finished"] = False
    out.counts = counts
    out.unresolved_criterion_ids = [e.criterion_id for e in out.criteria if e.conclusion is Conclusion.UNRESOLVED]
    out.contract_ambiguity_ids = [e.criterion_id for e in out.criteria if e.conclusion is Conclusion.CONTRACT_AMBIGUITY]
    out.finding_criterion_ids = [e.criterion_id for e in out.criteria if e.conclusion in FINDING_CONCLUSIONS]
    out.routed_actions = sorted({e.routed_action.value for e in out.criteria} - {RoutedAction.NONE.value})
    if out.structural_problems and out.run_validity == "valid":
        out.run_validity = "structurally_incomplete"
    out.certified = out.run_validity == "valid" and all(e.conclusion in SATISFIED_CONCLUSIONS for e in out.criteria)


# ------------------------------------------------------------ record fold-in

_ISSUE_FOR = {
    Conclusion.ARTICLE_GAP: ("writing", "missing_contract_concept"),
    Conclusion.EVIDENCE_GAP: ("research_gap", "evidence_inadequate"),
}


def _error_class(ev: CriterionEvaluation) -> tuple[str, str]:
    statuses = {c.status for c in ev.components}
    scopes = {c.scope for c in ev.components if c.status in ("taught", "partial", "contradicted")}
    support = ev.source_support.status if ev.source_support else ""
    if "contradicted" in statuses or support == "contradicted":
        return "clinical", "factual_error"
    if support == "unsupported_after_search":
        return "evidence", "unsupported_recommendation"
    if scopes & {"broader", "different"} or support == "narrower_than_draft":
        return "writing", "lost_qualification"
    return "writing", "unclassified"


def _gap_question(criterion: Criterion | None, ev: CriterionEvaluation) -> str:
    """A searchable question in the contract author's own words: the frozen
    statement, its scope, and the components found unsupported."""
    if criterion is None:
        return f"What evidence supports the obligation {ev.criterion_id}?"
    scope = "; ".join(v for v in (criterion.scope.population, criterion.scope.setting, criterion.scope.timing,
                                  criterion.scope.other) if v)
    return f"What evidence supports: {criterion.statement}" + (f" (scope: {scope})" if scope else "") + "?"


def fold_into_record(record, evaluation: CriteriaEvaluation, criteria_set: CriteriaSet | None = None):
    """The record as the evaluation permits. Only ever narrows.

    * a finding conclusion with no blocking model issue linked gets ONE typed
      issue synthesized from its validated leaves (grounded in the criterion,
      its components and the code-rendered passages) — never for an
      unresolved, ambiguous or satisfied criterion;
    * an uncertified evaluation forces `publication_allowed` false; a
      publishable verdict becomes `pass_with_revisions` / `fail` /
      `research_required` when findings stand, and `human_review_required`
      when only verifier or contract uncertainty stands;
    * the evaluation is stored on the record, inside its digest.
    """
    from wmed.models.run import (
        PUBLISHABLE_VERDICTS,
        FindingClass,
        IssueType,
        Verdict,
        VerifierIssue,
    )

    overrides: list[str] = []
    criteria_by_id = criteria_set.by_id() if criteria_set is not None else {}
    issues = list(record.issues)
    by_id = {i.issue_id: i for i in issues}
    used = set(by_id)
    errors = {"critical": list(record.critical_errors), "major": list(record.major_errors)}
    n = 0
    for ev in evaluation.criteria:
        if ev.conclusion not in FINDING_CONCLUSIONS:
            continue
        linked_blocking = [i for i in ev.issue_ids if i in by_id and by_id[i].blocks_acceptance]
        named_blocking = [i.issue_id for i in issues if ev.criterion_id in (i.unit_ids or []) and i.blocks_acceptance]
        if linked_blocking or named_blocking:
            ev.issue_ids = sorted(set(ev.issue_ids) | set(linked_blocking) | set(named_blocking))
            continue
        itype, fclass = _ISSUE_FOR.get(ev.conclusion) or _error_class(ev)
        n += 1
        new_id = f"C{n:02d}"
        while new_id in used:
            n += 1
            new_id = f"C{n:02d}"
        used.add(new_id)
        parts = [f"{c.component_id}: {c.status} ({c.justification.strip()})" for c in ev.components
                 if c.status != "taught" or ev.conclusion is not Conclusion.ARTICLE_GAP]
        where = sorted({q.get("section", "") for c in ev.components for q in c.draft_evidence if q.get("section")})
        description = (
            f"criterion {ev.criterion_id} — {ev.conclusion.value}: {ev.derivation}. "
            + ("Components: " + "; ".join(parts) if parts else "")
        ).strip()
        issue = VerifierIssue(
            issue_id=new_id,
            issue_type=IssueType(itype),
            severity="major",
            description=description,
            location=", ".join(where) or None,
            related_claim_ids=list(ev.source_support.claim_ids) if ev.source_support else [],
            finding_class=FindingClass(fclass),
            requirement_id=ev.requirement_id,
            unit_ids=[ev.criterion_id],
            suggested_gap_question=(
                _gap_question(criteria_by_id.get(ev.criterion_id), ev) if ev.conclusion is Conclusion.EVIDENCE_GAP else None
            ),
        )
        issues.append(issue)
        by_id[new_id] = issue
        errors["major"].append(description)
        ev.issue_ids = [*ev.issue_ids, new_id]
        overrides.append(f"{ev.criterion_id}: {ev.conclusion.value} -> typed finding {new_id} synthesized from validated leaves")
    evaluation.finding_criterion_ids = [e.criterion_id for e in evaluation.criteria if e.conclusion in FINDING_CONCLUSIONS]
    updates: dict = {
        "issues": issues,
        "critical_errors": errors["critical"],
        "major_errors": errors["major"],
        "criteria_evaluation": json.loads(evaluation.model_dump_json()),
    }
    verdict = record.verdict
    blocking = [i for i in issues if i.blocks_acceptance]
    if not evaluation.certified:
        if record.publication_allowed:
            overrides.append(
                "publication_allowed forced False (criteria evaluation not certified: "
                + ", ".join(f"{k} {v}" for k, v in sorted(evaluation.counts.items()))
                + (f"; {evaluation.run_validity}" if evaluation.run_validity != "valid" else "")
                + ")"
            )
        updates["publication_allowed"] = False
        if verdict in PUBLISHABLE_VERDICTS or (verdict is Verdict.PASS_WITH_REVISIONS and not blocking):
            if not blocking:
                new = Verdict.HUMAN_REVIEW_REQUIRED
            elif any(i.severity == "critical" for i in blocking):
                new = Verdict.FAIL
            elif all(i.needs_research for i in blocking):
                new = Verdict.RESEARCH_REQUIRED
            else:
                new = Verdict.PASS_WITH_REVISIONS
            if new is not verdict:
                updates["verdict"] = new
                overrides.append(f"verdict {verdict.value} -> {new.value} (criteria evaluation)")
    for problem in evaluation.structural_problems[:6]:
        overrides.append(f"criteria run structurally incomplete: {problem}")
    if evaluation.unresolved_criterion_ids:
        overrides.append(
            f"{len(evaluation.unresolved_criterion_ids)} criterion/criteria UNRESOLVED (verifier attention, not "
            "article repair): " + ", ".join(evaluation.unresolved_criterion_ids[:6])
        )
    if evaluation.contract_ambiguity_ids:
        overrides.append(
            f"{len(evaluation.contract_ambiguity_ids)} contract ambiguity(ies) (contract clarification, not article "
            "repair): " + ", ".join(evaluation.contract_ambiguity_ids[:6])
        )
    return record.model_copy(update=updates), overrides


# -------------------------------------------------------------- post-process


def invalid_run_record(topic_id: str, reason: str):
    """The record written for a response that could not be read at all. It
    carries NO finding: a verifier failure is not an article defect."""
    from wmed.models.run import Verdict, VerificationRecord

    return VerificationRecord(
        topic_id=topic_id, verdict=Verdict.HUMAN_REVIEW_REQUIRED, publication_allowed=False,
        numeric_claims_verified=False, references_verified=False, guideline_currency_verified=False,
    ), reason


def postprocess_criteria_response(
    raw,
    *,
    topic_id: str,
    candidate: str,
    packet,
    corpus: str,
    criteria_set: CriteriaSet,
    identity: dict,
    attention_units=None,
    contract=None,
):
    """Everything deterministic that happens to a criteria-engine answer.
    Separate from the call, so a stored raw response replays through exactly
    this logic at no cost."""
    from wmed.models.run import VerificationRecord, assign_issue_ids
    from wmed.verification.verifier import (
        VerifierOutcome,
        aggregate_matrix,
        apply_deterministic_overrides_detailed,
        contract_remedy_problems,
        narrow_by_matrix,
    )

    attention_units = list(attention_units or [])
    ctx = ValidationContext.build(criteria_set, candidate, corpus, packet)
    overrides: list[str] = []
    try:
        if not isinstance(raw, dict):
            raise TypeError(f"response is {type(raw).__name__}, not an object")
        record = VerificationRecord.model_validate({k: v for k, v in raw.items()
                                                    if k not in ("criterion_results", "unit_dispositions")})
    except (ValueError, TypeError) as exc:
        record, why = invalid_run_record(topic_id, str(exc).splitlines()[0][:200])
        evaluation = evaluate_criteria([], [], ctx, identity)
        evaluation.run_validity = "unparseable"
        evaluation.structural_problems.insert(0, f"response did not validate as a verification record: {why}")
        _summarize(evaluation)
        record, notes = fold_into_record(record, evaluation, criteria_set)
        overrides.append(f"verifier response unparseable ({why}); no finding recorded — verification incomplete")
        overrides.extend(notes)
        return VerifierOutcome(record=record, deterministic_overrides=overrides,
                               raw_response=raw if isinstance(raw, dict) else {"response": raw})
    record = assign_issue_ids(record)
    if attention_units:
        record, notes = aggregate_matrix(record, attention_units, raw.get("unit_dispositions"))
        overrides.extend(notes)
    evaluation = evaluate_criteria(raw.get("criterion_results"), record.issues, ctx, identity)
    record, notes = fold_into_record(record, evaluation, criteria_set)
    overrides.extend(notes)
    record, det, reconciliation = apply_deterministic_overrides_detailed(record, candidate, packet, topic_id)
    overrides.extend(det)
    record, narrowed = narrow_by_matrix(record)
    overrides.extend(narrowed)
    overrides.extend(contract_remedy_problems(record, contract))
    return VerifierOutcome(
        record=record, deterministic_overrides=overrides, raw_response=raw,
        dimension_reconciliation=reconciliation, units=attention_units,
    )


def rests_in_verification_pending(record) -> bool:
    """True when a criteria-engine record is uncertified ONLY because of
    verifier or contract uncertainty — no blocking finding stands. Such a run
    is not an article failure: `wmed verify` leaves the topic in
    `verification_pending` (automation reads that as NEEDS_HUMAN) instead of
    FAILED, quarantine or the reviser."""
    ce = getattr(record, "criteria_evaluation", None)
    if not ce:
        return False
    if record.publication_allowed:
        return False
    if any(i.blocks_acceptance for i in record.issues) or record.critical_errors:
        return False
    return not CriteriaEvaluation.model_validate(ce).certified


def operation_names() -> list[str]:
    return [o.value for o in Operation]


# ------------------------------------------------------- capacity and cost

#: Conservative characters-per-token for the capacity preflight. Real
#: helicopter-hems input measured ~4.2; a lower figure OVER-estimates tokens,
#: which is the safe direction for a refusal threshold and a cost bound.
CHARS_PER_TOKEN_ESTIMATE = 3.5


def request_capacity(request: CriteriaRequest, *, max_input_tokens: int, max_output_tokens: int,
                     model: str, pricing=None) -> dict:
    """Estimated size and cost of one call, BEFORE it is made.

    An ESTIMATE, not a bound: tokens are characters / CHARS_PER_TOKEN_ESTIMATE
    (no tokenizer for the model is available offline). Input is priced at the
    cache-write rate when the model has one (the rate GPT-5.6 routes have
    billed verifier inputs at) and output at the full cap; provider transport
    retries are not included. `within_capacity` false means the call must not
    be sent: nothing is ever truncated to fit. Paid evaluation schedules use
    `criteria_schedule.reserve_for`, which also counts transport attempts."""
    chars = len(request.instructions) + len(request.input_text) + len(json.dumps(request.schema_))
    est_tokens = int(chars / CHARS_PER_TOKEN_ESTIMATE) + 1
    out = {
        "chars": chars,
        "estimated_input_tokens": est_tokens,
        "chars_per_token_assumed": CHARS_PER_TOKEN_ESTIMATE,
        "max_input_tokens": max_input_tokens,
        "within_capacity": est_tokens <= max_input_tokens,
        "max_output_tokens": max_output_tokens,
        "model": model,
        "estimated_usd": None,
        "cost_basis": "estimate",
        "priced": False,
    }
    price = getattr(pricing, "models", {}).get(model) if pricing is not None else None
    if price is not None:
        in_rate = getattr(price, "cache_write_input_per_million", None) or price.input_per_million
        worst = est_tokens / 1e6 * in_rate + max_output_tokens / 1e6 * price.output_per_million
        out.update(estimated_usd=round(worst, 4), priced=True, input_rate_per_million=in_rate,
                   output_rate_per_million=price.output_per_million)
    return out


# ---------------------------------------------------------------- reports


def render_evaluation_report(evaluation: CriteriaEvaluation, *, title: str = "Criteria verification") -> str:
    """A human-readable report: per criterion, the conclusion code derived,
    the route, the model's leaf decisions and the code-rendered passages.
    Unresolved results say they are verifier failures, not article defects."""
    lines = [
        f"# {title}",
        "",
        (
            f"engine {evaluation.engine_version}; run {evaluation.run_validity}; "
            f"certified: **{'yes' if evaluation.certified else 'no'}**"
        ),
        "",
        "conclusions: " + ", ".join(f"{k} {v}" for k, v in sorted(evaluation.counts.items())),
        "",
    ]
    if evaluation.structural_problems:
        lines += ["## Structural problems (verification incomplete)", ""]
        lines += [f"- {p}" for p in evaluation.structural_problems]
        lines.append("")
    labels = {
        Conclusion.UNRESOLVED: "UNRESOLVED — verifier attention; NOT an article defect",
        Conclusion.CONTRACT_AMBIGUITY: "CONTRACT AMBIGUITY — contract author; NOT an article defect",
        Conclusion.OPTIONAL_OMISSION: "optional content not taught — allowed",
    }
    for ev in evaluation.criteria:
        lines.append(f"## `{ev.criterion_id}` — {labels.get(ev.conclusion, ev.conclusion.value)}")
        lines.append(f"route: {ev.routed_action.value}; {ev.applicability}; {ev.operation}; {ev.derivation}")
        if ev.issue_ids:
            lines.append(f"findings: {', '.join(ev.issue_ids)}")
        for reason in ev.validation_reasons:
            lines.append(f"- validation: {reason}")
        for c in ev.components:
            lines.append(f"- component `{c.component_id}`: {c.status} / scope {c.scope} — {c.justification}")
            for q in c.draft_evidence:
                text = (q.get("text") or q.get("error", "")).replace("\n", " ")
                lines.append(f"  - draft {q['passage_id']} ({q.get('section', '')}): \"{text[:300]}\"")
        if ev.source_support is not None:
            s = ev.source_support
            lines.append(f"- source support: {s.status} — {s.justification}"
                         + (f" (claims {', '.join(s.claim_ids)})" if s.claim_ids else ""))
            for q in s.source_evidence:
                text = (q.get("text") or q.get("error", "")).replace("\n", " ")
                lines.append(f"  - source {q['passage_id']} [{q.get('source_id', '?')}]: \"{text[:300]}\"")
        lines.append("")
    return "\n".join(lines)
