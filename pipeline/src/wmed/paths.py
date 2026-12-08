"""Repository root discovery and canonical paths.

The repo root is found by walking upward from the working directory until a
directory containing ``config/system.yaml`` is found, or taken from the
``WMED_ROOT`` environment variable. Nothing here touches anything outside the
repo root.
"""

from __future__ import annotations

import os
from pathlib import Path


class RootNotFoundError(RuntimeError):
    pass


def same_path(a: Path | str | None, b: Path | str | None) -> bool:
    """Do these two paths name the same file?

    Backlog item 35. Comparing paths with ``==`` compares STRINGS: a relative
    path, an equivalent absolute path, and a symlink to the same file are all
    unequal, so a command could report a candidate as "not the canonical
    draft" while writing to exactly that file. ``Path.resolve()`` fixes the
    first two but not a hard link, and a path that does not exist has no
    identity to compare at all.

    Order of trust: ``os.path.samefile`` when both exist (the only check that
    sees the actual inode), then resolved strings, and False when either side
    is missing or unreadable. Never raises — a display or guard that cannot
    answer says "not the same", which is the safe direction: it can only make
    a check stricter, never let a different artifact through.
    """
    if a is None or b is None:
        return False
    pa, pb = Path(a), Path(b)
    try:
        if pa.exists() and pb.exists():
            return os.path.samefile(pa, pb)
    except OSError:
        return False
    try:
        return pa.resolve() == pb.resolve()
    except OSError:
        return False


def find_root(start: Path | None = None) -> Path:
    env = os.environ.get("WMED_ROOT")
    if env:
        root = Path(env).expanduser().resolve()
        if not (root / "config" / "system.yaml").is_file():
            raise RootNotFoundError(f"WMED_ROOT={root} has no config/system.yaml")
        return root
    cur = (start or Path.cwd()).resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "config" / "system.yaml").is_file():
            return candidate
    raise RootNotFoundError(
        "Could not locate repo root (no config/system.yaml found upward of "
        f"{cur}); set WMED_ROOT or run from inside the repository."
    )


class RepoPaths:
    """Canonical paths. `root` is the DATA root (evidence store, drafts,
    verification, state, runs). Behaviour-affecting inputs — config, prompts,
    schemas, curriculum — resolve from `behavior_root` (the environment's
    `WMED_BEHAVIOR_ROOT`, default the data root), so a branch under test runs
    its own configuration and prompts against the operational data instead of
    silently mixing two commits (execution identity, 2026-09-18)."""

    def __init__(self, root: Path, behavior_root: Path | None = None):
        self.root = root
        env_behavior = os.environ.get("WMED_BEHAVIOR_ROOT")
        self.behavior_root = Path(behavior_root or (Path(env_behavior).expanduser().resolve() if env_behavior else root))
        self.config = self.behavior_root / "config"
        self.curriculum = self.behavior_root / "curriculum"
        self.prompts = self.behavior_root / "prompts"
        self.state = root / "state"
        self.knowledge = root / "knowledge"
        self.reports = self.knowledge / "reports"
        self.drafts = self.knowledge / "drafts"
        self.quarantine = self.knowledge / "quarantine"
        self.evidence = self.knowledge / "evidence"
        self.verification = self.knowledge / "verification"
        self.cases = self.knowledge / "cases"
        self.algorithms = self.knowledge / "algorithms"
        self.runs = root / "runs"
        self.schemas = self.behavior_root / "schemas"

    @property
    def topics_file(self) -> Path:
        return self.curriculum / "topics.yaml"

    @property
    def domains_file(self) -> Path:
        return self.curriculum / "domains.yaml"

    @property
    def source_registry_file(self) -> Path:
        return self.curriculum / "source-registry.yaml"

    @property
    def physician_statements_file(self) -> Path:
        return self.curriculum / "physician-statements.yaml"

    @property
    def organizations_file(self) -> Path:
        return self.curriculum / "organizations.yaml"

    @property
    def topic_state_file(self) -> Path:
        return self.state / "topics-state.yaml"
