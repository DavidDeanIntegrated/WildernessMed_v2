"""PASS evidence: a verbatim support quote, verified, plus a conservative
lexical sanity check (verifier tuning cycle v2, 2026-09-15).

WHY
    The v1 matrix calibration (three runs on byte-identical helicopter-hems
    input) disposed every unit every time, but marked concepts PASS that the
    draft never mentions — "acceleration" PASS in 2 of 3 runs, "sedation" in 1
    of 3 — each time citing a real section and real claim ids. A PASS that
    names only WHERE it looked cannot be audited. A PASS must now carry a
    short span copied from the draft, and code checks that span.

WHAT CODE CHECKS (deterministic, on the frozen candidate bytes)
    1. The quote is non-empty, at least `MIN_QUOTE_WORDS` words and at most
       `MAX_QUOTE_CHARS` characters.
    2. The quote occurs in the candidate — or, for a compound unit taught in
       separate sentences, each of up to `MAX_QUOTE_SPANS` spans joined by
       " … " does. The only normalisation is whitespace: runs of whitespace
       (spaces, tabs, line breaks, YAML indentation) compare equal to one
       space. Nothing else — not quotes, not dashes, not markdown — is
       normalised.
    3. The cited `draft_sections` are non-empty and every one resolves to a
       real heading of the candidate.
    4. Every cited claim id exists in the packet.
    5. LEXICAL SANITY — not semantics. It catches the impossible case (a
       quote about cabin noise offered for "acceleration"), and deliberately
       nothing subtler:
         * GROUP unit: one of the link's authored `concepts` (word-prefix, as
           the coverage checker reads them), or a word of its name, occurs in
           the quote.
         * FACET unit: the item text (after the last " — ") is split into
           conjuncts on "and" / "," / "versus"; alternatives on "or" / "/".
           Every conjunct of some alternative needs at least one of its
           content words in the quote, compared by word prefix after a fixed
           British->American spelling fold. A conjunct the contract names as
           one of its requirement's concepts must match by its own words; a
           conjunct the contract gives no concept for may instead match any
           concept of its requirement (the paraphrase allowance: "terrain"
           for "topography"). An item that opens with a
           nominalised head followed by a preposition ("coordination with
           military and government assets") requires the head itself.
         * A facet whose list header is a prepositional SCOPE ("in disasters
           and mass-casualty incidents — reconnaissance") also needs a header
           word in the quote, the paragraph containing it, or that
           paragraph's heading path: a landing-zone "high reconnaissance"
           orbit is not disaster reconnaissance.
       A facet with no content words is not lexically checkable and is
       reported as such, never rejected.

    A PASS failing any check is NOT certified. `verifier.aggregate_matrix`
    treats it as blocking and synthesizes a typed finding naming why.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

MIN_QUOTE_WORDS = 3
MAX_QUOTE_CHARS = 400
#: A compound unit ("rotor wash and static electricity") may be taught in two
#: or three separate sentences: the quote may join that many verbatim spans
#: with " … " (or " ... "), each span checked on its own.
MAX_QUOTE_SPANS = 3
_SPAN_SEPARATOR = re.compile(r"\s+(?:…|\.\.\.)\s+")

_WS = re.compile(r"\s+")

#: Function words and contract boilerplate that carry no concept.
STOPWORDS = frozenset(
    ["a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "by", "from", "at", "as", "is", "are", "be", "been", "being", "that", "this", "these", "those", "what", "which", "why", "how", "when", "where", "whether", "each", "their", "its", "it", "they", "them", "than", "versus", "vs", "between", "into", "about", "including", "include", "includes", "such", "not", "no", "nor", "may", "can", "should", "could", "would", "must", "who", "whom", "whose", "kept", "stated", "exactly", "sources", "source", "state", "states", "clinically", "meaningful", "rather", "over", "under", "within", "without", "before", "after", "during", "both", "either", "any", "all", "other", "others", "own", "same", "so", "do", "does", "done", "also", "only", "more", "most", "less", "least", "very", "per", "via", "one", "two", "three"]
)

#: A nominalised head noun: "coordination", "management", "assessment".
_NOMINAL_HEAD = re.compile(
    r"^([a-z]+(?:tion|sion|ment|ance|ence))\s+(?:with|of|between|for|at|during|in|on|by|from|after|before|to|across)\b"
)
#: A list header that restricts CONTEXT rather than naming a topic.
_SCOPE_HEADER = re.compile(r"^(?:in|during|for|at|after|before|within|on|when)\b")


def normalize_ws(text: str) -> str:
    return _WS.sub(" ", text).strip()


def _fold(text: str) -> str:
    """Lower-case, and fold the British spellings contracts use onto the
    American spellings drafts use. Applied to BOTH sides, so it can only
    make two spellings of one word compare equal."""
    t = text.lower().replace("-", " ").replace("/", " ")
    t = t.replace("ae", "e").replace("oe", "e")
    t = re.sub(r"(\w)is(e|ed|es|ing|ation|ations)\b", r"\1iz\2", t)
    t = re.sub(r"(\w)tre\b", r"\1ter", t)
    t = re.sub(r"(\w)our\b", r"\1or", t)
    return t


def content_words(text: str) -> list[str]:
    text = re.sub(r"\([^)]*\)", " ", text)
    return [w for w in re.findall(r"[a-z0-9]+", _fold(text)) if w not in STOPWORDS and len(w) > 1]


#: Shared leading letters that make two word forms the same word.
_MIN_SHARED_PREFIX = 5


def _word_matches(term: str, words: set[str]) -> bool:
    """Same word, allowing inflection and derivation: the words share their
    first five letters, or — for a term shorter than that — the quote word
    starts with the whole term. "destruction" matches "destroys",
    "sedation" matches "sedative"; "acceleration" does NOT match "access"
    (four shared letters)."""
    if len(term) < _MIN_SHARED_PREFIX:
        return any(w.startswith(term) for w in words)
    prefix = term[:_MIN_SHARED_PREFIX]
    return any(w.startswith(prefix) for w in words)


def _concept_matches(concept: str, folded_text: str) -> bool:
    """A contract concept as the coverage checker reads it: a word-initial
    (prefix) match, multi-word concepts as a phrase."""
    c = " ".join(re.findall(r"[a-z0-9]+", _fold(concept)))
    if not c:
        return False
    return re.search(r"(?<![a-z0-9])" + re.escape(c), folded_text) is not None


@dataclass
class DraftIndex:
    """The candidate, split once into paragraphs with their heading paths."""

    whole: str
    paragraphs: list[tuple[str, str]]  # (heading path, whitespace-normalised text)

    @classmethod
    def build(cls, markdown: str) -> DraftIndex:
        from wmed.publication.identity import split_frontmatter

        front, body = split_frontmatter(markdown)
        paragraphs: list[tuple[str, str]] = []
        if front is not None:
            # The frontmatter (including the structured clinical summary) is
            # one context block: its raw text, not the parsed YAML.
            paragraphs.append(("", normalize_ws(markdown[: len(markdown) - len(body)])))
        stack: list[tuple[int, str]] = []
        buf: list[str] = []

        def flush():
            if buf:
                paragraphs.append(("/".join(t for _, t in stack), normalize_ws("\n".join(buf))))
                buf.clear()

        for line in body.splitlines():
            m = re.match(r"^(#{2,6})\s+(.*?)\s*$", line)
            if m:
                flush()
                level = len(m.group(1))
                while stack and stack[-1][0] >= level:
                    stack.pop()
                stack.append((level, m.group(2)))
                continue
            if not line.strip():
                flush()
                continue
            buf.append(line)
        flush()
        return cls(whole=normalize_ws(markdown), paragraphs=paragraphs)

    def contains(self, quote: str) -> bool:
        q = normalize_ws(quote)
        return bool(q) and q in self.whole

    def context_of(self, quote: str) -> str:
        """The heading path and the SENTENCE(S) containing the quote, for each
        body paragraph containing it. A sentence, not the paragraph: a long
        landing-zone paragraph that mentions a disaster elsewhere does not put
        its reconnaissance orbit in a disaster. Frontmatter gives no context
        beyond the quote itself."""
        q = normalize_ws(quote)
        if not q:
            return ""
        out = []
        for path, text in self.paragraphs:
            if not path:
                continue
            start = text.find(q)
            while start != -1:
                end = start + len(q)
                left = max((m.end() for m in re.finditer(r"[.!?]\s", text[:start])), default=0)
                right_m = re.search(r"[.!?](\s|$)", text[end:])
                right = end + right_m.end() if right_m else len(text)
                out.append(f"{path} {text[left:right]}")
                start = text.find(q, end)
        return " ".join(out)


@dataclass
class LexicalResult:
    ok: bool
    checked: bool
    reason: str = ""


def _conjunct_groups(item: str) -> list[list[str]]:
    """Alternatives (any one suffices), each a list of conjuncts (all needed)."""
    item = re.sub(r"\([^)]*\)", " ", item)
    alternatives = re.split(r"\s+or\s+|/", item)
    out = []
    for alt in alternatives:
        parts = re.split(r"\s+and\s+|,|;|\s+versus\s+|\s+vs\.?\s+|\s+&\s+", alt)
        conj = [p for p in (x.strip() for x in parts) if content_words(p)]
        if conj:
            out.append(conj)
    return out


def lexical_support(unit, quote, context="") -> LexicalResult:
    """Is there ANY lexical relationship between the unit and its quote?

    `quote` may be one span or a list of spans, `context` the matching
    sentence context (one string, or one per span). A scoped facet needs its
    scope in EVERY span's context: two spans cannot borrow a disaster
    sentence's scope for a fixed-wing remark made elsewhere."""
    spans = [quote] if isinstance(quote, str) else list(quote)
    contexts = [context] * len(spans) if isinstance(context, str) else list(context)
    quote = " ".join(spans)
    folded_quote = " ".join(re.findall(r"[a-z0-9]+", _fold(quote)))
    qwords = set(folded_quote.split())
    kind = getattr(unit.kind, "value", unit.kind)
    if kind == "group":
        concepts = list(getattr(unit, "concepts", []) or [])
        name = unit.text.replace(" (optional)", "")
        name_words = [w for w in content_words(name.replace("_", " ")) if len(w) >= 4]
        if not concepts and not name_words:
            return LexicalResult(ok=True, checked=False, reason="group has no concepts or name words")
        if any(_concept_matches(c, folded_quote) for c in concepts):
            return LexicalResult(ok=True, checked=True)
        if any(_word_matches(w, qwords) for w in name_words):
            return LexicalResult(ok=True, checked=True)
        return LexicalResult(ok=False, checked=True, reason="quote contains none of the link's concepts or name words")
    if kind != "facet":
        return LexicalResult(ok=True, checked=False, reason="not a contract unit")
    text = unit.text
    header, item = (text.rsplit(" — ", 1) if " — " in text else ("", text))
    groups = _conjunct_groups(item)
    if not groups:
        return LexicalResult(ok=True, checked=False, reason="facet has no content words")
    head = _NOMINAL_HEAD.match(item.strip().lower())
    if head and not _word_matches(_fold(head.group(1)), qwords):
        return LexicalResult(ok=False, checked=True, reason=f"quote lacks the facet's head concept {head.group(1)!r}")
    concepts = list(getattr(unit, "concepts", []) or [])

    all_conjuncts = [c for conj in groups for c in conj]

    def distinctive(conjunct: str) -> list[str]:
        """A conjunct's own words minus those every sibling shares: in
        "fixed-wing versus rotor-wing roles", "wing" identifies neither side."""
        own = content_words(conjunct)
        others = {w for c in all_conjuncts if c is not conjunct for w in content_words(c)}
        return [w for w in own if w not in others] or own

    def conjunct_ok(conjunct: str) -> bool:
        if any(_word_matches(w, qwords) for w in distinctive(conjunct)):
            return True
        # A conjunct the contract author named as a concept of this
        # requirement ("acceleration", "sedat", "ear protection") must be
        # matched by its own words: a quote about a sibling concept of the
        # same link is exactly the false PASS this check exists for. A
        # conjunct the author gave no concept for ("topography",
        # "bystanders") may instead match any concept of its requirement —
        # the paraphrase allowance ("terrain", "spectators").
        folded_conj = " ".join(re.findall(r"[a-z0-9]+", _fold(conjunct)))
        if any(_concept_matches(c, folded_conj) for c in concepts):
            return False
        # The allowance may not be spent on a concept that names a SIBLING
        # conjunct or the head: "government assets" is not evidenced by the
        # word "coordination" that the head already needed.
        folded_siblings = " ".join(
            " ".join(re.findall(r"[a-z0-9]+", _fold(c))) for c in all_conjuncts if c is not conjunct
        )
        return any(
            _concept_matches(c, folded_quote) and not _concept_matches(c, folded_siblings)
            for c in concepts
        )

    satisfied = any(all(conjunct_ok(c) for c in conj) for conj in groups)
    if not satisfied:
        missing = [c for c in groups[0] if not conjunct_ok(c)]
        return LexicalResult(ok=False, checked=True, reason="quote lacks facet term(s): " + "; ".join(missing))
    if header and _SCOPE_HEADER.match(header.strip().lower()):
        scope_words = content_words(header)
        for span, ctx in zip(spans, contexts, strict=True):
            ctx_words = set(re.findall(r"[a-z0-9]+", _fold(f"{span} {ctx}")))
            if scope_words and not any(_word_matches(w, ctx_words) for w in scope_words):
                return LexicalResult(
                    ok=False, checked=True,
                    reason=f"quote span outside the facet's scope ({header}): {span[:60]!r}",
                )
    return LexicalResult(ok=True, checked=True)


