"""Publication holds: a recorded human decision that a topic must not publish.

A verifier verdict and permission to publish are separate decisions. The
publication gate (`wmed.publication.gate`) lets a publishable verifier verdict
authorize publication directly (Path A, ``verifier_direct``). A hold is the
explicit, recorded exception to that: while a topic has an ACTIVE hold, it
cannot publish by any route — `wmed publish`, `wmed run-next` (which publishes
through the same command), or `publish_report` itself — whatever its verdict,
lineage or acceptance records say.

The holds live in ``config/publication-holds.yaml``, which is under review in
Git like the rest of the configuration::

    holds:
      - topic_id: altitude-physiology
        placed_on: "2026-09-22"
        placed_by: "David Dean"
        reason: "..."
        # release:                      # ONLY by the decision-maker's explicit decision
        #   decided_by: "David Dean"
        #   decided_on: "YYYY-MM-DD"
        #   decision: "..."

A hold is active until a ``release`` block records who decided to release it,
when, and what they decided. A hold never changes topic state, never
quarantines, and never touches verification records — it only refuses
publication, before anything is written.

Deleting an entry is not a release, but nothing at RUNTIME can tell a deleted
entry from one that never existed: this module reads a plain configuration
file, not an immutable authorization record. Protection against silent
deletion is enforced by REPOSITORY CI — `tests/test_publication_hold.py` pins
each placed hold, so a change that drops one without a recorded release fails
the offline suite before it can merge. It is a review control, not a
cryptographic or runtime one.

Fail closed. The holds configuration is REQUIRED: a missing file, a directory
in its place, an unreadable, empty or invalid document, or a document without
an explicit ``holds`` key refuses publication of EVERY topic, with the reason.
An environment deliberately configured without holds says so explicitly::

    holds: []
"""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

HOLDS_FILE = "publication-holds.yaml"


class HoldRelease(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decided_by: str = Field(min_length=1)
    decided_on: str = Field(min_length=10)
    decision: str = Field(min_length=1)


class PublicationHold(BaseModel):
    model_config = ConfigDict(extra="forbid")

    topic_id: str = Field(min_length=1)
    placed_on: str = Field(min_length=10)
    placed_by: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    release: HoldRelease | None = None

    @property
    def active(self) -> bool:
        return self.release is None


class PublicationHolds(BaseModel):
    model_config = ConfigDict(extra="forbid")

    #: REQUIRED and explicit: a document without this key is invalid, never
    #: "no holds". An intentionally hold-free environment writes `holds: []`.
    holds: list[PublicationHold]


class HoldsUnreadable(ValueError):
    """The holds file is missing, not a regular file, unreadable, or not a
    valid document with an explicit `holds` list."""


def holds_path(config_dir: Path) -> Path:
    return Path(config_dir) / HOLDS_FILE


def load_holds(config_dir: Path) -> PublicationHolds:
    """The recorded holds. Raises `HoldsUnreadable` unless the holds file
    exists, is a regular readable file, and is a valid document with an
    explicit ``holds`` list (``holds: []`` is valid and means none)."""
    path = holds_path(config_dir)
    if not path.exists():
        raise HoldsUnreadable(f"{path.name} is missing from {Path(config_dir)} (required; `holds: []` means none)")
    if not path.is_file():
        raise HoldsUnreadable(f"{path.name} is not a regular file")
    try:
        data = yaml.safe_load(path.read_text())
    except (yaml.YAMLError, OSError, UnicodeDecodeError) as exc:
        raise HoldsUnreadable(f"{path.name}: {str(exc).splitlines()[0][:200]}") from exc
    if not isinstance(data, dict):
        raise HoldsUnreadable(f"{path.name}: empty or not a mapping (required: an explicit `holds:` list)")
    if "holds" not in data:
        raise HoldsUnreadable(f"{path.name}: no explicit `holds:` key (`holds: []` means none)")
    try:
        holds = PublicationHolds.model_validate(data)
    except ValidationError as exc:
        raise HoldsUnreadable(f"{path.name}: {str(exc).splitlines()[0][:200]}") from exc
    seen: set[str] = set()
    for h in holds.holds:
        if h.topic_id in seen:
            raise HoldsUnreadable(f"{path.name}: topic {h.topic_id!r} listed twice")
        seen.add(h.topic_id)
    return holds


def publication_hold_reasons(config_dir: Path, topic_id: str) -> list[str]:
    """Refusal reasons if `topic_id` must not publish; empty when it may.

    Fail closed: a missing, unreadable or invalid holds file holds every
    topic."""
    try:
        holds = load_holds(config_dir)
    except HoldsUnreadable as exc:
        return [f"PUBLICATION_HOLD_UNREADABLE: {exc}; every topic is held until the file is repaired"]
    for h in holds.holds:
        if h.topic_id == topic_id and h.active:
            return [
                f"PUBLICATION_HOLD: {topic_id} is held (placed {h.placed_on} by {h.placed_by}): {h.reason} "
                f"— it publishes only after a recorded release in config/{HOLDS_FILE}"
            ]
    return []


class PublicationHeld(RuntimeError):
    """Raised by the publisher itself when asked to publish a held topic."""
