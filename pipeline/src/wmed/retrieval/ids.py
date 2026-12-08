"""Canonical identifier and URL normalization.

Deduplication correctness depends on these being strict: a DOI that arrives as
``https://doi.org/10.1016/J.WEM.2023.05.013`` and one that arrives as
``10.1016/j.wem.2023.05.013`` must normalize identically.
"""

from __future__ import annotations

import hashlib
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

_DOI_RE = re.compile(r"10\.\d{4,9}/\S+", re.IGNORECASE)
_TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid"}


def normalize_doi(raw: str | None) -> str | None:
    if not raw:
        return None
    text = raw.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/", "doi:"):
        if text.lower().startswith(prefix):
            text = text[len(prefix):]
            break
    match = _DOI_RE.search(text)
    if not match:
        return None
    return match.group(0).rstrip(".,;)").lower()


#: A DOI embedded in a publisher URL path. Publishers route articles as
#: /doi/full/10.x/y, /doi/pdf/10.x/y, /doi/abs/10.x/y, /article/10.x/y, and
#: doi.org/10.x/y. Anchoring on the "10." prefix catches all of them.
_URL_DOI_RE = re.compile(r"/(10\.\d{4,9}/[^?#]+)", re.IGNORECASE)

#: Path segments that are routing, not part of the DOI.
_URL_DOI_TRAILING = re.compile(r"/(full|pdf|abs|abstract|epdf|html)$", re.IGNORECASE)


def doi_from_url(url: str | None) -> str | None:
    """Recover a DOI that a URL carries but the provider did not report.

    Web search returns high-value journal articles as bare URLs. Without the
    DOI the retriever can only try to scrape the publisher page, which returns
    403 for exactly the paywalled mechanistic literature a gap search is for.
    With it, Crossref, Unpaywall and PubMed open up — a legal OA copy of the
    same article is often one lookup away. Found live 2026-08-28: every
    top-ranked candidate in the first gap search was blocked this way, each
    with its DOI sitting unread in the URL.
    """
    if not url:
        return None
    match = _URL_DOI_RE.search(url)
    if not match:
        return None
    candidate = match.group(1).rstrip("/")
    candidate = _URL_DOI_TRAILING.sub("", candidate)
    # A PDF route often appends the extension to the DOI itself.
    candidate = re.sub(r"\.pdf$", "", candidate, flags=re.IGNORECASE)
    return normalize_doi(candidate)


#: NCBI routes articles as pubmed.ncbi.nlm.nih.gov/<pmid> and
#: pmc.ncbi.nlm.nih.gov/articles/PMC<id> (older: /pmc/articles/PMC<id>).
_URL_PMID_RE = re.compile(
    r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)|europepmc\.org/(?:article|abstract)/MED/(\d+)", re.IGNORECASE
)
_URL_PMCID_RE = re.compile(r"ncbi\.nlm\.nih\.gov/(?:pmc/)?articles/PMC(\d+)", re.IGNORECASE)
#: Unpaywall and older links use the BARE numeric form
#: www.ncbi.nlm.nih.gov/pmc/articles/3948549 (issue #51 case 4b). Only the
#: /pmc/articles/ path on an NCBI host: a bare number elsewhere is not a PMCID.
_URL_PMCID_BARE_RE = re.compile(r"ncbi\.nlm\.nih\.gov/pmc/articles/(\d+)(?:[/?#]|$)", re.IGNORECASE)
_EUROPEPMC_PMCID_RE = re.compile(r"europepmc\.org/(?:abstract/pmc|article/pmc|articles?)/PMC(\d+)", re.IGNORECASE)


def pmid_from_url(url: str | None) -> str | None:
    if not url:
        return None
    m = _URL_PMID_RE.search(url)
    return (m.group(1) or m.group(2)) if m else None


def pmcid_from_url(url: str | None, *, accept_bare: bool = False) -> str | None:
    """Recover a PMC id so retrieval can take the full-text XML path.

    PMC is the largest source of legal open-access full text in biomedicine,
    and a gap search hits it constantly. Without the id, retrieval scrapes the
    HTML page — which returns a bot challenge, or at best a partial article —
    when clean full text was one API call away. Found live 2026-08-28: a PMC
    article was frozen as a scraped web page.
    """
    if not url:
        return None
    m = _URL_PMCID_RE.search(url)
    if m:
        return m.group(1)
    if accept_bare:
        # ``accept_bare`` (issue #51; default False keeps the discovery path
        # unchanged) also reads the bare-numeric NCBI form and Europe PMC.
        m = _URL_PMCID_BARE_RE.search(url) or _EUROPEPMC_PMCID_RE.search(url)
        return m.group(1) if m else None
    return None


def normalize_pmid(raw: str | int | None) -> str | None:
    if raw is None:
        return None
    digits = re.sub(r"\D", "", str(raw))
    return digits or None


def canonical_url(raw: str | None) -> str | None:
    """Lowercase host, drop fragment and tracking params, strip trailing slash."""
    if not raw:
        return None
    try:
        parts = urlsplit(raw.strip())
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return None
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query) if k not in _TRACKING_PARAMS])
    path = parts.path.rstrip("/") or ""
    return urlunsplit(("https", parts.netloc.lower(), path, query, ""))


def content_hash(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def source_id_for(doi: str | None, pmid: str | None, url: str | None) -> str:
    """Deterministic, filesystem-safe id for the evidence store."""
    if doi:
        return "doi-" + re.sub(r"[^a-z0-9]+", "-", doi).strip("-")
    if pmid:
        return f"pmid-{pmid}"
    if url:
        return "web-" + hashlib.sha256(url.encode()).hexdigest()[:12]
    raise ValueError("candidate has no identifier at all")
