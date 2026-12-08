"""Deterministic claim-to-source excerpt mapping (Phase 2, 2026-09-06).

For every packet claim × declared source, find the VERBATIM passage of that
source that supports the claim, with reproducible coordinates, without any
model call. This is a provenance layer, not a prompt change: nothing here is
read by the researcher, writer, verifier or reviser.

Guarantees:

* ``EvidenceExcerpt.text`` is copied from the extracted source text
  (``wmed.evidence.extract.extract_text`` — the same text every Sol stage
  reads) as ``text[start_char:end_char]``. Matching runs on a NORMALIZED
  view (NFKC, dashes, de-hyphenated line wraps, collapsed whitespace, case)
  whose every character maps back to an original offset; the excerpt is
  always cut from the original. No paraphrase can enter.
* The only locators the store has are character offsets and sentence
  indexes on the extracted text. PDF page numbers are NOT retained by the
  extractor (pages are joined), so none are invented here.
* Extraction is a pure function of (packet, source texts, config): the
  same inputs give a byte-identical artifact. Excerpt ids are derived from
  source id + source-text digest + span.
* The artifact binds to the packet digest, each source's raw-content and
  extracted-text digests and the algorithm version, so a stale mapping is
  detectable (``wmed.evidence.containment``).
* Failures are explicit: a relationship the algorithm cannot support is
  ``unmapped`` (grade D), never quietly given the least-bad sentence.

Match grades (deterministic criteria, ``grade_for``). "words" = the claim's
stemmed non-stopword content words; "anchors" = the rarest half of them in
that source (at least three; a word the source never uses is the rarest,
at most two of those); "quantities" = number+unit pairs written in the
claim, all of which must be present ("q ok") for A or B.

    A  exact: the normalized claim text occurs verbatim in the source; or
       q ok, ≥ 75 % words and ≥ 75 % anchors in the core passage.
    B  strong lexical + numeric: q ok, ≥ 50 % anchors, and ≥ 50 % words
       (claims with quantities) or ≥ 60 % words (claims without).
       Passages assembled from several places never exceed B.
    C  plausible, needs manual review: ≥ 34 % words with ≥ 34 % anchors;
       ≥ 30 % words with ≥ 75 % anchors; all of ≥ 3 anchors with ≥ 25 %
       words; ≥ half the quantities with ≥ 25 % words; all of ≥ 2
       quantities with ≥ 20 % words.
    D  unmapped: below C. The best rejected candidate is kept for review
       under ``candidate_excerpt_ids`` but counts as NO support.

A claim with several sentences (or ';'-clauses) is graded by its LEAST
supported sentence; if any sentence reaches C or better the claim stays
reviewable (C) and is marked ``partial_support``.
"""

from __future__ import annotations

import hashlib
import re
import statistics
import unicodedata
from collections.abc import Iterable, Mapping, Sequence
from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket
from wmed.publication.numeric import _STOPWORDS as _NUMERIC_STOPWORDS

ALGORITHM_VERSION = "excerpts-v1"

#: Reporting only (same calibration as wmed.prompting).
CHARS_PER_TOKEN_ESTIMATE = 4.1

# ------------------------------------------------------------------ models


class MatchMethod(str, Enum):
    EXACT = "exact"                    # normalized claim text is a substring of the source
    NUMERIC_ANCHOR = "numeric_anchor"  # claim quantities anchored the passage
    LEXICAL = "lexical"                # rare-word anchors + content-word overlap
    NONE = "none"


class MatchGrade(str, Enum):
    A = "A"
    B = "B"
    C = "C"
    D = "D"


class MappingStatus(str, Enum):
    MAPPED = "mapped"        # grade A or B
    REVIEW = "review"        # grade C: plausible, needs a human
    AMBIGUOUS = "ambiguous"  # two disjoint passages score within AMBIGUITY_MARGIN
    UNMAPPED = "unmapped"    # grade D


class ClaimKindLabel(str, Enum):
    CLINICAL = "clinical"
    NUMERIC = "numeric"
    MECHANISTIC = "mechanistic"


class WindowConfig(BaseModel):
    """Deterministic context window around the matched (core) sentences."""

    before: int = 1
    after: int = 1
    #: Context sentences (never core sentences) are dropped when the excerpt
    #: would exceed this; a core sentence longer than this is kept whole and
    #: flagged ``oversized`` rather than cut.
    max_chars: int = 1500
    #: How many sentences beyond the seed the core may grow while adjacent
    #: sentences keep adding claim vocabulary or quantities.
    max_core_extension: int = 2


class SourceDigest(BaseModel):
    source_id: str
    content_file: str | None = None
    #: sha256 of the raw stored bytes, as recorded by the evidence store.
    content_sha256: str | None = None
    #: sha256 of the extracted text the offsets index.
    text_sha256: str
    chars: int
    sentences: int
    line_mode: str
    extractor: str


class EvidenceExcerpt(BaseModel):
    excerpt_id: str
    source_id: str
    #: Verbatim: ``source_text[start_char:end_char]``.
    text: str
    start_char: int
    end_char: int
    #: Inclusive sentence indexes into the source's sentence list.
    sentence_start: int
    sentence_end: int
    #: The sentences that carried the match (inclusive); the rest is context.
    core_sentence_start: int
    core_sentence_end: int
    oversized: bool = False
    #: Whether the excerpt lies within the per-source character cap the
    #: research/writer corpus applies (``research.max_chars_per_source``);
    #: False means Sol never saw this passage in that stage.
    within_corpus_cap: bool | None = None


class ClaimEvidenceMapping(BaseModel):
    claim_id: str
    claim_kind: ClaimKindLabel
    source_id: str
    excerpt_ids: list[str] = Field(default_factory=list)
    #: Runner-up passages (disjoint from the chosen ones) recorded for
    #: review; for an unmapped relationship, the best rejected candidate.
    candidate_excerpt_ids: list[str] = Field(default_factory=list)
    method: MatchMethod
    grade: MatchGrade
    status: MappingStatus
    score: float = 0.0
    lexical_overlap: float = 0.0
    anchor_overlap: float = 0.0
    quantity_coverage: float | None = None
    anchors_found: list[str] = Field(default_factory=list)
    anchors_missing: list[str] = Field(default_factory=list)
    quantities_found: list[str] = Field(default_factory=list)
    quantities_missing: list[str] = Field(default_factory=list)
    multiple_excerpts_required: bool = False
    #: The best passage(s) appear to support only part of the claim.
    partial_support: bool = False
    #: "duplicate": the rival passage restates the chosen one (same
    #: vocabulary); "divergent": it differs, so a human should look.
    ambiguity_kind: str | None = None
    #: This source is one of the claim's ``recommendation_source_ids``.
    recommendation_source: bool = False
    notes: list[str] = Field(default_factory=list)


class CompoundProfile(BaseModel):
    claim_id: str
    claim_kind: ClaimKindLabel
    cited_sources: int
    quantities: int
    #: Estimated independent propositions: clauses split on ';', ', and',
    #: ', or', 'whereas', 'while', 'but', 'and then'. A count, not a judgement.
    clauses: int
    best_excerpt_partial: bool
    multiple_excerpts_required: bool
    sources_mapped: int
    sources_unmapped: int


class CoverageCounts(BaseModel):
    relationships: int = 0
    mapped: int = 0        # A or B
    review: int = 0        # C
    ambiguous: int = 0     # flagged in addition to its grade
    unmapped: int = 0      # D
    multiple_excerpts_required: int = 0
    partial_support: int = 0
    grade_a: int = 0
    grade_b: int = 0
    grade_c: int = 0
    grade_d: int = 0


class MultiSourceCoverage(BaseModel):
    claims: int = 0
    all_sources_mapped: int = 0
    some_sources_mapped: int = 0
    no_source_mapped: int = 0


class RecommendationCoverage(BaseModel):
    relationships: int = 0
    mapped: int = 0
    review: int = 0
    unmapped: int = 0


class SizeReport(BaseModel):
    """What the corpus costs now versus what the mapped excerpts would."""

    corpus_sources: int
    corpus_chars: int
    corpus_tokens_est: int
    excerpt_references: int          # mapping→excerpt references, before dedup
    duplicated_excerpt_chars: int    # sum of excerpt lengths over references
    unique_excerpts: int
    unique_excerpt_chars: int        # distinct excerpt ids
    merged_span_chars: int           # overlapping spans per source merged
    unique_excerpt_tokens_est: int
    merged_span_tokens_est: int
    ratio_unique_to_corpus: float
    ratio_merged_to_corpus: float
    #: Excerpt material only from mapped (A/B) relationships.
    mapped_only_merged_chars: int
    mapped_only_merged_tokens_est: int
    ratio_mapped_only_to_corpus: float


