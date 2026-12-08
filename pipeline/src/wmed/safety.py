"""Fail-closed engineering safety boundary (cycle 013; motivated by F-059).

`WMED_ENGINEERING_OFFLINE=1` marks a process as part of an engineering session
(a long-running Claude Code / Ralph loop). In that mode the code may edit
source, tests, docs and isolated fixtures and may run deterministic local
validation, but it must not make a real external service call, spend money,
mutate live operational state under `WMED_PROTECTED_ROOT`, launch production
workflows, publish, accept, deploy or push. Every guard here is a *code*
check: nothing depends on an instruction being remembered.

Three filesystem classes (the vocabulary the rest of the module uses):

* the **protected operational root** (`WMED_PROTECTED_ROOT`, normally the
  live data root `/root/wilderness-med-os`): readable, never written to in
  engineering mode;
* the **behaviour/source worktree** (`WMED_BEHAVIOR_ROOT`, the checkout being
  edited): writable as a source tree by the editor and git, but never used
  by runtime or test machinery as a disposable runtime root (F-059);
* **isolated temporary roots** (pytest `tmp_path`, `/tmp/...`, explicit
  scratch directories): the only places tests and dry runs may write.

Layers (each sufficient alone for its class of action):

1. this policy module (one place that reads the environment);
2. `HttpProvider.request` refuses a real transport before dispatch;
3. process-wide guards (`arm_process_guards`) on `httpx.HTTPTransport`,
   `urllib.request.urlopen`, non-loopback `socket.connect`, and the
   low-level file mutation primitives (`open`, `os.open`, `os.replace`, ...)
   for paths under a guarded root;
4. `check_cli_invocation` refuses high-risk commands in the CLI callback,
   before any command body runs;
5. `child_environment` propagates the mode into subprocesses;
6. `scripts/claude-ralph-safe.sh` strips credentials and disables git push
   for the child session (the pieces Python cannot enforce on itself).

`WMED_ENGINEERING_OFFLINE=0` (or unset) merely removes this one barrier. It
authorises nothing: campaign authorization, the decision register, the
acceptance and publication rules and human approvals govern as before. And
`=1` is a fail-closed engineering mechanism against *accidental* autonomous
actions, not a security boundary against a hostile shell user.
"""

from __future__ import annotations

import builtins
import io
import os
import socket
import sys
import threading
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

ENV_OFFLINE = "WMED_ENGINEERING_OFFLINE"
ENV_PROTECTED_ROOT = "WMED_PROTECTED_ROOT"
ENV_BEHAVIOR_ROOT = "WMED_BEHAVIOR_ROOT"
ENV_DATA_ROOT = "WMED_ROOT"
#: Set by the test session (conftest): `os.pathsep`-separated real checkouts
#: that pytest machinery must never write into, whatever the other variables
#: say. Also switches on the network refusal for the test process.
ENV_TEST_PROTECTED_ROOTS = "WMED_TEST_PROTECTED_ROOTS"

TRUE_VALUES = frozenset({"1", "true", "yes", "on"})
FALSE_VALUES = frozenset({"", "0", "false", "no", "off"})

TAG = "REFUSED [engineering_offline]"

#: Service credentials that must be absent from an engineering session. The
#: names come from config/system.yaml's env file, .env.example, the provider
#: adapters, scripts/backup.sh and the Jev client; audited 2026-09-19.
CREDENTIAL_VARS: tuple[str, ...] = (
    "OPENAI_API_KEY",
    "OPENAIAPIKEY",
    "PERPLEXITY_API_KEY",
    "OLLAMA_API_KEY",
    "GEMINI_API_KEY",
    "TYPESAFE_API_KEY",
    "NCBI_API_KEY",
    "VERCEL_TOKEN",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
    "R2_ACCESS_KEY_ID",
    "R2_SECRET_ACCESS_KEY",
    "R2_ENDPOINT",
    "R2_BUCKET",
    "RCLONE_CONFIG_R2_ACCESS_KEY_ID",
    "RCLONE_CONFIG_R2_SECRET_ACCESS_KEY",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_SESSION_TOKEN",
    "FRED_API_KEY",
)
#: Removed from the child too, so an autonomous session cannot drive GitHub
#: through the API; SSH keys and persistent git config are left alone.
GIT_TOKEN_VARS: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN")