@dataclass
class PassCheck:
    valid: bool
    reason: str = ""
    #: "quote" (structural: missing/short/long/not contained), "section",
    #: "claim", "lexical", or "" when valid.
    category: str = ""
    lexical_checked: bool = False


def check_pass_support(
    unit,
    disposition,
    draft: DraftIndex,
    section_digests: dict[str, str],
    packet_claim_ids: set[str] | None,
) -> PassCheck:
    from wmed.verification.unit_cache import resolve_section

    quote = normalize_ws(getattr(disposition, "support_quote", "") or "")
    if not quote:
        return PassCheck(False, "PASS without a support_quote", "quote")
    if len(quote.split()) < MIN_QUOTE_WORDS:
        return PassCheck(False, f"support_quote shorter than {MIN_QUOTE_WORDS} words", "quote")
    if len(quote) > MAX_QUOTE_CHARS:
        return PassCheck(False, f"support_quote longer than {MAX_QUOTE_CHARS} characters", "quote")
    spans = [x for x in (normalize_ws(p) for p in _SPAN_SEPARATOR.split(quote)) if x]
    if len(spans) > MAX_QUOTE_SPANS:
        return PassCheck(False, f"support_quote joins more than {MAX_QUOTE_SPANS} spans", "quote")
    absent = [sp for sp in spans if not draft.contains(sp)]
    if absent:
        return PassCheck(
            False, f"support_quote does not occur verbatim in the draft: {absent[0][:80]!r}", "quote"
        )
    if not disposition.draft_sections:
        return PassCheck(False, "PASS names no draft section", "section")
    unresolved = [s for s in disposition.draft_sections if resolve_section(s, section_digests) is None]
    if unresolved:
        return PassCheck(False, f"draft section(s) not in the draft: {', '.join(unresolved[:3])}", "section")
    if packet_claim_ids is not None:
        unknown = [c for c in disposition.claim_ids if c not in packet_claim_ids]
        if unknown:
            return PassCheck(False, f"claim id(s) not in the packet: {', '.join(unknown[:4])}", "claim")
    lex = lexical_support(unit, spans, [draft.context_of(sp) for sp in spans])
    if not lex.ok:
        return PassCheck(False, lex.reason, "lexical", lexical_checked=True)
    return PassCheck(True, lexical_checked=lex.checked)
