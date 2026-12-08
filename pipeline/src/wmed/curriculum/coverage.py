"""Mechanistic coverage contracts (§33, research-depth upgrade).

Phase F established that the writer can only be as causal as the packet's
mechanistic coverage allows: asked to explain a chain the packet does not
cover, a model fills the vacuum, and the verifier then flags the invention as a
critical error. A coverage contract turns that from a surprise at verification
into a precondition that can be checked before a draft is paid for.

It also answers "which gaps must we close?". Closing every open gap is spend
without a reader-visible benefit; closing the ones that leave a CONTRACTED
requirement uncovered is exactly the necessary work.

Coverage of a CHAIN is a conjunction over its links, not a count over its
vocabulary. That distinction is the point of `required_groups`: each group
names one link and must be satisfied on its own, so several words from one
well-evidenced link can no longer stand in for links that have nothing at all.
Substring matching survives as an inexpensive candidate matcher; it no longer
decides anything by itself, because the decision is the conjunction.

Epistemic status is carried into the decision rather than ignored. A group
declares which statuses may satisfy it, so a group whose teaching objective IS
the uncertainty is satisfied by a claim the packet marks `unresolved`. Coverage
asks whether the chapter can honestly TEACH the required question — not whether
the science has answered it.

A contract is a human statement of intent about what a chapter owes its reader,
and a coverage report is evidence for a decision, never an automatic gate.
Nothing here blocks publication.
"""

from __future__ import annotations

import re
from enum import Enum
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, Field, model_serializer, model_validator

from wmed.ioutil import read_yaml
from wmed.models.acceptance import CoverageSummary
from wmed.models.criteria import AuthoredCriterion, CriteriaBasis, LegacyResolution
from wmed.models.evidence import (
    ClaimDirectness,
    ClaimKind,
    EpistemicStatus,
    EvidencePacket,
    MechanisticClaim,
)
from wmed.models.gaps import EvidenceGap
from wmed.models.source import AssertionKind


class ContractDomain(str, Enum):
    """The conceptual territory a coverage contract claims.

    A contract governs its domain and nothing else. Without this, a low
    similarity score has two possible causes that cannot be told apart: the
    contract is missing something it should cover, or the question belongs to
    ground the contract never claimed. Collapsing them produces confidently
    wrong advice — "add this concept to the mechanism contract" for an
    epidemiology question.
    """

    MECHANISM = "mechanism"
    CLINICAL_MANAGEMENT = "clinical_management"
    DRUG_SAFETY = "drug_safety"
    DIAGNOSIS = "diagnosis"
    EPIDEMIOLOGY = "epidemiology"
    PREVENTION = "prevention"
    EVACUATION = "evacuation"
    OTHER = "other"


#: Statuses that may satisfy a group when it does not say otherwise: all of
#: them EXCEPT ``SPECULATIVE``, because a mechanism the field has not settled
#: is still a mechanism the chapter must be able to discuss honestly, while a
#: speculative one is not evidence that a contracted link is taught. A group
#: that genuinely teaches a speculative mechanism must say so by listing
#: ``speculative`` in its own ``accepts`` — the exclusion is a policy choice,
#: not an oversight, and `check_group` reports every claim it rejects for
#: status in ``rejected_claim_ids`` so the choice is visible.
ALL_STATUSES: tuple[EpistemicStatus, ...] = (
    EpistemicStatus.ESTABLISHED,
    EpistemicStatus.SUPPORTED,
    EpistemicStatus.PLAUSIBLE,
    EpistemicStatus.UNRESOLVED,
)


class ScopeMode(str, Enum):
    """Whether a link is about a specific intervention or shared physiology.

    INVARIANT: intervention-specific evidence must establish the
    intervention's causal ENTRY POINT into a pathway. Once that connection
    exists, appropriately scoped general physiology may support the downstream
    shared links — "metabolic acidosis raises ventilatory drive" is the same
    physiology whether acetazolamide or altitude produced the acidosis, and
    demanding the drug's name at every step would reject the right evidence.

    What must never happen is the reverse: generic pathway physiology standing
    in for the entry point. "Calcium channels participate in hypoxic pulmonary
    vasoconstriction" is not an answer to "how does nifedipine work?".
    """

    ENTITY_SPECIFIC = "entity_specific"
    SHARED_PATHWAY = "shared_pathway"


