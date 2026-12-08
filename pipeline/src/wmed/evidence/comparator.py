"""Did the PDF extractor keep the DIRECTION of a threshold?

THE FAILURE THIS EXISTS FOR. A loud extraction failure is safe: nobody reads
garbage into a chapter. The dangerous one is silent. The ICAR MedCom avalanche
recommendations set every threshold in a symbol font, and the two extractors
available here fail differently on it:

    source        "burial time ≤60 minutes"
    pypdf         "burial time /C2060 minutes"     glyph name kept, unreadable
    PyMuPDF       "burial time  60 minutes"        comparator DELETED, readable

The second is the one that gets published. The number survives, the sentence
still parses, and "resuscitate if buried at most 60 minutes" has quietly become
"…60 minutes" — a threshold with no direction, which a reader completes from
their own expectation. The same shape inverts a potassium cut-off or a core
temperature.

WHAT THIS MODULE DECIDES. Given two text representations of the same PDF, it
reports the comparator-bearing quantities where they materially disagree. Only
that. It does not extract, does not choose a winner, does not edit a source and
does not touch a claim. Everything it reports is localized to one quantity, so
an ambiguous threshold never condemns the rest of a document.

WHAT COUNTS AS MATERIAL. The comparator attached to a quantity, normalized: `≤`
and `<=` and "at most" are the same relation, `≤ 60 min` and `≤60 min` are the
same quantity, and `<` and `≤` are NOT — a strict bound and an inclusive one are
different clinical instructions. A representation that offers an unresolved
glyph name where the other offers a comparator has not confirmed anything: that
is disagreement, and it is reported as such rather than resolved by preferring
whichever extractor happens to be first.

GLYPH NAMES ARE NEVER GUESSED. `_KNOWN_GLYPHS` substitutes only the codes proved
against a publisher's own distributed abstract during the 2026-09-09 avalanche
run — the one substitution §3F sanctions, exact and tested. An unrecognized
`/Cnnn` is never split or guessed: it yields no quantity and is reported.
"""

from __future__ import annotations

import re
import unicodedata
from enum import Enum

from pydantic import BaseModel, Field

#: Relations that change what a threshold means. Written as the normalized form
#: each spelling maps to; `=` and `±` are included because a value stated as
#: approximate or exact is not the same instruction either.
LT = "<"
LTE = "≤"
GT = ">"
GTE = "≥"
EQ = "="
PM = "±"

#: Symbol spellings. Longest first where one is a prefix of another.
_SYMBOL_FORMS: tuple[tuple[str, str], ...] = (
    ("<=", LTE),
    (">=", GTE),
    ("≤", LTE),
    ("≥", GTE),
    ("⩽", LTE),
    ("⩾", GTE),
    ("<", LT),
    (">", GT),
    ("±", PM),
    ("+/-", PM),
)

#: Word spellings that carry the same relation. Deliberately short: this is a
#: safety check on typography, not a natural-language parser, and every entry
#: here is a phrase a guideline uses immediately before a quantity.
_WORD_FORMS: tuple[tuple[str, str], ...] = (
    ("less than or equal to", LTE),
    ("greater than or equal to", GTE),
    ("no more than", LTE),
    ("no less than", GTE),
    ("not more than", LTE),
    ("not less than", GTE),
    ("at least", GTE),
    ("at most", LTE),
    ("up to", LTE),
    ("less than", LT),
    ("greater than", GT),
    ("more than", GT),
    ("under", LT),
    ("over", GT),
    ("below", LT),
    ("above", GT),
    ("exceeding", GT),
)

#: Type-1 glyph names for comparators, proved against the publisher's own
#: abstract of Resuscitation 2023;184:109708 as distributed by PubMed
#: (PMID 36709825) during the avalanche run. Nothing is added here without that
#: kind of external proof: a guessed mapping is worse than a reported ambiguity.
_KNOWN_GLYPHS: dict[str, str] = {
    "/C20": LTE,
    "/C21": GTE,
}

