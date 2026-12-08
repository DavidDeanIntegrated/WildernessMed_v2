"""Contract preparation for the criteria verifier engine.

Pure and $0:

``prepare_criteria(contract, *, baseline=None, review=None)``
    Freeze a contract's AUTHORED criteria into a versioned, digested
    `CriteriaSet`, and report every `PreparationIssue` that makes the contract
    unfit to verify against. Three severities: BLOCKING (structurally
    incomplete), REVIEW (a named item a human must approve in a separate
    `CriteriaReview` record for this exact contract digest) and ADVISORY. A
    contract is eligible only when it is structurally complete AND no review
    item is pending; `wmed verify --engine criteria` refuses it otherwise,
    before any client is built, and never falls back to the legacy path.

``build_legacy_baseline(contracts, generated_on)``
    Runs the legacy prose parser (`wmed.verification.units.contract_units`)
    ONCE, at freeze time, and records its units per requirement together with
    a digest of the authored prose/structure they came from. For a topic in
    the baseline the FROZEN units — never a re-parse — are the obligations a
    migrated requirement's criteria must carry forward, so a parser change can
    no longer silently change eligibility or what a criteria contract must
    cover. Changing the authored obligation after freeze blocks until the
    topic is explicitly re-baselined (`wmed criteria-baseline --rebaseline`).

``migrate_contract(contract, baseline=None)``
    The legacy adapter: for every legacy unit (frozen when available), whether
    the authored criteria represent it, and PROPOSED criteria for a requirement
    that has none. A proposal is never an approved contract.

Topics absent from the baseline keep the pre-baseline behaviour (parser-based
correspondence, no review items) and carry an advisory saying so; see
`topic_not_baselined`.

What counts as lossless is mechanical: every legacy unit must be named by a
criterion's (or a component's) `covers_legacy` or by a reviewed
`legacy_resolutions` entry, every required group must own a criterion, and at
most one legacy facet may be carried by a criterion's statement rather than by
a component of its own, so grouping can never hide "sedation" behind
"analgesia".
"""

from __future__ import annotations

import hashlib
import json
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field, computed_field

from wmed.models.criteria import (
    CRITERIA_SCHEMA_VERSION,
    Applicability,
    AuthoredCriterion,
    CriteriaReview,
    CriteriaSet,
    Criterion,
    CriterionComponent,
    CriterionOrigin,
    LegacyBaseline,
    LegacyBaselineRequirement,
    LegacyBaselineUnit,
    Operation,
    SourceSupport,
)

#: The statement a proposal writes where only an author can state the
#: obligation. A contract carrying it is never eligible.
PLACEHOLDER_STATEMENT = "AUTHOR MUST STATE"

#: The committed legacy-unit baseline registry, relative to the repo root.
BASELINE_RELPATH = Path("curriculum/criteria/legacy-unit-baseline-v1.json")
#: Human review records, one per topic, relative to the repo root.
REVIEWS_RELDIR = Path("curriculum/criteria/reviews")


def parser_version() -> str:
    from wmed.verification.units import MATRIX_SCHEMA_VERSION

    return f"wmed.verification.units.contract_units/matrix-schema-{MATRIX_SCHEMA_VERSION}"


class IssueSeverity(str, Enum):
    BLOCKING = "blocking"
    ADVISORY = "advisory"
    #: Structurally acceptable, but a human must approve the named item
    #: (`review_item_id`) in a `CriteriaReview` for this contract digest.
    REVIEW = "review"


class PreparationIssue(BaseModel):
    kind: str
    severity: IssueSeverity = IssueSeverity.BLOCKING
    requirement_id: str = ""
    criterion_id: str = ""
    detail: str
    #: Stable id of a REVIEW item (`requirement:<req>`, `resolution:<req>:<unit>`,
    #: `requiredness:<criterion>`, `source_support:<criterion>`,
    #: `scope:<criterion>`, `component_coverage:<criterion>`). Empty otherwise.
    review_item_id: str = ""
    #: True when a matching `CriteriaReview` approved this REVIEW item.
    cleared: bool = False

    @property
    def blocking(self) -> bool:
        return self.severity is IssueSeverity.BLOCKING

    @property
    def review_pending(self) -> bool:
        return self.severity is IssueSeverity.REVIEW and not self.cleared


class PreparationResult(BaseModel):
    topic_id: str
    contract_sha256: str
    criteria_set: CriteriaSet | None = None
    issues: list[PreparationIssue] = Field(default_factory=list)
    #: Whether the topic is in the legacy baseline used (the frozen-unit regime).
    baselined: bool = False
    baseline_digest: str = ""
    #: requirement id -> "migrated" | "native". Recorded here, not on the frozen
    #: `Criterion`, so criteria definitions and digests are unchanged.
    requirement_basis: dict[str, str] = Field(default_factory=dict)

    @computed_field
    @property
    def structurally_complete(self) -> bool:
        return self.criteria_set is not None and not any(i.blocking for i in self.issues)

    @computed_field
    @property
    def review_pending(self) -> bool:
        return any(i.review_pending for i in self.issues)

    @computed_field
    @property
    def eligible(self) -> bool:
        return self.structurally_complete and not self.review_pending

    @property
    def blocking_issues(self) -> list[PreparationIssue]:
        return [i for i in self.issues if i.blocking]

    @property
    def pending_review_items(self) -> list[PreparationIssue]:
        return [i for i in self.issues if i.review_pending]

    @property
    def cleared_review_items(self) -> list[PreparationIssue]:
        return [i for i in self.issues if i.severity is IssueSeverity.REVIEW and i.cleared]


def contract_sha256(contract) -> str:
    """Canonical digest of the contract model: sorted-key JSON of its dump."""
    data = json.loads(contract.model_dump_json())
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode("utf-8")).hexdigest()


