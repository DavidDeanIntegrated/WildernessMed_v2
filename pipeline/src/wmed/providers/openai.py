"""OpenAI Responses API adapter with usage capture for cost accounting.

Structured output requests pass a JSON schema (non-strict; pydantic validates
afterward and the caller may retry with error feedback). Usage numbers come
from the provider response — never inferred from character counts (spec §26).

Prompt-cache controls (GPT-5.6+, 2026-09-07). Implicit caching on GPT-5.6
places its managed breakpoint near the LATEST user message, so a request whose
single user message grows by a feedback tail loses the whole prefix (the
2026-09-07 paired writer benchmark read back 4,239 cached tokens — exactly the
``instructions`` block — while re-writing ~110k). The explicit controls let a
stage say where its stable prefix ends. They are OFF unless a caller passes a
``CacheControl``; a request without one is byte-identical to before.

Request shape (developers.openai.com/api/docs/guides/prompt-caching, read
2026-09-07):

* ``prompt_cache_key`` — string; influences routing so related requests reach
  the same cache. No hit is guaranteed.
* ``prompt_cache_options`` — ``{"mode": "implicit"|"explicit", "ttl": "30m"}``
  (``30m`` is the only TTL on GPT-5.6+ and the default).
* ``prompt_cache_breakpoint: {"mode": "explicit"}`` — on a content block inside
  an input message; marks the exact end of a reusable prefix. Top-level
  ``instructions`` cannot carry a breakpoint, which is why the ``input``
  string is split into content blocks here. Up to four writes per request.
* ``usage.input_tokens_details.cached_tokens`` / ``cache_write_tokens`` —
  reads at 0.1x and writes at 1.25x the uncached input rate (config/pricing).
* ``prompt_cache_options.comparison_response_id`` — names the earlier response
  whose cached prefix this request expects to reuse; the API then returns
  ``prompt_cache_diagnostics`` (type, reason, cache_missed_tokens,
  comparison_reusable_tokens) explaining a miss. Per the current API
  documentation (David, 2026-09-07) it lives INSIDE ``prompt_cache_options``;
  the installed openai SDK (2.32.0) predates every GPT-5.6 cache field, so
  the API response is the arbiter and the Phase 8 cache probe records it.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass

import httpx

from wmed.costing import StageUsage
from wmed.model_catalog import ModelCatalog
from wmed.providers.base import HttpProvider, ProviderError

RESPONSES_URL = "https://api.openai.com/v1/responses"

#: The breakpoint marker exactly as the API documents it.
BREAKPOINT_MARKER: dict = {"mode": "explicit"}
CACHE_TTL_DEFAULT = "30m"


@dataclass(frozen=True)
class CacheControl:
    """What a stage asks the provider's prompt cache to do for one request.

    ``breakpoint_after`` is a character offset into ``input_text``: the stable
    prefix is ``input_text[:breakpoint_after]`` and carries the explicit
    breakpoint, the remainder is the dynamic tail. The two blocks concatenate
    to the original string, so the model reads byte-identical content.
    """

    key: str | None = None
    mode: str | None = None  # "explicit" | "implicit" | None (send nothing)
    ttl: str | None = None
    breakpoint_after: int | None = None
    comparison_response_id: str | None = None


def supports_explicit_cache(provider: str, model: str, catalog: ModelCatalog | None) -> bool:
    """Whether ``CacheControl`` fields may be sent for this provider/model.

    Read from the model's ``explicit_cache`` flag in the models.yaml catalog
    (older routes reject the unknown parameters). A model the catalog does
    not describe, or no catalog at all, gets the plain request (no key, no
    options, no breakpoint) — never an error.
    """
    return catalog is not None and catalog.supports_explicit_cache(provider, model)


#: 4xx statuses on which a request that carried cache fields is resent once
#: WITHOUT them. A 4xx bills no tokens, so the resend is not a second paid
#: call; caching is an optimisation and may never fail a draft.
CACHE_FALLBACK_STATUSES = frozenset({400, 422})


def _http_status(message: str) -> int | None:
    m = re.search(r"HTTP (\d{3})", message)
    return int(m.group(1)) if m else None


def api_key_from_env() -> str:
    # OPENAIAPIKEY is the existing name in this VPS's env file.
    key = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAIAPIKEY") or ""
    if not key:
        raise ProviderError("openai: no API key (OPENAI_API_KEY / OPENAIAPIKEY)")
    return key


def cache_payload_fields(input_text: str, cache: CacheControl | None) -> dict:
    """The request fields a ``CacheControl`` adds. ``input`` stays a plain
    string unless a breakpoint is placed; then it becomes one user message of
    two ``input_text`` blocks whose texts concatenate to ``input_text``."""
    fields: dict = {"input": input_text}
    if cache is None:
        return fields
    if cache.key:
        fields["prompt_cache_key"] = cache.key
    if cache.mode or cache.comparison_response_id:
        options: dict = {}
        if cache.mode:
            options["mode"] = cache.mode
            options["ttl"] = cache.ttl or CACHE_TTL_DEFAULT
        if cache.comparison_response_id:
            options["comparison_response_id"] = cache.comparison_response_id
        fields["prompt_cache_options"] = options
    if cache.breakpoint_after is not None:
        cut = max(0, min(cache.breakpoint_after, len(input_text)))
        stable, tail = input_text[:cut], input_text[cut:]
        content = [{"type": "input_text", "text": stable, "prompt_cache_breakpoint": dict(BREAKPOINT_MARKER)}]
        if tail:
            content.append({"type": "input_text", "text": tail})
        fields["input"] = [{"role": "user", "content": content}]
    return fields


def input_text_of(payload: dict) -> str:
    """The user-visible input text of a payload, whichever shape it took."""
    inp = payload.get("input")
    if isinstance(inp, str):
        return inp
    return "".join(
        block.get("text", "")
        for message in inp or []
        for block in (message.get("content") or [])
        if isinstance(block, dict)
    )


#: Values the Responses API accepts for `reasoning.effort`.
#: Verified against the API 2026-09-15 (an invalid value returns 400 listing these).
REASONING_EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max")


class OpenAIClient:
    def __init__(
        self,
        api_key: str | None = None,
        transport: httpx.BaseTransport | None = None,
        catalog: ModelCatalog | None = None,
    ):
        #: Decides which models get the explicit prompt-cache fields.
        self.catalog = catalog
        self._http = HttpProvider(
            "openai",
            transport=transport,
            timeout_s=600.0,
            headers={"Authorization": f"Bearer {api_key or api_key_from_env()}"},
        )
        #: Id of the most recent completed response, for a retry that wants
        #: to name the request it repeats.
        self.last_response_id: str | None = None

    def close(self) -> None:
        self._http.close()

    def respond(
        self,
        model: str,
        instructions: str,
        input_text: str,
        max_output_tokens: int = 8000,
        schema_name: str | None = None,
        schema: dict | None = None,
        cache: CacheControl | None = None,
        reasoning_effort: str | None = None,
    ) -> tuple[str, StageUsage]:
        if cache is not None and not supports_explicit_cache("openai", model, self.catalog):
            cache = None  # unsupported model: the plain request, silently
        payload = self._payload(
            model, instructions, input_text, max_output_tokens, schema_name, schema, cache, reasoning_effort
        )
        dropped: str | None = None
        try:
            resp = self._http.request("POST", RESPONSES_URL, json=payload)
        except ProviderError as exc:
            status = _http_status(str(exc))
            if cache is None or status not in CACHE_FALLBACK_STATUSES:
                raise
            # The API refused the request WITH cache fields (an unknown or
            # unavailable cache parameter, a stale comparison id...). Caching
            # is an optimisation only: resend the identical content without
            # any cache field and record that it happened.
            dropped = str(exc)[:300]
            cache = None
            payload = self._payload(
                model, instructions, input_text, max_output_tokens, schema_name, schema, None, reasoning_effort
            )
            resp = self._http.request("POST", RESPONSES_URL, json=payload)
        data = resp.json()
        status = data.get("status")
        if status not in (None, "completed"):
            detail = (data.get("incomplete_details") or {}).get("reason", status)
            u = data.get("usage") or {}
            raise ProviderError(
                f"openai: response not completed ({detail}); billed usage: "
                f"{u.get('input_tokens', '?')} in / {u.get('output_tokens', '?')} out"
            )
        text = self._output_text(data)
        usage_raw = data.get("usage", {}) or {}
        details = usage_raw.get("input_tokens_details") or {}
        if isinstance(data.get("id"), str):
            self.last_response_id = data["id"]
        returned = data.get("model")
        usage = StageUsage(
            provider="openai",
            model=model,
            response_model=returned if isinstance(returned, str) and returned.strip() else None,
            input_tokens=usage_raw.get("input_tokens", 0),
            cached_input_tokens=details.get("cached_tokens", 0) or 0,
            # Written into the prompt cache on THIS call; billed at the
            # model's cache-write rate (config/pricing.yaml). Reported by the
            # GPT-5.6 routes; absent on older ones, hence 0 and never guessed.
            cache_write_input_tokens=details.get("cache_write_tokens", 0) or 0,
            output_tokens=usage_raw.get("output_tokens", 0),
            provider_usage=dict(usage_raw),
            cache_diagnostics=self._cache_diagnostics(data, details, cache, dropped),
        )
        return text, usage

    @staticmethod
    def _payload(
        model, instructions, input_text, max_output_tokens, schema_name, schema, cache, reasoning_effort=None
    ) -> dict:
        payload: dict = {
            "model": model,
            "instructions": instructions,
            **cache_payload_fields(input_text, cache),
            "max_output_tokens": max_output_tokens,
        }
        if reasoning_effort is not None:
            # Responses API: {"reasoning": {"effort": ...}}. Omitted unless a
            # caller sets it, so every existing request is byte-identical.
            if reasoning_effort not in REASONING_EFFORTS:
                raise ValueError(f"unknown reasoning effort {reasoning_effort!r}")
            payload["reasoning"] = {"effort": reasoning_effort}
        if schema is not None:
            payload["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": schema_name or "output",
                    "schema": schema,
                    "strict": False,
                }
            }
        return payload

    @staticmethod
    def _cache_diagnostics(data: dict, details: dict, cache: CacheControl | None, dropped: str | None = None) -> dict:
        """Provider-returned cache facts, verbatim, beside what was requested.
        Nothing is computed here: a field the response lacks is absent."""
        out: dict = {}
        if dropped:
            out["cache_controls_dropped"] = dropped
        if isinstance(data.get("id"), str):
            out["response_id"] = data["id"]
        for k, v in data.items():
            if k.startswith("prompt_cache") or k == "cache_diagnostics":
                out[k] = v
        if details:
            out["input_tokens_details"] = dict(details)
        if cache is not None:
            out["requested"] = {k: v for k, v in asdict(cache).items() if v is not None}
        return out

    def respond_json(self, *args, **kw) -> tuple[dict, StageUsage]:
        text, usage = self.respond(*args, **kw)
        try:
            return json.loads(text), usage
        except json.JSONDecodeError as exc:
            raise ProviderError(f"openai: model returned invalid JSON: {exc}") from exc

    @staticmethod
    def _output_text(data: dict) -> str:
        if isinstance(data.get("output_text"), str):
            return data["output_text"]
        parts: list[str] = []
        for item in data.get("output", []) or []:
            if item.get("type") != "message":
                continue
            for chunk in item.get("content", []) or []:
                if chunk.get("type") == "output_text" and chunk.get("text"):
                    parts.append(chunk["text"])
        if not parts:
            raise ProviderError("openai: no output_text in response")
        return "".join(parts)