#: Known glyph names, longest first, so `/C211` is never read as `/C21` + "1".
_KNOWN_GLYPH_RE = re.compile(
    "|".join(re.escape(g) for g in sorted(_KNOWN_GLYPHS, key=len, reverse=True))
)
#: Any remaining Type-1 glyph name. One of these standing where a comparator
#: belongs means the representation cannot be read, not that no comparator was
#: there — and because a name may be fused to the digits that followed it
#: ("/C2060"), the split is unrecoverable for a code we do not know. So an
#: unknown token yields no quantity at all and is reported separately: silence
#: is the one outcome this module may not produce.
_GLYPH_TOKEN_RE = re.compile(r"/C\d+")

#: A number, optionally a decimal or a range endpoint, followed by an optional
#: unit word. The unit is captured only to key quantities against each other;
#: unit semantics live in `wmed.publication.numeric` and are not duplicated.
_NUMBER_RE = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)?)")

#: How far before a number a comparator may sit and still govern it. A window
#: rather than adjacency, because typography inserts spaces, line breaks and
#: the occasional stray glyph between the two.
_LOOKBACK = 28


class Agreement(str, Enum):
    AGREE = "agree"
    #: The representations state different relations for the same quantity.
    COMPARATOR_CONFLICT = "comparator_conflict"
    #: One states a relation, the other states none.
    COMPARATOR_LOST = "comparator_lost"
    #: At least one representation offers an unresolved glyph name here.
    GLYPH_UNRESOLVED = "glyph_unresolved"


class Quantity(BaseModel):
    """One number and the relation attached to it, as one representation reads it."""

    number: str
    unit: str = ""
    comparator: str = ""
    #: True when an unresolved glyph name sits where a comparator would.
    glyph_unresolved: bool = False
    context: str = ""

    @property
    def key(self) -> tuple[str, str]:
        return (self.number, self.unit)

    def context_tokens(self) -> frozenset[str]:
        """The words around this quantity, for deciding whether two readings are
        of the SAME occurrence. Digits are dropped: a document states "35 °C"
        dozens of times and only the surrounding words tell them apart."""
        return frozenset(
            w for w in re.findall(r"[a-z]{3,}", self.context.lower()) if w != "glyph"
        )


class Disagreement(BaseModel):
    """One quantity two representations do not read the same way."""

    number: str
    unit: str = ""
    kind: Agreement
    left: str = ""
    right: str = ""
    left_context: str = ""
    right_context: str = ""

    def describe(self) -> str:
        left = self.left or "(no comparator)"
        right = self.right or "(no comparator)"
        return (
            f"{self.number}{(' ' + self.unit) if self.unit else ''}: "
            f"{self.kind.value} — one extraction reads {left!r}, the other {right!r}"
        )


class ComparatorAudit(BaseModel):
    """The comparator-safety verdict for one source, localized to quantities."""

    source_id: str = ""
    #: False when only one representation could be produced. Never a block: an
    #: absent second extractor is a missing capability, not evidence of harm.
    compared: bool = False
    reason: str = ""
    quantities_compared: int = 0
    disagreements: list[Disagreement] = Field(default_factory=list)
    #: Glyph names neither representation could resolve. Never silent: a code
    #: this module has not proved may be fused to the digits that followed it,
    #: so the quantity it governs cannot be audited at all.
    unresolved_glyphs: list[str] = Field(default_factory=list)

    @property
    def ambiguous(self) -> bool:
        return bool(self.disagreements) or bool(self.unresolved_glyphs)

    def numbers(self) -> set[str]:
        """The bare numbers whose direction is in doubt."""
        return {d.number for d in self.disagreements}