def _sha(*parts: str) -> str:
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()


def _norm(text: str) -> str:
    return " ".join((text or "").split())


def _effective_components(authored: AuthoredCriterion) -> list[CriterionComponent]:
    if authored.components:
        return list(authored.components)
    return [CriterionComponent(id="whole", text=authored.statement)]


def _basis(req) -> str:
    return getattr(req, "criteria_basis", "migrated") or "migrated"


# ------------------------------------------------------------ legacy baseline


def requirement_source_sha256(req) -> str:
    """Digest of the AUTHORED prose/structure legacy units are derived from:
    normalized `must_explain`, explicit `facets`, and each required group's
    name, optionality and concepts. Criteria are deliberately excluded:
    authoring criteria does not change the obligation."""
    body = {
        "must_explain": _norm(getattr(req, "must_explain", "")),
        "facets": [f for f in (_norm(x) for x in (getattr(req, "facets", None) or [])) if f],
        "required_groups": [
            {
                "name": g.name,
                "optional": bool(getattr(g, "optional", False)),
                "concepts": [_norm(c) for c in g.concepts],
            }
            for g in (getattr(req, "required_groups", None) or [])
        ],
    }
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _freeze_unit(u) -> LegacyBaselineUnit:
    return LegacyBaselineUnit(
        unit_id=u.unit_id, kind=u.kind.value, text=u.text, optional=u.optional,
        optional_basis=u.optional_basis, definition_sha256=u.definition_sha256,
    )


def _parser_units_by_requirement(contract) -> dict[str, list]:
    from wmed.verification.units import contract_units

    out: dict[str, list] = {}
    for u in contract_units(contract):
        out.setdefault(u.requirement_id, []).append(u)
    return out


def baseline_topic(contract) -> dict[str, LegacyBaselineRequirement]:
    """Freeze one contract's legacy units (the parser runs here, once).
    Native requirements have no lineage and are not baselined."""
    by_req = _parser_units_by_requirement(contract)
    return {
        req.id: LegacyBaselineRequirement(
            source_sha256=requirement_source_sha256(req),
            units=[_freeze_unit(u) for u in by_req.get(req.id, [])],
        )
        for req in (getattr(contract, "requirements", None) or [])
        if _basis(req) == "migrated"
    }


def empty_legacy_baseline() -> LegacyBaseline:
    return LegacyBaseline(parser_version=parser_version(), generated_on="")


def build_legacy_baseline(contracts: dict, generated_on: str) -> LegacyBaseline:
    return LegacyBaseline(
        parser_version=parser_version(),
        generated_on=generated_on,
        topics={tid: baseline_topic(contracts[tid]) for tid in sorted(contracts)},
    )


def load_legacy_baseline(path: Path) -> LegacyBaseline:
    return LegacyBaseline.model_validate_json(Path(path).read_text())


def dump_legacy_baseline(baseline: LegacyBaseline) -> str:
    return baseline.model_dump_json(indent=2) + "\n"


_DEFAULT_CACHE: dict[str, tuple[int, LegacyBaseline]] = {}


def default_legacy_baseline(root: Path | None = None) -> LegacyBaseline:
    """The committed registry under the repo root, or an empty baseline when
    there is no repo root or no registry file. A registry that exists but does
    not parse raises: it is never silently treated as empty."""
    if root is None:
        from wmed.paths import RootNotFoundError, find_root

        try:
            root = find_root()
        except RootNotFoundError:
            return empty_legacy_baseline()
    path = Path(root) / BASELINE_RELPATH
    try:
        mtime = path.stat().st_mtime_ns
    except OSError:
        return empty_legacy_baseline()
    cached = _DEFAULT_CACHE.get(str(path))
    if cached is not None and cached[0] == mtime:
        return cached[1]
    baseline = load_legacy_baseline(path)
    _DEFAULT_CACHE[str(path)] = (mtime, baseline)
    return baseline


def diff_baseline_topic(
    old: dict[str, LegacyBaselineRequirement] | None, new: dict[str, LegacyBaselineRequirement]
) -> list[str]:
    """Human-readable unit diff between two frozen versions of one topic."""
    old = old or {}
    lines: list[str] = []
    for rid in sorted(set(old) | set(new)):
        a, b = old.get(rid), new.get(rid)
        if a is None:
            lines.append(f"+ requirement {rid} ({len(b.units)} units)")
            lines.extend(f"  + {u.unit_id}: {u.text!r}{' (optional)' if u.optional else ''}" for u in b.units)
            continue
        if b is None:
            lines.append(f"- requirement {rid} ({len(a.units)} units)")
            continue
        if a.source_sha256 != b.source_sha256:
            lines.append(f"~ requirement {rid}: authored source changed")
        au = {u.unit_id: u for u in a.units}
        bu = {u.unit_id: u for u in b.units}
        for uid in [*au, *[x for x in bu if x not in au]]:
            x, y = au.get(uid), bu.get(uid)
            if y is None:
                lines.append(f"  - {uid}: {x.text!r}")
            elif x is None:
                lines.append(f"  + {uid}: {y.text!r}{' (optional)' if y.optional else ''}")
            elif x != y:
                what = []
                if x.text != y.text:
                    what.append(f"text {x.text!r} -> {y.text!r}")
                if (x.optional, x.optional_basis) != (y.optional, y.optional_basis):
                    what.append(f"optional {x.optional}/{x.optional_basis!r} -> {y.optional}/{y.optional_basis!r}")
                if x.definition_sha256 != y.definition_sha256 and not what:
                    what.append("definition digest")
                lines.append(f"  ~ {uid}: " + "; ".join(what))
    return lines


