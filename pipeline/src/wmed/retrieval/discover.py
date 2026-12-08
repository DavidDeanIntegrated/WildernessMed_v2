"""Discovery: topic -> candidate source corpus (Phase 2, spec §12–§13).

Query planning here is DETERMINISTIC (templates over topic metadata); the
optional LLM planner (`wmed discover --llm-plan`, research.query_planner) only
ever ADDS queries on top of these. `plan_queries` is the v1 template;
`corpus.query_version: v2` uses wmed.retrieval.corpus.plan_queries_v2. Discovery runs PubMed (authoritative, free) plus Perplexity (broad
web, batched) and persists everything needed to reproduce the corpus:
the plan, raw candidates, deduped candidates, and per-provider usage/cost.
"""

from __future__ import annotations

from datetime import UTC, datetime

from pydantic import BaseModel, Field

from wmed.costing import PricingConfig, StageUsage, stage_cost_usd
from wmed.curriculum.loader import Curriculum
from wmed.models.topic import Topic
from wmed.retrieval.candidates import Candidate, dedupe
from wmed.retrieval.fallback import FallbackDecision, fallback_usage

RECENT_WINDOW_YEARS = 3


class QueryPlan(BaseModel):
    topic_id: str
    pubmed_queries: list[str]
    web_queries: list[str]


class DiscoveryResult(BaseModel):
    topic_id: str
    started_at: datetime
    plan: QueryPlan
    candidates_raw: int
    candidates: list[Candidate]
    usage: list[StageUsage] = Field(default_factory=list)
    cost_usd: float = 0.0
    pricing_version: str | None = None
    #: Why a second search provider was or was not called. Empty when no
    #: fallback is configured, which is the default.
    fallback_decisions: list[FallbackDecision] = Field(default_factory=list)
    #: One record per successful Perplexity request: queries, the options
    #: sent, intents and policy, response id, results returned, relaxation.
    web_search_batches: list[dict] = Field(default_factory=list)
    #: Why web discovery did not run, when it did not (e.g. no API key).
    web_search_skipped: str | None = None
    #: Shared metadata enrichment report (wmed.retrieval.metadata), when enabled.
    enrichment: dict | None = None


def plan_queries(topic: Topic, cur: Curriculum, today: datetime | None = None) -> QueryPlan:
    now = today or datetime.now(UTC)
    years = " ".join(str(now.year - i) for i in range(RECENT_WINDOW_YEARS))
    terms = topic.search_terms or [topic.title]
    primary = terms[0]
    tiab = " OR ".join(f'"{t}"[Title/Abstract]' for t in terms)

    pubmed = [
        f"({tiab}) AND (guideline[pt] OR practice guideline[pt])",
        f"({tiab}) AND (systematic review[pt] OR meta-analysis[pt])",
        f"wilderness {primary}",
    ]
    web = [
        f"{primary} clinical practice guideline wilderness medical society",
        f"{primary} guideline update {now.year}",
        f"{primary} systematic review {years}",
        f"{primary} wilderness prehospital management evidence",
    ]
    # Known expected sources get targeted currency checks.
    for sid in topic.expected_sources:
        source = cur.sources.get(sid)
        if source and source.organization:
            web.append(f"{source.organization} {primary} guideline latest update")
    return QueryPlan(topic_id=topic.id, pubmed_queries=pubmed, web_queries=web)


