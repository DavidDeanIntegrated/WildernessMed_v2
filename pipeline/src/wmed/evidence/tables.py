"""Table structure from stored HTML / JATS XML, and the units it establishes.

Backlog items 1 and 2, extended by the production-reliability assignment
(2026-09-17, §4). ``html_to_text`` used to treat ``<tr>`` as a block and
``<td>`` as nothing, so every cell in a row concatenated. Item 2 is the other
half: a guideline table writes its unit once, in the column header
(``Time (min)``), and leaves the cells bare.

The altitude-physiology research packet was then rejected on a third shape:
``Mean age (range) | 20.7 (18–26)`` with the unit only in the table's note,
"age is measured in years". The unit is established, unambiguously, by a
note that names its target; the derivation simply did not read notes, row
headers or composite cells. It now does, and every pairing it makes carries
structured provenance (``wmed.evidence.quantity.Quantity``).

Two things are kept strictly apart here.

*Rendition* — ``SourceTable.render()`` — is the source's own words, with the
cell and row boundaries the markup declared, and nothing else. It is what
goes into the corpus and what an excerpt may quote.

*Derivation* — ``table_quantities()`` / ``derived_unit_index()`` — pairs a
number in a cell with the unit a column header, a row header or a scoped
table note declares. That pairing is OUR inference about the table's layout,
so it lives in its own labelled block, is never spliced into the verbatim
text, and always names exactly where the unit came from. A claim can be shown
to be supported by it; a claim can never quote it as the source's words.

Units never leak: a note applies to its own table only, to the rows/columns
it names (or the cells carrying its marker, or the whole table when it says
so), and two disagreeing declarations for one cell yield NO unit and a named
conflict rather than a guess. Whether parentheses mean a range, an SD or a
CI is read from the header, row label or note that says so, and is
``unknown`` otherwise.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser

from pydantic import BaseModel, Field

from wmed.evidence.quantity import (
    EXTRACTION_VERSION,
    Quantity,
    Statistic,
    UnitOrigin,
    UnitProvenance,
)

#: Tags whose content is never document text.
SKIP_TAGS = frozenset({"script", "style", "noscript", "head", "nav", "footer", "svg", "form"})

#: A trailing parenthesised unit in a column header: "Time (min)",
#: "Concentration (mg·L−1)", "Approximate size (μm)". Anything that is not a
#: plausible unit token (a sentence, a citation, a qualifier) is rejected by
#: ``_looks_like_unit`` below — a header is not allowed to invent a unit.
_HEADER_UNIT_RE = re.compile(r"\(([^()]{1,24})\)\s*$")
#: A unit given after a comma in a header: "Time, min" / "Weight, kg".
_HEADER_COMMA_UNIT_RE = re.compile(r",\s*([^,()]{1,16})\s*$")

#: Characters a unit may be built from: letters (including Greek micro and
#: degree marks), digits, and the separators used in compound units.
_UNIT_CHARS = re.compile(r"^[A-Za-zµμ°%/·⋅\-–—−⁻¹²³0-9.·^]+$")

#: Words that appear in parentheses in a header and are never units. The
#: statistic words are handled separately (``_STAT_WORDS``).
_NOT_UNITS = frozenset(
    {
        "n", "no", "number", "range", "iqr", "sd", "se", "sem", "ci", "95%ci", "median", "mean",
        "primary", "secondary", "optional", "see", "ref", "reference", "references",
        "continued", "total", "any", "all", "adults", "children", "adult", "child", "yes", "na",
    }
)

#: Statistic words a header / row label / note can attach to a parenthetical
#: or ± figure. Matched on the lower-cased text.
_STAT_WORDS: tuple[tuple[str, Statistic], ...] = (
    ("95% ci", Statistic.CI),
    ("95%ci", Statistic.CI),
    ("confidence interval", Statistic.CI),
    ("ci", Statistic.CI),
    ("interquartile range", Statistic.IQR),
    ("iqr", Statistic.IQR),
    ("standard deviation", Statistic.SD),
    ("sd", Statistic.SD),
    ("standard error", Statistic.SE),
    ("sem", Statistic.SE),
    ("se", Statistic.SE),
    ("range", Statistic.RANGE),
    ("min–max", Statistic.RANGE),
    ("min-max", Statistic.RANGE),
    ("%", Statistic.PERCENT),
    ("percent", Statistic.PERCENT),
    ("percentage", Statistic.PERCENT),
)
_PRIMARY_WORDS: tuple[tuple[str, Statistic], ...] = (
    ("median", Statistic.MEDIAN),
    ("mean", Statistic.MEAN),
    ("n (", Statistic.COUNT),
    ("no. (", Statistic.COUNT),
    ("number (", Statistic.COUNT),
)

_NUM = r"[<>≤≥]?\s*[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?"
#: A cell that is exactly a number, optionally a range or a leading
#: comparator. Anything else (a number with its own unit, prose, a
#: reference marker) is left alone by the bare-number path.
_BARE_NUMBER_RE = re.compile(
    r"^(?:(?P<cmp>[<>≤≥]|at least|at most|up to|greater than|less than)\s*)?"
    r"(?P<lo>[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?)"
    r"(?:\s*(?:to|–|—|−|-)\s*(?P<hi>[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?))?$",
    re.IGNORECASE,
)
#: Composite cells: "20.7 (18–26)", "–3.695 (0.053)", "22.3 ± 1.4",
#: "12 (40%)", "12 (40)", "9/20". Each group is a number or number range.
_COMPOSITE_RE = re.compile(
    r"^(?P<cmp>[<>≤≥]\s*)?(?P<a>[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?)"
    r"(?:\s*(?:to|–|—|−|-)\s*(?P<a_hi>[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?))?"
    r"(?:\s*(?P<pm>±|\+/-)\s*(?P<pmv>\d+(?:[.,]\d+)?)"
    r"|\s*\(\s*(?P<b>[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?)"
    r"(?:\s*(?:to|–|—|−|-|,)\s*(?P<b_hi>[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?))?\s*(?P<b_pct>%)?\s*\)"
    r"|\s*/\s*(?P<ratio>\d+(?:,\d{3})*))?"
    r"\s*(?P<pct>%)?$"
)
_CELL_UNIT_RE = re.compile(
    r"^(?P<num>[-–−]?\d+(?:,\d{3})*(?:[.,]\d+)?)\s*(?P<unit>%|°\s*[CF]|[A-Za-zµμ][A-Za-zµμ]*(?:\s*(?:·|/)\s*[A-Za-z]+(?:[-–−]?1|⁻¹)?)?)$"
)
_ABBREV_RE = re.compile(r"\(([A-Za-z][A-Za-z0-9]{1,8})\)")


class TableNote(BaseModel):
    """A footnote or note scoped to one table."""

    note_id: str
    #: Marker text ("a", "†", "1") when the note is attached to marked cells.
    marker: str | None = None
    text: str


class UnitDeclaration(BaseModel):
    """One unit a note establishes, and what it applies to."""

    note_id: str
    unit: str
    #: "target" (names a row/column), "marker" (cells carrying the marker),
    #: "table" (the whole table).
    scope: str
    target: str | None = None
    quote: str


class SourceTable(BaseModel):
    """One table: its caption/spanning context, column headers and rows.

    ``rows`` is rectangular — ``rowspan`` and ``colspan`` cells are repeated
    into every position they cover, which is what the markup means and what
    keeps column alignment (and therefore the header relationship) true.
    """

    index: int = 0
    #: "Table 1" when the markup labels it.
    label: str = ""
    caption: str = ""
    #: Text of header rows that span the whole table (a section label such as
    #: "Chlorine"), plus the caption. Context, not a column.
    context: list[str] = Field(default_factory=list)
    column_headers: list[str] = Field(default_factory=list)
    #: Unit declared by each column header, or None. Positional with
    #: ``column_headers``.
    column_units: list[str | None] = Field(default_factory=list)
    rows: list[list[str]] = Field(default_factory=list)
    #: Section label (a spanning body row such as "Rmax values") each body
    #: row sits under, or "". Positional with ``rows``.
    row_sections: list[str] = Field(default_factory=list)
    #: Footnote markers per cell: ``"<row>,<col>" -> ["a", ...]``.
    markers: dict[str, list[str]] = Field(default_factory=dict)
    notes: list[TableNote] = Field(default_factory=list)

    def render(self) -> str:
        """The table as the source wrote it, cell boundaries preserved."""
        lines: list[str] = []
        if self.label:
            lines.append(self.label)
        if self.caption:
            lines.append(self.caption)
        lines.extend(c for c in self.context if c != self.caption)
        if any(self.column_headers):
            lines.append(" | ".join(self.column_headers))
        last_section = ""
        for row, section in zip(self.rows, self.row_sections or [""] * len(self.rows), strict=False):
            if section and section != last_section:
                lines.append(section)
                last_section = section
            lines.append(" | ".join(row))
        for n in self.notes:
            lines.append((f"{n.marker} " if n.marker else "") + n.text)
        return "\n".join(lines)

    def row_label(self, row: list[str]) -> str:
        return row[0] if row else ""

    @property
    def row_units(self) -> list[str | None]:
        """Unit declared in each row's header cell ("Time (min)" as a row
        label), or None. Positional with ``rows``."""
        return [header_unit(self.row_label(r)) for r in self.rows]

    def where(self) -> str:
        parts = [*self.context] if self.context else []
        parts.append(self.label or f"table {self.index + 1}")
        return " / ".join(parts)


class _TableParser(HTMLParser):
    """Collects tables without disturbing the surrounding document text.

    Nested tables are flattened into the innermost one; publisher markup
    uses them for layout, and a layout wrapper has no headers of its own.
    JATS ``<table-wrap>`` supplies the label, the caption and the notes
    (``<table-wrap-foot><fn>``); HTML ``<tfoot>`` rows become notes too.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list[SourceTable] = []
        self._skip = 0
        self._depth = 0
        self._wrap = 0
        self._wrap_label: list[str] | None = None
        self._wrap_label_text = ""
        self._wrap_caption_text = ""
        self._cell: list[str] | None = None
        self._cell_markers: list[str] = []
        self._sup = 0
        self._marker_xref = 0
        self._caption: list[str] | None = None
        self._caption_text = ""
        self._rows: list[list[tuple[str, int, int, bool, list[str]]]] = []
        self._row: list[tuple[str, int, int, bool, list[str]]] | None = None
        self._is_header_cell = False
        self._span = (1, 1)
        self._in_tfoot = 0
        self._foot_rows: list[str] = []
        self._notes: list[TableNote] = []
        self._fn: list[str] | None = None
        self._fn_id: str | None = None
        self._fn_label: list[str] | None = None
        self._fn_label_text = ""
        self._pending: list[SourceTable] = []  # tables inside the current wrap

    # -- tags ------------------------------------------------------------
    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self._skip += 1
            return
        if self._skip:
            return
        a = dict(attrs)
        if tag == "table-wrap":
            self._wrap += 1
            self._wrap_label_text = ""
            self._wrap_caption_text = ""
            self._notes = []
            self._pending = []
            return
        if tag == "table-wrap-foot":
            return
        if tag == "fn" and self._wrap and self._depth == 0:
            self._fn = []
            self._fn_id = a.get("id") or f"fn-{len(self._notes) + 1}"
            self._fn_label_text = ""
            return
        if tag == "label" and self._wrap and self._depth == 0:
            if self._fn is not None:
                self._fn_label = []
            else:
                self._wrap_label = []
            return
        if tag == "sup" and self._depth == 0 and self._fn is not None:
            self._sup += 1
            return
        if tag == "table":
            if self._depth == 0:
                self._rows = []
                self._foot_rows = []
                self._caption_text = ""
            self._depth += 1
        elif self._depth == 0:
            return
        elif tag == "caption":
            self._caption = []
        elif tag == "tfoot":
            self._in_tfoot += 1
        elif tag == "tr":
            self._row = []
        elif tag in ("td", "th"):
            self._cell = []
            self._cell_markers = []
            self._is_header_cell = tag == "th"
            self._span = (_int(a.get("colspan"), 1), _int(a.get("rowspan"), 1))
        elif tag == "sup":
            self._sup += 1
        elif tag == "xref" and self._cell is not None and a.get("ref-type") == "table-fn":
            self._marker_xref += 1
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if tag == "table-wrap":
            self._wrap = max(0, self._wrap - 1)
            for t in self._pending:
                t.label = t.label or self._wrap_label_text
                t.caption = t.caption or self._wrap_caption_text
                if t.caption and t.caption not in t.context:
                    t.context.insert(0, t.caption)
                t.notes = [*t.notes, *self._notes]
            self._pending = []
            self._notes = []
            return
        if tag == "fn" and self._fn is not None:
            text = re.sub(r"\s+([,.;:])", r"\1", _squash("".join(self._fn)))
            if text:
                self._notes.append(TableNote(note_id=self._fn_id or f"fn-{len(self._notes) + 1}",
                                             marker=self._fn_label_text or None, text=text))
            self._fn = None
            self._fn_id = None
            return
        if tag == "label" and self._wrap and self._depth == 0:
            if self._fn_label is not None:
                self._fn_label_text = _squash("".join(self._fn_label))
                self._fn_label = None
            elif self._wrap_label is not None:
                self._wrap_label_text = _squash("".join(self._wrap_label))
                self._wrap_label = None
            return
        if tag == "sup" and self._depth == 0 and self._fn is not None:
            self._sup = max(0, self._sup - 1)
            return
        if tag == "title" and self._wrap and self._depth == 0 and self._caption is not None:
            self._wrap_caption_text = _squash("".join(self._caption))
            self._caption = None
            return
        if self._depth == 0:
            return
        if tag == "caption" and self._caption is not None:
            self._caption_text = _squash("".join(self._caption))
            self._caption = None
        elif tag in ("td", "th") and self._cell is not None:
            text = _squash("".join(self._cell))
            cols, rows = self._span
            if self._row is not None:
                self._row.append((text, cols, rows, self._is_header_cell, list(self._cell_markers)))
            self._cell = None
            self._cell_markers = []
        elif tag == "tr" and self._row is not None:
            if self._in_tfoot:
                text = _squash(" ".join(c[0] for c in self._row))
                if text:
                    self._foot_rows.append(text)
            else:
                self._rows.append(self._row)
            self._row = None
        elif tag == "tfoot":
            self._in_tfoot = max(0, self._in_tfoot - 1)
        elif tag == "sup":
            self._sup = max(0, self._sup - 1)
        elif tag == "xref" and self._marker_xref:
            self._marker_xref -= 1
        elif tag == "table":
            self._depth -= 1
            if self._depth == 0:
                table = _assemble(len(self.tables), self._caption_text, self._rows)
                table.notes = [TableNote(note_id=f"tfoot-{i + 1}", marker=_leading_marker(t), text=_strip_marker(t))
                               for i, t in enumerate(self._foot_rows)]
                self.tables.append(table)
                if self._wrap:
                    self._pending.append(table)
                self._caption_text = ""
                self._rows = []
                self._foot_rows = []

    def handle_data(self, data):
        if self._skip or not data.strip():
            return
        if self._fn is not None:
            if self._fn_label is not None:
                self._fn_label.append(data)
            elif self._sup and self._fn:
                # "kg/m<sup>2</sup>": the exponent belongs to the unit token.
                self._fn[-1] = self._fn[-1].rstrip()
                self._fn.append(data.strip())
            else:
                self._fn.append(data)
            return
        if self._wrap_label is not None:
            self._wrap_label.append(data)
            return
        if self._caption is not None:
            self._caption.append(data)
            return
        if self._cell is None:
            return
        if self._marker_xref:
            self._cell_markers.append(data.strip())
            return
        # A superscript holding only a reference marker ("2,3", "a") is
        # apparatus, not content: left in, "Azithromycin 2,3" would put the
        # digits 2 and 3 next to a dose. A single letter is kept as a marker.
        if self._sup and re.fullmatch(r"[\d,\s–—-]+|[a-z]|[†‡§¶*]+", data.strip()):
            if re.fullmatch(r"[a-z]|[†‡§¶*]+", data.strip()):
                self._cell_markers.append(data.strip())
            return
        self._cell.append(data)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in ("br", "col", "hr", "img"):
            self.handle_endtag(tag)


