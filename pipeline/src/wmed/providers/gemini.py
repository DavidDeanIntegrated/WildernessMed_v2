"""Gemini Interactions API adapter — GOOGLE SEARCH DISCOVERY ONLY.

This provider answers exactly one question: *which URLs might satisfy this
retrieval objective?* It is a search adapter that happens to be driven by a
model, not a researcher. Its generated prose is discarded on purpose (§12.2):
the only things that leave this module are executed Google queries, URLs, and
usage numbers. Nothing here may become a Claim, and nothing here assigns
evidence authority — a URL found by Google enters exactly the same retrieval,
completeness, provenance and admission path as one found by Perplexity.

REST rather than the google-genai SDK: every other adapter in this package
goes through ``HttpProvider`` so timeouts, bounded retries and cost capture
behave identically and stay testable with ``httpx.MockTransport``.

Response shape, as observed LIVE on the stable ``v1`` endpoint (2026-09-04)::

    {"id": ..., "model": ..., "status": "completed",
     "steps": [{"type": "google_search_call", "arguments": {"queries": [...]}},
               {"type": "google_search_result",
                "result": [{"search_suggestions": "<style>...</style><div>..."}]},
               ...                        # several call/result pairs per interaction
               {"type": "thought"},
               {"type": "model_output",
                "content": [{"type": "text", "text": ...,
                             "annotations": [{"type": "url_citation",
                                              "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/...",
                                              "title": "nih.gov",
                                              "start_index": 83, "end_index": 138}]}]}],
     "usage": {"total_input_tokens": 153, "total_output_tokens": 175,
               "total_thought_tokens": 0, "total_tool_use_tokens": 0,
               "total_cached_tokens": 0, "total_tokens": 328,
               "grounding_tool_count": [{"type": "google_search", "count": 6,
                                         "search_query_count": 6}],
               "model_invocation_token_counts": [...]}}

Three facts from that live response shape the code below:

* ``google_search_result`` is NOT a result list. It carried only Google's
  ``search_suggestions`` display widget, and that HTML is never parsed.
* ``annotations`` are optional. The same model on the same objective has
  returned prose with markdown links and no annotations at all; that response
  discovers nothing, because prose is not a source boundary.
* The citation URLs are Google grounding redirects. Resolution stops at the
  first ``Location`` that leaves Google — the destination is the candidate,
  and whether it can be fetched is retrieval's question, not discovery's.

Google bills each executed search QUERY, not each interaction, so both are
counted separately (spec §26).
"""

from __future__ import annotations

import os
from enum import Enum
from urllib.parse import urljoin

import httpx

from wmed.costing import StageUsage, TokenAccounting
from wmed.providers.base import HttpProvider, ProviderError
from wmed.retrieval.candidates import Candidate

#: The stable surface. It is the one validated live: ``v1beta`` returned a
#: completed, searched interaction with NO structured citations for the same
#: model and objective. There is deliberately no fallback between versions —
#: one transport surface, and a response without citations is a null result,
#: not a reason to try another API.
INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1/interactions"
PROVIDER = "gemini_google"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

#: Grounding redirects Google serves. ``vertexaisearch.cloud.google.com`` under
#: ``/grounding-api-redirect/`` is the form confirmed live; the second host is
#: the one the docs name. A candidate still wearing one of these has no usable
#: provenance at all, so failing to resolve it means dropping it.
WRAPPER_HOSTS = frozenset(
    {
        "vertexaisearch.cloud.google.com",
        "grounding-api-redirect.cloud.google.com",
    }
)

#: Registrable domains Google serves from. The list above is what the API is
#: *known* to return, and a redirect host that changes without warning would
#: silently reintroduce the bug this resolution exists to prevent — so any
#: Google-owned host is followed too. The two cases then differ in what
#: failure means: a known wrapper that will not resolve is a pointer to
#: nothing and is dropped, while some other Google host that does not redirect
#: away is a genuinely Google-served file (a bucket object, say) and is kept
#: for the ordinary provenance and admission layers to judge.
GOOGLE_DOMAINS = frozenset({"google.com", "googleapis.com", "googleusercontent.com", "goo.gle"})

