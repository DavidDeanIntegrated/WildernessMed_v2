"""Shared, bounded bibliographic enrichment for discovery candidates.

One stage for candidates from ANY provider (PubMed, Perplexity, a Gemini
citation, an operator lead), run before the final retrieval/selection cutoff
on the whole deduplicated pool, never only on what a ranker already chose.

Sources, in order of preference:

    1. the metadata cache, keyed by normalized publication identity
    2. exact identifier resolution through the existing E-utilities client:
         PMID  -> one batched efetch (PubMed XML) per <= 200 PMIDs
         DOI   -> one batched esearch ``"<doi>"[aid] OR ...`` per <= 20 DOIs,
                  then the efetch above; a PMID counts only when the record
                  PubMed returns carries that same DOI
         PMCID -> (a PMC article page) the same, with ``PMC<n>[pmcid]``
    3. OpenAlex ``/works?filter=doi:a|b`` (batched; free-tier usage) for DOIs
       PubMed's DOI index missed; a PMID it reports is adopted only when the
       PubMed record does not contradict the DOI, and then that record is
       the canonical one
    4. Crossref ``/works?filter=doi:...`` (batched) for what is still open
    5. otherwise a conservative UNRESOLVED state with its reason

Nothing here reads a full text, follows a landing page, matches on a title,
or calls a model. A URL-only candidate stays unresolved ("no_identifier").

Every field records where it came from (``FIELD_KINDS``):

    bibliographic_service   PubMed/MEDLINE record (efetch)
    publisher               publisher-deposited metadata relayed by Crossref
    search_snippet          the discovering provider's snippet (never an abstract)
    model_extracted         a model's classification (none are produced here)

The provider's own ``snippet`` is never replaced: an abstract is stored next
to it as its own field. Publication-status relations (erratum, retraction,
expression of concern, update) are copied only from what the record carries,
and ``relations_checked`` says which list was read; an empty list is "none
recorded there", never proof that a paper has no correction or retraction.

Conflicts stay unresolved: a candidate whose DOI and PMID belong to
different records keeps its own fields and is marked
``identifier_conflict``; nothing is merged or overwritten.

Budget: ``max_candidates`` identified candidates are looked up (in pool
order) and at most ``max_requests`` HTTP requests are sent. Candidates past
either bound are marked ``budget_skipped``, so incompleteness is visible and
never an invisible rejection.
"""

from __future__ import annotations

import hashlib
import json
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta
from pathlib import Path

from pydantic import BaseModel, Field

from wmed.retrieval.candidates import Candidate
from wmed.retrieval.ids import normalize_doi, normalize_pmid

ENRICHMENT_VERSION = "2026-10-02.metadata-v3-verified-pmid"
FIELD_KINDS = ("bibliographic_service", "publisher", "search_snippet", "model_extracted")
#: PubMed CommentsCorrections reference types that bear on publication status.
STATUS_RELATIONS = ("ErratumIn", "RetractionIn", "ExpressionOfConcernIn", "UpdateIn", "RetractionOf",
                    "ErratumFor", "UpdateOf", "ExpressionOfConcernFor", "RepublishedIn", "RepublishedFrom")
EFETCH_BATCH = 200
DOI_BATCH = 20


class EnrichmentLimits(BaseModel):
    """``config/retrieval.yaml`` -> ``metadata_enrichment``."""

    enabled: bool = False
    max_candidates: int = Field(40, ge=0, le=500)
    max_requests: int = Field(6, ge=0, le=50)
    crossref: bool = True
    #: Needs OPENALEX_API_KEY; free-tier usage only (wmed.retrieval.openalex).
    openalex: bool = True
    positive_ttl_days: int = Field(30, ge=1)
    negative_ttl_days: int = Field(7, ge=1)