class ReviewItem(BaseModel):
    claim_id: str
    source_id: str
    reason: str
    grade: MatchGrade
    score: float


class ExcerptArtifact(BaseModel):
    algorithm_version: str = ALGORITHM_VERSION
    topic_id: str
    packet_file: str
    packet_sha256: str
    window: WindowConfig
    corpus_cap_chars: int | None = None
    sources: list[SourceDigest]
    excerpts: list[EvidenceExcerpt]
    mappings: list[ClaimEvidenceMapping]
    compound: list[CompoundProfile]
    coverage: dict[str, CoverageCounts]
    multi_source: MultiSourceCoverage
    recommendation_sources: RecommendationCoverage
    size: SizeReport | None = None
    review_queue: list[ReviewItem] = Field(default_factory=list)
    #: Sources the packet cites that had no extractable text.
    sources_without_text: list[str] = Field(default_factory=list)


# ----------------------------------------------------------- normalization

_DASHES = "‐‑‒–—―−"
_LIGATURES = "ﬀﬁﬂﬃﬄ"
_QUOTES = {"‘": "'", "’": "'", "“": '"', "”": '"'}


def normalize_with_map(orig: str, line_mode: str) -> tuple[str, list[int]]:
    """Normalized text plus, for every normalized char, its ORIGINAL offset.

    ``line_mode`` is "wrapped" (a single newline is a line wrap: joined as a
    space, and ``word-\\nword`` is re-joined) or "block" (a single newline is
    a paragraph/block boundary, kept as ``\\n``). A blank line is always a
    boundary. Case is preserved (sentence splitting needs it); matching
    lowercases per sentence.
    """
    out: list[str] = []
    omap: list[int] = []
    n = len(orig)
    i = 0
    pending_ws: int | None = None  # original offset of a pending whitespace run
    pending_break = False
    while i < n:
        ch = orig[i]
        if ch.isspace():
            if pending_ws is None:
                pending_ws = i
            if ch == "\n":
                # count newlines in the run to detect a blank line
                j = i + 1
                nl = 1
                while j < n and orig[j].isspace():
                    if orig[j] == "\n":
                        nl += 1
                    j += 1
                if nl >= 2 or line_mode == "block":
                    pending_break = True
                # De-hyphenate a wrapped word: letter '-' '\n' lowercase letter.
                if (
                    line_mode == "wrapped"
                    and nl == 1
                    and out
                    and out[-1] == "-"
                    and len(out) >= 2
                    and out[-2].isalpha()
                    and j < n
                    and orig[j].isalpha()
                    and orig[j].islower()
                ):
                    out.pop()
                    omap.pop()
                    pending_ws = None
                    pending_break = False
                    i = j
                    continue
                i = j
                continue
            i += 1
            continue
        if pending_ws is not None:
            # PDF extraction sets "ef ﬁcient" / "de ﬁnitive": a lone space
            # before a ligature inside a word. Dropped in the matching view;
            # the original text (and every excerpt) keeps it.
            if ch in _LIGATURES and not pending_break and _is_word_fragment(out):
                pending_ws = None
            elif out:  # no leading whitespace
                out.append("\n" if pending_break else " ")
                omap.append(pending_ws)
            pending_ws = None
            pending_break = False
        if ch in _DASHES:
            out.append("-")
            omap.append(i)
        elif ch in _QUOTES:
            out.append(_QUOTES[ch])
            omap.append(i)
        else:
            for sub in unicodedata.normalize("NFKC", ch):
                if sub.isspace():
                    continue
                out.append(sub)
                omap.append(i)
        i += 1
    return "".join(out), omap


def _is_word_fragment(out: list[str]) -> bool:
    """Is the word just emitted a fragment cut before a ligature ("ef" in
    "ef ﬁcient", "signi" in "signi ﬁcantly")? A short lowercase run of
    letters that is not a stopword; "the" in "the ﬁrst" stays a word."""
    frag = []
    for c in reversed(out):
        if c.isalpha():
            frag.append(c)
        else:
            break
        if len(frag) > 6:
            return False
    word = "".join(reversed(frag))
    return 0 < len(word) <= 6 and word.islower() and word not in _STOPWORDS


def detect_line_mode(text: str) -> str:
    """"wrapped" when lines look hard-wrapped (short, rarely ending a
    sentence), else "block". Deterministic per text."""
    lines = [ln for ln in text.split("\n") if ln.strip()]
    if len(lines) < 5:
        return "block"
    med = statistics.median(len(ln) for ln in lines)
    ends = sum(1 for ln in lines if ln.rstrip()[-1:] in ".!?:")
    return "wrapped" if med < 110 and ends / len(lines) < 0.5 else "block"


_SENT_BOUNDARY = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(\[\"'])|\n")
_ABBREV_END = re.compile(
    r"(?:\b(?:e\.g|i\.e|vs|et al|fig|figs|no|nos|approx|ca|cf|dr|mr|mrs|ms|st|vol|pp|ed|eds|al|resp|"
    r"spp|sp|var|viz|ref|refs|eq|approx|min|max|mo|mos|wk|wks|yr|yrs|hr|hrs)\.|\b[A-Z]\.)$",
    re.IGNORECASE,
)


def sentence_spans(norm: str) -> list[tuple[int, int]]:
    """Sentence (start, end) spans over the normalized text; deterministic."""
    spans: list[tuple[int, int]] = []
    pos = 0
    for m in _SENT_BOUNDARY.finditer(norm):
        seg = norm[pos : m.start()]
        if seg.strip():
            spans.append((pos, m.start()))
        pos = m.end()
    if norm[pos:].strip():
        spans.append((pos, len(norm)))
    # Merge segments ending in an abbreviation with their successor.
    merged: list[tuple[int, int]] = []
    for s, e in spans:
        if merged and _ABBREV_END.search(norm[merged[-1][0] : merged[-1][1]].rstrip()):
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    # Trim whitespace inside each span.
    out = []
    for s, e in merged:
        while s < e and norm[s].isspace():
            s += 1
        while e > s and norm[e - 1].isspace():
            e -= 1
        if e > s:
            out.append((s, e))
    return out


# ---------------------------------------------------------------- tokens

_NUMBER_WORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12",
    "fifteen": "15", "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50", "sixty": "60",
    "ninety": "90", "hundred": "100",
}
#: Unit spellings folded for MATCHING only (the excerpt keeps the source's).
_UNIT_ALIASES = {
    "hour": "h", "hours": "h", "hr": "h", "hrs": "h",
    "minute": "min", "minutes": "min", "mins": "min",
    "second": "s", "seconds": "s", "sec": "s",
    "day": "d", "days": "d",
    "week": "wk", "weeks": "wk", "wks": "wk",
    "month": "mo", "months": "mo",
    "year": "y", "years": "y", "yr": "y", "yrs": "y",
    "milliliter": "ml", "milliliters": "ml", "millilitre": "ml", "millilitres": "ml",
    "liter": "l", "liters": "l", "litre": "l", "litres": "l",
    "milligram": "mg", "milligrams": "mg", "gram": "g", "grams": "g",
    "microgram": "mcg", "micrograms": "mcg", "µg": "mcg", "ug": "mcg",
    "kilogram": "kg", "kilograms": "kg",
    "percent": "%", "percentage": "%",
    "meter": "m", "meters": "m", "metre": "m", "metres": "m",
    "millimeter": "mm", "millimeters": "mm",
    "mmhg": "mmhg", "mm hg": "mmhg",
    "degree": "deg", "degrees": "deg", "°c": "degc", "°f": "degf",
    # Imperial units a US textbook table declares in its headers (2026-09-17).
    "feet": "ft", "foot": "ft", "miles": "mi", "mile": "mi", "pounds": "lb", "pound": "lb", "lbs": "lb",
    "knots": "kt", "knot": "kt", "inches": "in", "inch": "in",
}
_TOKEN_RE = re.compile(r"\d+(?:\.\d+)?|%|[a-z°µ][a-z0-9°µ']*")
_THOUSANDS_RE = re.compile(r"(?<=\d),(?=\d{3}\b)")
_STOPWORDS = frozenset(_NUMERIC_STOPWORDS) | frozenset(
    ["also", "very", "much", "many", "some", "new", "well", "however", "thus", "therefore", "because",
     "based", "including", "include", "includes", "among", "between", "without", "whether", "where",
     "how", "what", "who", "whom", "via", "versus", "vs", "eg", "ie", "etc", "would", "still"]
)


def canon_number(s: str) -> str:
    s = s.replace(",", "")
    try:
        v = float(s)
    except ValueError:
        return s
    return str(int(v)) if v == int(v) else repr(v)


