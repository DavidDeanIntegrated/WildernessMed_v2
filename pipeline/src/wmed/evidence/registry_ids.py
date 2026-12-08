"""Resolving a registry source id to the ids it is stored under.

Backlog item 7. ``curriculum/sources.yaml`` names a work by a human-authored
id (``wms-water-2023``); the evidence store names the same work by whatever
identifier the retriever had when it first saw it (``doi-10-1177-…``,
``pmid-…``, ``web-…``). Two places already needed the mapping and each
invented its own: ``_priority_ids`` matched by the registry id and a
``-fulltext`` suffix, so a DOI-named store entry never matched and a tier-1
guideline could lose its place in the context budget to unrelated papers;
``retrieve-source`` did not consult the registry at all and refused a
registry id with "no DOI, PMID or URL known".

This module is the one resolver. It works from identifiers actually recorded
— the registry's DOI/PMID/URL, the stored record's own ``doi``/``pmid``/
``url`` metadata, and the deterministic id those identifiers mint — and never
from title similarity, which is how unrelated works get merged (see item 13).
The ``-fulltext`` convention is still honoured, because existing stores use
it, but nothing depends on it any more.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping


def _norm(value: object) -> str:
    return str(value or "").strip().lower()


def registry_identifier_ids(source) -> list[str]:
    """The store ids a registry entry's own identifiers would mint."""
    from wmed.retrieval.ids import canonical_url, source_id_for

    ids: list[str] = []
    doi = getattr(getattr(source, "identifiers", None), "doi", None)
    pmid = getattr(getattr(source, "identifiers", None), "pmid", None)
    url = getattr(source, "url", None)
    for kwargs in ({"doi": doi}, {"pmid": pmid}, {"url": canonical_url(url) if url else None}):
        if not any(kwargs.values()):
            continue
        try:
            minted = source_id_for(kwargs.get("doi"), kwargs.get("pmid"), kwargs.get("url"))
        except ValueError:
            continue
        if minted not in ids:
            ids.append(minted)
    return ids


def stored_ids_for(source, stored: Mapping[str, Mapping]) -> list[str]:
    """Every stored id that is this registry source, most certain first.

    ``stored`` maps a store id to its metadata. A match is one of:

    1. the store id IS the registry id (or its ``-fulltext`` variant);
    2. the store id is what the registry's own DOI/PMID/URL would mint;
    3. the stored record records the same DOI, PMID or canonical URL.

    Never a title comparison.
    """
    from wmed.retrieval.ids import canonical_url

    rid = getattr(source, "id", "")
    minted = registry_identifier_ids(source)
    doi = _norm(getattr(getattr(source, "identifiers", None), "doi", None))
    pmid = _norm(getattr(getattr(source, "identifiers", None), "pmid", None))
    url = getattr(source, "url", None)
    curl = _norm(canonical_url(url)) if url else ""

    out: list[str] = []

    def add(sid: str) -> None:
        if sid not in out:
            out.append(sid)

    for sid in stored:
        if sid == rid or sid.startswith(f"{rid}-"):
            add(sid)
    for sid in minted:
        if sid in stored:
            add(sid)
        # A stored variant of the minted id ("doi-…-fulltext", "doi-…-section").
        for other in stored:
            if other.startswith(f"{sid}-"):
                add(other)
    for sid, meta in stored.items():
        records_doi = bool(doi) and _norm(meta.get("doi")) == doi
        records_pmid = bool(pmid) and _norm(meta.get("pmid")) == pmid
        stored_url = meta.get("url")
        records_url = bool(curl) and bool(stored_url) and _norm(canonical_url(stored_url)) == curl
        if records_doi or records_pmid or records_url:
            add(sid)
    return out


def resolve_priority_ids(
    registry_ids: Iterable[str], sources: Mapping[str, object], stored: Mapping[str, Mapping]
) -> tuple[list[str], list[str]]:
    """``(resolved, unresolved)`` for a run's priority list.

    ``resolved`` keeps the caller's order and carries the registry id FIRST
    (the prefix convention still works where the store uses it) followed by
    every stored id the registry entry actually resolves to. ``unresolved``
    names registry ids nothing in the store matches — the operator-facing
    half, because a priority source that is not stored is why a corpus is
    thin, and it used to be invisible.
    """
    resolved: list[str] = []
    unresolved: list[str] = []
    for rid in registry_ids:
        if rid not in resolved:
            resolved.append(rid)
        source = sources.get(rid)
        hits = stored_ids_for(source, stored) if source is not None else [s for s in stored if s == rid or s.startswith(f"{rid}-")]
        for sid in hits:
            if sid not in resolved:
                resolved.append(sid)
        if not hits:
            unresolved.append(rid)
    return resolved, unresolved
