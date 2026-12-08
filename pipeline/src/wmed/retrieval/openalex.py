"""OpenAlex adapter: batched bibliographic lookup and (optional) work search.

Usage-based API (help.openalex.org/access/pricing, checked 2026-10-01): every
key gets $1 of usage per day free, no payment method required; a singleton
lookup is free, a list/filter call $0.10 per 1000, a search $1 per 1000. Each
response reports its own charge (``x-ratelimit-cost-usd``) and what is left of
the day's budget (``x-ratelimit-remaining-usd``); this client records both and
refuses to send once the remaining FREE budget falls below ``min_free_usd``,
so it can never draw on prepaid credit. The key comes from
``OPENALEX_API_KEY`` and is never written to a log or an error message.

Fields carry provenance ``source="openalex"``, kind ``bibliographic_service``.
An abstract is rebuilt from OpenAlex's inverted index (its documented
representation); ``is_retracted`` is copied as a relation flag, and a False
value is "not flagged in OpenAlex", never proof of no retraction.
"""

from __future__ import annotations

import os

import httpx

from wmed.providers.base import HttpProvider, ProviderError
from wmed.retrieval.candidates import Candidate
from wmed.retrieval.ids import normalize_doi, normalize_pmid

BASE = "https://api.openalex.org"
SELECT = ("id,doi,title,ids,type,publication_date,primary_location,abstract_inverted_index,is_retracted,"
          "authorships")
DOI_BATCH = 50


class OpenAlexBudgetRefused(RuntimeError):
    """Not sent: the free daily budget is (nearly) used up."""


def abstract_from_index(index: dict | None) -> str:
    if not index:
        return ""
    pos: dict[int, str] = {}
    for word, places in index.items():
        for p in places:
            pos[int(p)] = word
    return " ".join(pos[i] for i in sorted(pos))


class OpenAlexClient:
    def __init__(self, api_key: str | None = None, transport: httpx.BaseTransport | None = None,
                 min_free_usd: float = 0.05):
        self._key = api_key if api_key is not None else os.environ.get("OPENALEX_API_KEY", "")
        self._http = HttpProvider("openalex", transport=transport, min_interval_s=0.11)
        self.min_free_usd = min_free_usd
        self.requests_made = 0
        self.cost_usd = 0.0
        self.remaining_usd: float | None = None

    @property
    def configured(self) -> bool:
        return bool(self._key)

    def close(self) -> None:
        self._http.close()

    def _get(self, path: str, params: dict) -> dict:
        if self.remaining_usd is not None and self.remaining_usd < self.min_free_usd:
            raise OpenAlexBudgetRefused(f"OpenAlex free daily budget nearly used (${self.remaining_usd:.4f} left)")
        try:
            resp = self._http.request("GET", f"{BASE}{path}", params={**params, "api_key": self._key})
        except ProviderError as exc:
            raise ProviderError(str(exc).replace(self._key, "<key>") if self._key else str(exc)) from None
        self.requests_made += 1
        try:
            self.cost_usd += float(resp.headers.get("x-ratelimit-cost-usd") or 0)
            if resp.headers.get("x-ratelimit-remaining-usd") is not None:
                self.remaining_usd = float(resp.headers["x-ratelimit-remaining-usd"])
        except ValueError:
            pass
        return resp.json()

    # -- lookup -------------------------------------------------------------------

    def works_by_doi(self, dois: list[str]) -> dict[str, dict]:
        """DOI -> fields, one filter call per <= 50 DOIs."""
        out: dict[str, dict] = {}
        norm = sorted({d for d in (normalize_doi(x) for x in dois) if d})
        for i in range(0, len(norm), DOI_BATCH):
            batch = norm[i: i + DOI_BATCH]
            data = self._get("/works", {"filter": "doi:" + "|".join(batch), "per_page": str(len(batch)),
                                        "select": SELECT})
            for w in data.get("results") or []:
                f = work_fields(w)
                d = (f.get("doi") or {}).get("value")
                if d in batch:
                    out[d] = f
        return out

    # -- search -------------------------------------------------------------------

    def search(self, query: str, per_page: int = 10) -> list[Candidate]:
        data = self._get("/works", {"search": query, "per_page": str(per_page), "select": SELECT})
        out = []
        for rank, w in enumerate(data.get("results") or [], start=1):
            f = work_fields(w)
            val = lambda k: (f.get(k) or {}).get("value")  # noqa: E731
            out.append(Candidate(
                provider="openalex", query=query, rank=rank, title=val("title") or "",
                url=val("landing_url") or (f"https://doi.org/{val('doi')}" if val("doi") else w.get("id")),
                published=val("published"), doi=val("doi"), pmid=val("pmid"),
                extra={"openalex_id": w.get("id"), "journal": val("journal") or "",
                       # Full record, so the shared enrichment stage needs no second lookup.
                       "openalex_fields": f}))
        return out


def work_fields(w: dict) -> dict:
    src, kind = "openalex", "bibliographic_service"

    def fld(v):
        return {"value": v, "source": src, "kind": kind}

    ids = w.get("ids") or {}
    loc = w.get("primary_location") or {}
    source = loc.get("source") or {}
    pmid = normalize_pmid(str(ids.get("pmid") or "").rstrip("/").rsplit("/", 1)[-1] or None)
    pmcid = str(ids.get("pmcid") or "").rstrip("/").rsplit("/", 1)[-1].upper().removeprefix("PMC") or None
    f = {
        "doi": fld(normalize_doi(w.get("doi"))),
        "pmid": fld(pmid),
        "pmcid": fld(pmcid),
        "title": fld(" ".join((w.get("title") or "").split())),
        "journal": fld(source.get("display_name") or ""),
        "issn": fld(sorted(set(source.get("issn") or []))),
        "published": fld(w.get("publication_date")),
        "openalex_type": fld(w.get("type")),
        "landing_url": fld(loc.get("landing_page_url")),
        "relations": fld([{"type": "openalex:is_retracted"}] if w.get("is_retracted") else []),
    }
    abstract = abstract_from_index(w.get("abstract_inverted_index"))
    if abstract:
        f["abstract"] = fld(abstract)
    return {k: v for k, v in f.items() if v["value"] not in (None, "", [])} | {"relations": f["relations"]}