def _normalize(text: str) -> str:
    """Fold typography that never changes a relation: NFKC, non-breaking and
    exotic spaces, unicode minus, and runs of whitespace."""
    out = unicodedata.normalize("NFKC", text)
    out = out.replace("−", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", out)


def _resolve_glyphs(text: str) -> tuple[str, list[str]]:
    """Substitute the PROVED glyph names, isolate the rest, and say which.

    Known names are replaced by the comparator they were shown to be, which is
    the one substitution §3F sanctions: exact and tested. Everything else is
    spaced out and returned so the caller can report it — an unknown `/C99` may
    be fused to the digits that followed it, the split is unrecoverable, and a
    guessed split would invent a number.
    """
    resolved = _KNOWN_GLYPH_RE.sub(lambda m: _KNOWN_GLYPHS[m.group(0)], text)
    unknown = _GLYPH_TOKEN_RE.findall(resolved)
    return _GLYPH_TOKEN_RE.sub(" ⟪glyph⟫ ", resolved), unknown


def _comparator_before(window: str) -> tuple[str, bool]:
    """The relation governing a number, read from the text just before it.

    Returns the normalized comparator and whether an unresolved glyph name sits
    where one would. Symbols win over words when both appear, because a symbol
    is what the source actually set; the word list exists for guidelines that
    spell the relation out.
    """
    if "⟪glyph⟫" in window:
        return "", True
    # NEAREST wins, not first-listed. A window ending "p < 0.001 … slope -3.3 ±"
    # contains both `<` and `±`, and only the one adjacent to the number governs
    # it; scanning in table order reported a conflict between two extractions
    # that both read `±` (altitude corpus, 2026-09-09).
    best_at, best_rel, best_len = -1, "", 0
    for form, rel in _SYMBOL_FORMS:
        at = window.rfind(form)
        # A tie means one spelling contains another ("<=" and "<" both end here);
        # the longer spelling is the one the source actually set.
        if at >= 0 and (at > best_at or (at == best_at and len(form) > best_len)):
            best_at, best_rel, best_len = at, rel, len(form)
    if best_rel:
        return best_rel, False
    low = window.lower()
    for form, rel in _WORD_FORMS:
        if re.search(rf"\b{re.escape(form)}\s*$", low):
            return rel, False
    return "", False


def quantities(text: str) -> tuple[list[Quantity], list[str]]:
    """Every number in `text` with the relation that governs it, plus any
    unresolved glyph names the representation still contains."""
    norm, unknown = _resolve_glyphs(_normalize(text))
    out: list[Quantity] = []
    for m in _NUMBER_RE.finditer(norm):
        start = m.start()
        window = norm[max(0, start - _LOOKBACK) : start]
        comparator, glyph = _comparator_before(window)
        tail = norm[m.end() : m.end() + 24]
        unit_m = re.match(r"\s*(°?[A-Za-zµ%]+(?:\s*/\s*[A-Za-z]+)?)", tail)
        out.append(
            Quantity(
                number=m.group(1).replace(",", "."),
                unit=(unit_m.group(1).strip().lower() if unit_m else ""),
                comparator=comparator,
                glyph_unresolved=glyph,
                context=norm[max(0, start - _LOOKBACK) : m.end() + 24].strip(),
            )
        )
    return out, unknown


#: How alike two contexts must be before the same number in two extractions is
#: treated as the same OCCURRENCE. Calibrated on the published corpus
#: (2026-09-09): below this, a reference-list "40." was being compared against a
#: body sentence's "above 40 °C" and reported as a lost comparator, which is the
#: single false-positive mode this check has.
_SAME_OCCURRENCE_OVERLAP = 0.5
_MIN_SHARED_CONTEXT_WORDS = 2


def _same_occurrence(a: Quantity, b: Quantity) -> float:
    """How confident are we that these are the same sentence, 0 when not?"""
    ta, tb = a.context_tokens(), b.context_tokens()
    if not ta or not tb:
        return 0.0
    shared = ta & tb
    if len(shared) < _MIN_SHARED_CONTEXT_WORDS:
        return 0.0
    ratio = len(shared) / min(len(ta), len(tb))
    return ratio if ratio >= _SAME_OCCURRENCE_OVERLAP else 0.0


def _pair_occurrences(
    left: list[Quantity], right: list[Quantity]
) -> list[tuple[Quantity, Quantity]]:
    """Match each left quantity to the right one that is most plausibly the same
    occurrence of it. A quantity with no confident partner is NOT reported: two
    extractors segment columns, footers and reference lists differently, and a
    number present in one layout and not the other is a difference in what was
    extracted, never a difference about what a comparator means."""
    by_key: dict[tuple[str, str], list[Quantity]] = {}
    for q in right:
        by_key.setdefault(q.key, []).append(q)
    pairs: list[tuple[Quantity, Quantity]] = []
    used: set[int] = set()
    for lq in left:
        best, best_score = None, 0.0
        for rq in by_key.get(lq.key, []):
            if id(rq) in used:
                continue
            score = _same_occurrence(lq, rq)
            if score > best_score:
                best, best_score = rq, score
        if best is not None:
            used.add(id(best))
            pairs.append((lq, best))
    return pairs


def compare_representations(
    left: str,
    right: str,
    *,
    source_id: str = "",
    numbers: set[str] | None = None,
) -> ComparatorAudit:
    """Where do two extractions of the same PDF disagree about a direction?

    `numbers` narrows the audit to the quantities a packet actually uses, which
    is the point of the exercise: a disagreement in a reference list is not a
    clinical risk, and reporting it would bury the ones that are.

    Quantities are paired by their surrounding words, not by their value alone.
    Without that, the "40" of a numbered reference is compared against the
    "above 40 °C" of a recommendation and the check invents a threshold loss.
    """
    audit = ComparatorAudit(source_id=source_id, compared=True)
    want = {str(n) for n in (numbers or set())}
    left_list, left_unknown = quantities(left)
    right_list, right_unknown = quantities(right)
    audit.unresolved_glyphs = sorted(set(left_unknown) | set(right_unknown))
    if want:
        left_list = [q for q in left_list if q.number in want]
    for lq, rq in _pair_occurrences(left_list, right_list):
        audit.quantities_compared += 1
        if lq.glyph_unresolved or rq.glyph_unresolved:
            kind = Agreement.GLYPH_UNRESOLVED
        elif lq.comparator == rq.comparator:
            continue
        elif not lq.comparator or not rq.comparator:
            kind = Agreement.COMPARATOR_LOST
        else:
            kind = Agreement.COMPARATOR_CONFLICT
        audit.disagreements.append(
            Disagreement(
                number=lq.number,
                unit=lq.unit,
                kind=kind,
                left="/C?" if lq.glyph_unresolved else lq.comparator,
                right="/C?" if rq.glyph_unresolved else rq.comparator,
                left_context=lq.context,
                right_context=rq.context,
            )
        )
    return audit


def alternate_pdf_text(content: bytes) -> tuple[str | None, str]:
    """A second reading of a PDF, or the reason there is not one.

    PyMuPDF is NOT a pipeline dependency and must never become one through this
    door: without it the audit reports that it could not compare, and nothing
    blocks. An extractor that cannot run is a missing capability, not evidence
    that a source is safe or unsafe.
    """
    try:
        import pymupdf  # optional: resolved per call, never a hard dependency
    except ImportError:
        return None, "PyMuPDF is not installed; only one representation is available"
    try:
        with pymupdf.open(stream=content, filetype="pdf") as doc:
            text = "\n".join(page.get_text("text") for page in doc)
    except Exception as exc:  # noqa: BLE001 — a corrupt PDF must not crash an audit
        return None, f"PyMuPDF could not read this PDF ({type(exc).__name__})"
    return (text or None), ("PyMuPDF extracted no text" if not text else "")


def audit_pdf(
    content: bytes,
    primary_text: str,
    *,
    source_id: str = "",
    numbers: set[str] | None = None,
) -> ComparatorAudit:
    """Compare the stored text of a PDF against a second extraction of it."""
    alt, reason = alternate_pdf_text(content)
    if alt is None:
        return ComparatorAudit(source_id=source_id, compared=False, reason=reason)
    return compare_representations(primary_text, alt, source_id=source_id, numbers=numbers)
