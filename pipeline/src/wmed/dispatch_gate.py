"""Reserve every paid request BEFORE it is sent, at the request itself.

The campaign boundary (`wmed.repair.budget`) wraps a STAGE: one reservation
around `wmed draft`, `wmed verify`, `wmed close-gaps`. A stage is not one
request. The writer retries once after a rejected answer, `close-gaps` reviews
every pending gap in a loop, `gap-search` makes a Sol objective call, a Luna
planning call per gap and Perplexity requests, and the provider transport
retries a failed request up to twice more. A one-call maximum reserved around
any of those is not a bound on what the stage can spend, and recording the
real figure afterwards cannot enforce a ceiling that had to hold beforehand.

This module moves the reservation to where money is actually spent. Every
model client comes from `wmed.providers.factory.RoleClients` and every web
searcher from `wmed.retrieval.fallback.build_web_search`; both hand out
clients wrapped by `gate_client` / `gate_searcher`. The wrapper does nothing
unless a campaign scope is open (`campaign_scope`), so production behaviour
without a campaign is byte-for-byte the previous behaviour. Inside a scope,
each request:

1. computes its OWN maximum charge from what is about to be sent — the model
   actually named, the output cap actually requested, an input bound from the
   request bytes, and every transport attempt the client can make;
2. reserves it in the campaign ledger, which refuses before anything is sent
   when the ceiling cannot cover it;
3. marks the entry dispatching, sends, and settles at the priced usage the
   provider returned — or leaves the entry `uncertain`, holding its full
   reservation, when the request raised or its usage cannot be priced.

**The input bound.** OpenAI's tokenizers are byte-level BPE: every token
decodes to at least one byte, so a request cannot contain more input tokens
than it has UTF-8 bytes. The bound is the byte length of the instructions, the
input and the JSON schema, plus a fixed allowance for message framing
(`FRAMING_TOKENS`). It is crude — roughly four times the real count for
English prose — but it is a bound on THIS request rather than a model-wide
constant, and a reservation is released to the measured cost when the call
settles, so looseness costs headroom, not money.

**Transport attempts.** `HttpProvider` retries a retriable failure
`max_retries` times, and `OpenAIClient.respond` resends once without cache
fields when the API refuses them. Each attempt is assumed to bill in full.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

from wmed.campaign import CampaignLedger, CeilingExceeded, EntryState, MaximumCharge

#: Input-token allowance for message framing, role markers and the structured
#: output wrapper, added to the request's byte count.
FRAMING_TOKENS = 2_000
#: Transport attempts assumed when a client does not expose `_http.max_retries`.
DEFAULT_TRANSPORT_ATTEMPTS = 3
#: Per-model reservation facts — reservation-only rates above the pricing
#: snapshot and the provider-enforced maximum input — come from the
#: models.yaml catalog (`wmed.model_catalog`), passed in with the scope.


class RequestRefused(CeilingExceeded):
    """A request the campaign refused BEFORE it was sent.

    Distinct from the `CeilingExceeded` a settlement above its bound raises
    after the money was spent: this one proves nothing was dispatched.
    """

    before_dispatch = True


@dataclass
class GateScope:
    """One campaign scope: the ledger, the entry prefix and what it dispatched."""

    ledger: CampaignLedger
    entry_prefix: str
    stage: str
    pricing: object
    case_id: str = ""
    entries: list[str] = field(default_factory=list)
    #: The models.yaml catalog: reservation rates and documented max input.
    catalog: object = None
    #: Called once, before the scope's first request is marked dispatching —
    #: the stage envelope records its own dispatch only when money moves.
    on_first_dispatch: object = None
    #: When set, every model request in the scope is sent with exactly this
    #: many transport attempts (the client's retry count is pinned to it) and
    #: reserved for exactly that many. A client whose retries cannot be pinned
    #: is refused, not sent with an unknown count.
    max_transport_attempts: int | None = None

    def next_entry_id(self) -> str:
        taken = {e.entry_id for e in self.ledger.read_entries()}
        n = len(self.entries) + 1
        while f"{self.entry_prefix}/r{n}" in taken:
            n += 1
        return f"{self.entry_prefix}/r{n}"

    # -- what the scope's requests came to --------------------------------
    def read(self):
        return [e for e in (self.ledger.get(i) for i in self.entries) if e is not None]

    @property
    def settled_cents(self) -> int:
        return sum(e.settled_cents or 0 for e in self.read() if e.state is EntryState.SETTLED)

    @property
    def unresolved(self) -> list[str]:
        """Entries still holding money: dispatched, outcome not established."""
        return [e.entry_id for e in self.read() if e.state is not EntryState.SETTLED]


_SCOPE: ContextVar[GateScope | None] = ContextVar("wmed_dispatch_gate_scope", default=None)


def current_scope() -> GateScope | None:
    return _SCOPE.get()


@contextmanager
def campaign_scope(
    ledger: CampaignLedger, *, entry_prefix: str, stage: str, pricing, case_id: str = "",
    on_first_dispatch=None, max_transport_attempts: int | None = None, catalog=None,
) -> Iterator[GateScope]:
    """Open a scope: every gated request inside it reserves before dispatch."""
    if max_transport_attempts is not None and max_transport_attempts < 1:
        raise ValueError("max_transport_attempts must be at least 1")
    scope = GateScope(ledger=ledger, entry_prefix=entry_prefix, stage=stage, pricing=pricing, case_id=case_id,
                      on_first_dispatch=on_first_dispatch, max_transport_attempts=max_transport_attempts,
                      catalog=catalog)
    token = _SCOPE.set(scope)
    try:
        yield scope
    finally:
        _SCOPE.reset(token)


# --------------------------------------------------------------------- bounds


def _utf8_len(value) -> int:
    if value is None:
        return 0
    if not isinstance(value, str):
        value = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return len(value.encode("utf-8"))


def transport_attempts(client, *, cache_fallback: bool) -> int:
    http = getattr(client, "_http", None)
    retries = getattr(http, "max_retries", None)
    attempts = int(retries) + 1 if isinstance(retries, int) and retries >= 0 else DEFAULT_TRANSPORT_ATTEMPTS
    return attempts * (2 if cache_fallback else 1)


def request_bound(
    *, model: str, pricing, instructions, input_text, schema, max_output_tokens: int, attempts: int,
    catalog=None,
) -> MaximumCharge:
    """The maximum charge for one model request, from the request itself."""
    price = getattr(pricing, "models", {}).get(model)
    if price is None:
        raise RequestRefused(
            f"model {model!r} is not in the pricing snapshot; a request to it cannot be bounded, "
            "so it is not sent"
        )
    if not isinstance(max_output_tokens, int) or max_output_tokens <= 0:
        raise RequestRefused("a request without a positive output cap cannot be bounded, so it is not sent")
    lc = getattr(price, "long_context", None)
    tiers = [price] + ([lc] if lc is not None else [])
    input_rate = max(
        max(float(t.input_per_million), float(getattr(t, "cache_write_input_per_million", None) or 0.0))
        for t in tiers
    )
    output_rate = max(float(t.output_per_million) for t in tiers)
    rates = catalog.reservation_rates(model) if catalog is not None else None
    if rates is not None:
        input_rate = max(input_rate, float(rates.input_per_million))
        output_rate = max(output_rate, float(rates.output_per_million))
    input_bound = _utf8_len(instructions) + _utf8_len(input_text) + _utf8_len(schema) + FRAMING_TOKENS
    # The catalog's context window bounds input from above (input + output
    # cannot exceed it); it is a context-window bound, not a documented
    # maximum-input limit.
    window = catalog.input_bound_tokens(model) if catalog is not None else None
    if window is not None:
        input_bound = min(input_bound, window)
    return MaximumCharge(
        model=model,
        max_input_tokens=input_bound,
        max_output_tokens=max_output_tokens,
        transport_attempts=max(1, attempts),
        input_rate_per_million=input_rate,
        output_rate_per_million=output_rate,
        rate_source=(
            f"config/pricing.yaml {getattr(pricing, 'pricing_version', '?')}: highest input/cache-write "
            "and output rate across the model's tiers (or the catalog's reservation_rates); input bounded by request UTF-8 bytes "
            f"+ {FRAMING_TOKENS} framing tokens (byte-level BPE: >=1 byte per token)"
        ),
    )


def search_bound(*, provider: str, pricing, requests: int) -> MaximumCharge:
    """A search call's maximum charge, expressed in the ledger's units.

    Search providers bill per request, not per token. The bound is written as
    `requests` "input tokens" at (per-request rate x 1,000,000) per million,
    so `MaximumCharge.cents` is exactly requests x per-request rate, and the
    unit is named in `rate_source`.
    """
    rates = getattr(pricing, "search", {}) or {}
    if provider not in rates:
        raise RequestRefused(f"search provider {provider!r} has no pricing row; it cannot be bounded")
    per_request = float(rates[provider].per_1000_successful_requests) / 1000.0
    return MaximumCharge(
        model=f"search:{provider}",
        max_input_tokens=max(1, requests),
        max_output_tokens=0,
        transport_attempts=1,
        input_rate_per_million=per_request * 1_000_000,
        output_rate_per_million=0.0,
        rate_source=(
            f"config/pricing.yaml search.{provider}: ${per_request:.4f} per request; "
            f"'max_input_tokens' here counts {requests} possible requests, every attempt assumed billed"
        ),
    )


# ------------------------------------------------------------------- dispatch


def _request_key(*parts) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(str(_utf8_len(p)).encode())
        h.update(b"\0")
    return h.hexdigest()[:16]


def _dispatch(scope: GateScope, charge: MaximumCharge, send, price, *, what: str, sent_probe=None):
    """Reserve -> mark dispatching -> send -> settle, or leave it uncertain.

    ``sent_probe`` (optional) returns the caller's own count of requests
    made; a network-allowance refusal is settled at MEASURED $0 only when it
    and the process's transport count both show nothing was sent."""
    entry_id = scope.next_entry_id()
    try:
        scope.ledger.reserve(
            entry_id, stage=scope.stage, maximum_charge=charge, case_id=scope.case_id,
            request_key=_request_key(what, charge.max_input_tokens, charge.max_output_tokens),
        )
    except CeilingExceeded as exc:
        raise RequestRefused(f"{what}: {exc}") from exc
    if not scope.entries and callable(scope.on_first_dispatch):
        scope.on_first_dispatch()
    scope.entries.append(entry_id)
    scope.ledger.mark_dispatching(entry_id)
    from wmed import netbudget

    sends_before = netbudget.transport_sends()
    probe_before = sent_probe() if sent_probe is not None else None
    try:
        result = send()
    except netbudget.NetworkBudgetRefused as exc:
        # The network allowance refused a request of this call BEFORE it was
        # sent. The call is free only when NOTHING of it reached a transport:
        # the process's transport count (patched transports only) and the
        # caller's own request count are unchanged. A refusal after an earlier
        # request of the same call went out (a retry, a second batch) proves
        # nothing about that request's bill and stays uncertain.
        sends_after = netbudget.transport_sends()
        nothing_sent = (sends_before is not None and sends_after == sends_before
                        and (sent_probe is None or sent_probe() == probe_before))
        if nothing_sent:
            scope.ledger.settle(
                entry_id, 0.0,
                detail=f"{what}: refused by the network allowance before any transport; measured $0 ({str(exc)[:200]})",
            )
        else:
            scope.ledger.mark_uncertain(
                entry_id, f"{what}: {type(exc).__name__} after a request of this call was sent; billing unknown "
                f"({str(exc)[:200]})",
            )
        raise
    except BaseException as exc:  # a request that raised may still have been billed
        scope.ledger.mark_uncertain(
            entry_id, f"{what}: {type(exc).__name__} after dispatch; billing unknown ({str(exc)[:200]})"
        )
        raise
    try:
        usd = price(result)
    except (KeyError, ValueError, TypeError) as exc:
        scope.ledger.mark_uncertain(entry_id, f"{what}: usage could not be priced ({exc}); spend unknown, not $0")
        return result
    # A settlement above the bound raises CeilingExceeded: the bound's basis
    # was wrong and the campaign stops. The money is recorded as measured.
    scope.ledger.settle(entry_id, usd, detail=f"{what}: measured ${usd:.6f}")
    return result


