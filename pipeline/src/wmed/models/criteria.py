"""Authored verification criteria: the explicit checklist a contract promises.

Verifier contract/evidence redesign (2026-09-15). The matrix calibration
showed that obligations derived from contract PROSE by a heuristic parser are
unstable identities ("hoist f09" meant different things to different runs)
and that a grouped obligation can hide a component ("analgesia and sedation"
PASSed on an analgesia quote). A criterion is the contract author's own
statement of one obligation, with its parts, scope, applicability and evidence
policy written down rather than inferred.

Kept deliberately small: this is not a clinical ontology and not a language.
`statement` carries the meaning; the other fields exist only where code must
act on them (component-level evaluation, applicability, evidence policy,
lineage for optionality). A `freeform` operation is always available.

This module holds models only, so `wmed.curriculum.coverage` can embed them
without importing verification logic. Preparation, validation and the legacy
adapter live in `wmed.verification.criteria`.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

#: Bumped when the meaning of an authored criterion or of its frozen form
#: changes. Stored on every frozen criteria set and every criteria evaluation.
CRITERIA_SCHEMA_VERSION = 1

_ID_PATTERN = r"^[a-z0-9][a-z0-9_-]*$"


class Operation(str, Enum):
    """The generic task a criterion asks the chapter to perform."""

    DEFINE = "define"
    EXPLAIN = "explain"
    COMPARE = "compare"
    DESCRIBE_ACTIONS = "describe_actions"
    ASSESS_OUTCOMES = "assess_outcomes"
    FREEFORM = "freeform"


class Applicability(str, Enum):
    REQUIRED = "required"
    #: Allowed, not promised. Absence never blocks; a false or unsupported
    #: statement made in optional material still does.
    OPTIONAL = "optional"
    #: Required only when `condition` holds. Whether it holds is a decision
    #: that must cite a basis; an indeterminate decision is unresolved, never
    #: an automatic not-applicable.
    CONDITIONAL = "conditional"


class SourceSupport(str, Enum):
    #: What the chapter says to meet this criterion must be supported by
    #: admitted source evidence, and the verifier must say which.
    REQUIRED = "required"
    NOT_REQUIRED = "not_required"


class CriterionComponent(BaseModel):
    """One part that must be covered. A criterion whose components are
    evaluated one by one cannot pass on a quote that teaches only one part."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=_ID_PATTERN)
    text: str = Field(min_length=1)
    #: Source-authored alternatives: any one satisfies the component.
    alternatives: list[str] = Field(default_factory=list)
    #: Legacy verification-unit ids this component carries forward
    #: (`<requirement>::f07`), so a migration can prove nothing was lost.
    covers_legacy: list[str] = Field(default_factory=list)


class CriterionScope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    population: str = ""
    setting: str = ""
    timing: str = ""
    other: str = ""

    @property
    def is_empty(self) -> bool:
        return not (self.population or self.setting or self.timing or self.other)


class AuthoredCriterion(BaseModel):
    """A criterion as written under a requirement's `criteria:` list."""

    model_config = ConfigDict(extra="forbid", use_enum_values=False)

    id: str = Field(pattern=_ID_PATTERN)
    #: Name of the requirement's `required_groups` entry this criterion
    #: belongs to, or empty. The lineage optionality is checked against.
    parent_group: str = ""
    operation: Operation = Operation.FREEFORM
    statement: str = Field(min_length=1)
    components: list[CriterionComponent] = Field(default_factory=list)
    scope: CriterionScope = Field(default_factory=CriterionScope)
    applicability: Applicability = Applicability.REQUIRED
    condition: str = ""
    source_support: SourceSupport = SourceSupport.REQUIRED
    evidence_restrictions: str = ""
    #: An explicit, author-written reason when applicability deliberately
    #: differs from the parent group's optionality. Without one a mismatch is
    #: a preparation issue: optionality comes from lineage, not vocabulary.
    applicability_override_reason: str = ""
    #: Legacy unit ids (`<requirement>::g:<group>` or `::fNN`) represented by
    #: the criterion as a whole, in addition to those its components carry.
    covers_legacy: list[str] = Field(default_factory=list)

    @field_validator("statement")
    @classmethod
    def _strip(cls, v: str) -> str:
        return " ".join(v.split())