def rebaseline_topic(baseline: LegacyBaseline, contract, generated_on: str) -> tuple[LegacyBaseline, list[str]]:
    """Replace ONE topic's frozen units with a fresh parse of its current
    contract; every other topic is carried over untouched."""
    new_topic = baseline_topic(contract)
    diff = diff_baseline_topic(baseline.topics.get(contract.topic_id), new_topic)
    topics = dict(baseline.topics)
    topics[contract.topic_id] = new_topic
    updated = LegacyBaseline(
        schema_version=baseline.schema_version,
        parser_version=parser_version(),
        generated_on=generated_on,
        topics={k: topics[k] for k in sorted(topics)},
    )
    return updated, diff


# --------------------------------------------------------------- preparation


def _issue(issues: list[PreparationIssue], kind: str, detail: str, *, severity=IssueSeverity.BLOCKING,
           requirement_id: str = "", criterion_id: str = "", review_item_id: str = "") -> None:
    if review_item_id:
        for existing in issues:
            if existing.review_item_id == review_item_id:
                if detail not in existing.detail:
                    existing.detail = f"{existing.detail}; {detail}"
                return
    issues.append(PreparationIssue(kind=kind, severity=severity, requirement_id=requirement_id,
                                   criterion_id=criterion_id, detail=detail, review_item_id=review_item_id))


def _review(issues, item_id: str, kind: str, detail: str, *, requirement_id: str = "", criterion_id: str = "") -> None:
    _issue(issues, kind, detail, severity=IssueSeverity.REVIEW, requirement_id=requirement_id,
           criterion_id=criterion_id, review_item_id=item_id)


