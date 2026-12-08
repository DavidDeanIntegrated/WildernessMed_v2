"""Perplexity Agent API SOURCE RESCUE — a second tier for unmet retrieval.

WHAT IT IS FOR
    Finding a SOURCE that normal discovery (PubMed + Perplexity Search) could
    not locate: no usable results, no authoritative source, a known work with
    no retrievable representation. Its objective is "find sources", never
    "answer the medical question".

WHAT IT NEVER DOES
    * Run because studies disagree, the science is uncertain, or a source for
      a preferred conclusion has not turned up — that is source shopping, and
      ``rescue_eligible`` refuses it structurally (``SCIENCE_GAP_TYPES``).
    * Turn agent prose into anything. Candidates are parsed ONLY from the
      structured ``search_results`` output items the web_search tool produced;
      ``message`` items are discarded unread. Every rescued candidate is a
      locator that must still pass ordinary retrieval, preservation and
      admission before it can support a claim.
    * Run twice for one objective, or recursively.

COST
    The Agent API bills model tokens plus $2.50 / 1000 web_search invocations
    and reports ``usage.cost.total_cost`` (USD) on the response. Its docs set
    no cap on web_search invocations inside a step, so a worst-case cost can
    not be computed before the request is sent; for that reason rescue is
    DISABLED by default (config: ``retrieval.perplexity.rescue.enabled``). When
    it runs, the provider-reported cost is recorded; a response without one is
    recorded as a lower bound, never as $0.
"""

from __future__ import annotations

from enum import Enum

import httpx
from pydantic import BaseModel, Field

from wmed.costing import StageUsage, TokenAccounting
from wmed.providers.base import HttpProvider, ProviderError
from wmed.retrieval.candidates import Candidate

AGENT_URL = "https://api.perplexity.ai/v1/agent"

RESCUE_INSTRUCTIONS = (
    "You locate sources; you do not answer questions. Use web search to find the documents "
    "that match the retrieval objective: the official or full-text location of a guideline, "
    "report, regulation or article. Do not summarize, interpret or evaluate the evidence. "
    "When you have searched, reply with the single word DONE."
)


class RescueSkip(str, Enum):
    DISABLED = "disabled"
    UNAVAILABLE = "unavailable"
    SCIENTIFIC_UNCERTAINTY = "scientific_uncertainty_is_not_a_retrieval_deficiency"
    ALREADY_RESCUED = "already_rescued_for_this_objective"
    NOT_DEFICIENT = "retrieval_objective_already_met"


class RescueResult(BaseModel):
    objective: str
    candidates: list[Candidate] = Field(default_factory=list)
    queries_executed: list[str] = Field(default_factory=list)
    search_invocations: int = 0
    response_id: str | None = None
    cost_usd: float | None = None
    cost_reported: bool = False
    discarded_message_chars: int = 0
    status: str | None = None


def rescue_eligible(*, gap_type=None, deficient: bool, already_rescued: bool) -> tuple[bool, RescueSkip | None]:
    """Only a RETRIEVAL deficiency, once per objective."""
    from wmed.retrieval.fallback import retrieval_deficiency

    if gap_type is not None and not retrieval_deficiency(gap_type):
        return False, RescueSkip.SCIENTIFIC_UNCERTAINTY
    if already_rescued:
        return False, RescueSkip.ALREADY_RESCUED
    if not deficient:
        return False, RescueSkip.NOT_DEFICIENT
    return True, None