class CriterionOrigin(BaseModel):
    topic_id: str
    requirement_index: int
    criterion_index: int
    #: sha256 of the canonical (sorted-key JSON) contract the criterion was
    #: frozen from.
    contract_sha256: str
    #: Human-readable location in `curriculum/mechanism-contracts.yaml`.
    path: str


class Criterion(BaseModel):
    """A criterion frozen for one contract version. Verifiers cannot change it."""

    criterion_id: str
    requirement_id: str
    parent_group_id: str = ""
    operation: Operation
    statement: str
    #: Always at least one: a criterion authored without components has one
    #: implicit component, `whole`, whose text is the statement.
    components: list[CriterionComponent]
    scope: CriterionScope
    applicability: Applicability
    condition: str = ""
    source_support: SourceSupport
    evidence_restrictions: str = ""
    origin: CriterionOrigin
    definition_sha256: str

    def component_ids(self) -> list[str]:
        return [c.id for c in self.components]


class CriteriaSet(BaseModel):
    schema_version: int = CRITERIA_SCHEMA_VERSION
    topic_id: str
    contract_sha256: str
    criteria: list[Criterion] = Field(default_factory=list)

    @property
    def digest(self) -> str:
        import hashlib

        return hashlib.sha256(self.model_dump_json().encode("utf-8")).hexdigest()

    def by_id(self) -> dict[str, Criterion]:
        return {c.criterion_id: c for c in self.criteria}


# ------------------------------------------------ requirement basis (authored)

#: How a requirement's criteria relate to the legacy prose checklist.
#: ``migrated``: the criteria carry forward the FROZEN legacy units of the
#: requirement (`LegacyBaseline`); every unit must be covered or resolved.
#: ``native``: the requirement was authored as criteria from the start and has
#: no legacy lineage (it may not reuse a baselined requirement id).
CriteriaBasis = Literal["migrated", "native"]

LegacyDecision = Literal["parser_artifact", "duplicate_of", "not_an_obligation", "superseded_by_criteria"]


class LegacyResolution(BaseModel):
    """An author's statement that a frozen legacy unit needs no criterion of its
    own, and why. Never self-approving: every resolution is a review item."""

    model_config = ConfigDict(extra="forbid")

    unit_id: str = Field(min_length=1)
    decision: LegacyDecision
    rationale: str
    #: Criterion ids (`<id>` or `<requirement>::<id>`) or legacy unit ids that
    #: carry the obligation instead (required for duplicate_of and
    #: superseded_by_criteria).
    covered_by: list[str] = Field(default_factory=list)

    @field_validator("rationale")
    @classmethod
    def _rationale_required(cls, v: str) -> str:
        v = " ".join(v.split())
        if not v:
            raise ValueError("a legacy resolution needs a non-empty rationale")
        return v


# ------------------------------------------------------- frozen legacy baseline


class LegacyBaselineUnit(BaseModel):
    """One legacy verification unit exactly as the prose parser produced it at
    freeze time. The frozen copy, not a re-parse, is authority afterwards."""

    model_config = ConfigDict(extra="forbid")

    unit_id: str
    kind: str
    text: str
    optional: bool = False
    optional_basis: str = ""
    definition_sha256: str


class LegacyBaselineRequirement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    #: `requirement_source_sha256` of the authored prose/structure the units
    #: were derived from. A mismatch means the obligation changed after freeze.
    source_sha256: str
    units: list[LegacyBaselineUnit] = Field(default_factory=list)


class LegacyBaseline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    #: Which parser produced the units (informational; never re-run for
    #: authority).
    parser_version: str
    generated_on: str
    #: topic id -> requirement id -> frozen units.
    topics: dict[str, dict[str, LegacyBaselineRequirement]] = Field(default_factory=dict)

    @property
    def digest(self) -> str:
        """sha256 of the canonical JSON, excluding `generated_on`."""
        import hashlib
        import json

        data = json.loads(self.model_dump_json(exclude={"generated_on"}))
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode("utf-8")).hexdigest()


# ------------------------------------------------------------- human review


class CriteriaReview(BaseModel):
    """A human decision approving named review items of ONE contract version.
    A separate record: never stored inside the contract, never generated."""

    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    topic_id: str
    #: `wmed.verification.criteria.contract_sha256` of the reviewed contract.
    #: Any contract change invalidates the review as a whole.
    contract_sha256: str
    approved_items: list[str] = Field(default_factory=list)
    decided_by: str
    decided_on: str
    note: str = ""