#: Variables a child process must inherit so it cannot leave the mode.
#: The assignment owner label (wmed.ownership) travels with them: a background
#: job runs under the session that launched it.
ENV_ASSIGNMENT_OWNER = "WMED_ASSIGNMENT_OWNER"
PROPAGATED_VARS: tuple[str, ...] = (ENV_OFFLINE, ENV_PROTECTED_ROOT, ENV_BEHAVIOR_ROOT, ENV_DATA_ROOT, ENV_ASSIGNMENT_OWNER)

#: Path components under a guarded root that are never operational state.
EXEMPT_PARTS = frozenset({"__pycache__", ".pytest_cache", ".venv", ".mypy_cache", ".ruff_cache"})

#: Session-scoped git configuration the launcher installs (see
#: scripts/claude-ralph-safe.sh); the preflight recognises it by these values.
GIT_PUSH_URL_SENTINEL = "/dev/null/wmed-push-disabled-by-ralph-launcher"
GIT_HOOKS_DIRNAME = "scripts/ralph-git-hooks"


class SafetyConfigError(RuntimeError):
    """The safety environment is malformed. Nothing proceeds on a guess."""


class EngineeringOfflineViolation(RuntimeError):
    """An action the engineering-offline policy refuses. Deliberately NOT an
    OSError: an `except OSError: continue` must not swallow a refusal."""

    def __init__(self, kind: str, detail: str):
        self.kind = kind
        self.detail = detail
        super().__init__(f"{TAG}: {detail}")


# --- environment semantics -------------------------------------------------


def parse_flag(raw: str | None, *, name: str = ENV_OFFLINE) -> bool:
    """1/true/yes/on -> True; unset/empty/0/false/no/off -> False; anything
    else is a configuration error (never a silent default)."""
    if raw is None:
        return False
    value = raw.strip().lower()
    if value in TRUE_VALUES:
        return True
    if value in FALSE_VALUES:
        return False
    raise SafetyConfigError(
        f"{name}={raw!r} is not a recognised value (use 1/true/yes/on or 0/false/no/off)"
    )


def engineering_offline(environ: Mapping[str, str] | None = None) -> bool:
    env = os.environ if environ is None else environ
    return parse_flag(env.get(ENV_OFFLINE))


def _root_from(env: Mapping[str, str], name: str) -> Path | None:
    raw = env.get(name)
    if not raw or not raw.strip():
        return None
    return Path(raw.strip()).expanduser().resolve()


def protected_root(environ: Mapping[str, str] | None = None) -> Path | None:
    """`WMED_PROTECTED_ROOT`, resolved; None when unset."""
    return _root_from(os.environ if environ is None else environ, ENV_PROTECTED_ROOT)


def behavior_root(environ: Mapping[str, str] | None = None) -> Path | None:
    return _root_from(os.environ if environ is None else environ, ENV_BEHAVIOR_ROOT)


def data_root(environ: Mapping[str, str] | None = None) -> Path | None:
    return _root_from(os.environ if environ is None else environ, ENV_DATA_ROOT)


def test_protected_roots(environ: Mapping[str, str] | None = None) -> list[Path]:
    env = os.environ if environ is None else environ
    raw = env.get(ENV_TEST_PROTECTED_ROOTS, "")
    return [Path(p).expanduser().resolve() for p in raw.split(os.pathsep) if p.strip()]


def test_isolation_active(environ: Mapping[str, str] | None = None) -> bool:
    return bool(test_protected_roots(environ))


def child_environment(base: Mapping[str, str] | None = None) -> dict[str, str]:
    """The safety variables a child process must inherit (only those set)."""
    env = os.environ if base is None else base
    return {k: env[k] for k in PROPAGATED_VARS if env.get(k)}


# --- requirement checks ----------------------------------------------------


def require_external_call_allowed(service: str, *, host: str | None = None, url: str | None = None) -> None:
    """The local-review edition refuses real provider requests in every mode."""
    where = host or (urlsplit(url).hostname if url else None)
    suffix = f" ({where})" if where else ""
    raise EngineeringOfflineViolation("external_call", f"external request to {service}{suffix} is disabled")


def require_high_risk_action_allowed(action: str, detail: str = "") -> None:
    if not engineering_offline():
        return
    raise EngineeringOfflineViolation("high_risk_action", f"{action} is disabled" + (f": {detail}" if detail else ""))


