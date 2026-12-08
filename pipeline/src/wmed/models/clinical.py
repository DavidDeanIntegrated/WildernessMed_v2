"""Structured clinical summary — the machine-readable 30-second field summary.

Design: docs/structured-clinical-summary.md. The rules that matter:

- Every item is a VIEW of claims that already exist in the frozen evidence
  packet. `claim_ids` is the canonical evidence binding. An item that names
  no packet claim cannot exist.
- `source_ids` are DERIVED by code from the referenced claims — the complete
  evidence context, never authored, never narrowed. `display_source_ids` is
  presentation metadata only: which of those the page shows inline. It is
  validated as a subset and it changes nothing about what the gate checks.
- A dose is a `NumericClaim` or it does not exist.
- Urgency is stated by a claim or it is not shown.

Every field is optional at the chapter level: a chapter without a block is
valid forever and the site renders its markdown summary instead.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator

SCHEMA_VERSION = 1
MAX_ENTRIES = 12
MAX_TEXT = 200


class EntryKind(str, Enum):
    SYNDROME = "syndrome"  # a diagnosable condition: AMS, frostbite, envenomation
    SITUATION = "situation"  # a scenario that drives action: rescue collapse, arrest
    PRINCIPLE = "principle"  # a cross-cutting rule: treat the patient, not the number


class Urgency(str, Enum):
    EMERGENCY = "emergency"
    URGENT = "urgent"
    ROUTINE = "routine"


class MedicationRole(str, Enum):
    FIRST_LINE = "first_line"
    ALTERNATIVE = "alternative"
    ADJUNCT = "adjunct"
    PROPHYLAXIS = "prophylaxis"


class StructuredClaim(BaseModel):
    """One physician-facing line, bound to the packet claims it renders."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=MAX_TEXT)
    #: Canonical evidence binding: ids of `Claim`, `NumericClaim` or
    #: `MechanisticClaim` entries in the bound packet (any id form).
    claim_ids: list[str] = Field(min_length=1)
    #: DERIVED: union of the referenced claims' source ids. Written by code.
    source_ids: list[str] = Field(default_factory=list)
    #: Presentation only: which of `source_ids` the page cites inline. Must be
    #: a subset; empty means "all". Never consulted by validation.
    display_source_ids: list[str] = Field(default_factory=list)
    #: Scope that must travel with the text ("mild AMS only", "if descent is
    #: infeasible"). Required when a referenced claim is CONFLICTING.
    qualifier: str | None = Field(default=None, max_length=MAX_TEXT)


class DoseRegimen(BaseModel):
    model_config = ConfigDict(extra="forbid")

    #: REQUIRED. Must be a `NumericClaim` of a dose type in the bound packet.
    numeric_claim_id: str = Field(min_length=1)
    #: Further packet NUMERIC claims that complete this regimen when the packet
    #: states one coherent regimen as several atomic facts — the FabAV
    #: maintenance regimen "2 vials every 6 h for 3 doses" arrives as a dose
    #: claim, an interval claim and a count claim (2026-09-07). Each must be a
    #: numeric claim for the same drug (or name no drug), carry a status the
    #: regimen may rest on, and every quantity in `dose` / `frequency` /
    #: `qualifier` must be asserted by the primary claim or one of these.
    #: Provenance (`source_ids`) is derived from all of them. Optional: a
    #: regimen whose primary claim asserts every quantity itself needs none.
    supporting_claim_ids: list[str] = Field(default_factory=list)
    #: Copied from the numeric claim; validated equal.
    indication: str = Field(min_length=1, max_length=MAX_TEXT)
    population: str | None = Field(default=None, max_length=MAX_TEXT)
    dose: str = Field(min_length=1, max_length=MAX_TEXT)
    route: str | None = Field(default=None, max_length=80)
    frequency: str | None = Field(default=None, max_length=80)
    qualifier: str | None = Field(default=None, max_length=MAX_TEXT)
    source_ids: list[str] = Field(default_factory=list)
    display_source_ids: list[str] = Field(default_factory=list)


class MedicationEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    #: Generic name EXACTLY as `NumericClaim.drug` records it; formulation is
    #: part of the dose ("nifedipine extended release").
    drug: str = Field(min_length=1, max_length=120)
    role: MedicationRole | None = None
    #: Required when `role` is set: claims that state the role.
    role_claim_ids: list[str] = Field(default_factory=list)
    regimens: list[DoseRegimen] = Field(min_length=1)


class ClinicalEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^E\d{2}$")
    label: str = Field(min_length=1, max_length=80)
    kind: EntryKind
    urgency: Urgency | None = None
    #: Required when `urgency` is EMERGENCY or URGENT.
    urgency_claim_ids: list[str] = Field(default_factory=list)

    diagnostic_clues: list[StructuredClaim] = Field(default_factory=list)
    immediate_actions: list[StructuredClaim] = Field(default_factory=list)
    medications: list[MedicationEntry] = Field(default_factory=list)
    evacuation_criteria: list[StructuredClaim] = Field(default_factory=list)
    treatment_targets: list[StructuredClaim] = Field(default_factory=list)
    contraindications: list[StructuredClaim] = Field(default_factory=list)
    warnings: list[StructuredClaim] = Field(default_factory=list)

    @model_validator(mode="after")
    def _urgency_needs_a_claim(self) -> ClinicalEntry:
        if self.urgency in (Urgency.EMERGENCY, Urgency.URGENT) and not self.urgency_claim_ids:
            raise ValueError(f"{self.id}: urgency {self.urgency.value} names no supporting claim")
        return self

    def items(self):
        """(field name, item) for every StructuredClaim in display order."""
        for field in ITEM_FIELDS:
            for item in getattr(self, field):
                yield field, item


#: StructuredClaim list fields, in display order.
ITEM_FIELDS = (
    "diagnostic_clues",
    "immediate_actions",
    "evacuation_criteria",
    "treatment_targets",
    "contraindications",
    "warnings",
)


class ClinicalSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = SCHEMA_VERSION
    entries: list[ClinicalEntry] = Field(min_length=1, max_length=MAX_ENTRIES)

    @model_validator(mode="after")
    def _unique_entry_ids(self) -> ClinicalSummary:
        ids = [e.id for e in self.entries]
        if len(ids) != len(set(ids)):
            raise ValueError("entry ids must be unique")
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError(f"unsupported clinical_summary schema_version {self.schema_version}")
        return self

    def all_claim_ids(self) -> set[str]:
        out: set[str] = set()
        for e in self.entries:
            out.update(e.urgency_claim_ids)
            for _, item in e.items():
                out.update(item.claim_ids)
            for m in e.medications:
                out.update(m.role_claim_ids)
                for r in m.regimens:
                    out.add(r.numeric_claim_id)
                    out.update(r.supporting_claim_ids)
        return out
