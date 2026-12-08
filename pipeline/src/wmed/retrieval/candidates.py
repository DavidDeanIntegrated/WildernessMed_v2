"""Candidate sources produced by discovery, and deduplication across providers.

Candidates are NOT evidence (spec §13): they are pointers that the resolver /
fetcher turns into locally preserved sources. Snippets are retained for
provenance but must never feed the writer directly.
"""

from __future__ import annotations

import json
import re

from pydantic import BaseModel, Field

from wmed.retrieval.ids import (
    canonical_url,
    doi_from_url,
    normalize_doi,
    normalize_pmid,
    pmcid_from_url,
    pmid_from_url,
)


class Candidate(BaseModel):
    provider: str
    query: str
    rank: int = 0
    title: str = ""
    url: str | None = None
    snippet: str | None = None
    published: str | None = None  # provider-supplied date string, unparsed
    doi: str | None = None
    pmid: str | None = None
    extra: dict = Field(default_factory=dict)

    def normalized(self) -> Candidate:
        # Recover a DOI the provider did not report but the URL carries. This
        # runs before dedupe on purpose: two providers returning the same
        # article as a bare URL and as a DOI must collapse to one candidate.
        doi = normalize_doi(self.doi) or doi_from_url(self.url)
        pmid = normalize_pmid(self.pmid) or pmid_from_url(self.url)
        # A PMC id is not an identity (the DOI/PMID is) but it unlocks the
        # full-text XML path, so it rides along in extra rather than becoming
        # the source id.
        extra = dict(self.extra)
        if pmcid := pmcid_from_url(self.url):
            extra.setdefault("pmcid", pmcid)
        return self.model_copy(
            update={
                "doi": doi,
                "pmid": pmid,
                "url": canonical_url(self.url),
                "extra": extra,
            }
        )

    def dedupe_key(self) -> str | None:
        if self.doi:
            return f"doi:{self.doi}"
        if self.pmid:
            return f"pmid:{self.pmid}"
        if self.url:
            return f"url:{self.url}"
        return None


def selection_key(c: Candidate) -> tuple:
    """Deterministic retrieval order (backlog item 11).

    ``candidates[:limit]` used to cut the list in DISCOVERY order — the
    per-provider, per-query loop's first-seen order — so which candidates a
    pass fetched depended on the shape of the query plan rather than on
    anything about the works. Rank by what is knowable without fetching:

    1. a persistent identifier first (a DOI or PMID can be resolved,
       deduplicated and cited; a bare URL can be none of those);
    2. then the provider's own rank, which is its relevance judgement;
    3. then the stable identity, so the order never depends on dict or set
       iteration and two runs over one discovery file cut the same way.

    Deliberately NOT a quality judgement: year, journal and title are not
    consulted, because ranking evidence is the researcher's job and doing it
    here would silently decide what the corpus may contain.
    """
    has_id = 0 if (c.doi or c.pmid) else 1
    return (has_id, c.rank, c.doi or "", c.pmid or "", c.url or "", c.title)


def select_for_retrieval(candidates: list[Candidate], limit: int) -> tuple[list[Candidate], list[Candidate]]:
    """``(selected, deferred)`` under ``selection_key``, stable and inspectable."""
    ordered = sorted(candidates, key=selection_key)
    return ordered[:limit], ordered[limit:]


def _content_key(c: Candidate) -> tuple:
    """Total, order-blind sort key for one normalized record (provider last: a
    tie-break between otherwise identical records, never a preference)."""
    return (c.doi or "", c.pmid or "", c.url or "", c.title, c.snippet or "", c.published or "", c.query, c.rank,
            c.provider)


_DOMAIN_ONLY = re.compile(r"^(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}$", re.I)


def _placeholder_title(title: str) -> bool:
    """A bare domain ("nih.gov") stands in for a title some sources omit; it is not one."""
    return bool(_DOMAIN_ONLY.match(title.strip()))


def _canonical(records: list[Candidate]) -> Candidate:
    """The record whose bibliographic fields represent a merged publication.

    Chosen by CONTENT, never by provider name or arrival order: identifiers
    first, then a real title over a bare-domain placeholder, then the most
    complete title, then the stable content key."""
    return min(records, key=lambda c: (0 if c.doi else 1, 0 if c.pmid else 1, 1 if _placeholder_title(c.title) else 0,
                                       -len(c.title.strip()), _content_key(c)))