#: Google's own search and click-tracking pages. These are the links inside the
#: ``search_suggestions`` widget; if one ever arrives as a citation it points at
#: a results page, not a document, and is discarded without a request.
GOOGLE_WIDGET_PATHS = ("/search", "/url")

#: Same bound the fetcher uses. Wrapper resolution only ever requests Google
#: hosts, and stops the moment a hop leaves them.
MAX_WRAPPER_HOPS = 5

REDIRECT_STATUSES = frozenset({301, 302, 303, 307, 308})

#: The model is being used as a search front-end. Saying so in the instruction
#: is what keeps it from answering the clinical question instead of finding
#: the document that answers it.
DISCOVERY_INSTRUCTION = (
    "You are a source-discovery tool, not a medical advisor. Use Google Search to "
    "find web sources that satisfy the retrieval objective below. Prefer direct "
    "source pages: official organization assets, publisher article pages, "
    "PubMed/PMC records, repositories, and regulatory documents. Do not answer the "
    "underlying question, do not summarise findings, and do not state any clinical "
    "recommendation or dosage. Report only which sources you found.\n\n"
    "RETRIEVAL OBJECTIVE:\n"
)


class SearchOutcome(str, Enum):
    """What one Gemini interaction achieved, in retrieval terms only.

    Every member is a statement about SEARCH. There is deliberately no member
    meaning the science is unclear: a provider that fails to find a document
    has learned nothing about the evidence.
    """

    URLS_FOUND = "urls_found"
    NO_SEARCH_PERFORMED = "no_search_performed"
    NO_STRUCTURED_URLS = "no_structured_urls"
    SEARCH_BUDGET_EXCEEDED = "search_budget_exceeded"


class ResolutionFailure(str, Enum):
    """Why a structured citation URL did not become a candidate.

    Typed so the record never says "Google" was the source: a wrapper that did
    not resolve is a pointer to nothing, not a Google-issued document.
    """

    WRAPPER_RESOLUTION_FAILURE = "wrapper_resolution_failure"
    GOOGLE_WIDGET_URL = "google_widget_url"
    MALFORMED_URL = "malformed_url"


class GeminiSearchResult:
    """One interaction's discovery output. Not a pydantic model on purpose —
    it is a transport-level result, and only its parts are persisted."""

    def __init__(
        self,
        *,
        outcome: SearchOutcome,
        candidates: list[Candidate],
        executed_queries: list[str],
        usage: StageUsage,
        detail: str = "",
        resolution_failures: list[dict] | None = None,
        reported_query_count: int | None = None,
    ):
        self.outcome = outcome
        self.candidates = candidates
        self.executed_queries = executed_queries
        self.usage = usage
        self.detail = detail
        #: ``[{"url": raw, "reason": ResolutionFailure.value, "detail": ...}]``
        self.resolution_failures = list(resolution_failures or [])
        #: Google's own count of executed queries (``grounding_tool_count``),
        #: when the response carried one. Kept beside ``executed_queries`` so a
        #: disagreement between the two is visible rather than averaged away.
        self.reported_query_count = reported_query_count

    @property
    def search_budget_exceeded(self) -> bool:
        return self.outcome is SearchOutcome.SEARCH_BUDGET_EXCEEDED

    @property
    def query_count_inconsistent(self) -> bool:
        return (
            self.reported_query_count is not None
            and self.reported_query_count != len(self.executed_queries)
        )


def api_key_from_env() -> str:
    key = os.environ.get("GEMINI_API_KEY") or ""
    if not key:
        raise ProviderError("gemini: no API key (GEMINI_API_KEY)")
    return key