#: Claim kinds a group draws on when it does not say otherwise. Mechanistic
#: only, so nothing changes for a group written before this existed: admitting
#: clinical claims is an explicit, per-group decision.
DEFAULT_CLAIM_KINDS: tuple[ClaimKind, ...] = (ClaimKind.MECHANISTIC,)


class ConceptGroup(BaseModel):
    """One LINK of a causal chain the chapter must be able to explain.

    The group, not the individual concept, is the unit of coverage. Its
    `concepts` are alternative wordings for the same link — any one of them
    matching is enough — and the group as a whole must be satisfied before the
    requirement containing it can be.
    """

    name: str
    concepts: list[str] = Field(min_length=1)
    #: Which epistemic statuses may satisfy this link. Narrow it to
    #: {UNRESOLVED, PLAUSIBLE} for a group whose teaching objective is the
    #: uncertainty itself: there, a claim saying the science is unsettled is
    #: the evidence, and demanding an ESTABLISHED claim would demand research
    #: that cannot succeed.
    accepts: list[EpistemicStatus] = Field(default_factory=lambda: list(ALL_STATUSES))
    #: Named things a claim must be ABOUT — a drug, an agent, a process.
    #: "Calcium channels participate in hypoxic pulmonary vasoconstriction" is
    #: background physiology; it does not answer "why does nifedipine work?".
    required_entities: list[str] = Field(default_factory=list)
    #: The syndrome or system a claim must fall within. "HAPE occurs in
    #: susceptible individuals" does not teach cerebral susceptibility in AMS.
    required_scope: list[str] = Field(default_factory=list)
    #: Which STRUCTURED CLAIM MODELS may satisfy this link. Defaults to
    #: mechanistic only. A causal teaching chain may legitimately terminate in
    #: a clinical phenotype — "cerebral pathophysiology -> neurologic
    #: dysfunction -> ataxia and altered mentation" — and the phenotype is
    #: properly established by a clinical claim. Requiring a MechanisticClaim
    #: there would invite fabricating one to satisfy the schema.
    accepted_claim_types: list[ClaimKind] = Field(
        default_factory=lambda: list(DEFAULT_CLAIM_KINDS)
    )
    min_claims: int = 1
    #: A link the chapter would LIKE to teach but does not promise. Missing
    #: optional groups are reported and do not block the writer; missing
    #: required ones do. Defaults False, so every group in every contract
    #: written before this field is required exactly as it always was.
    optional: bool = False
    #: What CLASS of thing this link teaches, in the existing assertion
    #: vocabulary. Present only to let a deficit inherit the risk the project
    #: already knows how to grade — a group teaching an indication dose is not
    #: the same kind of missing as one teaching a physiological direction. Not
    #: a second high-risk detector: it reuses `AssertionKind` and nothing here
    #: infers it from wording.
    assertion_kinds: list[AssertionKind] = Field(default_factory=list)
    #: Free text for the physician reading the coverage report.
    note: str = ""

    @property
    def subject_terms(self) -> list[str]:
        return [*self.required_entities, *self.required_scope]

    @property
    def is_subject_constrained(self) -> bool:
        return bool(self.subject_terms)

    @property
    def scope_mode(self) -> ScopeMode:
        """Declared by whether the link names entities it must be about.

        Derived rather than stored: a second field could disagree with
        `required_entities`, and then the contract would say one thing while
        the checker did another.
        """
        return (
            ScopeMode.ENTITY_SPECIFIC
            if self.required_entities
            else ScopeMode.SHARED_PATHWAY
        )