class GatedClient:
    """An `LlmClient` whose requests reserve inside an open campaign scope."""

    def __init__(self, client) -> None:
        self._inner = client

    def __getattr__(self, name):
        return getattr(self._inner, name)

    def _call(self, method: str, args, kwargs):
        fn = getattr(self._inner, method)
        scope = current_scope()
        if scope is None:
            return fn(*args, **kwargs)
        names = ("model", "instructions", "input_text", "max_output_tokens", "schema_name", "schema")
        bound = dict(zip(names, args, strict=False))
        bound.update({k: v for k, v in kwargs.items() if k in names})
        model = bound.get("model")
        if scope.max_transport_attempts is not None:
            http = getattr(self._inner, "_http", None)
            if http is None or not isinstance(getattr(http, "max_retries", None), int):
                raise RequestRefused(
                    f"this scope pins {scope.max_transport_attempts} transport attempt(s), but the client's "
                    "retry count cannot be set; the request is not sent with an unknown attempt count"
                )
            http.max_retries = scope.max_transport_attempts - 1
        charge = request_bound(
            model=model, pricing=scope.pricing, catalog=scope.catalog,
            instructions=bound.get("instructions"), input_text=bound.get("input_text"),
            schema=bound.get("schema"), max_output_tokens=bound.get("max_output_tokens", 8000),
            attempts=transport_attempts(self._inner, cache_fallback=kwargs.get("cache") is not None),
        )

        def price(result):
            from wmed.costing import stage_cost_usd

            usage = result[1]
            return stage_cost_usd(usage, scope.pricing)

        return _dispatch(
            scope, charge, lambda: fn(*args, **kwargs), price,
            what=f"{method} {model} ({bound.get('schema_name') or 'text'})",
        )

    def respond(self, *args, **kwargs):
        return self._call("respond", args, kwargs)

    def respond_json(self, *args, **kwargs):
        return self._call("respond_json", args, kwargs)

    def close(self) -> None:
        self._inner.close()