def model_from_env(default: str = DEFAULT_MODEL) -> str:
    return os.environ.get("GEMINI_SEARCH_MODEL") or default


def _host(url: str | None) -> str:
    if not url:
        return ""
    try:
        return (httpx.URL(url).host or "").lower()
    except (ValueError, TypeError, httpx.InvalidURL):
        return ""


def _under(host: str, domains) -> bool:
    return any(host == d or host.endswith("." + d) for d in domains)


def is_wrapper_url(url: str | None) -> bool:
    """A known Google grounding redirect."""
    return _under(_host(url), WRAPPER_HOSTS)


def is_google_host(url: str | None) -> bool:
    """Any Google-owned host, wrapper or not."""
    host = _host(url)
    return bool(host) and (_under(host, GOOGLE_DOMAINS) or _under(host, WRAPPER_HOSTS))


def is_google_widget_url(url: str | None) -> bool:
    """A Google search-results or click-tracking page, never a document."""
    try:
        parsed = httpx.URL(url or "")
    except (ValueError, TypeError, httpx.InvalidURL):
        return False
    host = (parsed.host or "").lower()
    if not (host == "google.com" or host.endswith(".google.com")) or is_wrapper_url(url):
        return False
    path = parsed.path or "/"
    return any(path == p or path.startswith(p + "/") for p in GOOGLE_WIDGET_PATHS)


def _absolute_http(url) -> httpx.URL | None:
    """The parsed URL if it is an absolute http(s) locator, else ``None``."""
    if not isinstance(url, str) or not url.strip():
        return None
    try:
        parsed = httpx.URL(url.strip())
    except (ValueError, TypeError, httpx.InvalidURL):
        return None
    if parsed.scheme not in ("http", "https") or not parsed.host:
        return None
    return parsed


