"""Question-aware passage search over the local evidence store.

The store is shared across topics: a CDC page retrieved for one chapter can
answer another chapter's question. This index reads every stored source's
verbatim text (cached by content hash, so a PDF is extracted once), cuts it
into sentence windows with ORIGINAL character offsets, and scores windows
against an investigation task's concept groups.

A window answers a task only when it matches every REQUIRED concept group
(condition AND population AND relationship, say) — co-occurrence of the topic
title alone is not an answer. Scores order results; they never admit
evidence. Admission stays with the gap reviewer's deterministic gates.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Iterable, Mapping
from pathlib import Path

from wmed.evidence.excerpts import content_words, excerpt_id, tokenize
from wmed.evidence.page_rendition import is_page_marker
from wmed.evidence.page_rendition import locator as page_locator
from wmed.investigation.models import ConceptGroup, InvestigationTask, PassageRef

#: A real sentence end: terminal punctuation (optionally closed by a
#: bracket or quote) followed by whitespace — not a PDF line break.
_SENTENCE_END = re.compile(r"[.!?][)\]\"']?(?=\s)")
_BOUNDARY = re.compile(r"(?<=[.!?;])\s+(?=[A-Z0-9(\[\"'•\-])|\n+")


def phrase_in(seq: list[str], toks: set[str], term: list[str], max_gap: int = 2) -> bool:
    """A one-token term is present; a multi-token term must occur IN ORDER with
    at most ``max_gap`` other tokens between consecutive words, so "seek
    medical care" is not matched by "sexual contact ... healthcare providers"."""
    if not all(t in toks for t in term):
        return False
    if len(term) == 1:
        return True
    for i, tok in enumerate(seq):
        if tok != term[0]:
            continue
        pos, ok = i, True
        for want in term[1:]:
            nxt = next((j for j in range(pos + 1, min(len(seq), pos + 2 + max_gap)) if seq[j] == want), None)
            if nxt is None:
                ok = False
                break
            pos = nxt
        if ok:
            return True
    return False


def _term_tokens(term: str) -> list[str]:
    toks = [t for t in tokenize(term) if t]
    words = content_words(toks)
    # Keep short but meaningful tokens (e.g. "ors", "hus") that content_words drops.
    return [t for t in toks if t in words or (len(t) >= 2 and not t.isdigit() and t.isalpha() and len(toks) == 1)]


#: A source no longer than this is handed to an assessment whole rather than
#: as sentence windows.
WHOLE_SOURCE_CHARS = 6_000


_MD_HEADING = re.compile(r"^(#{1,6}) +(\S.*)$", re.MULTILINE)
_TABLE_LINE = re.compile(r"\s*(?:\[\[table |Table \d+[-–]\d+ \()")
#: Section-path placeholder for a table: its position does not establish its section.
TABLE_SECTION_UNKNOWN = "(table: its section is not established by where the layout placed it)"


class SourceText:
    def __init__(self, source_id: str, text: str, completeness: str | None = None, title: str = "",
                 topics: Iterable[str] = ()):
        self.source_id = source_id
        self.text = text
        self.completeness = completeness
        self.title = title
        self.topics = list(topics)
        self.sha256 = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self.spans: list[tuple[int, int]] = []
        pos = 0
        for m in _BOUNDARY.finditer(text):
            if text[pos:m.start()].strip():
                self.spans.append((pos, m.start()))
            pos = m.end()
        if text[pos:].strip():
            self.spans.append((pos, len(text)))
        self.seqs: list[list[str]] = [tokenize(text[s:e]) for s, e in self.spans]
        self.tokens: list[set[str]] = [set(q) for q in self.seqs]

    def heading_before(self, start: int) -> str | None:
        """The nearest short title-like line above ``start`` (section or table
        heading), so a passage cut from a table keeps what its rows mean."""
        head = self.text[max(0, start - 1500):start]
        found: list[str] = []
        for line in reversed(head.split("\n")[:-1]):
            s = line.strip()
            if is_page_marker(s):
                continue
            if s and len(s) <= 90 and s[-1] not in ".!?;":
                found.append(s)
                if len(found) == 2:
                    break
        return " / ".join(reversed(found)) or None

    def section_path(self, start: int) -> list[str]:
        """Root-first section ancestry at ``start`` from markdown heading
        levels (``#``, ``##``, ...), which a chapter rendition writes from
        its typeset heading sizes. [] for a source without such headings."""
        if getattr(self, "_headings", None) is None:
            self._headings = [(m.start(), len(m.group(1)), " ".join(m.group(2).split()))
                              for m in _MD_HEADING.finditer(self.text)]
        stack: list[tuple[int, str]] = []
        for pos, level, name in self._headings:
            if pos >= start:
                break
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, name))
        path = [n for _lvl, n in stack]
        line_start = self.text.rfind("\n", 0, start) + 1
        if path and _TABLE_LINE.match(self.text, line_start):
            # A typeset table floats: the rendition places it where the page
            # layout put it, which does not establish its section (Table
            # 219-5, a lightning-versus-electrical comparison, sits under
            # "Stunning (keraunoparalysis)"). Keep the chapter, mark the rest.
            return [path[0], TABLE_SECTION_UNKNOWN]
        return path

    def locator(self, start: int, end: int) -> str | None:
        """The page of a passage in a page-marked rendition, else None."""
        if "[[page pdf=" not in self.text:
            return None
        return page_locator(self.text, start, end)


