"""Independent adversarial verifier (spec §21).

Runs in a FRESH context: it receives only the draft, the evidence packet, and
the frozen corpus — none of the writer's conversation. Its output is a
machine-readable VerificationRecord, and deterministic post-checks then
OVERRIDE the model wherever code can know better (citation resolution, verdict
consistency). The model can lower trust; it can never raise it past the code.
"""

from __future__ import annotations

import hashlib
import json
from enum import Enum

from pydantic import BaseModel, Field

from wmed.costing import StageUsage
from wmed.models.evidence import EvidencePacket
from wmed.models.run import (
    NON_BLOCKING_FINDING_CLASSES,
    PUBLISHABLE_VERDICTS,
    FindingClass,
    IssueType,
    Verdict,
    VerificationRecord,
    assign_issue_ids,
)
from wmed.prompting import CORPUS_HEADER, packet_prompt_json
from wmed.verification.units import (
    BLOCKING_STATES,
    FAILING_STATES,
    MATRIX_SCHEMA_VERSION,
    STATE_SEVERITY,
    DispositionState,
    UnitKind,
    VerificationMatrix,
    VerificationUnit,
    check_completeness,
    contract_units,
    parse_dispositions,
    render_unit_checklist,
    units_digest,
)
from wmed.writing.writer import draft_citations

#: The verdicts the verifier may choose between. `research_required` was added
#: in Phase E, once the gap loop existed to receive it — a verdict nothing can
#: route is worse than no verdict.
ACTIVE_VERDICTS = [
    "pass",
    "pass_with_corrections",
    "pass_with_revisions",
    "fail",
    "human_review_required",
    "research_required",
]

#: Issue types the verifier may tag a finding with (§14). These decide ROUTING:
#: writing/citation problems go to the reviser, evidence/research_gap problems
#: go back to the evidence-gap loop.
#: Finding classes the verifier may tag a finding with (Stage 3). These decide
#: ACCEPTANCE: only the four editorial ones let a finished chapter through, and
#: anything the verifier fails to classify blocks.
ACTIVE_FINDING_CLASSES = [
    "factual_error",
    "unsupported_recommendation",
    "numeric_discrepancy",
    "citation_misattribution",
    "omitted_contraindication",
    "epistemic_overstatement",
    "lost_qualification",
    "missing_contract_concept",
    "evidence_inadequate",
    "stylistic_preference",
    "out_of_contract_depth",
    "newer_review_preference",
    "citation_placement_unambiguous",
    "unclassified",
]

ACTIVE_ISSUE_TYPES = [
    "writing",
    "evidence",
    "clinical",
    "citation",
    "research_gap",
    "contract_challenge",
]

_VERIFIER_SCHEMA = {
    "type": "object",
    "properties": {
        "topic_id": {"type": "string"},
        "verdict": {
            "type": "string",
            "enum": ACTIVE_VERDICTS,
        },
        "critical_errors": {"type": "array", "items": {"type": "string"}},
        "major_errors": {"type": "array", "items": {"type": "string"}},
        "minor_errors": {"type": "array", "items": {"type": "string"}},
        "numeric_claims_verified": {"type": "boolean"},
        "references_verified": {"type": "boolean"},
        "guideline_currency_verified": {"type": "boolean"},
        "publication_allowed": {"type": "boolean"},
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "issue_type": {"type": "string", "enum": ACTIVE_ISSUE_TYPES},
                    "severity": {"type": "string", "enum": ["critical", "major", "minor"]},
                    "description": {"type": "string"},
                    "location": {"type": "string"},
                    "related_claim_ids": {"type": "array", "items": {"type": "string"}},
                    "suggested_gap_question": {"type": "string"},
                    "finding_class": {"type": "string", "enum": ACTIVE_FINDING_CLASSES},
                    "why_material": {"type": "string"},
                    "why_not_already_covered": {"type": "string"},
                    "evidence_needed": {"type": "string"},
                },
                "required": ["issue_type", "severity", "description", "finding_class"],
            },
        },
    },
    "required": [
        "topic_id",
        "verdict",
        "critical_errors",
        "major_errors",
        "minor_errors",
        "numeric_claims_verified",
        "references_verified",
        "guideline_currency_verified",
        "publication_allowed",
        "issues",
    ],
}


