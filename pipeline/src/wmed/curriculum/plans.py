"""Topic scope plans (§7): every runnable topic gets an explicit, versioned scope.

Nine of 81 curriculum topics carry a physician-authored mechanism contract.
For the other 72 the pipeline had no statement of what the chapter must
teach, so readiness was silently skipped and a verifier could redefine the
chapter's scope on every pass. A **topic plan** closes that gap:

* it names the topic's FAMILY (mechanism, clinical management, prevention,
  operational/rescue, environmental hazard, toxicology, special populations,
  infectious/travel) and the audience;
* it states purpose and boundaries, the REQUIRED teaching questions with
  lexical facets the coverage check can test, the clinically consequential
  content, conditional requirements, optional descriptive material, accepted
  uncertainty, expected source roles and review requirements;
* it is PROVISIONAL when generated from curriculum metadata and a family
  template, and PHYSICIAN-APPROVED only when a named physician records it.

Readiness against a provisional plan is reported as exactly that —
``basis: provisional_plan`` — never as readiness against approved scope. A
mechanism contract, where one exists, remains the approved scope and the
plan wraps it rather than replacing it. Plans are frozen into the run
journal before verification (their content digest is the scope version), so
a later expansion is recorded as an expansion.

No clinical dosing section is imposed on a topic whose family has none.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

PLAN_SCHEMA_VERSION = 1


class TopicFamily(str, Enum):
    MECHANISM = "mechanism"
    CLINICAL_MANAGEMENT = "clinical_management"
    PREVENTION_PREPARATION = "prevention_preparation"
    OPERATIONAL_RESCUE = "operational_rescue"
    ENVIRONMENTAL_HAZARD = "environmental_hazard"
    TOXICOLOGY = "toxicology"
    SPECIAL_POPULATIONS = "special_populations"
    INFECTIOUS_TRAVEL = "infectious_travel"


class ApprovalStatus(str, Enum):
    PROVISIONAL = "provisional"
    PHYSICIAN_APPROVED = "physician_approved"


class TeachingQuestion(BaseModel):
    id: str
    question: str
    #: Lexical facets a packet claim must match (any term per facet, every
    #: facet). Family templates fill generic facets; the condition facet is
    #: the topic's own terms.
    facets: dict[str, list[str]] = Field(default_factory=dict)
    required: bool = True
    safety_critical: bool = False
    #: Free text for the physician: why this question is in scope.
    note: str = ""


class ConditionalRequirement(BaseModel):
    condition: str
    requirement: str
    facets: dict[str, list[str]] = Field(default_factory=dict)


class Approval(BaseModel):
    status: ApprovalStatus = ApprovalStatus.PROVISIONAL
    by: str | None = None
    on: str | None = None
    note: str = ""


class TopicPlan(BaseModel):
    schema_version: int = PLAN_SCHEMA_VERSION
    topic_id: str
    title: str
    family: TopicFamily
    audience: str
    purpose: str
    in_scope: list[str] = Field(default_factory=list)
    out_of_scope: list[str] = Field(default_factory=list)
    required_questions: list[TeachingQuestion] = Field(default_factory=list)
    clinically_consequential: list[str] = Field(default_factory=list)
    conditional_requirements: list[ConditionalRequirement] = Field(default_factory=list)
    optional_material: list[str] = Field(default_factory=list)
    accepted_uncertainty: list[str] = Field(default_factory=list)
    expected_source_roles: list[str] = Field(default_factory=list)
    review_requirements: list[str] = Field(default_factory=list)
    #: The physician-authored mechanism contract this plan wraps, if any. The
    #: contract remains the approved scope; the plan adds the family's
    #: teaching questions as provisional items around it.
    contract_id: str | None = None
    approval: Approval = Field(default_factory=Approval)
    generated_from: dict = Field(default_factory=dict)
    generated_at: str = ""

    @property
    def approved(self) -> bool:
        return self.approval.status is ApprovalStatus.PHYSICIAN_APPROVED

    def version(self) -> str:
        """Content digest of everything the scope consists of (not the
        approval record, which is provenance)."""
        body = self.model_dump(mode="json", exclude={"approval", "generated_at", "generated_from"})
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


# ------------------------------------------------------------ families


def family_for(topic) -> TopicFamily:
    """The family a curriculum entry belongs to, from its domain/category.

    Deterministic; a plan file may override it, and the override is what the
    physician reviews.
    """
    domain, category = topic.domain, topic.category
    if category == "physiology":
        return TopicFamily.MECHANISM
    if domain in ("envenomation", "plants") or topic.id.startswith("tox-") or topic.id == "marine-seafood-tox":
        return TopicFamily.TOXICOLOGY
    if domain == "populations":
        return TopicFamily.SPECIAL_POPULATIONS
    if domain == "infectious":
        return TopicFamily.INFECTIOUS_TRAVEL
    if domain in ("sar", "disaster") or topic.id in ("swiftwater-rescue", "comms-telemedicine", "event-medicine"):
        return TopicFamily.OPERATIONAL_RESCUE
    if category == "prevention" and domain in ("avalanche", "lightning", "diving", "expedition", "foundations", "gi", "heat", "altitude", "wounds"):
        return TopicFamily.ENVIRONMENTAL_HAZARD if domain in ("avalanche", "lightning") else TopicFamily.PREVENTION_PREPARATION
    return TopicFamily.CLINICAL_MANAGEMENT


#: Family templates: (id, question, relationship facet terms, required, safety_critical).
#: The condition facet is added from the topic. Terms are matched on stemmed
#: tokens by the same matcher the investigation controller uses.
_TEMPLATES: dict[TopicFamily, dict] = {
    TopicFamily.CLINICAL_MANAGEMENT: {
        "audience": "emergency and wilderness medicine clinicians managing the condition in the field and on arrival",
        "purpose": "recognise the condition, manage it with the resources of the field and decide when and how to evacuate",
        "questions": [
            ("recognition", "How is the condition recognised and staged in the field, including the findings that distinguish it from its mimics?",
             ["diagnosis", "diagnose", "diagnosed", "diagnostic", "recognition", "recognize", "recognized", "signs", "symptoms", "criteria", "classification", "staging", "grade", "severity"], True, False),
            ("pathophysiology", "What is the essential pathophysiology a clinician needs to reason about the presentation?",
             ["pathophysiology", "pathophysiologic", "mechanism", "mechanisms", "physiology", "physiologic", "physiological", "cause", "causes", "caused"], True, False),
            ("field_management", "What is the field management, including any medication, its dose, route and timing, and what must be avoided?",
             ["treatment", "treat", "treated", "management", "manage", "managed", "dose", "dosing", "mg", "administer", "administered", "administration", "therapy", "rewarming", "cooling", "fluids", "fluid", "analgesia"], True, True),
            ("evacuation", "What are the evacuation and escalation criteria, and what care continues during transport?",
             ["evacuation", "evacuate", "evacuated", "transport", "transported", "hospital", "referral", "refer", "escalation", "definitive"], True, True),
            ("prevention", "How is the condition prevented or its risk reduced before and during the activity?",
             ["prevention", "prevent", "prevented", "prophylaxis", "prophylactic", "risk reduction", "acclimatization", "acclimatize", "avoid", "avoidance"], True, False),
            ("pitfalls", "What are the common errors and the situations in which standard advice does not apply?",
             ["pitfall", "pitfalls", "error", "errors", "caution", "contraindicated", "contraindication", "contraindications", "should not", "avoid", "harmful"], False, False),
        ],
        "conditional": [
            ("the condition has a drug therapy", "each drug: indication, dose, route, frequency, maximum, contraindications, and the labeled versus off-label status",
             {"relationship": ["dose", "dosing", "contraindicated", "contraindication", "mg", "route", "frequency"]}),
            ("children, pregnancy or older adults are at particular risk", "the population-specific modifications",
             {"population": ["children", "child", "pediatric", "pregnancy", "pregnant", "older", "elderly"]}),
        ],
        "consequential": ["medication doses and maximums", "diagnostic thresholds", "evacuation criteria", "contraindications and things to avoid"],
        "optional": ["historical treatments", "epidemiology beyond incidence and risk factors", "cohort demographics"],
        "uncertainty": ["evidence is often observational or extrapolated from hospital settings; the chapter says so where it applies"],
        "sources": ["current clinical practice guideline (WMS or equivalent) as the primary authority", "systematic reviews and trials for effectiveness", "regulatory label for any labeled regimen"],
        "review": ["physician review of every dose, threshold and evacuation criterion", "scope approval of this plan before publication"],
    },
    TopicFamily.MECHANISM: {
        "audience": "clinicians who need the physiology behind the clinical chapters that build on this one",
        "purpose": "explain the physiology causally, from the environmental stressor to the compensations, the failure modes and the clinically important consequences",
        "questions": [
            ("stressor_to_response", "How does the environmental stressor produce the primary physiological change, and by what mechanism?",
             ["mechanism", "mechanisms", "physiology", "physiologic", "physiological", "response", "responses", "pressure", "temperature", "hypoxia", "hypoxemia", "hypoxic", "oxygen"], True, False),
            ("compensation", "What acute and longer-term compensations occur, over what time course?",
             ["acclimatization", "acclimatize", "acclimatized", "compensation", "compensatory", "compensate", "adaptation", "adapt", "adaptive", "ventilation", "ventilatory", "cardiovascular", "renal", "hematologic", "time course", "days", "weeks"], True, False),
            ("failure_modes", "How and why do the compensations fail, and what clinical syndromes result?",
             ["failure", "fail", "fails", "syndrome", "illness", "edema", "injury", "injuries", "decompensation", "decompensate", "sickness"], True, False),
            ("clinical_consequences", "Which clinically important consequences follow, and what do they imply for management taught elsewhere?",
             ["clinical", "clinically", "implication", "implications", "management", "performance", "exercise", "sleep", "cognitive", "cognition"], True, False),
            ("uncertainty", "Which parts of the model remain unsettled?",
             ["unknown", "unresolved", "uncertain", "uncertainty", "controversy", "controversial", "further study", "not established", "unclear", "inconsistent"], False, False),
        ],
        "conditional": [],
        "consequential": ["numeric physiological thresholds the clinical chapters rely on", "direction of each causal relationship"],
        "optional": ["study cohort demographics", "measurement methodology", "historical models"],
        "uncertainty": ["individual variability and unresolved mechanisms are stated, not resolved"],
        "sources": ["physiology reviews and primary human studies", "the current clinical guideline where it states physiology"],
        "review": ["physician review of causal claims and any thresholds", "scope approval of this plan before publication"],
    },
    TopicFamily.PREVENTION_PREPARATION: {
        "audience": "clinicians advising or accompanying groups before and during the activity",
        "purpose": "state what reduces risk before and during exposure, what to prepare, and how to recognise early failure of prevention",
        "questions": [
            ("risk_factors", "What are the risk factors and exposures the preparation addresses?", ["risk", "risks", "factor", "factors", "exposure", "incidence"], True, False),
            ("preventive_measures", "Which preventive measures work, with what evidence, and how are they applied?",
             ["prevention", "prevent", "prevents", "prophylaxis", "reduce", "reduces", "measure", "measures", "protect", "protection", "protective", "acclimatization", "hydration", "clothing", "equipment"], True, True),
            ("preparation", "What preparation, equipment or planning is required, and what are its limits?", ["preparation", "prepare", "prepared", "plan", "planning", "equipment", "kit", "kits", "training", "checklist"], True, False),
            ("early_recognition", "How is early failure of prevention recognised and acted on?", ["early", "recognition", "recognize", "warning", "signs", "symptoms", "monitor", "monitoring"], True, False),
            ("limits", "Where does the evidence for prevention stop, and what remains judgment?", ["uncertain", "uncertainty", "limited evidence", "judgment", "expert opinion", "unknown"], False, False),
        ],
        "conditional": [("a preventive medication is used", "its dose, timing, contraindications and labeled status", {"relationship": ["dose", "dosing", "mg", "contraindicated", "contraindication", "timing"]})],
        "consequential": ["any preventive medication regimen", "quantitative exposure thresholds", "equipment specifications that carry safety weight"],
        "optional": ["history of the practice", "cost comparisons"],
        "uncertainty": ["much prevention evidence is observational; the chapter grades it rather than asserting it"],
        "sources": ["current guideline or consensus statement", "cohort and trial evidence for effectiveness"],
        "review": ["physician review of regimens and thresholds", "scope approval of this plan before publication"],
    },
    TopicFamily.OPERATIONAL_RESCUE: {
        "audience": "clinicians working with search, rescue, evacuation and transport systems",
        "purpose": "explain how the operation works, what the clinician's role and decisions are, the safety constraints, and the evidence on outcomes",
        "questions": [
            ("system_and_roles", "How is the operation organised — who does what, under which authority, and where does the clinician fit?",
             ["organised", "organized", "organisation", "organization", "role", "roles", "authority", "coordination", "coordinate", "team", "command", "agency", "agencies", "crew"], True, False),
            ("decision_criteria", "What decisions does the clinician make (activation, mode, timing, destination) and on what criteria?",
             ["criteria", "criterion", "decision", "decisions", "activation", "activate", "activated", "indication", "indications", "indicated", "trigger", "triggers", "threshold", "selection", "select"], True, True),
            ("safety_constraints", "What safety constraints and hazards govern the operation, and how are they managed?",
             ["safety", "safe", "hazard", "hazards", "risk", "risks", "weather", "landing", "terrain", "protect", "protection", "rotor", "avalanche"], True, True),
            ("patient_care_in_operation", "What patient care is possible, altered or precluded during the operation?", ["care", "monitor", "monitoring", "packaging", "package", "immobilization", "immobilize", "analgesia", "oxygen", "altitude", "vibration", "noise"], True, False),
            ("outcomes_evidence", "What does the outcome evidence show, including where it shows no difference or is inconclusive?",
             ["outcome", "outcomes", "mortality", "survival", "benefit", "no difference", "evidence"], True, False),
            ("jurisdiction", "Which elements are jurisdiction-specific, and how should examples be labelled?", ["jurisdiction", "jurisdictions", "regulation", "regulations", "regulatory", "national", "state", "country", "faa", "local"], False, False),
        ],
        "conditional": [("aircraft or vehicles are involved", "their operational limits are stated only from operator or regulator sources, never generalised across types",
                         {"relationship": ["range", "ceiling", "capacity", "limit", "limits", "regulation"]})],
        "consequential": ["activation and destination criteria", "safety constraints that protect crew and patient", "any drug or device used in transport"],
        "optional": ["aircraft specifications beyond what a clinician needs", "history of the service", "cost data"],
        "uncertainty": ["outcome evidence is largely observational; lack of statistical significance is reported as such, not as evidence of no effect"],
        "sources": ["operator or regulator documents for operational limits", "position statements for roles and criteria", "outcome studies and reviews"],
        "review": ["physician review of decision criteria", "operational review of jurisdiction-specific content", "scope approval of this plan before publication"],
    },
    TopicFamily.ENVIRONMENTAL_HAZARD: {
        "audience": "clinicians advising groups exposed to the hazard and responding to its consequences",
        "purpose": "explain the hazard, how exposure is assessed and avoided, and the immediate response when avoidance fails",
        "questions": [
            ("hazard_mechanism", "What is the hazard and by what mechanism does it injure?", ["mechanism", "mechanisms", "injury", "injuries", "hazard", "energy", "force", "burial", "strike"], True, False),
            ("assessment", "How is the hazard assessed or forecast, and by whom?", ["assess", "assessment", "forecast", "forecasting", "warning", "danger", "scale", "rating", "predict", "prediction"], True, False),
            ("avoidance", "What avoidance and protective behaviours are recommended, and with what evidence?", ["avoid", "avoidance", "protect", "protection", "safe", "safety", "shelter", "position", "timing", "route"], True, True),
            ("immediate_response", "What is the immediate response when exposure occurs, including rescue priorities?", ["rescue", "response", "immediate", "first aid", "triage", "priority", "priorities"], True, True),
            ("limits", "What remains uncertain about assessment or avoidance?", ["uncertain", "uncertainty", "limited", "judgment"], False, False),
        ],
        "conditional": [],
        "consequential": ["avoidance thresholds and timing rules", "rescue priorities"],
        "optional": ["hazard climatology", "equipment product detail"],
        "uncertainty": ["hazard forecasting carries inherent uncertainty; the chapter states it"],
        "sources": ["hazard authority guidance (forecast centres, national bodies)", "current medical guideline for the response"],
        "review": ["physician and operational review", "scope approval of this plan before publication"],
    },
    TopicFamily.TOXICOLOGY: {
        "audience": "clinicians managing envenomation or poisoning in the field and in transit",
        "purpose": "recognise the exposure, manage it with field resources, know the antidote or antivenom decisions, and evacuate appropriately",
        "questions": [
            ("agents_and_recognition", "Which agents or organisms are involved and how is the exposure recognised and graded?", ["species", "agent", "agents", "toxin", "toxins", "venom", "recognition", "recognize", "signs", "grade", "grading", "severity"], True, False),
            ("toxin_effects", "What are the toxin's effects and their time course?", ["effect", "effects", "toxicity", "coagulopathy", "coagulation", "neurotoxic", "neurotoxicity", "local", "systemic", "onset", "hours"], True, False),
            ("field_management", "What is the field management — what to do and what NOT to do?", ["management", "manage", "treatment", "treat", "immobilization", "immobilize", "pressure", "should not", "avoid", "analgesia", "first aid"], True, True),
            ("antidote_antivenom", "When is antivenom or an antidote indicated, in what dose, and with what precautions?", ["antivenom", "antivenin", "antidote", "vial", "vials", "dose", "indicated", "indication", "anaphylaxis", "precaution", "precautions"], True, True),
            ("evacuation_observation", "What are the evacuation and observation criteria?", ["evacuation", "evacuate", "observation", "observed", "hours", "monitor", "monitoring", "hospital", "discharge"], True, True),
            ("pitfalls", "What are the common errors and discredited interventions?", ["tourniquet", "suction", "incision", "ice", "electric", "not recommended", "harm", "harmful"], False, False),
        ],
        "conditional": [("an antivenom is used", "product, initial dose, repeat dosing, maximum, and adverse reaction management from the label or guideline",
                         {"relationship": ["vial", "vials", "dose", "repeat", "maximum", "reaction", "reactions"]})],
        "consequential": ["antivenom/antidote indications and doses", "observation periods", "interventions that cause harm"],
        "optional": ["natural history of the organism", "taxonomy beyond clinical relevance"],
        "uncertainty": ["regional variation in species and products is stated; the chapter does not generalise a product across regions"],
        "sources": ["current clinical practice guideline", "product label for any antivenom regimen", "poison-centre guidance"],
        "review": ["physician review of every dose and observation period", "scope approval of this plan before publication"],
    },
    TopicFamily.SPECIAL_POPULATIONS: {
        "audience": "clinicians counselling or accompanying the population in wilderness settings",
        "purpose": "state how the population's physiology or condition changes risk, preparation, management and evacuation decisions",
        "questions": [
            ("population_physiology", "How does the population's physiology or condition alter the response to the environment?", ["physiology", "physiologic", "physiological", "condition", "risk", "response", "differ", "differs", "different"], True, False),
            ("risk_and_screening", "What are the specific risks and how is fitness or readiness assessed?", ["screening", "screen", "assess", "assessment", "risk", "fitness", "contraindicated", "contraindication", "clearance"], True, True),
            ("management_modifications", "Which management or medication modifications apply?", ["modification", "modifications", "modify", "adjust", "adjustment", "dose", "medication", "medications", "management", "insulin", "glucose"], True, True),
            ("evacuation_thresholds", "What are the population-specific evacuation thresholds?", ["evacuation", "evacuate", "threshold", "lower threshold", "earlier"], True, True),
            ("counselling", "What counselling and preparation are recommended?", ["counseling", "counselling", "counsel", "advice", "preparation", "prepare", "plan", "planning", "supplies"], False, False),
        ],
        "conditional": [],
        "consequential": ["medication adjustments", "screening contraindications", "evacuation thresholds"],
        "optional": ["general travel advice not specific to the population"],
        "uncertainty": ["evidence in these populations is often extrapolated; the chapter says so"],
        "sources": ["guideline or consensus for the population", "primary studies in the population where they exist"],
        "review": ["physician review of modifications and thresholds", "scope approval of this plan before publication"],
    },
    TopicFamily.INFECTIOUS_TRAVEL: {
        "audience": "clinicians preventing and managing infection in wilderness and travel settings",
        "purpose": "recognise the infections in scope, prevent exposure, treat in the field where appropriate, and escalate",
        "questions": [
            ("agents_and_epidemiology", "Which agents and exposures are in scope, and what is their epidemiology?", ["pathogen", "pathogens", "organism", "organisms", "vector", "incidence", "endemic", "exposure", "transmission", "transmitted"], True, False),
            ("prevention", "What prevents infection — vaccines, chemoprophylaxis, behaviour, vector control?", ["vaccine", "vaccination", "vaccinated", "prophylaxis", "prophylactic", "prevention", "prevent", "repellent", "nets", "avoid"], True, True),
            ("recognition", "How is the infection recognised, and when should it be suspected?", ["recognition", "recognize", "signs", "symptoms", "suspect", "suspected", "incubation", "fever", "rash"], True, False),
            ("field_treatment", "What field treatment is appropriate, with which drugs, doses and durations?", ["treatment", "treat", "antibiotic", "antibiotics", "dose", "mg", "duration", "days", "therapy"], True, True),
            ("escalation", "When must the patient be evacuated or referred?", ["evacuation", "evacuate", "referral", "refer", "hospital", "escalation", "red flag"], True, True),
            ("pitfalls", "What are the common errors and resistance or safety caveats?", ["resistance", "resistant", "caution", "contraindicated", "contraindication", "pitfall", "pitfalls", "should not"], False, False),
        ],
        "conditional": [("a vaccine or chemoprophylaxis is recommended", "schedule, timing before travel, contraindications and labeled status", {"relationship": ["schedule", "dose", "weeks before", "contraindicated", "contraindication"]})],
        "consequential": ["drug doses and durations", "prophylaxis schedules", "escalation criteria"],
        "optional": ["microbiology beyond clinical relevance", "historical outbreaks"],
        "uncertainty": ["regional resistance patterns change; the chapter dates its statements"],
        "sources": ["public health guidance (CDC, WHO, national bodies)", "specialty guideline (IDSA, ISTM)", "regulatory label for regimens"],
        "review": ["physician review of regimens and schedules", "scope approval of this plan before publication"],
    },
}


_GENERIC_TITLE_WORDS = frozenset({
    "physiology", "in", "of", "the", "extreme", "environments", "environment", "wilderness", "austere", "emergencies",
    "emergency", "medicine", "medical", "and", "&", "for", "with", "prevention", "management", "care", "injury", "injuries",
    "illness", "strategy", "strategies", "considerations", "issues", "special", "remote", "settings",
})


def _condition_terms(topic) -> list[str]:
    """The condition facet: the topic's own search vocabulary, else phrases
    cut from its title with the generic words removed, plus the domain word
    when it is a real term ("altitude", "cold", "heat", "diving", ...)."""
    terms = list(topic.search_terms or [])
    if not terms:
        import re

        for part in re.split(r"\s+(?:and|&|or)\s+|[,:;/()]", topic.title):
            words = [w for w in part.split() if w.lower() not in _GENERIC_TITLE_WORDS]
            if not words:
                continue
            phrase = " ".join(words).strip()
            if phrase and phrase.lower() not in {t.lower() for t in terms}:
                terms.append(phrase)
            if len(words) > 1 and words[-1].lower() not in {t.lower() for t in terms}:
                terms.append(words[-1])
    if topic.domain in ("altitude", "cold", "heat", "diving", "marine", "avalanche", "lightning", "drowning", "trauma", "burns") \
            and topic.domain not in {t.lower() for t in terms}:
        terms.append(topic.domain)
    return terms[:8] or [topic.title]


def generate_plan(topic, *, contract=None, family: TopicFamily | None = None) -> TopicPlan:
    """A provisional plan from the curriculum entry and its family template.

    When a mechanism contract exists it is wrapped: the contract stays the
    approved scope (`contract_id`), and the family questions are added as
    provisional teaching questions around it.
    """
    fam = family or family_for(topic)
    t = _TEMPLATES[fam]
    cond = _condition_terms(topic)
    questions = [
        TeachingQuestion(id=qid, question=q, facets={"condition": cond, "relationship": rel}, required=req, safety_critical=safe)
        for qid, q, rel, req, safe in t["questions"]
    ]
    conditional = [ConditionalRequirement(condition=c, requirement=r, facets={"condition": cond, **f}) for c, r, f in t["conditional"]]
    plan = TopicPlan(
        topic_id=topic.id, title=topic.title, family=fam, audience=t["audience"],
        purpose=f"{t['purpose']} — for {topic.title}",
        in_scope=[f"{topic.title} as the curriculum entry defines it (domain {topic.domain}, category {topic.category})"],
        out_of_scope=[f"related topics covered elsewhere: {', '.join(topic.related)}" if topic.related else "content that belongs to a related chapter"],
        required_questions=questions, clinically_consequential=list(t["consequential"]), conditional_requirements=conditional,
        optional_material=list(t["optional"]), accepted_uncertainty=list(t["uncertainty"]), expected_source_roles=list(t["sources"]),
        review_requirements=list(t["review"]),
        contract_id=getattr(contract, "topic_id", None) if contract is not None else None,
        generated_from={"template": fam.value, "curriculum": {"domain": topic.domain, "category": topic.category,
                                                                "priority": topic.priority.value, "difficulty": topic.difficulty.value,
                                                                "search_terms": list(topic.search_terms or []), "expected_sources": list(topic.expected_sources or [])}},
        generated_at=datetime.now(UTC).isoformat(),
    )
    if contract is not None:
        plan.in_scope.append(f"the physician-authored mechanism contract ({len(contract.requirements)} requirement(s)) is the approved scope; "
                             "the questions below are provisional additions")
    return plan


# ------------------------------------------------------------ files


def plans_dir(curriculum_dir: Path) -> Path:
    return curriculum_dir / "topic-plans"


def plan_path(curriculum_dir: Path, topic_id: str) -> Path:
    return plans_dir(curriculum_dir) / f"{topic_id}.yaml"


def load_plan(curriculum_dir: Path, topic_id: str) -> TopicPlan | None:
    p = plan_path(curriculum_dir, topic_id)
    if not p.is_file():
        return None
    return TopicPlan.model_validate(yaml.safe_load(p.read_text()))


def save_plan(curriculum_dir: Path, plan: TopicPlan) -> Path:
    from wmed.ioutil import atomic_write_text

    d = plans_dir(curriculum_dir)
    d.mkdir(parents=True, exist_ok=True)
    p = plan_path(curriculum_dir, plan.topic_id)
    header = ("# Topic scope plan. GENERATED and PROVISIONAL unless approval.status says physician_approved.\n"
              "# Edit freely; the content digest (`wmed plan-topic <id>`) is the scope version a run freezes.\n")
    atomic_write_text(p, header + yaml.safe_dump(plan.model_dump(mode="json"), sort_keys=False, allow_unicode=True, width=110))
    return p


# ------------------------------------------------------------ coverage


class QuestionCoverage(BaseModel):
    id: str
    question: str
    required: bool
    safety_critical: bool
    satisfied: bool
    claim_ids: list[str] = Field(default_factory=list)


class PlanCoverage(BaseModel):
    topic_id: str
    plan_version: str
    basis: str  # provisional_plan | physician_approved_plan
    questions: list[QuestionCoverage] = Field(default_factory=list)

    @property
    def required_unsatisfied(self) -> list[QuestionCoverage]:
        return [q for q in self.questions if q.required and not q.satisfied]

    @property
    def summary(self) -> dict:
        req = [q for q in self.questions if q.required]
        return {"basis": self.basis, "required": len(req), "required_satisfied": sum(1 for q in req if q.satisfied),
                "optional": len(self.questions) - len(req),
                "optional_satisfied": sum(1 for q in self.questions if not q.required and q.satisfied)}


def _groups(facets: dict[str, list[str]]):
    from wmed.investigation.models import ConceptGroup

    return [ConceptGroup(role=role, terms=terms) for role, terms in facets.items() if terms]


def check_plan_coverage(plan: TopicPlan, packet) -> PlanCoverage:
    """Which teaching questions at least one packet claim answers lexically
    (every facet matched in one claim). A lexical match is evidence for a
    reviewer, not a certification; the verifier still reads the chapter."""
    from wmed.investigation.diagnose import packet_items
    from wmed.investigation.local import concept_groups_cover

    items = packet_items(packet)
    out = PlanCoverage(topic_id=plan.topic_id, plan_version=plan.version(),
                       basis="physician_approved_plan" if plan.approved else "provisional_plan")
    for q in plan.required_questions:
        groups = _groups(q.facets)
        required_roles = {g.role for g in groups}
        hits = [cid for cid, text, _ in items if required_roles and required_roles <= set(concept_groups_cover(text, groups))]
        out.questions.append(QuestionCoverage(id=q.id, question=q.question, required=q.required, safety_critical=q.safety_critical,
                                              satisfied=bool(hits), claim_ids=hits[:8]))
    return out


def draft_covers(plan: TopicPlan, markdown: str) -> dict[str, bool]:
    """Which teaching questions some paragraph of the draft addresses (for
    the verification preflight's scope-item check)."""
    import re

    from wmed.investigation.local import concept_groups_cover

    paras = [p for p in re.split(r"\n\s*\n", markdown) if p.strip()]
    out: dict[str, bool] = {}
    for q in plan.required_questions:
        groups = _groups(q.facets)
        roles = {g.role for g in groups}
        out[q.id] = any(roles <= set(concept_groups_cover(p, groups)) for p in paras) if roles else False
    return out


def gaps_for_uncovered(plan: TopicPlan, coverage: PlanCoverage, *, topic=None) -> list:
    """Investigation questions for the unsatisfied REQUIRED teaching
    questions, for the shared controller. Provisional-plan gaps are marked
    as such in `why_it_matters` and are never a reason to narrow the plan."""
    from wmed.models.gaps import EvidenceGap, GapImportance, GapOrigin, GapType

    gaps = []
    by_id = {q.id: q for q in plan.required_questions}
    for qc in coverage.required_unsatisfied:
        q = by_id[qc.id]
        gaps.append(EvidenceGap(
            id=f"plan-{plan.topic_id}-{q.id}".lower().replace("_", "-"),
            question=q.question, type=GapType.CLINICAL_GUIDANCE_GAP if plan.family is not TopicFamily.MECHANISM else GapType.MECHANISM_GAP,
            importance=GapImportance.CRITICAL if q.safety_critical else GapImportance.HIGH,
            why_it_matters=f"required teaching question of the {coverage.basis} for {plan.topic_id} (family {plan.family.value}, scope version {coverage.plan_version[:12]})",
            current_evidence_summary="No packet claim matches every facet of this question.",
            missing_information=f"A source statement answering: {q.question} Facets — " + "; ".join(f"{k}: {' | '.join(v)}" for k, v in q.facets.items()),
            likely_resolvable_with_search=True, origins=[GapOrigin.CONTRACT_COVERAGE_DEFICIT],
            requirement_id=f"plan:{q.id}", concept_group="plan", deficit_kind="teaching_question",
        ))
    return gaps


def scope_block(plan: TopicPlan) -> str:
    """The plan rendered for a model prompt: what THIS chapter owes its reader
    and what it does not, so a writer neither invents management content for
    a physiology chapter nor declines one for lacking it, and a verifier
    judges the chapter against the same frozen scope."""
    status = "PHYSICIAN-APPROVED" if plan.approved else "PROVISIONAL (generated; not physician-approved; publication needs scope approval)"
    lines = [
        f"## Chapter scope — topic plan (family: {plan.family.value}; {status}; scope version {plan.version()[:12]})",
        f"Audience: {plan.audience}",
        f"Purpose: {plan.purpose}",
        "In scope: " + "; ".join(plan.in_scope),
        "Out of scope (covered by other chapters): " + "; ".join(plan.out_of_scope),
        "Required teaching questions (the chapter must answer each from the packet, or say plainly that the evidence does not):",
    ]
    lines += [f"  - [{q.id}]{' (safety-critical)' if q.safety_critical else ''} {q.question}" for q in plan.required_questions if q.required]
    optional = [q for q in plan.required_questions if not q.required]
    if optional:
        lines.append("Optional teaching questions (welcome when the packet supports them; never a reason to decline):")
        lines += [f"  - [{q.id}] {q.question}" for q in optional]
    if plan.conditional_requirements:
        lines.append("Conditional requirements:")
        lines += [f"  - if {c.condition}: {c.requirement}" for c in plan.conditional_requirements]
    lines.append("Clinically consequential content (every figure needs an explicit packet claim): " + "; ".join(plan.clinically_consequential))
    lines.append("Optional descriptive material: " + "; ".join(plan.optional_material))
    lines.append("Accepted uncertainty: " + "; ".join(plan.accepted_uncertainty))
    if plan.family is not TopicFamily.CLINICAL_MANAGEMENT:
        lines.append(
            f"This is a {plan.family.value.replace('_', ' ')} chapter, not a clinical-management chapter: it owes NO treatment "
            "regimens, doses, oxygen targets or evacuation thresholds of its own. Where the required section headings ask for "
            "management or evacuation content, write briefly what this chapter's subject implies for the clinical chapters "
            "named as out of scope, citing only packet claims, and point the reader there. The absence of such content is NOT "
            "grounds to return insufficient_evidence; decline only when the packet cannot support this scope's REQUIRED "
            "teaching questions."
        )
    return "\n".join(lines)