def _stem(tok: str) -> str:
    """Light suffix stripping for MATCHING only: units and small number
    words fold to canonical tokens; plurals, -ed and -ing come off, then a
    trailing e, so observe/observed/observing/observes all meet."""
    if tok in _UNIT_ALIASES:
        return _UNIT_ALIASES[tok]
    if tok in _NUMBER_WORDS:
        return _NUMBER_WORDS[tok]
    if len(tok) > 4 and tok.endswith("ies"):
        tok = tok[:-3] + "y"
    elif len(tok) > 5 and tok.endswith("ing"):
        tok = tok[:-3]
    elif len(tok) > 4 and tok.endswith("ed"):
        tok = tok[:-2]
    elif len(tok) > 3 and tok.endswith("s") and not tok.endswith(("ss", "us")):
        tok = tok[:-1]
    if len(tok) > 4 and tok.endswith("e"):
        tok = tok[:-1]
    return tok


#: A reference marker glued to the preceding word or sentence ("occurs.10",
#: "et al476", "therapy.57-59"): 1-3 digits right after a letter, a closing
#: parenthesis, or a letter+period, ending at whitespace. Removed for
#: MATCHING only, so a superscript never satisfies a dose. Decimals ("0.05")
#: are untouched: the character before their point is a digit.
_REF_MARK_RE = re.compile(r"(?<=[a-z)])\d{1,3}(?:[,-]\d{1,3})*(?=\s|$)|(?<=[a-z]\.)\d{1,3}(?:[,-]\d{1,3})*(?=\s|$)")


#: Marker token emitted before a number written with a leading minus sign
#: ("below −15 °C"), so H3 can tell −15 °C from 15 °C (#82, 2026-10-08).
MINUS_TOKEN = "\u2212"  # a token the word tokenizer never emits (not the word "minus")
_SIGN_CHARS = "-−–"


_SPELLED_MINUS_RE = re.compile(r"minus\s+\d")
_DECREASE_RE = re.compile(r"\b(?:declin|decreas|reduc|fell|fall|lower|drop|loss|less)\w*\b", re.IGNORECASE)
_INCREASE_RE = re.compile(r"\b(?:increas|rise|rose|risen|higher|gain|grew|grow|more)\w*\b", re.IGNORECASE)


#: A clause boundary: ';' or a '.' that ends a sentence (not a decimal point).
_CLAUSE_END_RE = re.compile(r";|\.(?=\s|$)")


def _clause_around(text: str, start: int, end: int) -> str:
    """The clause holding a quantity: from the last '.'/';' before it to the
    next one after it ("VO2max declined about 30% at 4300 m and 46% at 5260 m")."""
    bounds = [m.start() for m in _CLAUSE_END_RE.finditer(text)]
    lo = max((b + 1 for b in bounds if b < start), default=0)
    hi = min((b for b in bounds if b >= end), default=len(text))
    return text[lo:hi]


def _decrease_worded(window: str) -> bool:
    return bool(_DECREASE_RE.search(window)) and not _INCREASE_RE.search(window)


def _is_negated(text: str, start: int) -> bool:
    """A minus sign directly before the number, itself after a space, an
    opening bracket or the start — not a range hyphen ("5-15")."""
    if not (start >= 1 and text[start - 1] in _SIGN_CHARS):
        return False
    if start >= 2 and text[start - 2] not in " \t\n([{:;,=<>~≈≤≥":
        return False  # "5-15": a hyphenated range or word
    # "1 – 2 L", "15 - 60 min": a spaced dash after a number is a range.
    before = text[: start - 1].rstrip()
    return not (before and (before[-1].isdigit() or before[-1] in "%°"))


def _spelled_negative(text: str, start: int) -> bool:
    """"minus 15 °C" (not "plus or minus 15 min", not "2 minus 5")."""
    before = text[:start].rstrip().lower()
    if not before.endswith("minus"):
        return False
    rest = before[:-5].rstrip()
    return not (rest.endswith("or") or (rest and (rest[-1].isdigit() or rest[-1] in "%°")))


def tokenize(text: str) -> list[str]:
    """Matching tokens: canonical numbers, '%', and stemmed lowercase words
    with unit aliases and small number words folded. Order preserved."""
    low = _REF_MARK_RE.sub("", text.lower())
    low = _THOUSANDS_RE.sub("", low.replace("·", " ").replace("/", " / "))
    out: list[str] = []
    for m in _TOKEN_RE.finditer(low):
        tok = m.group(0)
        if tok[0].isdigit():
            if _is_negated(low, m.start()):
                out.append(MINUS_TOKEN)
            out.append(canon_number(tok))
        elif tok == "minus" and _SPELLED_MINUS_RE.match(low, m.start()):
            # "below minus 15 °C" is −15 °C (re-review of 72908776); "plus or
            # minus 30 min" is a tolerance, not a sign.
            out.append(MINUS_TOKEN if _spelled_negative(low, m.end() + 1) else "minus")
        else:
            out.append(_stem(tok.strip("'")))
    return out


#: Words accepted as a quantity's unit (after alias folding). Anything else
#: after a number ("2015 guideline", "10 patients") is not a unit, and a
#: year-like number with no real unit is not a quantity at all.
_KNOWN_UNITS = frozenset({_stem(u) for u in set(_UNIT_ALIASES.values()) | {
    "vial", "dose", "tablet", "puff", "unit", "iu", "mmol", "mcg", "mg", "g", "kg", "ml", "l", "dl",
    "cm", "m", "km", "ft", "mmhg", "kpa", "bpm", "breath", "fold", "x", "time", "degc", "degf", "deg",
    "h", "min", "s", "d", "wk", "mo", "y", "%", "mm", "meq", "kcal", "joule", "j", "w", "hz", "mph", "kph",
    "mi", "lb", "kt",
}})


def content_words(tokens: Iterable[str]) -> set[str]:
    return {t for t in tokens if not t[0].isdigit() and t != "%" and t not in _STOPWORDS and len(t) > 2}


# ------------------------------------------------------------- quantities


class ClaimQuantity(BaseModel):
    value: str            # canonical number
    unit: str | None      # canonical unit token, if the claim gave one
    raw: str              # as written in the claim
    #: Comparator the claim attached to the number ("at least", "<", "up to"),
    #: lower-cased and as written. Needed because "at least three people" and
    #: "three people" are different clinical instructions (item 5).
    comparator: str | None = None
    #: True when the number was written as a word ("three") rather than in
    #: digits. The value is still the digit form, so it matches a source that
    #: writes it either way.
    spelled_out: bool = False
    #: Written with a leading minus sign ("−15 °C"). Matches only a source
    #: number written with one (H3 used to read −15 and 15 as the same).
    negative: bool = False
    #: A decrease word stands just before it ("declined 46%"): only then may an
    #: unsigned percentage match a signed source (−46%). "increased 46%" vs
    #: "−46%" is a sign flip (commit security review of 24aaee29).
    decrease_worded: bool = False


#: A number may carry MORE THAN ONE thousands group ("2,618,483 patients"):
#: with a single optional separator group the tokenizer read that as "2,618"
#: and "483 patients", and the packet rule refused a quantity copied exactly
#: from its source (helicopter-hems, 2026-09-15). `tokenize` already folds
#: thousands separators on the source side; this makes the claim side agree.
_QTY_RE = re.compile(
    r"(?<![\w.)'′])(\d+(?:,\d{3})*(?:[.,]\d+)?)"
    r"(?:\s*(?:to|-|–|—|−|and|or)\s*(\d+(?:,\d{3})*(?:[.,]\d+)?))?"
    r"[\s-]*(%|°\s*[cf]|[a-zA-Zµ][a-zA-Z]*(?:\s*(?:·|/)\s*[a-zA-Z]+(?:[-–−]?1|⁻¹)?)?)?",
    re.IGNORECASE,
)
_YEAR_RE = re.compile(r"^(?:19|20)\d\d$")
#: Locant groups are one or two digits ("2,3-", "1,25-"); a thousands group
#: ("1,000-mg dose") is a quantity and is never blanked.
#: A unit after the hyphen makes it a quantity ("a 2,5-mg dose", review of
#: b601580d finding 3), never a locant.
_LOCANT_RE = re.compile(
    r"(?<![\w.,])\d{1,2}(?:,\d{1,2})+-(?=[A-Za-z])"
    r"(?!(?:mg|mcg|µg|ug|g|kg|ng|ml|l|dl|iu|units?|mmol|meq|mm|cm|m|km|h|hr|hrs|hours?|min|minutes?|s|days?|"
    r"weeks?|%|j|kj|kcal|mmhg|bpm|degrees?|μg)\b)",
    re.IGNORECASE,
)
_NON_UNIT_WORDS = frozenset(
    ["to", "and", "or", "of", "the", "in", "for", "with", "at", "on", "by", "is", "are", "may", "per",
     "patient", "patients", "studies", "study", "cases", "case", "doses", "dose", "vs", "versus",
     "after", "before", "within", "from", "than", "that", "this", "as", "if", "when", "then", "over"]
)