def prepare_criteria(
    contract, *, baseline: LegacyBaseline | None = None, review: CriteriaReview | None = None
) -> PreparationResult:
    """Freeze and validate the authored criteria of one contract.

    `baseline` None loads the committed registry (`default_legacy_baseline`).
    `review` is the separate human record; it clears only the review items it
    lists, and only for this exact contract digest.
    """
    topic_id = contract.topic_id
    digest = contract_sha256(contract)
    if baseline is None:
        baseline = default_legacy_baseline()
    topic_base = baseline.topics.get(topic_id)
    baselined = topic_base is not None
    issues: list[PreparationIssue] = []
    frozen: list[Criterion] = []
    requirements = list(getattr(contract, "requirements", []) or [])
    basis_map = {req.id: _basis(req) for req in requirements}
    if not requirements:
        issues.append(PreparationIssue(kind="contract_without_requirements", detail="the contract declares no requirements"))
    #: requirement ids whose frozen units are authority for correspondence.
    frozen_ok: set[str] = set()
    parser_by_req: dict[str, list] | None = None
    parser_failed = False
    for r_idx, req in enumerate(requirements):
        basis = basis_map[req.id]
        authored = list(getattr(req, "criteria", []) or [])
        groups = {g.name: g for g in getattr(req, "required_groups", []) or []}
        resolutions = list(getattr(req, "legacy_resolutions", []) or [])
        entry = topic_base.get(req.id) if baselined else None
        if basis == "native":
            if entry is not None:
                _issue(issues, "native_relabels_baselined_requirement", (
                    f"{req.id} is declared native but has frozen legacy units in the baseline; relabeling a "
                    "requirement cannot drop its obligations — keep it migrated (or re-baseline explicitly)"
                ), requirement_id=req.id)
            lineage = [u for crit in authored for u in _covered_legacy(crit)]
            if lineage:
                _issue(issues, "native_claims_legacy_lineage", (
                    f"{req.id} is native but its criteria name legacy units ({', '.join(lineage[:5])}); "
                    "a native requirement has no legacy lineage"
                ), requirement_id=req.id)
            if resolutions:
                _issue(issues, "native_with_legacy_resolutions",
                       f"{req.id} is native but carries legacy_resolutions; it has no legacy units to resolve",
                       requirement_id=req.id)
        elif baselined:
            if entry is None:
                _issue(issues, "no_frozen_legacy_baseline", (
                    f"{req.id} is migrated but has no entry in the legacy baseline for {topic_id}; freeze it "
                    "(`wmed criteria-baseline --rebaseline`) or author it as native if it has no legacy lineage"
                ), requirement_id=req.id)
            elif requirement_source_sha256(req) != entry.source_sha256:
                _issue(issues, "legacy_source_changed_since_baseline", (
                    f"{req.id}'s must_explain/facets/required_groups changed after the legacy baseline was "
                    "frozen; the obligation changed, so re-baselining is an explicit reviewed step"
                ), requirement_id=req.id)
            else:
                frozen_ok.add(req.id)
                if parser_by_req is None:
                    try:
                        parser_by_req = _parser_units_by_requirement(contract)
                    except Exception as exc:  # noqa: BLE001 - the parser is advisory here; never decides eligibility
                        parser_failed = True
                        parser_by_req = {}
                        _issue(issues, "legacy_parser_failed", f"the legacy parser raised {exc!r}; the frozen "
                               "baseline stays authority", severity=IssueSeverity.ADVISORY)
                current = [_freeze_unit(u) for u in parser_by_req.get(req.id, [])]
                if not parser_failed and current != entry.units:
                    diff = diff_baseline_topic({req.id: entry}, {req.id: LegacyBaselineRequirement(
                        source_sha256=entry.source_sha256, units=current)})
                    _issue(issues, "legacy_parser_drift", (
                        f"the current prose parser derives different units for {req.id} than the frozen "
                        f"baseline ({len(diff)} change line(s): {' | '.join(d.strip() for d in diff[:4])}); the "
                        "frozen baseline stays authority and eligibility does not change"
                    ), severity=IssueSeverity.ADVISORY, requirement_id=req.id)
        elif resolutions:
            _issue(issues, "resolution_requires_baseline", (
                f"{req.id} carries legacy_resolutions but {topic_id} has no frozen legacy baseline; a resolution "
                "can only dismiss a frozen unit, as a reviewed decision"
            ), requirement_id=req.id)
        if not authored:
            issues.append(
                PreparationIssue(
                    kind="requirement_without_criteria",
                    requirement_id=req.id,
                    detail=(
                        f"requirement {req.id} has no authored criteria; its obligations would be "
                        "unrepresented. Author criteria (see `wmed criteria-propose`) or keep this "
                        "topic on the legacy verifier."
                    ),
                )
            )
            continue
        # Every requirement's criteria need a human review, whatever the
        # topic's baseline status or the requirement's basis: a native or an
        # unbaselined requirement must not become eligible by skipping review.
        if authored:
            _review(issues, f"requirement:{req.id}", "requirement_criteria_review", (
                f"a reviewer must confirm that the {len(authored)} criteria of {req.id} ({basis}) as a whole "
                "express its obligations"
            ), requirement_id=req.id)
        seen: set[str] = set()
        owned_groups: set[str] = set()
        for c_idx, crit in enumerate(authored):
            cid = f"{req.id}::{crit.id}"
            if crit.id in seen:
                issues.append(PreparationIssue(kind="duplicate_criterion_id", requirement_id=req.id, criterion_id=cid,
                                               detail=f"criterion id {crit.id!r} appears more than once in {req.id}"))
                continue
            seen.add(crit.id)
            components = _effective_components(crit)
            comp_ids = [c.id for c in components]
            if len(set(comp_ids)) != len(comp_ids):
                issues.append(PreparationIssue(kind="duplicate_component_id", requirement_id=req.id, criterion_id=cid,
                                               detail=f"{cid} repeats a component id: {comp_ids}"))
            if crit.statement.upper().startswith(PLACEHOLDER_STATEMENT):
                issues.append(PreparationIssue(kind="placeholder_statement", requirement_id=req.id, criterion_id=cid,
                                               detail=f"{cid} still carries the proposal placeholder statement"))
            if crit.applicability is Applicability.CONDITIONAL and not crit.condition.strip():
                issues.append(PreparationIssue(kind="conditional_without_condition", requirement_id=req.id, criterion_id=cid,
                                               detail=f"{cid} is conditional but states no condition"))
            if crit.applicability is not Applicability.CONDITIONAL and crit.condition.strip():
                issues.append(PreparationIssue(kind="condition_on_unconditional", requirement_id=req.id, criterion_id=cid,
                                               detail=f"{cid} states a condition but is {crit.applicability.value}; "
                                               "say which it is"))
            if crit.operation is Operation.COMPARE and len(components) < 2:
                issues.append(PreparationIssue(kind="comparison_without_subjects", requirement_id=req.id, criterion_id=cid,
                                               detail=f"{cid} is a comparison with fewer than two components; both "
                                               "subjects (and the relationship) must be evaluated separately"))
            parent_id = ""
            if crit.parent_group:
                group = groups.get(crit.parent_group)
                if group is None:
                    issues.append(PreparationIssue(kind="unknown_parent_group", requirement_id=req.id, criterion_id=cid,
                                                   detail=f"{cid} names parent group {crit.parent_group!r}, which "
                                                   f"{req.id} does not declare"))
                else:
                    owned_groups.add(group.name)
                    parent_id = f"{req.id}::g:{group.name}"
                    group_optional = bool(getattr(group, "optional", False))
                    expected = Applicability.OPTIONAL if group_optional else Applicability.REQUIRED
                    group_word = "optional" if group_optional else "required"
                    if crit.applicability is not expected:
                        if not crit.applicability_override_reason.strip():
                            issues.append(
                                PreparationIssue(
                                    kind="optionality_conflicts_with_lineage",
                                    requirement_id=req.id,
                                    criterion_id=cid,
                                    detail=(
                                        f"{cid} is {crit.applicability.value} but its parent group "
                                        f"{group.name!r} is {group_word}; "
                                        "optionality comes from lineage — state an "
                                        "applicability_override_reason or align them"
                                    ),
                                )
                            )
                        elif baselined:
                            _review(issues, f"requiredness:{cid}", "requiredness_review", (
                                f"{cid} is {crit.applicability.value} under {group_word} group {group.name!r} "
                                f"(stated reason: {crit.applicability_override_reason.strip()!r})"
                            ), requirement_id=req.id, criterion_id=cid)
            # Grouping may not hide an obligation: a legacy facet carried only
            # at criterion level is evaluated through the statement as a whole,
            # so at most one may be carried that way, and none beside explicit
            # components without being named.
            component_facets = {u for comp in crit.components for u in comp.covers_legacy if "::f" in u}
            criterion_only = [u for u in crit.covers_legacy if "::f" in u and u not in component_facets]
            if len(criterion_only) > 1:
                issues.append(
                    PreparationIssue(
                        kind="grouping_hides_components",
                        requirement_id=req.id,
                        criterion_id=cid,
                        detail=(
                            f"{cid} carries {len(criterion_only)} legacy facets that no component "
                            f"evaluates ({', '.join(criterion_only)}); each grouped obligation must "
                            "stay separately evaluable"
                        ),
                    )
                )
            elif criterion_only and crit.components:
                detail = (
                    f"{criterion_only[0]} is carried by {cid}'s statement/scope rather than by "
                    "a component of its own"
                )
                if baselined:
                    _review(issues, f"component_coverage:{cid}", "component_coverage_review", detail,
                            requirement_id=req.id, criterion_id=cid)
                else:
                    issues.append(PreparationIssue(kind="legacy_facet_carried_by_statement",
                                                   severity=IssueSeverity.ADVISORY, requirement_id=req.id,
                                                   criterion_id=cid, detail=detail))
            if baselined and basis == "migrated" and not crit.scope.is_empty:
                _review(issues, f"scope:{cid}", "scope_review", (
                    f"{cid} narrows its obligation by scope ({crit.scope.model_dump_json(exclude_defaults=True)}); "
                    "a reviewer must confirm the legacy obligation was not narrowed"
                ), requirement_id=req.id, criterion_id=cid)
            origin = CriterionOrigin(
                topic_id=topic_id,
                requirement_index=r_idx,
                criterion_index=c_idx,
                contract_sha256=digest,
                path=f"{topic_id}.requirements[{r_idx}]({req.id}).criteria[{c_idx}]({crit.id})",
            )
            body = {
                "criterion_id": cid,
                "requirement_id": req.id,
                "parent_group_id": parent_id,
                "operation": crit.operation.value,
                "statement": crit.statement,
                "components": [json.loads(c.model_dump_json()) for c in components],
                "scope": json.loads(crit.scope.model_dump_json()),
                "applicability": crit.applicability.value,
                "condition": crit.condition,
                "source_support": crit.source_support.value,
                "evidence_restrictions": crit.evidence_restrictions,
            }
            frozen.append(
                Criterion(
                    **body,
                    origin=origin,
                    definition_sha256=_sha(str(CRITERIA_SCHEMA_VERSION), json.dumps(body, sort_keys=True)),
                )
            )
        for name, group in groups.items():
            if name not in owned_groups:
                issues.append(
                    PreparationIssue(
                        kind="group_without_criterion",
                        requirement_id=req.id,
                        detail=(
                            f"{'optional' if group.optional else 'required'} group {name!r} of {req.id} "
                            "is not the parent of any criterion; its obligation would be unrepresented"
                        ),
                    )
                )
    if baselined:
        present = {req.id for req in requirements}
        for rid in topic_base:
            if rid not in present:
                _issue(issues, "baselined_requirement_missing", (
                    f"requirement {rid} has frozen legacy units in the baseline for {topic_id} but is not in the "
                    "contract; deleting a requirement cannot drop its obligations silently"
                ), requirement_id=rid)
        _frozen_correspondence(issues, contract, topic_base, frozen_ok, baseline)
    else:
        if any(getattr(r, "criteria", None) and basis_map.get(r.id) == "migrated" for r in requirements):
            # BLOCKING (lead follow-up): a migrated requirement without frozen
            # legacy units would re-derive its obligations from the prose
            # parser on every preparation, so a parser change could silently
            # change what it must cover. Correspondence is still reported.
            _issue(issues, "topic_not_baselined", (
                f"{topic_id} is not in the legacy baseline: its migrated requirements' legacy units would be "
                "re-derived by the prose parser on every preparation. Freeze it with `wmed criteria-baseline "
                "--rebaseline` (or pass a frozen baseline) before it can be eligible."
            ))
        # Legacy correspondence is part of eligibility: a migrated requirement
        # with authored criteria must still represent every legacy unit.
        report = migrate_contract(contract, baseline=baseline)
        for row in report.rows:
            if (row.status is CorrespondenceStatus.UNRESOLVED and row.requirement_authored
                    and basis_map.get(row.requirement_id) == "migrated"):
                issues.append(
                    PreparationIssue(
                        kind="legacy_unit_unrepresented",
                        requirement_id=row.requirement_id,
                        detail=f"legacy unit {row.legacy_unit_id} ({row.legacy_text!r}) is covered by no criterion: {row.reason}",
                    )
                )
        for bad in report.unknown_covers:
            if basis_map.get(bad[0]) != "migrated":
                continue
            issues.append(PreparationIssue(kind="covers_unknown_legacy_unit", requirement_id=bad[0], criterion_id=bad[1],
                                           detail=f"{bad[1]} claims to cover {bad[2]}, which is not a legacy unit of {bad[0]}"))
    if review is not None:
        _apply_review(issues, review, topic_id, digest)
    criteria_set = CriteriaSet(topic_id=topic_id, contract_sha256=digest, criteria=frozen) if frozen else None
    return PreparationResult(
        topic_id=topic_id, contract_sha256=digest, criteria_set=criteria_set, issues=issues, baselined=baselined,
        baseline_digest=baseline.digest if baselined else "", requirement_basis=basis_map,
    )