def _leading_marker(text: str) -> str | None:
    m = re.match(r"^([a-z]|[†‡§¶*]+|\d)\s+\S", text)
    return m.group(1) if m else None


def _strip_marker(text: str) -> str:
    return re.sub(r"^([a-z]|[†‡§¶*]+|\d)\s+", "", text) if _leading_marker(text) else text


def _int(value, default: int) -> int:
    try:
        n = int(str(value))
    except (TypeError, ValueError):
        return default
    return n if 1 <= n <= 64 else default


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _assemble(index: int, caption: str, raw_rows: list[list[tuple[str, int, int, bool, list[str]]]]) -> SourceTable:
    """Expand spans into a rectangular grid and split headers from body."""
    grid: list[list[str | None]] = []
    header_flags: list[list[bool]] = []
    marker_grid: list[list[list[str]]] = []
    pending: dict[int, tuple[str, int, bool, list[str]]] = {}  # column -> (text, rows left, is_header, markers)
    for raw in raw_rows:
        row: list[str | None] = []
        flags: list[bool] = []
        marks: list[list[str]] = []
        col = 0
        queue = list(raw)
        while queue or any(r > 0 for _, r, _, _ in pending.values()):
            carried = pending.get(col)
            if carried and carried[1] > 0:
                row.append(carried[0])
                flags.append(carried[2])
                marks.append(carried[3])
                pending[col] = (carried[0], carried[1] - 1, carried[2], carried[3])
                col += 1
                continue
            if not queue:
                break
            text, cols, rows, is_header, cell_marks = queue.pop(0)
            for _ in range(cols):
                row.append(text)
                flags.append(is_header)
                marks.append(cell_marks)
                if rows > 1:
                    pending[col] = (text, rows - 1, is_header, cell_marks)
                col += 1
        grid.append(row)
        header_flags.append(flags)
        marker_grid.append(marks)

    context: list[str] = [caption] if caption else []
    #: Every multi-column header row, wherever it sits: stacked above the
    #: body (a "Dose (mg)" parent over "Child | Adult") or repeated mid-table
    #: with a different unit. Independent review found that only the FIRST
    #: header row was used and later ones were read as data, so a parent's
    #: unit landed on a sub-column declaring its own, and a mid-table
    #: "Dose (mg)" kept the earlier "(mg/kg)".
    header_rows: list[list[str]] = []
    body: list[list[str]] = []
    body_marks: list[list[list[str]]] = []
    sections: list[str] = []
    section = ""
    for row, flags, marks in zip(grid, header_flags, marker_grid, strict=False):
        cells = [c or "" for c in row]
        if not any(cells):
            continue
        if flags and all(flags):
            # A header row whose cells are all the same text is a spanning
            # section label ("Chlorine"), not a set of column names.
            if len(set(cells)) == 1:
                context.append(cells[0])
            else:
                header_rows.append(cells)
            continue
        # A BODY row that is one spanning, non-numeric cell ("Rmax values")
        # is a section label for the rows under it: subgroup context, not
        # data, and never a row whose label lends a unit.
        if len(set(cells)) == 1 and len(cells) > 1 and not re.search(r"\d", cells[0]):
            section = cells[0]
            continue
        body.append(cells)
        body_marks.append(marks)
        sections.append(section)

    width = max((len(r) for r in [*header_rows, *body] if r), default=0)
    header_rows = [(r + [""] * width)[:width] for r in header_rows]
    body = [(r + [""] * width)[:width] for r in body]
    headers: list[str] = []
    units: list[str | None] = []
    for col in range(width):
        texts = list(dict.fromkeys(h[col] for h in header_rows if h[col]))
        headers.append(" / ".join(texts))
        declared = {u for u in (header_unit(x) for x in texts) if u}
        # One unit across the whole header stack, or none. Two different
        # declared units for one column is exactly the case where inheriting
        # either would be a guess, so the column lends no unit at all.
        units.append(declared.pop() if len(declared) == 1 else None)
    markers: dict[str, list[str]] = {}
    for r, marks in enumerate(body_marks):
        for c, ms in enumerate(marks):
            if ms:
                markers[f"{r},{c}"] = list(dict.fromkeys(ms))
    return SourceTable(
        index=index,
        caption=caption,
        context=context,
        column_headers=headers,
        column_units=units,
        rows=body,
        row_sections=sections,
        markers=markers,
    )