class ReconciliationStatus(str, Enum):
    #: TRUE, and no blocking finding of the dimension's kind stands.
    CONSISTENT_TRUE = "consistent_true"
    #: FALSE, explained by at least one BLOCKING finding of its kind.
    FALSE_EXPLAINED_BY_BLOCKING = "false_explained_by_blocking"
    #: FALSE, and the only findings of its kind are minor or advisory. The
    #: boolean is explained — it is not "unexplained" — but what explains it
    #: does not block; acceptance may reconcile the dimension deterministically
    #: (`acceptance.derive_reference_resolution`) once those findings are
    #: terminally dispositioned. The boolean itself is never raised here.
    FALSE_EXPLAINED_BY_NON_BLOCKING = "false_explained_by_non_blocking"
    #: TRUE beside a blocking finding of its kind: narrowed to FALSE.
    NARROWED_BY_BLOCKING = "narrowed_by_blocking"
    #: FALSE with no finding of its kind at all. Still blocks.
    UNEXPLAINED_FALSE = "unexplained_false"


class DimensionReconciliation(BaseModel):
    dimension: str
    model_value: bool
    final_value: bool
    status: ReconciliationStatus
    #: Findings of the dimension's kind, blocking ones first.
    blocking_issue_ids: list[str] = Field(default_factory=list)
    non_blocking_issue_ids: list[str] = Field(default_factory=list)
    #: True when the dimension was narrowed by an issue TYPE that does not
    #: speak to it precisely (a clinical coverage finding narrowing
    #: `numeric_claims_verified`). Conservative and kept, but named, so a
    #: report does not read "numeric false" as "a number is wrong".
    conservative: bool = False


class VerifierOutcome(BaseModel):
    record: VerificationRecord
    usage: list[StageUsage] = Field(default_factory=list)
    deterministic_overrides: list[str] = Field(default_factory=list)
    #: The model's own JSON, exactly as it answered, BEFORE ids were minted
    #: and before any deterministic override touched a boolean (backlog item
    #: 22). Kept separate so "what the model said" and "what we concluded"
    #: can never be confused for one another, and so an override can be
    #: audited against the thing it overrode.
    raw_response: dict = Field(default_factory=dict)
    #: How each verification boolean relates to the typed findings beside it
    #: (verifier-stability review 2026-09-15). Typed, so a report never has
    #: to parse an override sentence to learn why a dimension is false.
    dimension_reconciliation: list[DimensionReconciliation] = Field(default_factory=list)
    #: sha256 of the exact bytes sent: instructions, input and schema. The
    #: template digest alone (`prompt_sha256`) cannot show two passes read
    #: the same prompt; these can.
    instructions_sha256: str = ""
    input_sha256: str = ""
    schema_sha256: str = ""
    #: The verification units this run was asked to dispose of.
    units: list[VerificationUnit] = Field(default_factory=list)


#: Which verification dimension each issue type speaks to (backlog item 30).
#: A dimension reported TRUE while an unresolved finding of its own kind
#: stands is a contradiction, and the contradiction is resolved by narrowing
#: the boolean — never by ignoring the finding.
DIMENSION_ISSUE_TYPES: dict[str, frozenset] = {
    "references_verified": frozenset({IssueType.CITATION}),
    "numeric_claims_verified": frozenset({IssueType.CLINICAL, IssueType.EVIDENCE}),
}

#: Finding classes that speak to a dimension PRECISELY, whatever issue type
#: the model attached. A `numeric_discrepancy` is a numeric finding even when
#: typed `writing`; a `citation_misattribution` is a reference finding even
#: when typed `clinical`.
DIMENSION_FINDING_CLASSES: dict[str, frozenset] = {
    "references_verified": frozenset(
        {FindingClass.CITATION_MISATTRIBUTION, FindingClass.CITATION_PLACEMENT_UNAMBIGUOUS}
    ),
    "numeric_claims_verified": frozenset({FindingClass.NUMERIC_DISCREPANCY}),
}


def _speaks_to(issue, dimension: str) -> tuple[bool, bool]:
    """(relates, precisely) — whether a finding speaks to a dimension, and
    whether it does so by its class rather than only by a broad issue type."""
    precise = issue.finding_class in DIMENSION_FINDING_CLASSES[dimension]
    by_type = issue.issue_type in DIMENSION_ISSUE_TYPES[dimension]
    return precise or by_type, precise


def apply_deterministic_overrides(
    record: VerificationRecord, draft_markdown: str, packet: EvidencePacket, topic_id: str
) -> tuple[VerificationRecord, list[str]]:
    merged, overrides, _ = apply_deterministic_overrides_detailed(
        record, draft_markdown, packet, topic_id
    )
    return merged, overrides