def _frozen_correspondence(issues, contract, topic_base, frozen_ok: set[str], baseline: LegacyBaseline) -> None:
    """Correspondence, resolutions and unit-driven review items against the
    FROZEN units of every migrated requirement whose source still matches."""
    report = migrate_contract(contract, baseline=baseline)
    rows_by_req: dict[str, list[CorrespondenceRow]] = {}
    for row in report.rows:
        rows_by_req.setdefault(row.requirement_id, []).append(row)
    for req in getattr(contract, "requirements", []) or []:
        if req.id not in frozen_ok:
            continue
        authored = list(getattr(req, "criteria", []) or [])
        if not authored:
            continue
        units = {u.unit_id: u for u in topic_base[req.id].units}
        crit_ids = {c.id for c in authored} | {f"{req.id}::{c.id}" for c in authored}
        covered = {uid for c in authored for uid in _covered_legacy(c)}
        seen_res: set[str] = set()
        for res in getattr(req, "legacy_resolutions", []) or []:
            item = f"resolution:{req.id}:{res.unit_id}"
            if res.unit_id not in units:
                _issue(issues, "resolution_for_unknown_legacy_unit",
                       f"{req.id} resolves {res.unit_id}, which is not a frozen legacy unit of {req.id}",
                       requirement_id=req.id)
            if res.unit_id in seen_res:
                _issue(issues, "duplicate_legacy_resolution", f"{req.id} resolves {res.unit_id} more than once",
                       requirement_id=req.id)
            seen_res.add(res.unit_id)
            if res.unit_id in covered:
                _issue(issues, "resolution_for_covered_unit", (
                    f"{res.unit_id} is both covered by a criterion and resolved as {res.decision}; state one lineage"
                ), requirement_id=req.id)
            if res.decision in ("duplicate_of", "superseded_by_criteria") and not res.covered_by:
                _issue(issues, "resolution_without_covered_by",
                       f"{req.id} resolves {res.unit_id} as {res.decision} but names nothing in covered_by",
                       requirement_id=req.id)
            unknown = [x for x in res.covered_by if x not in crit_ids and x not in units]
            if unknown:
                _issue(issues, "resolution_covered_by_unknown", (
                    f"{req.id} resolution of {res.unit_id} names {', '.join(unknown)}, which is neither a criterion "
                    f"nor a frozen legacy unit of {req.id}"
                ), requirement_id=req.id)
            u = units.get(res.unit_id)
            _review(issues, item, "legacy_resolution_review", (
                f"{res.unit_id} ({u.text if u else '?'!r}{', REQUIRED' if u and not u.optional else ''}) resolved as "
                f"{res.decision}" + (f" by {', '.join(res.covered_by)}" if res.covered_by else "")
                + f": {res.rationale}"
            ), requirement_id=req.id)
        for row in rows_by_req.get(req.id, []):
            if row.status is CorrespondenceStatus.UNRESOLVED:
                _issue(issues, "legacy_unit_unrepresented", (
                    f"legacy unit {row.legacy_unit_id} ({row.legacy_text!r}) is covered by no criterion and no "
                    f"legacy resolution: {row.reason}"
                ), requirement_id=req.id)
        for bad in report.unknown_covers:
            if bad[0] == req.id:
                _issue(issues, "covers_unknown_legacy_unit",
                       f"{bad[1]} claims to cover {bad[2]}, which is not a frozen legacy unit of {bad[0]}",
                       requirement_id=bad[0], criterion_id=bad[1])
        for crit in authored:
            cid = f"{req.id}::{crit.id}"
            required_units = [uid for uid in _covered_legacy(crit) if uid in units and not units[uid].optional]
            if not required_units:
                continue
            if crit.applicability is not Applicability.REQUIRED:
                _review(issues, f"requiredness:{cid}", "requiredness_review", (
                    f"{cid} is {crit.applicability.value} but covers REQUIRED legacy unit(s) "
                    f"{', '.join(required_units)}"
                    + (f" (stated reason: {crit.applicability_override_reason.strip()!r})"
                       if crit.applicability_override_reason.strip() else "")
                ), requirement_id=req.id, criterion_id=cid)
            if crit.source_support is SourceSupport.NOT_REQUIRED:
                _review(issues, f"source_support:{cid}", "source_support_review", (
                    f"{cid} does not require source support but covers REQUIRED legacy unit(s) "
                    f"{', '.join(required_units)}"
                ), requirement_id=req.id, criterion_id=cid)