#: Unit words a table may declare that the claim tokenizer does not alias
#: itself (it folds the common ones). Components of a compound unit are
#: checked one by one: "mg·L−1" is mg and L; "kg/m2" is kg and m.
_EXTRA_UNIT_WORDS = frozenset({
    "mmol", "µmol", "μmol", "umol", "nmol", "pmol", "mol", "µg", "μg", "ug", "ng", "pg", "mosm", "osm",
    "meq", "msv", "sv", "gy", "cmh2o", "kcal", "cal", "kj", "psi", "atm", "bar", "mbar", "ata", "fsw",
    "msw", "ppm", "ppb", "cfu", "iu", "u", "units", "unit", "vials", "vial", "tablets", "tablet",
    "µm", "μm", "um", "nm", "µl", "μl", "ul", "dl", "cl", "ml", "l", "kg", "g", "mg", "mcg", "h", "hr",
    "hrs", "min", "s", "sec", "d", "day", "days", "wk", "mo", "y", "yr", "years", "year", "cm", "mm",
    "m", "km", "ft", "feet", "foot", "mi", "miles", "mile", "lb", "lbs", "pounds", "kt", "knots", "in", "inches",
    "kpa", "pa", "mmhg", "bpm", "hz", "w", "kw", "j", "beats", "breaths",
    "°c", "°f", "c", "f", "%", "degc", "degf", "deg", "per", "kg/m2", "mg/kg", "mg/dl", "mg/l", "g/dl",
    "ml/kg", "l/min", "ml/min", "km/h", "m/s", "mph", "kph", "m/day", "°c/h", "°c/hour", "wbgt",
})


