"""Page-preserving text rendition of an operator-supplied book chapter PDF.

The stored-evidence extractor (``extract.py``) joins pages without markers, so
a passage found in a textbook chapter could not say which page it came from,
and a superscript citation marker read as a digit glued to the text ("to
43%.15"). This module renders ONE chapter of a typeset two-column book into
plain text that the existing local index can search unchanged, while keeping:

- a page marker line ``[[page pdf=N printed=M]]`` before each page's text
  (``locator()`` turns an offset back into a page);
- citation markers (superscript digits, read from the font's superscript
  flag, never guessed from digit position) as superscript characters in
  parentheses, e.g. ``⁽³⁶⁾``, which the search tokenizer ignores and the
  quote binder's NFKC normalisation reads as "(36)" (``cited_refs()``);
- section headings on their own lines (larger or non-body font), with the
  section path recorded per block;
- tables RECOVERED where the evidence allows (``table_recovery``): each
  value next to its column header, cells spanning a group kept at group
  level, notes attached, and the unmapped range-dash glyph ("20o30
  milligrams" in Tintinalli Table 216-4) read as an en dash only when its
  width says so. A table the finder cannot grid, or a cell with any other
  unmapped glyph, is withheld behind a placeholder marked ``requires
  page-image inspection``. The finder's raw cells are kept on the record.

Lines within a block are joined with spaces. Paragraph boundaries are the text layer's blocks: a paragraph that continues
across a column or page break stays split, and nothing here claims to know
otherwise. Pure functions over the PDF bytes; no I/O, no network.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

from wmed.evidence.table_recovery import cell_text, recover, render, unmapped_glyphs

_SUP = str.maketrans("0123456789,-–", "⁰¹²³⁴⁵⁶⁷⁸⁹˒⁻⁻")
_UNSUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹˒⁻", "0123456789,-")
_CITE_TEXT = re.compile(r"^\s*\d{1,3}(?:\s*[,\-–]\s*\d{1,3})*\s*$")
_CITE_TOKEN = re.compile(r"⁽([⁰¹²³⁴⁵⁶⁷⁸⁹˒⁻]+)⁾")
_PAGE_MARK = re.compile(r"\[\[page pdf=(\d+) printed=([^\]\s]+)\]\]")
# A glyph-name escape ("/g.alt") — but not a URL path ("http://www.dan.org"),
# whose slash follows another slash, a colon or a word character.
_GLYPH_ESCAPE = re.compile(r"(?<![/:\w.])/[A-Za-z]+\.[A-Za-z]+|/whwy\w+")
# Running headers: "1368 SECTION 16: Environmental Injuries" (verso) and
# "CHAPTER 214: Diving Disorders 1369" (recto). The page number is read from
# the header's shape, not from a fixed height: extracts are cropped
# differently (the header sits at y≈36 in one file and y≈55 in another).
_VERSO_HEADER = re.compile(r"^(\d{1,5})\s+SECTION\s+\d+\b")
_RECTO_HEADER = re.compile(r"^CHAPTER\s+\d+[A-Z]?:.*?\s(\d{1,5})$", re.DOTALL)
_TABLE_LABEL = re.compile(r"^\s*TABLE\s+(\d+[-–]\d+)\s*(.*)$", re.DOTALL)
_FIGURE_LABEL = re.compile(r"^\s*FIGURE\s+\d+[-–]\d+", re.DOTALL)
_SPACES = str.maketrans({" ": " ", " ": " ", " ": " ", "\xa0": " "})


@dataclass
class Block:
    kind: str  # heading | prose | figure_caption | table_placeholder | bibliography_note
    pdf_page: int  # 1-based
    printed_page: str | None
    section_path: list[str]
    start: int
    end: int
    cited_refs: list[int] = field(default_factory=list)


@dataclass
class TableRecord:
    label: str
    caption: str
    pdf_page: int
    printed_page: str | None
    bbox: tuple[float, float, float, float]
    notes: list[str]
    status: str = "requires_page_image_inspection"
    defects: list[str] = field(default_factory=list)
    method: str = ""
    repairs: int = 0
    unresolved: list[str] = field(default_factory=list)
    #: the finder's cells before any repair (kept beside the rendition)
    raw_rows: list = field(default_factory=list)


@dataclass
class ChapterRendition:
    text: str
    chapter: str
    title: str
    authors: list[str]
    pages: list[dict]  # [{"pdf_page": 1, "printed_page": "1376"}]
    blocks: list[Block]
    tables: list[TableRecord]
    bibliography_note: str | None
    diagnostics: dict


def expand_refs(spec: str) -> list[int]:
    """'21-23' -> [21, 22, 23]; '27,28' -> [27, 28]."""
    out: list[int] = []
    for part in re.split(r"\s*,\s*", spec.strip()):
        m = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", part)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            out.extend(range(lo, hi + 1) if 0 < hi - lo <= 20 else [lo, hi])
        elif part.isdigit():
            out.append(int(part))
    return out


def cited_refs(text: str) -> list[int]:
    """Citation numbers carried by rendition text, in order of appearance."""
    seen: list[int] = []
    for m in _CITE_TOKEN.finditer(text):
        for n in expand_refs(m.group(1).translate(_UNSUP)):
            if n not in seen:
                seen.append(n)
    return seen


def locator(text: str, start: int, end: int | None = None) -> str | None:
    """'PDF p.6 (printed p.1381)' for an offset range in a rendition, or None
    when the text carries no page markers (any other stored source)."""
    end = start if end is None else end
    marks = list(_PAGE_MARK.finditer(text))
    if not marks:
        return None
    before = [m for m in marks if m.start() <= start]
    first = before[-1] if before else marks[0]
    inside = [m for m in marks if start < m.start() < end]
    last = inside[-1] if inside else first
    if last is first:
        return f"PDF p.{first.group(1)} (printed p.{first.group(2)})"
    return (f"PDF pp.{first.group(1)}-{last.group(1)} "
            f"(printed pp.{first.group(2)}-{last.group(2)})")


def is_page_marker(line: str) -> bool:
    return bool(_PAGE_MARK.fullmatch(line.strip()))


def _family(font: str) -> str:
    return font.split("-")[0]


def _text_of(spans: list[dict]) -> str:
    return "".join(s["text"] for s in spans).translate(_SPACES)


def render_chapter(pdf_bytes: bytes, *, chapter: str, recover_tables: bool = True) -> ChapterRendition:
    """Render chapter ``chapter`` (e.g. "216") of a typeset chapter extract."""
    import pymupdf

    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    # The body font is the most common (family, size) by character count.
    counts: Counter = Counter()
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    counts[(_family(s["font"]), round(s["size"], 1))] += len(s["text"].strip())
    (body_family, body_size), _ = counts.most_common(1)[0]

    start_re = re.compile(rf"^\s*CHAPTER\s*{re.escape(chapter)}\s*$", re.DOTALL)
    parts: list[str] = []
    blocks: list[Block] = []
    tables: list[TableRecord] = []
    pages: list[dict] = []
    diag: Counter = Counter()
    unknown_glyphs: list[str] = []
    started = False
    ended: bool | None = False
    title, authors, bib_note = "", [], None
    byline_next = False
    section: list[str] = []
    stack: list[tuple[float, str]] = []
    pos = 0

    def emit(s: str) -> tuple[int, int]:
        nonlocal pos
        a = pos
        parts.append(s)
        pos += len(s)
        return a, pos

    for pno, page in enumerate(doc, 1):
        if ended:
            break
        mid = page.rect.width / 2
        raw = [b for b in page.get_text("dict")["blocks"] if b.get("type") == 0]
        # Running header (top) and printer's slug / footer (bottom).
        printed = None
        body: list[dict] = []
        for b in raw:
            t = _text_of([s for ln in b["lines"] for s in ln["spans"]]).strip()
            flat = " ".join(t.split())
            header = _VERSO_HEADER.match(flat) or _RECTO_HEADER.match(flat)
            if header and b["bbox"][3] < page.rect.height * 0.12:
                printed = header.group(1)
                diag["running_headers_removed"] += 1
                continue
            if b["bbox"][3] < 55 and re.search(r"^\d{1,5}\b|\b\d{1,5}$", t):
                # A header of another shape (kept from the first layout).
                printed = (re.search(r"^(\d{1,5})\b", t) or re.search(r"\b(\d{1,5})$", t)).group(1)
                diag["running_headers_removed"] += 1
                continue
            if b["bbox"][1] > page.rect.height - 40:
                diag["footer_lines_removed"] += 1
                continue
            body.append(b)
        # Table regions: the grid, its caption inside it, and notes directly below.
        regions = []
        fills = None
        glyphs = unmapped_glyphs(page)
        for tb in page.find_tables().tables:
            x0, y0, x1, y1 = tb.bbox
            regions.append([x0, y0, x1, y1, None, [], tb])
        for b in body:
            t = _text_of([s for ln in b["lines"] for s in ln["spans"]]).strip()
            m = _TABLE_LABEL.match(t)
            if m:
                bx = b["bbox"]
                reg = next((r for r in regions if abs(r[0] - bx[0]) < 15 and r[1] - 5 <= bx[1] <= r[3]), None)
                caption = m.group(2)
                if fills is None:
                    fills = [d["rect"] for d in page.get_drawings()
                             if d.get("fill") is not None and d["rect"].width > 50 and d["rect"].height > 4]
                # The shaded band that holds the label (and a wrapped caption).
                band = next((f for f in fills if abs(f.x0 - bx[0]) < 8 and f.y0 <= bx[1] + 3 and f.y1 >= bx[3] - 3),
                            None)
                if reg is None:
                    reg = [bx[0], bx[1], bx[2], bx[3], None, [], None]
                    regions.append(reg)
                    diag["table_label_without_grid"] += 1
                    # A table set in shaded boxes without ruled cells: the
                    # region is the chain of filled boxes starting at the
                    # label, so its cells cannot leak into the prose.
                    if band is not None:
                        x0, y0, x1, y1 = band.x0, band.y0, band.x1, band.y1
                        grew = True
                        while grew:
                            grew = False
                            for f in fills:
                                if abs(f.y0 - y1) <= 3 and f.y1 > y1 and f.x0 < x1 and f.x1 > x0:
                                    x0, x1, y1 = min(x0, f.x0), max(x1, f.x1), f.y1
                                    grew = True
                        reg[:4] = [x0, y0, x1, y1]
                        diag["table_boxes_without_grid"] += 1
                if band is not None:
                    # A caption that wraps continues on the next line of the
                    # label's own band (in the label block or the next one).
                    label_lines = b["lines"]
                    first_y = label_lines[0]["bbox"][3]
                    for c in body:
                        for ln in c["lines"]:
                            lb = ln["bbox"]
                            if lb[1] >= first_y - 1 \
                                    and band.y0 <= (lb[1] + lb[3]) / 2 <= band.y1 \
                                    and bx[0] + 30 < lb[0] and lb[2] <= band.x1 + 2:
                                caption += " " + _text_of(ln["spans"]).strip()
                reg[4] = (m.group(1).replace("–", "-"), " ".join(caption.split()))
        for reg in regions:  # notes: small non-body text right under the grid
            grew = True
            while grew:
                grew = False
                for b in body:
                    bx = b["bbox"]
                    sizes = {round(s["size"], 1) for ln in b["lines"] for s in ln["spans"] if s["text"].strip()}
                    if (0 <= bx[1] - reg[3] <= 14 and bx[0] < reg[2] and bx[2] > reg[0]
                            and sizes and max(sizes) < body_size - 0.4):
                        reg[3] = bx[3]
                        # The same glyph evidence as the cells ("score of 2o4").
                        reg[5].append(cell_text(page, bx, glyphs)[0])
                        grew = True

        def in_region(b, regions=regions):
            x0, y0, x1, y1 = b["bbox"]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            return next((r for r in regions if r[0] - 2 <= cx <= r[2] + 2 and r[1] - 2 <= cy <= r[3] + 2), None)

        # Reading order: full-width items split the page into bands; within a
        # band, the left column then the right column.
        items: list[tuple[str, dict | list]] = []
        for b in body:
            if in_region(b) is None:
                items.append(("block", b))
        for r in regions:
            items.append(("table", r))

        def col_of(bbox, mid=mid):
            x0, _, x1, _ = bbox
            if x1 <= mid + 12:
                return 0
            if x0 >= mid - 12:
                return 1
            return -1  # full width

        def bbox_of(it):
            return it[1]["bbox"] if it[0] == "block" else tuple(it[1][:4])

        full = sorted((it for it in items if col_of(bbox_of(it)) == -1), key=lambda it: bbox_of(it)[1])
        cols = [it for it in items if col_of(bbox_of(it)) != -1]
        ordered: list = []
        prev = -1.0
        for cut in [*full, None]:
            limit = bbox_of(cut)[1] if cut is not None else float("inf")
            band = [it for it in cols if prev <= bbox_of(it)[1] < limit]
            ordered.extend(sorted(band, key=lambda it: (col_of(bbox_of(it)), bbox_of(it)[1])))
            if cut is not None:
                ordered.append(cut)
                prev = bbox_of(cut)[1]

        if not started:
            # The chapter opens at its "CHAPTER <n>" label (the word and the
            # number may be separate blocks); earlier text on that page is
            # the previous chapter's ending.
            anchor = None
            for b in body:
                t = " ".join(_raw_lines(b).split())
                if start_re.match(t):
                    anchor = b
                elif t == "CHAPTER":
                    below = [c for c in body if c is not b and 0 <= c["bbox"][1] - b["bbox"][3] <= 12
                             and abs(c["bbox"][0] - b["bbox"][0]) < 10]
                    if any(" ".join(_raw_lines(c).split()) == chapter for c in below):
                        anchor = b
            if anchor is None:
                continue
            a_col, a_y = col_of(anchor["bbox"]), anchor["bbox"][1]
            keep = False
            kept = []
            for it in ordered:
                bb = bbox_of(it)
                if not keep and col_of(bb) == a_col and bb[1] >= a_y - 20:
                    keep = True
                if keep:
                    kept.append(it)
            label_texts = {"CHAPTER", chapter, f"CHAPTER {chapter}"}
            ordered = [it for it in kept if not (it[0] == "block" and " ".join(_raw_lines(it[1]).split()) in label_texts)]
            started = True
        page_marked = False
        for kind, it in ordered:
            if kind == "block":
                spans = [s for ln in it["lines"] for s in ln["spans"]]
                plain = _text_of(spans).strip()
            if not page_marked:
                pages.append({"pdf_page": pno, "printed_page": printed})
                emit(f"[[page pdf={pno} printed={printed or 'unknown'}]]\n")
                page_marked = True
            if kind == "table":
                x0, y0, x1, y1, lab, notes, grid = it
                label, caption = lab or ("unlabelled", "")
                defects = []
                grid_text = page.get_text("text", clip=pymupdf.Rect(x0, y0, x1, y1))
                if re.search(r"\d\s?o\s?\d", grid_text):
                    defects.append("range dash rendered as letter 'o' in the text layer (e.g. '20o30')")
                where = f"PDF p.{pno} (printed p.{printed or 'unknown'})"
                recovered = None
                if recover_tables and grid is not None:
                    try:
                        recovered = recover(page, grid, glyphs)
                    except Exception:  # noqa: BLE001 — a table that cannot be recovered stays withheld
                        recovered = None
                rec = TableRecord(label=label, caption=caption, pdf_page=pno, printed_page=printed,
                                  bbox=(round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)), notes=notes,
                                  defects=defects)
                if recovered is not None and recovered.rows:
                    rec.status = "recovered" if not recovered.unresolved else "recovered_with_withheld_cells"
                    rec.method = recovered.method
                    rec.repairs = recovered.repairs
                    rec.unresolved = [f"row {i + 1}: {h}" for i, h in recovered.unresolved]
                    rec.raw_rows = recovered.raw_rows
                    line = render(recovered, label=label, caption=caption, where=where, notes=notes)
                    kind_name = "table"
                else:
                    line = (f"[[table {label} · {caption} · {where} · "
                            "text not rendered: requires page-image inspection]]\n\n")
                    kind_name = "table_placeholder"
                tables.append(rec)
                a, e = emit(line)
                blocks.append(Block(kind_name, pno, printed, list(section), a, e, cited_refs(line)))
                continue
            # A text block.
            content = [s for s in spans if s["text"].strip()]
            fams = {_family(s["font"]) for s in content}
            sizes = [round(s["size"], 1) for s in content]
            if not title and plain and fams and body_family not in fams and not _TABLE_LABEL.match(plain):
                title = " ".join(plain.split())
                emit(f"# {title}\n\n")
                byline_next = True
                continue
            if byline_next:
                # The byline is the block right after the title: display
                # type no larger than the body, one author per line, initials
                # allowed ("Charlotte A. Sadler"), never an all-caps heading.
                byline_next = False
                names = [a.strip() for a in _raw_lines(it).split("\n") if a.strip()]
                if fams and body_family not in fams and max(sizes) <= body_size + 1.5 and names \
                        and not any(n.isupper() or ":" in n or len(n.split()) > 6 for n in names):
                    authors = names
                    continue
            if re.fullmatch(r"REFERENCES", plain.strip()):
                ended = None  # the heading; the note follows
                continue
            if ended is None:
                bib_note = " ".join(plain.split())
                a, e = emit(f"[[chapter references: {bib_note}]]\n")
                blocks.append(Block("bibliography_note", pno, printed, list(section), a, e))
                ended = True
                break
            if fams and body_family not in fams and max(sizes) > body_size + 0.5:
                # Nesting is relative: a heading closes every open heading
                # set in the same or a smaller size. Two headings in a row at
                # the same size are one heading broken over two blocks.
                size = max(round(sp["size"], 1) for sp in content if _family(sp["font"]) != "CartaStd") \
                    if any(_family(sp["font"]) != "CartaStd" for sp in content) else max(sizes)
                name = " ".join(re.sub(r"^[^\w(]+", "", plain).split())
                if blocks and blocks[-1].kind == "heading" and stack and stack[-1][0] == size \
                        and blocks[-1].end == pos:
                    merged = f"{stack[-1][1]} {name}".replace("/ ", "/")
                    parts[-1] = f"{'#' * (len(stack) + 1)} {merged}\n\n"
                    pos = blocks[-1].start + len(parts[-1])
                    stack[-1] = (size, merged)
                    blocks[-1].end = pos
                    blocks[-1].section_path = [n for _, n in stack]
                    section = [n for _, n in stack]
                    continue
                while stack and stack[-1][0] <= size:
                    stack.pop()
                stack.append((size, name))
                section = [n for _, n in stack]
                a, e = emit(f"{'#' * (len(stack) + 1)} {name}\n\n")
                blocks.append(Block("heading", pno, printed, list(section), a, e))
                continue
            if _FIGURE_LABEL.match(plain):
                a, e = emit(f"[figure caption] {' '.join(plain.split())}\n\n")
                blocks.append(Block("figure_caption", pno, printed, list(section), a, e))
                continue
            # Prose, with an optional run-in heading (a leading non-body span).
            out_lines: list[str] = []
            runin = []
            for li, ln in enumerate(it["lines"]):
                buf = []
                for si, s in enumerate(ln["spans"]):
                    txt = s["text"].translate(_SPACES)
                    if s["flags"] & 1 and _CITE_TEXT.match(txt):
                        buf.append("⁽" + re.sub(r"\s+", "", txt).translate(_SUP) + "⁾")
                        diag["citation_markers"] += 1
                        continue
                    if li == 0 and si == len(runin) and txt.strip() and _family(s["font"]) != body_family \
                            and abs(s["size"] - body_size) < 0.5:
                        runin.append(txt.strip())
                    buf.append(txt)
                out_lines.append("".join(buf))
            # Lines of one block join with a space: the local index treats a
            # newline as a sentence boundary, so a line-broken paragraph would
            # be searched and expanded line by line. A line-end hyphen stays
            # ("addi- tional"), as in every other stored PDF text; the quote
            # binder's normalisation already rejoins it.
            para = re.sub(r"[ \t]+", " ", " ".join(ln.strip() for ln in out_lines)).strip()
            unknown_glyphs.extend(_GLYPH_ESCAPE.findall(para))
            path = list(section)
            if runin:
                path = [*section, " ".join(" ".join(runin).split())]
            a, e = emit(para + "\n\n")
            blocks.append(Block("prose", pno, printed, path, a, e, cited_refs(para)))
    text = "".join(parts)
    diag = dict(diag)
    diag["unknown_glyph_escapes"] = sorted(set(unknown_glyphs))
    diag["chapter_found"] = started
    diag["body_font"] = f"{body_family} {body_size}"
    diag["tables_cut"] = len(tables)
    diag["tables_with_defects"] = sum(1 for t in tables if t.defects)
    diag["tables_recovered"] = sum(1 for t in tables if t.status.startswith("recovered"))
    diag["dash_glyph_repairs"] = sum(t.repairs for t in tables)
    return ChapterRendition(text=text, chapter=chapter, title=title, authors=authors, pages=pages, blocks=blocks,
                            tables=tables, bibliography_note=bib_note, diagnostics=diag)


def _raw_lines(block: dict) -> str:
    return "\n".join(_text_of(ln["spans"]).strip() for ln in block["lines"])