class CoverageRequirement(BaseModel):
    id: str
    must_explain: str
    #: NEW form: the chain, link by link. Preferred.
    required_groups: list[ConceptGroup] = Field(default_factory=list)
    #: LEGACY flat form. Kept so contracts and tests written before groups
    #: existed keep working unchanged; a requirement using it is scored the old
    #: way and the report says so.
    concepts: list[str] = Field(default_factory=list)
    #: OPTIONAL explicit checklist of the sub-items `must_explain` enumerates,
    #: one verification unit each (`wmed.verification.units`). When absent the
    #: units are derived from the prose; an author who finds the derived
    #: split wrong states the list here. Never read by coverage scoring.
    facets: list[str] = Field(default_factory=list)
    #: OPTIONAL authored verification criteria (`wmed.models.criteria`): the
    #: explicit checklist the criteria verifier engine evaluates. Absent on
    #: every contract written before 2026-09-15; such a requirement stays on
    #: the legacy verifier path and is never silently migrated. Never read by
    #: coverage scoring.
    criteria: list[AuthoredCriterion] = Field(default_factory=list)
    min_concepts: int = 3
    min_claims: int = 1
    #: How `criteria` relate to the legacy checklist (`wmed.models.criteria`):
    #: "migrated" (default) carries forward the frozen legacy baseline units;
    #: "native" has no legacy lineage. Never read by coverage scoring.
    criteria_basis: CriteriaBasis = "migrated"
    #: Author resolutions for frozen legacy units no criterion carries. Each is
    #: a review item, never self-approving. Never read by coverage scoring.
    legacy_resolutions: list[LegacyResolution] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _omit_new_defaults(self, handler):
        # Fields added 2026-09-15 serialise only when set, so every existing
        # contract's canonical JSON — and every digest over it — is unchanged.
        data = handler(self)
        if isinstance(data, dict):
            if data.get("criteria_basis") == "migrated":
                data.pop("criteria_basis")
            if data.get("legacy_resolutions") == []:
                data.pop("legacy_resolutions")
        return data

    @model_validator(mode="after")
    def _needs_one_form(self) -> CoverageRequirement:
        if not self.required_groups and not self.concepts:
            raise ValueError(
                f"requirement {self.id}: needs either required_groups or concepts"
            )
        return self

    @property
    def uses_groups(self) -> bool:
        return bool(self.required_groups)


class MechanismContract(BaseModel):
    topic_id: str
    #: Defaults to MECHANISM so every contract written before domains existed
    #: keeps exactly the scope it already had. A mechanism-only contract stays
    #: mechanism-only, and now says so.
    domain: ContractDomain = ContractDomain.MECHANISM
    requirements: list[CoverageRequirement] = Field(default_factory=list)


class GroupCoverage(BaseModel):
    """Whether one link of the chain is covered, and by what."""

    name: str
    satisfied: bool
    #: Declared optional by the contract. Carried on the RESULT so that every
    #: consumer — the writer preflight, adoption, `wmed coverage`, the
    #: acceptance summary — reads one semantics instead of each deciding for
    #: itself. Adoption used to block on an unsatisfied optional group that
    #: the writer preflight had already excused (backlog item 15).
    optional: bool = False
    matched_concepts: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)
    epistemic_statuses: list[str] = Field(default_factory=list)
    evidence_directness: list[str] = Field(default_factory=list)
    accepts: list[str] = Field(default_factory=list)
    #: Claims that matched the wording but whose status this group excludes.
    rejected_claim_ids: list[str] = Field(default_factory=list)
    reason: str = ""
    #: Set when a semantic mapper, not substring matching, made the link.
    mapped_by: str = ""
    #: Claims that matched the concept but are about the wrong subject. Named
    #: so a physician can see that the group failed for scope, not for absence.
    wrong_subject_claim_ids: list[str] = Field(default_factory=list)
    subject_terms: list[str] = Field(default_factory=list)
    claim_kinds: list[str] = Field(default_factory=list)
    accepted_claim_types: list[str] = Field(default_factory=list)
    scope_mode: str = ""


class RequirementCoverage(BaseModel):
    requirement_id: str
    covered: bool
    groups: list[GroupCoverage] = Field(default_factory=list)
    matched_concepts: list[str] = Field(default_factory=list)
    missing_concepts: list[str] = Field(default_factory=list)
    supporting_claim_ids: list[str] = Field(default_factory=list)
    must_explain: str = ""
    #: False when this requirement was scored the legacy flat way.
    grouped: bool = True

    @property
    def unsatisfied_groups(self) -> list[GroupCoverage]:
        return [g for g in self.groups if not g.satisfied]


class CoverageReport(BaseModel):
    topic_id: str
    requirements: list[RequirementCoverage] = Field(default_factory=list)

    @property
    def uncovered(self) -> list[RequirementCoverage]:
        return [r for r in self.requirements if not r.covered]

    @property
    def fraction(self) -> float:
        if not self.requirements:
            return 1.0
        return sum(1 for r in self.requirements if r.covered) / len(self.requirements)


