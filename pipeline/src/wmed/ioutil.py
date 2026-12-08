"""Atomic file I/O helpers.

Publication safety depends on never leaving a half-written file behind: all
writes go to a temp file in the same directory followed by ``os.replace``,
which is atomic on POSIX filesystems.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import yaml


def sanitize_text(text: str) -> str:
    """Replace lone surrogates (never valid UTF-8) with U+FFFD; other text is unchanged."""
    import re

    try:
        text.encode("utf-8")
        return text
    except UnicodeEncodeError:
        return re.sub(r"[\ud800-\udfff]", "\ufffd", text)


def atomic_write_text(path: Path, content: str) -> None:
    from wmed.safety import require_operational_write_allowed

    require_operational_write_allowed(path, what="atomic")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            # F-042 (2026-09-18): a lone surrogate (a mis-decoded PDF/HTML
            # character) is not encodable; it becomes U+FFFD instead of a
            # crash that ends an unattended run.
            fh.write(sanitize_text(content))
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def atomic_write_bytes(path: Path, content: bytes) -> None:
    """Byte-for-byte atomic write. For copying provenance artifacts whose
    identity is a digest of their raw bytes: a text round-trip could change
    line endings or encoding and silently mint a different object."""
    from wmed.safety import require_operational_write_allowed

    require_operational_write_allowed(path, what="atomic")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def atomic_write_yaml(path: Path, data: object) -> None:
    atomic_write_text(path, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def read_yaml(path: Path) -> object:
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def create_text_exclusive(path: Path, content: str) -> bool:
    """Create ``path`` with ``content`` only if it does not exist; never replace.

    Returns True when this call created it, False when the path already
    existed (its bytes untouched). The content is fully written and fsynced to
    a temporary file first and then hard-linked into place: ``link`` fails
    atomically when the target exists, so of several concurrent writers
    exactly one lands and no reader ever sees a partial file. There is no
    check-then-write window. For records that must never be silently
    superseded (a physician's final acceptance, closeout F-3).
    """
    from wmed.safety import require_operational_write_allowed

    require_operational_write_allowed(path, what="exclusive create")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(sanitize_text(content))
            fh.flush()
            os.fsync(fh.fileno())
        try:
            os.link(tmp, path)
        except FileExistsError:
            return False
        return True
    finally:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
