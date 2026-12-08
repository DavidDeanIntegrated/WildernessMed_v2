"""Pre-send accounting and ceiling for external retrieval requests.

A campaign declares its network allowance in the environment, and every
process of the campaign (the CLI, a script calling a workflow directly, a
resumed run, a subprocess) shares it through one JSON-lines log:

``WMED_EXTERNAL_REQUEST_LOG``
    the shared log (one line per request attempt, written BEFORE sending)
``WMED_EXTERNAL_REQUEST_CAP``
    the campaign's ceiling (an integer; 0 = nothing may be sent)
``WMED_NETWORK_RESTRICTED=1``
    declares the campaign restricted: a missing or invalid log/cap then
    refuses every metered request instead of letting it through unmetered
``WMED_NETWORK_CAMPAIGN``
    optional campaign name, bound into the log's header with the cap
``WMED_EXTERNAL_REQUEST_EXEMPT_HOSTS``
    routes that are not retrieval (see below)

Enforcement sits at the transports requests actually leave through:
httpx's synchronous AND asynchronous transports (one count per redirect hop
and per retry, because each passes through the transport) and
``urllib.request.urlopen``. :func:`ensure_installed` patches them once and is
called from every place that builds a network client
(``HttpProvider.__init__``, the browser driver, the CLI callback), so a caller
that skips the CLI is still metered. The patched transports read the
allowance from the environment on EVERY request: a later campaign in the same
process never inherits an earlier campaign's ceiling, and a log already bound
to a different ceiling or campaign refuses rather than being reused.

Counting is conservative: a request is counted when it is AUTHORIZED to send
(``sent: true``), before it leaves; a second line records whether it then
completed or failed. An authorized request is never refunded. A refused
request (``sent: false``) never reached the transport.

Paid model calls are not retrieval: they are reserved and settled by the
campaign ledger. Only their exact routes are exempt (default: POST
``api.openai.com/v1/responses``, plus loopback). A host-only entry exempts a
whole host and is meant for loopback. Search providers (Perplexity) are
retrieval and are metered. The browser has its own meter
(``wmed.retrieval.browser_meter``); a restricted campaign refuses to launch a
browser that is not metered.
"""

from __future__ import annotations

import fcntl
import functools
import json
import os
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path

import httpx

ENV_LOG, ENV_CAP, ENV_EXEMPT = ("WMED_EXTERNAL_REQUEST_LOG", "WMED_EXTERNAL_REQUEST_CAP",
                                "WMED_EXTERNAL_REQUEST_EXEMPT_HOSTS")
ENV_RESTRICTED, ENV_CAMPAIGN = "WMED_NETWORK_RESTRICTED", "WMED_NETWORK_CAMPAIGN"
DEFAULT_EXEMPT = "POST api.openai.com/v1/responses,localhost,127.0.0.1,::1"

_MARK = "__wmed_netbudget__"

#: Requests this process handed to a real transport through a patched
#: function (metered or exempt), counted just before each leaves. The
#: dispatch gate compares it across one paid call to prove that a
#: NetworkBudgetRefused raised inside the call was refused before ANY of the
#: call's requests was sent (``transport_sends``).
_sends = 0


class NetworkBudgetRefused(httpx.TransportError):
    """Raised INSTEAD of sending: the campaign's network allowance does not
    permit this request. ``reason`` is ``ceiling_reached`` (the allowance is
    spent), ``context_invalid`` (a restricted campaign without a usable
    allowance) or ``context_conflict`` (the log belongs to other limits).

    Deliberately NOT a ProviderError: the retrieval clients' ``except
    ProviderError`` fallbacks ("no metadata", "no OA copy") must not turn a
    request that was never sent into a statement about the work."""

    def __init__(self, message: str, *, reason: str = "ceiling_reached", request=None):
        super().__init__(message, request=request)
        self.reason = reason


#: Backward-compatible name (tests and scripts written before 2026-09-27).
RequestCeilingReached = NetworkBudgetRefused