def summarize_coverage(report: CoverageReport, contract=None) -> CoverageSummary:
    """The coverage result as durable counts, for an acceptance record.

    Counts only — no topic's numbers become policy anywhere. What "complete"
    means is decided by the contract that was checked, not by this function.
    """
    groups = [g for r in report.requirements for g in r.groups]
    return CoverageSummary(
        contract_domain=getattr(getattr(contract, "domain", None), "value", "") or "",
        requirements_total=len(report.requirements),
        requirements_covered=sum(1 for r in report.requirements if r.covered),
        groups_total=len(groups),
        groups_covered=sum(1 for g in groups if g.satisfied),
        # Optional deficits are reported, never blocking (item 15).
        groups_optional_unsatisfied=[g.name for g in groups if g.optional and not g.satisfied],
        uncovered_requirement_ids=[r.requirement_id for r in report.uncovered],
    )


def load_contracts(curriculum_dir: Path) -> dict[str, MechanismContract]:
    f = curriculum_dir / "mechanism-contracts.yaml"
    if not f.is_file():
        return {}
    raw = read_yaml(f) or {}
    return {
        topic_id: MechanismContract.model_validate({"topic_id": topic_id, **(body or {})})
        for topic_id, body in raw.items()
    }


class GroupMapper(Protocol):
    """Optionally associates claims with a group when wording alone does not.

    Deliberately not used by default: `wmed coverage` and the routing path must
    stay free and deterministic. When a mapper IS supplied the association it
    proposes is recorded in `GroupCoverage.mapped_by`, so a report never hides
    which links were made by a model rather than by matching.
    """

    name: str

    def map(
        self, group: ConceptGroup, claims: list[MechanisticClaim]
    ) -> list[str]:  # pragma: no cover - protocol
        """Return claim ids this group is satisfied by."""
        ...


class _Candidate(BaseModel):
    """One structured claim, of either kind, as coverage sees it.

    A thin adapter rather than a parallel model: it exists so `check_group`
    can ask the same four questions of a `Claim` and a `MechanisticClaim`
    without either model growing fields it has no use for.
    """

    id: str
    text: str
    kind: ClaimKind
    #: None for clinical claims — `Claim` carries free-text
    #: `evidence_strength`, not a structured epistemic status.
    epistemic_status: EpistemicStatus | None = None
    directness: ClaimDirectness | None = None
    subject_entities: list[str] = Field(default_factory=list)


def _claim_text(mc: MechanisticClaim) -> str:
    return f"{mc.claim} {mc.explanation or ''}".lower()


def candidates_for(packet: EvidencePacket, kinds: list[ClaimKind]) -> list[_Candidate]:
    """The structured claims a group of these kinds may draw on."""
    out: list[_Candidate] = []
    if ClaimKind.MECHANISTIC in kinds:
        out.extend(
            _Candidate(
                id=mc.id,
                text=_claim_text(mc),
                kind=ClaimKind.MECHANISTIC,
                epistemic_status=mc.epistemic_status,
                directness=mc.evidence_directness,
                subject_entities=list(mc.subject_entities),
            )
            for mc in packet.mechanistic_claims
        )
    if ClaimKind.CLINICAL in kinds:
        out.extend(
            _Candidate(id=c.id, text=c.claim.lower(), kind=ClaimKind.CLINICAL)
            for c in packet.claims
        )
    if ClaimKind.NUMERIC in kinds:
        # The statement is the claim's prose; value/unit are the same fact in
        # structured form and are appended so a group whose concept names the
        # unit ("wbgt", "°c") can still match. Subject and status checks are
        # unaffected: a numeric claim carries no epistemic status, exactly
        # like a clinical claim.
        out.extend(
            _Candidate(
                id=n.claim_id,
                text=" ".join(
                    x for x in (n.statement, n.value, n.unit, n.drug, n.population) if x
                ).lower(),
                kind=ClaimKind.NUMERIC,
            )
            for n in packet.numeric_claims
        )
    return out


def _subject_match(term: str, mc: _Candidate) -> bool:
    """Is this claim ABOUT the named entity or within the named scope?

    Two routes, in order of trust:

    1. Structured `subject_entities` on the claim, when it has them.
    2. An unambiguous word-boundary match on the claim's own text. A claim that
       names nifedipine is about nifedipine; the boundary is what stops "AMS"
       matching inside another word.

    Anything else is False. Fail closed: a claim that establishes neither does
    not satisfy a subject-constrained group.
    """
    needle = term.strip().lower()
    if not needle:
        return False
    if any(needle == e.strip().lower() for e in mc.subject_entities):
        return True
    if any(needle in e.strip().lower() for e in mc.subject_entities):
        return True
    return re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", mc.text) is not None


