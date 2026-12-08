"""Cost accounting and budget guardrails (spec §26–§29).

Pricing lives in config/pricing.yaml (versioned); this module only does
deterministic arithmetic. A budget limit may stop FUTURE work; it must never
skip verification of work already in flight (spec §29) — that rule is encoded
in ``BudgetDecision``.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, model_serializer


class LongContextPricing(BaseModel):
    """Rates a provider charges when ONE request crosses a context threshold.

    OpenAI prices GPT-5.6 in two tiers: a request whose input exceeds the
    boundary is repriced ENTIRELY at the long-context rates — not just the
    tokens above it (verified 2026-09-15, ``developers.openai.com/api/docs/pricing``).
    Before this existed here, a >272k-token call was recorded at roughly half
    what it was billed, silently, and the closest real call measured 268,093
    input tokens: 1.5% under the boundary. Recorded spend that can only err
    downwards is the one direction a budget must never err in.

    A model with no ``long_context`` block is priced at its single set of
    rates at every size, which is correct for models that have one tier and a
    KNOWN under-estimate for any model whose tier structure has not been
    verified. That is a limitation, and it is written down rather than
    guessed at.
    """

    boundary_input_tokens: int
    input_per_million: float
    cached_input_per_million: float
    output_per_million: float
    cache_write_input_per_million: float | None = None


class ModelPricing(BaseModel):
    input_per_million: float
    cached_input_per_million: float = 0.0
    output_per_million: float
    #: Rate for input tokens the provider WROTE into its prompt cache on this
    #: call (OpenAI ``input_tokens_details.cache_write_tokens``). OpenAI bills
    #: GPT-5.6 cache writes at a premium over ordinary uncached input; the
    #: premium is a per-model rate, not a universal provider constant, so it is
    #: declared here per model. ``None`` means the provider charges nothing
    #: extra for a write: the tokens are billed at ``input_per_million`` like
    #: any uncached input (the pre-2026-09-07 behaviour, kept for every model
    #: whose write rate has not been verified).
    cache_write_input_per_million: float | None = None

    #: Rates for a request above ``long_context.boundary_input_tokens``.
    long_context: LongContextPricing | None = None

    def tier_for(self, input_tokens: int) -> ModelPricing:
        """The rates that apply to a request of this input size.

        Returns ``self`` unchanged below the boundary, so every model without
        a long-context block, and every call under it, is priced exactly as
        before.
        """
        lc = self.long_context
        if lc is None or input_tokens <= lc.boundary_input_tokens:
            return self
        return ModelPricing(
            input_per_million=lc.input_per_million,
            cached_input_per_million=lc.cached_input_per_million,
            output_per_million=lc.output_per_million,
            cache_write_input_per_million=lc.cache_write_input_per_million,
        )


class SearchPricing(BaseModel):
    per_1000_successful_requests: float


class PricingConfig(BaseModel):
    pricing_version: str
    models: dict[str, ModelPricing]
    search: dict[str, SearchPricing] = Field(default_factory=dict)


class TokenAccounting(str, Enum):
    """How far the token counts on a ``StageUsage`` can be trusted as billing.

    No provider's usage object is reconciled against an invoice here, so the
    default says exactly that. The second member is for a provider whose
    reported figure is KNOWN to fall short of what it bills: Gemini's live
    interaction reported 153 input tokens and AI Studio billed 176, and the
    response exposes nothing that accounts for the difference. That record is
    a lower bound, is labelled as one, and is never "corrected" with a guessed
    constant — a number that pretends to be exact is worse than one that says
    it is not.
    """

    PROVIDER_REPORTED = "provider_reported"
    PROVIDER_REPORTED_LOWER_BOUND = "provider_reported_lower_bound"


class StageUsage(BaseModel):
    provider: str
    #: The model identifier the request NAMED (the configured role model).
    model: str | None = None
    #: The model identifier the provider's response REPORTED having used,
    #: when it reports one (e.g. a dated snapshot of the requested alias).
    #: Absent when the provider supplies none. Omitted from serialization
    #: while absent, so records written before it existed dump — and hash —
    #: byte-identically.
    response_model: str | None = None
    input_tokens: int = 0
    #: Input tokens READ from the provider's prompt cache (billed at the cached
    #: rate). A subset of ``input_tokens``.
    cached_input_tokens: int = 0
    #: Input tokens WRITTEN into the provider's prompt cache on this call
    #: (OpenAI ``input_tokens_details.cache_write_tokens``). Also a subset of
    #: ``input_tokens`` and disjoint from the cached (read) tokens, so the three
    #: billing classes reconcile as
    #: ``input_tokens = cached_input_tokens + cache_write_input_tokens + ordinary``.
    #: Zero for providers that report no such figure; never estimated.
    cache_write_input_tokens: int = 0
    output_tokens: int = 0
    search_requests: int = 0
    #: Provider round-trips, when a provider bills something other than the
    #: round-trip. Gemini bills each Google query it executes, so one
    #: interaction can carry several billable searches; recording both keeps
    #: "what did we ask for" separable from "what were we charged for".
    interactions: int = 0
    retries: int = 0
    #: Whether the token counts above are a provider-reported figure or a
    #: provider-reported figure known to under-count billing. Search-request
    #: counts are exact either way.
    token_accounting: TokenAccounting = TokenAccounting.PROVIDER_REPORTED
    #: The provider's usage object, verbatim, when the adapter keeps it. The
    #: billable fields above are DERIVED from this; it is never edited to
    #: agree with them or with a dashboard.
    provider_usage: dict = Field(default_factory=dict)
    #: Prompt-cache facts the provider RETURNED for this call, verbatim: the
    #: response id, the echoed ``prompt_cache_key``, any ``prompt_cache*``
    #: field on the response object, and the ``input_tokens_details`` block.
    #: Plus what WE sent (``requested``: key, mode, ttl, breakpoint offset,
    #: comparison id) so a retry's hit or miss can be read next to its
    #: request. Empty when the provider exposes nothing; never invented.
    cache_diagnostics: dict = Field(default_factory=dict)
    #: A cost the PROVIDER stated for this call, in USD, when the provider
    #: prices the call itself and says so on the response (Perplexity Agent API
    #: ``usage.cost.total_cost``). Added to the ledger as reported, never
    #: derived; ``None`` everywhere else.
    reported_cost_usd: float | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_response_model(self, handler):
        # Records written before `response_model` existed must dump — and
        # hash — byte-identically, so the key is left out while it is None.
        data = handler(self)
        if isinstance(data, dict) and data.get("response_model") is None:
            data.pop("response_model", None)
        return data


def input_token_classes(usage: StageUsage) -> tuple[int, int, int]:
    """``(ordinary, cached_read, cache_write)`` — the three billing classes of
    ``input_tokens``, reconciled so they sum to ``input_tokens`` and no token
    is charged twice. A provider figure that over-reports (writes + reads
    exceeding the input count) is clamped from the ordinary side first, so a
    premium is never invented for tokens the provider did not bill."""
    total = max(usage.input_tokens, 0)
    cached = min(max(usage.cached_input_tokens, 0), total)
    written = min(max(usage.cache_write_input_tokens, 0), total - cached)
    return total - cached - written, cached, written


def cache_view(usage: StageUsage, pricing: PricingConfig | None = None) -> dict:
    """One call's prompt-cache facts for a run record: the three input
    classes, the cached share, output, the API's diagnostics (verbatim) and,
    when pricing is given, the cost at the cache-write rate. Every number is
    API-reported; the only derived figure is the percentage."""
    ordinary, cached, written = input_token_classes(usage)
    diag = usage.cache_diagnostics or {}
    pcd = diag.get("prompt_cache_diagnostics") if isinstance(diag.get("prompt_cache_diagnostics"), dict) else {}
    view = {
        "input_tokens": usage.input_tokens,
        "ordinary_input_tokens": ordinary,
        "cached_input_tokens": cached,
        "cache_write_input_tokens": written,
        "cache_pct": round(cached / usage.input_tokens * 100, 1) if usage.input_tokens else 0.0,
        "output_tokens": usage.output_tokens,
        "prompt_cache_mode": (diag.get("requested") or {}).get("mode"),
        "comparison_reusable_tokens": pcd.get("comparison_reusable_tokens"),
        "cache_diagnostics": diag,
    }
    if pricing is not None and usage.model in pricing.models:
        view["cost_usd"] = stage_cost_usd(usage, pricing)
    return view


def stage_cost_usd(usage: StageUsage, pricing: PricingConfig) -> float:
    cost = 0.0
    if usage.model is not None:
        if usage.model not in pricing.models:
            raise KeyError(f"no pricing for model {usage.model!r} (version {pricing.pricing_version})")
        # The whole request is priced in ONE tier, chosen by its input size
        # (OpenAI reprices the entire request above the boundary, not just the
        # excess). Below the boundary, and for every model without a declared
        # long-context tier, this returns the same rates as before.
        p = pricing.models[usage.model].tier_for(usage.input_tokens)
        ordinary, cached, written = input_token_classes(usage)
        write_rate = p.input_per_million if p.cache_write_input_per_million is None else p.cache_write_input_per_million
        cost += ordinary / 1e6 * p.input_per_million
        cost += cached / 1e6 * p.cached_input_per_million
        cost += written / 1e6 * write_rate
        cost += usage.output_tokens / 1e6 * p.output_per_million
    if usage.reported_cost_usd is not None:
        cost += usage.reported_cost_usd
    if usage.search_requests:
        if usage.provider not in pricing.search:
            raise KeyError(f"no search pricing for provider {usage.provider!r}")
        cost += usage.search_requests / 1000 * pricing.search[usage.provider].per_1000_successful_requests
    return round(cost, 6)


class BudgetTier(BaseModel):
    warning_usd: float | None = None
    soft_limit_usd: float | None = None
    hard_limit_usd: float | None = None


class BudgetConfig(BaseModel):
    report: BudgetTier = Field(default_factory=BudgetTier)
    weekly: BudgetTier = Field(default_factory=BudgetTier)
    monthly: BudgetTier = Field(default_factory=BudgetTier)


class BudgetAction(str, Enum):
    PROCEED = "proceed"
    WARN = "warn"
    STOP_NEW_WORK = "stop_new_work"


class BudgetDecision(BaseModel):
    action: BudgetAction
    reasons: list[str] = Field(default_factory=list)
    # Safety invariant (spec §29): a budget stop NEVER cancels verification of
    # a report already in the pipeline. This flag is always True.
    finish_inflight_verification: bool = True


def check_budget(
    spent: dict[str, float | None],
    budget: BudgetConfig,
    unresolved: dict[str, int | None] | None = None,
    *,
    stop_new_work_on_unknown: bool = False,
) -> BudgetDecision:
    """spent maps tier name ('report'|'weekly'|'monthly') -> USD spent.

    A tier mapped to ``None`` is NOT EVALUATED: its spend is undefined in
    this context (the per-report tier without a topic), which is a different
    statement from "$0.00 was spent" and must not silently pass a threshold
    check. A missing key keeps the historic meaning of zero.

    ``unresolved`` maps a tier to the number of invocations inside it whose
    cost is unknown or only partly known. Such a tier's amount is a LOWER
    BOUND, so a threshold it has not reached is not a threshold it is known to
    be under. The decision is at least WARN and names the count.

    ``stop_new_work_on_unknown`` is for unattended callers deciding whether to
    START new work: it turns an unresolved count under a tier that has a hard
    limit into STOP_NEW_WORK, because the orchestrator cannot show the hard
    limit is not already exceeded. It is a new-work decision only —
    ``finish_inflight_verification`` stays True, and callers must not apply it
    to verification already in the pipeline.
    """
    unresolved = unresolved or {}
    reasons: list[str] = []
    action = BudgetAction.PROCEED
    for tier_name in ("report", "weekly", "monthly"):
        tier: BudgetTier = getattr(budget, tier_name)
        amount = spent.get(tier_name, 0.0)
        if amount is None:
            continue
        n_unknown = unresolved.get(tier_name) or 0
        bound = " (lower bound)" if n_unknown else ""
        if tier.hard_limit_usd is not None and amount >= tier.hard_limit_usd:
            reasons.append(f"{tier_name} hard limit reached (${amount:.2f}{bound} >= ${tier.hard_limit_usd:.2f})")
            action = BudgetAction.STOP_NEW_WORK
        elif tier.soft_limit_usd is not None and amount >= tier.soft_limit_usd:
            reasons.append(f"{tier_name} soft limit reached (${amount:.2f}{bound} >= ${tier.soft_limit_usd:.2f})")
            if action is BudgetAction.PROCEED:
                action = BudgetAction.WARN
        elif tier.warning_usd is not None and amount >= tier.warning_usd:
            reasons.append(f"{tier_name} warning threshold (${amount:.2f}{bound} >= ${tier.warning_usd:.2f})")
            if action is BudgetAction.PROCEED:
                action = BudgetAction.WARN
        if n_unknown:
            reasons.append(
                f"{tier_name} spend ${amount:.2f} is a LOWER BOUND: {n_unknown} invocation(s) of "
                "unknown or partly known cost are not in it"
            )
            if stop_new_work_on_unknown and tier.hard_limit_usd is not None:
                reasons.append(
                    f"{tier_name}: cannot show the ${tier.hard_limit_usd:.2f} hard limit is not already "
                    "exceeded — no new work started (in-flight verification is unaffected)"
                )
                action = BudgetAction.STOP_NEW_WORK
            elif action is BudgetAction.PROCEED:
                action = BudgetAction.WARN
    return BudgetDecision(action=action, reasons=reasons)