def _unit_component_known(component: str) -> bool:
    from wmed.evidence.excerpts import _KNOWN_UNITS, _UNIT_ALIASES, _stem

    c = component.strip().lower().replace("−", "-").replace("⁻", "-")
    c = re.sub(r"[-^]?\d+$|[¹²³]+$", "", c).strip()  # exponents: L−1, m2, m³
    if not c:
        return False
    if c in _EXTRA_UNIT_WORDS or c.startswith("°"):
        return True
    folded = _stem(_UNIT_ALIASES.get(c, c))
    if folded in _KNOWN_UNITS or c in _KNOWN_UNITS:
        return True
    # SI prefix + base: µg, mmol, kPa, nmol, dL ...
    return bool(re.fullmatch(r"[µμunmkcdp]?(?:g|l|m|mol|eq|iu|osm|sv|gy|s|cal|j|w|hz|pa|v|a)", c))


def _looks_like_unit(token: str) -> bool:
    """A plausible unit token: every component of it is a known unit word.

    Letters and slashes alone are not enough — "male/female" and "baseline"
    are made of letters, and a row header or a footnote must not be able to
    turn them into units.
    """
    t = token.strip()
    if not t or len(t) > 24 or t.lower() in _NOT_UNITS:
        return False
    if not _UNIT_CHARS.match(t):
        return False
    # A unit needs a letter or a percent/degree sign; "1-3" is not a unit.
    if not re.search(r"[A-Za-zµμ°%]", t):
        return False
    components = [c for c in re.split(r"[/·⋅]", t) if c.strip()]
    return bool(components) and all(_unit_component_known(c) for c in components)