def check_group(
    group: ConceptGroup,
    claims: list[MechanisticClaim] | list[_Candidate] | EvidencePacket,
    mapper: GroupMapper | None = None,
) -> GroupCoverage:
    """Is this LINK of the chain covered, by claims of an accepted KIND and
    STATUS that are about the right SUBJECT?

    Four independent conditions, all required:

        concept_match  AND  subject_scope_match  AND  claim_kind_allowed
                       AND  status_allowed      AND  min_claims

    A group with no `required_entities`/`required_scope` has no subject
    condition. A group that accepts only mechanistic claims — the default —
    never sees a clinical claim at all.

    Concept overlap alone was the original rule, and vocabulary is shared
    across subjects: "susceptible", "calcium channel", "edema" and "pressure"
    all appear in claims about entirely different syndromes and drugs. Volume
    made that worse rather than better.

    `claims` accepts a packet (preferred — it can then honour
    `accepted_claim_types`), or a bare list of mechanistic claims for callers
    that predate clinical-claim support.
    """
    if isinstance(claims, EvidencePacket):
        pool = candidates_for(claims, group.accepted_claim_types)
    elif claims and isinstance(claims[0], _Candidate):
        pool = [c for c in claims if c.kind in group.accepted_claim_types]
    else:
        pool = [
            c
            for c in candidates_for(
                EvidencePacket.model_construct(
                    topic_id="", sources=[], mechanistic_claims=list(claims), claims=[]
                ),
                [ClaimKind.MECHANISTIC],
            )
            if ClaimKind.MECHANISTIC in group.accepted_claim_types
        ]

    accepted = {s.value for s in group.accepts}
    matched_concepts: list[str] = []
    candidates: set[str] = set()
    for concept in group.concepts:
        needle = concept.lower()
        hits = [c.id for c in pool if needle in c.text]
        if hits:
            matched_concepts.append(concept)
            candidates.update(hits)

    by_id = {c.id: c for c in pool}

    # Subject BEFORE status, so the report can distinguish "about the wrong
    # thing" from "about the right thing at the wrong epistemic level".
    wrong_subject: list[str] = []
    on_subject: set[str] = set()
    for cid in candidates:
        if not group.is_subject_constrained or any(
            _subject_match(t, by_id[cid]) for t in group.subject_terms
        ):
            on_subject.add(cid)
        else:
            wrong_subject.append(cid)

    def _status_ok(cid: str) -> bool:
        st = by_id[cid].epistemic_status
        # A clinical claim carries no structured epistemic status, so the
        # status filter cannot apply to it. Admitting clinical claims at all is
        # the explicit, per-group decision that governs here.
        return st is None or st.value in accepted

    qualifying = sorted(cid for cid in on_subject if _status_ok(cid))
    rejected = sorted(on_subject - set(qualifying))

    mapped_by = ""
    if len(qualifying) < group.min_claims and mapper is not None:
        # The mapper may propose a claim the wording missed, but it does not
        # relax any filter: kind, subject and status still apply.
        extra = [
            cid
            for cid in mapper.map(group, list(pool))
            if cid in by_id
            and _status_ok(cid)
            and (
                not group.is_subject_constrained
                or any(_subject_match(t, by_id[cid]) for t in group.subject_terms)
            )
        ]
        if extra:
            qualifying = sorted(set(qualifying) | set(extra))
            mapped_by = getattr(mapper, "name", mapper.__class__.__name__)

    satisfied = len(qualifying) >= group.min_claims
    if satisfied:
        reason = f"{len(qualifying)} claim(s) of an accepted kind and status, on subject"
    elif not matched_concepts:
        reason = (
            "no "
            + "/".join(k.value for k in group.accepted_claim_types)
            + " claim mentions any of this link's concepts"
        )
    elif wrong_subject and not on_subject:
        reason = (
            f"{len(wrong_subject)} claim(s) match the wording but are about a different "
            f"subject (requires: {', '.join(group.subject_terms)})"
        )
    elif rejected:
        reason = (
            f"{len(rejected)} on-subject claim(s) carry a status this link does not "
            f"accept (accepts: {', '.join(sorted(accepted))})"
        )
    else:
        reason = f"only {len(qualifying)} qualifying claim(s); {group.min_claims} required"

    return GroupCoverage(
        name=group.name,
        satisfied=satisfied,
        optional=group.optional,
        matched_concepts=matched_concepts,
        claim_ids=qualifying,
        claim_kinds=sorted({by_id[c].kind.value for c in qualifying}),
        accepted_claim_types=[k.value for k in group.accepted_claim_types],
        scope_mode=group.scope_mode.value,
        epistemic_statuses=sorted(
            {
                by_id[c].epistemic_status.value
                for c in qualifying
                if by_id[c].epistemic_status is not None
            }
        ),
        evidence_directness=sorted(
            {by_id[c].directness.value for c in qualifying if by_id[c].directness is not None}
        ),
        accepts=sorted(accepted),
        rejected_claim_ids=rejected,
        wrong_subject_claim_ids=sorted(wrong_subject),
        subject_terms=list(group.subject_terms),
        reason=reason,
        mapped_by=mapped_by,
    )


