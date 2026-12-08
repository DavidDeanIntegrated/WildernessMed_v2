"""Minimal git helpers for publication (spec §41).

Publication commits are scoped to explicit pathspecs so an unrelated dirty
working tree is never swept into a publication commit. No secrets are ever
part of these paths. All commands run inside the repo root.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


def _run(root: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, timeout=60, check=False
    )
    if proc.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {proc.stderr.strip()[:400]}")
    return proc.stdout.strip()


def is_repo(root: Path) -> bool:
    try:
        return _run(root, "rev-parse", "--is-inside-work-tree") == "true"
    except (GitError, FileNotFoundError):
        return False


def current_commit(root: Path) -> str | None:
    try:
        return _run(root, "rev-parse", "HEAD")
    except GitError:
        return None  # e.g. fresh repo with no commits yet


def commit_paths(root: Path, message: str, paths: list[Path]) -> str:
    """Stage and commit exactly these paths; returns the new commit hash."""
    from wmed.safety import require_high_risk_action_allowed

    require_high_risk_action_allowed("publication commit", f"in {root}")
    rel = [str(p.relative_to(root)) for p in paths]
    _run(root, "add", "--", *rel)
    _run(root, "commit", "-m", message, "--", *rel)
    return _run(root, "rev-parse", "HEAD")


def push(root: Path, timeout: int = 120) -> None:
    """Push the current branch (a push is what triggers the Vercel deploy)."""
    from wmed.safety import require_high_risk_action_allowed

    require_high_risk_action_allowed("git push", f"from {root}")
    proc = subprocess.run(
        ["git", "push"], cwd=root, capture_output=True, text=True, timeout=timeout, check=False
    )
    if proc.returncode != 0:
        raise GitError(f"git push failed: {proc.stderr.strip()[:400]}")
