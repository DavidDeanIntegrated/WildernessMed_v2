"""Frozen evidence store: knowledge/evidence/<source-id>/ (spec §13).

Layout per source:
    metadata.json    — bibliographic + registry metadata
    provenance.json  — how/when/where the bytes were obtained
    source.<ext>     — the preserved content (or extract, where full text
                       cannot legally be persisted)

Content is deduplicated by content hash: storing the same bytes under the same
source id twice is a no-op; a hash CHANGE is recorded as a new provenance
entry (the old file is versioned, never silently overwritten).

Version preservation (2026-09-29). A source id names the publication; each
distinct stored representation is identified by its content sha256.
``versions.json`` indexes every representation the directory holds (current
and preserved ``source.<stamp>.<ext>`` files) by that hash, and the metadata
that described a superseded representation is kept under ``metadata-history/``
(the convention ``ingest-chapter`` already used). A replacement is written to
a temporary file and moved into place atomically AFTER the previous
representation has been preserved and hash-checked, so an interrupted write
leaves the previous record current and never makes partial bytes current.
``resolve_content`` finds the exact bytes for a content hash, including in
directories written before the index existed. Hashes identify one
representation only: a PDF, its extracted text and a verifier excerpt are
different objects with different hashes.

Metadata revisions and interruption (2026-09-30). Metadata has two kinds of
field: substantive ones that change how the evidence is read (identity,
completeness, provenance class, label version, roles, extraction binding …)
and routine observations (retrieval attempts, discovery/gap routing, crossref
cache, a label's retrieved_at). ``substantive_metadata_digest`` hashes the
first kind only. A change of substantive metadata -- with or without a content
change -- snapshots the metadata it replaces and records a metadata revision on
the content version it described; a routine-only change, or an identical
re-store, adds no copy. Every write holds a per-source lock (a lock file outside
the repository) and records its
whole intent in ``.write-intent.json`` before touching anything; the intent is
removed only when content, index, provenance and metadata all agree. A crash
leaves the intent behind: ``load`` then refuses with ``EvidenceWriteInterrupted``
instead of returning a record whose metadata may not describe its content, and
``recover`` completes (or, if the new bytes never became current, abandons)
the write. ``resolve_version`` returns the exact bytes AND the substantive
metadata a release used.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import re
import tempfile
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, Field

from wmed.ioutil import atomic_write_bytes, atomic_write_text
from wmed.retrieval.ids import content_hash

INTENT_FILE = ".write-intent.json"

_EXT_BY_TYPE = {
    "text/html": ".html",
    "application/pdf": ".pdf",
    "text/plain": ".txt",
    "application/json": ".json",
    "text/markdown": ".md",
    "application/xml": ".xml",
    "text/xml": ".xml",
}


class ProvenanceEntry(BaseModel):
    retrieved_at: datetime
    method: str  # e.g. "fetcher", "manual", "extract-only"
    url: str | None = None
    provider: str | None = None
    query: str | None = None
    content_sha256: str
    content_type: str | None = None
    note: str | None = None


class EvidenceRecord(BaseModel):
    source_id: str
    metadata: dict = Field(default_factory=dict)
    provenance: list[ProvenanceEntry] = Field(default_factory=list)
    content_file: str | None = None


class EvidenceWriteInterrupted(RuntimeError):
    """A store write did not finish; the record may be inconsistent until ``recover``."""


#: Metadata fields that record routine observation or workflow routing, not how
#: the stored evidence is to be read. Excluded from the substantive digest.
OPERATIONAL_METADATA_KEYS = frozenset({
    "content_hash",  # derived from the content itself
    "retrieval_attempts", "discovered_by", "retrieved_for", "gap_id", "gap_ids", "gap_scope",
    "investigation_task_ids", "topics", "crossref",
})
#: (parent key, child key) pairs of routine observations inside nested metadata.
OPERATIONAL_NESTED_KEYS = frozenset({("label", "retrieved_at")})


def substantive_metadata(metadata: dict) -> dict:
    out = {k: v for k, v in metadata.items() if k not in OPERATIONAL_METADATA_KEYS}
    for parent, child in OPERATIONAL_NESTED_KEYS:
        if isinstance(out.get(parent), dict) and child in out[parent]:
            out[parent] = {k: v for k, v in out[parent].items() if k != child}
    return out


def substantive_metadata_digest(metadata: dict) -> str:
    """sha256 of the metadata fields that affect how the evidence is read."""
    canon = json.dumps(substantive_metadata(metadata), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canon.encode("utf-8")).hexdigest()


class EvidenceStore:
    def __init__(self, root: Path):
        self.root = root  # typically <repo>/knowledge/evidence

    def dir_for(self, source_id: str) -> Path:
        if "/" in source_id or source_id.startswith("."):
            raise ValueError(f"unsafe source id: {source_id!r}")
        return self.root / source_id

    def exists(self, source_id: str) -> bool:
        return (self.dir_for(source_id) / "metadata.json").is_file()

    @staticmethod
    def _current_content_files(d: Path) -> list[Path]:
        """The live content file(s): ``source.<ext>`` only — timestamped
        versions like ``source.20260827T063000.txt`` are superseded history."""
        return sorted(
            p for p in d.glob("source.*") if re.fullmatch(r"source\.[A-Za-z0-9]+", p.name)
        )

    def load(self, source_id: str) -> EvidenceRecord:
        d = self.dir_for(source_id)
        if (d / INTENT_FILE).is_file():
            # Another process may be mid-write: wait for it. Only an intent that
            # outlives the lock is an interrupted write.
            with self._locked(source_id):
                if (d / INTENT_FILE).is_file():
                    raise EvidenceWriteInterrupted(
                        f"{source_id}: an evidence write did not finish ({INTENT_FILE} present); "
                        "run `wmed evidence-recover` before reading this record")
        metadata = json.loads((d / "metadata.json").read_text())
        prov_raw = json.loads((d / "provenance.json").read_text()) if (d / "provenance.json").is_file() else []
        current = self._current_content_files(d)
        content = current[0].name if current else None
        return EvidenceRecord(
            source_id=source_id,
            metadata=metadata,
            provenance=[ProvenanceEntry.model_validate(p) for p in prov_raw],
            content_file=content,
        )

    def store(
        self,
        source_id: str,
        content: bytes,
        content_type: str,
        metadata: dict,
        provenance: ProvenanceEntry,
    ) -> EvidenceRecord:
        d = self.dir_for(source_id)
        d.mkdir(parents=True, exist_ok=True)
        digest = content_hash(content)
        if provenance.content_sha256 != digest:
            raise ValueError("provenance hash does not match content")
        ext = _EXT_BY_TYPE.get(content_type, ".bin")
        target = d / f"source{ext}"
        new_metadata = {**metadata, "content_hash": digest}

        with self._locked(source_id):
            self._refuse_if_interrupted(d, source_id)
            index = self._load_or_build_index(d)
            prior_metadata = self._read_json(d / "metadata.json")
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")

            # 0. Record the whole intent first: from here on a crash is explicit
            #    and recoverable (``recover``), never a silent mismatch.
            intent = {"op": "store", "stamp": stamp, "content_sha256": digest, "target": target.name,
                      "metadata": new_metadata, "provenance": json.loads(provenance.model_dump_json()),
                      "superseded": []}
            atomic_write_text(d / INTENT_FILE, json.dumps(intent, indent=2))

            # 1. Preserve every current content file that isn't byte-identical to
            #    what we're storing -- including ones with a DIFFERENT extension, so
            #    a txt->xml upgrade never leaves two live "source.*" files behind.
            #    The copy is written atomically and hash-checked BEFORE anything
            #    current is touched; a failure here leaves the old record current.
            superseded: list[tuple[Path, str]] = []
            for existing in self._current_content_files(d):
                old_bytes = existing.read_bytes()
                old_digest = content_hash(old_bytes)
                if existing.name == target.name and old_digest == digest:
                    continue  # already the exact bytes we want
                kept = self._preserved_file_for(d, index, old_digest, existing.suffix)
                if kept is None:
                    kept = d / f"source.{stamp}{existing.suffix}"
                    atomic_write_bytes(kept, old_bytes)
                    if content_hash(kept.read_bytes()) != old_digest:
                        raise OSError(f"preserved copy of {existing.name} does not hash-check")
                self._index_put(index, old_digest, kept.name, status="superseded", superseded_at=stamp)
                superseded.append((existing, old_digest))
                intent["superseded"].append({"file": existing.name, "sha256": old_digest, "preserved": kept.name})
            # The swap may now happen: record what was preserved, so recover()
            # can finish the index and remove a stale current file from the
            # journal and the disk, not from an index that was never written.
            atomic_write_text(d / INTENT_FILE, json.dumps(intent, indent=2))

            # 1b. Keep the metadata being replaced whenever it said something
            #     substantive the new metadata does not -- content changed or not.
            self._snapshot_if_substantive(d, index, prior_metadata, new_metadata, stamp)

            # 2. Make the new bytes current atomically (temp file + os.replace):
            #    readers see the old bytes or the new ones, never a partial file.
            if not (target.is_file() and content_hash(target.read_bytes()) == digest):
                atomic_write_bytes(target, content)
            for existing, _old_digest in superseded:
                if existing != target and existing.is_file():
                    existing.unlink()  # a different extension, already preserved above

            # 3. Index, provenance and metadata, then clear the intent.
            self._finish_store(d, index, intent)
            # Read back under the lock: once released, a concurrent writer's
            # intent file would make this load refuse a store that succeeded.
            return self.load(source_id)

    def update_metadata(self, source_id: str, metadata: dict) -> None:
        """Replace metadata.json without touching content (the shared route for
        metadata-only writes). A substantive change keeps the metadata it replaces
        under metadata-history/; a routine-only change (retrieval attempts, gap
        routing ...) is written without a copy."""
        d = self.dir_for(source_id)
        with self._locked(source_id):
            self._refuse_if_interrupted(d, source_id)
            index = self._load_or_build_index(d)
            prior = self._read_json(d / "metadata.json")
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
            atomic_write_text(d / INTENT_FILE, json.dumps(
                {"op": "update_metadata", "stamp": stamp, "metadata": metadata}, indent=2))
            self._snapshot_if_substantive(d, index, prior, metadata, stamp)
            if index["versions"]:
                atomic_write_text(d / "versions.json", json.dumps(index, indent=2))
            atomic_write_text(d / "metadata.json", json.dumps(metadata, indent=2))
            (d / INTENT_FILE).unlink()

    def recover(self, source_id: str) -> str:
        """Finish or abandon an interrupted write. Returns 'none' (nothing
        pending), 'completed' (the new bytes had become current, or a metadata
        update was pending: index, provenance and metadata now describe them) or
        'abandoned' (the new bytes never became current: the previous record is
        intact and stays current; a preserved copy made before the crash is kept)."""
        d = self.dir_for(source_id)
        with self._locked(source_id):
            path = d / INTENT_FILE
            if not path.is_file():
                return "none"
            intent = json.loads(path.read_text())
            indexed_before = set((self._read_json(d / "versions.json") or {"versions": {}})["versions"])
            index = self._load_or_build_index(d)
            if intent["op"] == "update_metadata":
                prior = self._read_json(d / "metadata.json")
                self._snapshot_if_substantive(d, index, prior, intent["metadata"], intent["stamp"])
                if index["versions"]:
                    atomic_write_text(d / "versions.json", json.dumps(index, indent=2))
                atomic_write_text(d / "metadata.json", json.dumps(intent["metadata"], indent=2))
                path.unlink()
                return "completed"
            target = d / intent["target"]
            if target.is_file() and content_hash(target.read_bytes()) == intent["content_sha256"]:
                # The swap happened. Every superseded file must have a hash-checked
                # preserved copy on disk before anything is indexed or removed.
                for item in intent.get("superseded", []):
                    kept = d / item["preserved"]
                    if not (kept.is_file() and content_hash(kept.read_bytes()) == item["sha256"]):
                        raise EvidenceWriteInterrupted(
                            f"{source_id}: preserved copy {item['preserved']} is missing or does not hash-check; "
                            "not recovered (intent kept)")
                for item in intent.get("superseded", []):
                    self._index_put(index, item["sha256"], item["preserved"], status="superseded",
                                    superseded_at=intent["stamp"])
                    stale = d / item["file"]
                    if stale != target and stale.is_file() and content_hash(stale.read_bytes()) == item["sha256"]:
                        stale.unlink()  # a different extension, preserved above
                leftover = [q.name for q in self._current_content_files(d) if q != target]
                if leftover:
                    raise EvidenceWriteInterrupted(
                        f"{source_id}: current files {leftover} are not accounted for by the interrupted write; "
                        "not recovered (intent kept)")
                new_entry = index["versions"].get(intent["content_sha256"])
                if new_entry is not None and intent["content_sha256"] not in indexed_before:
                    new_entry.pop("indexed_from", None)  # written by this store, not a legacy file
                prior = self._read_json(d / "metadata.json")
                self._snapshot_if_substantive(d, index, prior, intent["metadata"], intent["stamp"])
                self._finish_store(d, index, intent)
                return "completed"
            path.unlink()  # the new bytes never became current; nothing current changed
            return "abandoned"

    def resolve_version(self, source_id: str, content_sha256: str,
                        metadata_sha256: str | None = None) -> tuple[Path, dict | None] | None:
        """The exact bytes for a content hash and the metadata that described
        them: the revision whose substantive digest is ``metadata_sha256`` when
        given (None if no such revision survives), else the most recent metadata
        recorded for that content. Read-only."""
        path = self.resolve_content(source_id, content_sha256)
        if path is None:
            return None
        d = self.dir_for(source_id)
        candidates: list[dict] = []
        current = self._read_json(d / "metadata.json")
        if current is not None and current.get("content_hash") == content_sha256:
            candidates.append(current)
        for snap in sorted((d / "metadata-history").glob("metadata.*.json"), reverse=True):
            m = self._read_json(snap)
            if m is not None and m.get("content_hash") == content_sha256:
                candidates.append(m)
        if metadata_sha256 is not None:
            match = [m for m in candidates if substantive_metadata_digest(m) == metadata_sha256]
            return path, (match[0] if match else None)
        return path, (candidates[0] if candidates else None)

    def resolve_content(self, source_id: str, content_sha256: str) -> Path | None:
        """The file holding exactly these bytes for this source, current or
        preserved; None if the directory holds no such representation. Read-only:
        works on directories written before versions.json existed."""
        d = self.dir_for(source_id)
        if not d.is_dir():
            return None
        index = self._read_json(d / "versions.json") or {}
        entry = (index.get("versions") or {}).get(content_sha256)
        candidates = [d / entry["file"]] if entry and entry.get("file") else []
        candidates += sorted(d.glob("source.*"))
        for p in candidates:
            if p.is_file() and content_hash(p.read_bytes()) == content_sha256:
                return p
        return None

    def versions(self, source_id: str) -> dict:
        """The version index for a source (built from the files when absent; not written)."""
        return self._load_or_build_index(self.dir_for(source_id))

    def record_versions(self, source_id: str) -> dict:
        """Write versions.json for a directory stored before the index existed.
        Only content already on disk is indexed, by its hash; no timestamp or
        provenance event is invented. Content and metadata are not touched."""
        d = self.dir_for(source_id)
        if not (d / "metadata.json").is_file():
            raise FileNotFoundError(f"no evidence record for {source_id}")
        with self._locked(source_id):
            self._refuse_if_interrupted(d, source_id)
            index = self._load_or_build_index(d)
            atomic_write_text(d / "versions.json", json.dumps(index, indent=2))
        return index

    # -- internals ---------------------------------------------------------

    @contextmanager
    def _locked(self, source_id: str):
        """Exclusive per-source lock (advisory, same host). Lock files live outside
        the repository, in a per-root directory under the system temp dir, so the
        evidence tree holds only evidence and listings of it are unaffected."""
        root_key = hashlib.sha256(str(self.root.resolve()).encode()).hexdigest()[:16]
        lock_dir = Path(tempfile.gettempdir()) / "wmed-evidence-locks" / root_key
        lock_dir.mkdir(parents=True, exist_ok=True)
        with open(lock_dir / f"{self.dir_for(source_id).name}.lock", "a") as fh:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)

    @staticmethod
    def _refuse_if_interrupted(d: Path, source_id: str) -> None:
        if (d / INTENT_FILE).is_file():
            raise EvidenceWriteInterrupted(
                f"{source_id}: a previous write did not finish; run `wmed evidence-recover` first")

    def _snapshot_if_substantive(self, d: Path, index: dict, prior: dict | None, new: dict, stamp: str) -> None:
        """Snapshot ``prior`` when ``new`` changes what it substantively says,
        and record that revision on the content version ``prior`` described."""
        if prior is None:
            return
        old_sub = substantive_metadata_digest(prior)
        if old_sub == substantive_metadata_digest(new):
            return
        rel = f"metadata-history/metadata.{stamp}.json"
        if not (d / rel).is_file():
            atomic_write_text(d / rel, json.dumps(prior, indent=2))
        entry = index["versions"].get(prior.get("content_hash") or "")
        if entry is not None:
            revs = entry.setdefault("metadata_revisions", [])
            if not any(r.get("metadata_sha256") == old_sub for r in revs):
                revs.append({"metadata_sha256": old_sub, "snapshot": rel, "superseded_at": stamp})
            entry.setdefault("metadata_snapshot", rel)

    def _finish_store(self, d: Path, index: dict, intent: dict) -> None:
        digest, target, stamp = intent["content_sha256"], intent["target"], intent["stamp"]
        self._index_put(index, digest, target, status="current",
                        current_metadata_sha256=substantive_metadata_digest(intent["metadata"]))
        index["versions"][digest].setdefault("stored_at", stamp)  # first time these bytes were stored
        atomic_write_text(d / "versions.json", json.dumps(index, indent=2))
        prior = self._read_json(d / "provenance.json") or []
        if not prior or prior[-1] != intent["provenance"]:  # idempotent when recover() repeats it
            prior.append(intent["provenance"])
        atomic_write_text(d / "provenance.json", json.dumps(prior, indent=2))
        atomic_write_text(d / "metadata.json", json.dumps(intent["metadata"], indent=2))
        (d / INTENT_FILE).unlink()


    @staticmethod
    def _read_json(path: Path):
        return json.loads(path.read_text()) if path.is_file() else None

    def _load_or_build_index(self, d: Path) -> dict:
        index = self._read_json(d / "versions.json") or {"schema_version": 1, "versions": {}}
        known = {e.get("file") for e in index["versions"].values()}
        current = {p.name for p in self._current_content_files(d)}
        # Current files first, so a digest held both live and as a preserved
        # copy is indexed as current.
        for p in sorted(d.glob("source.*"), key=lambda q: (q.name not in current, q.name)):
            if p.name in known or not p.is_file():
                continue
            digest = content_hash(p.read_bytes())
            if digest in index["versions"]:
                continue  # these bytes are already indexed under another file
            # A file written before the index existed: its identity is its hash;
            # no timestamp is invented for it.
            self._index_put(index, digest, p.name,
                            status="current" if p.name in current else "superseded", indexed_from="existing_file")
        return index

    @staticmethod
    def _index_put(index: dict, digest: str, file: str, **fields) -> None:
        entry = index["versions"].setdefault(digest, {"content_sha256": digest})
        entry["file"] = file
        entry.update({k: v for k, v in fields.items() if v is not None})

    @staticmethod
    def _preserved_file_for(d: Path, index: dict, digest: str, suffix: str) -> Path | None:
        """An already-preserved (non-current) copy of these exact bytes, if any."""
        for e in index["versions"].values():
            f = e.get("file")
            if e.get("content_sha256") == digest and f and not re.fullmatch(r"source\.[A-Za-z0-9]+", f):
                p = d / f
                if p.is_file() and p.suffix == suffix and content_hash(p.read_bytes()) == digest:
                    return p
        return None

    def list_ids(self) -> list[str]:
        if not self.root.is_dir():
            return []
        return sorted(p.name for p in self.root.iterdir() if (p / "metadata.json").is_file())
