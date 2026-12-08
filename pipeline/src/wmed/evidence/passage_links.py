"""Passage-level evidence links (Stage D, 2026-10-12): where a stored source says what a claim cites.

A `PassageLink` is a derived, versioned ENGINEERING record that locates a passage in one stored artifact of one
source. It holds:

- the artifact and its content hash;
- the PDF page index AND the printed page;
- section, table, row and column headers, and footnotes;
- verbatim start and end anchors.

`verify_link` re-locates the passage mechanically and FAILS VISIBLY. A missing artifact, hash drift, an anchor that is
absent or occurs more than once without an explicit occurrence, and a table link without its headers each produce a
distinct status, never a silent pass.

A located passage is not an approved claim. `support_status` is always "not_adjudicated" here: source support is a
physician judgement, recorded elsewhere. Nothing in this module sets `NumericClaim.verified`, recommendation status,
physician decisions or acceptance fields, and no publication module imports it (pinned by test).

Text normalisation is whitespace collapsing only, so anchors are verbatim. PDF text is PyMuPDF page text
(`pymupdf`, imported lazily as elsewhere in `wmed.evidence`): hyphenation and ligatures stay as extracted.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

LINKS_VERSION = "passage-links-v1"

Representation = Literal["pdf_page_text", "stored_text", "stored_html_text"]
LocationStatus = Literal["located", "ambiguous", "anchor_not_found", "artifact_missing", "hash_drift",
                         "metadata_mismatch", "table_context_missing", "page_unavailable", "printed_page_mismatch",
                         "excerpt_missing", "context_drift"]
#: An anchor shorter than this cannot locate a passage on its own (independent review of e7a6888f).
MIN_ANCHOR = 8
#: The wider context must begin within this many characters of the excerpt, before or after it.
CONTEXT_WINDOW = 2500


class Locator(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pdf_page_index: int | None = Field(default=None, ge=0)  # 0-based index into the stored PDF
    printed_page: str | None = None    # the page number printed on that page ("4S")
    section: str | None = None
    table: str | None = None
    columns: list[str] = Field(default_factory=list)
    row: str | None = None
    footnotes: list[str] = Field(default_factory=list)


class PassageLink(BaseModel):
    """One located passage in one stored artifact. Derived and versioned; historical packets are never edited."""

    model_config = ConfigDict(extra="forbid")

    link_id: str
    version: str = LINKS_VERSION
    topic: str
    claim_id: str
    source_id: str
    artifact: str                       # file name inside knowledge/evidence/<source_id>/
    artifact_sha256: str                # "sha256:<hex>" of that file
    representation: Representation
    locator: Locator
    start_anchor: str                   # verbatim, after whitespace collapsing
    end_anchor: str
    occurrence: int | None = None       # 1-based; required when the start anchor occurs more than once
    excerpt: str = ""                   # the expected passage, start through end anchor (required to verify)
    context_start_anchor: str | None = None   # optional wider context needed for meaning (a footnote, a qualifier)
    context_end_anchor: str | None = None
    context: str = ""                   # the expected context text, when context anchors are set
    extraction_method: str
    #: How a table's structure was read: a rendered page inspected by eye, or the header row and footnote attachment
    #: read from a stored text/HTML rendition (no rendered page exists for it), or still pending.
    table_inspection: Literal["not_applicable", "rendered_page_inspected", "headers_read_from_stored_text",
                              "pending"] = "not_applicable"
    table_inspection_note: str = ""
    support_status: Literal["not_adjudicated"] = "not_adjudicated"
    notes: str = ""

    @model_validator(mode="after")
    def _well_formed(self) -> PassageLink:
        for name in ("start_anchor", "end_anchor", "context_start_anchor", "context_end_anchor"):
            value = getattr(self, name)
            if value is not None and len(normalise(value)) < MIN_ANCHOR:
                raise ValueError(f"{name} must hold at least {MIN_ANCHOR} characters")
        if (self.context_start_anchor is None) != (self.context_end_anchor is None):
            raise ValueError("context anchors come as a pair")
        if self.locator.table and self.table_inspection == "not_applicable":
            raise ValueError("a table link states how its structure was inspected")
        return self


class LinkResult(BaseModel):
    link_id: str
    status: LocationStatus
    detail: str = ""
    start: int | None = None            # offsets into the normalised artifact text
    end: int | None = None
    excerpt: str = ""
    context: str = ""
    occurrences: int = 0


def normalise(text: str) -> str:
    return " ".join(text.split())


def sha256_of(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def pdf_page_text(path: Path, index: int) -> str:
    import pymupdf

    with pymupdf.open(path) as doc:
        return doc[index].get_text()


def _occurrences(text: str, needle: str) -> list[int]:
    out, at = [], text.find(needle)
    while at != -1:
        out.append(at)
        at = text.find(needle, at + 1)
    return out


def verify_link(link: PassageLink, evidence_root: Path,
                page_text: Callable[[Path, int], str] = pdf_page_text, *, discover: bool = False) -> LinkResult:
    """Re-locate `link` in its stored artifact under `evidence_root`; every failure is a named status.

    A link verifies only against its RECORDED excerpt (and context). `discover=True` is for building a record: the
    passage is located and returned, and the caller records it only if the status is `located`."""
    r = lambda status, detail="", **kw: LinkResult(link_id=link.link_id, status=status, detail=detail, **kw)
    if link.locator.table and not (link.locator.columns and link.locator.row):
        return r("table_context_missing", "a table link needs its column headers and row")
    if not discover and not link.excerpt:
        return r("excerpt_missing", "a link verifies only against its recorded excerpt")
    folder = evidence_root / link.source_id
    artifact = folder / link.artifact
    if not artifact.is_file():
        return r("artifact_missing", f"{artifact} is not present")
    digest = sha256_of(artifact)
    if digest != link.artifact_sha256:
        return r("hash_drift", f"{link.artifact}: {digest} != recorded {link.artifact_sha256}")
    meta_file = folder / "metadata.json"
    if link.artifact in ("source.pdf", "source.txt") and meta_file.is_file():
        try:
            recorded = json.loads(meta_file.read_text()).get("content_hash")
        except (ValueError, AttributeError) as exc:
            return r("metadata_mismatch", f"evidence metadata unreadable: {exc}")
        if recorded and recorded != digest:
            return r("metadata_mismatch", f"evidence metadata content_hash {recorded} != {digest}")
    if link.representation == "pdf_page_text":
        if link.locator.pdf_page_index is None:
            return r("page_unavailable", "a PDF link needs pdf_page_index")
        try:
            raw = page_text(artifact, link.locator.pdf_page_index)
        except Exception as exc:  # noqa: BLE001 - any extraction failure is a visible status, never a pass
            return r("page_unavailable", f"page {link.locator.pdf_page_index}: {type(exc).__name__}: {exc}")
        if link.locator.printed_page and not re.search(rf"(?<![\w]){re.escape(link.locator.printed_page)}(?![\w])",
                                                       raw):
            return r("printed_page_mismatch", f"page {link.locator.pdf_page_index} does not carry the printed page "
                                              f"{link.locator.printed_page!r}")
        text = normalise(raw)
    else:
        text = normalise(artifact.read_text(errors="replace"))
    start_anchor, end_anchor = normalise(link.start_anchor), normalise(link.end_anchor)
    starts = _occurrences(text, start_anchor)
    if not starts:
        return r("anchor_not_found", f"start anchor not found: {link.start_anchor[:60]!r}")
    if link.occurrence is None and len(starts) > 1:
        return r("ambiguous", f"start anchor occurs {len(starts)} times and no occurrence is recorded",
                 occurrences=len(starts))
    if link.occurrence is not None and not 1 <= link.occurrence <= len(starts):
        return r("anchor_not_found", f"occurrence {link.occurrence} of {len(starts)}", occurrences=len(starts))
    a = starts[(link.occurrence or 1) - 1]
    if start_anchor.endswith(end_anchor):
        b = a + len(start_anchor)  # explicit: the passage is the start anchor itself
    else:
        b = text.find(end_anchor, a + len(start_anchor))
        if b == -1:
            return r("anchor_not_found", f"end anchor not found after the start: {link.end_anchor[:60]!r}",
                     occurrences=len(starts))
        b += len(end_anchor)
    excerpt = text[a:b]
    if not discover and normalise(link.excerpt) != excerpt:
        return r("anchor_not_found", "the anchors now enclose a different passage than the recorded excerpt",
                 start=a, end=b, excerpt=excerpt, occurrences=len(starts))
    context = ""
    if link.context_start_anchor and link.context_end_anchor:
        cs = _occurrences(text, normalise(link.context_start_anchor))
        if len(cs) != 1:
            return r("ambiguous" if cs else "anchor_not_found",
                     f"context anchor occurs {len(cs)} times", start=a, end=b, excerpt=excerpt,
                     occurrences=len(starts))
        if abs(cs[0] - a) > CONTEXT_WINDOW:
            return r("context_drift", f"the context starts {abs(cs[0] - a)} characters from the excerpt",
                     start=a, end=b, excerpt=excerpt, occurrences=len(starts))
        context_end = normalise(link.context_end_anchor)
        ce = text.find(context_end, cs[0])
        if ce == -1:
            return r("anchor_not_found", "context end anchor not found", start=a, end=b, excerpt=excerpt)
        context = text[cs[0]:ce + len(context_end)]
        if not discover and normalise(link.context) != context:
            return r("context_drift", "the context anchors now enclose a different text than the recorded context",
                     start=a, end=b, excerpt=excerpt, context=context, occurrences=len(starts))
    return r("located", start=a, end=b, excerpt=excerpt, context=context, occurrences=len(starts))


def load_links(path: Path) -> list[PassageLink]:
    doc = json.loads(path.read_text())
    if doc.get("version") != LINKS_VERSION:
        raise ValueError(f"{path}: version {doc.get('version')!r}, expected {LINKS_VERSION!r}")
    links = [PassageLink.model_validate(x) for x in doc["links"]]
    ids = [x.link_id for x in links]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{path}: duplicate link_id")
    return links