class EnrichmentReport(BaseModel):
    version: str = ENRICHMENT_VERSION
    candidates_in: int = 0
    candidates_out: int = 0
    resolved: int = 0
    from_cache: int = 0
    unresolved: dict[str, int] = Field(default_factory=dict)
    #: identities not looked up because a bound was reached (never silent).
    budget_skipped: list[str] = Field(default_factory=list)
    requests: dict[str, int] = Field(default_factory=dict)
    request_failures: list[str] = Field(default_factory=list)
    merged_after_enrichment: int = 0
    with_abstract: int = 0


def _now() -> datetime:
    return datetime.now(UTC)


def _field(value, source: str, kind: str) -> dict:
    assert kind in FIELD_KINDS
    return {"value": value, "source": source, "kind": kind}


# ---------------------------------------------------------------------------
# PubMed XML
# ---------------------------------------------------------------------------


def _text(el) -> str:
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


def _pubdate(art) -> str | None:
    """YYYY[-MM[-DD]] from the journal issue date (MedlineDate year otherwise)."""
    pd = art.find("./MedlineCitation/Article/Journal/JournalIssue/PubDate")
    if pd is None:
        return None
    y = _text(pd.find("Year"))
    if not y:
        md = _text(pd.find("MedlineDate"))
        return md[:4] if md[:4].isdigit() else None
    months = {m: f"{i:02d}" for i, m in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], start=1)}
    m = _text(pd.find("Month"))
    m = months.get(m[:3], m if m.isdigit() else "")
    d = _text(pd.find("Day"))
    return "-".join(p for p in (y, m.zfill(2) if m else "", d.zfill(2) if (m and d) else "") if p)


def parse_pubmed_xml(xml_text: str) -> dict[str, dict]:
    """PMID -> fields (with provenance) from an efetch ``retmode=xml`` body."""
    if "<!ENTITY" in xml_text:
        raise ValueError("refusing XML with entity declarations")
    root = ET.fromstring(xml_text)
    out: dict[str, dict] = {}
    src, kind = "pubmed_efetch", "bibliographic_service"
    for art in root.findall("./PubmedArticle"):
        pmid = _text(art.find("./MedlineCitation/PMID"))
        if not pmid:
            continue
        a = art.find("./MedlineCitation/Article")
        ids = {i.get("IdType"): _text(i) for i in art.findall("./PubmedData/ArticleIdList/ArticleId")}
        abstract_parts = []
        for at in (a.findall("./Abstract/AbstractText") if a is not None else []):
            label = at.get("Label")
            t = _text(at)
            if t:
                abstract_parts.append(f"{label}: {t}" if label else t)
        journal = a.find("./Journal") if a is not None else None
        issns = sorted({_text(i) for i in (journal.findall("./ISSN") if journal is not None else []) if _text(i)})
        linking = _text(art.find("./MedlineCitation/MedlineJournalInfo/ISSNLinking"))
        pubtypes = sorted({_text(p) for p in (a.findall("./PublicationTypeList/PublicationType") if a is not None else [])
                           if _text(p)})
        relations = []
        for cc in art.findall("./MedlineCitation/CommentsCorrectionsList/CommentsCorrections"):
            rt = cc.get("RefType")
            if rt in STATUS_RELATIONS:
                relations.append({"type": rt, "pmid": _text(cc.find("PMID")) or None,
                                  "ref": _text(cc.find("RefSource")) or None})
        collective = sorted({_text(c) for c in (a.findall("./AuthorList/Author/CollectiveName") if a is not None else [])
                             if _text(c)})
        f: dict[str, dict] = {
            "pmid": _field(pmid, src, kind),
            "title": _field(_text(a.find("./ArticleTitle")).rstrip(".") if a is not None else "", src, kind),
            "journal": _field(_text(journal.find("./Title")) if journal is not None else "", src, kind),
            "journal_abbrev": _field(_text(art.find("./MedlineCitation/MedlineJournalInfo/MedlineTA"))
                                     or (_text(journal.find("./ISOAbbreviation")) if journal is not None else ""),
                                     src, kind),
            "issn": _field(sorted({*issns, *([linking] if linking else [])}), src, kind),
            "published": _field(_pubdate(art), src, kind),
            "pubtypes": _field(pubtypes, src, kind),
            "relations": _field(relations, src, kind),
            "collective_authors": _field(collective, src, kind),
        }
        if abstract_parts:
            f["abstract"] = _field("\n".join(abstract_parts), src, kind)
        if ids.get("doi"):
            f["doi"] = _field(normalize_doi(ids["doi"]), src, kind)
        if ids.get("pmc"):
            f["pmcid"] = _field(ids["pmc"].upper().removeprefix("PMC"), src, kind)
        out[pmid] = {k: v for k, v in f.items() if v["value"] not in (None, "", [])} | {"relations": f["relations"]}
    return out