def _apply_review(issues: list[PreparationIssue], review: CriteriaReview, topic_id: str, digest: str) -> None:
    if review.topic_id != topic_id:
        _issue(issues, "review_for_different_topic",
               f"the review record is for {review.topic_id!r}, not {topic_id!r}; it clears nothing")
        return
    if review.contract_sha256 != digest:
        _issue(issues, "review_for_different_contract", (
            f"the review record approves contract {review.contract_sha256[:12]}…, but this contract is "
            f"{digest[:12]}…; any contract change needs a new review. It clears nothing."
        ))
        return
    if not review.decided_by.strip():
        _issue(issues, "review_without_decider", "the review record names no decider; it clears nothing",
               severity=IssueSeverity.ADVISORY)
        return
    approved = set(review.approved_items)
    known = set()
    for i in issues:
        if i.severity is IssueSeverity.REVIEW:
            known.add(i.review_item_id)
            if i.review_item_id in approved:
                i.cleared = True
    stale = sorted(approved - known)
    if stale:
        _issue(issues, "review_approves_unknown_item", (
            f"the review approves item(s) this preparation did not raise: {', '.join(stale[:10])}"
        ), severity=IssueSeverity.ADVISORY)


def _covered_legacy(crit: AuthoredCriterion) -> list[str]:
    out = list(crit.covers_legacy)
    for comp in crit.components:
        out.extend(comp.covers_legacy)
    return list(dict.fromkeys(out))


# ------------------------------------------------------------ legacy adapter


class CorrespondenceStatus(str, Enum):
    #: One criterion, its statement is the legacy text.
    UNCHANGED = "unchanged"
    #: One criterion represents it (reworded, or a proposal awaiting approval).
    MAPPED = "mapped"
    #: Several criteria represent it.
    SPLIT = "split"
    #: One criterion represents it together with other legacy units.
    GROUPED = "grouped"
    #: Represented by an optional criterion.
    OPTIONAL = "optional"
    #: Not represented by a criterion, but dismissed by an author's
    #: `legacy_resolutions` entry (a review item, never self-approving).
    RESOLVED = "resolved"
    #: Not represented, or its optionality/ownership cannot be decided.
    UNRESOLVED = "unresolved"


class CorrespondenceRow(BaseModel):
    requirement_id: str
    legacy_unit_id: str
    legacy_kind: str
    legacy_text: str
    legacy_optional: bool = False
    legacy_optional_basis: str = ""
    status: CorrespondenceStatus
    criterion_ids: list[str] = Field(default_factory=list)
    component_ids: list[str] = Field(default_factory=list)
    #: True when the requirement carries authored criteria; False when the row
    #: describes a PROPOSAL an author has not approved.
    requirement_authored: bool
    reason: str
    origin: str
    #: "baseline" when the unit is the frozen legacy unit, "parser" when it was
    #: re-derived from the current prose (topic or requirement not baselined).
    #: (A native requirement has no legacy units and so no rows.)
    legacy_units_source: str = "parser"


