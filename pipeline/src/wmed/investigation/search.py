"""Search planning and question-aware candidate ranking.

Two versions of each half are kept (``config/investigation.yaml`` ->
``search``; traced as ``query_version`` / ``ranking_version`` per attempt):

    query v1    the plan described just below (main 75616022)
    query v2    ``_plan_v2``: focused + broad (+ typed) PubMed formulations,
                component web queries (2026-10-01 search-selection project)
    ranking v1  the four-fact sort key described below; it reads the title and
                the provider snippet ONLY. PubMed esummary candidates carry no
                snippet, so a PubMed paper is judged on its title alone.
    ranking v2  ``_rank_v2`` + ``select``: canonical title + abstract from the
                shared enrichment stage, relevance bands, authority only among
                equally relevant works, complementary slots.

The rest of this docstring describes v1 unless stated otherwise.

Queries are built around the MISSING RELATIONSHIP (population x condition x
what is asked), not the article title, and each strategy produces a
meaningfully different plan:

    external_search   relationship query, broad web + PubMed with the need's filter
    issuer_search     the same relationship, restricted to the issuing authorities
                      for this kind of question (strict domain filter, no relaxation)
    broadened_search  setting qualifiers dropped and configured synonyms used

Ranking keeps four facts apart and reports all of them (issues #93, #95):

    identifiers     DOI / PMID identify a publication; they add nothing to any score
    discovery       where a provider found it (PubMed, doi.org, a publisher, a
                    repository); never confers authority
    issuer          the organization responsible for issuing the document, from
                    documented provenance only:
                      a configured issuer series (explicit DOI prefix, or the
                        PubMed journal when no DOI decides) for this need    +2
                      an identifier-less document served by a configured
                        issuer for this need (index, repository and DOI-
                        resolver hosts never count)                          +2
                      ... by a curriculum organization's own domain          +1
                    never inferred from author affiliation, a title keyword or
                    generic hosting; no blanket .gov/.int bonus
    document type   documented publication types (PubMed `pubtypes`, carried
                    through dedupe from any record of the publication) mapped
                    onto DOCUMENT_TYPES; no metadata = "unknown", which is
                    never ranked below any known type

The sort key, in order:

    1. relevance + authority  (relevance gates: an irrelevant candidate is never
                               preferred; the existing scale is unchanged)
    2. usability              (best held completeness under any identifier; a
                               known-paywall host costs 0.5 only for an
                               identifier-less document whose URL is its sole route)
    3. evidence-type preference: a candidate whose DOCUMENTED type the need's
                               `preferred_document_types` does not include
                               goes after the rest; preferred and unknown types
                               stay together (unknown may be either, and only
                               PubMed supplies publication types, so metadata
                               must never lift a work above one that merely
                               lacks it). It only reorders candidates already
                               EQUAL on 1-2, so a label can never displace a
                               more relevant paper. Needs without a list
                               (including clinical_guidance, which is also the
                               fallback when no category matched) apply none.
    4. stable tie-break       has an identity, then the normalized identity
                               (doi: < pmid: < url:), then title. Never provider
                               or input order.

Candidates are canonical publications (`wmed.retrieval.candidates.dedupe`):
one publication occupies one slot, whichever providers returned it, and the
provider adds nothing; complementary metadata from merged records (e.g. a
publication type) may classify the work, with the basis recorded. There is no
recency or journal-prestige term. Provider answer text is never evidence.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import NamedTuple
from urllib.parse import urlsplit

from pydantic import BaseModel, Field

from wmed.evidence.excerpts import tokenize
from wmed.investigation.local import _term_tokens
from wmed.investigation.models import EvidenceNeed, InvestigationTask, Strategy
from wmed.investigation.policy import DOCUMENT_TYPES, InvestigationPolicy
from wmed.retrieval.candidates import Candidate


class SearchPlan(BaseModel):
    strategy: Strategy
    reason: str
    pubmed_queries: list[str] = Field(default_factory=list)
    web_queries: list[str] = Field(default_factory=list)
    domain_filter: list[str] = Field(default_factory=list)
    strict_domain: bool = False
    #: "" = v1 (main 75616022); older traces carry no field.
    query_version: str = ""
    #: v1+v2: the web queries split into the requests they are sent as ([] = one
    #: request group, as before).
    web_batches: list[list[str]] = Field(default_factory=list)

    @property
    def digest(self) -> str:
        # What is actually sent, not what the strategy is called: a "broadened"
        # plan with the same queries and filters is the same search. The
        # version is excluded for the same reason (v1 digests stay stable).
        payload = self.model_dump(mode="json", exclude={"reason", "strategy", "query_version"}
                                  | (set() if self.web_batches else {"web_batches"}))
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]


def _facet(task: InvestigationTask, role: str, *, broaden: bool, policy: InvestigationPolicy) -> list[str]:
    terms: list[str] = []
    for g in task.concepts:
        if g.role == role:
            terms.extend(g.terms)
    if broaden:
        terms = policy.expand_terms(terms)
    return terms


def _strip_setting(text: str, policy: InvestigationPolicy) -> str:
    words = [w for w in text.split() if w.lower().strip(",.") not in {q.lower() for q in policy.setting_qualifiers}]
    return " ".join(words)


def plan_search(task: InvestigationTask, strategy: Strategy, policy: InvestigationPolicy, *,
                reason: str, max_queries: int = 3) -> SearchPlan:
    if policy.search.query_version == "v2":
        return _plan_v2(task, strategy, policy, reason=reason, max_queries=max_queries)
    if policy.search.query_version == "v1+v2":
        v1_task = task.model_copy(update={"concepts": task.v1_concepts}) if task.v1_concepts else task
        p1 = _plan_v1(v1_task, strategy, policy, reason=reason, max_queries=max_queries)
        p2 = _plan_v2(task, strategy, policy, reason=reason, max_queries=max_queries)
        second = [q for q in p2.web_queries if q not in p1.web_queries]
        return SearchPlan(strategy=strategy, reason=reason,
                          pubmed_queries=list(dict.fromkeys([*p1.pubmed_queries, *p2.pubmed_queries])),
                          web_queries=[*p1.web_queries, *second], domain_filter=p2.domain_filter,
                          strict_domain=p2.strict_domain, query_version=f"v1+{QUERY_VERSION_V2}",
                          web_batches=[b for b in (p1.web_queries, second) if b])
    return _plan_v1(task, strategy, policy, reason=reason, max_queries=max_queries)


def _plan_v1(task: InvestigationTask, strategy: Strategy, policy: InvestigationPolicy, *,
             reason: str, max_queries: int = 3) -> SearchPlan:
    """Main 2026-10-01 (75616022), kept for rollback and for replaying traces."""
    route = policy.route(task.evidence_need)
    broaden = strategy is Strategy.BROADENED_SEARCH
    condition = _facet(task, "condition", broaden=broaden, policy=policy)[:3] or [task.condition or ""]
    population = _facet(task, "population", broaden=broaden, policy=policy)[:3]
    relation = _facet(task, "relationship", broaden=broaden, policy=policy)[:3] or [task.relationship or ""]
    intervention = _facet(task, "intervention", broaden=broaden, policy=policy)[:2]
    setting = [] if broaden else ([task.setting] if task.setting else [])

    web: list[str] = []
    pops = population or [""]
    for i, rel in enumerate(relation):
        pop = pops[i % len(pops)]
        parts = [pop, condition[i % len(condition)], *(intervention[:1]), rel, *setting]
        q = " ".join(p for p in parts if p).strip()
        if broaden:
            q = _strip_setting(q, policy)
        if q and q not in web:
            web.append(q)
    if route.query_terms and web:
        web[0] = f"{web[0]} {route.query_terms[0]}"
    web = web[:max_queries]

    pubmed: list[str] = []
    if strategy is not Strategy.ISSUER_SEARCH:
        def ors(terms):
            terms = [t for t in terms if t]
            return "(" + " OR ".join(f'"{t}"' for t in terms) + ")" if terms else ""

        core = " AND ".join(x for x in (ors(condition), ors(population), ors(relation)) if x)
        if core:
            pubmed.append(f"{core} AND {route.pubmed_filter}" if route.pubmed_filter else core)

    domains: list[str] = []
    strict = False
    if strategy is Strategy.ISSUER_SEARCH:
        domains = list(route.issuer_domains)[:20]
        strict = bool(domains)
    return SearchPlan(strategy=strategy, reason=reason, pubmed_queries=pubmed, web_queries=web,
                      domain_filter=domains, strict_domain=strict)


#: Bump when query construction changes; recorded in every plan (and digest).
QUERY_VERSION_V2 = "2026-10-02.q2-question-condition-focused-broad"
#: A condition term longer than this is a composite search string ("lightning
#: strike cardiac arrest resuscitation"), not a concept; v2 skips it in
#: Boolean queries while any concise term remains.
MAX_CONCEPT_WORDS = 4


_ASKS_GUIDANCE = re.compile(r"guideline|recommend|consensus|position statement|guidance", re.IGNORECASE)


def _pm_term(t: str) -> str:
    """One PubMed term, UNQUOTED so automatic term mapping applies (MeSH and
    plural/variant forms); quoting a multi-word phrase PubMed lacks makes it
    split the phrase silently (``quotedphrasesnotfound``)."""
    t = " ".join(t.replace('"', " ").split())
    return t


def _pm_or(terms: list[str]) -> str:
    terms = [_pm_term(t) for t in dict.fromkeys(terms) if t and t.strip()]
    return "(" + " OR ".join(terms) + ")" if terms else ""


def _concise(terms: list[str]) -> list[str]:
    short = [t for t in terms if t and len(t.split()) <= MAX_CONCEPT_WORDS]
    return short or [t for t in terms if t][:1]


def question_condition(task: InvestigationTask, terms: list[str]) -> list[str]:
    """The condition terms the QUESTION itself names, most specific first.

    A topic's search vocabulary is a list of alternatives for the whole
    chapter ("lightning injury", ..., "keraunoparalysis"); when the question
    names some of them, those are its condition. (Containment is not used to
    narrow further: "loperamide travelers diarrhea" contains "travelers
    diarrhea" but adds an intervention, not specificity.) When it names none,
    the topic's terms stand."""
    q = set(tokenize(task.question))
    named = [t for t in terms if (tt := tokenize(t)) and all(x in q for x in tt)]
    return named or terms


def search_components(task: InvestigationTask) -> list:
    """What the question asks for, as concept groups a source may cover: the
    task's explicit components, else an enumeration parsed from the question
    (``coverage.question_components``), else its relationship facets."""
    from wmed.investigation.coverage import question_components

    if task.components:
        return list(task.components)
    parsed = question_components(task.question)
    if parsed:
        return parsed
    # Relationship facets share one role name; a component needs its own.
    return [g.model_copy(update={"role": f"relationship:{g.terms[0]}"})
            for g in task.concepts if g.role == "relationship" and g.terms]


def question_families(task: InvestigationTask) -> list[set[str]]:
    """The question's own content words as morphological families (stems),
    function words excluded: what a title or abstract can be checked
    against, beyond the two derived relationship facets."""
    from wmed.evidence.excerpts import content_words
    from wmed.investigation.tasks import _GENERIC, FUNCTION_WORDS, word_families

    # The condition's own words are shared by every candidate about the topic,
    # so they say nothing about which one addresses THIS question.
    # (Concise terms only: a composite topic search string such as "cold water
    # immersion heat stroke cooling" is not the condition's name.)
    cond = {t for g in task.concepts if g.role == "condition" for term in _concise(g.terms) for t in tokenize(term)}
    words = [w for w in dict.fromkeys(tokenize(task.question))
             if w in content_words([w]) and w not in _GENERIC and w not in FUNCTION_WORDS and w not in cond]
    return [set(f) for f in word_families(words)]


def _plan_v2(task: InvestigationTask, strategy: Strategy, policy: InvestigationPolicy, *,
             reason: str, max_queries: int = 3) -> SearchPlan:
    """Query construction v2 (2026-10-01 search-selection project).

    PubMed (<= ``max_queries``), each a different formulation, never only a
    publication-type-restricted one:

        focused   condition AND population AND every relationship facet
        broad     condition AND population AND (any relationship facet); no
                  publication-type filter
        typed     broad AND the need's ``pubmed_filter`` (only when the need
                  defines one; the fallback clinical_guidance filter only when
                  the question asks for guidance)
        relaxed   when broadening, or when a single facet makes broad equal
                  focused: condition AND population alone

    The condition is the topic's terms the question itself names
    (``question_condition``), else the topic's terms.

    Terms are unquoted (automatic term mapping); composite topic strings are
    skipped in favor of concise terms. A population the question names is an
    essential restriction and kept; a setting is dropped by broadening.

    Web: a broad query on the essential concepts, then one query per distinct
    component, then (for needs that issue guidance) one guidance query; at
    most ``max_queries``.
    """
    route = policy.route(task.evidence_need)
    broaden = strategy is Strategy.BROADENED_SEARCH
    # The question's own condition first, THEN its configured synonyms when broadening.
    cond = question_condition(task, _concise(_facet(task, "condition", broaden=False, policy=policy)))
    cond = (policy.expand_terms(cond) if broaden else cond)[:4] or ([task.condition] if task.condition else [])
    pop = _facet(task, "population", broaden=broaden, policy=policy)[:4]
    rel_groups = [g for g in task.concepts if g.role == "relationship"]
    rels = [r for r in ([t for t in (policy.expand_terms(g.terms) if broaden else list(g.terms)) if t and t.strip()][:4]
                        for g in rel_groups) if r][:2]
    if not rels and task.relationship:
        rels = [[task.relationship]]
    inter = _facet(task, "intervention", broaden=broaden, policy=policy)[:3]
    setting = [] if broaden else ([task.setting] if task.setting else [])

    pubmed: list[str] = []
    if strategy is not Strategy.ISSUER_SEARCH and cond:
        base = [x for x in (_pm_or(cond), _pm_or(pop), _pm_or(inter)) if x]
        focused = " AND ".join([*base, *(_pm_or(r) for r in rels)])
        broad = " AND ".join([*base, *([_pm_or([t for r in rels for t in r])] if rels else [])])
        for q in (focused, broad):
            if q and q not in pubmed:
                pubmed.append(q)
        # The fallback need (clinical_guidance) is also what an unclassified
        # question gets, so its guideline/review filter applies only when the
        # question itself asks for guidance.
        if route.pubmed_filter and (task.evidence_need is not EvidenceNeed.CLINICAL_GUIDANCE
                                    or _ASKS_GUIDANCE.search(task.question)):
            pubmed.append(f"{broad} AND {route.pubmed_filter}")
        if (broaden or broad == focused) and rels:
            # Relax the relationship to the condition's own literature (also
            # when a single facet made "broad" identical to "focused").
            pubmed.append(" AND ".join(base))
        pubmed = list(dict.fromkeys(pubmed))[:max_queries]

    def words(*parts) -> str:
        q = " ".join(p for p in parts if p).strip()
        return _strip_setting(q, policy) if broaden else q

    c0 = cond[0] if cond else (task.condition or "")
    p0 = pop[0] if pop else ""
    web: list[str] = []
    heads = [r[0] for r in rels]
    # Needs answered by an issuing body (operational, drug_safety) name that
    # kind of document in the broad query, as v1 did; guidance needs only
    # when the question asks for guidance.
    official = task.evidence_need in (EvidenceNeed.OPERATIONAL, EvidenceNeed.DRUG_SAFETY) or (
        task.evidence_need is EvidenceNeed.CLINICAL_GUIDANCE and _ASKS_GUIDANCE.search(task.question))
    doc_term = route.query_terms[0] if (official and route.query_terms) else ""
    web.append(words(p0, c0, *(inter[:1]), *heads, *setting, doc_term))
    for comp in search_components(task):
        term = next((t for t in comp.terms if t), "")
        if term and term.lower() not in c0.lower():
            web.append(words(p0, c0, term, *setting))
    if route.query_terms and not doc_term and task.evidence_need is EvidenceNeed.EFFECTIVENESS:
        # Direct primary studies / syntheses for an effectiveness question.
        web.append(words(c0, *heads[:1], route.query_terms[0]))
    web = [q for q in dict.fromkeys(" ".join(w.split()) for w in web) if q][:max_queries]

    domains: list[str] = []
    strict = False
    if strategy is Strategy.ISSUER_SEARCH:
        domains = list(route.issuer_domains)[:20]
        strict = bool(domains)
    return SearchPlan(strategy=strategy, reason=reason, pubmed_queries=pubmed, web_queries=web,
                      domain_filter=domains, strict_domain=strict, query_version=QUERY_VERSION_V2)


def web_spec_batches(plan: SearchPlan, max_results: int = 10) -> list[list]:
    """The web specs per request group: one group, or v1+v2's two."""
    if not plan.web_batches:
        return [web_specs(plan, max_results)]
    return [web_specs(plan.model_copy(update={"web_queries": b, "web_batches": []}), max_results) for b in plan.web_batches]


def web_specs(plan: SearchPlan, max_results: int = 10):
    from wmed.providers.perplexity import PerplexitySearchSpec

    specs = []
    for q in plan.web_queries:
        specs.append(PerplexitySearchSpec(
            query=q, max_results=max_results, domain_filter=list(plan.domain_filter),
            strict_domain=plan.strict_domain,
            intent="official_issuer" if plan.domain_filter else "broad_evidence",
            policy={"origin": "investigation", "strategy": plan.strategy.value, "reason": plan.reason},
        ))
    return specs


# ---------------------------------------------------------------------------
# Ranking
# ---------------------------------------------------------------------------

_PAYWALL_HOSTS = ("jamanetwork.com", "nejm.org", "sciencedirect.com", "tandfonline.com", "aafp.org")
#: Hosts that index, mirror or resolve OTHER parties' publications. A
#: document found there is never treated as issued by that host's owner.
_INDEX_HOSTS = ("pubmed.ncbi.nlm.nih.gov", "pmc.ncbi.nlm.nih.gov", "ncbi.nlm.nih.gov", "europepmc.org", "doi.org",
                "dx.doi.org", "scholar.google.com", "semanticscholar.org", "researchgate.net", "consensus.app")
#: Bump when ranking semantics change; recorded in the investigation trace.
RANKING_VERSION = "2026-10-01b.issuer-series-and-document-type"
RANKING_VERSION_V1_TEXT = "2026-10-01c.v1-formula-canonical-text"
RANKING_VERSION_V2 = "2026-10-02h.requirements-guidance-tiers"


class RankedCandidate(BaseModel):
    candidate: Candidate
    relevance: float
    authority: float
    usability: float
    matched_roles: list[str] = Field(default_factory=list)
    #: Why the authority value was given (issue #93); empty on older records.
    authority_basis: str = ""
    document_class: str = ""
    #: Issue #95; all empty / False on older records.
    issuer: str = ""
    document_type: str = ""
    document_type_basis: str = ""
    type_preferred: bool = False
    type_preference_basis: str = ""
    #: 1 only for a DOCUMENTED type the need does not prefer; preferred and
    #: unknown types are 0, so missing metadata never ranks a work lower.
    type_rank: int = 0
    #: 2026-10-01 search-selection fields; "" / [] on older records.
    ranking_version: str = ""
    #: What the matcher read: title+abstract (<field kind>), title+search_snippet, title_only.
    text_basis: str = ""
    #: v2: addresses | partial | topic_only | irrelevant | insufficient_metadata.
    band: str = ""
    components_matched: list[str] = Field(default_factory=list)
    #: v2: question term families named in the TITLE, and in the matched text.
    focus: int = 0
    coverage: int = 0

    @property
    def relevant(self) -> bool:
        if self.band:
            return self.band in SELECTABLE_BANDS
        return self.relevance > 0

    @property
    def identity(self) -> str:
        c = self.candidate
        return f"doi:{c.doi}" if c.doi else f"pmid:{c.pmid}" if c.pmid else f"url:{c.url}" if c.url else ""

    @property
    def key(self) -> tuple:
        if self.band:
            # v2: the band first (authority can never lift a source that
            # misses the essential question), then coverage of the question's
            # own words, title focus and the facet count, then authority only
            # among works equal on all of those, usability, type preference,
            # stable identity. Coverage leads because the derived facets can
            # be generic words ("proposed", "last"; held-out round 1).
            return (BAND_ORDER[self.band], -self.coverage, -self.focus, -self.relevance, -self.authority,
                    -self.usability, self.type_rank,
                    0 if self.identity else 1, self.identity, self.candidate.title)
        # v1 (see the module docstring): score, usability, the need's evidence-type
        # preference (only between equal scores), then the stable tie-break.
        return (-(self.relevance + self.authority) if self.relevant else 1.0, -self.usability,
                self.type_rank, 0 if self.identity else 1, self.identity, self.candidate.title)


#: v2 relevance bands, best first. Only the first three may take a slot.
BAND_ORDER = {"addresses": 0, "partial": 1, "topic_only": 2, "insufficient_metadata": 3, "irrelevant": 4}
SELECTABLE_BANDS = ("addresses", "partial", "topic_only")


def _host(url: str | None) -> str:
    return (urlsplit(url).hostname or "").lower() if url else ""


def _host_in(host: str, domains) -> bool:
    return any(host == d or host.endswith("." + d) for d in domains if d and not d.startswith("-"))


class Authority(NamedTuple):
    document_class: str
    authority: float
    basis: str
    issuer: str


def _series_issuer(c: Candidate, series, issuer_domains) -> tuple[str, str] | None:
    """(issuer, basis) when the work belongs to a configured issuer series
    whose issuer is an issuer for this need. A DOI decides when the series
    lists DOI prefixes; otherwise the journal, and only if the merged
    records agree on one journal."""
    conflicts = c.extra.get("metadata_conflicts") or {}
    journal = " ".join(str(c.extra.get("journal") or "").split()).lower()
    for s in sorted(series, key=lambda s: (s.issuer, s.name)):
        if not _host_in(s.issuer, issuer_domains):
            continue
        if c.doi and s.doi_prefixes:
            prefix = next((p for p in s.doi_prefixes if c.doi.startswith(p.lower())), None)
            if prefix:
                return s.issuer, f"issued in {s.name} by {s.issuer} (DOI prefix {prefix})"
            continue
        if journal and "journal" not in conflicts and journal in {" ".join(j.split()).lower() for j in s.journals}:
            return s.issuer, f"issued in {s.name} by {s.issuer} (journal {c.extra.get('journal')})"
    return None


def classify_authority(c: Candidate, issuer_domains, org_domains, series=()) -> Authority:
    """Authority from documented issuance, never from where a work was found.

    A configured issuer series attributes a DOI/PMID-identified work to its
    issuer, so an institution's report keeps issuer authority whether or not
    it carries a DOI. Otherwise an identified work is a scholarly
    publication with 0 authority, whichever index, resolver, repository or
    publisher page linked it (its host is a discovery location). An
    identifier-less document served from a configured issuer or
    organization domain is that institution's own document; index and
    repository hosts never qualify, and there is no blanket bonus for a
    government or intergovernmental host.
    """
    found = _series_issuer(c, series, issuer_domains)
    if found:
        return Authority("issuer_document", 2.0, found[1], found[0])
    if c.doi or c.pmid:
        return Authority("scholarly_publication", 0.0, "identified by DOI/PMID and in no configured issuer series; "
                         "authority is not inferred from the discovery or hosting URL", "")
    locations = [c.url, *(c.extra.get("locations") or [])]
    hosts = sorted({h for h in (_host(u) for u in locations if u) if h and not _host_in(h, _INDEX_HOSTS)})
    issuer = next((h for h in hosts if _host_in(h, issuer_domains)), None)
    if issuer:
        configured = next(d for d in sorted(issuer_domains) if d and not d.startswith("-") and _host_in(issuer, [d]))
        return Authority("issuer_document", 2.0, f"served by {issuer}, a configured issuer for this evidence need",
                         configured)
    org = next((h for h in hosts if _host_in(h, org_domains)), None)
    if org:
        return Authority("organization_document", 1.0, f"served by {org}, a curriculum organization's official domain",
                         "")
    return Authority("web_document", 0.0, "no configured issuer or organization domain", "")


#: NLM publication types -> DOCUMENT_TYPES. Only design-specific labels map;
#: "Journal Article", "Comparative Study", non-randomized "Clinical Trial" and
#: the like leave a work "unknown" rather than guessing its design.
_PUBTYPE_TYPES = {
    "guideline": "guideline", "practice guideline": "guideline",
    "consensus development conference": "guideline", "consensus development conference, nih": "guideline",
    "systematic review": "systematic_review", "meta-analysis": "systematic_review",
    "randomized controlled trial": "randomized_trial",
    "observational study": "observational",
    "case reports": "case_report",
    "technical report": "technical_report",
    "review": "review", "scoping review": "review",
}


def document_type(c: Candidate) -> tuple[str, str]:
    """(normalized type, basis) from documented publication types only.

    Titles are never read ("evidence-based" is not a method). Several labels
    keep the most specific type in DOCUMENT_TYPES order (a case report with a
    literature review is a case report; a guideline built on a systematic
    review is a guideline); a narrative "Review" is never a systematic review.
    """
    labels = sorted({p.strip() for p in c.extra.get("pubtypes") or [] if isinstance(p, str) and p.strip()})
    if not labels:
        return "unknown", "no publication-type metadata (unknown, not low quality)"
    found = {_PUBTYPE_TYPES[lab.lower()] for lab in labels if lab.lower() in _PUBTYPE_TYPES}
    if not found:
        return "unknown", f"publication types {labels} name no design-specific type"
    chosen = next(t for t in DOCUMENT_TYPES if t in found)
    basis = f"publication types {labels}"
    if len(found) > 1:
        basis += f"; also {sorted(found - {chosen})}, the most specific kept"
    if "pubtypes" in (c.extra.get("metadata_conflicts") or {}):
        basis += "; merged records reported different publication types (union used)"
    return chosen, basis


def _held(held_completeness: dict[str, str], c: Candidate) -> str | None:
    """The best stored completeness under any identifier of this publication."""
    from wmed.retrieval.ids import source_id_for

    order = {"full_text": 4, "partial_text": 3, "abstract": 2, "metadata_only": 1}
    ids = set()
    for doi, pmid, url in ((c.doi, None, None), (None, c.pmid, None), (None, None, c.url)):
        try:
            if doi or pmid or url:
                ids.add(source_id_for(doi, pmid, url))
        except ValueError:
            pass
    found = [held_completeness[i] for i in sorted(ids) if held_completeness.get(i)]
    return max(found, key=lambda v: order.get(v, 0)) if found else None


def ranking_version(policy: InvestigationPolicy) -> str:
    return {"v1": RANKING_VERSION, "v2": RANKING_VERSION_V2}[policy.search.ranking_version]


def rank(task: InvestigationTask, candidates: list[Candidate], policy: InvestigationPolicy, *,
         organizations: dict | None = None, held_completeness: dict[str, str] | None = None) -> list[RankedCandidate]:
    if policy.search.ranking_version == "v2":
        return _rank_v2(task, candidates, policy, organizations=organizations, held_completeness=held_completeness)
    return _rank_v1(task, candidates, policy, organizations=organizations, held_completeness=held_completeness)


def _rank_v1(task: InvestigationTask, candidates: list[Candidate], policy: InvestigationPolicy, *,
             organizations: dict | None = None, held_completeness: dict[str, str] | None = None,
             canonical_text: bool = False) -> list[RankedCandidate]:
    """Main 2026-10-01 formula. ``canonical_text`` (evaluation variant C only,
    not configurable) changes only what it reads: the enriched canonical title
    + abstract when present."""
    from wmed.retrieval.metadata import matching_text

    route = policy.route(task.evidence_need)
    org_domains = [d for o in (organizations or {}).values() for d in getattr(o, "official_domains", [])]
    out: list[RankedCandidate] = []
    for c in candidates:
        if canonical_text:
            text, basis = matching_text(c)
        else:
            text, basis = f"{c.title} {c.snippet or ''}", ("title+search_snippet" if c.snippet else "title_only")
        toks = set(tokenize(text))
        matched: list[str] = []
        relevance = 0.0
        required_missing = 0
        for g in task.concepts:
            terms = [tt for tt in (_term_tokens(t) for t in policy.expand_terms(g.terms)) if tt]
            if any(all(t in toks for t in tt) for tt in terms):
                matched.append(g.role)
                relevance += 2.0 if g.required else 1.0
            elif g.required and g.role != "setting":
                required_missing += 1
        # A candidate missing the condition AND the relationship is not about the question.
        if "condition" not in matched and "relationship" not in matched:
            relevance = 0.0
        else:
            relevance -= 0.5 * required_missing
            relevance = max(relevance, 0.1)
        auth = classify_authority(c, route.issuer_domains, org_domains, policy.issuer_series)
        doc_type, type_basis = document_type(c)
        preferred = doc_type in route.preferred_document_types
        demoted = bool(route.preferred_document_types) and doc_type != "unknown" and not preferred
        usability = 1.0
        if held_completeness is not None:
            comp = _held(held_completeness, c)
            usability = {"full_text": 2.0, "partial_text": 1.5, "abstract": 0.5, "metadata_only": 0.0}.get(comp, 1.0)
        # A paywalled URL matters only when it is the work's sole route: a
        # DOI/PMID opens resolver, PubMed and open-access routes regardless.
        if not (c.doi or c.pmid) and _host_in(_host(c.url), _PAYWALL_HOSTS):
            usability -= 0.5
        out.append(RankedCandidate(
            candidate=c, relevance=round(relevance, 3), authority=auth.authority, usability=usability,
            matched_roles=matched, authority_basis=auth.basis, document_class=auth.document_class,
            issuer=auth.issuer, document_type=doc_type, document_type_basis=type_basis, type_preferred=preferred, type_rank=int(demoted),
            type_preference_basis=(f"{task.evidence_need.value} prefers {route.preferred_document_types} among equal "
                                   f"scores; documented other types go after preferred and unknown" if route.preferred_document_types else ""),
            ranking_version=RANKING_VERSION_V1_TEXT if canonical_text else RANKING_VERSION, text_basis=basis))
    return sorted(out, key=lambda r: r.key)


def _matches(groups, toks: set[str], policy: InvestigationPolicy) -> list[str]:
    out = []
    for g in groups:
        terms = [tt for tt in (_term_tokens(t) for t in policy.expand_terms(g.terms)) if tt]
        if any(all(t in toks for t in tt) for tt in terms):
            out.append(g.role)
    return out


def _rank_v2(task: InvestigationTask, candidates: list[Candidate], policy: InvestigationPolicy, *,
             organizations: dict | None = None, held_completeness: dict[str, str] | None = None
             ) -> list[RankedCandidate]:
    """Ranking v2 (2026-10-01 search-selection project).

    Text: canonical title + abstract from enrichment, else title + search
    snippet, else the title alone (``matching_text``; the basis is recorded).

    Band (what the source is about, from that text):
        addresses   condition, every relationship facet the question has (any
                    one when it has several), and a named population
        partial     condition and a relationship facet, missing another
                    required facet (population or intervention)
        topic_only  the condition only, or the relationship without the condition
        irrelevant  nothing essential, judged from an abstract or snippet
        insufficient_metadata
                    nothing matched, but only a bare or placeholder title was
                    available: not assessed, never reported as irrelevant

    Within a band: coverage (question term families named anywhere in the
    matched text), then focus (named in the title), then relevance (v1 facet
    scale),
    then authority (documented issuer) only among works equal on all of
    those (an additive bonus was evaluated and gave no benefit), usability,
    the need's type preference (preferred first; unknown and documented
    non-preferred types level), stable identity. ``select`` then fills the
    slots band by band, preferring components not yet covered.
    """
    from wmed.retrieval.candidates import _placeholder_title
    from wmed.retrieval.metadata import matching_text

    route = policy.route(task.evidence_need)
    org_domains = [d for o in (organizations or {}).values() for d in getattr(o, "official_domains", [])]
    components = search_components(task)
    families = question_families(task)
    rel_roles = [g for g in task.concepts if g.role == "relationship"]
    # The question's own condition (see question_condition), as the queries use it.
    concepts = [g.model_copy(update={"terms": question_condition(task, _concise(g.terms))}) if g.role == "condition" else g
                for g in task.concepts]
    out: list[RankedCandidate] = []
    for c in candidates:
        text, basis = matching_text(c)
        toks = set(tokenize(text))
        relevance = 0.0
        matched: list[str] = []
        for g in concepts:
            if _matches([g], toks, policy):
                matched.append(g.role)
                relevance += 2.0 if g.required else 1.0
        has_cond = "condition" in matched or not any(g.role == "condition" for g in concepts)
        has_rel = "relationship" in matched or not rel_roles
        others = {g.role for g in concepts if g.required and g.role in ("population", "intervention")}
        if has_cond and has_rel and others <= set(matched):
            band = "addresses"
        elif has_cond and has_rel:
            band = "partial"
        elif "condition" in matched or "relationship" in matched:
            band = "topic_only"
        elif basis == "title_only" or _placeholder_title(c.title):
            band = "insufficient_metadata"
        else:
            band = "irrelevant"
        comps = [g.role for g in components if _matches([g], toks, policy)]
        title_toks = set(tokenize((((c.extra.get("metadata") or {}).get("fields") or {}).get("title") or {}).get("value")
                                  or c.title))
        focus = sum(1 for f in families if f & title_toks)
        coverage = sum(1 for f in families if f & toks)
        auth = classify_authority(c, route.issuer_domains, org_domains, policy.issuer_series)
        doc_type, type_basis = document_type(c)
        preferred = doc_type in route.preferred_document_types
        usability = 1.0
        if held_completeness is not None:
            comp = _held(held_completeness, c)
            usability = {"full_text": 2.0, "partial_text": 1.5, "abstract": 0.5, "metadata_only": 0.0}.get(comp, 1.0)
        if not (c.doi or c.pmid) and _host_in(_host(c.url), _PAYWALL_HOSTS):
            usability -= 0.5
        out.append(RankedCandidate(
            candidate=c, relevance=round(relevance, 3), authority=auth.authority, usability=usability,
            matched_roles=matched, authority_basis=auth.basis, document_class=auth.document_class, issuer=auth.issuer,
            document_type=doc_type, document_type_basis=type_basis, type_preferred=preferred,
            # Preferred first; unknown and documented non-preferred level, so
            # a documented label is never worse than missing metadata.
            type_rank=int(bool(route.preferred_document_types) and not preferred),
            type_preference_basis=(f"{task.evidence_need.value} prefers {route.preferred_document_types} among equally "
                                   "relevant works; unknown and other documented types are level"
                                   if route.preferred_document_types else ""),
            ranking_version=RANKING_VERSION_V2, text_basis=basis, band=band, components_matched=comps,
            focus=focus, coverage=coverage))
    return sorted(out, key=lambda r: r.key)


class Selection(NamedTuple):
    chosen: list[RankedCandidate]
    reasons: dict[int, str]
    #: v2 with an explicit source requirement: what was required and whether a
    #: selected source satisfies it ({} otherwise).
    requirement: dict = {}


class SourceRequirement(NamedTuple):
    #: guideline | effectiveness | specific_source | none
    kind: str
    issuer: str = ""
    basis: str = ""


_GUIDANCE_ASK = re.compile(r"\b(guidelines?|recommendations?|recommend(?:s|ed)?|consensus statements?|position statements?"
                           r"|practice parameters?|what do (?:current )?(?:\w+ ){0,3}(?:recommend|advise))\b", re.IGNORECASE)
_GUIDANCE_TYPES = re.compile(r"guideline|consensus|recommendation|position statement|practice standard|practice parameter",
                             re.IGNORECASE)
_EFFECT_ASK = re.compile(r"\b(effective(?:ness)?|efficacy|does .{1,60} (?:work|improve|reduce|prevent)|benefit of|outcomes? with"
                         r"|affects? (?:mortality|survival|outcomes?))\b",
                         re.IGNORECASE)
_GUIDANCE_TITLE = re.compile(r"\b(guidelines?|recommendations?|consensus(?: statement)?|position statement|practice parameter"
                             r"|clinical practice)\b", re.IGNORECASE)


def source_requirement(task: InvestigationTask, organizations: dict | None = None) -> SourceRequirement:
    """What kind of source the task itself requires, from structured fields
    and explicit wording, never from the default evidence need alone:

        specific_source  `source_scope: source` / `required_source_ids`, or a
                         registered issuer named with a guidance request
        guideline        the question asks what guidance recommends, or the
                         task's `acceptable_source_types` are all guidance types
        effectiveness    whether an intervention works (need or wording)
        none             a general clinical question: no document type required
    """
    from wmed.retrieval.search_policy import issuers_named_in

    if task.source_scope == "source" or task.required_source_ids:
        return SourceRequirement("specific_source", basis="task source_scope / required_source_ids")
    asks = bool(_GUIDANCE_ASK.search(task.question))
    types = [t for t in task.acceptable_source_types if t.strip()]
    typed = bool(types) and all(_GUIDANCE_TYPES.search(t) for t in types)
    if asks or typed:
        named = issuers_named_in(task.question, organizations or {})
        if named:
            return SourceRequirement("specific_source", issuer=named[0].id,
                                     basis=f"guidance requested from a named issuer ({named[0].id})")
        return SourceRequirement("guideline", basis="question asks what guidance recommends" if asks
                                 else f"acceptable_source_types {types}")
    if task.evidence_need is EvidenceNeed.EFFECTIVENESS or _EFFECT_ASK.search(task.question):
        return SourceRequirement("effectiveness", basis="evidence need effectiveness / wording")
    return SourceRequirement("none", basis="no document type required")


_STRONG_GUIDANCE_TITLE = re.compile(r"\b(guidelines?|consensus statements?|position statements?|practice parameters?)\b",
                                    re.IGNORECASE)
_LABEL = re.compile(r"\b(prescribing information|package insert|drug label|label(?:ing)?)\b|drugsatfda|dailymed",
                    re.IGNORECASE)


def guidance_tier(r: RankedCandidate, basis: str) -> int:
    """How strongly the record shows that this candidate is applicable guidance
    (lower = stronger); 99 = not guidance:

        0  documented guideline publication type, addressing the question
        1  title calls itself a guideline / consensus or position statement /
           practice parameter, on an identified publication (DOI/PMID) or an
           issuer's / organization's own page, addressing the question
        2  documented guideline type, matching the condition only (the text
           does not show the component; still the requested kind of document)
        3  an issuer's / organization's own document (not a drug label)
        4  a title that only says "recommendations" (often a study or review),
           or an unidentified web page whose title claims to be a guideline
    """
    title = (((r.candidate.extra.get("metadata") or {}).get("fields") or {}).get("title") or {}).get("value") \
        or r.candidate.title or ""
    addresses = BAND_ORDER[r.band] <= BAND_ORDER["partial"]
    if _LABEL.search(f"{title} {r.candidate.url or ''}"):
        return 99
    if basis.startswith("publication type"):
        return 0 if addresses else 2
    if not addresses:
        return 99
    official = basis.startswith(("issuer_document", "organization_document"))
    identified = bool(r.candidate.doi or r.candidate.pmid)
    if _STRONG_GUIDANCE_TITLE.search(title) and (identified or official):
        return 1
    if official:
        return 3
    return 4  # a weak "recommendations" title, or an anonymous web page calling itself a guideline


def guidance_evidence(r: RankedCandidate) -> str:
    """Why a candidate counts as guidance ("" when nothing shows it is):
    a documented guideline publication type, an issuer's own document, or a
    title that calls itself a guideline / recommendation / consensus statement."""
    if r.document_type == "guideline":
        return f"publication type ({r.document_type_basis})"
    if r.document_class in ("issuer_document", "organization_document"):
        return f"{r.document_class}: {r.authority_basis}"
    title = (((r.candidate.extra.get("metadata") or {}).get("fields") or {}).get("title") or {}).get("value") \
        or r.candidate.title
    if _GUIDANCE_TITLE.search(title or ""):
        return "title names it a guideline/recommendation/consensus statement (claimed, not verified)"
    return ""


def select(ranked: list[RankedCandidate], limit: int, requirement: SourceRequirement | None = None,
           organizations: dict | None = None, confirmed_guidance: set[int] | None = None) -> Selection:
    """The retrieval slots. v1 records: the first ``limit`` relevant, in rank
    order. v2 records: band by band; inside the best remaining band, the work
    covering the most components not yet covered, then rank order. A
    component-complementary pick never crosses a band, so coverage cannot buy
    a less relevant source a slot."""
    pool = [r for r in ranked if r.relevant]
    if not pool or not pool[0].band:
        chosen = pool[:limit]
        return Selection(chosen, {id(r): "rank order (v1)" for r in chosen})
    chosen: list[RankedCandidate] = []
    reasons: dict[int, str] = {}
    covered: set[str] = set()
    req: dict = {}
    if requirement is not None and (requirement.kind == "guideline"
                                    or (requirement.kind == "specific_source" and requirement.issuer)):
        # Guidance and supporting research are considered separately: the best
        # applicable guidance takes the first slot; research fills the rest.
        org = (organizations or {}).get(requirement.issuer) if requirement.issuer else None
        issuer_domains = list(getattr(org, "official_domains", []) or [])
        guid = []
        for r in ranked:
            why = guidance_evidence(r)
            if not why or r.band not in SELECTABLE_BANDS:
                continue
            tier = guidance_tier(r, why)
            if tier == 99:
                continue  # not guidance (or a guidance-like page that misses the question's essentials)
            if requirement.issuer:
                hosts = {_host(u) for u in [r.candidate.url, *(r.candidate.extra.get("locations") or [])] if u}
                if not (any(_host_in(h, issuer_domains) for h in hosts) or (r.issuer and _host_in(r.issuer, issuer_domains))):
                    continue  # guidance, but not from the named issuer
            guid.append((r, why, tier))
        # Strongest evidence of being the requested guidance first, then band,
        # then rank order (fresh round 1: a dosing analysis titled
        # "...Recommendations" and an FDA label must not take the guidance slot
        # from a documented WMS guideline or a titled clinical practice guideline).
        if confirmed_guidance:
            # An assessor-confirmed requirement check (document type + relevance)
            # outranks the deterministic tiers; it can only promote a candidate the
            # deterministic rules already accept as possible guidance.
            guid = [(g, (w + "; confirmed by the relevance assessor") if id(g) in confirmed_guidance else w,
                     -1 if id(g) in confirmed_guidance else t) for g, w, t in guid]
        guid.sort(key=lambda gwt: (gwt[2], BAND_ORDER[gwt[0].band]))
        guid = [(g, (w if t != 2 else w + "; matches the condition, the text does not show the component"), t)
                for g, w, t in guid]
        req = {"kind": requirement.kind, "issuer": requirement.issuer, "basis": requirement.basis}
        if guid:
            g, why, tier = guid[0]
            confirmed = tier <= 2  # documented or titled guidance, or assessor-confirmed (-1)
            chosen.append(g)
            reasons[id(g)] = (f"band {g.band}; requested guidance ({why})"
                              + ("" if confirmed else "; UNCONFIRMED guidance (issuer page or title claim only)")
                              + ("; PARTIAL applicability (a required facet is not matched)" if g.band == "partial" else ""))
            covered |= set(g.components_matched)
            if g in pool:
                pool.remove(g)
            req.update(satisfied=confirmed, by=g.identity or g.candidate.title[:80], evidence=why,
                       **({} if confirmed else {"gap": "only unconfirmed guidance (issuer page or title claim) in the pool"}))
        else:
            req.update(satisfied=False, gap="no candidate in the pool is applicable guidance"
                       + (f" from {requirement.issuer}" if requirement.issuer else "")
                       + "; research below is background, not a substitute")
    while pool and len(chosen) < limit:
        best = min(BAND_ORDER[r.band] for r in pool)
        tier = [r for r in pool if BAND_ORDER[r.band] == best]
        gains = [len(set(r.components_matched) - covered) for r in tier]
        top = max(gains)
        pick = tier[gains.index(top)]
        new = sorted(set(pick.components_matched) - covered)
        reasons[id(pick)] = (f"band {pick.band}; " + (f"adds components {new}" if new else "no new component")
                             + ("" if pick is tier[0] else f"; preferred over higher-ranked {tier[0].identity or tier[0].candidate.title[:40]!r} "
                                "that adds fewer"))
        if req and not req.get("satisfied"):
            reasons[id(pick)] += "; background research (the requested guidance was not found)"
        chosen.append(pick)
        covered |= set(pick.components_matched)
        pool.remove(pick)
    return Selection(chosen, reasons, req)