class LocalEvidenceIndex:
    """Verbatim sentence windows for a set of stored sources."""

    #: Facet roles that describe a WHOLE document's scope. With
    #: ``title_facets`` on (the strict path, retrieval.discovery_workflow),
    #: a source whose title matches one of them satisfies it for every
    #: window, at a lower score than an in-text match: a paper titled "... in
    #: Children ..." is about children in its treatment paragraph too
    #: (Liptzin 2018's SpO2 sentence, 2026-09-25). Intervention and
    #: relationship facets must still be in the text.
    TITLE_SCOPE_ROLES = frozenset({"population", "condition", "setting"})

    def __init__(self, sources: Iterable[SourceText], window: int = 3, *, title_facets: bool = False):
        self.sources = {s.source_id: s for s in sources}
        self.window = window
        self.title_facets = title_facets

    # -- construction -----------------------------------------------------------

    @classmethod
    def from_store(cls, store, *, source_ids: Iterable[str] | None = None, cache_dir: Path | None = None,
                   window: int = 3) -> LocalEvidenceIndex:
        from wmed.evidence.extract import extract_text

        out: list[SourceText] = []
        for sid in (list(source_ids) if source_ids is not None else store.list_ids()):
            try:
                rec = store.load(sid)
            except (OSError, ValueError):
                continue
            if rec.content_file is None:
                continue
            text = _cached_text(store, rec, cache_dir, extract_text)
            if not text:
                continue
            art = rec.metadata.get("artifact") or {}
            out.append(SourceText(sid, text, art.get("completeness"), rec.metadata.get("title") or "",
                                  rec.metadata.get("topics") or []))
        return cls(out, window=window)

    def add(self, source: SourceText) -> None:
        self.sources[source.source_id] = source

    # -- search -----------------------------------------------------------------

    def search(self, task: InvestigationTask, *, limit: int = 12, source_ids: Iterable[str] | None = None,
               require_all: bool = True, expand: Mapping[str, list[str]] | None = None) -> list[PassageRef]:
        groups = [g for g in task.concepts if g.terms]
        if not groups:
            return []
        compiled = [(g, [tt for tt in (_term_tokens(t) for t in [*g.terms, *((expand or {}).get(g.role, []))]) if tt])
                    for g in groups]
        wanted = set(source_ids) if source_ids is not None else None
        hits: list[PassageRef] = []
        for sid, src in self.sources.items():
            if wanted is not None and sid not in wanted:
                continue
            found = self._search_source(src, compiled, require_all)
            if found and len(src.text) <= WHOLE_SOURCE_CHARS:
                # A small source (a table rendition, a section child, a
                # one-page protocol) is read WHOLE: sentence windows cut a
                # table into header-only and rows-only fragments, and the
                # assessment then judged the header alone (helicopter-hems
                # Table 58-2, 2026-09-17).
                roles = sorted({r for p in found for r in p.matched_roles})
                found = [PassageRef(passage_id=excerpt_id(sid, src.sha256, 0, len(src.text)), source_id=sid, start=0,
                                    end=len(src.text), text=src.text, score=max(p.score for p in found),
                                    matched_roles=roles, completeness=src.completeness,
                                    heading=next((p.heading for p in found if p.heading), src.heading_before(0)),
                                    locator=src.locator(0, len(src.text)), section_path=src.section_path(0))]
            hits.extend(found)
        hits.sort(key=lambda p: (-p.score, p.source_id, p.start))
        # One best window per overlapping region per source.
        out: list[PassageRef] = []
        taken: dict[str, list[tuple[int, int]]] = {}
        for p in hits:
            spans = taken.setdefault(p.source_id, [])
            if any(not (p.end <= s or p.start >= e) for s, e in spans):
                continue
            spans.append((p.start, p.end))
            out.append(p)
            if len(out) >= limit:
                break
        return out

    def _search_source(self, src: SourceText, compiled, require_all: bool) -> list[PassageRef]:
        n = len(src.spans)
        out: list[PassageRef] = []
        if not n:
            return out
        # Seed on sentences matching the rarest required group, then check the window.
        required = [(g, terms) for g, terms in compiled if g.required]
        seeds_by_group = []
        for g, terms in (required or compiled):
            seeds = {i for i, toks in enumerate(src.tokens) if any(phrase_in(src.seqs[i], toks, tt) for tt in terms)}
            seeds_by_group.append(seeds)
        # Every sentence matching any required facet seeds a window: the rarest
        # facet may sit in a table heading while the answer is in a row below it.
        seeds = set().union(*seeds_by_group) if seeds_by_group else set()
        half = self.window // 2
        for i in sorted(seeds):
            lo, hi = max(0, i - half), min(n - 1, i + half)
            toks = set().union(*src.tokens[lo:hi + 1])
            seqs = [src.seqs[k] for k in range(lo, hi + 1)]
            heading = src.heading_before(src.spans[lo][0])
            if heading:
                # A table row or list item means what its heading says it means.
                head = tokenize(heading)
                toks |= set(head)
                seqs.append(head)
            matched: list[str] = []
            score = 0.0
            missing_required = False
            scope = (src.title or running_header(src.text)) if self.title_facets else ""
            title_seq = tokenize(scope) if scope else []
            for g, terms in compiled:
                hit = [tt for tt in terms if any(phrase_in(q, set(q), tt) for q in seqs)]
                if hit:
                    matched.append(g.role)
                    score += (2.0 if g.required else 1.0) + 0.25 * min(len(hit), 4)
                elif title_seq and g.role in self.TITLE_SCOPE_ROLES and \
                        any(phrase_in(title_seq, set(title_seq), tt) for tt in terms):
                    matched.append(g.role)
                    score += 0.75
                elif g.required:
                    missing_required = True
            if require_all and missing_required:
                continue
            start, end = src.spans[lo][0], src.spans[hi][1]
            if src.completeness == "full_text":
                score += 0.5
            out.append(PassageRef(
                passage_id=excerpt_id(src.source_id, src.sha256, start, end), source_id=src.source_id,
                start=start, end=end, text=src.text[start:end], score=round(score, 3),
                matched_roles=sorted(set(matched)), completeness=src.completeness,
                heading=src.heading_before(start), locator=src.locator(start, end),
                section_path=src.section_path(start),
            ))
        return out

    def lead(self, source_id: str, sentences: int = 6) -> PassageRef | None:
        """The opening sentences of a source, for a source retrieved FOR a
        question whose wording shares no facet term with it."""
        src = self.sources.get(source_id)
        if src is None or not src.spans:
            return None
        hi = min(len(src.spans), sentences) - 1
        start, end = src.spans[0][0], src.spans[hi][1]
        return PassageRef(passage_id=excerpt_id(source_id, src.sha256, start, end), source_id=source_id, start=start,
                          end=end, text=src.text[start:end], completeness=src.completeness, matched_roles=[],
                          locator=src.locator(start, end), section_path=src.section_path(start))

    def widen(self, passage: PassageRef, max_chars: int = 500) -> PassageRef:
        """The passage widened to whole SENTENCES (terminal punctuation), at
        most ``max_chars`` each side. PDF text breaks 'sentences' at line
        ends, so a sentence window can start and end mid-sentence
        (Maggiorini 2006's capsule clause; UIAA 2008's dosage line)."""
        src = self.sources[passage.source_id]
        text = src.text
        lo_bound = max(0, passage.start - max_chars)
        head = text[lo_bound:passage.start]
        cut = max((m.end() for m in _SENTENCE_END.finditer(head)), default=None)
        start = lo_bound + cut if cut is not None else (lo_bound if passage.start - lo_bound < max_chars else passage.start)
        tail = text[passage.end:passage.end + max_chars]
        m = _SENTENCE_END.search(tail)
        end = passage.end + m.end() if m else min(len(text), passage.end + max_chars)
        if (start, end) == (passage.start, passage.end):
            return passage
        return passage.model_copy(update={
            "passage_id": excerpt_id(src.source_id, src.sha256, start, end), "start": start, "end": end,
            "text": text[start:end], "heading": src.heading_before(start), "locator": src.locator(start, end),
            "section_path": src.section_path(start),
        })

    def expand(self, passage: PassageRef, sentences: int = 3) -> PassageRef:
        """The same passage widened by ``sentences`` on each side, with its heading."""
        src = self.sources[passage.source_id]
        idx = [i for i, (s, e) in enumerate(src.spans) if not (e <= passage.start or s >= passage.end)]
        if not idx:
            return passage
        lo, hi = max(0, idx[0] - sentences), min(len(src.spans) - 1, idx[-1] + sentences)
        start, end = src.spans[lo][0], src.spans[hi][1]
        return passage.model_copy(update={
            "passage_id": excerpt_id(src.source_id, src.sha256, start, end), "start": start, "end": end,
            "text": src.text[start:end], "heading": src.heading_before(start), "locator": src.locator(start, end),
            "section_path": src.section_path(start),
        })