class MigrationReport(BaseModel):
    topic_id: str
    contract_sha256: str
    rows: list[CorrespondenceRow] = Field(default_factory=list)
    #: requirement id -> proposed criteria (dicts in the authored YAML shape)
    #: for requirements that have none. Proposals only; never applied.
    proposals: dict[str, list[dict]] = Field(default_factory=dict)
    issues: list[PreparationIssue] = Field(default_factory=list)
    #: (requirement id, criterion id, unknown legacy id) triples.
    unknown_covers: list[tuple[str, str, str]] = Field(default_factory=list)

    def counts(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in self.rows:
            out[r.status.value] = out.get(r.status.value, 0) + 1
        return out


def _kind(u) -> str:
    return getattr(u.kind, "value", u.kind)


def migrate_contract(contract, baseline: LegacyBaseline | None = None) -> MigrationReport:
    """Correspondence between legacy units and authored criteria, plus
    proposals for requirements without criteria. Pure; never edits anything.

    A requirement whose frozen baseline entry still matches its authored
    source is read from the baseline (`baseline` None loads the committed
    registry); any other requirement falls back to the prose parser, and its
    rows say so (`legacy_units_source`)."""
    digest = contract_sha256(contract)
    report = MigrationReport(topic_id=contract.topic_id, contract_sha256=digest)
    if baseline is None:
        baseline = default_legacy_baseline()
    topic_base = baseline.topics.get(contract.topic_id) or {}
    by_req: dict[str, list] | None = None
    for r_idx, req in enumerate(getattr(contract, "requirements", []) or []):
        entry = topic_base.get(req.id)
        if _basis(req) == "native":
            req_units, source = [], "native"
        elif entry is not None and entry.source_sha256 == requirement_source_sha256(req):
            req_units, source = list(entry.units), "baseline"
        else:
            if by_req is None:
                by_req = _parser_units_by_requirement(contract)
            req_units, source = by_req.get(req.id, []), "parser"
        authored = list(getattr(req, "criteria", []) or [])
        origin_base = f"{contract.topic_id}.requirements[{r_idx}]({req.id})"
        first = len(report.rows)
        if authored:
            _correspond_authored(report, req, req_units, authored, origin_base)
        else:
            _propose(report, req, req_units, origin_base)
        for row in report.rows[first:]:
            row.legacy_units_source = source
    return report


def _correspond_authored(report, req, req_units, authored, origin_base) -> None:
    known = {u.unit_id for u in req_units}
    resolutions = {r.unit_id: r for r in getattr(req, "legacy_resolutions", []) or []}
    holders: dict[str, list[tuple[AuthoredCriterion, str]]] = {}
    for crit in authored:
        for uid in crit.covers_legacy:
            holders.setdefault(uid, []).append((crit, ""))
        for comp in crit.components:
            for uid in comp.covers_legacy:
                holders.setdefault(uid, []).append((crit, comp.id))
        for uid in _covered_legacy(crit):
            if uid not in known:
                report.unknown_covers.append((req.id, f"{req.id}::{crit.id}", uid))
    for u in req_units:
        hs = holders.get(u.unit_id, [])
        crit_ids = list(dict.fromkeys(f"{req.id}::{c.id}" for c, _ in hs))
        comp_ids = [f"{req.id}::{c.id}#{comp}" for c, comp in hs if comp]
        origin = _unit_origin(u, origin_base)
        is_group = _kind(u) == "group"
        if not hs and u.unit_id in resolutions:
            res = resolutions[u.unit_id]
            status = CorrespondenceStatus.RESOLVED
            reason = f"resolved as {res.decision} (pending review): {res.rationale}"
        elif not hs:
            status, reason = CorrespondenceStatus.UNRESOLVED, "no authored criterion or component lists it in covers_legacy"
        elif all(c.applicability is Applicability.OPTIONAL for c, _ in hs):
            status, reason = CorrespondenceStatus.OPTIONAL, "represented only by optional criteria"
            if not u.optional:
                reason += " (the legacy unit was REQUIRED: the author made it optional)"
        elif len(hs) > 1:
            where = f"{len(crit_ids)} criteria" if len(crit_ids) > 1 else f"{len(hs)} components of one criterion"
            status, reason = CorrespondenceStatus.SPLIT, f"represented by {where}, each evaluated separately"
        else:
            crit, comp_id = hs[0]
            if comp_id:
                comp = next(c for c in crit.components if c.id == comp_id)
                sharing = [x for x in comp.covers_legacy if x != u.unit_id]
                level = f"component {comp_id}"
            else:
                sharing = [x for x in crit.covers_legacy if x != u.unit_id and ("::g:" in x) == is_group]
                level = "the criterion as a whole"
            if sharing:
                status = CorrespondenceStatus.GROUPED
                reason = f"carried by {level} together with {', '.join(sharing)}"
            else:
                text = comp.text if comp_id else crit.statement
                same = " ".join(text.lower().split()) == " ".join(u.text.lower().split())
                status = CorrespondenceStatus.UNCHANGED if same else CorrespondenceStatus.MAPPED
                reason = f"represented by {level}" + (" (identical wording)" if same else "")
        report.rows.append(
            CorrespondenceRow(
                requirement_id=req.id, legacy_unit_id=u.unit_id, legacy_kind=_kind(u), legacy_text=u.text,
                legacy_optional=u.optional, legacy_optional_basis=u.optional_basis, status=status,
                criterion_ids=crit_ids, component_ids=comp_ids, requirement_authored=True, reason=reason,
                origin=origin,
            )
        )


def _unit_origin(u, origin_base: str) -> str:
    if _kind(u) == "group":
        return f"{origin_base}.required_groups[{u.unit_id.split('::g:', 1)[1]}]"
    return f"{origin_base}.must_explain (derived facet {u.unit_id.split('::', 1)[1]}: {u.text!r})"


def _proposal_id(text: str, fallback: str) -> str:
    import re

    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2][:5]
    return "-".join(words) or fallback