def apply_deterministic_overrides_detailed(
    record: VerificationRecord, draft_markdown: str, packet: EvidencePacket, topic_id: str
) -> tuple[VerificationRecord, list[str], list[DimensionReconciliation]]:
    """`apply_deterministic_overrides`, plus the typed dimension reconciliation."""
    overrides: list[str] = []
    updates: dict = {}

    if record.topic_id != topic_id:
        updates["topic_id"] = topic_id
        overrides.append(f"verifier reported topic_id {record.topic_id!r}; corrected")

    packet_ids = {s.source_id for s in packet.sources}
    unknown = sorted(set(draft_citations(draft_markdown)) - packet_ids)
    if unknown and record.references_verified:
        updates["references_verified"] = False
        updates["critical_errors"] = [
            *record.critical_errors,
            f"draft cites sources absent from evidence packet: {', '.join(unknown)}",
        ]
        overrides.append("references_verified forced False (unknown citations in draft)")

    # The structured clinical summary is checked in code against the packet
    # the verifier was handed; a block that fails is a CRITICAL error whatever
    # the model concluded, because the failure is mechanical (an unbound claim,
    # an uncovered dose, a retired regimen) and no reading can excuse it.
    from wmed.publication.identity import split_frontmatter
    from wmed.publication.publish import clinical_summary_problems

    fm, body = split_frontmatter(draft_markdown)
    block_problems = clinical_summary_problems(fm, packet, body)
    if block_problems:
        updates["critical_errors"] = [
            *updates.get("critical_errors", record.critical_errors),
            *(f"[clinical summary] {p}" for p in block_problems[:12]),
        ]
        overrides.append(
            f"{len(block_problems)} structured-summary defect(s) added as critical errors"
        )

    # SEVERITY POLICY for mechanical findings (backlog item 32), REVISED on
    # independent review. The first version capped a critical finding to
    # minor, and withdrew its free-text critical error, whenever the model
    # labelled it with an advisory finding_class. But the class is the
    # model's own label: a clinical dose error typed
    # citation_placement_unambiguous would have had its critical error
    # removed and publication_allowed left open — publishing on an LLM's
    # word, which CLAUDE.md forbids, and the same thing acceptance already
    # refuses ("a critical is a critical; no class waves one through").
    #
    # Code may only ever NARROW publication. So nothing is capped and nothing
    # is withdrawn. The conflict is RECORDED, so a human can adjudicate a
    # genuine citation-order nit through the existing adjudication path
    # rather than the verifier waiving it silently.
    for issue in record.issues:
        if issue.finding_class in NON_BLOCKING_FINDING_CLASSES and issue.severity == "critical":
            overrides.append(
                f"{issue.issue_id or issue.issue_type.value}: reported critical but typed "
                f"{issue.finding_class.value}, a class advisory by policy — severity LEFT "
                "critical; a model label cannot waive a critical error. Adjudicate if it is "
                "a genuine mechanical nit."
            )

    merged = record.model_copy(update=updates)

    # DIMENSION RECONCILIATION (item 30; corrected by the verifier-stability
    # review 2026-09-15). A boolean is the model's summary of its own
    # findings, and the two disagreed in both directions: a dimension reported
    # TRUE beside an unresolved finding of exactly that kind, and a dimension
    # reported FALSE with nothing at all to point at. The first is narrowed,
    # which is the only safe direction; the second is recorded as unexplained
    # rather than quietly believed or quietly waived.
    #
    # THE DEFECT THIS REPLACES: only BLOCKING findings were consulted in both
    # directions, so helicopter-hems pass 5 — references FALSE beside a minor
    # `citation_placement_unambiguous` citation finding — was labelled
    # "UNEXPLAINED". The FALSE was explained; what explained it simply does not
    # block. Blocking findings still decide narrowing; ANY finding of the
    # dimension's kind now explains a FALSE, and the typed status says which.
    reconciliation: list[DimensionReconciliation] = []
    dim_updates: dict = {}
    for dimension, types in DIMENSION_ISSUE_TYPES.items():
        blocking_ids: list[str] = []
        advisory_ids: list[str] = []
        imprecise_only = True
        for i in merged.issues:
            relates, precise = _speaks_to(i, dimension)
            if not relates:
                continue
            if i.blocks_acceptance:
                blocking_ids.append(i.issue_id or "?")
                imprecise_only = imprecise_only and not precise
            else:
                advisory_ids.append(i.issue_id or "?")
        value = getattr(merged, dimension)
        label = "/".join(sorted(t.value for t in types))
        if value and blocking_ids:
            dim_updates[dimension] = False
            status = ReconciliationStatus.NARROWED_BY_BLOCKING
            overrides.append(
                f"{dimension} forced False: {len(blocking_ids)} unresolved "
                f"{label} finding(s) ({', '.join(blocking_ids[:4])}) contradict it"
            )
        elif value:
            status = ReconciliationStatus.CONSISTENT_TRUE
        elif blocking_ids:
            status = ReconciliationStatus.FALSE_EXPLAINED_BY_BLOCKING
        elif advisory_ids:
            status = ReconciliationStatus.FALSE_EXPLAINED_BY_NON_BLOCKING
            overrides.append(
                f"{dimension} reported False, explained only by non-blocking {label} "
                f"finding(s) ({', '.join(advisory_ids[:4])}) — not unexplained; it still "
                "blocks until those findings are dispositioned and the dimension is "
                "reconciled at acceptance"
            )
        else:
            status = ReconciliationStatus.UNEXPLAINED_FALSE
            overrides.append(
                f"{dimension} reported False with no {label} "
                "finding to explain it — UNEXPLAINED, not waived; it still blocks and needs a "
                "reason recorded before acceptance"
            )
        reconciliation.append(
            DimensionReconciliation(
                dimension=dimension,
                model_value=bool(getattr(record, dimension)),
                final_value=bool(dim_updates.get(dimension, value)),
                status=status,
                blocking_issue_ids=blocking_ids,
                non_blocking_issue_ids=advisory_ids,
                conservative=bool(blocking_ids) and imprecise_only,
            )
        )
    if dim_updates:
        merged = merged.model_copy(update=dim_updates)
    # Routing consistency. RESEARCH_REQUIRED sends the report back through
    # evidence gap closure — an expensive path — so the verifier must have
    # named at least one issue that more research could actually fix. A bare
    # verdict with only writing-class findings is a mis-route, and the ordinary
    # FAIL path (reviser or quarantine) is the correct destination.
    if merged.verdict is Verdict.RESEARCH_REQUIRED and not merged.research_issues:
        merged = merged.model_copy(update={"verdict": Verdict.FAIL})
        overrides.append(
            "verdict research_required -> fail (no evidence/research_gap issue "
            "was recorded; nothing for the gap loop to act on)"
        )

    # publication_allowed can only ever be narrowed by code, never widened.
    disallow_reasons = []
    if merged.verdict not in PUBLISHABLE_VERDICTS:
        disallow_reasons.append(f"verdict {merged.verdict.value}")
    if merged.critical_errors:
        disallow_reasons.append("critical errors present")
    # A blocking typed finding stops publication whatever verdict the model
    # chose (verifier-stability review 2026-09-15). The prompt already says
    # `pass` requires no major error; nothing in code enforced it, so a
    # `pass` beside a major coverage finding kept `publication_allowed` true
    # at verify time and relied on acceptance to catch it.
    blocking_typed = [i.issue_id or "?" for i in merged.issues if i.blocks_acceptance]
    if blocking_typed:
        disallow_reasons.append(f"blocking finding(s) {', '.join(blocking_typed[:4])}")
    if not (
        merged.numeric_claims_verified
        and merged.references_verified
        and merged.guideline_currency_verified
    ):
        disallow_reasons.append("a verification dimension failed")
    if disallow_reasons and merged.publication_allowed:
        merged = merged.model_copy(update={"publication_allowed": False})
        overrides.append(
            "publication_allowed forced False (" + "; ".join(disallow_reasons) + ")"
        )
    return merged, overrides, reconciliation


