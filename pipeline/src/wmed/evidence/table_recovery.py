"""Recover a typeset table's cells with their headers, without guessing.

Used by :mod:`wmed.evidence.page_rendition` for the tables it would
otherwise withhold. Reuses PyMuPDF's table finder (the same one
``extract.pdf_tables_from`` uses) for the grid, and rebuilds each cell's
text from positioned characters so a subscript stays with its word.

The one text-layer repair it makes is narrow and evidenced. Some typeset
tables draw the range dash with a glyph that has NO Unicode mapping; text
extraction then shows a substitute letter ("20o30 milligrams", Tintinalli
2020 Table 216-4). A character is repaired to an en dash only when the
glyph tracer reports it as unmapped (U+FFFD) AND its advance is an en dash's
width (0.5 em ± 0.02). A real letter "o" is never touched. Any other
unmapped glyph leaves its cell UNRESOLVED: the cell is withheld and the
rest of the table kept.

Row association comes from the finder's cell geometry: a cell it reports as
ABSENT is covered by a merged cell above it; an empty cell that is present
is a ruled cell of its own. A merged first-column cell continues the group
above (an agent spanning several rows); a merged cell in another column is
recorded once, naming every row it spans, and never copied into one row.
The raw extraction is returned beside the rendition.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from itertools import pairwise

EN_DASH_EM, EN_DASH_TOLERANCE = 0.5, 0.02
_TABLE_CAPTION = re.compile(r"^\s*TABLE\s+\d+[-–]\d+", re.IGNORECASE)


@dataclass
class RecoveredTable:
    label: str
    caption: str
    headers: list[str]
    #: one dict per body row: {header: text}; withheld cells are absent
    rows: list[dict[str, str]]
    #: merged cells covering several rows: {"rows": [indices], "header", "text"}
    spanning: list[dict]
    #: (row index, header) of cells withheld as unresolved
    unresolved: list[tuple[int, str]]
    repairs: int
    raw_rows: list[list[str | None]]
    method: str = ("pymupdf find_tables grid; cell text from positioned characters; unmapped glyphs of en-dash "
                   "width read as en dash; merged cells associated by group")
    notes: list[str] = field(default_factory=list)
    #: rows whose first cell stacks several items beside several items in
    #: another column; which item pairs with which was not recovered
    stacked: list[int] = field(default_factory=list)


def unmapped_glyphs(page) -> list[tuple[tuple[float, float], bool]]:
    """(origin, is_en_dash) for every character the tracer cannot map. The
    origin (pen position on the baseline) identifies the character in the
    text layer; the two layers' boxes differ in height."""
    out = []
    for span in page.get_texttrace():
        chars, size = span["chars"], span["size"] or 1.0
        for i, c in enumerate(chars):
            if c[0] != 0xFFFD:
                continue
            nxt = chars[i + 1][2][0] if i + 1 < len(chars) else None
            adv = (nxt - c[2][0]) / size if nxt is not None else (c[3][2] - c[3][0]) / size
            out.append((tuple(c[2]), abs(adv - EN_DASH_EM) <= EN_DASH_TOLERANCE))
    return out


def _same_box(a, b, tol=0.6) -> bool:
    return all(abs(x - y) <= tol for x, y in zip(a, b, strict=True))


_HEAVY = re.compile(r"bold|semibold|black|heavy|demi", re.IGNORECASE)