#: Comparators that change what a quantity means. Matched immediately before
#: the number, longest first.
_COMPARATORS = (
    "at least", "at most", "no more than", "no fewer than", "not less than",
    "greater than or equal to", "less than or equal to", "greater than", "less than",
    "more than", "fewer than", "up to", "over", "under", "minimum of", "maximum of",
    "≥", "≤", ">", "<",
)
_COMPARATOR_RE = re.compile(
    r"(?:" + "|".join(re.escape(c) for c in _COMPARATORS) + r")\s*$", re.IGNORECASE
)

#: Number words we accept as clinical quantities. Deliberately not every
#: number word in English: "one" and "a"/"an" carry an article sense far more
#: often than a count, and treating them as quantities turned ordinary prose
#: into unbound numbers. A word only counts when a comparator, a unit, or a
#: counted noun makes it a quantity — see ``_spelled_quantities``.
_SPELLED_NUMBERS = {
    "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
    "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12",
    "fifteen": "15", "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
    "sixty": "60", "ninety": "90",
}

#: Nouns that make a preceding number word a count worth binding. A wilderness
#: recommendation counts people, attempts, doses and devices.
_COUNTED_NOUNS = frozenset(
    {
        "people", "persons", "person", "rescuers", "rescuer", "members", "companions",
        "partners", "responders", "adults", "children", "patients", "attempts",
        "doses", "dose", "tablets", "tablet", "capsules", "vials", "vial", "ampoules",
        "litres", "liters", "breaths", "compressions", "cycles", "shocks", "sets",
        "probes", "beacons", "shovels", "layers", "sites", "digits", "fingers", "toes",
    }
)

_SPELLED_RE = re.compile(
    r"(?<![\w-])(" + "|".join(_SPELLED_NUMBERS) + r")(?![\w-])", re.IGNORECASE
)


def _spelled_quantities(text: str) -> list[ClaimQuantity]:
    """Number words that are clinical quantities, not ordinary prose.

    A word qualifies when it is introduced by a comparator ("at least
    three"), followed by a unit ("twenty minutes"), or followed by a noun
    this domain counts ("three people"). "One of the two trials" and "on the
    one hand" therefore yield nothing, which is the point: item 5 asks for
    the quantities, not for every number word.
    """
    out: list[ClaimQuantity] = []
    for m in _SPELLED_RE.finditer(text):
        word = m.group(1).lower()
        before = text[: m.start()]
        cmp_m = _COMPARATOR_RE.search(before.rstrip() + " " if before.endswith(" ") else before)
        comparator = cmp_m.group(0).strip().lower() if cmp_m else None
        after = text[m.end() :]
        nxt = re.match(r"\s*([A-Za-zµ°%][A-Za-z]*)", after)
        follower = (nxt.group(1) or "").lower() if nxt else ""
        if not follower:
            # "two 500 mg tablets": the counted noun sits behind an inner
            # quantity. Look past one number+unit group, no further.
            inner = re.match(r"\s*\d+(?:[.,]\d+)?\s*[A-Za-zµ°%]*\s*([A-Za-z]+)", after)
            if inner:
                follower = inner.group(1).lower()
        counted = follower in _COUNTED_NOUNS
        unit = None
        # A counted noun is a count, not a measurement: "two tablets" is two
        # of a thing, and giving it a unit would let it satisfy a dose.
        if not counted:
            folded = _stem(_UNIT_ALIASES.get(follower, follower))
            if folded in _KNOWN_UNITS and follower not in _NON_UNIT_WORDS:
                unit = folded
        if not (comparator or unit or counted):
            continue
        out.append(
            ClaimQuantity(
                value=_SPELLED_NUMBERS[word],
                unit=unit,
                raw=((comparator + " ") if comparator else "") + m.group(1) + ((" " + follower) if counted or unit else ""),
                comparator=comparator,
                spelled_out=True,
            )
        )
    return out


def claim_quantities(text: str) -> list[ClaimQuantity]:
    """Numbers in a claim with the unit word that follows them, if any.

    Ranges ("4 to 6 vials", "4–6 h") yield one quantity per bound sharing
    the unit. Four-digit years are excluded. Deterministic order of
    appearance; duplicates collapsed."""
    out: list[ClaimQuantity] = []
    seen: set[tuple[str, str | None, bool]] = set()
    # A chemical locant ("2,3-bisphosphoglycerate", "1,25-dihydroxy…") is a
    # name, not a quantity: H3 read it as 23 (#82, 2026-10-08).
    text = _LOCANT_RE.sub(lambda m: " " * len(m.group(0)), text)
    for m in _QTY_RE.finditer(text):
        lo, hi, unit_raw = m.group(1), m.group(2), m.group(3)
        unit = None
        if unit_raw:
            u = unit_raw.lower().replace(" ", "")
            first = re.split(r"[·/]", u)[0]
            folded = _stem(first)
            unit = folded if folded in _KNOWN_UNITS and first not in _NON_UNIT_WORDS else None
        for v in (lo, hi):
            if v is None:
                continue
            cv = canon_number(v)
            if _YEAR_RE.match(cv) and unit is None:
                continue
            negative = v is lo and (_is_negated(text, m.start(1)) or _spelled_negative(text, m.start(1)))
            key = (cv, unit, negative)  # "15 °C or −15 °C" are two quantities
            if key in seen:
                continue
            seen.add(key)
            before = text[: m.start()]
            cmp_m = _COMPARATOR_RE.search(before)
            out.append(
                ClaimQuantity(
                    value=cv,
                    unit=unit,
                    raw=m.group(0).strip(),
                    comparator=cmp_m.group(0).strip().lower() if cmp_m else None,
                    negative=negative,
                    decrease_worded=_decrease_worded(_clause_around(text, m.start(), m.end())),
                )
            )
    for q in _spelled_quantities(text):
        key = (q.value, q.unit, q.negative)
        if key in seen:
            continue
        seen.add(key)
        out.append(q)
    return out


def quantity_present(q: ClaimQuantity, tokens: Sequence[str], unit_window: int = 3) -> bool:
    """The number occurs, and — when the claim gave a unit — that unit (or
    an alias) occurs within ``unit_window`` tokens after it. Reference
    superscripts and bare list numbers therefore do not satisfy a dose."""
    for i, t in enumerate(tokens):
        if t != q.value:
            continue
        negated = i > 0 and tokens[i - 1] == MINUS_TOKEN
        # A signed claim needs a signed source number (−15 °C is not 15 °C).
        # An unsigned claim may match a signed source only for a percentage,
        # where the words carry the direction ("declined 46%" / "decline
        # (−46%)"); elsewhere the sign is the value (−15 °C, base excess −5)
        # (#82, 2026-10-08).
        if q.negative != negated and not (negated and q.unit == "%" and q.decrease_worded):
            continue
        if q.unit is None:
            return True
        # The sign marker is not a word: it does not use up the unit window.
        after = [t for t in tokens[i + 1 : i + 1 + 2 * unit_window] if t != MINUS_TOKEN][:unit_window]
        if q.unit in after or any(t in _UNIT_EQUIVALENTS.get(q.unit, ()) for t in after):
            return True
    return False


#: Spellings a unit may take in extracted source text. PDF extraction turns
#: a degree sign into glyph codes ("35/C14 C", "35 ◦C"), so a temperature
#: unit is also satisfied by a bare C/F letter right after the number.
_UNIT_EQUIVALENTS = {"degc": ("c", "°c", "deg"), "degf": ("f", "°f", "deg"), "%": ("percent",)}


# ------------------------------------------------------------ source index


class SourceIndex:
    """One source's normalized text, sentence spans, per-sentence tokens and
    an inverted token→sentence index. Built once per source per run."""

    def __init__(self, source_id: str, text: str, *, line_mode: str | None = None):
        self.source_id = source_id
        self.text = text
        self.line_mode = line_mode or detect_line_mode(text)
        self.norm, self.omap = normalize_with_map(text, self.line_mode)
        self.norm_low = self.norm.lower()
        self.spans = sentence_spans(self.norm)
        self.tokens: list[list[str]] = [tokenize(self.norm[s:e]) for s, e in self.spans]
        self.words: list[set[str]] = [content_words(t) for t in self.tokens]
        self.index: dict[str, list[int]] = {}
        for i, toks in enumerate(self.tokens):
            for t in set(toks):
                self.index.setdefault(t, []).append(i)
        self.text_sha256 = hashlib.sha256(text.encode("utf-8")).hexdigest()

    def orig_span(self, s_idx: int, e_idx: int) -> tuple[int, int]:
        """Original (start, end) covering sentences s_idx..e_idx inclusive."""
        ns, _ = self.spans[s_idx]
        _, ne = self.spans[e_idx]
        return self.omap[ns], self.omap[ne - 1] + 1

    def doc_freq(self, tok: str) -> int:
        return len(self.index.get(tok, ()))

    def sentence_of_norm_offset(self, off: int) -> int:
        for i, (s, e) in enumerate(self.spans):
            if s <= off < e:
                return i
        return max(0, len(self.spans) - 1)


