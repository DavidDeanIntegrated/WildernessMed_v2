"""How badly did this PDF extract? — diagnostics, not repairs.

Backlog item 3. A PDF is the only source format whose text can arrive
plausible and wrong. The lightning run recorded the worst case: a symbol-font
guideline whose "<" and ">" both decoded to the same glyph escape, so every
threshold lost its DIRECTION while reading as ordinary prose — and because
both extractors failed identically, the two-extractor comparator reported
clean. Agreement is not correctness, and nothing here treats it as such.

What this module does is name the damage it can see, in the extracted text
itself:

* glyph substitution — ``/C14``, private-use code points, replacement
  characters where a comparator or a Greek letter should be;
* justified spacing — ``t h e  p a t i e n t``, where a justified column has
  had a space inserted between every letter;
* split units — ``mm ol/l``, ``m g``, ``15 m in``: a unit token broken by an
  intra-word space, which makes the quantity unlexable;
* interleaved columns — a two-column page read straight across, so sentences
  from different columns alternate;
* lost ligatures — ``ef cacy``, ``in ammation``.

Every finding is a statement about the EXTRACTION, never about the work.
Nothing is repaired: a split unit is reported so a human (or a targeted
re-extraction) can resolve it, because guessing that ``m g`` meant ``mg``
is exactly the kind of guess that puts an invented dose in a chapter. The
one thing this module will not do is declare a PDF sound; the best it says
is that it found nothing, which is not the same statement.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field


class QualityProblem(BaseModel):
    kind: str
    detail: str
    #: How many times the pattern occurs; a count, never a score.
    occurrences: int = 0
    #: Up to three verbatim excerpts, so the finding can be checked.
    samples: list[str] = Field(default_factory=list)


class PdfQuality(BaseModel):
    chars: int = 0
    problems: list[QualityProblem] = Field(default_factory=list)
    #: True when a problem was found that makes NUMBERS unreliable — a
    #: comparator or a unit damaged, or a reading order that puts a value
    #: under the wrong label. The honest trigger for rendering the page and
    #: reading it, which is the only thing that caught the lightning
    #: corruption.
    numbers_unreliable: bool = False
    #: What the line breaks said about reading order, kept whether or not it
    #: produced a finding, so "measured and fine" is distinguishable from
    #: "never measured".
    column_order: ColumnOrder | None = None

    @property
    def kinds(self) -> list[str]:
        return [p.kind for p in self.problems]

    def message(self) -> str:
        if not self.problems:
            return f"no extraction damage detected in {self.chars:,} chars (not a guarantee of correctness)"
        lines = [f"{len(self.problems)} extraction problem(s) in {self.chars:,} chars:"]
        for p in self.problems:
            lines.append(f"  {p.kind} x{p.occurrences}: {p.detail}")
            for s in p.samples:
                lines.append(f"      {s}")
        if self.numbers_unreliable:
            lines.append(
                "  NUMBERS ARE UNRELIABLE in this extraction: a comparator or a unit is damaged. "
                "Render the page and read the value; do not infer it from the text."
            )
        return "\n".join(lines)


#: A font-encoding escape pypdf emits when a glyph has no Unicode mapping.
_GLYPH_ESCAPE = re.compile(r"/C\d{1,3}\b")
#: Private-use area and the replacement character: a glyph that did not map.
_UNMAPPED = re.compile(r"[-�]")
#: A run of single characters separated by spaces: justified-column damage.
_SPACED_LETTERS = re.compile(r"(?:\b[A-Za-z] ){4,}[A-Za-z]\b")
#: Unit tokens broken by an intra-word space, next to a number.
_SPLIT_UNIT = re.compile(
    r"\d\s*(?:"
    r"m\s+m\s*ol|mm\s+ol|m\s+g\b|m\s+l\b|m\s+in\b|k\s+g\b|m\s+m\s*Hg|"
    r"µ\s+g\b|m\s+mol|n\s+g\b|m\s+cg\b"
    r")",
    re.IGNORECASE,
)
#: Ligature loss leaves a space where fi/fl/ff was.
_LOST_LIGATURE = re.compile(
    r"\b(?:ef\s+cacy|in\s+ammation|signi\s+cant|bene\s+t|con\s+rm|classi\s+cation|"
    r"identi\s+ed|speci\s+c|suf\s+cient|dif\s+cult)\w*",
    re.IGNORECASE,
)


def _samples(rx: re.Pattern, text: str, width: int = 40) -> list[str]:
    out: list[str] = []
    for m in rx.finditer(text):
        start, end = max(0, m.start() - width), min(len(text), m.end() + width)
        out.append(" ".join(text[start:end].split()))
        if len(out) == 3:
            break
    return out


#: A line ending in a word broken by a hyphen or a soft hyphen. The letter
#: before it matters: "South-" at a line end is a compound, not a word break,
#: and the displacement test below is what tells the two apart.
_HYPHEN_BREAK = re.compile(r"[a-z][\-\u00ad]$")
#: Enough broken words to say anything at all about reading order.
_MIN_HYPHEN_BREAKS = 20
#: A word broken across a line must be completed by the line that FOLLOWS it.
#: Below this, something is coming between them.
_CONTINUATION_FLOOR = 0.85
#: …and interleaving specifically means the completion moved DOWN one line,
#: which is what separates a spliced second column from a document that
#: simply hyphenates compounds at line ends.
_DISPLACEMENT = 0.20


class ColumnOrder(BaseModel):
    """What the line breaks say about this text's reading order.

    Rates over the whole document, never raw counts: 2,066 short lines reads
    as catastrophic, while the same signal as "69% of lines are short" reads
    as what it is, a chapter with a long table of contents.
    """

    lines: int = 0
    #: Short, unterminated lines as a fraction. High in EVERY two-column PDF
    #: and every document with headings, so on its own it means nothing.
    short_line_ratio: float = 0.0
    #: Words broken across a line end; the evidence this test runs on.
    hyphen_breaks: int = 0
    #: How often the break is completed by the NEXT line (normal), and by the
    #: line after it instead (a second stream in between).
    continues_next: float | None = None
    continues_two_down: float | None = None

    @property
    def displacement(self) -> float | None:
        if self.continues_next is None or self.continues_two_down is None:
            return None
        return round(self.continues_two_down - self.continues_next, 3)

    @property
    def interleaved(self) -> bool:
        d = self.displacement
        return (
            self.hyphen_breaks >= _MIN_HYPHEN_BREAKS
            and self.continues_next is not None
            and self.continues_next < _CONTINUATION_FLOOR
            and d is not None
            and d >= _DISPLACEMENT
        )

    @property
    def undecidable(self) -> bool:
        """Short-line-heavy, with too few broken words to judge either way.

        Reported as its own thing. "We cannot tell" and "we looked and found
        nothing" are different statements and must not share a label.
        """
        return self.short_line_ratio > 0.6 and self.hyphen_breaks < _MIN_HYPHEN_BREAKS


def column_order(text: str) -> ColumnOrder:
    """Measure reading order from where broken words are completed.

    The old test counted short unterminated lines and fired on 2,066 of them
    in a US Army cold-injury chapter whose front matter is a table of
    contents, and on 459 in a journal article that is simply set in two
    hard-wrapped columns. Neither was interleaved. Counting the shape of a
    column is not evidence about its ORDER.

    A word broken across a line end is, because it has a correct answer: the
    fragment must be completed by the line that follows it. Across all 49
    stored PDFs that holds 88-100% of the time; splice a second stream in
    between and next-line completion collapses while completion one line
    further down rises to ~0.98.
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    out = ColumnOrder(lines=len(lines))
    if len(lines) < 40:
        return out
    short = sum(1 for ln in lines if 15 < len(ln) < 55 and not ln.endswith((".", ":", ";", "?", "!")))
    out.short_line_ratio = round(short / len(lines), 3)
    nxt = two = 0
    for i, ln in enumerate(lines[:-2]):
        if not _HYPHEN_BREAK.search(ln):
            continue
        out.hyphen_breaks += 1
        if lines[i + 1][:1].islower():
            nxt += 1
        if lines[i + 2][:1].islower():
            two += 1
    if out.hyphen_breaks:
        out.continues_next = round(nxt / out.hyphen_breaks, 3)
        out.continues_two_down = round(two / out.hyphen_breaks, 3)
    return out