def _cached_text(store, rec, cache_dir: Path | None, extract_text) -> str | None:
    content_path = store.dir_for(rec.source_id) / rec.content_file
    digest = rec.metadata.get("content_hash")
    if cache_dir is not None and digest:
        cache_dir.mkdir(parents=True, exist_ok=True)
        hit = cache_dir / f"{digest.replace(':', '_')}.txt"
        miss = cache_dir / f"{digest.replace(':', '_')}.none"
        if hit.is_file():
            return hit.read_text()
        if miss.is_file():
            return None
    try:
        text = extract_text(content_path.read_bytes(), rec.content_file)
    except Exception:  # noqa: BLE001 — one unreadable file must not stop the index
        text = None
    if text:
        # A PDF text layer can yield a lone UTF-16 surrogate, which no UTF-8
        # file can hold: writing it crashed the whole index on the operational
        # store and left a truncated cache file that later reads took as
        # valid (textbook integration pass, 2026-09-26).
        text = text.encode("utf-8", "replace").decode("utf-8")
    if cache_dir is not None and digest:
        from wmed.ioutil import atomic_write_text

        if text:
            atomic_write_text(cache_dir / f"{digest.replace(':', '_')}.txt", text)
        else:
            atomic_write_text(cache_dir / f"{digest.replace(':', '_')}.none", "")
    return text or None