def run_discovery(
    topic: Topic,
    cur: Curriculum,
    pubmed,  # PubMedClient-compatible
    web_search,  # PerplexitySearch-compatible, or None
    pricing: PricingConfig,
    max_results_per_query: int = 8,
    plan: QueryPlan | None = None,
    extra_usage: list[StageUsage] | None = None,
    search_defaults=None,
) -> DiscoveryResult:
    """``search_defaults`` (``SearchDefaults``) turns the plan into typed
    Perplexity specs (``search_policy.discovery_search_specs``): the planned
    queries stay broad and registered issuers add official-domain queries.
    Without it, or with a searcher that has no ``search_specs``, the plain
    query list is sent exactly as before."""
    started = datetime.now(UTC)
    if plan is None:
        plan = plan_queries(topic, cur, today=started)

    raw: list[Candidate] = []
    usage: list[StageUsage] = list(extra_usage or [])

    pubmed_retries_before = int(getattr(pubmed, "retries_used", 0) or 0)  # a client may be shared across topics
    for query in plan.pubmed_queries:
        raw.extend(pubmed.search(query, max_results=max_results_per_query))
    usage.append(
        StageUsage(provider="pubmed", search_requests=0,
                   retries=int(getattr(pubmed, "retries_used", 0) or 0) - pubmed_retries_before)
    )  # NCBI E-utilities are unmetered; recorded for completeness (spec Phase 7 gate)

    batches: list[dict] = []
    if web_search is not None:
        # A searcher may be SHARED across topics (surveillance sweeps ten with one client): its counters and usage
        # lists are cumulative, so this topic records only what it added (2026-10-12: the cumulative count made a
        # surveillance run report $0.73 for $0.31 of ledger-settled spend).
        before_requests = int(getattr(web_search, "requests_made", 0) or 0)
        before_retries = int(getattr(web_search, "retries_used", 0) or 0)
        before_batches = len(list(getattr(web_search, "batches", []) or []))
        before_fallback = _fallback_lengths(web_search)
        before_decisions = len(list(getattr(web_search, "decisions", []) or []))
        if search_defaults is not None and hasattr(web_search, "search_specs"):
            from wmed.retrieval.search_policy import discovery_search_specs

            specs = discovery_search_specs(topic, cur, plan, search_defaults, today=started)
            raw.extend(web_search.search_specs(specs))
        else:
            raw.extend(web_search.search(plan.web_queries))
        batches = list(getattr(web_search, "batches", []))[before_batches:]
        usage.append(
            StageUsage(
                provider="perplexity",
                search_requests=int(web_search.requests_made) - before_requests,
                retries=int(web_search.retries_used) - before_retries,
            )
        )
        # A fallback provider bills separately and is recorded separately; if
        # none ran this adds nothing at all.
        usage.extend(_fallback_added(web_search, before_fallback))
        fallback_decisions = list(getattr(web_search, "decisions", []))[before_decisions:]
    else:
        fallback_decisions = []

    deduped = dedupe(raw)
    cost = sum(
        stage_cost_usd(u, pricing) for u in usage
        if u.search_requests or u.model or u.reported_cost_usd is not None
    )
    return DiscoveryResult(
        topic_id=topic.id,
        started_at=started,
        plan=plan,
        candidates_raw=len(raw),
        candidates=deduped,
        usage=usage,
        fallback_decisions=fallback_decisions,
        web_search_batches=batches,
        web_search_skipped=None if web_search is not None else "no web searcher (disabled or no PERPLEXITY_API_KEY)",
        cost_usd=round(cost, 6),
        pricing_version=pricing.pricing_version,
    )


def _fallback_parts(searcher) -> list[list]:
    """The fallback providers' usage lists, one per provider (rescue, then Gemini), so a delta is taken per provider
    rather than over their concatenation (which would misattribute a row added to the first list)."""
    out = []
    for name in ("rescue", "fallback"):
        prov = getattr(searcher, name, None)
        out.append(list(prov.usage()) if prov is not None and callable(getattr(prov, "usage", None)) else [])
    if not any(out):
        out = [list(fallback_usage(searcher))]
    return out


def _fallback_lengths(searcher) -> list[int]:
    return [len(p) for p in _fallback_parts(searcher)]


def _fallback_added(searcher, before: list[int]) -> list:
    parts = _fallback_parts(searcher)
    if len(parts) != len(before):
        before = [0] * len(parts)
    return [row for part, n in zip(parts, before, strict=True) for row in part[n:]]
