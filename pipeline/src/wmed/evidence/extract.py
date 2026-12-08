"""Plain-text extraction from stored source content (stdlib only).

HTML is reduced to readable text for the researcher's context window; PDFs and
unknown binaries yield nothing here (a future extractor can add them) rather
than shipping garbage bytes into a medical prompt.

Tables are rendered cell by cell (backlog item 1). Before 2026-09-11 a
``<tr>`` was a block and a ``<td>`` was nothing, so ``<td>Ciprofloxacin</td>
<td>750 mg</td>`` came out as ``Ciprofloxacin750 mg`` — the drug and its dose
fused into a token that occurs in no claim and satisfies no numeric check.
Every number in every table was invisible to the matcher, which is what
rejected a travelers'-diarrhea research packet.

Units declared once in a column header (item 2) are handled separately, by
``wmed.evidence.tables``: the rendition stays verbatim and a labelled derived
index carries the header pairings, so "the source says 0.16" and "we inferred
that 0.16 is minutes" never become the same statement.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
from html.parser import HTMLParser
from pathlib import Path

from pydantic import BaseModel, Field

_SKIP_TAGS = {"script", "style", "noscript", "head", "nav", "footer", "svg", "form"}
_BLOCK_TAGS = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article",
               "table", "caption", "thead", "tbody", "blockquote"}


class _TextExtractor(HTMLParser):
    """Document text with table cell and row boundaries preserved.

    Cells buffer their own content so nested markup (``<em>``, links, line
    breaks) collapses inside the cell rather than leaking across its
    boundary, and an in-cell reference superscript is dropped before it can
    sit next to a dose.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip_depth = 0
        self._cell: list[str] | None = None
        self._row: list[str] | None = None
        self._sup = 0

    def handle_starttag(self, tag, attrs):
        if tag in _SKIP_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth:
            return
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th"):
            self._cell = []
        elif tag == "sup":
            self._sup += 1
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")
        elif tag in _BLOCK_TAGS and self._cell is None:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in _SKIP_TAGS:
            if self._skip_depth:
                self._skip_depth -= 1
            return
        if self._skip_depth:
            return
        if tag in ("td", "th"):
            if self._cell is not None:
                cell = re.sub(r"\s+", " ", "".join(self._cell)).strip()
                if self._row is not None:
                    self._row.append(cell)
                elif cell:  # a cell outside any row still owes its text
                    self.parts.append("\n" + cell + "\n")
                self._cell = None
        elif tag == "tr":
            if self._row is not None:
                if any(self._row):
                    self.parts.append("\n" + " | ".join(self._row) + "\n")
                self._row = None
        elif tag == "sup":
            self._sup = max(0, self._sup - 1)
        elif tag in _BLOCK_TAGS and self._cell is None:
            self.parts.append("\n")

    def handle_data(self, data):
        if self._skip_depth or not data.strip():
            return
        if self._cell is not None:
            # Reference apparatus inside a cell ("Azithromycin<sup>2,3</sup>")
            # would read as the quantities 2 and 3 beside the dose.
            if self._sup and re.fullmatch(r"[\d,\s\u2013\u2014-]+|[a-z]", data.strip()):
                return
            self._cell.append(data)
        else:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    text = "".join(parser.parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


class SourceText(BaseModel):
    """One stored file's text, plus what could only be derived from it.

    ``text`` is the source's own words — the only thing an excerpt may quote
    and the only thing a claim may cite verbatim. ``derived_index`` is our
    inference about table layout, labelled as such. Keeping them in separate
    fields is what stops a derived line from being presented as a quotation.
    """

    text: str = ""
    derived_index: str = ""
    diagnostics: dict = Field(default_factory=dict)


def extract_source_text(content: bytes, content_file: str | None, *, pdf_tables: bool = True) -> SourceText:
    """``extract_text`` plus table structure and extraction diagnostics.

    HTML and JATS XML tables are read from the markup. For a PDF, table
    structure comes from the optional layout extractor (PyMuPDF
    ``find_tables``), bounded by ``PDF_TABLE_MAX_PAGES``; when it is absent or
    finds no structure the diagnostics say so, and no unit is derived — an
    unestablished layout stays unestablished rather than being guessed.
    """
    import hashlib

    from wmed.evidence.quantity import EXTRACTION_VERSION
    from wmed.evidence.tables import derived_unit_index, parse_tables, table_quantities

    text = extract_text(content, content_file) or ""
    out = SourceText(text=text)
    name = content_file or ""
    sha = hashlib.sha256(content).hexdigest()
    cached = _cached_derivation(sha, name)
    if cached is not None:
        out.derived_index, out.diagnostics = cached
        return out
    tables = None
    layout = None
    if name.endswith((".html", ".htm", ".xml")):
        tables = parse_tables(content.decode("utf-8", errors="replace"))
        layout = "markup"
    elif name.endswith(".pdf") and pdf_tables:
        tables, layout = pdf_tables_from(content)
    if tables is None:
        out.diagnostics = {"extraction_version": EXTRACTION_VERSION, "table_layout": layout or "not_attempted"}
        _store_derivation(sha, name, out)
        return out
    out.derived_index = derived_unit_index(tables, sha)
    quantities, qdiag = table_quantities(tables, sha)
    out.diagnostics = {
        "extraction_version": EXTRACTION_VERSION,
        "artifact_sha256": sha,
        "table_layout": layout,
        "tables": len(tables),
        "table_rows": sum(len(t.rows) for t in tables),
        "table_notes": sum(len(t.notes) for t in tables),
        "header_unit_columns": sum(1 for t in tables for u in t.column_units if u),
        "row_unit_rows": sum(1 for t in tables for u in t.row_units if u),
        "note_unit_declarations": qdiag["note_unit_declarations"],
        "derived_unit_cells": out.derived_index.count("\n") if out.derived_index else 0,
        "quantities": len(quantities),
        "quantities_without_unit": sum(1 for q in quantities if not q.unit),
        "unresolved_note_units": qdiag["unresolved_note_units"],
        "unit_conflicts": qdiag["unit_conflicts"],
    }
    _store_derivation(sha, name, out)
    return out


def _derivation_cache_dir() -> Path | None:
    """``<repo>/.cache/extraction`` when a repo root is findable, else None.

    The PDF table finder costs seconds per large file and every stage's
    corpus build calls this for every source; the derivation is a pure
    function of the bytes and the extraction version, so it is memoised on
    disk keyed by both. A cache miss or an unwritable directory just
    recomputes — the cache never changes a result.
    """
    override = os.environ.get("WMED_EXTRACTION_CACHE")
    if override == "off":
        return None
    try:
        if override:
            d = Path(override)
        else:
            from wmed.paths import find_root

            d = find_root() / ".cache" / "extraction"
        d.mkdir(parents=True, exist_ok=True)
        return d
    except Exception:  # noqa: BLE001 — no cache is always acceptable
        return None


def _cached_derivation(sha: str, name: str) -> tuple[str, dict] | None:
    from wmed.evidence.quantity import EXTRACTION_VERSION

    d = _derivation_cache_dir()
    if d is None:
        return None
    f = d / f"{sha}.{EXTRACTION_VERSION}.json"
    if not f.is_file():
        return None
    try:
        data = json.loads(f.read_text())
    except (OSError, ValueError):
        return None
    if data.get("content_file_suffix") != Path(name).suffix:
        return None
    return data.get("derived_index", ""), data.get("diagnostics", {})


def _store_derivation(sha: str, name: str, out: SourceText) -> None:
    from wmed.evidence.quantity import EXTRACTION_VERSION

    d = _derivation_cache_dir()
    if d is None:
        return
    try:
        from wmed.ioutil import atomic_write_text

        atomic_write_text(d / f"{sha}.{EXTRACTION_VERSION}.json", json.dumps({
            "content_file_suffix": Path(name).suffix, "derived_index": out.derived_index,
            "diagnostics": out.diagnostics,
        }))
    except Exception:  # noqa: BLE001
        return


#: Bounds for the optional PDF layout extractor: a whole guideline is well
#: under this; a 400-page manual is read only this far for tables.
PDF_TABLE_MAX_PAGES = 120
PDF_TABLE_MAX_TABLES = 60


def pdf_tables_from(content: bytes) -> tuple[list | None, str]:
    """``(tables, layout)`` for a PDF through PyMuPDF's table finder.

    Returns ``(None, reason)`` when the extractor is unavailable or cannot
    read the file, and ``([], "pymupdf_find_tables")`` when it ran and found
    no table. Never raises: a table finder that fails must not fail retrieval.
    """
    try:
        import pymupdf  # optional (AGPL / commercial); never a hard dependency
    except ImportError:
        return None, "pdf_table_extractor_unavailable"
    from wmed.evidence.tables import SourceTable, header_unit

    tables: list[SourceTable] = []
    try:
        with pymupdf.open(stream=content, filetype="pdf") as doc:
            for page_no, page in enumerate(doc):
                if page_no >= PDF_TABLE_MAX_PAGES or len(tables) >= PDF_TABLE_MAX_TABLES:
                    break
                try:
                    # PyMuPDF prints an advertisement for its layout package
                    # on the first call; a library must not write to a
                    # pipeline's stdout.
                    with contextlib.redirect_stdout(io.StringIO()):
                        found = page.find_tables()
                except Exception:  # noqa: BLE001 — one page's layout must not stop the rest
                    continue
                for tab in found.tables:
                    try:
                        cells = tab.extract()
                    except Exception:  # noqa: BLE001
                        continue
                    rows = [[(c or "").replace("\n", " ").strip() for c in row] for row in cells]
                    rows = [r for r in rows if any(r)]
                    if len(rows) < 2:
                        continue
                    names = [(n or "").replace("\n", " ").strip() for n in getattr(tab.header, "names", [])]
                    external = bool(getattr(tab.header, "external", False))
                    headers = names if any(names) else rows[0]
                    body = rows if (external and any(names)) else rows[1:]
                    width = max(len(headers), *(len(r) for r in body)) if body else len(headers)
                    headers = (headers + [""] * width)[:width]
                    body = [(r + [""] * width)[:width] for r in body]
                    tables.append(SourceTable(
                        index=len(tables), label=f"page {page_no + 1} table {len(tables) + 1}",
                        column_headers=headers, column_units=[header_unit(h) for h in headers],
                        rows=body, row_sections=[""] * len(body),
                    ))
    except Exception as exc:  # noqa: BLE001 — a corrupt PDF must not crash extraction
        return None, f"pdf_table_extractor_failed:{type(exc).__name__}"
    return tables, "pymupdf_find_tables"


def pypdf_text(content: bytes) -> str | None:
    """The primary reading: pypdf. None when unreadable or image-only."""
    import io

    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(content))
        pages = [(page.extract_text() or "") for page in reader.pages]
    except Exception:  # noqa: BLE001 — a corrupt PDF must not crash retrieval
        return None
    text = re.sub(r"\n\s*\n+", "\n\n", "\n".join(pages)).strip()
    return text or None


