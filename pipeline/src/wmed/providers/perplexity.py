"""Perplexity Search API adapter — SOURCE DISCOVERY ONLY (spec §12.2).

TRUST BOUNDARY
    Results are candidate LOCATORS, never evidence. A title, snippet or date
    Perplexity returns is search-provider metadata: it ranks and describes a
    candidate; the retrieval layer must still fetch and preserve the source's
    own bytes before anything in it can support a packet claim.

API FACTS THIS ADAPTER RELIES ON (official docs, verified 2026-09-15, and live
probes recorded in docs/perplexity-search.md)
    * ``POST https://api.perplexity.ai/search``; ``query`` is a string or up to
      5 strings; billed per successful request ($5 / 1000), rate-limited per
      query (50 query units per second; a 429 is not billed).
    * ``max_results`` 1–20 (web). It caps the WHOLE request: a two-query
      request with ``max_results=10`` returned 10 results in total, dominated
      by one query, and the response is one flat ``results`` list with no
      per-result query attribution. A batch therefore asks for
      ``per_query x queries`` (capped at 20), and its candidates carry
      batch-level provenance only — never a claim about which query found them.
    * ``search_context_size`` (low/medium/high) is mutually exclusive with
      ``max_tokens`` / ``max_tokens_per_page``.
    * ``search_domain_filter``: up to 20 entries, allowlist OR denylist
      (``-`` prefix), never both; a path may be appended.
    * ``search_language_filter``: ISO 639-1 codes (the reference says 20, the
      guide says 10; the smaller is enforced). ``country``: ISO 3166-1 alpha-2.
    * Date filters are ``MM/DD/YYYY``: ``search_after_date_filter``,
      ``search_before_date_filter``, ``last_updated_after_filter``,
      ``last_updated_before_filter``; ``search_recency_filter`` is
      hour/day/week/month/year.

``search(list[str])`` keeps working exactly as a caller expects;
``search_specs`` takes typed per-query options (``PerplexitySearchSpec``).
Queries are grouped by IDENTICAL request options and batched within a group;
a batch the API rejects falls back to one request per query. A filtered
request that returns nothing may be repeated ONCE without its restrictive
filters (never for a spec marked ``strict_domain``), and every candidate from
the repeat says so.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from typing import Literal
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel, Field, field_validator, model_validator

from wmed.providers.base import HttpProvider, ProviderError
from wmed.retrieval.candidates import Candidate

SEARCH_URL = "https://api.perplexity.ai/search"
#: Queries per request (API maximum).
BATCH_MAX = 5
#: ``max_results`` range for web search (API).
MAX_RESULTS_MIN, MAX_RESULTS_MAX = 1, 20
MAX_DOMAIN_FILTERS = 20
MAX_LANGUAGE_FILTERS = 10
MAX_TOKENS_LIMIT = 1_000_000
CONTEXT_SIZES = ("low", "medium", "high")
RECENCY_VALUES = ("hour", "day", "week", "month", "year")

#: A domain filter entry: optional "-" (deny), then a hostname (optionally with
#: a path) or a bare top-level domain such as ".gov".
_DOMAIN_ENTRY = re.compile(
    r"^-?(?:\.[a-z]{2,24}|(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,24}(?:/[A-Za-z0-9._~%/-]*)?)$"
)
_LANGUAGE = re.compile(r"^[a-z]{2}$")
_COUNTRY = re.compile(r"^[A-Z]{2}$")


def _mmddyyyy(d: date) -> str:
    return d.strftime("%m/%d/%Y")


class PerplexitySearchSpec(BaseModel):
    """One query and the request options it needs.

    Options are validated against the API's documented limits when the spec
    is built, so an invalid combination fails before any request is sent.
    Provenance fields (``intent``, ``policy``) never reach the API.
    """

    query: str
    #: Results wanted FOR THIS QUERY. ``None`` = the client's default.
    max_results: int | None = None
    search_context_size: Literal["low", "medium", "high"] | None = None
    max_tokens: int | None = None
    max_tokens_per_page: int | None = None
    domain_filter: list[str] = Field(default_factory=list)
    language_filter: list[str] = Field(default_factory=list)
    country: str | None = None
    published_after: date | None = None
    published_before: date | None = None
    updated_after: date | None = None
    updated_before: date | None = None
    recency: Literal["hour", "day", "week", "month", "year"] | None = None
    #: Retrieval objective this query serves (``wmed.retrieval.search_policy``).
    intent: str = "general"
    #: The objective requires the source to come from the filtered domains: the
    #: filter is never relaxed, because a broader result could not satisfy it.
    strict_domain: bool = False
    #: Why the options are what they are — recorded, never sent.
    policy: dict = Field(default_factory=dict)

    @field_validator("query")
    @classmethod
    def _query(cls, v: str) -> str:
        v = " ".join(v.split())
        if not v:
            raise ValueError("empty search query")
        return v

    @field_validator("max_results")
    @classmethod
    def _max_results(cls, v):
        if v is not None and not MAX_RESULTS_MIN <= v <= MAX_RESULTS_MAX:
            raise ValueError(f"max_results must be {MAX_RESULTS_MIN}-{MAX_RESULTS_MAX} for web search, got {v}")
        return v

    @field_validator("max_tokens", "max_tokens_per_page")
    @classmethod
    def _tokens(cls, v):
        if v is not None and not 1 <= v <= MAX_TOKENS_LIMIT:
            raise ValueError(f"token budget must be 1-{MAX_TOKENS_LIMIT}, got {v}")
        return v

    @field_validator("domain_filter")
    @classmethod
    def _domains(cls, v: list[str]) -> list[str]:
        out = [d.strip().lower() for d in v if d.strip()]
        if len(out) > MAX_DOMAIN_FILTERS:
            raise ValueError(f"search_domain_filter allows at most {MAX_DOMAIN_FILTERS} entries, got {len(out)}")
        bad = [d for d in out if not _DOMAIN_ENTRY.match(d)]
        if bad:
            raise ValueError(f"invalid domain filter entr(y/ies): {bad}")
        deny = [d for d in out if d.startswith("-")]
        if deny and len(deny) != len(out):
            raise ValueError("search_domain_filter cannot mix allowlist and denylist entries")
        return out

    @field_validator("language_filter")
    @classmethod
    def _languages(cls, v: list[str]) -> list[str]:
        out = [x.strip().lower() for x in v if x.strip()]
        if len(out) > MAX_LANGUAGE_FILTERS:
            raise ValueError(f"search_language_filter allows at most {MAX_LANGUAGE_FILTERS} codes")
        bad = [x for x in out if not _LANGUAGE.match(x)]
        if bad:
            raise ValueError(f"language codes must be ISO 639-1 (two letters): {bad}")
        return out

    @field_validator("country")
    @classmethod
    def _country(cls, v):
        if v is None:
            return v
        v = v.strip().upper()
        if not _COUNTRY.match(v):
            raise ValueError(f"country must be an ISO 3166-1 alpha-2 code, got {v!r}")
        return v

    @model_validator(mode="after")
    def _combinations(self) -> PerplexitySearchSpec:
        if self.search_context_size is not None and (self.max_tokens or self.max_tokens_per_page):
            raise ValueError("search_context_size cannot be combined with max_tokens / max_tokens_per_page")
        if self.recency is not None and any(
            (self.published_after, self.published_before, self.updated_after, self.updated_before)
        ):
            # Not documented either way; WMOS refuses the ambiguous combination.
            raise ValueError("search_recency_filter cannot be combined with explicit date filters")
        for lo, hi, name in (
            (self.published_after, self.published_before, "published"),
            (self.updated_after, self.updated_before, "updated"),
        ):
            if lo and hi and lo > hi:
                raise ValueError(f"{name}_after is later than {name}_before")
        if self.strict_domain and not self.allowlist:
            raise ValueError("strict_domain requires an allowlist domain filter")
        return self

    # -- derived -------------------------------------------------------------

    @property
    def allowlist(self) -> list[str]:
        return [d for d in self.domain_filter if not d.startswith("-")]

    @property
    def restrictive(self) -> bool:
        """Options that can hide results: domains, dates, recency, country, language."""
        return bool(
            self.domain_filter or self.language_filter or self.country or self.recency
            or self.published_after or self.published_before or self.updated_after or self.updated_before
        )

    def request_options(self, default_context: str | None = None) -> dict:
        """The API parameters this spec sends, apart from query and max_results."""
        opts: dict = {}
        if self.max_tokens or self.max_tokens_per_page:
            if self.max_tokens:
                opts["max_tokens"] = self.max_tokens
            if self.max_tokens_per_page:
                opts["max_tokens_per_page"] = self.max_tokens_per_page
        elif self.search_context_size or default_context:
            opts["search_context_size"] = self.search_context_size or default_context
        if self.domain_filter:
            opts["search_domain_filter"] = list(self.domain_filter)
        if self.language_filter:
            opts["search_language_filter"] = list(self.language_filter)
        if self.country:
            opts["country"] = self.country
        if self.published_after:
            opts["search_after_date_filter"] = _mmddyyyy(self.published_after)
        if self.published_before:
            opts["search_before_date_filter"] = _mmddyyyy(self.published_before)
        if self.updated_after:
            opts["last_updated_after_filter"] = _mmddyyyy(self.updated_after)
        if self.updated_before:
            opts["last_updated_before_filter"] = _mmddyyyy(self.updated_before)
        if self.recency:
            opts["search_recency_filter"] = self.recency
        return opts

    def relaxed(self) -> PerplexitySearchSpec:
        """The same objective without the filters that can hide results."""
        return self.model_copy(
            update={
                "domain_filter": [], "language_filter": [], "country": None, "recency": None,
                "published_after": None, "published_before": None,
                "updated_after": None, "updated_before": None,
                "policy": {**self.policy, "filter_relaxed": True},
            }
        )


def group_specs(specs: list[PerplexitySearchSpec], batch_size: int, default_max_results: int,
                default_context: str | None) -> list[list[PerplexitySearchSpec]]:
    """Deterministic batches: IDENTICAL options only, first-appearance order,
    never more than ``batch_size`` queries, never the same query twice."""
    if not 1 <= batch_size <= BATCH_MAX:
        raise ValueError(f"batch_size must be 1-{BATCH_MAX}")
    groups: dict[str, list[PerplexitySearchSpec]] = {}
    seen: set[tuple[str, str]] = set()
    for spec in specs:
        key = json.dumps(
            [spec.request_options(default_context), spec.max_results or default_max_results, spec.strict_domain],
            sort_keys=True,
        )
        ident = (key, spec.query.lower())
        if ident in seen:
            continue
        seen.add(ident)
        groups.setdefault(key, []).append(spec)
    out: list[list[PerplexitySearchSpec]] = []
    for members in groups.values():
        out.extend(members[i : i + batch_size] for i in range(0, len(members), batch_size))
    return out


def host_matches(url: str | None, domains: list[str]) -> bool:
    """Does the URL's host (and path, when the filter has one) fall under an
    allowlist entry? A bare TLD entry (".gov") matches by suffix."""
    if not url:
        return False
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    for entry in domains:
        if entry.startswith("-"):
            continue
        if entry.startswith("."):
            if host.endswith(entry):
                return True
            continue
        dom, _, path = entry.partition("/")
        if (host == dom or host.endswith("." + dom)) and (
            not path or parts.path.lstrip("/").startswith(path.rstrip("/"))
        ):
            return True
    return False


class PerplexitySearch:
    def __init__(
        self,
        api_key: str,
        max_results: int = 10,
        transport: httpx.BaseTransport | None = None,
        *,
        search_context_size: str | None = None,
        batch_size: int = BATCH_MAX,
        filter_relaxation: bool = True,
    ):
        if not api_key:
            raise ProviderError("perplexity: no API key provided (PERPLEXITY_API_KEY)")
        if not MAX_RESULTS_MIN <= max_results <= MAX_RESULTS_MAX:
            raise ValueError(f"perplexity max_results must be {MAX_RESULTS_MIN}-{MAX_RESULTS_MAX}, got {max_results}")
        if search_context_size is not None and search_context_size not in CONTEXT_SIZES:
            raise ValueError(f"search_context_size must be one of {CONTEXT_SIZES}")
        if not 1 <= batch_size <= BATCH_MAX:
            raise ValueError(f"batch_size must be 1-{BATCH_MAX}")
        self.max_results = max_results
        self.search_context_size = search_context_size
        self.batch_size = batch_size
        self.filter_relaxation = filter_relaxation
        self.requests_made = 0
        #: One record per SUCCESSFUL request: what was sent, what came back.
        self.batches: list[dict] = []
        self._http = HttpProvider(
            "perplexity",
            transport=transport,
            headers={"Authorization": f"Bearer {api_key}"},
        )

    def close(self) -> None:
        self._http.close()

    @property
    def retries_used(self) -> int:
        return self._http.retries_used

    # -- public -----------------------------------------------------------------

    def search(self, queries: list[str | PerplexitySearchSpec]) -> list[Candidate]:
        """Plain queries (or specs). A plain string gets the client defaults."""
        return self.search_specs([q if isinstance(q, PerplexitySearchSpec) else PerplexitySearchSpec(query=q)
                                  for q in queries])

    def search_specs(self, specs: list[PerplexitySearchSpec]) -> list[Candidate]:
        out: list[Candidate] = []
        for group in group_specs(specs, self.batch_size, self.max_results, self.search_context_size):
            found = self._run_group(group)
            usable = [c for c in found if c.url]
            if not usable and self.filter_relaxation:
                # A group shares byte-identical options (group_specs keys on
                # them), so `relaxable` is the whole group or empty, and the
                # group returned no URL: replacing `found` loses nothing.
                relaxable = [s for s in group if s.restrictive and not s.strict_domain]
                if relaxable:
                    # ONE relaxation per spec, never recursive: relaxed specs
                    # carry no restrictive filter, so they cannot qualify again.
                    found = self._run_group([s.relaxed() for s in relaxable], relaxed=True)
            out.extend(found)
        return out

    def max_requests(self, queries: list[str | PerplexitySearchSpec]) -> int:
        """The most HTTP requests `search(queries)` can send, before transport retries.

        Per option group: the batch itself, then one request per spec if the
        batch is rejected; the same again for the single filter relaxation.
        A campaign reservation must cover this, not the batch count alone.
        """
        specs = [q if isinstance(q, PerplexitySearchSpec) else PerplexitySearchSpec(query=q) for q in queries]
        total = 0
        for group in group_specs(specs, self.batch_size, self.max_results, self.search_context_size):
            once = 1 + (len(group) if len(group) > 1 else 0)
            relaxable = self.filter_relaxation and any(s.restrictive and not s.strict_domain for s in group)
            total += once * (2 if relaxable else 1)
        return total

    # -- internals ----------------------------------------------------------------

    def _run_group(self, group: list[PerplexitySearchSpec], relaxed: bool = False) -> list[Candidate]:
        try:
            return self._request(group, relaxed)
        except ProviderError:
            if len(group) == 1:
                raise
            out: list[Candidate] = []
            for spec in group:
                out.extend(self._request([spec], relaxed))
            return out

    def _request(self, group: list[PerplexitySearchSpec], relaxed: bool) -> list[Candidate]:
        per_query = group[0].max_results or self.max_results
        options = group[0].request_options(self.search_context_size)
        queries = [s.query for s in group]
        payload: dict = {
            "query": queries[0] if len(queries) == 1 else queries,
            # The API caps the whole request, so a batch asks for enough.
            "max_results": min(MAX_RESULTS_MAX, per_query * len(queries)),
            **options,
        }
        resp = self._http.request("POST", SEARCH_URL, json=payload)
        self.requests_made += 1
        data = resp.json()
        batch_id = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:12]
        record = {
            "batch_id": batch_id,
            "queries": queries,
            "intents": sorted({s.intent for s in group}),
            "request": {k: v for k, v in payload.items() if k != "query"},
            "per_query_max_results": per_query,
            "filter_relaxed": relaxed,
            "strict_domain": any(s.strict_domain for s in group),
            "response_id": data.get("id"),
            "policies": [s.policy for s in group],
        }
        candidates, shape = self._parse(data, group, batch_id, record, relaxed)
        record["response_shape"] = shape
        record["results_returned"] = len(candidates)
        self.batches.append(record)
        return candidates

    def _parse(self, data: dict, group, batch_id: str, record: dict, relaxed: bool):
        results = data.get("results", []) or []
        queries = [s.query for s in group]
        by_query = {s.query: s for s in group}
        if results and isinstance(results[0], dict) and isinstance(results[0].get("results"), list):
            # Grouped shape: trust a group's query ONLY when the group names it
            # and it is one of ours; otherwise the group is batch-level.
            out: list[Candidate] = []
            for grp in results:
                label = grp.get("query")
                spec = by_query.get(label) if isinstance(label, str) else None
                out.extend(self._items(grp.get("results", []), spec, group, batch_id, record, relaxed,
                                       "grouped_labelled" if spec else "grouped_unlabelled"))
            return out, "grouped"
        if len(queries) == 1:
            return self._items(results, group[0], group, batch_id, record, relaxed, "exact_query"), "flat_single"
        return self._items(results, None, group, batch_id, record, relaxed, "batch_flat"), "flat_multi"

    @staticmethod
    def _items(items, spec, group, batch_id, record, relaxed, provenance) -> list[Candidate]:
        allow = sorted({d for s in group for d in s.allowlist})
        out: list[Candidate] = []
        for rank, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                continue
            extra = {
                "search_provenance": provenance,
                "search_batch_id": batch_id,
                "search_batch_queries": [s.query for s in group],
                "search_request_options": record["request"],
                "perplexity_response_id": record["response_id"],
                "rank_in_response": rank,
                "search_intents": record["intents"],
                # Provider metadata, NOT the work's publication metadata.
                "provider_date": item.get("date"),
                "provider_last_updated": item.get("last_updated"),
                "filter_relaxed": relaxed,
            }
            if allow:
                extra["search_domain_allowlist"] = allow
                # Where the URL actually is. A filter asked for a domain; only
                # the registry and admission decide official provenance.
                extra["official_domain_match"] = host_matches(item.get("url"), allow)
            elif relaxed:
                extra["official_domain_match"] = False
            if any(s.strict_domain for s in group):
                extra["strict_domain_objective"] = True
            out.append(
                Candidate(
                    provider="perplexity",
                    # Exact query only when the provider's response establishes
                    # it; a flat multi-query result names its batch instead.
                    query=spec.query if spec is not None else f"perplexity-batch:{batch_id}",
                    rank=rank,
                    title=item.get("title") or "",
                    url=item.get("url"),
                    snippet=item.get("snippet"),
                    published=item.get("date"),
                    extra=extra,
                )
            )
        return out
