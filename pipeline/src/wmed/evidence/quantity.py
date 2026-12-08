"""One structured quantity, shared by extraction, packet rules and preflight.

Production-reliability assignment (2026-09-17), §4. A quantity read out of a
source table used to be a string — ``"0.16 min"`` — pasted into a derived
index, and everything about HOW that pairing was made (which header, which
row, which note) was only readable by a human. That is not enough once units
can come from a table note (``age is measured in years``), a row header, a
footnote marker or a composite cell (``20.7 (18–26)``): a downstream check has
to be able to ask "where did this unit come from, and what statistic is the
number in parentheses?" and get a machine-readable answer, or it will guess.

``Quantity`` is that answer. It is deliberately the same shape whether it was
read from a table (``derived=True``: our reading of the layout) or from a
claim (``derived=False``). The verbatim source text is never modified; a
``Quantity`` carries ``original_text`` beside its parsed fields precisely so a
derived pairing can never masquerade as a quotation.

Nothing here decides support. ``wmed.evidence.packet_rules`` and the
verification preflight consume these; this module only represents.
"""

from __future__ import annotations

import re
from enum import Enum

from pydantic import BaseModel, Field

#: Bumped whenever the table/quantity derivation changes meaning. Recorded on
#: every derived quantity and in extraction diagnostics so a stored reading can
#: be told apart from a later one.
EXTRACTION_VERSION = "2026-09-17.1"


class UnitOrigin(str, Enum):
    """Where the unit paired with a number was established."""

    CELL = "cell"  # written in the cell itself, next to the number
    COLUMN_HEADER = "column_header"
    ROW_HEADER = "row_header"
    TABLE_NOTE = "table_note"  # a footnote / note scoped to the table, a target or a marker
    CLAIM = "claim"  # written in the claim text (non-derived)
    NONE = "none"  # no unit could be established


class Statistic(str, Enum):
    """What kind of number this is, when the source says so."""

    POINT = "point"  # a plain value / threshold / dose
    MEAN = "mean"
    MEDIAN = "median"
    RANGE = "range"
    SD = "sd"
    SE = "se"
    IQR = "iqr"
    CI = "ci"
    COUNT = "count"
    PERCENT = "percent"
    RATIO = "ratio"
    #: The source gave a parenthetical/± figure and nothing in the table says
    #: what it is. Never resolved by guessing.
    UNKNOWN = "unknown"


class UnitProvenance(BaseModel):
    origin: UnitOrigin
    #: The exact text that establishes the unit, quoted, plus where it sits.
    location: str = ""
    #: Note id (JATS ``fn`` id / synthesized) when the origin is a table note.
    note_id: str | None = None


class Quantity(BaseModel):
    """A number (or range) with everything known about how it was read."""

    #: The cell or claim fragment exactly as written.
    original_text: str
    #: Canonical numbers (``wmed.evidence.excerpts.canon_number`` form).
    value: str
    value_hi: str | None = None
    comparator: str | None = None
    #: Canonical unit token (the tokenizer's alias-folded form), or None.
    unit: str | None = None
    unit_provenance: UnitProvenance | None = None
    statistic: Statistic = Statistic.UNKNOWN
    #: What established ``statistic`` ("row header 'Mean age (range)'").
    statistic_basis: str | None = None
    # -- table location (derived quantities) ---------------------------------
    table_index: int | None = None
    table_label: str | None = None
    row_label: str | None = None
    column_header: str | None = None
    note_ids: list[str] = Field(default_factory=list)
    #: Caption, spanning-row and section context: the population / subgroup /
    #: condition the row sits under, as the table states it.
    context: list[str] = Field(default_factory=list)
    # -- identity -------------------------------------------------------------
    artifact_sha256: str | None = None
    extraction_version: str = EXTRACTION_VERSION
    #: True when the pairing is OUR inference about a table's layout. False
    #: for a quantity read from a claim or written with its unit in the cell.
    derived: bool = True
    #: Set when a unit could not be established because two declarations
    #: disagree (column vs row header, note vs header). The quantity then has
    #: ``unit=None`` and this names the conflict.
    unit_conflict: str | None = None

    def pairing(self) -> str:
        """``<value> <unit>`` / ``<lo> <unit> to <hi> <unit>`` — the ONLY part
        of a derived index line a claim may match against."""
        unit = self.unit or ""
        parts = [f"{self.value} {unit}".strip()]
        if self.value_hi is not None:
            parts.append(f"{self.value_hi} {unit}".strip())
        text = " to ".join(parts)
        return f"{self.comparator} {text}" if self.comparator else text

    @property
    def numbers(self) -> list[str]:
        return [v for v in (self.value, self.value_hi) if v is not None]


# ------------------------------------------------------------ regimen fields

#: Time units (canonical tokens) — the ones a dose interval or period uses.
TIME_UNITS = frozenset({"h", "min", "s", "d", "wk", "mo", "y"})
#: Amount units a dose is measured in.
AMOUNT_UNITS = frozenset({"mg", "g", "mcg", "kg", "ml", "l", "dl", "mmol", "meq", "iu", "unit", "vial",
                          "tablet", "dose", "puff", "mg/kg", "mcg/kg", "ml/kg"})

_INTERVAL_LEAD = re.compile(r"(?:every|each|q|per)\s*$", re.IGNORECASE)
_PERIOD_LEAD = re.compile(r"(?:in|over|within|during|per)\s*(?:a|an|any|the)?\s*$", re.IGNORECASE)
_MAX_LEAD = re.compile(r"(?:max(?:imum)?|not (?:to )?exceed(?:ing)?|up to|no more than|at most|ceiling(?: of)?|cumulative(?: dose)?(?: of)?)\s*(?:of|dose|daily|total)?\s*(?:of)?\s*$",
                       re.IGNORECASE)