@dataclass(frozen=True)
class Allowance:
    log: Path
    cap: int
    campaign: str
    exempt: tuple[tuple[str, str, str], ...]  # (method or "", host, path prefix)


class _Invalid:
    def __init__(self, why: str, log: Path | None):
        self.why, self.log = why, log


def _truthy(v: str | None) -> bool:
    return (v or "").strip().lower() in {"1", "true", "yes", "on"}


def _parse_exempt(raw: str) -> tuple[tuple[str, str, str], ...]:
    out = []
    for item in (x.strip() for x in raw.split(",")):
        if not item:
            continue
        method, _, rest = item.partition(" ") if " " in item else ("", "", item)
        host, _, path = rest.partition("/")
        out.append((method.upper(), host.lower(), "/" + path if path else ""))
    return tuple(out)


def current():
    """The allowance the environment declares now: an :class:`Allowance`,
    an invalid declaration, or None (no campaign; nothing is metered)."""
    log, cap = os.environ.get(ENV_LOG), os.environ.get(ENV_CAP)
    restricted = _truthy(os.environ.get(ENV_RESTRICTED))
    if not log and cap is None and not restricted:
        return None
    path = Path(log) if log else None
    if not log or cap is None:
        return _Invalid(f"{ENV_LOG} and {ENV_CAP} must both be set", path)
    try:
        ceiling = int(cap)
    except ValueError:
        return _Invalid(f"{ENV_CAP}={cap!r} is not an integer", path)
    if ceiling < 0:
        return _Invalid(f"{ENV_CAP}={ceiling} is negative", path)
    return Allowance(path, ceiling, os.environ.get(ENV_CAMPAIGN, ""),
                     _parse_exempt(os.environ.get(ENV_EXEMPT, DEFAULT_EXEMPT)))


def active() -> bool:
    """A campaign allowance (valid or not) governs this process now."""
    return current() is not None


def _exempt(allow, method: str, host: str, path: str) -> bool:
    rules = allow.exempt if isinstance(allow, Allowance) else _parse_exempt(DEFAULT_EXEMPT)
    for m, h, prefix in rules:
        if h == host.lower() and (not m or m == method.upper()) and path.startswith(prefix):
            return True
    return False


def _safe_path(path: str) -> str:
    # Never log credentials carried in a path (a Telegram bot token), and
    # never log query strings (API keys, signed URLs).
    return re.sub(r"/bot[0-9]+:[A-Za-z0-9_-]+", "/bot<redacted>", path)


def _rows(fh) -> list[dict]:
    fh.seek(0)
    out = []
    for line in fh:
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except ValueError:
                out.append({"corrupt": True})
    return out


def _authorize(allow, method: str, scheme: str, host: str, path: str, transport: str) -> int:
    """Count-and-record under an exclusive lock shared by every process.
    Returns the request's number, or raises NetworkBudgetRefused."""
    if isinstance(allow, _Invalid):
        if allow.log is not None:
            _append(allow.log, {"at": _now(), "method": method, "url": f"{scheme}://{host}{_safe_path(path)}",
                                "pid": os.getpid(), "transport": transport, "sent": False, "n": None,
                                "refused": f"context_invalid: {allow.why}"})
        raise NetworkBudgetRefused(f"network allowance invalid ({allow.why}); {host} not contacted",
                                   reason="context_invalid")
    allow.log.parent.mkdir(parents=True, exist_ok=True)
    with open(allow.log, "a+") as fh:  # the lock serialises check-and-record across processes
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            rows = _rows(fh)
            header = next((r for r in rows if r.get("header")), None)
            entry = {"at": _now(), "method": method, "url": f"{scheme}://{host}{_safe_path(path)}",
                     "pid": os.getpid(), "transport": transport}
            if header is None:
                # First use binds the log to this campaign's limits. A log
                # from before headers keeps counting its earlier usage.
                fh.write(json.dumps({"header": True, "cap": allow.cap, "campaign": allow.campaign, "at": _now()}) + "\n")
            elif header.get("cap") != allow.cap or (header.get("campaign") or "") != allow.campaign:
                why = (f"log {allow.log} is bound to cap {header.get('cap')} campaign {header.get('campaign')!r}, "
                       f"not cap {allow.cap} campaign {allow.campaign!r}")
                fh.write(json.dumps({**entry, "sent": False, "n": None, "refused": f"context_conflict: {why}"}) + "\n")
                fh.flush()
                raise NetworkBudgetRefused(f"network allowance conflict ({why}); {host} not contacted",
                                           reason="context_conflict")
            if any(r.get("corrupt") for r in rows):
                fh.write(json.dumps({**entry, "sent": False, "n": None, "refused": "context_invalid: corrupt log"}) + "\n")
                fh.flush()
                raise NetworkBudgetRefused(f"network log {allow.log} is corrupt; {host} not contacted",
                                           reason="context_invalid")
            sent = sum(1 for r in rows if r.get("sent") is True)
            allowed = sent < allow.cap
            fh.write(json.dumps({**entry, "sent": allowed, "n": sent + 1 if allowed else None,
                                 "refused": None if allowed else f"ceiling {allow.cap} reached"}) + "\n")
            fh.flush()
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
    if not allowed:
        raise NetworkBudgetRefused(f"external request ceiling ({allow.cap}) reached; {host} not contacted")
    return sent + 1