def require_production_execution_allowed(command: str) -> None:
    if not engineering_offline():
        return
    raise EngineeringOfflineViolation("production_execution", f"`wmed {command}` is disabled in an engineering session")


def guarded_roots(environ: Mapping[str, str] | None = None) -> list[tuple[Path, str]]:
    """The roots nothing may write under right now, with a label each."""
    env = os.environ if environ is None else environ
    roots: list[tuple[Path, str]] = []
    if engineering_offline(env):
        pr = protected_root(env)
        if pr is not None:
            roots.append((pr, "protected operational root"))
    for r in test_protected_roots(env):
        roots.append((r, "real checkout under pytest"))
    return roots


def _under(path: str, root: str) -> bool:
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def classify_path(path: str | os.PathLike[str] | bytes, *, dir_fd: int | None = None) -> tuple[Path, str] | None:
    """Which guarded root (if any) contains `path`. Symlink-resolved; paths
    whose components include a build/cache directory are exempt."""
    roots = guarded_roots()
    if not roots:
        return None
    if isinstance(path, bytes):
        path = os.fsdecode(path)
    p = os.fspath(path)
    if dir_fd is not None and not os.path.isabs(p):
        try:
            p = os.path.join(os.readlink(f"/proc/self/fd/{dir_fd}"), p)
        except OSError:
            return None
    candidates = {os.path.abspath(p)}
    try:
        candidates.add(os.path.realpath(p))
    except OSError:
        pass
    for cand in candidates:
        if EXEMPT_PARTS.intersection(cand.split(os.sep)):
            continue
        for root, label in roots:
            if _under(cand, str(root)):
                return root, label
    return None


def require_operational_write_allowed(path: str | os.PathLike[str] | bytes, *, what: str = "", dir_fd: int | None = None) -> None:
    hit = classify_path(path, dir_fd=dir_fd)
    if hit is None:
        return
    root, label = hit
    try:
        shown = os.path.relpath(os.path.abspath(os.fspath(path) if not isinstance(path, bytes) else os.fsdecode(path)), str(root))
    except ValueError:
        shown = str(path)
    kind = f"{what} " if what else ""
    raise EngineeringOfflineViolation("operational_write", f"{kind}write under the {label} {root} is disabled ({shown})")


def is_test_transport(transport: Any) -> bool:
    """A transport that provably never leaves the process: httpx's own
    in-process transports, or one that declares `wmed_test_transport = True`.
    Anything else — including None (httpx's default) — is real."""
    if transport is None:
        return False
    try:
        import httpx
    except ImportError:  # pragma: no cover
        return False
    if isinstance(transport, httpx.MockTransport | httpx.WSGITransport | httpx.ASGITransport):
        return True
    return getattr(transport, "wmed_test_transport", False) is True


def is_real_transport(transport: Any) -> bool:
    return not is_test_transport(transport)


# --- process-wide guards ---------------------------------------------------

_LOCK = threading.Lock()
_ORIGINALS: dict[str, Any] = {}
_WRITE_MODES = frozenset("wax+")
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
_LOOPBACK = frozenset({"127.0.0.1", "::1", "localhost", "0.0.0.0", "::"})


def _network_refused(environ: Mapping[str, str] | None = None) -> bool:
    return engineering_offline(environ) or test_isolation_active(environ)


def _guard_open(original):
    def open_guard(file, mode="r", *args, **kwargs):
        if isinstance(mode, str) and _WRITE_MODES.intersection(mode) and not isinstance(file, int):
            require_operational_write_allowed(file, what="file")
        return original(file, mode, *args, **kwargs)
    open_guard.__wrapped__ = original  # type: ignore[attr-defined]
    return open_guard


def _guard_os_open(original):
    def os_open_guard(path, flags, mode=0o777, *, dir_fd=None):
        if flags & _WRITE_FLAGS:
            require_operational_write_allowed(path, what="file", dir_fd=dir_fd)
        return original(path, flags, mode, dir_fd=dir_fd)
    os_open_guard.__wrapped__ = original  # type: ignore[attr-defined]
    return os_open_guard