def parse_crossref_items(items: list[dict]) -> dict[str, dict]:
    """DOI -> fields from Crossref ``/works`` items (publisher-deposited metadata)."""
    out: dict[str, dict] = {}
    src = "crossref"
    for it in items:
        doi = normalize_doi(it.get("DOI"))
        if not doi:
            continue
        issued = (it.get("issued") or {}).get("date-parts") or [[None]]
        parts = [p for p in (issued[0] if issued else []) if p]
        f = {
            "doi": _field(doi, src, "publisher"),
            "title": _field(" ".join(((it.get("title") or [""])[0]).split()), src, "publisher"),
            "journal": _field(((it.get("container-title") or [""])[0]), src, "publisher"),
            "issn": _field(sorted(set(it.get("ISSN") or [])), src, "publisher"),
            "published": _field("-".join(f"{p:02d}" if i else str(p) for i, p in enumerate(parts)) or None,
                                src, "publisher"),
            "crossref_type": _field(it.get("type"), src, "publisher"),
            "publisher": _field(it.get("publisher"), src, "publisher"),
            "relations": _field([{"type": f"crossref:update-to:{u.get('type')}", "doi": normalize_doi(u.get("DOI"))}
                                 for u in (it.get("update-to") or [])]
                                + [{"type": f"crossref:relation:{k}", "doi": normalize_doi((v or [{}])[0].get("id"))}
                                   for k, v in sorted((it.get("relation") or {}).items())
                                   if k.startswith(("is-retract", "is-correct", "has-correct", "has-retract"))],
                                src, "publisher"),
        }
        if it.get("abstract"):
            # Publisher-deposited JATS; tags stripped, text unchanged.
            try:
                txt = _text(ET.fromstring(f"<r>{it['abstract']}</r>"))
            except ET.ParseError:
                txt = " ".join(it["abstract"].split())
            if txt:
                f["abstract"] = _field(txt, src, "publisher")
        out[doi] = {k: v for k, v in f.items() if v["value"] not in (None, "", [])} | {"relations": f["relations"]}
    return out


# ---------------------------------------------------------------------------
# Cache
# ---------------------------------------------------------------------------


class MetadataCache:
    """One JSON file per normalized identity (``pmid:N`` / ``doi:X``).

    A positive entry is reused for ``positive_ttl_days`` and a negative one
    ("not in PubMed/Crossref") for ``negative_ttl_days``; after that the
    identity is looked up again. ``refresh=True`` ignores every entry."""

    def __init__(self, root: Path | None, limits: EnrichmentLimits, refresh: bool = False):
        self.root = Path(root) if root else None
        self.limits = limits
        self.refresh = refresh

    def _path(self, key: str) -> Path:
        assert self.root is not None
        return self.root / f"{hashlib.sha256(key.encode()).hexdigest()[:32]}.json"

    def get(self, key: str) -> dict | None:
        if self.root is None or self.refresh:
            return None
        p = self._path(key)
        try:
            entry = json.loads(p.read_text())
        except (OSError, ValueError):
            return None
        if entry.get("key") != key or entry.get("version") != ENRICHMENT_VERSION:
            return None
        ttl = self.limits.negative_ttl_days if entry.get("negative") else self.limits.positive_ttl_days
        try:
            at = datetime.fromisoformat(entry["fetched_at"])
        except (KeyError, ValueError):
            return None
        if _now() - at > timedelta(days=ttl):
            return None
        return entry

    def put(self, key: str, *, fields: dict | None, source: str, negative: bool = False) -> None:
        if self.root is None:
            return
        from wmed.ioutil import atomic_write_text

        self.root.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._path(key), json.dumps(
            {"key": key, "version": ENRICHMENT_VERSION, "fetched_at": _now().isoformat(), "source": source,
             "negative": negative, "fields": fields or {}}, sort_keys=True))