class GeminiGoogleSearch:
    """Google web search through Gemini, bounded to one interaction per call."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        model: str | None = None,
        max_urls: int = 8,
        max_search_queries: int = 5,
        transport: httpx.BaseTransport | None = None,
        max_retries: int = 2,
        resolver: httpx.BaseTransport | None = None,
    ):
        key = api_key if api_key is not None else api_key_from_env()
        if not key:
            raise ProviderError("gemini: no API key provided (GEMINI_API_KEY)")
        self.model = model or model_from_env()
        self.max_urls = max_urls
        #: A post-response guard, not a pre-spend cap. The API decides how many
        #: queries one interaction runs and has been observed to exceed this
        #: figure; overage is detected after the response and prevents further
        #: escalation, nothing more. See ``_parse``.
        self.max_search_queries = max_search_queries
        #: Interactions issued. Distinct from ``search_queries_made``, which is
        #: what Google actually bills.
        self.requests_made = 0
        self.search_queries_made = 0
        self.executed_queries: list[str] = []
        self.outcomes: list[str] = []
        self.resolution_failures: list[dict] = []
        self._usage: list[StageUsage] = []
        self._http = HttpProvider(
            "gemini",
            transport=transport,
            timeout_s=120.0,
            max_retries=max_retries,
            headers={"x-goog-api-key": key},
        )
        # Wrapper resolution is a hop-by-hop follow of Google-owned hosts only,
        # separate from the API client so a mocked API does not have to serve
        # the destinations too. Redirects are followed MANUALLY (see
        # ``_resolve``): the first Location that leaves Google is the answer,
        # and the destination itself is never requested here.
        self._redirects = HttpProvider(
            "gemini-redirect",
            transport=resolver if resolver is not None else transport,
            timeout_s=30.0,
            max_retries=0,
            follow_redirects=False,
        )

    def close(self) -> None:
        self._http.close()
        self._redirects.close()

    @property
    def retries_used(self) -> int:
        return self._http.retries_used

    def usage(self) -> list[StageUsage]:
        return list(self._usage)

    # -- one interaction ---------------------------------------------------

    def search(self, queries: list[str]) -> list[Candidate]:
        """Provider-neutral entry point: returns candidates, never prose."""
        return self.discover(queries).candidates

    def discover(self, queries: list[str]) -> GeminiSearchResult:
        objective = "\n".join(f"- {q}" for q in queries if q.strip())
        payload = {
            "model": self.model,
            "input": DISCOVERY_INSTRUCTION + objective,
            "tools": [{"type": "google_search"}],
        }
        resp = self._http.request("POST", INTERACTIONS_URL, json=payload)
        self.requests_made += 1
        try:
            data = resp.json()
        except ValueError as exc:
            raise ProviderError(f"gemini: response was not JSON: {exc}") from exc
        if not isinstance(data, dict):
            raise ProviderError("gemini: response was not a JSON object")
        return self._parse(data, objective or (queries[0] if queries else ""))

    def _parse(self, data: dict, objective: str) -> GeminiSearchResult:
        steps = data.get("steps")
        if not isinstance(steps, list):
            raise ProviderError("gemini: response has no 'steps' array")

        # Query provenance: every google_search_call step, in order. Several
        # per interaction is normal (three were observed live).
        executed: list[str] = []
        searched = False
        for step in steps:
            if not isinstance(step, dict) or step.get("type") != "google_search_call":
                continue
            searched = True
            args = step.get("arguments")
            if isinstance(args, dict):
                for q in args.get("queries") or []:
                    if isinstance(q, str) and q.strip():
                        executed.append(q.strip())

        reported = _reported_query_count(data)
        notes: list[str] = []
        # Google's own counter and the step-derived count agreed exactly on
        # every live response. If they ever disagree, the larger figure is
        # billed for and the disagreement is recorded — never the smaller one
        # silently.
        billed_queries = len(executed)
        if reported is not None and reported != len(executed):
            billed_queries = max(reported, len(executed))
            notes.append(
                f"query-count telemetry inconsistency: {len(executed)} query(ies) in "
                f"google_search_call steps, grounding_tool_count reports {reported}; "
                f"billing {billed_queries}"
            )
        usage = self._usage_from(data, billed_queries)
        self._usage.append(usage)
        self.search_queries_made += billed_queries
        self.executed_queries.extend(executed)

        failures: list[dict] = []
        # Order matters: a model that answered from memory did no search, and
        # harvesting its citations anyway would let recalled URLs masquerade as
        # search results.
        if not searched:
            return self._done(SearchOutcome.NO_SEARCH_PERFORMED, [], executed, usage,
                              "model returned no google_search_call step",
                              failures, reported, notes)
        cands = self._candidates(steps, objective, executed, failures)
        # The threshold is read AFTER the response arrives, so it cannot stop
        # the queries — the API already ran them. What it does is bound the
        # NEXT step: the overage is recorded, the composite never escalates
        # again, and the URLs are kept. They are already paid for, and
        # discarding them would turn a cost overrun into a cost overrun plus a
        # failed retrieval without making anything safer, since they face the
        # whole retrieval, official-host and admission path either way.
        if len(executed) > self.max_search_queries:
            return self._done(
                SearchOutcome.SEARCH_BUDGET_EXCEEDED, cands, executed, usage,
                f"{len(executed)} google queries exceeded the threshold of "
                f"{self.max_search_queries}; kept {len(cands)} url(s), no second interaction",
                failures, reported, notes,
            )
        if not cands:
            return self._done(SearchOutcome.NO_STRUCTURED_URLS, [], executed, usage,
                              "no url_citation annotations in model output",
                              failures, reported, notes)
        return self._done(SearchOutcome.URLS_FOUND, cands, executed, usage, "",
                          failures, reported, notes)

    def _done(self, outcome, cands, executed, usage, detail, failures, reported, notes):
        self.outcomes.append(outcome.value)
        self.resolution_failures.extend(failures)
        if failures:
            notes.append(
                f"{len(failures)} citation url(s) not resolvable to a destination "
                f"({', '.join(sorted({f['reason'] for f in failures}))})"
            )
        detail = "; ".join(part for part in [detail, *notes] if part)
        return GeminiSearchResult(
            outcome=outcome, candidates=cands, executed_queries=executed,
            usage=usage, detail=detail, resolution_failures=failures,
            reported_query_count=reported,
        )

    def _candidates(
        self, steps: list, objective: str, executed: list[str], failures: list[dict]
    ) -> list[Candidate]:
        """URLs come only from structured ``url_citation`` annotations.

        Every ``model_output`` step and every text block inside it is read;
        nothing assumes the citations sit on the first block, or that there is
        one block, or that there are any. The annotation's character offsets
        point into the model's GENERATED text. That text is not a source
        snippet and is never carried: it would put model prose into the
        candidate record and into relevance scoring.
        """
        out: list[Candidate] = []
        seen_raw: set[str] = set()
        seen: set[str] = set()
        for step in steps:
            if not isinstance(step, dict) or step.get("type") != "model_output":
                continue
            for chunk in step.get("content") or []:
                if not isinstance(chunk, dict) or chunk.get("type", "text") != "text":
                    continue
                for ann in chunk.get("annotations") or []:
                    if not isinstance(ann, dict) or ann.get("type") != "url_citation":
                        continue
                    raw = ann.get("url")
                    # Deterministic: the same citation cited twice is resolved
                    # once, and duplicates are decided by the raw string
                    # before any request is made.
                    raw_key = raw.strip() if isinstance(raw, str) else ""
                    if raw_key in seen_raw:
                        continue
                    seen_raw.add(raw_key)
                    url = self._resolve(raw, failures)
                    if not url or url in seen:
                        continue
                    seen.add(url)
                    out.append(
                        Candidate(
                            provider=PROVIDER,
                            query=objective,
                            rank=len(out) + 1,
                            # url_citation.title is the source domain ("nih.gov"),
                            # not the work's title: a discovery hint, carried
                            # verbatim. Retrieval and identity resolution decide
                            # the canonical title, DOI, PMID and issuer.
                            title=str(ann.get("title") or ""),
                            url=url,
                            snippet=None,
                            extra={
                                "executed_queries": list(executed),
                                "annotation_title": str(ann.get("title") or ""),
                            },
                        )
                    )
                    if len(out) >= self.max_urls:
                        return out
        return out

    def _resolve(self, url, failures: list[dict]) -> str | None:
        """Turn a Google-served pointer into the destination it names.

        Discovery's job ends at "I found URL X". So for a Google host the hops
        are followed manually, Google-to-Google only, and resolution STOPS at
        the first ``Location`` that names a non-Google URL — that URL is the
        candidate, and it is never requested here. Whether it answers 200,
        403, or nothing is retrieval's question; a 403 from a publisher is not
        evidence that the document was not discovered.

        What a failed follow means depends on which host it was. A known
        wrapper is nothing but a redirect, so one that loops, runs past the
        hop bound, sends a malformed Location, or never leaves Google is a
        pointer to nothing: it is recorded as a typed resolution failure and
        dropped, never emitted with Google as its issuer. Any other Google host
        may be a real file served by Google, so it is kept as it stands and
        left to the ordinary provenance and admission layers.
        """
        parsed = _absolute_http(url)
        if parsed is None:
            if isinstance(url, str) and url.strip():
                failures.append(_failure(url, ResolutionFailure.MALFORMED_URL, "not an absolute http(s) URL"))
            return None
        url = str(parsed)
        if not is_google_host(url):
            return url
        if is_google_widget_url(url):
            failures.append(_failure(url, ResolutionFailure.GOOGLE_WIDGET_URL, "google search/click page"))
            return None
        wrapper = is_wrapper_url(url)

        def fail(detail: str) -> str | None:
            if wrapper:
                failures.append(_failure(url, ResolutionFailure.WRAPPER_RESOLUTION_FAILURE, detail))
                return None
            return url

        current = url
        visited = {current}
        for _hop in range(MAX_WRAPPER_HOPS + 1):
            try:
                resp = self._redirects.request("GET", current)
            except httpx.InvalidURL as exc:
                # httpx parses the Location header while building the next
                # request even when it is not following it, and a malformed
                # one raises InvalidURL rather than an HTTPError.
                return fail(f"redirect without a usable Location header ({exc})")
            except ProviderError as exc:
                return fail(f"{exc}")
            if resp.status_code not in REDIRECT_STATUSES:
                # Answered in place. A wrapper that never left Google is a
                # pointer to nothing; another Google host is a served file.
                return fail("never left google")
            location = resp.headers.get("location")
            nxt = _absolute_http(urljoin(current, location)) if location else None
            if nxt is None:
                return fail("redirect without a usable Location header")
            nxt_url = str(nxt)
            if not is_google_host(nxt_url):
                return nxt_url            # first external destination: stop here
            if nxt_url in visited:
                return fail("redirect loop")
            visited.add(nxt_url)
            current = nxt_url
        return fail(f"more than {MAX_WRAPPER_HOPS} google-to-google hops")

    def _usage_from(self, data: dict, query_count: int) -> StageUsage:
        u = data.get("usage") or {}
        if not isinstance(u, dict):
            u = {}
        return StageUsage(
            provider=PROVIDER,
            model=self.model,
            input_tokens=_int(u.get("total_input_tokens")),
            cached_input_tokens=_int(u.get("total_cached_tokens")),
            output_tokens=_output_tokens(u),
            # Billed per executed Google query, so THAT is the search count.
            search_requests=query_count,
            interactions=1,
            retries=self._http.retries_used,
            # Live evidence (2026-09-04): AI Studio billed 176 input tokens for
            # an interaction whose usage object said 153. The response does not
            # expose what the extra tokens were, so the token component is a
            # provider-reported lower bound — recorded as such, never "fixed"
            # with a correction constant. Search-query cost is exact.
            token_accounting=TokenAccounting.PROVIDER_REPORTED_LOWER_BOUND,
            # The raw usage object, verbatim, including the per-invocation
            # counters Google adds. Telemetry keeps the provider's facts; the
            # billable fields above are derived from them, not the reverse.
            provider_usage=dict(u),
        )


def _failure(url: str, reason: ResolutionFailure, detail: str) -> dict:
    return {"url": url, "reason": reason.value, "detail": detail}


def _reported_query_count(data: dict) -> int | None:
    """Google's own executed-query counter, if the usage object carries one."""
    u = data.get("usage")
    if not isinstance(u, dict):
        return None
    total: int | None = None
    for entry in u.get("grounding_tool_count") or []:
        if isinstance(entry, dict) and entry.get("type") == "google_search":
            n = entry.get("search_query_count")
            if isinstance(n, int) and n >= 0:
                total = (total or 0) + n
    return total


def _int(value) -> int:
    return value if isinstance(value, int) and value >= 0 else 0


def _output_tokens(u: dict) -> int:
    """Billable output, reconciled against the reported total.

    Google reports reasoning tokens separately and bills them as output. Every
    live response so far reported ``total_thought_tokens: 0`` alongside a
    ``thought`` step, which settles nothing about whether a non-zero figure is
    already inside ``total_output_tokens``. So the reported total decides: if
    it leaves more room than the output figure claims, the difference is
    thought tokens and is billed. Neither reading under-bills.
    """
    out = _int(u.get("total_output_tokens"))
    thoughts = _int(u.get("total_thought_tokens"))
    total = _int(u.get("total_tokens"))
    inp = _int(u.get("total_input_tokens"))
    tool = _int(u.get("total_tool_use_tokens"))
    if total and (total - inp - tool) > out:
        return min(total - inp - tool, out + thoughts)
    return out