def _guard_path_op(original, what: str, *, positions: tuple[int, ...] = (0,), skip_existing: bool = False):
    def guard(*args, **kwargs):
        for i in positions:
            if i >= len(args):
                continue
            target = args[i]
            if skip_existing and os.path.lexists(target):
                continue  # os.mkdir on an existing dir raises FileExistsError itself
            fd = kwargs.get("dst_dir_fd") if i == 1 else (kwargs.get("dir_fd") or kwargs.get("src_dir_fd"))
            require_operational_write_allowed(target, what=what, dir_fd=fd)
        return original(*args, **kwargs)
    guard.__wrapped__ = original  # type: ignore[attr-defined]
    return guard


def _guard_httpx_handle(original, kind: str):
    def handle_guard(self, request, *args, **kwargs):
        if _network_refused():
            raise EngineeringOfflineViolation("external_call", f"{kind} request to {request.url.host} is disabled")
        return original(self, request, *args, **kwargs)
    handle_guard.__wrapped__ = original  # type: ignore[attr-defined]
    return handle_guard


def _guard_urlopen(original):
    def urlopen_guard(url, *args, **kwargs):
        if _network_refused():
            target = url if isinstance(url, str) else getattr(url, "full_url", "")
            raise EngineeringOfflineViolation("external_call", f"urllib request to {urlsplit(str(target)).hostname} is disabled")
        return original(url, *args, **kwargs)
    urlopen_guard.__wrapped__ = original  # type: ignore[attr-defined]
    return urlopen_guard


def _is_loopback_address(sock: socket.socket, address: Any) -> bool:
    if sock.family not in (socket.AF_INET, socket.AF_INET6):
        return True  # AF_UNIX and friends never leave the machine
    host = address[0] if isinstance(address, tuple) and address else address
    return str(host) in _LOOPBACK or str(host).startswith("127.")


def _guard_connect(original, name: str):
    def connect_guard(self, address, *args, **kwargs):
        if _network_refused() and not _is_loopback_address(self, address):
            host = address[0] if isinstance(address, tuple) and address else address
            raise EngineeringOfflineViolation("external_call", f"socket {name} to {host} is disabled")
        return original(self, address, *args, **kwargs)
    connect_guard.__wrapped__ = original  # type: ignore[attr-defined]
    return connect_guard


def arm_process_guards() -> None:
    """Install the process-wide guards once. Pass-through unless a guarded
    root or the offline/test mode is active at call time, so arming is
    cheap and policy is always read from the live environment."""
    with _LOCK:
        if _ORIGINALS:
            return
        _ORIGINALS["builtins.open"] = builtins.open
        guarded_open = _guard_open(builtins.open)
        builtins.open = guarded_open  # type: ignore[assignment]
        io.open = guarded_open  # type: ignore[assignment]
        _ORIGINALS["os.open"] = os.open
        os.open = _guard_os_open(os.open)  # type: ignore[assignment]
        for name, what, positions, skip in (
            ("replace", "replace", (0, 1), False), ("rename", "rename", (0, 1), False), ("renames", "rename", (0, 1), False),
            ("remove", "delete", (0,), False), ("unlink", "delete", (0,), False), ("rmdir", "delete", (0,), False),
            ("removedirs", "delete", (0,), False), ("mkdir", "mkdir", (0,), True), ("makedirs", "mkdir", (0,), True),
            ("link", "link", (1,), False), ("symlink", "symlink", (1,), False), ("truncate", "truncate", (0,), False),
            ("utime", "utime", (0,), False),
        ):
            fn = getattr(os, name, None)
            if fn is None:  # pragma: no cover
                continue
            _ORIGINALS[f"os.{name}"] = fn
            setattr(os, name, _guard_path_op(fn, what, positions=positions, skip_existing=skip))
        import urllib.request

        _ORIGINALS["urllib.request.urlopen"] = urllib.request.urlopen
        urllib.request.urlopen = _guard_urlopen(urllib.request.urlopen)
        _ORIGINALS["socket.connect"] = socket.socket.connect
        socket.socket.connect = _guard_connect(socket.socket.connect, "connect")  # type: ignore[method-assign]
        _ORIGINALS["socket.connect_ex"] = socket.socket.connect_ex
        socket.socket.connect_ex = _guard_connect(socket.socket.connect_ex, "connect_ex")  # type: ignore[method-assign]
        try:
            import httpx
        except ImportError:  # pragma: no cover
            return
        _ORIGINALS["httpx.HTTPTransport.handle_request"] = httpx.HTTPTransport.handle_request
        httpx.HTTPTransport.handle_request = _guard_httpx_handle(httpx.HTTPTransport.handle_request, "httpx")  # type: ignore[method-assign]
        _ORIGINALS["httpx.AsyncHTTPTransport.handle_async_request"] = httpx.AsyncHTTPTransport.handle_async_request
        httpx.AsyncHTTPTransport.handle_async_request = _guard_httpx_handle(  # type: ignore[method-assign]
            httpx.AsyncHTTPTransport.handle_async_request, "httpx"
        )