def excerpt_id(source_id: str, text_sha256: str, start: int, end: int) -> str:
    h = hashlib.sha256(f"{source_id}\n{text_sha256}\n{start}\n{end}".encode()).hexdigest()
    return f"ex-{h[:12]}"


def cut_excerpt(
    idx: SourceIndex,
    core_start: int,
    core_end: int,
    window: WindowConfig,
    corpus_cap: int | None = None,
) -> EvidenceExcerpt:
    """The verbatim excerpt for core sentences plus the context window."""
    s = max(0, core_start - window.before)
    e = min(len(idx.spans) - 1, core_end + window.after)
    # Drop context (never core) while too long.
    def length(a: int, b: int) -> int:
        st, en = idx.orig_span(a, b)
        return en - st
    while length(s, e) > window.max_chars and (s < core_start or e > core_end):
        if e > core_end and (s >= core_start or length(core_start, e) >= length(s, core_end)):
            e -= 1
        else:
            s += 1
    start, end = idx.orig_span(s, e)
    text = idx.text[start:end]
    return EvidenceExcerpt(
        excerpt_id=excerpt_id(idx.source_id, idx.text_sha256, start, end),
        source_id=idx.source_id,
        text=text,
        start_char=start,
        end_char=end,
        sentence_start=s,
        sentence_end=e,
        core_sentence_start=core_start,
        core_sentence_end=core_end,
        oversized=len(text) > window.max_chars,
        within_corpus_cap=(end <= corpus_cap) if corpus_cap is not None else None,
    )


# --------------------------------------------------------------- matching

AMBIGUITY_MARGIN = 0.05


class _Candidate(BaseModel):
    core_start: int
    core_end: int
    lex: float
    anchor: float
    qcov: float | None
    score: float
    anchors_found: list[str]
    quantities_found: list[str]

    def overlaps(self, other: _Candidate) -> bool:
        return not (self.core_end < other.core_start or other.core_end < self.core_start)