# ---------------------------------------------------------------------------
# Enrichment
# ---------------------------------------------------------------------------


class _Requests:
    def __init__(self, limit: int, report: EnrichmentReport):
        self.limit, self.report, self.sent = limit, report, 0

    def allow(self, service: str) -> bool:
        if self.sent >= self.limit:
            return False
        self.sent += 1
        self.report.requests[service] = self.report.requests.get(service, 0) + 1
        return True


def _keys(c: Candidate) -> list[str]:
    return [k for k in (f"doi:{c.doi}" if c.doi else None, f"pmid:{c.pmid}" if c.pmid else None) if k]


def _record(status: str, reason: str | None, fields: dict, checked: list[str], c: Candidate) -> dict:
    f = dict(fields)
    if c.snippet:
        f["snippet"] = _field(c.snippet, c.provider, "search_snippet")
    return {"version": ENRICHMENT_VERSION, "status": status, "unresolved_reason": reason, "fields": f,
            "relations_checked": checked, "enriched_at": _now().isoformat(timespec="seconds")}


def _apply(c: Candidate, rec: dict) -> Candidate:
    """Attach the record; adopt only identifiers and classification fields the
    record establishes for THIS publication (never the snippet)."""
    extra = {**c.extra, "metadata": rec}
    update: dict = {"extra": extra}
    f = rec["fields"]
    if rec["status"] == "resolved":
        if not c.doi and f.get("doi"):
            update["doi"] = f["doi"]["value"]
        if not c.pmid and f.get("pmid"):
            update["pmid"] = f["pmid"]["value"]
        if f.get("pmcid") and not extra.get("pmcid"):
            extra["pmcid"] = f["pmcid"]["value"]
        # The ranker's existing classification inputs, from a documented record:
        # PubMed publication types (the same NLM labels esummary reports) and
        # the MEDLINE journal abbreviation (issuer series match on it).
        if f.get("pubtypes") and f["pubtypes"]["source"] == "pubmed_efetch" and not extra.get("pubtypes"):
            extra["pubtypes"] = list(f["pubtypes"]["value"])
        if not extra.get("journal"):
            j = f.get("journal_abbrev") or f.get("journal")
            if j:
                extra["journal"] = j["value"]
    return c.model_copy(update=update)