CONTRACT_HEADER = (
    "\n\n## Coverage contract for this topic\n"
    "The human-authored list of what this chapter must be able to explain, and "
    "with what kind of claim. A `missing_contract_concept` or "
    "`out_of_contract_depth` finding must name a requirement id from this "
    "list; a `contract_challenge` must say which requirement it believes is "
    "missing from it. A remedy that would need a claim type a requirement "
    "does not accept is not a remedy for that requirement.\n"
)


def render_contract(contract) -> str:
    """The contract as the verifier needs to read it (backlog item 31).

    The verifier was asked to judge `missing_contract_concept`,
    `out_of_contract_depth` and `contract_challenge` against a contract it
    was never shown. This renders the requirement ids, what each must
    explain, and — per concept group — the claim types and epistemic
    statuses that may satisfy it, so a proposed remedy can be checked against
    what the contract actually permits rather than guessed at.
    """
    if contract is None:
        return ""
    lines = [CONTRACT_HEADER]
    for req in getattr(contract, "requirements", []):
        lines.append(f"- requirement `{req.id}`: {req.must_explain}")
        for group in getattr(req, "required_groups", []) or []:
            kinds = ", ".join(k.value for k in group.accepted_claim_types)
            statuses = ", ".join(s.value for s in group.accepts)
            optional = " (optional — reported, never blocking)" if group.optional else ""
            lines.append(
                f"    - link `{group.name}`{optional}: satisfied by a {kinds} claim "
                f"with epistemic status {statuses}"
            )
    return "\n".join(lines) + "\n"