def _provenance(c: Candidate) -> list[dict]:
    """Discovery records a candidate stands for, including an earlier merge's."""
    own = {"provider": c.provider, "query": c.query, "rank": c.rank, "url": c.url, "doi": c.doi, "pmid": c.pmid}
    return [own, *(c.extra.get("discovered_by") or [])]


def _merge_group(records: list[Candidate]) -> Candidate:
    """One canonical candidate for records already known to be one publication.

    Idempotent: a record that is itself a merge contributes its earlier
    locations, provenance and conflict notes, so ``dedupe`` may run again on
    its own output without losing a route."""
    if len(records) == 1:
        return records[0]
    canon = _canonical(records)
    dois = sorted({c.doi for c in records if c.doi})
    pmids = sorted({c.pmid for c in records if c.pmid})
    snippets = sorted({c.snippet for c in records if c.snippet}, key=lambda t: (-len(t), t))
    published = sorted({c.published for c in records if c.published})
    pmcids = sorted({c.extra.get("pmcid") for c in records if c.extra.get("pmcid")})
    locations = sorted({u for c in records for u in [c.url, *(c.extra.get("locations") or [])] if u})
    seen, discovered = set(), []
    for d in (d for c in records for d in _provenance(c)):
        k = (d["provider"], d["query"], d["rank"], d.get("url") or "", d.get("doi") or "", d.get("pmid") or "")
        if k not in seen:
            seen.add(k)
            discovered.append({"provider": d["provider"], "query": d["query"], "rank": d["rank"], "url": d.get("url"),
                               "doi": d.get("doi"), "pmid": d.get("pmid")})
    discovered.sort(key=lambda d: (d["provider"], d["query"], d["rank"], d["url"] or "", d["doi"] or "", d["pmid"] or ""))
    conflicts: dict[str, list[str]] = {}
    titles = sorted({" ".join(c.title.split()) for c in records if c.title.strip() and not _placeholder_title(c.title)})
    if len({t.lower() for t in titles}) > 1:
        conflicts["title"] = titles
    if len(published) > 1:
        conflicts["published"] = published
    if len(pmcids) > 1:
        conflicts["pmcid"] = pmcids
    # Classification metadata (issue #95): publication types are unioned
    # (complementary labels from any record of the work); one journal is
    # kept only when the records agree, otherwise the disagreement is
    # recorded and nothing downstream relies on the journal.
    pubtype_sets = sorted({tuple(sorted({str(p) for p in c.extra.get("pubtypes") or []}))
                           for c in records if c.extra.get("pubtypes")})
    if len(pubtype_sets) > 1:
        # Every label any record reported, so the note is the same however
        # the records were merged (all at once or in stages).
        conflicts["pubtypes"] = sorted({p for t in pubtype_sets for p in t})
    journals = sorted({" ".join(str(c.extra.get("journal") or "").split()) for c in records} - {""})
    if len({j.lower() for j in journals}) > 1:
        conflicts["journal"] = journals
    # Disagreements recorded by an earlier merge stay recorded.
    for c in records:
        for k, v in (c.extra.get("metadata_conflicts") or {}).items():
            conflicts[k] = sorted({*conflicts.get(k, []), *v})
    extra = dict(canon.extra)
    if pmcids:
        extra["pmcid"] = pmcids[0]
    if pubtype_sets:
        extra["pubtypes"] = sorted({p for t in pubtype_sets for p in t})
    if journals:
        extra["journal"] = journals[0] if "journal" not in conflicts else (canon.extra.get("journal") or journals[0])
    # Backward-compatible view: the non-canonical records' provenance.
    extra["also_found_by"] = [{k: d[k] for k in ("provider", "query", "rank", "url")}
                              for d in discovered
                              if not (d["provider"] == canon.provider and d["query"] == canon.query
                                      and d["rank"] == canon.rank and d["url"] == canon.url)]
    extra["discovered_by"] = discovered
    # Every locator stays a retrieval route (wmed.retrieval.retrieve passes
    # them to the cascade under the same rule as the primary URL).
    extra["locations"] = locations
    extra["merged_records"] = len(discovered)
    if conflicts:
        extra["metadata_conflicts"] = conflicts
    else:
        extra.pop("metadata_conflicts", None)
    notes = [n for c in records for n in (c.extra.get("identity_conflicts") or [])]
    if notes:
        extra["identity_conflicts"] = [json.loads(k) for k in sorted({json.dumps(n, sort_keys=True) for n in notes})]
    return canon.model_copy(update={
        "doi": dois[0] if dois else None,
        "pmid": pmids[0] if pmids else None,
        "rank": min(c.rank for c in records),
        "snippet": snippets[0] if snippets else None,
        "published": canon.published or (published[0] if published else None),
        "extra": extra,
    })