class PerplexitySourceRescue:
    """One Agent API interaction per objective; structured locators only."""

    provider = "perplexity_agent"

    def __init__(
        self,
        api_key: str,
        *,
        model: str,
        max_steps: int = 1,
        max_output_tokens: int = 1024,
        max_results_per_search: int = 8,
        max_candidates: int = 8,
        transport: httpx.BaseTransport | None = None,
    ):
        if not api_key:
            raise ProviderError("perplexity agent: no API key provided (PERPLEXITY_API_KEY)")
        self.model = model
        self.max_steps = max_steps
        self.max_output_tokens = max_output_tokens
        self.max_results_per_search = max_results_per_search
        self.max_candidates = max_candidates
        self.requests_made = 0
        self._usage: list[StageUsage] = []
        self._rescued: set[str] = set()
        # No retry: a second POST would be a second billed interaction.
        self._http = HttpProvider("perplexity_agent", transport=transport, max_retries=0, timeout_s=120.0,
                                  headers={"Authorization": f"Bearer {api_key}"})

    def close(self) -> None:
        self._http.close()

    def usage(self) -> list[StageUsage]:
        return list(self._usage)

    def already_rescued(self, objective: str) -> bool:
        return " ".join(objective.lower().split()) in self._rescued

    def payload(self, objective: str, queries: list[str], domain_filter: list[str] | None = None) -> dict:
        tool: dict = {
            "type": "web_search",
            "max_results": self.max_results_per_search,
            "search_context_size": "low",
        }
        if domain_filter:
            tool["filters"] = {"search_domain_filter": list(domain_filter)[:20]}
        hint = "\n".join(f"- {q}" for q in queries[:5])
        return {
            "model": self.model,
            "instructions": RESCUE_INSTRUCTIONS,
            "input": f"Retrieval objective: {objective}\nSearches already tried without success:\n{hint}",
            "tools": [tool],
            "max_steps": self.max_steps,
            "max_output_tokens": self.max_output_tokens,
            "stream": False,
        }

    def rescue(self, objective: str, queries: list[str], *, domain_filter: list[str] | None = None) -> RescueResult:
        key = " ".join(objective.lower().split())
        if key in self._rescued:
            raise ProviderError("perplexity agent: source rescue already ran for this objective")
        self._rescued.add(key)  # before the POST: a failed call is not retried either
        resp = self._http.request("POST", AGENT_URL, json=self.payload(objective, queries, domain_filter))
        self.requests_made += 1
        return self.parse(resp.json(), objective)

    def parse(self, data: dict, objective: str) -> RescueResult:
        result = RescueResult(objective=objective, response_id=data.get("id"), status=data.get("status"))
        seen: set[str] = set()
        for item in data.get("output") or []:
            if not isinstance(item, dict):
                continue
            kind = item.get("type")
            if kind == "message":
                # Generated prose: never parsed for URLs, never evidence.
                for part in item.get("content") or []:
                    if isinstance(part, dict):
                        result.discarded_message_chars += len(str(part.get("text") or ""))
                continue
            if kind != "search_results":
                continue
            result.search_invocations += 1
            result.queries_executed.extend(str(q) for q in item.get("queries") or [])
            for rank, hit in enumerate(item.get("results") or [], start=1):
                if not isinstance(hit, dict) or not hit.get("url") or hit["url"] in seen:
                    continue
                if len(result.candidates) >= self.max_candidates:
                    break
                seen.add(hit["url"])
                result.candidates.append(
                    Candidate(
                        provider=self.provider,
                        query=f"source-rescue: {objective[:160]}",
                        rank=len(result.candidates) + 1,
                        title=hit.get("title") or "",
                        url=hit["url"],
                        snippet=hit.get("snippet"),
                        published=hit.get("date"),
                        extra={
                            "search_provenance": "agent_search_results",
                            "perplexity_response_id": data.get("id"),
                            "agent_queries": list(item.get("queries") or []),
                            "rank_in_tool_result": rank,
                            "provider_date": hit.get("date"),
                            "provider_last_updated": hit.get("last_updated"),
                            "source_rescue": True,
                        },
                    )
                )
        usage = data.get("usage") or {}
        cost = (usage.get("cost") or {}).get("total_cost")
        result.cost_reported = isinstance(cost, (int, float))
        result.cost_usd = float(cost) if result.cost_reported else None
        self._usage.append(
            StageUsage(
                provider=self.provider,
                input_tokens=int(usage.get("input_tokens") or 0),
                output_tokens=int(usage.get("output_tokens") or 0),
                interactions=1,
                reported_cost_usd=result.cost_usd,
                token_accounting=(
                    TokenAccounting.PROVIDER_REPORTED if result.cost_reported
                    else TokenAccounting.PROVIDER_REPORTED_LOWER_BOUND
                ),
                provider_usage=dict(usage),
            )
        )
        return result


def build_source_rescue(cfg, *, transport=None) -> PerplexitySourceRescue | None:
    """The rescue tier, or None when disabled or without a key (never raises)."""
    import os

    rc = getattr(cfg.retrieval.perplexity, "rescue", None)
    if rc is None or not (cfg.retrieval.perplexity.enabled and rc.enabled):
        return None
    key = os.environ.get("PERPLEXITY_API_KEY", "")
    if not key:
        return None
    return PerplexitySourceRescue(
        key, model=rc.model, max_steps=rc.max_steps, max_output_tokens=rc.max_output_tokens,
        max_results_per_search=rc.max_results_per_search, max_candidates=rc.max_candidates,
        transport=transport,
    )