def enrich(candidates: list[Candidate], *, pubmed=None, crossref_http=None, openalex=None,
           cache: MetadataCache | None = None, limits: EnrichmentLimits | None = None) -> tuple[list[Candidate], EnrichmentReport]:
    """Enrich a (deduplicated) pool; return it re-deduplicated, with a report.

    ``pubmed`` is a ``PubMedClient`` (``_get_json`` / ``_http`` are reused);
    ``crossref_http`` an object with ``request(method, url, params=...)``
    (``HttpProvider``), or None to skip Crossref."""
    from wmed import netbudget
    from wmed.retrieval.candidates import dedupe

    limits = limits or EnrichmentLimits(enabled=True)
    cache = cache or MetadataCache(None, limits)
    report = EnrichmentReport(candidates_in=len(candidates))
    req = _Requests(limits.max_requests, report)
    pool = [c.normalized() for c in candidates]

    found: dict[str, tuple[dict, str]] = {}  # identity key -> (fields, source)
    negative: set[str] = set()
    eligible = [c for c in pool if _keys(c)]
    looked = eligible[: limits.max_candidates]
    for c in eligible[limits.max_candidates:]:
        report.budget_skipped.extend(_keys(c)[:1])
    for c in looked:
        for k in _keys(c):
            hit = cache.get(k)
            if hit is not None:
                if hit.get("negative"):
                    negative.add(k)
                else:
                    found[k] = (hit["fields"], f"cache:{hit.get('source')}")

    def missing_pmids() -> list[str]:
        return sorted({c.pmid for c in looked if c.pmid and f"pmid:{c.pmid}" not in found
                       and f"pmid:{c.pmid}" not in negative}, key=int)

    def efetch(pmids: list[str]) -> None:
        for i in range(0, len(pmids), EFETCH_BATCH):
            batch = pmids[i: i + EFETCH_BATCH]
            if pubmed is None or not req.allow("pubmed_efetch"):
                report.budget_skipped.extend(f"pmid:{p}" for p in batch if f"pmid:{p}" not in report.budget_skipped)
                continue
            try:
                resp = pubmed._http.request("POST", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
                                            data=pubmed._params(db="pubmed", id=",".join(batch), retmode="xml"))
                pubmed.requests_made += 1
                parsed = parse_pubmed_xml(resp.text)
            except netbudget.NetworkBudgetRefused as exc:
                report.request_failures.append(f"pubmed_efetch: network_budget_refused: {str(exc)[:120]}")
                report.budget_skipped.extend(f"pmid:{p}" for p in batch)
                continue
            except Exception as exc:  # noqa: BLE001 — recorded; candidates stay unresolved
                report.request_failures.append(f"pubmed_efetch: {type(exc).__name__}: {str(exc)[:120]}")
                continue
            for p in batch:
                if p in parsed:
                    found[f"pmid:{p}"] = (parsed[p], "pubmed_efetch")
                    cache.put(f"pmid:{p}", fields=parsed[p], source="pubmed_efetch")
                else:
                    negative.add(f"pmid:{p}")
                    cache.put(f"pmid:{p}", fields=None, source="pubmed_efetch", negative=True)

    # 1. PMIDs the pool already carries.
    efetch(missing_pmids())
    # 2. DOI-only works: batched [aid] search, accepted only on the record's own DOI.
    doi_only = sorted({c.doi for c in looked if c.doi and not c.pmid and f"doi:{c.doi}" not in found
                       and f"doi:{c.doi}" not in negative})
    doi_to_pmid: dict[str, str] = {}
    pmcid_to_pmid: dict[str, set[str]] = {}
    not_looked_up: set[str] = set()
    for i in range(0, len(doi_only), DOI_BATCH):
        batch = doi_only[i: i + DOI_BATCH]
        if pubmed is None or not req.allow("pubmed_esearch_doi"):
            report.budget_skipped.extend(f"doi:{d}" for d in batch)
            continue
        try:
            term = " OR ".join(f'"{d}"[aid]' for d in batch)
            data = pubmed._get_json("esearch.fcgi", db="pubmed", term=term, retmax=str(2 * len(batch)), retmode="json")
            pmids = [str(p) for p in (data.get("esearchresult") or {}).get("idlist") or []]
        except netbudget.NetworkBudgetRefused as exc:
            report.request_failures.append(f"pubmed_esearch_doi: network_budget_refused: {str(exc)[:120]}")
            report.budget_skipped.extend(f"doi:{d}" for d in batch)
            continue
        except Exception as exc:  # noqa: BLE001
            report.request_failures.append(f"pubmed_esearch_doi: {type(exc).__name__}: {str(exc)[:120]}")
            continue
        new = [p for p in pmids if f"pmid:{p}" not in found]
        efetch(sorted(set(new), key=int))
        by_doi: dict[str, list[str]] = {}
        for p in pmids:
            fields = (found.get(f"pmid:{p}") or ({}, ""))[0]
            d = (fields.get("doi") or {}).get("value")
            if d:
                by_doi.setdefault(d, []).append(p)
        for d in batch:
            hits = sorted(set(by_doi.get(d, [])))
            if len(hits) == 1:
                doi_to_pmid[d] = hits[0]
                found[f"doi:{d}"] = found[f"pmid:{hits[0]}"]
    # 2b. PMC article pages (a PMCID is not an identity, but it names one
    # PubMed record): batched [pmcid] search, accepted on the record's own PMCID.
    pmc_only = sorted({str(c.extra["pmcid"]).upper().removeprefix("PMC") for c in pool
                       if c.extra.get("pmcid") and not c.pmid and not c.doi})
    if len(pmc_only) > limits.max_candidates:
        report.budget_skipped.extend(f"pmcid:{p}" for p in pmc_only[limits.max_candidates:])
        pmc_only = pmc_only[: limits.max_candidates]
    open_pmc = []
    for p in pmc_only:
        hit = cache.get(f"pmcid:{p}")
        if hit is None:
            open_pmc.append(p)
        elif not hit.get("negative"):
            q = hit["fields"]["pmid"]
            pmcid_to_pmid[p] = {q}
            rec = cache.get(f"pmid:{q}")
            if rec is not None and not rec.get("negative"):
                found[f"pmid:{q}"] = (rec["fields"], f"cache:{rec.get('source')}")
            elif f"pmid:{q}" not in found:
                efetch([q])
    pmc_only = open_pmc
    for i in range(0, len(pmc_only), DOI_BATCH):
        batch = pmc_only[i: i + DOI_BATCH]
        if pubmed is None or not req.allow("pubmed_esearch_pmcid"):
            report.budget_skipped.extend(f"pmcid:{p}" for p in batch)
            continue
        try:
            data = pubmed._get_json("esearch.fcgi", db="pubmed", term=" OR ".join(f"PMC{p}[pmcid]" for p in batch),
                                    retmax=str(2 * len(batch)), retmode="json")
            pmids = [str(p) for p in (data.get("esearchresult") or {}).get("idlist") or []]
        except netbudget.NetworkBudgetRefused as exc:
            report.request_failures.append(f"pubmed_esearch_pmcid: network_budget_refused: {str(exc)[:120]}")
            report.budget_skipped.extend(f"pmcid:{p}" for p in batch)
            continue
        except Exception as exc:  # noqa: BLE001
            report.request_failures.append(f"pubmed_esearch_pmcid: {type(exc).__name__}: {str(exc)[:120]}")
            continue
        efetch(sorted({p for p in pmids if f"pmid:{p}" not in found}, key=int))
        for p in pmids:
            fields = (found.get(f"pmid:{p}") or ({}, ""))[0]
            pmc = (fields.get("pmcid") or {}).get("value")
            if pmc in batch:
                pmcid_to_pmid.setdefault(pmc, set()).add(p)
        for p in batch:
            hits = pmcid_to_pmid.get(p) or set()
            if len(hits) == 1:
                cache.put(f"pmcid:{p}", fields={"pmid": next(iter(hits))}, source="pubmed_esearch_pmcid")
            elif not hits:
                cache.put(f"pmcid:{p}", fields=None, source="pubmed_esearch_pmcid", negative=True)

    # 3. OpenAlex (batched) for DOIs PubMed's [aid] index did not map: a PMID
    # it reports is adopted only if PubMed's own record does not contradict
    # the DOI (the record may simply lack it); otherwise OpenAlex's fields.
    remaining = [d for d in doi_only if d not in doi_to_pmid]
    if openalex is not None and remaining:
        from wmed.retrieval.openalex import DOI_BATCH as OA_BATCH

        oa: dict = {}
        for i in range(0, len(remaining), OA_BATCH):  # one request slot per OpenAlex call
            chunk = remaining[i: i + OA_BATCH]
            if not req.allow("openalex_works"):
                report.budget_skipped.extend(f"doi:{d}" for d in chunk)
                continue
            try:
                oa.update(openalex.works_by_doi(chunk))
            except Exception as exc:  # noqa: BLE001 (incl. OpenAlexBudgetRefused, network refusal)
                report.request_failures.append(f"openalex_works: {type(exc).__name__}: {str(exc)[:120]}")
        if oa:
            via = {d: (f.get("pmid") or {}).get("value") for d, f in oa.items()}
            efetch(sorted({p for p in via.values() if p and f"pmid:{p}" not in found}, key=int))
            for d in remaining:
                if d not in oa:
                    continue
                p = via.get(d)
                rec = (found.get(f"pmid:{p}") or (None, ""))[0] if p else None
                rec_doi = (rec or {}).get("doi", {}).get("value") if rec else None
                if rec is not None and (rec_doi is None or rec_doi == d):
                    doi_to_pmid[d] = p
                    merged = dict(rec)
                    merged.setdefault("doi", oa[d]["doi"])
                    if "abstract" not in merged and "abstract" in oa[d]:
                        merged["abstract"] = oa[d]["abstract"]
                    merged["relations"] = {**rec.get("relations", {}), "value": [
                        *rec.get("relations", {}).get("value", []), *oa[d]["relations"]["value"]]}
                    found[f"doi:{d}"] = (merged, "pubmed_efetch+openalex")
                else:
                    # An OpenAlex PMID is adopted ONLY through the verified
                    # branch above; unverified (record missing, fetch skipped
                    # or failed) or contradicted, the DOI alone identifies it.
                    fields = dict(oa[d])
                    fields.pop("pmid", None)
                    if p:
                        why = (f"its PubMed record carries DOI {rec_doi}" if rec is not None
                               else "PubMed's record was not obtained")
                        fields["identity_note"] = {"value": f"OpenAlex links PMID {p}; {why}; PMID not adopted",
                                                   "source": "openalex", "kind": "bibliographic_service"}
                    found[f"doi:{d}"] = (fields, "openalex")
                cache.put(f"doi:{d}", fields=found[f"doi:{d}"][0], source=found[f"doi:{d}"][1])
            remaining = [d for d in remaining if f"doi:{d}" not in found]

    # 4. Crossref for DOIs neither PubMed nor OpenAlex resolved.
    if limits.crossref and crossref_http is not None:
        for i in range(0, len(remaining), DOI_BATCH):
            batch = remaining[i: i + DOI_BATCH]
            if not req.allow("crossref_works"):
                report.budget_skipped.extend(f"doi:{d}" for d in batch if f"doi:{d}" not in report.budget_skipped)
                continue
            try:
                resp = crossref_http.request("GET", "https://api.crossref.org/works",
                                             params={"filter": ",".join(f"doi:{d}" for d in batch),
                                                     "rows": str(len(batch))})
                parsed = parse_crossref_items((resp.json().get("message") or {}).get("items") or [])
            except netbudget.NetworkBudgetRefused as exc:
                report.request_failures.append(f"crossref_works: network_budget_refused: {str(exc)[:120]}")
                report.budget_skipped.extend(f"doi:{d}" for d in batch)
                continue
            except Exception as exc:  # noqa: BLE001
                report.request_failures.append(f"crossref_works: {type(exc).__name__}: {str(exc)[:120]}")
                continue
            for d in batch:
                if d in parsed:
                    found[f"doi:{d}"] = (parsed[d], "crossref")
                    cache.put(f"doi:{d}", fields=parsed[d], source="crossref")
                else:
                    negative.add(f"doi:{d}")
                    cache.put(f"doi:{d}", fields=None, source="crossref", negative=True)
    elif remaining:
        not_looked_up.update(f"doi:{d}" for d in remaining)

    skipped = set(report.budget_skipped)
    out: list[Candidate] = []
    resolved_pool = []
    for c in pool:
        pmc = str(c.extra.get("pmcid") or "").upper().removeprefix("PMC")
        hits = pmcid_to_pmid.get(pmc) if pmc and not (c.pmid or c.doi) else None
        if hits and len(hits) == 1:
            # The PMCID's own PubMed record: adopt its PMID (exact identifier).
            c = c.model_copy(update={"pmid": next(iter(hits))})
        resolved_pool.append(c)
    for c in resolved_pool:
        keys = _keys(c)
        checked: list[str] = []
        if not keys:
            out.append(_apply(c, _record("unresolved", "no_identifier", {}, checked, c)))
            continue
        if any(k in skipped for k in keys) and not any(k in found for k in keys):
            out.append(_apply(c, _record("unresolved", "budget_skipped", {}, checked, c)))
            continue
        if not c.pmid and c.doi in doi_to_pmid:
            c = c.model_copy(update={"pmid": doi_to_pmid[c.doi]})
        by_pmid = found.get(f"pmid:{c.pmid}") if c.pmid else None
        by_doi = found.get(f"doi:{c.doi}") if c.doi else None
        # A record merged from PubMed + OpenAlex for this DOI is the PubMed
        # record plus what OpenAlex added; prefer it to the bare PubMed one.
        hit = by_doi if (by_doi and by_doi[1].endswith("+openalex")) else (by_pmid or by_doi)
        if hit is None and c.extra.get("openalex_fields"):
            # An OpenAlex search result carries its own full record; its PMID
            # is not verified against PubMed here, so it is not adopted.
            fields = {k: v for k, v in c.extra["openalex_fields"].items() if k != "pmid"}
            hit = (fields, "openalex")
        if hit is None:
            reason = ("not_found" if any(k in negative for k in keys)
                      else "not_looked_up" if any(k in not_looked_up for k in keys) else "provider_failure")
            out.append(_apply(c, _record("unresolved", reason, {}, checked, c)))
            continue
        fields, source = hit
        rec_doi = (fields.get("doi") or {}).get("value")
        rec_pmid = (fields.get("pmid") or {}).get("value")
        conflict = (c.doi and rec_doi and normalize_doi(rec_doi) != c.doi) or (
            c.pmid and rec_pmid and normalize_pmid(rec_pmid) != c.pmid)
        if by_pmid and by_doi and by_pmid[0] is not by_doi[0]:
            other = (by_doi[0].get("pmid") or {}).get("value")
            conflict = conflict or bool(other and other != c.pmid)
        if conflict:
            out.append(_apply(c, _record("unresolved", "identifier_conflict", {}, checked, c)
                              | {"conflict": {"candidate": {"doi": c.doi, "pmid": c.pmid},
                                              "record": {"doi": rec_doi, "pmid": rec_pmid}}}))
            continue
        base = source.removeprefix("cache:")
        checked = {"pubmed_efetch": ["pubmed:CommentsCorrectionsList"],
                   "pubmed_efetch+openalex": ["pubmed:CommentsCorrectionsList", "openalex:is_retracted"],
                   "openalex": ["openalex:is_retracted"],
                   "crossref": ["crossref:update-to", "crossref:relation"]}.get(base, [])
        out.append(_apply(c, _record("resolved", None, fields, checked, c) | {"source": source}))
        report.resolved += 1
        report.from_cache += source.startswith("cache:")
    for c in out:
        r = c.extra["metadata"]
        if r["status"] != "resolved":
            report.unresolved[r["unresolved_reason"]] = report.unresolved.get(r["unresolved_reason"], 0) + 1
        elif "abstract" in r["fields"]:
            report.with_abstract += 1
    merged = dedupe(out)
    report.merged_after_enrichment = len(out) - len(merged)
    report.candidates_out = len(merged)
    report.budget_skipped = sorted(set(report.budget_skipped))
    return merged, report


def matching_text(c: Candidate) -> tuple[str, str]:
    """(text, basis) a relevance matcher should read: the canonical title and
    abstract from a resolved bibliographic record when one exists, otherwise
    the discovery title and the provider's search snippet (identified as
    such). Never generated prose."""
    rec = c.extra.get("metadata") or {}
    f = rec.get("fields") or {}
    if rec.get("status") == "resolved" and f.get("abstract"):
        title = (f.get("title") or {}).get("value") or c.title
        return f"{title} {f['abstract']['value']}", f"title+abstract ({f['abstract']['kind']})"
    if c.snippet:
        return f"{c.title} {c.snippet}", "title+search_snippet"
    return c.title, "title_only"