def contract_remedy_problems(record: VerificationRecord, contract) -> list[str]:
    """Contract findings that do not name a requirement the contract has.

    Reported, never silently dropped: a finding that names no requirement
    cannot be routed, and one that names a requirement the contract does not
    contain is about a different contract.
    """
    if contract is None:
        return []
    ids = {req.id for req in getattr(contract, "requirements", [])}
    out: list[str] = []
    for issue in record.issues:
        if issue.finding_class not in (
            FindingClass.MISSING_CONTRACT_CONCEPT,
            FindingClass.OUT_OF_CONTRACT_DEPTH,
        ):
            continue
        if issue.requirement_id in ids:
            continue
        text = f"{issue.description} {issue.location or ''}"
        if not any(rid in text for rid in ids):
            out.append(
                f"{issue.issue_id or issue.issue_type.value}: a "
                f"{issue.finding_class.value} finding that names no requirement id from this "
                f"topic's contract ({', '.join(sorted(ids)) or 'none declared'})"
            )
    return out


def verifier_schema(units: list[VerificationUnit] | None = None) -> dict:
    """The structured-output schema for one verifier call.

    Without units it is exactly the historical schema plus the three optional
    issue fields. With units, `unit_dispositions` is REQUIRED: the schema
    itself no longer admits an answer that does not claim to have disposed of
    the checklist (the completeness check then verifies that it actually
    did — a non-strict schema is a request, not a guarantee).
    """
    schema = json.loads(json.dumps(_VERIFIER_SCHEMA))
    issue_props = schema["properties"]["issues"]["items"]["properties"]
    issue_props["issue_id"] = {"type": "string"}
    issue_props["requirement_id"] = {"type": "string"}
    issue_props["unit_ids"] = {"type": "array", "items": {"type": "string"}}
    if units:
        schema["properties"]["unit_dispositions"] = {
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
                    "support_quote": {"type": "string"},
                },
                "required": ["unit_id", "state"],
            },
        }
        schema["required"] = [*schema["required"], "unit_dispositions"]
    return schema


class VerifierRequest(BaseModel):
    """Exactly what one verifier call sends. Built by ONE function so the
    production path and the reproducibility harness cannot drift apart."""

    instructions: str
    input_text: str
    schema_: dict = Field(alias="schema")
    units: list[VerificationUnit] = Field(default_factory=list)

    model_config = {"populate_by_name": True}

    @property
    def digests(self) -> dict[str, str]:
        return {
            "instructions_sha256": hashlib.sha256(self.instructions.encode("utf-8")).hexdigest(),
            "input_sha256": hashlib.sha256(self.input_text.encode("utf-8")).hexdigest(),
            "schema_sha256": hashlib.sha256(
                json.dumps(self.schema_, sort_keys=True).encode("utf-8")
            ).hexdigest(),
        }


def build_verifier_request(
    topic_id: str,
    draft_markdown: str,
    packet: EvidencePacket,
    corpus_text: str,
    prompt_template: str,
    contract=None,
    units: list[VerificationUnit] | None = None,
    use_matrix: bool = True,
    scope_text: str = "",
    contract_text: str | None = None,
) -> VerifierRequest:
    """The verifier's instructions, input and schema.

    ``contract_text`` (D-14): the contract exactly as a frozen verification
    context rendered it; when None the contract object is rendered now
    (byte-identical for an unchanged contract).

    ``scope_text`` (§7) is the topic plan's frozen scope block; when empty the
    request is byte-for-byte the historical one, so no stored digest moves.

    `units` defaults to the contract's own units; pass the list explicitly to
    add deterministic-preflight attention units. `use_matrix=False` restores
    the historical free-form request byte-for-byte (kept for replaying legacy
    passes and for topics with no contract).
    """
    instructions = prompt_template.format(topic_id=topic_id)
    if units is None:
        units = contract_units(contract) if use_matrix else []
    if not use_matrix:
        units = []
    # Cache-friendly order (wmed.prompting): the packet and corpus — identical
    # across the verify -> revise -> re-verify loop of one run — come first;
    # the draft, which changes every revision, comes last. Same content as
    # before, nothing removed.
    # Cache-friendly order is preserved: the contract, like the packet and
    # the corpus, is identical across a verify -> revise -> re-verify loop,
    # so it sits with them ahead of the draft. The unit checklist follows the
    # draft: it is the last thing read before answering.
    input_text = (
        "## Evidence packet\n"
        + packet_prompt_json(packet)
        + CORPUS_HEADER
        + corpus_text
        + (render_contract(contract) if contract_text is None else contract_text)
        + (("\n\n" + scope_text) if scope_text else "")
        + "\n\n## Draft under review\n"
        + draft_markdown
        + render_unit_checklist(units)
    )
    schema = verifier_schema(units) if use_matrix else _VERIFIER_SCHEMA
    return VerifierRequest(
        instructions=instructions, input_text=input_text, schema=schema, units=units
    )


#: Absence findings: the only classes an optional unit can make non-blocking.
#: A factual error, a misattributed citation or an unsupported recommendation
#: is a defect of what the chapter SAYS, optional topic or not.
_ABSENCE_CLASSES = frozenset({FindingClass.MISSING_CONTRACT_CONCEPT, FindingClass.EVIDENCE_INADEQUATE})