def guards_armed() -> bool:
    return bool(_ORIGINALS) and getattr(builtins.open, "__wrapped__", None) is _ORIGINALS.get("builtins.open")


def original(name: str):
    """The unguarded primitive (for the guards' own tests)."""
    return _ORIGINALS[name]


# --- CLI policy ------------------------------------------------------------

#: Refused outright in engineering mode: live calls, spend, or mutation of
#: live operational state. (`jobs` stays usable for listing; its cancel and
#: recover paths refuse inside wmed.jobs.)
HIGH_RISK_COMMANDS: frozenset[str] = frozenset({
    "retrieve", "retrieve-source", "find-evidence", "browser-login", "draft", "verify", "revise", "requeue", "mark-stale",
    "queue-revision", "check-reviews", "ingest", "ingest-chapter", "table-reading", "follow-references", "amend-packet", "normalize-packet", "route-findings",
    "edit-candidate", "remove-legacy-field", "findings-record-evaluation", "findings-confirm-correction", "run-next",
    "accept", "criteria-eval-execute", "criteria-plan-execute", "campaign-recover",
    "campaign-reconcile", "repair", "health", "annotate", "evidence-recover",
    # 2026-10-02: may send paid model-advisory requests when config/jev.yaml enables the role.
    "packet-advisory", "observation-worker",
})
#: Allowed only with `--dry-run` on the command line (the dry run makes no
#: call and no live-state change; the executing form is refused).
DRY_RUN_ONLY_COMMANDS: frozenset[str] = frozenset({
    "llm-smoke", "discover", "research", "research-recover", "gaps", "gap-search", "close-gaps", "investigate",
    "promote-replacement", "promote-candidate", "publish", "adopt-draft", "surveil", "run-bg", "summarize",
    "polish", "verify-editorial",
    # #122: finishes an interrupted canonical verification at $0 (canonical record, ledger, topic state).
    "verify-settle",
})
#: Refused when `--execute` is on the command line; the default form is a
#: plan/dry run.
EXECUTE_FLAG_COMMANDS: frozenset[str] = frozenset({"verify-repro", "verify-repro-frozen"})
#: Read-only or $0 offline tools; still subject to every lower-level guard.
OFFLINE_SAFE_COMMANDS: frozenset[str] = frozenset({
    "version", "list", "show", "next", "status", "validate", "audit-cache", "browser-sessions", "audit-retrieval",
    "audit-duplicates",
    "coverage", "evidence", "map-evidence", "audit-numerics", "table-extract", "section-extract",
    "audit-pdf-quality", "numeric-inventory", "audit-year-units", "audit-numeric-strict", "audit-extraction", "audit-atomicity",
    "request-context", "corpus-plan", "findings", "check-packet", "audit-coverage", "audit-recommendation-scope",
    "audit-label-enumeration", "costs", "trial", "budget", "plan-topic", "plan-topics", "plan-coverage",
    "verify-preflight", "jobs", "export",
    # Release candidate 2026-10-12: $0 deterministic review package (writes only under the --out directory).
    "review-package",
    "verification-units", "verify-criteria-replay", "criteria-check", "criteria-baseline", "criteria-propose",
    "criteria-eval-manifest", "criteria-eval-plan", "criteria-plan",
    "pipeline-status", "campaign-status", "criteria-plan-replay", "repair-plan", "repair-status",
    "safety-status", "safety-sentinel", "topics", "schemas", "assignment", "evidence-reclassify",
    "run-authorization-freeze", "run-authorization-check",   # $0: read the ledger, write one file under the CODE root
    # $0, no network: the private whole-book reference (writes only under the
    # private root the operator names, outside the repository).
    "book-prepare", "book-search", "book-page", "book-chapter-pdf",
    # Deterministic objective map from held sources; writes one file under runs/evidence-maps. Its optional Jev
    # shadow (config/jev.yaml, off by default) still meets the network guards.
    "evidence-map",
})