def _propose(report, req, req_units, origin_base) -> None:
    report.issues.append(
        PreparationIssue(
            kind="criteria_not_authored",
            requirement_id=req.id,
            detail=f"{req.id} has no authored criteria; the proposal below is unapproved and does not activate anything",
        )
    )
    proposals: list[dict] = []
    used: set[str] = set()
    for u in req_units:
        origin = _unit_origin(u, origin_base)
        if _kind(u) == "group":
            name = u.unit_id.split("::g:", 1)[1]
            pid = _unique(f"g-{name.replace('_', '-')}", used)
            proposals.append({
                "proposal_unreviewed": True,
                "id": pid,
                "parent_group": name,
                "operation": "freeform",
                "statement": f"{PLACEHOLDER_STATEMENT}: the obligation of link {name!r} within: {' '.join(req.must_explain.split())}",
                "applicability": "optional" if u.optional else "required",
                "source_support": "required",
                "covers_legacy": [u.unit_id],
            })
            report.issues.append(PreparationIssue(kind="needs_author_statement", requirement_id=req.id,
                                                  criterion_id=f"{req.id}::{pid}",
                                                  detail=f"a group name is not a full obligation; {u.unit_id} needs an authored statement"))
            status = CorrespondenceStatus.OPTIONAL if u.optional else CorrespondenceStatus.MAPPED
            reason = "PROPOSED from the authored group (name and optionality exact; statement needs an author)"
            crit_ids = [f"{req.id}::{pid}"]
        else:
            item = u.text.rsplit(" — ", 1)[-1]
            pid = _unique(_proposal_id(item, u.unit_id.split("::", 1)[1]), used)
            ambiguous = u.optional_basis.startswith("ambiguous:")
            explicit = bool(getattr(req, "facets", None))
            proposals.append({
                "proposal_unreviewed": True,
                "id": pid,
                "operation": "freeform",
                "statement": u.text,
                "applicability": "optional" if u.optional else "required",
                "source_support": "required",
                "covers_legacy": [u.unit_id],
            })
            crit_ids = [f"{req.id}::{pid}"]
            if ambiguous:
                status = CorrespondenceStatus.UNRESOLVED
                reason = f"optionality ambiguous ({u.optional_basis}); proposed REQUIRED pending the author"
                report.issues.append(PreparationIssue(kind="ambiguous_optionality", requirement_id=req.id,
                                                      criterion_id=crit_ids[0], detail=f"{u.unit_id}: {u.optional_basis}"))
            elif u.optional:
                status = CorrespondenceStatus.OPTIONAL
                reason = f"PROPOSED optional from lineage ({u.optional_basis})"
            else:
                status = CorrespondenceStatus.MAPPED
                reason = "PROPOSED from the explicit facets list" if explicit else (
                    "PROPOSED from a heuristically derived facet; decomposition needs author approval"
                )
            if not explicit:
                report.issues.append(PreparationIssue(kind="unapproved_decomposition", requirement_id=req.id,
                                                      criterion_id=crit_ids[0],
                                                      detail=f"{u.unit_id} was derived from prose by the legacy parser"))
        report.rows.append(
            CorrespondenceRow(
                requirement_id=req.id, legacy_unit_id=u.unit_id, legacy_kind=_kind(u), legacy_text=u.text,
                legacy_optional=u.optional, legacy_optional_basis=u.optional_basis, status=status,
                criterion_ids=crit_ids, requirement_authored=False, reason=reason, origin=origin,
            )
        )
    report.proposals[req.id] = proposals


def _unique(base: str, used: set[str]) -> str:
    out, n = base, 2
    while out in used:
        out, n = f"{base}-{n}", n + 1
    used.add(out)
    return out


def render_correspondence_markdown(report: MigrationReport, prep: PreparationResult | None = None) -> str:
    lines = [
        f"# Criteria correspondence — {report.topic_id}",
        "",
        f"contract sha256 `{report.contract_sha256}`; legacy units {len(report.rows)}; "
        + ", ".join(f"{k} {v}" for k, v in sorted(report.counts().items())),
        "",
    ]
    if prep is not None:
        lines.append(
            f"eligible for the criteria engine: **{'yes' if prep.eligible else 'no'}** "
            f"(structurally complete: {'yes' if prep.structurally_complete else 'no'}; "
            f"{len(prep.blocking_issues)} blocking preparation issue(s); "
            f"{len(prep.pending_review_items)} review item(s) pending; "
            f"legacy baseline: {'frozen' if prep.baselined else 'none — parser-derived'})"
        )
        lines.append("")
    lines += [
        "| legacy unit | kind | status | criteria | reason | origin |",
        "|---|---|---|---|---|---|",
    ]
    for r in report.rows:
        lines.append(
            f"| `{r.legacy_unit_id}` | {r.legacy_kind}{' (opt)' if r.legacy_optional else ''} | {r.status.value}"
            f"{'' if r.requirement_authored else ' (proposal)'} | {', '.join(f'`{c}`' for c in r.criterion_ids) or '—'} "
            f"| {r.reason} | {r.origin.replace('|', '/')} |"
        )
    issues = list(report.issues) + (list(prep.issues) if prep else [])
    if issues:
        lines += ["", "## Preparation issues", ""]
        seen = set()
        for i in issues:
            key = (i.kind, i.requirement_id, i.criterion_id, i.detail)
            if key in seen:
                continue
            seen.add(key)
            tag = i.severity.value + (" cleared" if i.cleared else "")
            item = f" `{i.review_item_id}`" if i.review_item_id else ""
            lines.append(f"- [{tag}] `{i.kind}`{item} {i.criterion_id or i.requirement_id}: {i.detail}")
    return "\n".join(lines) + "\n"
