"""Build investigation tasks from the questions the pipeline already raises.

Sources of questions, all mapped to one task model:

    contract coverage deficits (wmed.research.contract_gaps)   pre-draft readiness
    verifier research findings (wmed.research.routing)          post-verification repair
    researcher-reported gaps (gaps-*.json)                      either
    operator task specs (YAML/JSON)                             exceptional intervention

Concept facets are explicit when the source provides them (contract concepts,
operator specs). For free-text questions they are derived deterministically:
the topic's own search terms are the condition facet, a lexicon finds the
population, and the rarest remaining content words in the local store become
the relationship facets — the words that distinguish THIS question from the
rest of the chapter. No model decides what a question means.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

import yaml

from wmed.evidence.excerpts import content_words, tokenize
from wmed.investigation.models import (
    ConceptGroup,
    EvidenceNeed,
    InvestigationTask,
    Origin,
    OriginKind,
)

_POPULATION_LEXICON = {
    "older": ["older", "elderly", "older adults", "aged"],
    "children": ["children", "child", "pediatric", "infants"],
    "pregnant": ["pregnant", "pregnancy"],
    "immunocompromised": ["immunocompromised", "immunosuppressed", "immune"],
    "comorbid": ["comorbid", "comorbidities", "chronic illness", "underlying medical conditions"],
}
_GENERIC = frozenset(tokenize(
    "what which evidence establishes establish article chapter source sources packet requirement contract "
    "specifically required about support supports supported claim claims question answer information "
    "state states guidance recommend recommendation recommendations should field wilderness travel traveler "
    "travelers patient patients care"
))
#: Words that say what KIND of answer is wanted, not what it is about
#: (search-selection eval 2026-10-01: "does", "including", "current",
#: "guidelines", "continue" became search facets and matching requirements).
#: Excluded only for query/ranking v2 (`search.query_version: v2`); v1 facets
#: stay exactly as before.
FUNCTION_WORDS = frozenset(tokenize(
    "does including include role long current currently guideline guidelines continue continued govern "
    "governs method methods approach required requires"
))
_DRUG = re.compile(r"contraindicat|adverse|side effect|dose|dosing|prescrib|interaction|label", re.I)
_MECH = re.compile(r"mechanis|pathophysiolog|physiolog", re.I)
_OPERATIONAL = re.compile(r"regulat|landing zone|aviation|faa|operator|permit|statute", re.I)
_EFFECT = re.compile(r"effective|efficacy|randomi|trial|outcome", re.I)


def need_for(text: str) -> EvidenceNeed:
    if _DRUG.search(text):
        return EvidenceNeed.DRUG_SAFETY
    if _OPERATIONAL.search(text):
        return EvidenceNeed.OPERATIONAL
    if _MECH.search(text):
        return EvidenceNeed.MECHANISM
    if _EFFECT.search(text):
        return EvidenceNeed.EFFECTIVENESS
    return EvidenceNeed.CLINICAL_GUIDANCE


def derive_concepts(question: str, condition_terms: list[str], doc_freq=None, max_relationship: int = 2,
                    function_words: bool = False) -> list[ConceptGroup]:
    groups: list[ConceptGroup] = []
    if condition_terms:
        groups.append(ConceptGroup(role="condition", terms=list(dict.fromkeys(condition_terms))))
    low = question.lower()
    pops = [terms for key, terms in _POPULATION_LEXICON.items() if any(re.search(rf"\b{re.escape(t)}", low) for t in terms)]
    if pops:
        groups.append(ConceptGroup(role="population", terms=[t for ts in pops for t in ts]))
    cond_toks = {t for term in condition_terms for t in tokenize(term)}
    pop_toks = {t for ts in pops for term in ts for t in tokenize(term)}
    generic = _GENERIC | FUNCTION_WORDS if function_words else _GENERIC
    words = [w for w in dict.fromkeys(tokenize(question))
             if w in content_words([w]) and w not in generic and w not in cond_toks and w not in pop_toks]
    families = word_families(words)
    if doc_freq is not None:
        # A family is as distinctive as its rarest member.
        families.sort(key=lambda f: min((doc_freq(w), w) for w in f))
    # Terms are the question's own words: a stored stem is stemmed again when
    # matched ("rebleed" -> "rebl") and would never meet "rebleeding".
    surface: dict[str, str] = {}
    for word in re.findall(r"[a-z][a-z0-9']*", question.lower()):
        toks = tokenize(word)
        if len(toks) == 1:
            surface.setdefault(toks[0], word.strip("'"))
    for fam in families[:max_relationship]:
        groups.append(ConceptGroup(role="relationship", terms=[surface.get(w, w) for w in fam]))
    return groups


#: Prefixes that reverse or repeat a stem without changing what it is about
#: ("decompensation" is a state of "compensation"; "rebleeding" of "bleeding").
_VARIANT_PREFIXES = ("de", "re", "un", "non", "dis")
#: Two question words are forms of one word when their stems (prefix above
#: removed) share this many leading letters and most of the shorter stem:
#: compensatory / decompensation share "compensat"; contraindication /
#: contraception share only "contra" and stay apart.
_VARIANT_MIN_SHARED = 7


def _variant_stem(word: str) -> str:
    for pre in _VARIANT_PREFIXES:
        if word.startswith(pre) and len(word) - len(pre) >= _VARIANT_MIN_SHARED:
            return word[len(pre):]
    return word


def _variants(a: str, b: str) -> bool:
    sa, sb = _variant_stem(a), _variant_stem(b)
    shared = next((i for i, (x, y) in enumerate(zip(sa, sb, strict=False)) if x != y), min(len(sa), len(sb)))
    return shared >= _VARIANT_MIN_SHARED and shared * 3 >= 2 * min(len(sa), len(sb))


def word_families(words: list[str]) -> list[list[str]]:
    """The question's own words grouped into morphological families (order
    kept). A derived facet is one family matched by ANY member, so two forms
    of one concept are never ANDed as two separate facets, and a passage
    using either form matches (repair R1, 2026-09-28)."""
    families: list[list[str]] = []
    for w in words:
        fam = next((f for f in families if any(_variants(w, x) for x in f)), None)
        if fam is None:
            families.append([w])
        else:
            fam.append(w)
    return families


def from_gap(gap, *, topic=None, doc_freq=None, blocking: bool | None = None,
             origin_kind: OriginKind | None = None, function_words: bool = False) -> InvestigationTask:
    from wmed.models.gaps import GapOrigin, GapType

    if origin_kind is None:
        if GapOrigin.CONTRACT_COVERAGE_DEFICIT in gap.origins:
            origin_kind = OriginKind.CONTRACT_REQUIREMENT
        elif GapOrigin.VERIFIER_FINDING in gap.origins or gap.origin_issue_id:
            origin_kind = OriginKind.VERIFIER_FINDING
        else:
            origin_kind = OriginKind.RESEARCHER_GAP
    verifier = origin_kind is OriginKind.VERIFIER_FINDING
    finding_class = getattr(gap, "origin_finding_class", None)
    origin = Origin(kind=origin_kind, id=gap.id, requirement_id=gap.requirement_id, finding_id=gap.origin_issue_id,
                    finding_class=finding_class,
                    reason=(getattr(gap, "origin_reason", None) or gap.missing_information) if verifier else None,
                    # The claims the verifier examined for THIS obligation and
                    # found inadequate (a writing finding names claims the
                    # article failed to state, which are not rejected).
                    rejected_claim_ids=list(gap.related_claim_ids) if verifier and finding_class != "writing" else [],
                    lineage=dict(getattr(gap, "origin_lineage", None) or {}))
    condition = list(getattr(topic, "search_terms", []) or []) or ([topic.title] if topic is not None else [])
    text = f"{gap.question} {gap.missing_information}"
    task = InvestigationTask(
        task_id=InvestigationTask.make_id(origin, gap.question),
        question=gap.question,
        origin=origin,
        condition=condition[0] if condition else None,
        concepts=derive_concepts(gap.question, condition, doc_freq, function_words=function_words),
        v1_concepts=derive_concepts(gap.question, condition, doc_freq) if function_words else [],
        facets_derived=True,
        blocking=gap.is_important if blocking is None else blocking,
        evidence_need=EvidenceNeed.MECHANISM if gap.type is GapType.MECHANISM_GAP and _MECH.search(text) else need_for(text),
        acceptable_source_types=list(gap.desired_source_types),
        declared_uncertainty=(gap.type is GapType.SCIENTIFIC_UNCERTAINTY and not gap.likely_resolvable_with_search),
        declared_conflict=gap.type is GapType.CONFLICTING_EVIDENCE,
        existing_claim_ids=list(gap.related_claim_ids),
        existing_source_ids=list(gap.source_ids_added),
    )
    return task


def from_spec(spec: dict, *, topic=None, function_words: bool = False) -> InvestigationTask:
    """An operator-authored task (YAML/JSON). Concepts are taken as written."""
    origin = Origin.model_validate(spec.get("origin") or {"kind": "operator", "id": spec.get("id", "operator")})
    concepts = [ConceptGroup.model_validate(c) for c in spec.get("concepts", [])]
    derived = not concepts
    if derived:
        condition = list(getattr(topic, "search_terms", []) or [])
        concepts = derive_concepts(spec["question"], condition, function_words=function_words)
        if function_words:
            fields_v1 = derive_concepts(spec["question"], condition)
    fields = {k: spec[k] for k in ("population", "condition", "intervention", "setting", "relationship", "blocking",
                                   "evidence_role", "acceptable_source_types", "declared_uncertainty",
                                   "declared_conflict", "declared_judgment", "existing_claim_ids",
                                   "existing_source_ids", "source_scope", "required_source_ids",
                                   "article_context", "purpose", "discounted_claim_ids") if k in spec}
    if spec.get("components"):
        fields["components"] = [ConceptGroup.model_validate({"required": False, **c}) for c in spec["components"]]
    if "evidence_need" in spec:
        fields["evidence_need"] = EvidenceNeed(spec["evidence_need"])
    else:
        fields["evidence_need"] = need_for(spec["question"])
    if derived and function_words:
        fields["v1_concepts"] = fields_v1
    return InvestigationTask(task_id=spec.get("task_id") or InvestigationTask.make_id(origin, spec["question"]),
                             question=spec["question"], origin=origin, concepts=concepts, facets_derived=derived, **fields)


def load_specs(path: Path, *, topic=None, function_words: bool = False) -> list[InvestigationTask]:
    data = yaml.safe_load(Path(path).read_text())
    items = data.get("tasks", data) if isinstance(data, dict) else data
    return [from_spec(s, topic=topic, function_words=function_words) for s in items]


def dedupe(tasks: Iterable[InvestigationTask]) -> list[InvestigationTask]:
    seen: dict[str, InvestigationTask] = {}
    for t in tasks:
        seen.setdefault(t.task_id, t)
    return list(seen.values())
