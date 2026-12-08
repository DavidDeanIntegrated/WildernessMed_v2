"""Evidence packet models (spec §14–§15): structured evidence BEFORE prose.

Every clinically meaningful claim carries source ids; high-risk numeric claims
get their own records and are born ``verified: false`` — only the Phase 4
verifier (and never the researcher itself) can change that downstream.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, Field, model_validator

from wmed.models.gaps import EvidenceGap
from wmed.models.source import EvidenceRole, SourceDirectness


class ClaimCategory(str, Enum):
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    PREVENTION = "prevention"
    EVACUATION = "evacuation"
    PATHOPHYSIOLOGY = "pathophysiology"
    EPIDEMIOLOGY = "epidemiology"
    PROGNOSIS = "prognosis"
    OTHER = "other"


class NumericClaimType(str, Enum):
    MEDICATION_DOSE = "medication_dose"
    MEDICATION_CONCENTRATION = "medication_concentration"
    TEMPERATURE = "temperature"
    ALTITUDE = "altitude"
    PRESSURE = "pressure"
    OXYGEN_TARGET = "oxygen_target"
    FLUID_VOLUME = "fluid_volume"
    DIAGNOSTIC_THRESHOLD = "diagnostic_threshold"
    TIMING_CRITERION = "timing_criterion"
    EVACUATION_THRESHOLD = "evacuation_threshold"
    RESUSCITATION_CRITERION = "resuscitation_criterion"
    DURATION = "duration"
    OTHER = "other"


class EpistemicStatus(str, Enum):
    """How well a mechanistic claim is actually established (§15).

    Replaces the binary established/inferred label with the gradation a
    physician reader deserves. ESTABLISHED means documented in the corpus;
    UNRESOLVED means the science itself has not settled it.
    """

    ESTABLISHED = "established"
    SUPPORTED = "supported"
    PLAUSIBLE = "plausible"
    SPECULATIVE = "speculative"
    UNRESOLVED = "unresolved"


class ClaimDirectness(str, Enum):
    """What KIND of evidence stands behind a mechanistic claim (§15).

    Distinct from ``SourceDirectness``, which describes a source. A claim can
    rest on several sources; this records the strongest link in that chain.

    ``DIRECT_CONDITION_HUMAN`` means humans studied IN THE CONDITION AND
    ENVIRONMENT THIS CHAPTER IS ABOUT — climbers at altitude for an altitude
    chapter, patients with accidental hypothermia for a hypothermia chapter.
    It was called ``DIRECT_ALTITUDE_HUMAN`` until 2026-08-30, which forced
    every non-altitude topic to file its best possible evidence one rung down
    as ``INDIRECT_HUMAN``: a systematic understatement of directness in a
    taxonomy whose entire job is to be honest about it.

    WHICH condition and environment is not recorded here. The topic says that,
    and the source's own metadata says where the study was done; a universal
    enum that names one chapter's environment is how the distortion happened.
    """

    DIRECT_CONDITION_HUMAN = "direct_condition_human"
    INDIRECT_HUMAN = "indirect_human"
    EXPERIMENTAL = "experimental"
    GENERAL_PHYSIOLOGY = "general_physiology"
    INFERENCE = "inference"

    @classmethod
    def _missing_(cls, value):
        """Load records written before the rename.

        Frozen evidence packets, gap-closure records and verification records
        on disk carry ``direct_altitude_human``. They are immutable provenance
        and several code paths re-read them — the gap loop resumes from a
        previous run's final packet — so the old spelling must keep loading.
        It is accepted, never emitted.
        """
        if isinstance(value, str) and value == "direct_altitude_human":
            return cls.DIRECT_CONDITION_HUMAN
        return None


#: Statuses that assert the corpus documents the mechanism, and therefore may
#: not stand without a citation.
SOURCED_STATUSES = frozenset({EpistemicStatus.ESTABLISHED, EpistemicStatus.SUPPORTED})


class MechanisticClaim(BaseModel):
    """One causal step in a disease or drug mechanism, with its epistemics.

    This is where the ``Mechanism (established)`` / ``Mechanism (inferred)``
    labels move to (§15, §34): the rigor becomes MORE structured as machine
    data while the reader-facing prose stops carrying the scaffolding.
    """

    id: str
    claim: str
    epistemic_status: EpistemicStatus
    evidence_directness: ClaimDirectness
    source_ids: list[str] = Field(default_factory=list)
    explanation: str = ""
    #: WHAT this claim is about: drugs, syndromes, processes. Added 2026-08-29
    #: so coverage can ask whether a claim is about the right SUBJECT, not just
    #: whether it shares vocabulary — "susceptible" and "calcium channel" occur
    #: across entirely different syndromes and drugs.
    #:
    #: Optional and empty by default: every claim written before this field
    #: stays valid, and coverage falls back to an unambiguous word-boundary
    #: match on the claim's own text for those. Nothing is migrated eagerly.
    subject_entities: list[str] = Field(default_factory=list)


class PacketSource(BaseModel):
    source_id: str
    type: str
    evidence_tier: int = Field(ge=1, le=5)
    note: str | None = None
    # Research-depth upgrade §10. Optional: packets written before the
    # upgrade carry no roles and remain valid.
    evidence_roles: list[EvidenceRole] = Field(default_factory=list)
    directness: SourceDirectness | None = None


class ClaimKind(str, Enum):
    """Which structured claim model a piece of evidence lives in.

    `Claim` carries clinical facts — what is observed, recommended or seen at
    the bedside. `MechanisticClaim` carries causal steps with epistemics. A
    causal teaching chain may legitimately TERMINATE in a clinical phenotype,
    so coverage needs to name both kinds rather than assume every node of a
    chain is mechanistic.
    """

    CLINICAL = "clinical"
    MECHANISTIC = "mechanistic"
    #: `NumericClaim` — an evidence-bound quantity with its statement. A
    #: contract link whose teaching content IS a threshold ("suspend activity
    #: above a wet bulb globe temperature of 32.2") is established by a
    #: numeric claim and by nothing else; before 2026-09-11 no contract group
    #: could draw on one, so such a link could not be covered at all
    #: (backlog item 16). Admitting them stays an explicit, per-group choice:
    #: DEFAULT_CLAIM_KINDS is unchanged.
    NUMERIC = "numeric"


class RecommendationStatus(str, Enum):
    """Where a claim stands as GUIDANCE, when the corpus says so.

    Distinct from `evidence_strength` (how good the evidence is) and from
    `confidence` (how sure the extractor is). This records whether the
    corpus presents the claim as what to do NOW, as something it used to
    say, as something it says NOT to do, or as unsettled between sources.
    It exists so the publication gate can refuse, deterministically, to let
    a retired regimen or a recommendation-against populate an active
    instruction in the structured clinical summary — before any model reads
    it.

    `None` (unset) means the corpus did not say, or the claim is not
    guidance at all (an epidemiologic fact has no recommendation status).
    Unset is never treated as CURRENT.
    """

    CURRENT = "current"
    SUPERSEDED = "superseded"
    AGAINST = "against"
    CONFLICTING = "conflicting"


def _check_recommendation_provenance(claim):
    """`recommendation` set ⇒ `recommendation_source_ids` is a non-empty subset
    of `source_ids`; unset ⇒ empty. Raised at load so a packet carrying an
    unprovenanced status is refused everywhere, not just at the gate."""
    ident = getattr(claim, "id", None) or getattr(claim, "claim_id", "?")
    prov = list(claim.recommendation_source_ids)
    if claim.recommendation is None:
        if prov:
            raise ValueError(f"{ident}: recommendation_source_ids given but recommendation is unset")
        return claim
    if not prov:
        raise ValueError(
            f"{ident}: recommendation={claim.recommendation.value} names no recommendation_source_ids"
        )
    extra = sorted(set(prov) - set(claim.source_ids))
    if extra:
        raise ValueError(
            f"{ident}: recommendation_source_ids {extra} are not among the claim's own sources"
        )
    return claim


class LabelNativeKind(str, Enum):
    """Which regulatory fact a LABEL-NATIVE claim states (2026-09-07).

    A label-native claim comes from an authenticated official regulatory
    label and concerns that label's own product: its approved indication and
    labeled population (`indication`), its labeled regimen — dose, route,
    frequency, titration, duration, preparation, adjustments (`regimen`) — or
    its labeled safety information (`safety`). Such a claim carries NO
    recommendation status: "approved for" is a regulatory statement, and how
    the therapy is positioned within the condition's management remains the
    clinical guideline's to say. Optional everywhere: packets written before
    this field remain valid.
    """

    INDICATION = "indication"
    REGIMEN = "regimen"
    SAFETY = "safety"


def _check_label_native(claim):
    ident = getattr(claim, "id", None) or getattr(claim, "claim_id", "?")
    if claim.label_native is not None and claim.recommendation is not None:
        raise ValueError(
            f"{ident}: a label-native claim carries no recommendation status "
            f"(got {claim.recommendation.value}); regulatory approval is not guidance"
        )
    return claim


class Claim(BaseModel):
    id: str
    category: ClaimCategory
    claim: str
    source_ids: list[str] = Field(min_length=1)
    evidence_strength: str
    confidence: str
    wilderness_specific: bool = False
    #: Set ONLY for a claim established by an authenticated regulatory label
    #: about its own product (see LabelNativeKind). Provenance for the writer
    #: and verifier: an `indication` claim renders as "approved/indicated
    #: for", never as a recommendation.
    label_native: LabelNativeKind | None = None
    #: See `RecommendationStatus`. Optional: every packet written before it
    #: stays valid, and an unset status can support nothing active.
    recommendation: RecommendationStatus | None = None
    #: WHICH of this claim's own sources the status was read from. Required,
    #: non-empty and a subset of `source_ids` whenever `recommendation` is
    #: set; must be empty when it is not. The status is gate-critical, so its
    #: provenance is bound to evidence the claim already cites — an annotator
    #: cannot introduce a source to justify a status.
    recommendation_source_ids: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _recommendation_is_evidence_bound(self):
        return _check_label_native(_check_recommendation_provenance(self))


class NumericClaim(BaseModel):
    claim_id: str
    type: NumericClaimType
    statement: str  # the exact quantitative assertion, self-contained
    drug: str | None = None
    population: str | None = None
    value: str | None = None
    unit: str | None = None
    route: str | None = None
    frequency: str | None = None
    indication: str | None = None
    source_ids: list[str] = Field(min_length=1)
    source_location: str | None = None
    verified: bool = False  # only the independent verifier may flip this
    #: See `RecommendationStatus`. A dose the corpus calls historical is
    #: `superseded`; one it says not to give is `against`.
    recommendation: RecommendationStatus | None = None
    #: Provenance of the status; same contract as `Claim`.
    recommendation_source_ids: list[str] = Field(default_factory=list)
    #: See `Claim.label_native`. A `regimen` numeric claim is the labeled
    #: regimen of the label's own product, copied as the label writes it.
    label_native: LabelNativeKind | None = None

    @model_validator(mode="after")
    def _recommendation_is_evidence_bound(self):
        return _check_label_native(_check_recommendation_provenance(self))


class EvidencePacket(BaseModel):
    topic_id: str
    generated_at: datetime
    evidence_through: date
    sources: list[PacketSource]
    claims: list[Claim] = Field(default_factory=list)
    numeric_claims: list[NumericClaim] = Field(default_factory=list)
    controversies: list[str] = Field(default_factory=list)
    # Free-text gaps: the ORIGINAL field, still populated by the current
    # researcher and still read by the writer prompt. Structured gaps live
    # alongside it in `evidence_gaps`; neither replaces the other yet.
    knowledge_gaps: list[str] = Field(default_factory=list)
    urban_vs_wilderness_differences: list[str] = Field(default_factory=list)
    # Research-depth upgrade. Empty on every packet written before it, and
    # empty in production until the Phase B analyzer is wired in.
    mechanistic_claims: list[MechanisticClaim] = Field(default_factory=list)
    evidence_gaps: list[EvidenceGap] = Field(default_factory=list)


#: The packet fields the CURRENT (pre-upgrade) research stage produces.
#: `research_packet_schema()` prunes everything else so that adding models
#: here does not silently change what Sol is asked to generate — the new
#: fields go live only when a later phase deliberately widens this set.
LEGACY_PACKET_FIELDS = (
    "topic_id",
    "generated_at",
    "evidence_through",
    "sources",
    "claims",
    "numeric_claims",
    "controversies",
    "knowledge_gaps",
    "urban_vs_wilderness_differences",
)

#: The same pin one level down. Evidence-role metadata hangs off PacketSource,
#: so without this the researcher would silently start being asked to classify
#: every source's role and directness — with no prompt guidance on how.
LEGACY_NESTED_FIELDS = {
    "PacketSource": ("source_id", "type", "evidence_tier", "note"),
}


def research_packet_schema(
    fields: tuple[str, ...] = LEGACY_PACKET_FIELDS,
    nested_fields: dict[str, tuple[str, ...]] | None = None,
) -> dict:
    """The JSON Schema handed to the researcher, pinned to `fields`.

    Pydantic's generated schema is the source of truth for VALIDATION (the
    packet model accepts the new fields whenever a stage writes them); this
    narrows what the model is ASKED for, keeping the research prompt and the
    data model free to move at different speeds.
    """
    schema = EvidencePacket.model_json_schema()
    keep = set(fields)
    unknown = keep - set(schema.get("properties", {}))
    if unknown:
        raise ValueError(f"research schema pins unknown packet fields: {sorted(unknown)}")
    schema["properties"] = {k: v for k, v in schema["properties"].items() if k in keep}
    if "required" in schema:
        schema["required"] = [r for r in schema["required"] if r in keep]

    defs = dict(schema.get("$defs", {}))
    for def_name, def_fields in (LEGACY_NESTED_FIELDS if nested_fields is None else nested_fields).items():
        if def_name not in defs:
            raise ValueError(f"research schema pins unknown definition: {def_name}")
        d = dict(defs[def_name])
        unknown = set(def_fields) - set(d.get("properties", {}))
        if unknown:
            raise ValueError(f"research schema pins unknown {def_name} fields: {sorted(unknown)}")
        d["properties"] = {k: v for k, v in d["properties"].items() if k in def_fields}
        if "required" in d:
            d["required"] = [r for r in d["required"] if r in def_fields]
        defs[def_name] = d
    if defs:
        schema["$defs"] = reachable_defs(schema["properties"], defs)
    return schema


def reachable_defs(root: object, defs: dict) -> dict:
    """Keep only the `$defs` the pinned properties can actually reach.

    Without this, pruning a property would still ship every new model's
    definition in the prompt — paying tokens to describe fields we just
    decided not to ask for.
    """
    wanted: set[str] = set()
    frontier = [root]
    while frontier:
        node = frontier.pop()
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str) and ref.startswith("#/$defs/"):
                name = ref.removeprefix("#/$defs/")
                if name not in wanted and name in defs:
                    wanted.add(name)
                    frontier.append(defs[name])
            frontier.extend(node.values())
        elif isinstance(node, list):
            frontier.extend(node)
    return {k: v for k, v in defs.items() if k in wanted}


def validate_packet(packet: EvidencePacket, available_source_ids: set[str]) -> list[str]:
    """Deterministic cross-checks; empty list means the packet may proceed."""
    problems: list[str] = []
    packet_source_ids = {s.source_id for s in packet.sources}
    for src in packet.sources:
        if src.source_id not in available_source_ids:
            problems.append(f"packet cites source not in local corpus: {src.source_id}")
    seen_claims: set[str] = set()
    for claim in packet.claims:
        if claim.id in seen_claims:
            problems.append(f"duplicate claim id: {claim.id}")
        seen_claims.add(claim.id)
        for sid in claim.source_ids:
            if sid not in packet_source_ids:
                problems.append(f"claim {claim.id}: cites unlisted source {sid}")
    for nc in packet.numeric_claims:
        if nc.claim_id in seen_claims:
            problems.append(f"duplicate claim id: {nc.claim_id}")
        seen_claims.add(nc.claim_id)
        for sid in nc.source_ids:
            if sid not in packet_source_ids:
                problems.append(f"numeric claim {nc.claim_id}: cites unlisted source {sid}")
        if nc.verified:
            problems.append(f"numeric claim {nc.claim_id}: arrived pre-verified (must be false)")
    for mc in packet.mechanistic_claims:
        if mc.id in seen_claims:
            problems.append(f"duplicate claim id: {mc.id}")
        seen_claims.add(mc.id)
        for sid in mc.source_ids:
            if sid not in packet_source_ids:
                problems.append(f"mechanistic claim {mc.id}: cites unlisted source {sid}")
        # A claim asserting the corpus documents the mechanism must show where.
        if mc.epistemic_status in SOURCED_STATUSES and not mc.source_ids:
            problems.append(
                f"mechanistic claim {mc.id}: status "
                f"{mc.epistemic_status.value!r} asserts documented evidence but cites "
                "no source; downgrade the status or cite the source"
            )
        # ...and it cannot simultaneously be documented and be pure inference.
        if (
            mc.epistemic_status is EpistemicStatus.ESTABLISHED
            and mc.evidence_directness is ClaimDirectness.INFERENCE
        ):
            problems.append(
                f"mechanistic claim {mc.id}: 'established' cannot rest on "
                "'inference'; that is a contradiction, not a nuance"
            )
    gap_ids: set[str] = set()
    for gap in packet.evidence_gaps:
        if gap.id in gap_ids:
            problems.append(f"duplicate evidence gap id: {gap.id}")
        gap_ids.add(gap.id)
        for cid in gap.related_claim_ids:
            if cid not in seen_claims:
                problems.append(f"evidence gap {gap.id}: references unknown claim {cid}")
        for sid in gap.source_ids_added:
            if sid not in packet_source_ids:
                problems.append(f"evidence gap {gap.id}: cites unlisted source {sid}")
    if not packet.claims and not packet.numeric_claims:
        problems.append("packet contains no claims at all")
    return problems