def _append(log: Path, row: dict) -> None:
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            fh.write(json.dumps(row) + "\n")
            fcntl.flock(fh, fcntl.LOCK_UN)
    except OSError:
        pass


def _result(allow, n: int, *, status: int | None = None, error: str | None = None) -> None:
    if isinstance(allow, Allowance):
        _append(allow.log, {"at": _now(), "result_of": n, "pid": os.getpid(),
                            "outcome": "failed" if error else "completed",
                            **({"status": status} if status is not None else {}),
                            **({"error": error} if error else {})})


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def check_before_send(method: str, url: str, *, transport: str) -> tuple[object, int | None]:
    """The gate every metered transport calls. Returns (allowance, number)
    for a counted request, (None, None) when nothing governs it (no
    campaign, or an exempt route). Raises NetworkBudgetRefused to refuse."""
    allow = current()
    if allow is None:
        return None, None
    parts = httpx.URL(url)
    host, path = parts.host or "", parts.path or "/"
    if _exempt(allow, method, host, path):
        return None, None
    return allow, _authorize(allow, method, parts.scheme, host, path, transport)


# -- the transports ---------------------------------------------------------


_sends_lock = threading.Lock()


def _count_send() -> None:
    global _sends
    with _sends_lock:  # no lost increment between concurrent senders
        _sends += 1


def transport_sends() -> int | None:
    """How many requests this process has handed to a patched transport, or
    None when the transports are not (all) patched — then nothing can be
    proven about what was sent. Process-wide: concurrent senders only make
    the count larger, never hide a send."""
    import urllib.request

    patched = all(getattr(f, _MARK, False) for f in (
        getattr(httpx.HTTPTransport, "handle_request", None),
        getattr(httpx.AsyncHTTPTransport, "handle_async_request", None),
        urllib.request.urlopen,
    ))
    return _sends if patched else None


def _wrap_sync(original):
    @functools.wraps(original)
    def handle_request(self, request: httpx.Request):
        allow, n = check_before_send(request.method, str(request.url), transport="httpx")
        _count_send()
        if n is None:
            return original(self, request)
        try:
            resp = original(self, request)
        except Exception as exc:
            _result(allow, n, error=type(exc).__name__)
            raise
        _result(allow, n, status=resp.status_code)
        return resp

    setattr(handle_request, _MARK, True)
    return handle_request


def _wrap_async(original):
    @functools.wraps(original)
    async def handle_async_request(self, request: httpx.Request):
        allow, n = check_before_send(request.method, str(request.url), transport="httpx-async")
        _count_send()
        if n is None:
            return await original(self, request)
        try:
            resp = await original(self, request)
        except Exception as exc:
            _result(allow, n, error=type(exc).__name__)
            raise
        _result(allow, n, status=resp.status_code)
        return resp

    setattr(handle_async_request, _MARK, True)
    return handle_async_request