def aggregate_matrix(
    record: VerificationRecord,
    units: list[VerificationUnit],
    raw_dispositions,
    *,
    draft_markdown: str | None = None,
    packet: EvidencePacket | None = None,
) -> tuple[VerificationRecord, list[str]]:
    """Fold the model's unit dispositions into the record, deterministically.

    1. validate each disposition; check completeness against the REQUIRED
       units (never against what the model chose to return);
    2. a failing unit the model left without a typed finding gets one
       synthesized, blocking by construction, so a failure cannot exist only
       as a matrix cell that no acceptance step reads;
    3. every contract-unit PASS must carry a support quote that code can
       verify against the draft (`wmed.verification.support`); a PASS that
       fails is not certified — blocking, with a synthesized finding —
       unless the unit is optional (tuning cycle v2);
    4. OPTIONALITY: no state of an optional unit blocks, and an absence
       finding whose every unit is optional is reclassified
       `optional_contract_content` (advisory). Automatic facet derivation
       can never make contract content the author marked optional into a
       publication requirement;
    5. the matrix is stored on the record, inside its digest.

    Verdict and publication narrowing happens in `narrow_by_matrix`, after
    the ordinary deterministic overrides, so neither can undo the other.
    """
    from wmed.models.run import VerifierIssue

    overrides: list[str] = []
    dispositions, malformed = parse_dispositions(raw_dispositions)
    by_id = {u.unit_id: u for u in units}
    optional_ids = {u.unit_id for u in units if u.optional}
    issues = list(record.issues)
    # Optional content: an absence finding about optional units only is
    # advisory. Done BEFORE completeness, so such a finding can neither
    # contradict a pass nor count as blocking.
    for n_issue, issue in enumerate(issues):
        if (
            issue.unit_ids
            and all(uid in optional_ids for uid in issue.unit_ids)
            and issue.finding_class in _ABSENCE_CLASSES
            and issue.severity != "minor"
        ):
            issues[n_issue] = issue.model_copy(update={"finding_class": FindingClass.OPTIONAL_CONTRACT_CONTENT})
            overrides.append(
                f"{issue.issue_id}: {issue.finding_class.value} -> optional_contract_content (every unit "
                "it names is optional contract content: " + ", ".join(issue.unit_ids[:4]) + ")"
            )
    completeness = check_completeness(units, dispositions, issues, malformed)
    # PASS evidence (only when the draft is at hand: replaying a legacy answer
    # without one keeps the historical behaviour).
    if draft_markdown is not None:
        from wmed.verification.support import DraftIndex, check_pass_support
        from wmed.verification.unit_cache import section_digests

        index = DraftIndex.build(draft_markdown)
        sections = section_digests(draft_markdown)
        claim_ids = None
        if packet is not None:
            claim_ids = (
                {c.id for c in packet.claims}
                | {c.claim_id for c in packet.numeric_claims}
                | {c.id for c in packet.mechanistic_claims}
            )
        for d in dispositions:
            unit = by_id.get(d.unit_id)
            if unit is None or unit.kind is UnitKind.ATTENTION or d.state is not DispositionState.PASS:
                continue
            check = check_pass_support(unit, d, index, sections, claim_ids)
            if not check.valid:
                completeness.pass_rejected[d.unit_id] = f"{check.category}: {check.reason}"
    errors = {
        "critical": list(record.critical_errors),
        "major": list(record.major_errors),
        "minor": list(record.minor_errors),
    }
    used = {i.issue_id for i in issues}
    n = 0
    for d in dispositions:
        rejected = d.unit_id in completeness.pass_rejected
        if not rejected and (d.unit_id not in completeness.failing_without_issue or d.state not in FAILING_STATES):
            continue
        unit = by_id[d.unit_id]
        n += 1
        new_id = f"M{n:02d}"
        while new_id in used:
            n += 1
            new_id = f"M{n:02d}"
        used.add(new_id)
        if rejected:
            n_new = new_id
            reason = completeness.pass_rejected[d.unit_id]
            description = (
                f"verification unit {d.unit_id} ({unit.text}) was disposed pass, but the pass could "
                f"not be certified — {reason}. A pass must quote the draft span that itself teaches "
                "the unit's concept."
            )
            fclass = (
                FindingClass.OPTIONAL_CONTRACT_CONTENT if unit.optional else FindingClass.UNCLASSIFIED
            )
            issues.append(
                VerifierIssue(
                    issue_id=n_new,
                    issue_type=IssueType.WRITING,
                    severity="major",
                    description=description,
                    location=", ".join(d.draft_sections) or None,
                    related_claim_ids=list(d.claim_ids),
                    finding_class=fclass,
                    requirement_id=unit.requirement_id,
                    unit_ids=[d.unit_id],
                )
            )
            errors["major"].append(description)
            d.issue_ids = [*d.issue_ids, n_new]
            continue
        severity = STATE_SEVERITY[d.state]
        if unit.optional and severity != "minor":
            # A failing optional unit with no typed finding: named, advisory.
            fclass_opt = FindingClass.OPTIONAL_CONTRACT_CONTENT
        else:
            fclass_opt = None
        if d.state is DispositionState.EVIDENCE_GAP:
            itype, fclass = IssueType.RESEARCH_GAP, FindingClass.EVIDENCE_INADEQUATE
        elif d.state is DispositionState.CONTRACT_GAP:
            itype, fclass = IssueType.CONTRACT_CHALLENGE, FindingClass.UNCLASSIFIED
        elif unit.kind is UnitKind.ATTENTION:
            itype, fclass = IssueType.CLINICAL, FindingClass.UNCLASSIFIED
        else:
            itype, fclass = IssueType.WRITING, FindingClass.MISSING_CONTRACT_CONCEPT
        if fclass_opt is not None:
            fclass = fclass_opt
        description = (
            f"verification unit {d.unit_id} ({unit.text}) disposed {d.state.value} with no "
            f"typed finding; synthesized so it cannot be lost. Verifier note: {d.note or '—'}"
        )
        issues.append(
            VerifierIssue(
                issue_id=new_id,
                issue_type=itype,
                severity=severity,
                description=description,
                location=", ".join(d.draft_sections) or None,
                related_claim_ids=list(d.claim_ids),
                finding_class=fclass,
                requirement_id=unit.requirement_id,
                unit_ids=[d.unit_id],
            )
        )
        errors[severity].append(description)
        d.issue_ids = [*d.issue_ids, new_id]
    if completeness.failing_without_issue:
        overrides.append(
            f"{len(completeness.failing_without_issue)} failing unit(s) carried no typed "
            "finding; blocking findings synthesized: "
            + ", ".join(completeness.failing_without_issue[:6])
        )
    if completeness.pass_rejected:
        overrides.append(
            f"{len(completeness.pass_rejected)} contract-unit pass(es) not certified (support quote, "
            "section, claim or lexical check); blocking findings synthesized: "
            + ", ".join(sorted(completeness.pass_rejected)[:6])
        )
    blocking = sorted(
        (
            {d.unit_id for d in dispositions if d.unit_id in by_id and d.state in BLOCKING_STATES}
            | set(completeness.pass_contradicted)
            | set(completeness.pass_rejected)
        )
        - optional_ids
    )
    optional_failing = sorted(
        d.unit_id for d in dispositions if d.unit_id in optional_ids and d.state in BLOCKING_STATES
    )
    if optional_failing:
        overrides.append(
            f"{len(optional_failing)} optional unit(s) disposed in a failing state do not block: "
            + ", ".join(optional_failing[:6])
        )
    if completeness.pass_contradicted:
        overrides.append(
            "unit(s) disposed pass/not_applicable while a blocking finding names them — the "
            "finding wins: " + ", ".join(completeness.pass_contradicted[:6])
        )
    if completeness.unknown_unit_ids:
        overrides.append(
            f"{len(completeness.unknown_unit_ids)} disposition(s) for unit ids the run did not "
            "require were ignored: " + ", ".join(completeness.unknown_unit_ids[:6])
        )
    matrix = VerificationMatrix(
        schema_version=MATRIX_SCHEMA_VERSION,
        units_sha256=units_digest(units),
        expected_unit_ids=[u.unit_id for u in units],
        dispositions=[d for d in dispositions if d.unit_id in by_id],
        completeness=completeness,
        complete=completeness.complete,
        blocking_unit_ids=blocking,
        optional_unit_ids=sorted(optional_ids),
    )
    merged = record.model_copy(
        update={
            "issues": issues,
            "critical_errors": errors["critical"],
            "major_errors": errors["major"],
            "minor_errors": errors["minor"],
            "verification_matrix": json.loads(matrix.model_dump_json()),
        }
    )
    return merged, overrides