def anchors_for(words: set[str], idx: SourceIndex, max_absent: int = 2) -> list[str]:
    """The claim's most distinctive content words in THIS source: the rarest
    half (at least three) by document frequency over the source's
    sentences. A word the source never uses is the rarest of all and counts
    (an absent distinctive word is evidence against support), but at most
    ``max_absent`` of them, so a paraphrase that swapped synonyms is still
    recognised on its remaining distinctive words. Words common in the
    source (more than a quarter of its sentences) anchor nothing."""
    if not words:
        return []
    limit = max(3, -(-len(words) // 2))
    ranked = sorted(words, key=lambda w: (idx.doc_freq(w), -len(w), w))
    ceiling = max(1, len(idx.spans) // 4)
    chosen: list[str] = []
    absent = 0
    for w in ranked:
        if len(chosen) >= limit:
            break
        f = idx.doc_freq(w)
        if f == 0:
            if absent >= max_absent:
                continue
            absent += 1
        elif f > ceiling:
            continue
        chosen.append(w)
    return chosen


def _score(lex: float, anchor: float, qcov: float | None) -> float:
    if qcov is None:
        return round(0.7 * lex + 0.3 * anchor, 4)
    return round(0.5 * lex + 0.3 * qcov + 0.2 * anchor, 4)


def grade_for(
    lex: float, anchor: float, qcov: float | None, exact: bool = False, *, n_anchors: int = 0, n_quantities: int = 0
) -> MatchGrade:
    """The documented grade criteria (module docstring), in one place."""
    if exact:
        return MatchGrade.A
    q_ok = qcov is None or qcov >= 1.0
    if q_ok and lex >= 0.75 and anchor >= 0.75:
        return MatchGrade.A
    if q_ok and lex >= (0.5 if qcov is not None else 0.6) and anchor >= 0.5:
        return MatchGrade.B
    if lex >= 0.34 and anchor >= 0.34:
        return MatchGrade.C
    if lex >= 0.3 and anchor >= 0.75:
        return MatchGrade.C
    if anchor >= 1.0 and n_anchors >= 3 and lex >= 0.25:
        return MatchGrade.C
    if qcov is not None and qcov >= 0.5 and lex >= 0.25:
        return MatchGrade.C
    if qcov is not None and qcov >= 1.0 and n_quantities >= 2 and lex >= 0.2:
        return MatchGrade.C
    return MatchGrade.D


def _evaluate(
    idx: SourceIndex, core_start: int, core_end: int, words: set[str], anchors: list[str], qs: list[ClaimQuantity]
) -> _Candidate:
    toks: list[str] = []
    wset: set[str] = set()
    for i in range(core_start, core_end + 1):
        toks.extend(idx.tokens[i])
        wset |= idx.words[i]
    lex = len(words & wset) / len(words) if words else 0.0
    found_anchors = [a for a in anchors if a in wset]
    anchor = len(found_anchors) / len(anchors) if anchors else 0.0
    if qs:
        hits = [q for q in qs if quantity_present(q, toks)]
        qcov = len(hits) / len(qs)
        found_q = list(dict.fromkeys(q.raw for q in hits))  # one entry per written quantity
    else:
        found_q, qcov = [], None
    return _Candidate(
        core_start=core_start, core_end=core_end, lex=round(lex, 4), anchor=round(anchor, 4),
        qcov=None if qcov is None else round(qcov, 4), score=_score(lex, anchor, qcov),
        anchors_found=found_anchors, quantities_found=found_q,
    )


HEADING_MAX_TOKENS = 3


def _grow(idx: SourceIndex, seed: int, words: set[str], qs: list[ClaimQuantity], max_ext: int) -> tuple[int, int]:
    """Extend the core over neighbours that add NEW claim words or
    quantities. A heading-length sentence ("Results.") between two
    supporting sentences is stepped over and included, so the core stays
    contiguous."""
    s = e = seed
    have = set(idx.words[seed]) & words
    have_q = {q.value for q in qs if quantity_present(q, idx.tokens[seed])}

    def gain(i: int) -> tuple[set[str], set[str]]:
        return (idx.words[i] & words) - have, {q.value for q in qs if quantity_present(q, idx.tokens[i])} - have_q

    for _ in range(max_ext):
        grown = False
        for direction in (1, -1):
            cand = (e if direction == 1 else s) + direction
            if cand < 0 or cand >= len(idx.spans):
                continue
            new_w, new_q = gain(cand)
            if not (new_w or new_q) and len(idx.tokens[cand]) <= HEADING_MAX_TOKENS:
                beyond = cand + direction
                if 0 <= beyond < len(idx.spans):
                    new_w, new_q = gain(beyond)
                    if new_w or new_q:
                        cand = beyond
            if new_w or new_q:
                have |= new_w
                have_q |= new_q
                if direction == 1:
                    e = cand
                else:
                    s = cand
                grown = True
                break
        if not grown:
            break
    return s, e


def _all_quantities(text: str, value: str = "", unit: str = "") -> list[ClaimQuantity]:
    """Quantities of a claim: those written in its text, plus the numbers of
    a numeric claim's structured ``value`` field carrying the structured
    ``unit`` when the number has none of its own. A number already
    quantified by the text is not added again."""
    qs = claim_quantities(text)
    have_values = {q.value for q in qs}
    unit_tok = _stem(unit.lower().split("/")[0].split("·")[0].strip()) if unit else None
    if unit_tok is not None and unit_tok not in _KNOWN_UNITS:
        unit_tok = None
    for q in claim_quantities(value):
        if q.value in have_values:
            continue
        q2 = q if q.unit is not None else ClaimQuantity(value=q.value, unit=unit_tok, raw=f"{q.raw} {unit}".strip())
        qs.append(q2)
        have_values.add(q.value)
    return qs


_CLAIM_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\"'])|;\s+|,\s+(?=(?:although|whereas|while|but)\s)")
MAX_CLAIM_SENTENCES = 4
MIN_NEW_WORDS_PER_PASSAGE = 3


def claim_sentences(text: str) -> list[str]:
    """The claim's own sentences and clauses (';' and ', although/whereas/
    while/but' count as boundaries), first four with at least four words."""
    parts = [x.strip() for x in _CLAIM_SENTENCE_SPLIT.split(text) if len(x.split()) >= 4]
    return parts[:MAX_CLAIM_SENTENCES]


class _Match(BaseModel):
    chosen: list[_Candidate]
    rival: _Candidate | None
    method: MatchMethod
    grade: MatchGrade
    exact: bool = False
    notes: list[str] = Field(default_factory=list)


def _match_text(text: str, idx: SourceIndex, window: WindowConfig, qs: list[ClaimQuantity]) -> _Match | None:
    """Best support for one piece of text in one source, or None when no
    sentence shares an anchor or quantity with it."""
    words = content_words(tokenize(text))
    anchors = anchors_for(words, idx)
    norm_text = " ".join(normalize_with_map(text, "block")[0].split()).lower()
    if len(norm_text) >= 20:
        pos = idx.norm_low.find(norm_text)
        if pos >= 0:
            cs = idx.sentence_of_norm_offset(pos)
            ce = idx.sentence_of_norm_offset(pos + len(norm_text) - 1)
            cand = _evaluate(idx, cs, ce, words, anchors, qs)
            cand.score = 1.0
            return _Match(chosen=[cand], rival=None, method=MatchMethod.EXACT, grade=MatchGrade.A, exact=True)
    seeds: set[int] = set()
    for a in anchors:
        seeds.update(idx.index.get(a, ()))
    for q in qs:
        for i in idx.index.get(q.value, ()):
            if quantity_present(q, idx.tokens[i]):
                seeds.add(i)
    if not seeds:
        return None
    cands: list[_Candidate] = []
    seen: set[tuple[int, int]] = set()
    for seed in sorted(seeds):
        cs, ce = _grow(idx, seed, words, qs, window.max_core_extension)
        if (cs, ce) in seen:
            continue
        seen.add((cs, ce))
        cands.append(_evaluate(idx, cs, ce, words, anchors, qs))
    cands.sort(key=lambda c: (-c.score, c.core_start, c.core_end))
    best = cands[0]
    chosen = [best]
    notes: list[str] = []
    # Quantities spread over several passages: add disjoint passages that
    # supply the missing ones (each must share some claim vocabulary).
    if qs and best.qcov is not None and best.qcov < 1.0:
        missing = [q for q in qs if q.raw not in best.quantities_found]
        for c in cands[1:]:
            if any(c.overlaps(x) for x in chosen):
                continue
            adds = [q for q in missing if q.raw in c.quantities_found]
            if adds and c.lex >= 0.25:
                chosen.append(c)
                missing = [q for q in missing if q not in adds]
            if not missing:
                break
        if len(chosen) > 1:
            notes.append(f"quantities assembled from {len(chosen)} passages")
    rival = next((c for c in cands[1:] if not any(c.overlaps(x) for x in chosen)), None)
    method = MatchMethod.NUMERIC_ANCHOR if qs and best.quantities_found else MatchMethod.LEXICAL
    grade = _union_grade(idx, chosen, words, anchors, qs) if len(chosen) > 1 else grade_for(
        best.lex, best.anchor, best.qcov, n_anchors=len(anchors), n_quantities=len(qs))
    return _Match(chosen=chosen, rival=rival, method=method, grade=grade, notes=notes)


def _union_metrics(idx: SourceIndex, cands: list[_Candidate], words: set[str], anchors: list[str], qs: list[ClaimQuantity]) -> _Candidate:
    """Metrics of several passages taken together (for compound claims)."""
    toks: list[str] = []
    wset: set[str] = set()
    for c in cands:
        for i in range(c.core_start, c.core_end + 1):
            toks.extend(idx.tokens[i])
            wset |= idx.words[i]
        toks.append("|")  # passage boundary: a quantity's unit cannot straddle it
    lex = len(words & wset) / len(words) if words else 0.0
    found_anchors = [a for a in anchors if a in wset]
    anchor = len(found_anchors) / len(anchors) if anchors else 0.0
    if qs:
        hits = [q for q in qs if quantity_present(q, toks)]
        qcov = len(hits) / len(qs)
        found_q = list(dict.fromkeys(q.raw for q in hits))
    else:
        found_q, qcov = [], None
    return _Candidate(core_start=min(c.core_start for c in cands), core_end=max(c.core_end for c in cands),
                      lex=round(lex, 4), anchor=round(anchor, 4), qcov=None if qcov is None else round(qcov, 4),
                      score=_score(lex, anchor, qcov), anchors_found=found_anchors, quantities_found=found_q)


def _union_grade(idx, cands, words, anchors, qs) -> MatchGrade:
    u = _union_metrics(idx, cands, words, anchors, qs)
    g = grade_for(u.lex, u.anchor, u.qcov, n_anchors=len(anchors), n_quantities=len(qs))
    return MatchGrade.B if g is MatchGrade.A else g  # never A when assembled from several passages


_GRADE_ORDER = {MatchGrade.A: 0, MatchGrade.B: 1, MatchGrade.C: 2, MatchGrade.D: 3}


def match_claim_to_source(
    claim_text: str,
    idx: SourceIndex,
    window: WindowConfig,
    *,
    value: str = "",
    unit: str = "",
    corpus_cap: int | None = None,
) -> tuple[list[EvidenceExcerpt], dict]:
    """Best deterministic support for one claim in one source.

    1. The whole claim: exact normalized substring, else anchor/quantity
       seeded passages scored on content-word overlap, anchor presence and
       quantity coverage.
    2. If that is below grade B and the claim has several sentences, each
       sentence is matched on its own and the passages are taken together
       (a compound claim supported piecewise). The union's grade is capped
       at B and ``multiple_excerpts_required`` is set when more than one
       passage is needed.

    Returns the excerpts (chosen first, then the rival/candidates) and the
    mapping fields; ``_n_chosen`` says how many lead the list."""
    words = content_words(tokenize(claim_text))
    qs = _all_quantities(claim_text, value, unit)
    anchors = anchors_for(words, idx)
    fields: dict = {
        "anchors_found": [], "anchors_missing": list(anchors),
        "quantities_found": [], "quantities_missing": list(dict.fromkeys(q.raw for q in qs)),
        "lexical_overlap": 0.0, "anchor_overlap": 0.0, "quantity_coverage": None if not qs else 0.0,
        "score": 0.0, "multiple_excerpts_required": False, "partial_support": False,
        "ambiguity_kind": None, "notes": [],
    }

    def unmapped(note: str) -> tuple[list[EvidenceExcerpt], dict]:
        fields["notes"].append(note)
        return [], {**fields, "method": MatchMethod.NONE, "grade": MatchGrade.D, "status": MappingStatus.UNMAPPED, "_n_chosen": 0}

    if not idx.spans:
        return unmapped("source has no sentences")
    whole = _match_text(claim_text, idx, window, qs)
    result = whole
    per_sentence_note = None
    parts = claim_sentences(claim_text)
    if len(parts) >= 2 and not (whole is not None and whole.exact):
        # A compound claim is graded by its LEAST supported sentence: one
        # verbatim sentence must not carry an unsupported one. Passages are
        # taken together (never above B); any sentence below B marks the
        # claim partial, and any supported sentence keeps it reviewable (C).
        chosen: list[_Candidate] = []
        grades: list[str] = []
        for ptxt in parts:
            pm = _match_text(ptxt, idx, window, _all_quantities(ptxt))
            grades.append("D" if pm is None else pm.grade.value)
            if pm is None or pm.grade is MatchGrade.D:
                continue
            for c in pm.chosen:
                if not any(c.overlaps(x) for x in chosen):
                    chosen.append(c)
        worst = max(grades, key="ABCD".index)
        if chosen:
            chosen.sort(key=lambda c: c.core_start)
            grade = MatchGrade(worst)
            if grade is MatchGrade.D:
                grade = MatchGrade.C  # some sentence reached C or better (chosen is non-empty)
            if grade is MatchGrade.A and len(chosen) > 1:
                grade = MatchGrade.B
            u = _union_metrics(idx, chosen, words, anchors, qs)
            rival = None if whole is None else next(
                (c for c in whole.chosen + ([whole.rival] if whole.rival else []) if not any(c.overlaps(x) for x in chosen)), None)
            result = _Match(chosen=chosen, rival=rival,
                            method=MatchMethod.NUMERIC_ANCHOR if u.quantities_found else MatchMethod.LEXICAL,
                            grade=grade, notes=[f"graded per sentence ({len(parts)} sentences, grades {' '.join(grades)}; claim takes the weakest)"])
            per_sentence_note = grades
        elif whole is not None:
            # No sentence supported on its own: the whole-claim match stands
            # only as a review candidate, never as mapped.
            if whole.grade in (MatchGrade.A, MatchGrade.B):
                whole.grade = MatchGrade.C
                whole.notes.append("no single sentence of this compound claim is supported on its own; downgraded to C")
            per_sentence_note = grades
    if result is None:
        return unmapped("no sentence contains an anchor word or a claim quantity")

    chosen = result.chosen
    # Per-sentence candidates were scored on their own sentence's words and
    # quantities; the reported metrics are always over the WHOLE claim.
    metrics = _union_metrics(idx, chosen, words, anchors, qs) if (len(chosen) > 1 or per_sentence_note) else chosen[0]
    grade = result.grade
    if grade in (MatchGrade.A, MatchGrade.B) and metrics.qcov is not None and metrics.qcov < 1.0:
        # The sentences matched, but a quantity the claim carries (typically
        # from a numeric claim's structured value/unit fields, e.g. "2x" for
        # "doubling") is not in the passage verbatim: a human must look.
        grade = MatchGrade.C
        result.notes.append("a claim quantity is not found verbatim in the passage; downgraded to C")
    status = {MatchGrade.A: MappingStatus.MAPPED, MatchGrade.B: MappingStatus.MAPPED,
              MatchGrade.C: MappingStatus.REVIEW, MatchGrade.D: MappingStatus.UNMAPPED}[grade]
    rival = result.rival
    if (rival is not None and grade is not MatchGrade.D and not result.exact
            and metrics.score - rival.score <= AMBIGUITY_MARGIN
            and grade_for(rival.lex, rival.anchor, rival.qcov, n_anchors=len(anchors), n_quantities=len(qs)) is not MatchGrade.D):
        status = MappingStatus.AMBIGUOUS
        rw = set().union(*(idx.words[i] for c in chosen for i in range(c.core_start, c.core_end + 1)))
        vw = set().union(*(idx.words[i] for i in range(rival.core_start, rival.core_end + 1)))
        sim = len(rw & vw) / len(rw | vw) if rw | vw else 0.0
        fields["ambiguity_kind"] = "duplicate" if sim >= 0.6 else "divergent"
    fields.update(_fields_from(metrics, anchors, qs))
    if result.exact:
        fields["score"] = 1.0
    fields["notes"].extend(result.notes)
    fields["multiple_excerpts_required"] = len(chosen) > 1
    fields["partial_support"] = bool(
        (fields["quantity_coverage"] is not None and fields["quantity_coverage"] < 1.0)
        or fields["lexical_overlap"] < 0.5
        or (per_sentence_note is not None and "D" in per_sentence_note)
    )
    excerpts = [cut_excerpt(idx, c.core_start, c.core_end, window, corpus_cap) for c in chosen]
    n_chosen = len(excerpts)
    if rival is not None:
        excerpts.append(cut_excerpt(idx, rival.core_start, rival.core_end, window, corpus_cap))
    if grade is MatchGrade.D:
        fields["notes"].append("best candidate rejected (grade D)")
        return excerpts, {**fields, "method": MatchMethod.NONE, "grade": grade, "status": status, "_n_chosen": 0}
    return excerpts, {**fields, "method": result.method, "grade": grade, "status": status, "_n_chosen": n_chosen}


class ClauseSupport(BaseModel):
    """How one clause of a claim fares on its own in one source."""

    clause: str
    grade: MatchGrade
    score: float = 0.0
    lexical_overlap: float = 0.0
    anchor_overlap: float = 0.0
    quantity_coverage: float | None = None
    core_start: int | None = None
    core_end: int | None = None


def clause_support(claim_text: str, idx: SourceIndex, window: WindowConfig | None = None) -> list[ClauseSupport]:
    """Per-clause support of a claim in one source, using the same matcher
    the mapping uses for compound claims. One entry per clause of
    ``claim_sentences`` (a single-clause claim yields one entry for the
    whole text). Used by the atomicity audit; changes no mapping."""
    window = window or WindowConfig()
    parts = claim_sentences(claim_text) or [claim_text]
    out: list[ClauseSupport] = []
    for ptxt in parts:
        pm = _match_text(ptxt, idx, window, _all_quantities(ptxt)) if idx.spans else None
        if pm is None:
            out.append(ClauseSupport(clause=ptxt, grade=MatchGrade.D))
            continue
        best = pm.chosen[0]
        out.append(ClauseSupport(
            clause=ptxt, grade=pm.grade, score=1.0 if pm.exact else best.score, lexical_overlap=best.lex,
            anchor_overlap=best.anchor, quantity_coverage=best.qcov, core_start=best.core_start, core_end=best.core_end,
        ))
    return out


def _fields_from(c: _Candidate, anchors: list[str], qs: list[ClaimQuantity]) -> dict:
    return {
        "anchors_found": list(c.anchors_found),
        "anchors_missing": [a for a in anchors if a not in c.anchors_found],
        "quantities_found": list(c.quantities_found),
        "quantities_missing": list(dict.fromkeys(q.raw for q in qs if q.raw not in c.quantities_found)),
        "lexical_overlap": c.lex,
        "anchor_overlap": c.anchor,
        "quantity_coverage": c.qcov,
        "score": c.score,
    }


# --------------------------------------------------------- packet mapping

_CLAUSE_SPLIT = re.compile(r";|,\s+(?:and|or)\s+|\s+(?:whereas|while|but|and then)\s+", re.IGNORECASE)


def _claim_items(packet: EvidencePacket) -> list[tuple[str, ClaimKindLabel, str, str, str, list[str], list[str]]]:
    """(id, kind, text, value, unit, source_ids, recommendation_source_ids)."""
    items = []
    for c in packet.claims:
        items.append((c.id, ClaimKindLabel.CLINICAL, c.claim, "", "", list(c.source_ids), list(c.recommendation_source_ids)))
    for n in packet.numeric_claims:
        items.append((n.claim_id, ClaimKindLabel.NUMERIC, n.statement, n.value or "", n.unit or "", list(n.source_ids), list(n.recommendation_source_ids)))
    for m in packet.mechanistic_claims:
        items.append((m.id, ClaimKindLabel.MECHANISTIC, m.claim, "", "", list(m.source_ids), []))
    return items


def map_packet(
    packet: EvidencePacket,
    texts: Mapping[str, str | None],
    *,
    packet_file: str,
    packet_sha256: str,
    window: WindowConfig | None = None,
    source_meta: Mapping[str, dict] | None = None,
    corpus_cap: int | None = None,
    extractor: str = "wmed.evidence.extract",
) -> ExcerptArtifact:
    """Map every claim × declared source. ``texts`` maps each packet source
    id to its extracted text (None: no text). Pure and deterministic."""
    window = window or WindowConfig()
    source_meta = source_meta or {}
    indexes: dict[str, SourceIndex] = {}
    digests: list[SourceDigest] = []
    without_text: list[str] = []
    for src in packet.sources:
        text = texts.get(src.source_id)
        if not text:
            without_text.append(src.source_id)
            continue
        idx = SourceIndex(src.source_id, text)
        indexes[src.source_id] = idx
        meta = source_meta.get(src.source_id, {})
        digests.append(SourceDigest(
            source_id=src.source_id, content_file=meta.get("content_file"),
            content_sha256=meta.get("content_sha256"), text_sha256=idx.text_sha256,
            chars=len(text), sentences=len(idx.spans), line_mode=idx.line_mode, extractor=extractor,
        ))

    excerpts: dict[str, EvidenceExcerpt] = {}
    mappings: list[ClaimEvidenceMapping] = []
    compound: list[CompoundProfile] = []
    for cid, kind, text, value, unit, sids, rec_sids in _claim_items(packet):
        qn = len(_all_quantities(text, value, unit))
        per_source: list[ClaimEvidenceMapping] = []
        for sid in sids:
            idx = indexes.get(sid)
            if idx is None:
                m = ClaimEvidenceMapping(
                    claim_id=cid, claim_kind=kind, source_id=sid, method=MatchMethod.NONE, grade=MatchGrade.D,
                    status=MappingStatus.UNMAPPED, recommendation_source=sid in rec_sids,
                    notes=["source not in packet" if sid not in {s.source_id for s in packet.sources} else "source has no extractable text"],
                )
                per_source.append(m)
                continue
            exs, f = match_claim_to_source(text, idx, window, value=value, unit=unit, corpus_cap=corpus_cap)
            n_chosen = f.pop("_n_chosen", 0)
            for ex in exs:
                excerpts.setdefault(ex.excerpt_id, ex)
            m = ClaimEvidenceMapping(
                claim_id=cid, claim_kind=kind, source_id=sid,
                excerpt_ids=[e.excerpt_id for e in exs[:n_chosen]],
                candidate_excerpt_ids=[e.excerpt_id for e in exs[n_chosen:]],
                recommendation_source=sid in rec_sids, **f,
            )
            per_source.append(m)
        mappings.extend(per_source)
        compound.append(CompoundProfile(
            claim_id=cid, claim_kind=kind, cited_sources=len(sids), quantities=qn,
            clauses=max(len([c for c in _CLAUSE_SPLIT.split(text) if c.strip()]), len(claim_sentences(text))),
            best_excerpt_partial=any(m.partial_support for m in per_source if m.status is not MappingStatus.UNMAPPED)
            or all(m.status is MappingStatus.UNMAPPED for m in per_source),
            multiple_excerpts_required=any(m.multiple_excerpts_required for m in per_source),
            sources_mapped=sum(1 for m in per_source if m.grade in (MatchGrade.A, MatchGrade.B)),
            sources_unmapped=sum(1 for m in per_source if m.grade is MatchGrade.D),
        ))

    coverage = {k.value: _coverage([m for m in mappings if m.claim_kind is k]) for k in ClaimKindLabel}
    coverage["all"] = _coverage(mappings)
    multi = MultiSourceCoverage()
    for p in compound:
        if p.cited_sources > 1:
            multi.claims += 1
            if p.sources_mapped == p.cited_sources:
                multi.all_sources_mapped += 1
            elif p.sources_mapped:
                multi.some_sources_mapped += 1
            else:
                multi.no_source_mapped += 1
    rec = RecommendationCoverage()
    for m in mappings:
        if m.recommendation_source:
            rec.relationships += 1
            if m.grade in (MatchGrade.A, MatchGrade.B):
                rec.mapped += 1
            elif m.grade is MatchGrade.C:
                rec.review += 1
            else:
                rec.unmapped += 1

    ordered = sorted(excerpts.values(), key=lambda e: (e.source_id, e.start_char, e.end_char))
    art = ExcerptArtifact(
        topic_id=packet.topic_id, packet_file=packet_file, packet_sha256=packet_sha256, window=window,
        corpus_cap_chars=corpus_cap, sources=digests, excerpts=ordered, mappings=mappings, compound=compound,
        coverage=coverage, multi_source=multi, recommendation_sources=rec, sources_without_text=without_text,
    )
    art.review_queue = build_review_queue(art)
    return art


def _coverage(ms: list[ClaimEvidenceMapping]) -> CoverageCounts:
    c = CoverageCounts(relationships=len(ms))
    for m in ms:
        c.mapped += m.grade in (MatchGrade.A, MatchGrade.B)
        c.review += m.grade is MatchGrade.C
        c.unmapped += m.grade is MatchGrade.D
        c.ambiguous += m.status is MappingStatus.AMBIGUOUS
        c.multiple_excerpts_required += m.multiple_excerpts_required
        c.partial_support += m.partial_support and m.grade is not MatchGrade.D
        setattr(c, f"grade_{m.grade.value.lower()}", getattr(c, f"grade_{m.grade.value.lower()}") + 1)
    return c


def build_review_queue(art: ExcerptArtifact, lowest: int = 8) -> list[ReviewItem]:
    """Deterministic manual-review sample: the lowest-scoring mapped
    relationships, every ambiguous one, every multi-source claim, compound
    claims, and numeric claims whose quantities were not all found."""
    items: dict[tuple[str, str], ReviewItem] = {}

    def add(m: ClaimEvidenceMapping, reason: str) -> None:
        key = (m.claim_id, m.source_id)
        if key in items:
            items[key].reason += "; " + reason
        else:
            items[key] = ReviewItem(claim_id=m.claim_id, source_id=m.source_id, reason=reason, grade=m.grade, score=m.score)

    mapped = sorted((m for m in art.mappings if m.grade in (MatchGrade.A, MatchGrade.B)), key=lambda m: (m.score, m.claim_id))
    for m in mapped[:lowest]:
        add(m, "lowest-confidence mapped")
    multi_ids = {p.claim_id for p in art.compound if p.cited_sources > 1}
    compound_ids = {p.claim_id for p in art.compound if p.clauses >= 2 or p.quantities >= 3}
    for m in art.mappings:
        if m.status is MappingStatus.AMBIGUOUS:
            add(m, f"ambiguous ({m.ambiguity_kind})")
        if m.claim_id in multi_ids:
            add(m, "multi-source claim")
        if m.claim_id in compound_ids:
            add(m, "compound claim")
        if m.claim_kind is ClaimKindLabel.NUMERIC and m.quantities_missing and m.grade is not MatchGrade.D:
            add(m, "numeric claim with quantities not found verbatim")
    return sorted(items.values(), key=lambda r: (r.score, r.claim_id, r.source_id))


# ------------------------------------------------------------------ size


def size_report(art: ExcerptArtifact, corpus_chars: int, corpus_sources: int) -> SizeReport:
    by_id = {e.excerpt_id: e for e in art.excerpts}
    refs = [eid for m in art.mappings for eid in m.excerpt_ids]
    unique_ids = sorted(set(refs))
    mapped_ids = sorted({eid for m in art.mappings if m.grade in (MatchGrade.A, MatchGrade.B) for eid in m.excerpt_ids})

    def merged(ids: list[str]) -> int:
        spans: dict[str, list[tuple[int, int]]] = {}
        for eid in ids:
            e = by_id[eid]
            spans.setdefault(e.source_id, []).append((e.start_char, e.end_char))
        total = 0
        for sp in spans.values():
            sp.sort()
            cs, ce = sp[0]
            for s, e in sp[1:]:
                if s <= ce:
                    ce = max(ce, e)
                else:
                    total += ce - cs
                    cs, ce = s, e
            total += ce - cs
        return total

    unique_chars = sum(len(by_id[e].text) for e in unique_ids)
    merged_chars = merged(unique_ids) if unique_ids else 0
    mapped_chars = merged(mapped_ids) if mapped_ids else 0
    def est(n: int) -> int:
        return round(n / CHARS_PER_TOKEN_ESTIMATE)

    return SizeReport(
        corpus_sources=corpus_sources, corpus_chars=corpus_chars, corpus_tokens_est=est(corpus_chars),
        excerpt_references=len(refs), duplicated_excerpt_chars=sum(len(by_id[e].text) for e in refs),
        unique_excerpts=len(unique_ids), unique_excerpt_chars=unique_chars, merged_span_chars=merged_chars,
        unique_excerpt_tokens_est=est(unique_chars), merged_span_tokens_est=est(merged_chars),
        ratio_unique_to_corpus=round(unique_chars / corpus_chars, 4) if corpus_chars else 0.0,
        ratio_merged_to_corpus=round(merged_chars / corpus_chars, 4) if corpus_chars else 0.0,
        mapped_only_merged_chars=mapped_chars, mapped_only_merged_tokens_est=est(mapped_chars),
        ratio_mapped_only_to_corpus=round(mapped_chars / corpus_chars, 4) if corpus_chars else 0.0,
    )


# ------------------------------------------------------------- store glue


def load_source_texts(store, source_ids: Iterable[str]) -> tuple[dict[str, str | None], dict[str, dict]]:
    """Extracted text + digest metadata for each source id, via the same
    extractor the research corpus uses. Unknown or text-less sources map to
    None. Import-light so tests can pass an in-memory store."""
    from wmed.evidence.extract import extract_text

    texts: dict[str, str | None] = {}
    meta: dict[str, dict] = {}
    for sid in source_ids:
        try:
            rec = store.load(sid)
        except (OSError, ValueError):
            texts[sid] = None
            continue
        if rec.content_file is None:
            texts[sid] = None
            continue
        content = (store.dir_for(sid) / rec.content_file).read_bytes()
        texts[sid] = extract_text(content, rec.content_file) or None
        meta[sid] = {"content_file": rec.content_file, "content_sha256": rec.metadata.get("content_hash")}
    return texts, meta


def load_derived_indexes(store, source_ids: Iterable[str]) -> dict[str, str]:
    """Each source's DERIVED table header-unit index (item 2), keyed by id.

    Separate from ``load_source_texts`` on purpose: the verbatim text and our
    reading of a table's layout must never arrive in the same string, or a
    derived line becomes quotable as a source excerpt.
    """
    from wmed.evidence.extract import extract_source_text

    out: dict[str, str] = {}
    for sid in source_ids:
        try:
            rec = store.load(sid)
        except (OSError, ValueError):
            continue
        if rec.content_file is None:
            continue
        content = (store.dir_for(sid) / rec.content_file).read_bytes()
        derived = extract_source_text(content, rec.content_file).derived_index
        if derived:
            out[sid] = derived
    return out


def extractor_label() -> str:
    try:
        import pypdf

        return f"wmed.evidence.extract (pypdf {pypdf.__version__})"
    except ImportError:  # pragma: no cover
        return "wmed.evidence.extract"