def check_coverage(
    contract: MechanismContract,
    packet: EvidencePacket,
    mapper: GroupMapper | None = None,
) -> CoverageReport:
    """Which contracted mechanisms the packet can currently support.

    A grouped requirement is covered only when EVERY group is satisfied — a
    conjunction, because a causal chain with a missing link is not a chain.
    Legacy flat requirements keep their old threshold scoring so contracts
    written before groups existed behave exactly as they did.
    """
    claims = list(packet.mechanistic_claims)
    report = CoverageReport(topic_id=contract.topic_id)

    for req in contract.requirements:
        if req.uses_groups:
            groups = [check_group(g, packet, mapper) for g in req.required_groups]
            supporting = sorted({cid for g in groups for cid in g.claim_ids})
            report.requirements.append(
                RequirementCoverage(
                    requirement_id=req.id,
                    # Optional links are reported, never required: this is
                    # the single place the conjunction is computed.
                    covered=all(g.satisfied for g in groups if not g.optional),
                    groups=groups,
                    matched_concepts=sorted({c for g in groups for c in g.matched_concepts}),
                    # What is MISSING is the vocabulary of the UNSATISFIED links.
                    # Reporting every unmatched word would send gap search after
                    # synonyms of links that are already covered.
                    missing_concepts=sorted(
                        {
                            c
                            for g, spec in zip(groups, req.required_groups, strict=True)
                            if not g.satisfied
                            for c in spec.concepts
                        }
                    ),
                    supporting_claim_ids=supporting,
                    must_explain=" ".join(req.must_explain.split()),
                    grouped=True,
                )
            )
            continue

        matched: list[str] = []
        supporting_legacy: set[str] = set()
        for concept in req.concepts:
            needle = concept.lower()
            hits = [mc.id for mc in claims if needle in _claim_text(mc)]
            if hits:
                matched.append(concept)
                supporting_legacy.update(hits)
        report.requirements.append(
            RequirementCoverage(
                requirement_id=req.id,
                covered=(
                    len(matched) >= req.min_concepts
                    and len(supporting_legacy) >= req.min_claims
                ),
                matched_concepts=matched,
                missing_concepts=[c for c in req.concepts if c not in matched],
                supporting_claim_ids=sorted(supporting_legacy),
                must_explain=" ".join(req.must_explain.split()),
                grouped=False,
            )
        )
    return report


def gaps_for_uncovered(
    report: CoverageReport, gaps: list[EvidenceGap], min_overlap: int = 2
) -> dict[str, list[str]]:
    """Map each uncovered requirement to the open gaps that could close it.

    This is what keeps the loop from searching all ten gaps when the chapter
    needs four: a gap earns a search round by bearing on a requirement the
    chapter actually owes its reader.
    """
    out: dict[str, list[str]] = {}
    for req in report.uncovered:
        # Key on what is MISSING, not on the requirement's whole vocabulary:
        # a gap that only touches concepts the packet already covers cannot
        # close the shortfall, and matching on those pulls in every gap that
        # mentions "edema".
        wanted = {c.lower() for c in req.missing_concepts}
        matches = []
        for g in gaps:
            text = " ".join(
                [g.question, g.missing_information, g.why_it_matters, *g.desired_source_types]
            ).lower()
            if sum(1 for c in wanted if c in text) >= min_overlap:
                matches.append(g.id)
        out[req.requirement_id] = matches
    return out