def cell_text(page, rect, glyphs) -> tuple[str, int, bool, bool]:
    """(text, dash repairs, unresolved, heavy) for one cell rectangle;
    ``heavy`` = every visible character is set in a bold/semibold face."""
    chars = []
    for block in page.get_text("rawdict", clip=rect)["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                for ch in span["chars"]:
                    x0, y0, x1, y1 = ch["bbox"]
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    if rect[0] <= cx <= rect[2] and rect[1] <= cy <= rect[3]:
                        chars.append((ch, span["size"], span["font"]))
    repairs, unresolved, items = 0, False, []
    heavy = bool(chars) and all(_HEAVY.search(f) for ch, _s, f in chars if ch["c"].strip())
    for ch, size, _font in chars:
        c = ch["c"]
        hit = next((dash for origin, dash in glyphs if _same_box(origin, ch["origin"])), None)
        if hit is True:
            c, repairs = "–", repairs + 1
        elif hit is False or c == "�":
            unresolved = True
        items.append((ch["origin"][1], ch["origin"][0], c, size, ch["bbox"][2]))
    # Lines by baseline; a subscript or superscript (baseline within half
    # the body size) stays on its word's line.
    items.sort(key=lambda t: (t[0], t[1]))
    lines: list[list[tuple]] = []
    for it in items:
        if lines and abs(it[0] - lines[-1][0][0]) <= 0.5 * max(it[3], lines[-1][0][3]) + 1.0:
            lines[-1].append(it)
        else:
            lines.append([it])
    def join(ln):
        # A visible gap wider than a fifth of the type size is a word break
        # even when the layout set no space character ("No headache" | "0").
        out, prev = "", None
        for t in sorted(ln, key=lambda t: t[1]):
            if prev is not None and t[1] - prev[4] > 0.2 * t[3] and not out.endswith(" ") and t[2] != " ":
                out += " "
            out += t[2]
            prev = t
        return out.strip()

    text = " ".join(" ".join(join(ln) for ln in lines).split())
    # A letter between digits that the glyph evidence did not explain
    # ("10o20") is ambiguous: withhold the cell rather than guess.
    if re.search(r"\d[oO]\d", text):
        unresolved = True
    return text, repairs, unresolved, heavy


def _baselines(page, rect, sizes: list[float] | None = None) -> list[float]:
    """Distinct text baselines inside one cell rectangle, top to bottom (the
    type sizes seen are appended to ``sizes``)."""
    out = set()
    for block in page.get_text("dict", clip=rect)["blocks"]:
        for line in block.get("lines", []):
            spans = [s for s in line["spans"] if s["text"].strip()]
            if spans:
                out.add(round(max(s["origin"][1] for s in spans), 1))
                if sizes is not None:
                    sizes.extend(s["size"] for s in spans)
    return sorted(out)


def recover(page, table, glyphs=None) -> RecoveredTable:
    """Rows of one ``find_tables`` table with their headers and group cells."""
    glyphs = unmapped_glyphs(page) if glyphs is None else glyphs
    raw = table.extract()
    grid: list[list[tuple[str, int, bool, bool] | None]] = []
    for row in table.rows:
        grid.append([cell_text(page, c, glyphs) if c is not None else None for c in row.cells])
    # The caption row (spanning the grid) is not a header.
    caption, label = "", ""
    if grid and grid[0][0] is not None and _TABLE_CAPTION.match(grid[0][0][0]) \
            and all(c is None or not c[0] for c in grid[0][1:]):
        cap = grid.pop(0)[0][0]
        raw = raw[1:]
        m = re.match(r"\s*TABLE\s+(\d+[-–]\d+)\s*(.*)", cap)
        label, caption = (m.group(1).replace("–", "-"), m.group(2).strip()) if m else ("", cap)
    width = max((len(r) for r in grid), default=0)
    # A header row: every cell present and set in a heavier face than the body.
    headers = [f"column {i + 1}" for i in range(width)]
    if len(grid) > 1 and all(c is not None and c[0] and c[3] for c in grid[0]):
        headers = [c[0] for c in grid.pop(0)]
        raw = raw[1:]
    # Stacked sub-items: a first cell holding several separately spaced items
    # ("Otic barotrauma", "Sinus barotrauma", "Inner ear barotrauma") beside
    # another cell that also holds several. Without a ruled line between them
    # the grid cannot say which item pairs with which, so the row is flagged
    # rather than split by guesswork. A paragraph break is a baseline gap
    # wider than the table's own line leading (the smallest gap in it).
    body_rows = table.rows[len(table.rows) - len(grid):]
    sizes: list[float] = []
    base = [[_baselines(page, c, sizes) if c is not None else [] for c in row.cells] for row in body_rows]
    gaps = [b - a for row in base for cell in row for a, b in pairwise(cell) if b - a > 1]
    # The leading of wrapped lines is the smallest gap, capped at 1.15 x the
    # type size so a table without any wrapped line still separates items.
    size = sorted(sizes)[len(sizes) // 2] if sizes else 0.0
    leading = min([*gaps, 1.15 * size]) if gaps else 0.0

    def items(cell: list[float]) -> int:
        return 1 + sum(1 for a, b in pairwise(cell) if b - a > 1.12 * leading) if cell else 0

    stacked = [i for i, row in enumerate(base) if row and items(row[0]) >= 2 and any(items(c) >= 2 for c in row[1:])]
    rows: list[dict[str, str]] = []
    unresolved: list[tuple[int, str]] = []
    repairs = 0
    groups: list[str] = []
    group = ""
    for i, r in enumerate(grid):
        if r[0] is not None and r[0][0]:
            group = r[0][0]
        groups.append(group)
    # A cell the finder reports as ABSENT (None) is covered by a merged cell
    # above it in the same column; a present-but-empty cell is its own
    # (ruled) cell. So a value followed by absent cells spans those rows.
    spanning: list[dict] = []
    for col in range(1, width):
        for i, r in enumerate(grid):
            if r[col] is None or not r[col][0]:
                continue
            k = i
            while k + 1 < len(grid) and grid[k + 1][col] is None:
                k += 1
            if k == i:
                continue
            text, rep, bad, _heavy = r[col]
            repairs += rep
            if bad:
                unresolved.append((i, headers[col]))
            else:
                spanning.append({"rows": list(range(i, k + 1)), "header": headers[col], "text": text})
            grid[i][col] = None  # held as a spanning cell, never copied into one row
    for i, r in enumerate(grid):
        row = {headers[0]: groups[i]} if width else {}
        for col in range(1, width):
            if r[col] is None or not r[col][0]:
                continue
            text, rep, bad, _heavy = r[col]
            repairs += rep
            if bad:
                unresolved.append((i, headers[col]))
                continue
            row[headers[col]] = text
        rows.append(row)
    return RecoveredTable(label=label, caption=caption, headers=headers, rows=rows, spanning=spanning,
                          unresolved=unresolved, repairs=repairs, raw_rows=raw, stacked=stacked)


def render(rec: RecoveredTable, *, label: str, caption: str, where: str, notes: list[str]) -> str:
    """Plain text a passage search can read: every value next to its header."""
    head = (f"[[table {label} · {caption} · {where} · recovered from the text layer "
            f"({rec.repairs} unmapped dash glyph(s) read as en dashes; "
            f"{len(rec.unresolved)} cell(s) withheld as unresolved)]]")
    lines = [head]
    first = rec.headers[0] if rec.headers else ""
    second = rec.headers[1] if len(rec.headers) > 1 else ""

    def row_name(i: int) -> str:
        row = rec.rows[i]
        return " / ".join(v for v in (row.get(first, ""), row.get(second, "")) if v)

    for cell in rec.spanning:
        names = "; ".join(row_name(i) for i in cell["rows"])
        lines.append(f"Table {label} ({caption}) — {cell['header']} (one merged cell spanning the rows: {names}): "
                     f"{cell['text']}")
    for i, row in enumerate(rec.rows):
        cells = [f"{h}: {v}" for h, v in row.items() if h != first]
        withheld = [h for (j, h) in rec.unresolved if j == i]
        tail = f" [withheld as unresolved: {', '.join(withheld)}]" if withheld else ""
        if i in rec.stacked:
            tail += (" [stacked items: each column lists its items in page order; which item pairs with which "
                     "across columns was not recovered (inspect the page image)]")
        lines.append(f"Table {label} ({caption}) row — {first + ': ' if not first.startswith('column') else ''}"
                     f"{row.get(first, '')} | " + " | ".join(cells) + tail)
    for n in notes:
        lines.append(f"Table {label} note: {n}")
    return "\n".join(lines) + "\n\n"