def header_unit(header: str) -> str | None:
    """The unit a column or row header declares, or None.

    Only a trailing parenthesised token (or a trailing ", unit") qualifies,
    and only when it looks like a unit. A header that merely mentions a word
    in brackets does not lend a unit to anything.
    """
    m = _HEADER_UNIT_RE.search(header or "")
    if m:
        token = _squash(m.group(1))
        # "n (%)": the percent sign names the statistic of the parenthetical
        # figure, not a unit for the count beside it.
        if _looks_like_unit(token) and not (token == "%" and re.search(r"\b(?:n|no\.?|number)\s*\(%\)\s*$", (header or "").lower())):
            return token
    m = _HEADER_COMMA_UNIT_RE.search(header or "")
    if m:
        token = _squash(m.group(1))
        if _looks_like_unit(token) and _statistic_of(token) is None:
            return token
    # "Core temperature (°C), mean ± SD": the unit sits before statistic
    # notation. Exactly one parenthesised unit token anywhere qualifies; two
    # different ones is a layout we do not guess at.
    units = list(dict.fromkeys(_squash(p) for p in re.findall(r"\(([^()]{1,24})\)", header or "")
                               if _looks_like_unit(_squash(p)) and _squash(p) != "%"))
    return units[0] if len(units) == 1 else None


def parse_tables(html: str) -> list[SourceTable]:
    p = _TableParser()
    p.feed(html)
    p.close()
    return p.tables


def bare_number(cell: str) -> re.Match | None:
    """The cell is a number (or numeric range), with nothing else in it."""
    return _BARE_NUMBER_RE.match(_squash(cell))


# ------------------------------------------------------------ statistics


def _statistic_of(text: str) -> Statistic | None:
    """The statistic a header/label/note fragment names for a parenthetical
    or ± figure, or None when it names none."""
    low = text.lower()
    for word, stat in _STAT_WORDS:
        if re.search(rf"(?<![a-z]){re.escape(word)}(?![a-z])", low):
            return stat
    return None


def _primary_statistic(text: str) -> Statistic | None:
    low = text.lower()
    for word, stat in _PRIMARY_WORDS:
        if word in low:
            return stat
    return None