class RegimenFields(BaseModel):
    """Dose amount, dosing interval, maximum and the period a maximum applies
    to, as DISTINCT fields. ``"16 mg in 24 hours"`` is an amount and a period;
    it is not a 24-mg dose, and it is not a 24-hour dosing interval."""

    amount: Quantity | None = None
    interval: Quantity | None = None
    maximum: Quantity | None = None
    period: Quantity | None = None
    frequency_text: str | None = None
    #: Quantities the parser could not place in a field (left for the caller).
    other: list[Quantity] = Field(default_factory=list)


def claim_quantity_objects(text: str) -> list[tuple[Quantity, int]]:
    """The claim's quantities as ``Quantity`` objects with their offsets."""
    from wmed.evidence.excerpts import _QTY_RE, claim_quantities

    found = claim_quantities(text)
    by_key = {(q.value, q.unit): q for q in found}
    out: list[tuple[Quantity, int]] = []
    seen: set[tuple[str, str | None]] = set()
    for m in _QTY_RE.finditer(text):
        from wmed.evidence.excerpts import canon_number

        lo = canon_number(m.group(1))
        hi = canon_number(m.group(2)) if m.group(2) else None
        cq = next((q for k, q in by_key.items() if k[0] == lo), None)
        if cq is None or (lo, cq.unit) in seen:
            continue
        seen.add((lo, cq.unit))
        out.append((Quantity(original_text=m.group(0).strip(), value=lo, value_hi=hi, unit=cq.unit,
                             comparator=cq.comparator, derived=False,
                             unit_provenance=UnitProvenance(origin=UnitOrigin.CLAIM if cq.unit else UnitOrigin.NONE,
                                                            location=m.group(0).strip()),
                             statistic=Statistic.RANGE if hi else Statistic.POINT), m.start()))
    return out


def regimen_fields(statement: str) -> RegimenFields:
    """Split a regimen statement into amount / interval / maximum / period.

    Deterministic and conservative: a quantity is placed only when the words
    immediately before it say what it is ("every 6 hours" → interval; "in 24
    hours" → period; "maximum 16 mg" → maximum). The first amount-unit
    quantity with no such lead is the dose amount. Anything else stays in
    ``other`` rather than being forced into a field.
    """
    out = RegimenFields()
    for q, start in claim_quantity_objects(statement):
        before = statement[:start]
        if q.unit in TIME_UNITS:
            if _INTERVAL_LEAD.search(before) and out.interval is None:
                out.interval = q
                continue
            if _PERIOD_LEAD.search(before) and out.period is None:
                out.period = q
                continue
        if q.unit in AMOUNT_UNITS or (q.unit and "/" in q.unit):
            if _MAX_LEAD.search(before) and out.maximum is None:
                out.maximum = q
                continue
            if out.amount is None:
                out.amount = q
                continue
        out.other.append(q)
    freq = re.search(r"\b(once|twice|three times|four times|bid|tid|qid|daily|nightly|q\d+h|every \d+\s*(?:h|hours?|min|minutes?|days?))\b",
                     statement, re.IGNORECASE)
    if freq:
        out.frequency_text = freq.group(0)
    return out


def structured_field_contradictions(value: str | None, unit: str | None, statement: str) -> list[str]:
    """A claim's structured ``value``/``unit`` fields against its statement.

    Reports a contradiction ONLY when the statement carries the same number
    with a DIFFERENT unit and never with the claimed unit — the "24-hour
    period recorded as a 24-mg dose" shape. A number the statement does not
    mention at all, or mentions without any unit, is not a contradiction
    (that is for the source-support rules to judge).
    """
    from wmed.evidence.excerpts import _KNOWN_UNITS, _UNIT_ALIASES, _stem, canon_number

    if not value or not unit:
        return []
    u = unit.strip().lower().replace(" ", "")
    folded = _stem(_UNIT_ALIASES.get(u, u))
    # Only a plain unit token and a plain numeric value field are compared:
    # a composite value ("17%; 1.6 lives saved/100 patients") or a prose
    # "unit" ("relative mortality reduction; ...") is not one quantity, and
    # judging it here would be a guess (helicopter-hems v9, 2026-09-17).
    if folded not in _KNOWN_UNITS or not re.fullmatch(r"\s*[<>≤≥]?\s*\d+(?:[.,]\d+)?(?:\s*(?:to|-|–|—)\s*\d+(?:[.,]\d+)?)?\s*", value):
        return []
    claimed = {canon_number(n) for n in re.findall(r"\d+(?:[.,]\d+)?", value.replace(",", ""))}
    if not claimed:
        return []
    found = claim_quantity_objects(statement)
    problems: list[str] = []
    for n in sorted(claimed):
        with_unit = [q for q, _ in found if q.value == n or q.value_hi == n]
        if not with_unit:
            continue
        same = [q for q in with_unit if q.unit == folded or (q.unit and folded.startswith(q.unit))]
        different = [q for q in with_unit if q.unit and q.unit != folded and not folded.startswith(q.unit)]
        if not same and different:
            problems.append(
                f"structured fields say {n} {unit} but the statement gives {n} only as "
                f"{', '.join(sorted({q.original_text for q in different}))}; a period or interval is not a dose"
            )
    return problems