def assess(text: str | None) -> PdfQuality:
    """Everything visible about how badly this text extracted."""
    if not text:
        return PdfQuality(chars=0, problems=[
            QualityProblem(kind="no_text", detail="the extractor produced no text at all")
        ])
    q = PdfQuality(chars=len(text))

    for kind, rx, detail, fatal in (
        (
            "glyph_substitution",
            _GLYPH_ESCAPE,
            (
                "font-encoding escapes where a character should be; a comparator rendered "
                "this way has lost its direction"
            ),
            True,
        ),
        (
            "unmapped_glyph",
            _UNMAPPED,
            "private-use or replacement characters: glyphs with no Unicode mapping",
            True,
        ),
        (
            "split_unit",
            _SPLIT_UNIT,
            "a unit token broken by a space next to a number; the quantity cannot be lexed",
            True,
        ),
        (
            "justified_spacing",
            _SPACED_LETTERS,
            "letters separated by spaces across a justified column",
            False,
        ),
        (
            "lost_ligature",
            _LOST_LIGATURE,
            "a ligature dropped a character (ef cacy, in ammation)",
            False,
        ),
    ):
        hits = rx.findall(text)
        if hits:
            q.problems.append(
                QualityProblem(kind=kind, detail=detail, occurrences=len(hits), samples=_samples(rx, text))
            )
            if fatal:
                q.numbers_unreliable = True

    order = column_order(text)
    q.column_order = order
    if order.interleaved:
        q.problems.append(
            QualityProblem(
                kind="interleaved_columns",
                detail=(
                    f"only {order.continues_next:.0%} of {order.hyphen_breaks} words broken across "
                    f"a line are completed by the next line, while {order.continues_two_down:.0%} "
                    "are completed one line further down: a second column is being read into this "
                    "one, so a number and its label may belong to different sentences"
                ),
                occurrences=order.hyphen_breaks,
            )
        )
        # Reading order decides which label a number sits under. If it is
        # wrong, the numbers are wrong, whatever they look like.
        q.numbers_unreliable = True
    elif order.undecidable:
        q.problems.append(
            QualityProblem(
                kind="column_order_unverified",
                detail=(
                    f"{order.short_line_ratio:.0%} of lines are short and unterminated, but only "
                    f"{order.hyphen_breaks} broken words — too few to tell a hard-wrapped column "
                    "from an interleaved one. Reading order is UNCHECKED here, not clean"
                ),
                occurrences=order.hyphen_breaks,
            )
        )
    return q


def better_of(primary: str | None, secondary: str | None) -> tuple[str | None, str]:
    """Pick the more usable of two extractions, and say why.

    Used only when the PRIMARY extraction is unusable — no text, or damage
    that makes its numbers unreliable — so an ordinary PDF is never re-read
    and never changes. The choice is made on assessed damage, never on the
    two agreeing: two extractors failing the same way is the case this whole
    module exists for.
    """
    pq, sq = assess(primary), assess(secondary)
    if not primary:
        return (secondary, "primary extractor produced no text") if secondary else (None, "neither extractor produced text")
    if not secondary:
        return primary, "no second extractor available"
    if pq.numbers_unreliable and not sq.numbers_unreliable:
        return secondary, f"primary damaged ({', '.join(pq.kinds)}); second reading is clean of those"
    if sq.numbers_unreliable and not pq.numbers_unreliable:
        return primary, f"second reading damaged ({', '.join(sq.kinds)})"
    if pq.numbers_unreliable and sq.numbers_unreliable:
        return primary, (
            f"BOTH readings damaged (primary: {', '.join(pq.kinds)}; second: {', '.join(sq.kinds)}) — "
            "unresolved: render the page and read the values"
        )
    return primary, "primary reading kept"