def _statistic_context(table: SourceTable, row_label: str, column_header: str) -> tuple[Statistic | None, Statistic | None, str | None]:
    """(primary statistic, parenthetical statistic, basis) from the row
    label, then the column header, then a note or caption that says how
    values are presented ("data are mean (SD)"). Nothing else."""
    for where, text in (("row header", row_label), ("column header", column_header)):
        paren = re.search(r"\(([^()]{1,40})\)", text or "")
        p_stat = _statistic_of(paren.group(1)) if paren else None
        pm = re.search(r"±\s*([A-Za-z]{1,12})", text or "")
        if pm and p_stat is None:
            p_stat = _statistic_of(pm.group(1))
        prim = _primary_statistic(text or "")
        if p_stat is not None or prim is not None:
            return prim, p_stat, f"{where} {text!r}"
    for n in table.notes:
        m = re.search(r"(?:values|data|results|numbers)\s+(?:are|were|shown as|presented as|expressed as|given as)\s+([^.;]{3,60})", n.text, re.IGNORECASE)
        if m:
            frag = m.group(1)
            paren = re.search(r"\(([^()]{1,40})\)", frag)
            p_stat = _statistic_of(paren.group(1)) if paren else None
            pm = re.search(r"±\s*([A-Za-z]{1,12})", frag)
            if pm and p_stat is None:
                p_stat = _statistic_of(pm.group(1))
            prim = _primary_statistic(frag)
            if p_stat is not None or prim is not None:
                return prim, p_stat, f"table note {n.note_id} {frag.strip()!r}"
    return None, None, None


# ------------------------------------------------------------ notes → units

_NOTE_SPLIT_RE = re.compile(r"[;.]\s+|,\s+and\s+|\s+and\s+(?=[A-Za-z][^,;.]*\b(?:is|are|was|were)\b)")
_NOTE_UNIT_PATTERNS = (
    # "age is measured in years", "time is expressed in minutes", "doses are given in mg"
    re.compile(r"^(?P<target>.{1,60}?)\s+(?:is|are|was|were)\s+(?:measured|expressed|given|reported|shown|presented|stated|listed)\s+(?:in|as)\s+(?P<unit>\S{1,24})", re.IGNORECASE),
    # "body mass index (BMI) has units kg/m2", "weight has units of kg"
    re.compile(r"^(?P<target>.{1,60}?)\s+(?:has|have)\s+units?\s+(?:of\s+)?(?P<unit>\S{1,24})", re.IGNORECASE),
    # "units for time are minutes", "unit of concentration: mg/L"
    re.compile(r"^units?\s+(?:for|of)\s+(?P<target>.{1,60}?)\s*(?:are|is|:)\s*(?P<unit>\S{1,24})", re.IGNORECASE),
    # "age in years", "weight in kilograms" (a bare fragment)
    re.compile(r"^(?P<target>[A-Za-z][A-Za-z0-9 ()\-]{0,40}?)\s+in\s+(?P<unit>\S{1,24})$", re.IGNORECASE),
)
_TABLE_WIDE_RE = re.compile(
    r"^(?:all\s+)?(?:values|data|doses|concentrations|times|figures|numbers|results)\s+(?:are\s+)?(?:expressed\s+|given\s+|reported\s+|shown\s+)?in\s+(?P<unit>\S{1,24})(?:\s+unless\s+(?:otherwise|stated).*)?$",
    re.IGNORECASE,
)
_UNLESS_RE = re.compile(r"unless\s+(?:otherwise\s+)?(?:stated|noted|indicated|specified)", re.IGNORECASE)


def _clean_unit(token: str) -> str | None:
    t = token.strip().strip(",;:.)").strip()
    t = re.sub(r"\s*(?:kg/m)\s*2$", "kg/m2", t)
    return t if _looks_like_unit(t) else None


def note_unit_declarations(table: SourceTable) -> tuple[list[UnitDeclaration], list[str]]:
    """Units the table's notes establish, each with its scope, plus the
    unit-bearing note fragments that could not be resolved to a target."""
    decls: list[UnitDeclaration] = []
    unresolved: list[str] = []
    for note in table.notes:
        text = re.sub(r"^\s*Notes?:\s*", "", note.text, flags=re.IGNORECASE)
        for frag in (f.strip() for f in _NOTE_SPLIT_RE.split(text) if f and f.strip()):
            frag_clean = frag.rstrip(".;, ")
            m = _TABLE_WIDE_RE.match(frag_clean)
            if m:
                unit = _clean_unit(m.group("unit"))
                if unit:
                    decls.append(UnitDeclaration(note_id=note.note_id, unit=unit, scope="table", quote=frag_clean))
                continue
            matched = False
            for pat in _NOTE_UNIT_PATTERNS:
                m = pat.match(frag_clean)
                if not m:
                    continue
                unit = _clean_unit(m.group("unit"))
                if not unit:
                    continue
                target = _squash(m.group("target"))
                if note.marker:
                    decls.append(UnitDeclaration(note_id=note.note_id, unit=unit, scope="marker", target=note.marker, quote=frag_clean))
                else:
                    decls.append(UnitDeclaration(note_id=note.note_id, unit=unit, scope="target", target=target, quote=frag_clean))
                matched = True
                break
            if not matched and note.marker:
                # A marked note that is just a unit ("a mg/dL") applies to its
                # marked cells.
                unit = _clean_unit(frag_clean)
                if unit and len(frag_clean.split()) == 1:
                    decls.append(UnitDeclaration(note_id=note.note_id, unit=unit, scope="marker", target=note.marker, quote=frag_clean))
            elif not matched and re.search(r"\b(?:unit|units|measured in|expressed in)\b", frag_clean, re.IGNORECASE):
                unresolved.append(f"{note.note_id}: {frag_clean}")
    return decls, unresolved


_STAT_NOISE = frozenset({"mean", "median", "range", "sd", "se", "sem", "iqr", "ci", "n", "no", "number", "the", "of", "and", "or", "in", "at"})


def _label_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in _STAT_NOISE}