_HEADER_CACHE: dict[str, str] = {}


def running_header(text: str) -> str:
    """A document's repeated running header (a short line printed on at least
    three pages), or "". The scope title of a source whose stored title is
    missing (UIAA 2008 "Consensus Statement No.9: Children at Altitude",
    stored with an empty title)."""
    key = hashlib.sha256((text or "").encode("utf-8", "replace")).hexdigest()
    if key in _HEADER_CACHE:
        return _HEADER_CACHE[key]
    counts: dict[str, int] = {}
    for line in (text or "").splitlines():
        ln = " ".join(line.split())
        words = ln.split()
        caps = sum(1 for w in words if w[:1].isupper() or w[:1].isdigit())
        if 3 <= len(words) <= 15 and caps * 2 > len(words) and not re.search(r"\bpage\b|^\d+$", ln, re.I):
            counts[ln] = counts.get(ln, 0) + 1
    best = max(counts.items(), key=lambda kv: (kv[1], len(kv[0])), default=("", 0))
    out = best[0] if best[1] >= 3 else ""
    _HEADER_CACHE[key] = out
    return out


def render_passages(passages: list[PassageRef], titles: Mapping[str, str] | None = None) -> str:
    """Passages as the assessment request shows them: grouped per source, each
    verbatim with its heading, offsets and artifact completeness stated."""
    titles = titles or {}
    blocks: list[str] = []
    by_source: dict[str, list[PassageRef]] = {}
    for p in passages:
        by_source.setdefault(p.source_id, []).append(p)
    for sid, ps in by_source.items():
        comp = ps[0].completeness or "unknown"
        lines = [f'<source id="{sid}" title="{titles.get(sid, "")}" artifact="{comp}">']
        for p in sorted(ps, key=lambda x: x.start):
            if p.section_path:
                lines.append(f"[section: {' › '.join(p.section_path)}]")
            if p.heading:
                lines.append(f"[heading above passage: {p.heading}]")
            where = f" {p.locator}" if p.locator else ""
            lines.append(f"[passage {p.passage_id} chars {p.start}-{p.end}{where}]")
            lines.append(p.text)
        lines.append("</source>")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def concept_groups_cover(text: str, groups: list[ConceptGroup]) -> list[str]:
    """Roles of the required groups a text matches (for packet-claim checks)."""
    seq = tokenize(text)
    toks = set(seq)
    out = []
    for g in groups:
        if any(phrase_in(seq, toks, tt) for tt in (_term_tokens(term) for term in g.terms) if tt):
            out.append(g.role)
    return out