def narrow_by_matrix(record: VerificationRecord) -> tuple[VerificationRecord, list[str]]:
    """Verdict and publication as the matrix permits. Only ever narrows.

    * An INCOMPLETE matrix is a verifier run that did not finish the
      acceptance test: no publishable verdict survives it (it becomes
      `human_review_required`) and publication is disallowed.
    * A complete matrix with blocking units cannot carry a publishable
      verdict: `fail` for a critical unit, `research_required` for an
      evidence gap the gap loop can act on, otherwise `pass_with_revisions`.
    """
    if record.verification_matrix is None:
        return record, []
    matrix = VerificationMatrix.model_validate(record.verification_matrix)
    overrides: list[str] = []
    updates: dict = {}
    verdict = record.verdict
    if not matrix.complete:
        c = matrix.completeness
        overrides.append(
            f"verification matrix INCOMPLETE: {len(c.missing_unit_ids)} of {c.expected} "
            f"required unit(s) undisposed, {len(c.duplicate_unit_ids)} duplicated, "
            f"{len(c.malformed)} malformed — this run is not an acceptance test"
        )
        if verdict in PUBLISHABLE_VERDICTS:
            updates["verdict"] = Verdict.HUMAN_REVIEW_REQUIRED
            overrides.append(
                f"verdict {verdict.value} -> human_review_required (incomplete verification matrix)"
            )
    elif matrix.blocking_unit_ids and verdict in PUBLISHABLE_VERDICTS:
        states = {d.state for d in matrix.dispositions if d.unit_id in matrix.blocking_unit_ids}
        if DispositionState.FAIL_CRITICAL in states:
            new = Verdict.FAIL
        elif DispositionState.EVIDENCE_GAP in states and record.research_issues:
            new = Verdict.RESEARCH_REQUIRED
        else:
            new = Verdict.PASS_WITH_REVISIONS
        updates["verdict"] = new
        overrides.append(
            f"verdict {verdict.value} -> {new.value}: {len(matrix.blocking_unit_ids)} blocking "
            "verification unit(s) (" + ", ".join(matrix.blocking_unit_ids[:4]) + ")"
        )
    if (not matrix.complete or matrix.blocking_unit_ids) and record.publication_allowed:
        updates["publication_allowed"] = False
        overrides.append(
            "publication_allowed forced False ("
            + ("incomplete verification matrix" if not matrix.complete else "blocking verification units")
            + ")"
        )
    return (record.model_copy(update=updates) if updates else record), overrides