def _target_matches(target: str, label: str) -> bool:
    """A note target ("age", "Body mass index (BMI)") names a row/column
    label ("Mean age (range)", "Mean BMI (range)") when all its content words
    appear in the label, or its parenthesised abbreviation does."""
    if not target or not label:
        return False
    t_words = _label_words(re.sub(r"\([^)]*\)", " ", target))
    l_words = _label_words(label)
    if t_words and t_words <= l_words:
        return True
    abbrev = _ABBREV_RE.search(target)
    if abbrev and abbrev.group(1).lower() in {w for w in re.findall(r"[a-z0-9]+", label.lower())}:
        return True
    l_abbrev = _ABBREV_RE.search(label)
    return bool(l_abbrev and l_abbrev.group(1).lower() in t_words)


# ------------------------------------------------------------ quantities


def _num(s: str) -> str:
    from wmed.evidence.excerpts import canon_number

    return canon_number(s.replace("–", "-").replace("−", "-").replace(",", ""))


def _cell_parts(cell: str) -> list[dict] | None:
    """The numbers a cell states, grouped: primary, parenthetical, ± or ratio.
    None when the cell is not numeric (prose, a number with its own unit)."""
    text = _squash(cell)
    m = _COMPOSITE_RE.match(text)
    if not m:
        return None
    parts: list[dict] = []
    parts.append({"kind": "primary", "lo": _num(m.group("a")), "hi": _num(m.group("a_hi")) if m.group("a_hi") else None,
                  "cmp": (m.group("cmp") or "").strip() or None, "pct": bool(m.group("pct"))})
    if m.group("pmv"):
        parts.append({"kind": "pm", "lo": _num(m.group("pmv")), "hi": None, "cmp": None, "pct": False})
    if m.group("b"):
        parts.append({"kind": "paren", "lo": _num(m.group("b")), "hi": _num(m.group("b_hi")) if m.group("b_hi") else None,
                      "cmp": None, "pct": bool(m.group("b_pct"))})
    if m.group("ratio"):
        parts.append({"kind": "ratio", "lo": _num(m.group("ratio")), "hi": None, "cmp": None, "pct": False})
    return parts


def _unit_for_cell(table: SourceTable, r: int, c: int, decls: list[UnitDeclaration], any_header_unit: bool) -> tuple[str | None, UnitProvenance | None, str | None]:
    """(unit, provenance, conflict) for one body cell, or (None, None, None)."""
    candidates: list[tuple[str, UnitProvenance]] = []
    col_unit = table.column_units[c] if c < len(table.column_units) else None
    if col_unit:
        candidates.append((col_unit, UnitProvenance(origin=UnitOrigin.COLUMN_HEADER, location=f"column header {table.column_headers[c]!r}")))
    row_label = table.row_label(table.rows[r])
    row_unit = header_unit(row_label) if c > 0 else None
    if row_unit:
        candidates.append((row_unit, UnitProvenance(origin=UnitOrigin.ROW_HEADER, location=f"row header {row_label!r}")))
    cell_markers = table.markers.get(f"{r},{c}", [])
    column_header = table.column_headers[c] if c < len(table.column_headers) else ""
    for d in decls:
        if d.scope == "marker" and d.target in cell_markers:
            candidates.append((d.unit, UnitProvenance(origin=UnitOrigin.TABLE_NOTE, note_id=d.note_id,
                                                      location=f"table note {d.note_id} (marker {d.target!r}): {d.quote!r}")))
        elif d.scope == "target" and c > 0 and (_target_matches(d.target or "", row_label) or _target_matches(d.target or "", column_header)):
            candidates.append((d.unit, UnitProvenance(origin=UnitOrigin.TABLE_NOTE, note_id=d.note_id,
                                                      location=f"table note {d.note_id}: {d.quote!r}")))
    if not candidates:
        for d in decls:
            # A table-wide declaration applies only where nothing more
            # specific speaks: no header anywhere in the table declares a
            # unit for this cell, and nothing else named it.
            if d.scope == "table" and c > 0 and not col_unit and not row_unit:
                candidates.append((d.unit, UnitProvenance(origin=UnitOrigin.TABLE_NOTE, note_id=d.note_id,
                                                          location=f"table note {d.note_id} (whole table): {d.quote!r}")))
    if not candidates:
        return None, None, None
    units = {u.replace(" ", "").lower() for u, _ in candidates}
    if len(units) > 1:
        return None, None, "; ".join(f"{u} from {p.location}" for u, p in candidates)
    unit, prov = candidates[0]
    return unit, prov, None


