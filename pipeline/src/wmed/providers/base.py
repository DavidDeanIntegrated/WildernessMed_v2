"""Shared HTTP plumbing: timeouts, bounded retries, minimal rate limiting.

Every provider adapter goes through ``HttpProvider.request`` so network
behavior (and its failure modes) is uniform and testable via
``httpx.MockTransport``. Retries are bounded (spec §44) and never retry 4xx.
"""

from __future__ import annotations

import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import TYPE_CHECKING, Protocol

import httpx

if TYPE_CHECKING:
    from wmed.costing import StageUsage


class ProviderError(RuntimeError):
    pass


class HttpProvider:
    RETRIABLE_STATUS = frozenset({429, 500, 502, 503, 504})

    def __init__(
        self,
        name: str,
        timeout_s: float = 30.0,
        max_retries: int = 2,
        min_interval_s: float = 0.0,
        transport: httpx.BaseTransport | None = None,
        headers: dict[str, str] | None = None,
        follow_redirects: bool = True,
    ):
        self.name = name
        self.max_retries = max_retries
        self.min_interval_s = min_interval_s
        self._last_request = 0.0
        self.retries_used = 0  # cumulative, for cost/waste accounting
        # Cycle 013: a transport that is not provably in-process is real, and
        # a real request refuses in an engineering session before dispatch.
        from wmed.safety import is_test_transport

        self.transport_kind = "test" if is_test_transport(transport) else "real"
        # The campaign's network allowance is enforced at the transport for
        # every client, whoever builds it (CLI, workflow, script, resume).
        from wmed.netbudget import ensure_installed

        ensure_installed()
        self._client = httpx.Client(
            timeout=timeout_s,
            transport=transport,
            headers=headers or {},
            follow_redirects=follow_redirects,
        )

    def close(self) -> None:
        self._client.close()

    def _throttle(self) -> None:
        if self.min_interval_s <= 0:
            return
        elapsed = time.monotonic() - self._last_request
        if elapsed < self.min_interval_s:
            time.sleep(self.min_interval_s - elapsed)

    #: Longest Retry-After honoured on a 429/503. Anything longer is a
    #: statement that the server does not want us now, and the caller records
    #: RATE_LIMITED rather than sleeping the pipeline.
    MAX_RETRY_AFTER_S = 30.0

    def request(self, method: str, url: str, *, raise_for_status: bool = True, **kw) -> httpx.Response:
        """``raise_for_status=False`` hands a 4xx/5xx response back to the
        caller instead of raising, so a retrieval layer can CLASSIFY it (a
        Cloudflare challenge is not a parse failure). Retries stay bounded
        either way, and a 4xx other than 429 is never retried."""
        if self.transport_kind == "real":
            from wmed.safety import require_external_call_allowed

            require_external_call_allowed(self.name, url=url)  # before throttle, retry bookkeeping, dispatch
        from wmed.netbudget import NetworkBudgetRefused

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            self._throttle()
            self._last_request = time.monotonic()
            try:
                resp = self._client.request(method, url, **kw)
            except NetworkBudgetRefused:
                # Not sent, and retrying cannot send it: the refusal travels
                # up as itself, never as "request failed" or "no results".
                raise
            except httpx.HTTPError as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    self.retries_used += 1
                    time.sleep(min(2**attempt, 8))
                continue
            if resp.status_code in self.RETRIABLE_STATUS and attempt < self.max_retries:
                # A managed challenge is a handoff, even when served as 503.
                challenge = resp.headers.get("cf-mitigated") == "challenge"
                if not raise_for_status:
                    from wmed.retrieval.challenge import FetchKind, classify_response
                    challenge = classify_response(requested_url=url, final_url=str(resp.url),
                        status_code=resp.status_code, headers=resp.headers, body=resp.content).kind is FetchKind.CHALLENGE_BLOCKED
                delay = self._backoff(resp, attempt)
                if not challenge and delay <= self.MAX_RETRY_AFTER_S:
                    self.retries_used += 1
                    time.sleep(delay)
                    continue
            if resp.status_code >= 400 and not raise_for_status:
                return resp
            if resp.status_code >= 400:
                # The body names the offending field on a 4xx (an unknown
                # request parameter, say); keep a short excerpt so a caller
                # can decide whether the request is worth resending changed.
                raise ProviderError(f"{self.name}: HTTP {resp.status_code} for {url}: {resp.text[:400]}")
            return resp
        raise ProviderError(f"{self.name}: request failed after retries: {last_exc}")

    def _backoff(self, resp: httpx.Response, attempt: int) -> float:
        """Exponential backoff, or the server's own Retry-After when it gives
        one and it is short enough to honour in-process."""
        raw = resp.headers.get("retry-after")
        if raw:
            try:
                wanted = float(raw.strip())
                return max(0, wanted)
            except ValueError:
                try:
                    when = parsedate_to_datetime(raw)
                    return max(0, (when - datetime.now(UTC)).total_seconds())
                except (TypeError, ValueError, OverflowError):
                    pass
        return float(min(2**attempt, 8))


class LlmClient(Protocol):
    """What every pipeline stage expects from a chat-model adapter.

    ``OpenAIClient`` and ``OllamaClient`` both satisfy this; stages must be
    written against it, never against a concrete provider class. Instances
    are built by ``wmed.providers.factory``.
    """

    def respond(
        self,
        model: str,
        instructions: str,
        input_text: str,
        max_output_tokens: int = 8000,
        schema_name: str | None = None,
        schema: dict | None = None,
        cache: object | None = None,
    ) -> tuple[str, StageUsage]: ...

    def respond_json(
        self,
        model: str,
        instructions: str,
        input_text: str,
        max_output_tokens: int = 8000,
        schema_name: str | None = None,
        schema: dict | None = None,
        cache: object | None = None,
    ) -> tuple[dict, StageUsage]: ...

    def close(self) -> None: ...