def run_verifier(
    topic_id: str,
    draft_markdown: str,
    packet: EvidencePacket,
    corpus_text: str,
    client,
    model: str,
    prompt_template: str,
    max_output_tokens: int = 12_000,
    contract=None,
    units: list[VerificationUnit] | None = None,
    use_matrix: bool = True,
    scope_text: str = "",
    contract_text: str | None = None,
) -> VerifierOutcome:
    request = build_verifier_request(
        topic_id, draft_markdown, packet, corpus_text, prompt_template,
        contract=contract, units=units, use_matrix=use_matrix, scope_text=scope_text, contract_text=contract_text,
    )
    # Instructions stay static (the prompt template alone); everything
    # dynamic — the checklist included — lives in the input.
    instructions = request.instructions
    raw, usage = client.respond_json(
        model=model,
        instructions=instructions,
        input_text=request.input_text,
        max_output_tokens=max_output_tokens,
        schema_name="verification",
        schema=request.schema_,
    )
    outcome = postprocess_verifier_response(
        raw, topic_id=topic_id, draft_markdown=draft_markdown, packet=packet,
        contract=contract, units=request.units,
    )
    return outcome.model_copy(update={"usage": [usage], **request.digests})


def postprocess_verifier_response(
    raw,
    *,
    topic_id: str,
    draft_markdown: str,
    packet: EvidencePacket,
    contract=None,
    units: list[VerificationUnit] | None = None,
) -> VerifierOutcome:
    """Everything deterministic that happens to a verifier answer.

    Separate from the call so a stored raw response can be REPLAYED through
    exactly the production logic — the reproducibility harness and the
    helicopter-hems regression tests do this, at no cost.
    """
    record = VerificationRecord.model_validate(raw)
    # IDS AT INGESTION (item 22). Until 2026-09-12 `wmed verify` wrote the
    # record without them, so every on-disk verification carried
    # `"issue_id": ""` and the ids were minted later, differently, by each
    # reader. Minting here means the artifact and every consumer name the
    # same finding by the same id, and the content fingerprint that survives
    # across passes is assigned before anything can adjudicate it.
    record = assign_issue_ids(record)
    overrides: list[str] = []
    units = list(units or [])
    if units:
        raw_dispositions = raw.get("unit_dispositions") if isinstance(raw, dict) else None
        record, matrix_notes = aggregate_matrix(
            record, units, raw_dispositions, draft_markdown=draft_markdown, packet=packet
        )
        overrides.extend(matrix_notes)
    record, det, reconciliation = apply_deterministic_overrides_detailed(
        record, draft_markdown, packet, topic_id
    )
    overrides.extend(det)
    record, narrowed = narrow_by_matrix(record)
    overrides.extend(narrowed)
    overrides.extend(contract_remedy_problems(record, contract))
    return VerifierOutcome(
        record=record, deterministic_overrides=overrides,
        raw_response=raw if isinstance(raw, dict) else {"response": raw},
        dimension_reconciliation=reconciliation, units=units,
    )
