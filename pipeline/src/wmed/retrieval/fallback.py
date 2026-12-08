"""Primary/fallback discovery policy: when is a SECOND search provider warranted?

Perplexity stays the primary general-web search. Gemini + Google Search is a
bounded fallback, and the whole point of this module is the word *bounded*:

    specialized retrieval (PubMed / Crossref / DailyMed / official assets)
        -> Perplexity Search (typed options, one filter relaxation)
        -> is the RETRIEVAL objective still unmet?
            no  -> stop
            yes -> one Perplexity Agent source rescue, when enabled
                   (structured search-result locators only; off by default)
                -> still unmet -> one Gemini interaction, when enabled
        -> merge + dedupe -> the ordinary artifact pipeline

Rescue precedes Gemini because it is the cheaper source-finding step on the
same account and returns structured locators; Gemini runs only if rescue is
disabled, unavailable, failed, or found nothing resolvable. Neither is ever
called twice for one objective.

Two invariants are load-bearing.

**Only retrieval deficiency triggers a fallback.** Searching again because the
evidence is uncertain, because two papers disagree, or because a verifier
objected is not retrieval — it is shopping for a source that agrees. The gate
below therefore asks what the *search* found, never what the *science* says,
and a gap whose type is about the science is ineligible however empty the
result set is.

**Provider identity is provenance, not authority.** Nothing here ranks, tiers,
or admits anything. A URL Google found is handed to the same retrieval,
completeness, provenance and admission path as a URL Perplexity found.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

from wmed.evidence.admission import RetrievalLimitation
from wmed.models.gaps import GapType
from wmed.providers.base import ProviderError
from wmed.retrieval.candidates import Candidate, dedupe

#: Gap types that are questions about the EVIDENCE rather than about whether we
#: managed to fetch a document. A fallback search cannot resolve either, and
#: letting it try is how "search until something agrees" starts.
SCIENCE_GAP_TYPES = frozenset({GapType.SCIENTIFIC_UNCERTAINTY, GapType.CONFLICTING_EVIDENCE})


class FallbackTrigger(str, Enum):
    """Why a second provider was called.

    ``RetrievalLimitation`` already names every POST-retrieval deficiency, and
    those members are reused verbatim by :func:`limitation_triggers_fallback`.
    The two members here are the PRE-retrieval states — decidable from a result
    set that has not been fetched yet — which that enum has no words for.
    """

    NO_RESULTS = "no_results"
    LOW_AUTHORITY_RESULT_SET = "low_authority_result_set"


class FallbackSkip(str, Enum):
    """Why a second provider was NOT called. All statements about policy."""

    PRIMARY_SATISFIED_OBJECTIVE = "primary_satisfied_objective"
    NOT_A_RETRIEVAL_DEFICIENCY = "not_a_retrieval_deficiency"
    PROVIDER_DISABLED = "provider_disabled"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    PROVIDER_FAILED = "provider_failed"


class FallbackDecision(BaseModel):
    """One auditable answer to 'did we escalate, and on what grounds?'"""

    used: bool = False
    trigger: FallbackTrigger | None = None
    skip: FallbackSkip | None = None
    #: Present when the fallback was warranted but could not run. It is always
    #: a RETRIEVAL statement — never a conclusion about the evidence.
    limitation: RetrievalLimitation | None = None
    outcome: str = ""
    executed_queries: list[str] = Field(default_factory=list)
    reason: str = ""
    #: The interaction ran more Google queries than the configured threshold.
    #: Detected AFTER the response — the API decides the count — so this marks
    #: the record as over budget and stops further escalation; the URLs that
    #: were paid for are kept.
    search_budget_exceeded: bool = False
    #: Structured citation URLs that could not be resolved to a destination
    #: outside Google (typed in the provider). Dropped, never emitted with
    #: Google as their issuer.
    wrapper_resolution_failures: int = 0


# ---------------------------------------------------------------------------
# Is the retrieval objective still unmet?
# ---------------------------------------------------------------------------


def _has_identifier(cand: Candidate) -> bool:
    return bool(cand.doi or cand.pmid)


def pre_retrieval_trigger(candidates: list[Candidate]) -> FallbackTrigger | None:
    """What a result set can be faulted for BEFORE anything is fetched.

    Only two things are knowable here. Nothing came back at all; or nothing
    that came back is resolvable to a citable work, which is a statement about
    the result set's usefulness for retrieval and deliberately not a judgement
    about any individual site's quality. Completeness and authority are decided
    after retrieval by the layers that read the actual bytes.
    """
    if not candidates:
        return FallbackTrigger.NO_RESULTS
    # Normalised first: a raw web result carries its DOI only inside its URL,
    # and judging the un-normalised object called a set of doi.org links
    # "unresolvable" (fixed 2026-09-15).
    if not any(_has_identifier(c.normalized()) for c in candidates):
        return FallbackTrigger.LOW_AUTHORITY_RESULT_SET
    return None


def limitation_triggers_fallback(limitation: RetrievalLimitation | None) -> bool:
    """Post-retrieval: every ``RetrievalLimitation`` is a retrieval deficiency.

    That is the whole content of the enum's own docstring — it has no member
    meaning the science is unknown — so no filtering is needed here beyond
    "did retrieval come up short".
    """
    return limitation is not None


def retrieval_deficiency(gap_type: GapType | None) -> bool:
    """May a gap of this type escalate to a second search provider at all?"""
    return gap_type not in SCIENCE_GAP_TYPES


# ---------------------------------------------------------------------------
# The composite provider
# ---------------------------------------------------------------------------


def fallback_usage(searcher) -> list:
    """The fallback provider's own metered usage, if one ran.

    Returned as ordinary ``StageUsage`` rows so Gemini spend lands in the same
    cost report as everything else rather than in a private ledger.
    """
    fn = getattr(searcher, "fallback_usage", None)
    return list(fn()) if callable(fn) else []


def primary_only(searcher):
    """The primary provider behind ``searcher``, fallback stripped.

    Callers that have decided a question is not a retrieval deficiency use this
    instead of a keyword flag, so the primary adapter's interface stays exactly
    what it was.
    """
    inner = getattr(searcher, "primary", None)
    return searcher if inner is None else inner


class FallbackDiscovery:
    """Perplexity first; one Gemini interaction only if retrieval fell short.

    Duck-types ``PerplexitySearch`` so every existing call site is unchanged.
    ``fallback=None`` is a legitimate configuration — Gemini disabled, or no
    key — and produces a typed provider-unavailable limitation rather than an
    exception, because a missing fallback must never break primary discovery.
    """

    def __init__(self, primary, fallback=None, *, enabled: bool = True, rescue=None):
        self.primary = primary
        self.fallback = fallback
        self.enabled = enabled
        #: Perplexity Agent source rescue (``wmed.retrieval.source_rescue``), or None.
        self.rescue = rescue
        self.decisions: list[FallbackDecision] = []

    # -- pass-through accounting for the primary --------------------------

    @property
    def requests_made(self) -> int:
        return getattr(self.primary, "requests_made", 0)

    @property
    def retries_used(self) -> int:
        return getattr(self.primary, "retries_used", 0)

    @property
    def fallback_interactions(self) -> int:
        return getattr(self.fallback, "requests_made", 0) if self.fallback else 0

    @property
    def fallback_search_queries(self) -> int:
        return getattr(self.fallback, "search_queries_made", 0) if self.fallback else 0

    def fallback_usage(self) -> list:
        out = list(self.rescue.usage()) if self.rescue is not None else []
        return out + (list(self.fallback.usage()) if self.fallback is not None else [])

    @property
    def batches(self) -> list[dict]:
        return list(getattr(self.primary, "batches", []))

    def close(self) -> None:
        if self.primary is not None:
            self.primary.close()
        if self.fallback is not None:
            self.fallback.close()
        if self.rescue is not None:
            self.rescue.close()

    # -- discovery ---------------------------------------------------------

    def search(self, queries: list) -> list[Candidate]:
        return self.search_specs(queries)

    def search_specs(self, specs: list, objective: str | None = None) -> list[Candidate]:
        """Typed specs (or plain strings) through the primary, then the
        escalation policy. ``objective`` names the retrieval objective for the
        once-per-objective rescue bound; it defaults to the queries."""
        if self.primary is None:
            found = []
        elif hasattr(self.primary, "search_specs"):
            from wmed.providers.perplexity import PerplexitySearchSpec

            found = self.primary.search_specs(
                [s if isinstance(s, PerplexitySearchSpec) else PerplexitySearchSpec(query=s) for s in specs]
            )
        else:
            found = self.primary.search([getattr(s, "query", s) for s in specs])
        queries = [getattr(s, "query", s) for s in specs]
        trigger = pre_retrieval_trigger(found)
        if trigger is None:
            self.decisions.append(
                FallbackDecision(
                    used=False,
                    skip=FallbackSkip.PRIMARY_SATISFIED_OBJECTIVE,
                    reason="primary discovery returned resolvable candidates",
                )
            )
            return found
        rescued = self._rescue(queries, trigger, objective or " | ".join(queries), specs)
        if rescued and pre_retrieval_trigger(rescued) is None:
            return dedupe(found + rescued)
        extra, _ = self._escalate(queries, trigger)
        merged = found + rescued + extra
        return dedupe(merged) if (rescued or extra) else found

    def _rescue(self, queries: list[str], trigger: FallbackTrigger, objective: str, specs: list) -> list[Candidate]:
        """At most one Agent source rescue per objective; never recursive."""
        if self.rescue is None:
            return []
        from wmed.retrieval.source_rescue import rescue_eligible

        ok, skip = rescue_eligible(deficient=True, already_rescued=self.rescue.already_rescued(objective))
        if not ok:
            self.decisions.append(FallbackDecision(used=False, trigger=trigger, skip=FallbackSkip.PROVIDER_DISABLED,
                                                   outcome=f"source_rescue_skipped:{skip.value}",
                                                   reason="perplexity agent source rescue not run"))
            return []
        allow = sorted({d for s in specs for d in getattr(s, "allowlist", [])})
        try:
            result = self.rescue.rescue(objective, queries, domain_filter=allow or None)
        except ProviderError as exc:
            self.decisions.append(FallbackDecision(used=True, trigger=trigger, skip=FallbackSkip.PROVIDER_FAILED,
                                                   limitation=RetrievalLimitation.ARTIFACT_RETRIEVAL_FAILED,
                                                   outcome="source_rescue_provider_error", reason=str(exc)[:300]))
            return []
        self.decisions.append(
            FallbackDecision(
                used=True, trigger=trigger, outcome="source_rescue",
                executed_queries=list(result.queries_executed),
                limitation=None if result.candidates else RetrievalLimitation.CURRENT_RETRIEVAL_POLICY_EXHAUSTED,
                reason=(f"perplexity agent source rescue returned {len(result.candidates)} locator(s) from "
                        f"{result.search_invocations} search result set(s); cost "
                        + (f"${result.cost_usd:.4f} (provider-reported)" if result.cost_reported
                           else "not reported (lower bound)")),
            )
        )
        return list(result.candidates)

    def _escalate(self, queries: list[str], trigger: FallbackTrigger):
        """One interaction. Never a second, and never a recursive retry."""
        if not self.enabled:
            self.decisions.append(
                FallbackDecision(
                    used=False, trigger=trigger, skip=FallbackSkip.PROVIDER_DISABLED,
                    limitation=RetrievalLimitation.CURRENT_RETRIEVAL_POLICY_EXHAUSTED,
                    reason="google fallback is disabled in configuration",
                )
            )
            return [], self.decisions[-1]
        if self.fallback is None:
            self.decisions.append(
                FallbackDecision(
                    used=False, trigger=trigger, skip=FallbackSkip.PROVIDER_UNAVAILABLE,
                    limitation=RetrievalLimitation.CURRENT_RETRIEVAL_POLICY_EXHAUSTED,
                    reason="google fallback is not configured (no credentials)",
                )
            )
            return [], self.decisions[-1]
        try:
            result = self.fallback.discover(queries)
        except ProviderError as exc:
            # An API failure is a failure to SEARCH. It says nothing at all
            # about the evidence, and it does not earn a second attempt.
            self.decisions.append(
                FallbackDecision(
                    used=True, trigger=trigger, skip=FallbackSkip.PROVIDER_FAILED,
                    limitation=RetrievalLimitation.ARTIFACT_RETRIEVAL_FAILED,
                    outcome="provider_error", reason=str(exc),
                )
            )
            return [], self.decisions[-1]
        self.decisions.append(
            FallbackDecision(
                used=True,
                trigger=trigger,
                outcome=result.outcome.value,
                executed_queries=list(result.executed_queries),
                limitation=(
                    None
                    if result.candidates
                    else RetrievalLimitation.CURRENT_RETRIEVAL_POLICY_EXHAUSTED
                ),
                reason=result.detail or f"google fallback returned {len(result.candidates)} url(s)",
                search_budget_exceeded=result.search_budget_exceeded,
                wrapper_resolution_failures=len(result.resolution_failures),
            )
        )
        return result.candidates, self.decisions[-1]


# ---------------------------------------------------------------------------
# Official-asset escalation
# ---------------------------------------------------------------------------


def discover_official_with_fallback(
    work,
    issuer,
    orgs,
    *,
    search,
    retrieve,
    fallback_search=None,
    provider: str = "",
    fallback_provider: str = "",
    **kw,
):
    """Ask the issuer's own site again, through Google, only if it is still missing.

    The second attempt reuses ``discover_official_artifacts`` unchanged, which
    is what keeps Google off a fast path: the returned URLs face the same
    official-domain check, the same retrieval, and the same work-identity
    comparison. Google does not prove official provenance — the organization
    domain registry does.
    """
    from wmed.retrieval.official import discover_official_artifacts

    first = discover_official_artifacts(
        work, issuer, orgs, search=search, retrieve=retrieve, provider=provider, **kw
    )
    if fallback_search is None or not first.ran or first.found_full_text:
        return first, None

    second = discover_official_artifacts(
        work, issuer, orgs, search=fallback_search, retrieve=retrieve,
        provider=fallback_provider or "gemini_google", **kw,
    )
    decision = FallbackDecision(
        used=True,
        trigger=FallbackTrigger.NO_RESULTS if not first.artifacts else None,
        limitation=(
            None
            if second.found_full_text
            else RetrievalLimitation.NO_USABLE_FULL_TEXT_RETRIEVED_YET
        ),
        outcome="official_asset_retry",
        reason="the issuer's own full text was not found by primary discovery",
    )
    if decision.trigger is None:
        decision.trigger = FallbackTrigger.LOW_AUTHORITY_RESULT_SET
    # Merge: one discovery record for one work, both providers' considerations.
    first.considered.extend(second.considered)
    known = {a.locator for a in first.artifacts}
    first.artifacts.extend(a for a in second.artifacts if a.locator not in known)
    first.queries.extend(q for q in second.queries if q not in first.queries)
    return first, decision


def official_search_callable(gemini, *, max_urls: int = 5):
    """Adapt the Gemini provider to ``discover_official_artifacts``'s ``search``.

    The model writes its own Google queries from the objective, so the
    site-scoped query is passed as the objective rather than as a literal
    search string; ``host_is_official`` is the hard filter either way.
    """

    def _search(query: str) -> list[str]:
        try:
            result = gemini.discover([query])
        except ProviderError:
            return []
        return [c.url for c in result.candidates[:max_urls] if c.url]

    return _search


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


def build_gemini(cfg, *, transport=None):
    """The Gemini adapter, or ``None`` when it is not usable.

    Returning ``None`` rather than raising is the point: Gemini is a fallback
    capability, and neither a disabled flag nor a missing key may break
    ordinary Perplexity discovery. The one thing that IS refused up front is an
    unpriced model — ``GEMINI_SEARCH_MODEL`` can override the configured
    default, and discovering mid-run that its rate is unknown would fail a
    costing lookup after the money had already been spent.
    """
    import os

    from wmed.providers.gemini import GeminiGoogleSearch

    gem = cfg.retrieval.gemini_google
    if not gem.enabled:
        return None
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        return None
    model = os.environ.get("GEMINI_SEARCH_MODEL") or gem.model
    if model not in cfg.pricing.models:
        raise ValueError(
            f"gemini search model {model!r} has no row in config/pricing.yaml "
            f"(version {cfg.pricing.pricing_version}); refusing to enable an unpriced provider"
        )
    return GeminiGoogleSearch(
        api_key=key,
        model=model,
        max_urls=gem.max_urls,
        max_search_queries=gem.max_search_queries,
        transport=transport,
    )


def build_web_search(cfg, *, transport=None, gemini_transport=None, rescue_transport=None):
    """The discovery searcher for this run: Perplexity, optionally wrapped.

    When no second tier is enabled this returns the bare ``PerplexitySearch``,
    so a disabled fallback is the plain primary rather than a composite that
    happens not to fire. A missing Perplexity key degrades to ``None`` (PubMed
    and specialised retrieval continue) with a warning, instead of aborting
    the run — discovery records that no web search ran.
    """
    import os
    import sys

    from wmed.providers.perplexity import PerplexitySearch
    from wmed.retrieval.source_rescue import build_source_rescue

    pc = cfg.retrieval.perplexity
    if not pc.enabled:
        return None
    key = os.environ.get("PERPLEXITY_API_KEY", "")
    if not key:
        print("warning: PERPLEXITY_API_KEY is not set; web discovery is skipped for this run", file=sys.stderr)
        return None
    primary = PerplexitySearch(
        api_key=key,
        max_results=pc.max_results,
        transport=transport,
        # getattr: a config object predating these fields keeps working.
        search_context_size=getattr(pc, "search_context_size", None),
        batch_size=getattr(pc, "batch_size", 5),
        filter_relaxation=getattr(pc, "filter_relaxation", True),
    )
    from wmed.dispatch_gate import current_scope, gate_searcher

    if current_scope() is not None:
        # Inside a campaign every search reserves per request, and only the
        # per-request-priced primary can be bounded that way. The fallback is
        # not built, rather than built and left outside the gate.
        return gate_searcher(primary)
    gemini = build_gemini(cfg, transport=gemini_transport)
    rescue = build_source_rescue(cfg, transport=rescue_transport)
    if gemini is None and rescue is None:
        # Gated: inside a campaign scope each search reserves before it is
        # sent (`wmed.dispatch_gate`); outside one it is the bare searcher.
        return gate_searcher(primary)
    return FallbackDiscovery(primary, gemini, enabled=gemini is not None, rescue=rescue)