def cli_disposition(command: str, argv: Sequence[str]) -> str:
    """'allowed' | 'refused'; unclassified commands are refused (fail closed)."""
    if command in OFFLINE_SAFE_COMMANDS:
        return "allowed"
    if command in DRY_RUN_ONLY_COMMANDS:
        return "allowed" if "--dry-run" in argv else "refused"
    if command in EXECUTE_FLAG_COMMANDS:
        return "refused" if "--execute" in argv else "allowed"
    return "refused"


def is_mutating_invocation(command: str | None, argv: Sequence[str]) -> bool:
    """A command line that may write operational state or dispatch: the
    high-risk class, the executing form of a dry-run-only command, or the
    `--execute` form of an execute-flag command (ownership gate, 2026-09-22)."""
    if command is None:
        return False
    if command in HIGH_RISK_COMMANDS:
        return True
    if command in DRY_RUN_ONLY_COMMANDS:
        return "--dry-run" not in argv
    if command in EXECUTE_FLAG_COMMANDS:
        return "--execute" in argv
    return False


def check_cli_invocation(command: str | None, argv: Sequence[str]) -> None:
    """Called from the CLI callback before any command body runs."""
    if command is None or not engineering_offline():
        return
    if cli_disposition(command, argv) == "allowed":
        return
    why = "high-risk command"
    if command in DRY_RUN_ONLY_COMMANDS:
        why = "only its --dry-run form is allowed"
    elif command in EXECUTE_FLAG_COMMANDS:
        why = "its --execute form is disabled"
    elif command not in HIGH_RISK_COMMANDS:
        why = "unclassified command (fail closed; classify it in wmed.safety)"
    raise EngineeringOfflineViolation("cli", f"`wmed {command}` refused in an engineering session — {why}")


# --- status and preflight --------------------------------------------------


