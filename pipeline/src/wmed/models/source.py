"""Source registry records (spec §10)."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class SourceType(str, Enum):
    CLINICAL_PRACTICE_GUIDELINE = "clinical_practice_guideline"
    CONSENSUS_STATEMENT = "consensus_statement"
    SYSTEMATIC_REVIEW = "systematic_review"
    META_ANALYSIS = "meta_analysis"
    RCT = "randomized_controlled_trial"
    OBSERVATIONAL = "observational_study"
    NARRATIVE_REVIEW = "narrative_review"
    TEXTBOOK = "textbook"
    EDUCATIONAL = "educational_resource"


class EvidenceRole(str, Enum):
    """WHAT a source is good for (research-depth upgrade §10).

    Orthogonal to ``SourceType``/``authority_tier``, which say how much
    authority a source carries for a CLINICAL recommendation. A superb
    blood-brain-barrier physiology review is a weak guideline and a strong
    mechanism source; one hierarchy cannot express both (§28).
    """

    CLINICAL_GUIDANCE = "clinical_guidance"
    CLINICAL_OUTCOMES = "clinical_outcomes"
    MECHANISM = "mechanism"
    PHYSIOLOGY = "physiology"
    PHARMACOLOGY = "pharmacology"
    EPIDEMIOLOGY = "epidemiology"
    DIAGNOSTIC_ACCURACY = "diagnostic_accuracy"
    #: A regulatory drug label. Authoritative for a drug's safety profile and
    #: for nothing else — see ROLE_ASSERTIONS below, and note its deliberate
    #: absence from CLINICAL_ROLES.
    PRESCRIBING_SAFETY = "prescribing_safety"
    #: An authenticated official regulatory label (FDA prescribing information
    #: via DailyMed/openFDA), claimed by the label adapter at retrieval. Carries
    #: the label-native assertion kinds; see ROLE_ASSERTIONS. Never assigned to
    #: a manufacturer page, an institutional drug page or a secondary reference
    #: that reproduces label text.
    REGULATORY_LABEL_NATIVE = "regulatory_label_native"


class SourceDirectness(str, Enum):
    """How far the source's population or model sits from THIS chapter's patient.

    This is what lets a chapter say the honest thing: the clinical effect is
    established in the patients the chapter is about, while the proposed
    mechanism rests on general physiology borrowed from elsewhere.

    ``CONDITION_SPECIFIC`` was ``ALTITUDE_SPECIFIC`` until 2026-08-30, the same
    defect as in :class:`ClaimDirectness` and with a worse failure mode:
    ``_directness_from_metadata`` swallows a ``ValueError``, so an unmigrated
    value would not raise — it would silently degrade every stored source's
    directness to ``None`` and lose the provenance without an error.
    """

    CONDITION_SPECIFIC = "condition_specific"
    WILDERNESS_SPECIFIC = "wilderness_specific"
    GENERAL_HUMAN_PHYSIOLOGY = "general_human_physiology"
    ANIMAL_MODEL = "animal_model"
    IN_VITRO = "in_vitro"
    EXPERT_SYNTHESIS = "expert_synthesis"
    #: Regulatory labelling: a manufacturer's text as approved by a regulator.
    #: It is human evidence, but it is not a study of any population — it is a
    #: legal document about a product, which is why it needs its own value
    #: rather than being filed under general human physiology.
    REGULATORY_LABEL = "regulatory_label"

    @classmethod
    def _missing_(cls, value):
        """Load source metadata written before the rename. Accepted, never emitted."""
        if isinstance(value, str) and value == "altitude_specific":
            return cls.CONDITION_SPECIFIC
        return None


class AssertionKind(str, Enum):
    """The CLASS of thing a claim asserts.

    Roles said what a source is good for; nothing read that when deciding what
    a source may support, so a role was in practice either fully clinical or
    fully inert. This is the vocabulary that lets deterministic code answer
    "may THIS source establish THAT?" — which is the whole point of having
    roles at all.
    """

    #: Whether a drug/intervention is used for an indication at all.
    INDICATION = "indication"
    #: Which of several options is preferred; treatment hierarchy.
    TREATMENT_HIERARCHY = "treatment_hierarchy"
    #: The dose for an indication.
    INDICATION_DOSE = "indication_dose"
    #: When to evacuate, and against what criteria.
    EVACUATION_CRITERION = "evacuation_criterion"
    #: That an intervention works, in the setting the chapter is about.
    EFFICACY = "efficacy"
    #: How something works.
    MECHANISM = "mechanism"
    #: How often, and in whom.
    EPIDEMIOLOGY = "epidemiology"
    #: How well a test performs.
    DIAGNOSTIC_ACCURACY = "diagnostic_accuracy"
    #: A drug's safety profile: contraindications, warnings, precautions,
    #: adverse reactions, interactions, organ-impairment and pregnancy or
    #: lactation labelling, formulation-specific safety. Includes a threshold
    #: attached to a safety rule ("avoid below CrCl 10 mL/min") — which is a
    #: safety boundary, NOT an indication dose.
    DRUG_SAFETY = "drug_safety"
    #: LABEL-NATIVE facts (2026-09-07): what an official regulatory label
    #: establishes about ITS OWN product — the approved indication and the
    #: labeled population. Distinct from INDICATION on purpose: a guideline
    #: establishes that a drug is used for a wilderness indication; a label
    #: establishes what a regulator approved it for. "FDA-approved for X" is
    #: a regulatory statement, never a recommendation.
    LABELED_INDICATION = "labeled_indication"
    #: The labeled regimen for the labeled indication: dose, route,
    #: frequency, titration, duration, preparation, dose adjustments. Distinct
    #: from INDICATION_DOSE (a guideline's dose for a specialty indication):
    #: an off-label dose is never a labeled regimen.
    LABELED_REGIMEN = "labeled_regimen"


#: Which assertion kinds each role may support. A role absent from this map
#: supports nothing on its own; a kind absent from a role's set is forbidden to
#: that role. Fail-closed in both directions, deliberately.
ROLE_ASSERTIONS: dict[EvidenceRole, frozenset[AssertionKind]] = {
    EvidenceRole.CLINICAL_GUIDANCE: frozenset(
        {
            AssertionKind.INDICATION,
            AssertionKind.TREATMENT_HIERARCHY,
            AssertionKind.INDICATION_DOSE,
            AssertionKind.EVACUATION_CRITERION,
            AssertionKind.EFFICACY,
            AssertionKind.DRUG_SAFETY,
        }
    ),
    EvidenceRole.CLINICAL_OUTCOMES: frozenset(
        {AssertionKind.EFFICACY, AssertionKind.EPIDEMIOLOGY, AssertionKind.DRUG_SAFETY}
    ),
    EvidenceRole.MECHANISM: frozenset({AssertionKind.MECHANISM}),
    EvidenceRole.PHYSIOLOGY: frozenset({AssertionKind.MECHANISM}),
    EvidenceRole.PHARMACOLOGY: frozenset({AssertionKind.MECHANISM}),
    EvidenceRole.EPIDEMIOLOGY: frozenset({AssertionKind.EPIDEMIOLOGY}),
    EvidenceRole.DIAGNOSTIC_ACCURACY: frozenset({AssertionKind.DIAGNOSTIC_ACCURACY}),
    # The heart of the drug-label layer. DRUG_SAFETY and nothing else: a label
    # lists an indication and a dose, but the indication it lists is the
    # REGULATOR's, not the wilderness one, and a specialty guideline that
    # recommends off-label use at a different dose is not contradicted by it.
    EvidenceRole.PRESCRIBING_SAFETY: frozenset({AssertionKind.DRUG_SAFETY}),
    # Label-native authority (2026-09-07). An AUTHENTICATED regulatory label —
    # one the DailyMed/openFDA adapter fetched and classified, never a page
    # that merely reproduces label text — is authoritative for facts native
    # to its regulatory function: what the product is approved for, in whom,
    # and how the approved product is labeled to be given. It still has no
    # standing on INDICATION / INDICATION_DOSE (the specialty, possibly
    # off-label use), TREATMENT_HIERARCHY, EFFICACY or EVACUATION_CRITERION:
    # the clinical guideline decides how the therapy is used within the
    # management of the condition.
    EvidenceRole.REGULATORY_LABEL_NATIVE: frozenset(
        {AssertionKind.LABELED_INDICATION, AssertionKind.LABELED_REGIMEN, AssertionKind.DRUG_SAFETY}
    ),
}


def role_may_support(roles: list[EvidenceRole] | set[EvidenceRole], kind: AssertionKind) -> bool:
    """May a source carrying these roles establish this class of assertion?

    Fail-closed: an unclassified source (no roles) can establish nothing.
    """
    return any(kind in ROLE_ASSERTIONS.get(r, frozenset()) for r in roles)


#: Roles for which a source may support a clinical RECOMMENDATION. Mechanism
#: and physiology sources explain; they never justify a dose or an indication.
#: PRESCRIBING_SAFETY is deliberately ABSENT: that omission is what makes
#: `supports_clinical_recommendation` return False for a drug label, so the
#: pre-existing fail-closed check enforces the new invariant with no change.
CLINICAL_ROLES = frozenset({EvidenceRole.CLINICAL_GUIDANCE, EvidenceRole.CLINICAL_OUTCOMES})

#: Directness values that are NOT human evidence. A numeric clinical claim
#: resting only on these is a red flag for the verifier, not a fact.
NON_HUMAN_DIRECTNESS = frozenset({SourceDirectness.ANIMAL_MODEL, SourceDirectness.IN_VITRO})


class SourceIdentifiers(BaseModel):
    doi: str | None = None
    pmid: str | None = None


class Source(BaseModel):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    title: str
    organization: str | None = None
    type: SourceType
    year: int | None = None
    authority_tier: int = Field(ge=1, le=5)
    identifiers: SourceIdentifiers = Field(default_factory=SourceIdentifiers)
    url: str | None = None
    supersedes: str | None = None
    superseded_by: str | None = None
    topics: list[str] = Field(default_factory=list)
    retrieved_at: datetime | None = None
    content_hash: str | None = None
    # Optional and empty by default: every registry source predating the
    # research-depth upgrade loads unchanged, and an unclassified source
    # simply carries no role claim rather than a wrong one.
    evidence_roles: list[EvidenceRole] = Field(default_factory=list)
    directness: SourceDirectness | None = None
    #: Official ALTERNATE representations of this same work — a first-party
    #: society page carrying the full guideline text beside the journal
    #: article, say. Explicit and reviewed, never inferred; the retrieval
    #: cascade tries them after the publisher's own routes and before any
    #: weaker representation is accepted.
    alternate_representations: list[str] = Field(default_factory=list)

    @property
    def is_current(self) -> bool:
        return self.superseded_by is None

    @property
    def supports_clinical_recommendation(self) -> bool:
        """True only if the source was explicitly classified as clinical.

        Fail-closed: an unclassified source returns False. Callers must treat
        that as "not established", never as "assume yes".
        """
        return any(r in CLINICAL_ROLES for r in self.evidence_roles)