def gate_client(client):
    """Wrap a model client once. Unwrapped clients stay usable everywhere."""
    return client if isinstance(client, GatedClient) or client is None else GatedClient(client)


class GatedSearcher:
    """A web searcher whose `search()` reserves inside an open campaign scope.

    Only Perplexity is priced per request here. Any other searcher inside a
    campaign scope is refused before it is used: an unbounded provider may not
    spend against a ceiling.
    """

    def __init__(self, searcher, *, provider: str = "perplexity") -> None:
        self._inner = searcher
        self._provider = provider

    def __getattr__(self, name):
        return getattr(self._inner, name)

    def search(self, queries):
        return self._gated(queries, lambda q: self._inner.search(q))

    def search_specs(self, specs, **kwargs):
        # Typed specs reach the provider through this method too; without an
        # explicit override `__getattr__` would hand out the ungated one.
        return self._gated(specs, lambda q: self._inner.search_specs(q, **kwargs))

    def _gated(self, queries, call):
        scope = current_scope()
        queries = list(queries)
        if scope is None:
            return call(queries)
        if not hasattr(self._inner, "requests_made"):
            raise RequestRefused(
                f"searcher {type(self._inner).__name__} reports no request count; it cannot be "
                "bounded inside a campaign, so it is not used"
            )
        if hasattr(self._inner, "max_requests"):
            # Option grouping, per-spec fallback and the one filter relaxation
            # all send requests; the provider states its own worst case.
            worst = int(self._inner.max_requests(queries))
        else:
            from wmed.providers.perplexity import BATCH_MAX

            # Worst case: every batch is rejected and resent one query at a time.
            worst = -(-len(queries) // BATCH_MAX) + len(queries)
        requests = worst * transport_attempts(self._inner, cache_fallback=False)
        charge = search_bound(provider=self._provider, pricing=scope.pricing, requests=requests)
        before = int(self._inner.requests_made)

        def price(_result):
            made = int(self._inner.requests_made) - before
            rate = float(scope.pricing.search[self._provider].per_1000_successful_requests) / 1000.0
            return round(made * rate, 6)

        return _dispatch(
            scope, charge, lambda: call(queries), price,
            what=f"search {self._provider} ({len(queries)} quer{'y' if len(queries) == 1 else 'ies'})",
            sent_probe=lambda: int(self._inner.requests_made),
        )

    def close(self) -> None:
        self._inner.close()


def gate_searcher(searcher):
    """Wrap a searcher when a campaign scope is ALREADY open, else return it.

    Unlike model clients (wrapped always, gated at request time), a searcher is
    returned bare outside a scope, so the no-campaign object stays literally
    the provider object `build_web_search` has always returned. Every command
    that searches builds its searcher inside the scope it spends under.
    """
    if searcher is None or isinstance(searcher, GatedSearcher) or current_scope() is None:
        return searcher
    return GatedSearcher(searcher)