def table_quantities(tables: list[SourceTable], artifact_sha256: str | None = None) -> tuple[list[Quantity], dict]:
    """Every number a table states, with the unit and statistic the table
    itself establishes for it, plus diagnostics (unresolved notes, conflicts).

    A cell that writes its own unit ("750 mg") yields a non-derived quantity
    (origin CELL) so callers can see it, but it is never part of the derived
    index — the verbatim text already carries it.
    """
    out: list[Quantity] = []
    diagnostics: dict = {"unresolved_note_units": [], "unit_conflicts": [], "note_unit_declarations": 0}
    for t in tables:
        decls, unresolved = note_unit_declarations(t)
        diagnostics["note_unit_declarations"] += len(decls)
        diagnostics["unresolved_note_units"].extend(f"{t.where()}: {u}" for u in unresolved)
        any_header_unit = any(t.column_units) or any(t.row_units)
        for r, row in enumerate(t.rows):
            label = t.row_label(row)
            section = t.row_sections[r] if r < len(t.row_sections) else ""
            context = [*t.context, *( [section] if section else [])]
            for c, cell in enumerate(row):
                if c == 0:
                    continue
                header = t.column_headers[c] if c < len(t.column_headers) else ""
                own = _CELL_UNIT_RE.match(_squash(cell))
                if own and _looks_like_unit(own.group("unit")):
                    out.append(Quantity(original_text=_squash(cell), value=_num(own.group("num")), unit=_fold_unit(own.group("unit")),
                                        unit_provenance=UnitProvenance(origin=UnitOrigin.CELL, location=_squash(cell)),
                                        statistic=Statistic.POINT, table_index=t.index, table_label=t.label or None,
                                        row_label=label, column_header=header, context=context,
                                        artifact_sha256=artifact_sha256, derived=False))
                    continue
                parts = _cell_parts(cell)
                if not parts:
                    continue
                unit, prov, conflict = _unit_for_cell(t, r, c, decls, any_header_unit)
                if conflict:
                    diagnostics["unit_conflicts"].append(f"{t.where()} row {label!r} col {header!r}: {conflict}")
                prim_stat, paren_stat, basis = _statistic_context(t, label, header)
                note_ids = [d.note_id for d in decls if prov is not None and d.note_id == prov.note_id]
                for part in parts:
                    kind = part["kind"]
                    if kind == "primary":
                        stat = Statistic.PERCENT if part["pct"] else (prim_stat or (Statistic.RANGE if part["hi"] else Statistic.POINT))
                        if prim_stat is None and paren_stat is None and not part["hi"] and not part["pct"] and len(parts) > 1:
                            stat = Statistic.UNKNOWN
                    elif kind == "paren":
                        stat = Statistic.PERCENT if part["pct"] else (paren_stat or Statistic.UNKNOWN)
                    elif kind == "pm":
                        stat = paren_stat or Statistic.UNKNOWN
                    else:
                        stat = Statistic.RATIO
                    q_unit, q_prov = unit, prov
                    if part["pct"]:
                        q_unit, q_prov = "%", UnitProvenance(origin=UnitOrigin.CELL, location=_squash(cell))
                    elif kind == "ratio":
                        q_unit, q_prov = None, None
                    out.append(Quantity(
                        original_text=_squash(cell), value=part["lo"], value_hi=part["hi"], comparator=part["cmp"],
                        unit=_fold_unit(q_unit) if q_unit else None, unit_provenance=q_prov, statistic=stat,
                        statistic_basis=basis if stat is not Statistic.UNKNOWN else None,
                        table_index=t.index, table_label=t.label or None, row_label=label, column_header=header,
                        note_ids=note_ids, context=context, artifact_sha256=artifact_sha256,
                        derived=q_prov is not None and q_prov.origin is not UnitOrigin.CELL, unit_conflict=conflict,
                    ))
    return out, diagnostics


def _fold_unit(unit: str) -> str:
    """The unit as the tokenizer will read it in a claim, so a derived pairing
    and a claim quantity compare on the same token (kg/m2 stays compound)."""
    return _squash(unit)


#: Header of the derived block. The wording is load-bearing: anything
#: downstream that sees it must treat the lines as our inference about the
#: table's layout, never as the source's own sentence.
DERIVED_HEADER = (
    "[DERIVED TABLE INDEX — generated by wmed by pairing a number in a table cell with the "
    "unit its column header, row header or a scoped table note declares. NOT verbatim source text; "
    f"not quotable as an excerpt. extraction {EXTRACTION_VERSION}]"
)


def derived_unit_index(tables: list[SourceTable], artifact_sha256: str | None = None) -> str:
    """Table numbers paired with the unit the table establishes for them.

    One line per derived pairing, naming the table, the row label, the
    column header, the statistic and the exact declaration the unit came
    from, so a reader can check the inference against the rendition above
    it. The LAST field is the pairing and the only field a claim may match.
    Empty string when no table lends a unit to any cell — most documents.
    """
    qs, _ = table_quantities(tables, artifact_sha256)
    lines: list[str] = []
    for q in qs:
        if not q.derived or not q.unit or q.unit_provenance is None:
            continue
        where = next((t.where() for t in tables if t.index == q.table_index), f"table {q.table_index}")
        stat = q.statistic.value if q.statistic is not Statistic.UNKNOWN else "statistic not stated"
        lines.append(
            f"{where} | row {q.row_label} | {q.column_header} | {stat} | unit from {q.unit_provenance.location} | {q.pairing()}"
        )
    if not lines:
        return ""
    return DERIVED_HEADER + "\n" + "\n".join(dict.fromkeys(lines))


def derived_pairings(index_text: str | None) -> list[str]:
    """The value-and-unit pairing of each derived line, and nothing else.

    A derived line is ``<where> | row <label> | <header> | <statistic> |
    unit from <declaration> | <value unit>``. Only the last field is the
    inference; the rest is provenance for a human reader. Independent review
    found that searching the WHOLE line let a numeric row label sit next to
    the header's unit: row ``12`` under ``Weight (kg)`` made "12 kg" look
    present when the table says 40 kg, and softened a HARD absence finding.
    Matching is therefore against the pairing alone.
    """
    if not index_text:
        return []
    out: list[str] = []
    for line in index_text.splitlines():
        if not line.strip() or line.startswith("[DERIVED TABLE INDEX"):
            continue
        out.append(line.rsplit(" | ", 1)[-1].strip())
    return out