def credential_presence(environ: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    env = os.environ if environ is None else environ
    return [(name, "PRESENT" if env.get(name) else "ABSENT") for name in (*CREDENTIAL_VARS, *GIT_TOKEN_VARS)]


def git_push_suppression(environ: Mapping[str, str] | None = None) -> dict[str, bool]:
    """Recognise the launcher's session-scoped git config in the environment."""
    env = os.environ if environ is None else environ
    try:
        count = int(env.get("GIT_CONFIG_COUNT", "0") or 0)
    except ValueError:
        count = 0
    pushurl = hooks = False
    for i in range(count):
        key = env.get(f"GIT_CONFIG_KEY_{i}", "").lower()
        value = env.get(f"GIT_CONFIG_VALUE_{i}", "")
        if key == "remote.origin.pushurl" and value == GIT_PUSH_URL_SENTINEL:
            pushurl = True
        if key == "core.hookspath" and value.rstrip("/").endswith(GIT_HOOKS_DIRNAME):
            hooks = True
    return {"pushurl": pushurl, "hooks": hooks}


def status_lines(environ: Mapping[str, str] | None = None) -> list[str]:
    env = os.environ if environ is None else environ
    try:
        offline = engineering_offline(env)
        header = "YES" if offline else "NO"
    except SafetyConfigError as exc:
        offline = False
        header = f"MALFORMED ({exc})"
    refused = "REFUSED" if offline else "not restricted by this mode"
    pr, br, dr = protected_root(env), behavior_root(env), data_root(env)
    push = git_push_suppression(env)
    push_state = "ACTIVE (session config)" if push["pushurl"] and push["hooks"] else (
        "PARTIAL (session config)" if push["pushurl"] or push["hooks"] else "NOT DETECTED (launcher not used)")
    lines = [
        f"{'engineering offline:':30s}{header}",
        f"{'behavior/source root:':30s}{br or '(unset)'}",
        f"{'protected operational root:':30s}{pr or '(unset)'}",
        f"{'data root (WMED_ROOT):':30s}{dr or '(unset; discovered from cwd)'}",
        "",
        f"{'external network dispatch:':30s}{refused}",
        f"{'paid model dispatch:':30s}{refused}",
        f"{'env-file credential loading:':30s}{'DISABLED' if offline else 'enabled'}",
        f"{'protected runtime mutation:':30s}{refused if pr is not None else ('REFUSED (no protected root set!)' if offline else refused)}",
        f"{'production run-next:':30s}{refused}",
        f"{'publication:':30s}{refused}",
        f"{'deployment:':30s}{refused}",
        f"{'campaign mutation:':30s}{refused}",
        f"{'background job launch:':30s}{refused}",
        f"{'process guards armed:':30s}{'YES' if guards_armed() else 'NO'}",
        f"{'git push safety:':30s}{push_state}",
        "",
    ]
    for name, state in credential_presence(env):
        shown = state if not (offline and state == "PRESENT") else "WARNING: PRESENT"
        lines.append(f"{name + ':':30s}{shown}")
    return lines


def preflight(environ: Mapping[str, str] | None = None, *, code_root: Path | None = None) -> list[str]:
    """Problems that must be empty before a Ralph session starts. Read-only."""
    env = os.environ if environ is None else environ
    problems: list[str] = []
    try:
        offline = engineering_offline(env)
    except SafetyConfigError as exc:
        return [str(exc)]
    if not offline:
        problems.append(f"{ENV_OFFLINE} is not enabled")
    pr, br = protected_root(env), behavior_root(env)
    if pr is None:
        problems.append(f"{ENV_PROTECTED_ROOT} is not set")
    elif not pr.is_dir() or not os.access(pr, os.R_OK):
        problems.append(f"protected root {pr} is not a readable directory")
    if br is None:
        problems.append(f"{ENV_BEHAVIOR_ROOT} is not set")
    elif not br.is_dir():
        problems.append(f"behavior root {br} is not a directory")
    if pr is not None and br is not None:
        try:
            same = os.path.samefile(pr, br)
        except OSError:
            same = pr == br
        if same:
            problems.append("protected root and behavior root are the same path")
    if br is not None:
        here = (code_root or Path(__file__).resolve().parents[3])
        if not _under(str(here), str(br)):
            problems.append(f"the running wmed code ({here}) is not inside the behavior root {br}")
    dr = data_root(env)
    if dr is not None and br is not None and _under(str(dr), str(br)):
        problems.append(f"{ENV_DATA_ROOT}={dr} would use the source worktree as the runtime root (F-059)")
    if not guards_armed():
        problems.append("process guards are not armed")
    push = git_push_suppression(env)
    if not (push["pushurl"] and push["hooks"]):
        problems.append("git push suppression is not active in this environment (use scripts/claude-ralph-safe.sh)")
    for name, state in credential_presence(env):
        if state == "PRESENT":
            problems.append(f"credential {name} is present in the environment")
    if offline and pr is not None:
        # Functional self-test: a would-be real request must refuse before its transport.
        try:
            import httpx

            from wmed.providers.base import HttpProvider

            class _Spy(httpx.BaseTransport):
                calls = 0

                def handle_request(self, request):  # pragma: no cover - must never run
                    _Spy.calls += 1
                    return httpx.Response(200)

            provider = HttpProvider("preflight-selftest", transport=_Spy(), max_retries=0)
            try:
                provider.request("GET", "https://example.invalid/")
                problems.append("external dispatch self-test: a real request was NOT refused")
            except EngineeringOfflineViolation:
                if _Spy.calls:
                    problems.append("external dispatch self-test: the transport was reached")
            finally:
                provider.close()
        except ImportError:  # pragma: no cover
            problems.append("httpx is not importable; the provider self-test could not run")
        try:
            require_operational_write_allowed(pr / "state" / "topics-state.yaml", what="self-test")
            problems.append("protected write self-test: a write under the protected root was NOT refused")
        except EngineeringOfflineViolation:
            pass
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    """`python -m wmed.safety [--preflight|--status|--credential-vars]`."""
    args = list(sys.argv[1:] if argv is None else argv)
    if "--credential-vars" in args:
        print("\n".join((*CREDENTIAL_VARS, *GIT_TOKEN_VARS)))
        return 0
    if "--preflight" in args:
        arm_process_guards()
        problems = preflight()
        for p in problems:
            print(f"PREFLIGHT FAIL: {p}")
        if not problems:
            print("PREFLIGHT OK: engineering-offline session is fail-closed")
        return 1 if problems else 0
    print("\n".join(status_lines()))
    return 0


if __name__ == "__main__":  # pragma: no cover
    # `python -m wmed.safety` loads this file as __main__; the guards and the
    # exception classes must be the ones the package imports, so delegate.
    from wmed.safety import main as _package_main

    sys.exit(_package_main())