def _ids(group: list[Candidate], attr: str) -> set[str]:
    return {getattr(c, attr) for c in group if getattr(c, attr)}


def _union(groups: list[list[Candidate]], keys, notes: dict[int, list[dict]]) -> list[list[Candidate]]:
    """Union groups sharing a key, refusing any union with two DOIs or two PMIDs."""
    out: list[list[Candidate]] = []
    for g in groups:
        gk = keys(g)
        merged = g
        for other in [o for o in out if gk and gk & keys(o)]:
            trial = [*merged, *other]
            if len(_ids(trial, "doi")) > 1 or len(_ids(trial, "pmid")) > 1:
                # Conflicting reliable identifiers: never one publication.
                notes.setdefault(id(merged[0]), []).append(
                    {"doi": sorted(_ids(other, "doi")), "pmid": sorted(_ids(other, "pmid")),
                     "reason": "shares a key but carries a different DOI or PMID; not merged"})
                continue
            merged = trial
            out.remove(other)
        out.append(merged)
    return out


def dedupe(candidates: list[Candidate]) -> list[Candidate]:
    """Merge candidates that are the same publication (issue #93).

    Records merge when they share a reliable identifier, a DOI or PMID
    (normalized: DOI URLs, ``doi:`` prefixes, case and whitespace; PMIDs to
    digits), and only then on the same canonical URL, so a shared web page
    can never pair a PMID with a DOI that another record contradicts. Two
    records are NEVER merged when the result would carry two DOIs or two
    PMIDs: similar titles, corrections, protocols and companion papers stay
    distinct, and the refusal is recorded in ``extra['identity_conflicts']``.
    Titles alone never merge anything, and no network request is made.

    Which records merge, and each merged record's title, snippet and primary
    URL, do not depend on provider names or input order: records are grouped
    in a total, provider-blind content order and canonical fields are chosen
    by content (``_canonical``). The returned LIST keeps first-appearance
    order (a provider's own ranking survives for callers that read it);
    ranking never depends on it. Every provider, identifier and locator is
    kept (``extra['discovered_by']``, ``extra['locations']``;
    ``extra['also_found_by']`` for older readers), with material
    disagreements in ``extra['metadata_conflicts']``. Running ``dedupe`` on
    its own output loses nothing. A single record is returned exactly as
    normalized.
    """
    first_seen: dict[int, int] = {}
    pending = []
    for pos, raw in enumerate(candidates):
        c = raw.normalized()
        first_seen[id(c)] = pos
        pending.append(c)
    ordered = sorted(pending, key=_content_key)
    keyless = [c for c in ordered if not (c.doi or c.pmid or c.url)]
    notes: dict[int, list[dict]] = {}

    def id_keys(g):
        return {k for c in g for k in (f"doi:{c.doi}" if c.doi else None, f"pmid:{c.pmid}" if c.pmid else None) if k}

    def url_keys(g):
        return {f"url:{c.url}" for c in g if c.url}

    groups = _union([[c] for c in ordered if c.doi or c.pmid or c.url], id_keys, notes)
    groups = _union(groups, url_keys, notes)
    out = []
    for g in sorted(groups, key=lambda grp: min(first_seen[id(c)] for c in grp)):
        m = _merge_group(sorted(g, key=_content_key))
        own = [n for c in g for n in notes.get(id(c), [])]
        if own:
            m = m.model_copy(update={"extra": {**m.extra,
                                               "identity_conflicts": [*(m.extra.get("identity_conflicts") or []), *own]}})
        out.append(m)
    return out + sorted(keyless, key=lambda c: first_seen[id(c)])