def _wrap_urlopen(original):
    @functools.wraps(original)
    def urlopen(url, *args, **kwargs):
        target = url if isinstance(url, str) else getattr(url, "full_url", "")
        method = "GET" if isinstance(url, str) else (url.get_method() if hasattr(url, "get_method") else "GET")
        allow, n = check_before_send(method, str(target), transport="urllib")
        _count_send()
        if n is None:
            return original(url, *args, **kwargs)
        try:
            resp = original(url, *args, **kwargs)
        except Exception as exc:
            _result(allow, n, error=type(exc).__name__)
            raise
        _result(allow, n, status=getattr(resp, "status", None))
        return resp

    setattr(urlopen, _MARK, True)
    return urlopen


_installed = False  # kept for callers that inspect it; installation is checked on the functions


def ensure_installed() -> None:
    """Patch the transports once (and again if something replaced a patched
    function, e.g. a test double). Pass-through while no campaign is declared,
    so installing is always safe; the allowance is read per request."""
    global _installed
    import urllib.request

    # (A test may stand a plain function in for the transport class itself;
    # only a real class carries the send method to wrap.)
    sync_t, async_t = httpx.HTTPTransport, httpx.AsyncHTTPTransport
    if isinstance(sync_t, type) and not getattr(sync_t.handle_request, _MARK, False):
        sync_t.handle_request = _wrap_sync(sync_t.handle_request)
    if isinstance(async_t, type) and not getattr(async_t.handle_async_request, _MARK, False):
        async_t.handle_async_request = _wrap_async(async_t.handle_async_request)
    if not getattr(urllib.request.urlopen, _MARK, False):
        urllib.request.urlopen = _wrap_urlopen(urllib.request.urlopen)
    _installed = True


def install_from_env() -> bool:
    """Install the meter; True when a campaign allowance governs this process."""
    ensure_installed()
    return active()


def require_enforceable(what: str) -> None:
    """Refuse before building a network client this meter cannot see (a
    browser without its own meter) when a campaign is restricted."""
    if _truthy(os.environ.get(ENV_RESTRICTED)) or active():
        raise NetworkBudgetRefused(f"{what} is not metered by the campaign allowance; refused before launch",
                                   reason="context_invalid")


# -- reading the log --------------------------------------------------------


def usage(log: Path) -> dict:
    """attempted (authorized to send), prevented (refused before sending),
    completed and failed (outcomes of attempted requests), and the cap."""
    if not Path(log).is_file():
        return {"cap": None, "campaign": None, "attempted": 0, "prevented": 0, "completed": 0, "failed": 0,
                "outcome_unknown": 0}
    with open(log) as fh:
        rows = _rows(fh)
    header = next((r for r in rows if r.get("header")), {})
    attempted = [r for r in rows if r.get("sent") is True]
    results = {r["result_of"]: r for r in rows if "result_of" in r}
    done = [results.get(r["n"]) for r in attempted]
    return {
        "cap": header.get("cap"), "campaign": header.get("campaign"),
        "attempted": len(attempted),
        "prevented": sum(1 for r in rows if r.get("sent") is False),
        "completed": sum(1 for d in done if d and d.get("outcome") == "completed"),
        "failed": sum(1 for d in done if d and d.get("outcome") == "failed"),
        "outcome_unknown": sum(1 for d in done if d is None),
    }


def sent_count(log: Path) -> int:
    return usage(log)["attempted"]


def exhausted() -> bool:
    """The declared allowance cannot send another request (spent, invalid or
    conflicting). False when no campaign governs this process."""
    allow = current()
    if allow is None:
        return False
    if isinstance(allow, _Invalid):
        return True
    u = usage(allow.log)
    if u["cap"] is not None and (u["cap"] != allow.cap or (u["campaign"] or "") != allow.campaign):
        return True
    return u["attempted"] >= allow.cap


def remaining() -> int | None:
    allow = current()
    if allow is None:
        return None
    if isinstance(allow, _Invalid):
        return 0
    return max(0, allow.cap - usage(allow.log)["attempted"])