def pdf_to_text(content: bytes) -> str | None:
    """Extract text from a PDF, falling back only when the primary fails.

    pypdf is the primary reading and stays the reading for every PDF it
    handles, so no stored source's text changes (backlog item 3). A second
    extractor is consulted ONLY when pypdf produced nothing, or produced text
    whose damage makes its numbers unreliable — a comparator rendered as
    ``/C14``, a unit split by a space. The choice between them is made on
    assessed damage, never on the two agreeing: two extractors failing
    identically is precisely the case that put a direction-less threshold
    into a lightning draft.

    When BOTH readings are damaged the primary is kept and the diagnostics
    say so; nothing here invents a comparator or a dose.
    """
    text, _ = pdf_to_text_diagnosed(content)
    return text


def pdf_to_text_diagnosed(content: bytes) -> tuple[str | None, dict]:
    """``(text, diagnostics)`` — the same choice, with its reasoning."""
    from wmed.evidence.pdf_quality import assess, better_of

    primary = pypdf_text(content)
    quality = assess(primary)
    diagnostics: dict = {
        "extractor": "pypdf",
        "chars": quality.chars,
        "problems": [p.model_dump(mode="json") for p in quality.problems],
        "numbers_unreliable": quality.numbers_unreliable,
        "fallback_used": False,
        "reason": "primary reading kept",
    }
    if primary and not quality.numbers_unreliable:
        return primary, diagnostics

    secondary, why = alternate_pdf_text(content)
    if secondary is None:
        diagnostics["reason"] = f"no usable second reading: {why}"
        return primary, diagnostics
    chosen, reason = better_of(primary, secondary)
    diagnostics["reason"] = reason
    if chosen is not None and chosen is secondary:
        sq = assess(secondary)
        diagnostics.update(
            {
                "extractor": "pymupdf",
                "fallback_used": True,
                "chars": sq.chars,
                "problems": [p.model_dump(mode="json") for p in sq.problems],
                "numbers_unreliable": sq.numbers_unreliable,
            }
        )
    return chosen, diagnostics


def alternate_pdf_text(content: bytes) -> tuple[str | None, str]:
    """A second reading of a PDF, or the reason there is not one.

    Delegates to the comparator's resolver, which keeps PyMuPDF strictly
    OPTIONAL: it is dual-licensed AGPL-3.0 / Artifex commercial, so it is
    never added to this project's dependencies. Absent, the fallback simply
    does not exist and the diagnostics say so — a missing capability, not
    evidence that a source is sound.
    """
    from wmed.evidence.comparator import alternate_pdf_text as _alt

    return _alt(content)


def extract_text(content: bytes, content_file: str | None) -> str | None:
    """Best-effort text for one stored evidence file; None if not extractable."""
    name = content_file or ""
    if name.endswith((".html", ".htm", ".xml")):
        # JATS XML from PMC extracts acceptably through the same tag stripper.
        return html_to_text(content.decode("utf-8", errors="replace"))
    if name.endswith((".txt", ".md", ".json")):
        return content.decode("utf-8", errors="replace")
    if name.endswith(".pdf"):
        return pdf_to_text(content)
    return None
