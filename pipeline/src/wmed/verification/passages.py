"""Code-owned evidence addressing: candidate passages and corpus passages.

Verifier contract/evidence redesign (2026-09-15). Tuning cycle v2 asked the
model to COPY a support quote and then checked the copy: 23 of 237 quotes were
refused because the model had stripped `**` and `[@citation]` markers, and a
lexical check refused 51 more, mostly legitimate paraphrase. The lesson was not
"normalise harder". The model should SELECT evidence by address and code should
RENDER it, so a quote is never model-authored text.

``CandidateIndex``
    The frozen candidate split into addressable passages — frontmatter keys,
    headings, paragraphs, list items (with their lead-in), table rows (with
    their header), bibliography entries — and deterministic sentence
    subpassages for long blocks. Every passage resolves to exact raw content,
    its heading path and its offsets.

``CorpusIndex``
    The exact corpus string the verifier was sent, split per `<source id>`
    block into packed sentence windows. Records which packet sources have no
    readable text at all, so a claim id can never stand in for evidence nobody
    could read.

OFFSETS are Python ``str`` indices, i.e. Unicode code points, into the exact
string indexed. UTF-8 byte offsets are recorded beside them.

IDS are deterministic within one frozen artifact and carry a 4-hex tag derived
from the index digest (index version + artifact sha256): ``D1a2b.0012`` /
``D1a2b.0012.03`` for the candidate, ``S9c0d.00417`` for the corpus. An id
minted for a different candidate or corpus does not resolve. Resolution is by
id only: code never searches the article for the first matching text.

Eligibility is structural, not semantic: a bibliography title that contains
"sedation" is not article teaching, and neither is a heading or a metadata key.
Whether an eligible passage actually TEACHES a criterion is the model's
judgement, recorded and never inferred here.
"""

from __future__ import annotations

import hashlib
import itertools
import re
from dataclasses import dataclass, field
from enum import Enum

CANDIDATE_INDEX_VERSION = "candidate-passages-v1"
CORPUS_INDEX_VERSION = "corpus-passages-v1"

#: A block longer than this (characters) also gets sentence subpassages, so a
#: 3,000-character landing-zone paragraph can be cited sentence by sentence.
SUBPASSAGE_THRESHOLD = 600
#: Corpus passages are runs of whole sentences packed up to this many
#: characters (a single longer sentence stays whole).
CORPUS_WINDOW_CHARS = 700

#: Frontmatter keys whose content is article teaching. Everything else in the
#: frontmatter (ids, dates, source lists, related topics) is metadata.
TEACHING_FRONTMATTER_KEYS = frozenset({"clinical_summary"})
_BIBLIOGRAPHY_HEADINGS = re.compile(r"^(references|bibliography|sources|works cited)$", re.IGNORECASE)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class PassageKind(str, Enum):
    FRONTMATTER = "frontmatter"
    SUMMARY_ITEM = "summary_item"
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    LIST_ITEM = "list_item"
    TABLE_HEADER = "table_header"
    TABLE_ROW = "table_row"
    BIBLIOGRAPHY_ENTRY = "bibliography_entry"
    SENTENCE = "sentence"
    # corpus
    SOURCE_TEXT = "source_text"
    DERIVED_INDEX = "derived_index"
    OMISSION_MARKER = "omission_marker"


@dataclass
class Passage:
    passage_id: str
    kind: PassageKind
    start: int
    end: int
    text: str
    byte_start: int
    byte_end: int
    #: Heading titles enclosing the passage, outermost first.
    heading_path: list[str] = field(default_factory=list)
    eligible: bool = True
    parent_id: str | None = None
    #: A list item's introducing paragraph; a table row's header row text.
    lead_in_id: str | None = None
    table_header: str | None = None
    prev_id: str | None = None
    next_id: str | None = None
    #: Corpus passages: which source block, and offsets within the block text.
    source_id: str | None = None
    block_start: int | None = None
    block_end: int | None = None
    #: Frontmatter key or summary location, for display.
    label: str = ""

    @property
    def section(self) -> str:
        return "/".join(self.heading_path)

    def to_dict(self) -> dict:
        out = {
            "passage_id": self.passage_id,
            "kind": self.kind.value,
            "start": self.start,
            "end": self.end,
            "byte_start": self.byte_start,
            "byte_end": self.byte_end,
            "section": self.section,
            "eligible": self.eligible,
        }
        for key in ("parent_id", "lead_in_id", "table_header", "source_id", "label"):
            value = getattr(self, key)
            if value:
                out[key] = value
        return out


# ------------------------------------------------------------- sentences

_ABBREVIATIONS = re.compile(
    r"(?:\b(?:e\.g|i\.e|et al|vs|cf|approx|Dr|Mr|Ms|Mrs|Fig|No|Ref|Suppl|Vol|min|max|ca|St)\.|\b[A-Z]\.)$"
)
_BOUNDARY = re.compile(r"[.!?](?:[\"'”’)\]]*)(?=\s+)")
_CITATION_RUN = re.compile(r"\s*(?:\[@[^\]\s]+\]\s*)+")


def sentence_spans(text: str, start: int = 0, end: int | None = None) -> list[tuple[int, int]]:
    """Deterministic sentence spans over ``text[start:end]`` (absolute
    offsets). Citation markers after a full stop stay with the sentence they
    follow; common abbreviations and initials do not end a sentence; decimals
    cannot (no whitespace after the point). Leading/trailing whitespace of
    each span is excluded. Pure; no model."""
    end = len(text) if end is None else end
    spans: list[tuple[int, int]] = []
    cur = start
    for m in _BOUNDARY.finditer(text, start, end):
        stop = m.end()
        if _ABBREVIATIONS.search(text[max(cur, stop - 12):stop]):
            continue
        c = _CITATION_RUN.match(text, stop, end)
        if c and "[@" in c.group(0):
            stop = c.end()
            while stop > m.end() and text[stop - 1].isspace():
                stop -= 1
        spans.append((cur, stop))
        cur = stop
    spans.append((cur, end))
    out = []
    for s, e in spans:
        while s < e and text[s].isspace():
            s += 1
        while e > s and text[e - 1].isspace():
            e -= 1
        if e > s:
            out.append((s, e))
    return out


class _ByteOffsets:
    """Code-point offset -> UTF-8 byte offset, computed once."""

    def __init__(self, text: str):
        self._cum = [0]
        total = 0
        for ch in text:
            total += len(ch.encode("utf-8"))
            self._cum.append(total)

    def __call__(self, i: int) -> int:
        return self._cum[i]


# -------------------------------------------------------------- candidate


@dataclass
class _Line:
    start: int
    end: int  # excluding the newline
    text: str


def _lines(text: str, start: int, end: int) -> list[_Line]:
    out: list[_Line] = []
    pos = start
    while pos < end:
        nl = text.find("\n", pos, end)
        stop = end if nl == -1 else nl
        out.append(_Line(pos, stop, text[pos:stop]))
        pos = stop + 1
    return out


_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_LIST_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+")
_TABLE_LINE = re.compile(r"^\s*\|")
_TABLE_SEPARATOR = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_FM_KEY = re.compile(r"^([A-Za-z_][\w-]*):")
_SUMMARY_TEXT_ITEM = re.compile(r"^(\s*)- text:")
_SUMMARY_ENTRY = re.compile(r"^\s*- id:\s*(\S+)")
_SUMMARY_SECTION = re.compile(r"^\s{2,}([a-z_]+):\s*$")


class CandidateIndex:
    """Addressable passages of one exact candidate string."""

    version = CANDIDATE_INDEX_VERSION

    def __init__(self, candidate: str):
        self.candidate = candidate
        self.candidate_sha256 = _sha(candidate)
        self.digest = _sha(f"{self.version}\n{self.candidate_sha256}")
        self.tag = self.digest[:4]
        self.passages: list[Passage] = []
        self._by_id: dict[str, Passage] = {}
        self._bytes = _ByteOffsets(candidate)
        self._n = 0
        self._build()

    # -- construction ----------------------------------------------------
    def _mint(self, kind: PassageKind, start: int, end: int, **kw) -> Passage:
        self._n += 1
        p = Passage(
            passage_id=f"D{self.tag}.{self._n:04d}", kind=kind, start=start, end=end,
            text=self.candidate[start:end], byte_start=self._bytes(start), byte_end=self._bytes(end), **kw,
        )
        self.passages.append(p)
        self._by_id[p.passage_id] = p
        return p

    def _sub(self, parent: Passage, spans: list[tuple[int, int]], kind: PassageKind = PassageKind.SENTENCE,
             labels: list[str] | None = None) -> None:
        for k, (s, e) in enumerate(spans, start=1):
            sp = Passage(
                passage_id=f"{parent.passage_id}.{k:02d}", kind=kind, start=s, end=e,
                text=self.candidate[s:e], byte_start=self._bytes(s), byte_end=self._bytes(e),
                heading_path=list(parent.heading_path), eligible=parent.eligible, parent_id=parent.passage_id,
                lead_in_id=parent.lead_in_id, table_header=parent.table_header,
                label=(labels[k - 1] if labels else parent.label),
            )
            self.passages.append(sp)
            self._by_id[sp.passage_id] = sp

    def _build(self) -> None:
        text = self.candidate
        body_start = 0
        if text.startswith("---\n"):
            close = text.find("\n---\n", 4)
            if close != -1:
                self._frontmatter(4, close + 1)
                body_start = close + len("\n---\n")
        self._body(body_start, len(text))
        blocks = [p for p in self.passages if p.parent_id is None]
        for a, b in itertools.pairwise(blocks):
            a.next_id, b.prev_id = b.passage_id, a.passage_id

    def _frontmatter(self, start: int, end: int) -> None:
        lines = _lines(self.candidate, start, end)
        keys: list[tuple[str, int]] = []
        for n, ln in enumerate(lines):
            m = _FM_KEY.match(ln.text)
            if m:
                keys.append((m.group(1), n))
        for idx, (key, n) in enumerate(keys):
            last = (keys[idx + 1][1] if idx + 1 < len(keys) else len(lines)) - 1
            while last > n and not lines[last].text.strip():
                last -= 1
            p = self._mint(
                PassageKind.FRONTMATTER, lines[n].start, lines[last].end,
                heading_path=["frontmatter", key], eligible=key in TEACHING_FRONTMATTER_KEYS, label=key,
            )
            if key in TEACHING_FRONTMATTER_KEYS:
                spans, labels = self._summary_items(lines[n + 1:last + 1])
                self._sub(p, spans, PassageKind.SUMMARY_ITEM, labels)

    def _summary_items(self, lines: list[_Line]) -> tuple[list[tuple[int, int]], list[str]]:
        spans: list[tuple[int, int]] = []
        labels: list[str] = []
        entry, section = "", ""
        i = 0
        while i < len(lines):
            ln = lines[i]
            if m := _SUMMARY_ENTRY.match(ln.text):
                entry = m.group(1)
            if (m := _SUMMARY_SECTION.match(ln.text)) and not ln.text.strip().startswith("-"):
                section = m.group(1)
            if m := _SUMMARY_TEXT_ITEM.match(ln.text):
                indent = len(m.group(1))
                j = i + 1
                while j < len(lines):
                    nxt = lines[j].text
                    lead = len(nxt) - len(nxt.lstrip())
                    if nxt.strip() and lead <= indent:
                        break
                    j += 1
                spans.append((ln.start + indent, lines[j - 1].end))
                labels.append(f"clinical_summary/{entry}/{section}".rstrip("/"))
                i = j
                continue
            i += 1
        return spans, labels

    def _body(self, start: int, end: int) -> None:
        lines = _lines(self.candidate, start, end)
        stack: list[tuple[int, str]] = []
        biblio_level: int | None = None
        last_paragraph: Passage | None = None
        i = 0

        def path() -> list[str]:
            return [t for _, t in stack]

        def in_biblio() -> bool:
            return biblio_level is not None

        while i < len(lines):
            ln = lines[i]
            if not ln.text.strip():
                i += 1
                continue
            if m := _HEADING.match(ln.text):
                level, title = len(m.group(1)), m.group(2)
                while stack and stack[-1][0] >= level:
                    stack.pop()
                if biblio_level is not None and level <= biblio_level:
                    biblio_level = None
                stack.append((level, title))
                self._mint(PassageKind.HEADING, ln.start, ln.end, heading_path=path(), eligible=False)
                if _BIBLIOGRAPHY_HEADINGS.match(title.strip()):
                    biblio_level = level
                last_paragraph = None
                i += 1
                continue
            if _FENCE.match(ln.text):
                j = i + 1
                while j < len(lines) and not _FENCE.match(lines[j].text):
                    j += 1
                j = min(j, len(lines) - 1)
                self._block(PassageKind.PARAGRAPH, lines[i].start, lines[j].end, path(), in_biblio())
                last_paragraph = None
                i = j + 1
                continue
            if _TABLE_LINE.match(ln.text):
                j = i
                while j < len(lines) and _TABLE_LINE.match(lines[j].text):
                    j += 1
                rows = lines[i:j]
                header = rows[0]
                header_p = self._mint(PassageKind.TABLE_HEADER, header.start, header.end, heading_path=path(),
                                      eligible=False)
                for row in rows[1:]:
                    if _TABLE_SEPARATOR.match(row.text):
                        continue
                    self._mint(PassageKind.TABLE_ROW, row.start, row.end, heading_path=path(),
                               eligible=not in_biblio(), table_header=header.text, lead_in_id=header_p.passage_id)
                last_paragraph = None
                i = j
                continue
            if m := _LIST_ITEM.match(ln.text):
                indent = len(m.group(1))
                j = i + 1
                while j < len(lines):
                    nxt = lines[j].text
                    if not nxt.strip() or _HEADING.match(nxt) or _TABLE_LINE.match(nxt):
                        break
                    lm = _LIST_ITEM.match(nxt)
                    if lm and len(lm.group(1)) <= indent:
                        break
                    j += 1
                kind = PassageKind.BIBLIOGRAPHY_ENTRY if in_biblio() else PassageKind.LIST_ITEM
                self._block(kind, ln.start, lines[j - 1].end, path(), in_biblio(),
                            lead_in=last_paragraph.passage_id if last_paragraph else None)
                i = j
                continue
            j = i + 1
            while j < len(lines):
                nxt = lines[j].text
                if not nxt.strip() or _HEADING.match(nxt) or _LIST_ITEM.match(nxt) or _TABLE_LINE.match(nxt) or _FENCE.match(nxt):
                    break
                j += 1
            kind = PassageKind.BIBLIOGRAPHY_ENTRY if in_biblio() else PassageKind.PARAGRAPH
            p = self._block(kind, ln.start, lines[j - 1].end, path(), in_biblio())
            last_paragraph = p
            i = j

    def _block(self, kind: PassageKind, start: int, end: int, heading_path: list[str], biblio: bool,
               lead_in: str | None = None) -> Passage:
        p = self._mint(kind, start, end, heading_path=heading_path, eligible=not biblio, lead_in_id=lead_in)
        if p.eligible and end - start > SUBPASSAGE_THRESHOLD:
            spans = sentence_spans(self.candidate, start, end)
            if len(spans) > 1:
                self._sub(p, spans)
        return p

    # -- lookup ------------------------------------------------------------
    def get(self, passage_id: str) -> Passage | None:
        return self._by_id.get(passage_id)

    def blocks(self) -> list[Passage]:
        return [p for p in self.passages if p.parent_id is None]

    def children(self, passage_id: str) -> list[Passage]:
        return [p for p in self.passages if p.parent_id == passage_id]

    def reconstruct(self) -> str:
        """The candidate rebuilt from top-level passages and the gaps between
        them. Equal to the candidate by construction; tested."""
        out: list[str] = []
        pos = 0
        for p in self.blocks():
            out.append(self.candidate[pos:p.start])
            out.append(p.text)
            pos = p.end
        out.append(self.candidate[pos:])
        return "".join(out)

    def identity(self) -> dict:
        return {
            "index_version": self.version,
            "candidate_sha256": self.candidate_sha256,
            "index_digest": self.digest,
            "tag": self.tag,
            "passages": len(self.passages),
        }

    # -- rendering for the model --------------------------------------------
    def render(self) -> str:
        """The candidate as the model reads it: every block's exact text,
        prefixed by its id; long blocks marked sentence by sentence; metadata
        frontmatter and headings shown without ids (they are not teaching)."""
        lines: list[str] = [
            (
                f"(candidate passages; index {self.version}, tag {self.tag}; cite passages by id. "
                "Unmarked lines are headings or metadata and cannot be cited as teaching.)"
            )
        ]
        for p in self.blocks():
            kids = self.children(p.passage_id)
            if p.kind is PassageKind.HEADING:
                lines.append(p.text)
            elif p.kind is PassageKind.FRONTMATTER and not p.eligible:
                lines.append(f"[frontmatter {p.label}: metadata, not citable]")
            elif kids:
                # The parent's exact text with each subpassage id inserted where
                # that subpassage starts: nothing between subpassages is lost.
                buf, pos = [f"[[{p.passage_id}]] "], p.start
                for k in kids:
                    buf.append(self.candidate[pos:k.start])
                    buf.append(f"[[{k.passage_id}]] ")
                    pos = k.start
                buf.append(self.candidate[pos:p.end])
                lines.append("".join(buf))
            elif p.kind is PassageKind.BIBLIOGRAPHY_ENTRY:
                lines.append(f"[[{p.passage_id}]] (bibliography, not teaching) {p.text}")
            else:
                lines.append(f"[[{p.passage_id}]] {p.text}")
        return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- corpus

_SOURCE_OPEN = re.compile(r'<source id="([^"]+)"[^>]*>')
_SOURCE_CLOSE = "\n</source>"
_OMISSION = re.compile(r"^\[(?:\.\.\. \d+ chars omitted|required passage chars)[^\]]*\]$")


class CorpusIndex:
    """Addressable passages of one exact corpus string, per source block."""

    version = CORPUS_INDEX_VERSION

    def __init__(self, corpus: str, packet_source_ids: set[str] | None = None):
        self.corpus = corpus
        self.corpus_sha256 = _sha(corpus)
        self.digest = _sha(f"{self.version}\n{self.corpus_sha256}")
        self.tag = self.digest[:4]
        self.passages: list[Passage] = []
        self._by_id: dict[str, Passage] = {}
        self._bytes = _ByteOffsets(corpus)
        #: source id -> (block content start, end, block text sha256)
        self.blocks: dict[str, tuple[int, int, str]] = {}
        self._build()
        packet_ids = set(packet_source_ids or ())
        #: Packet sources with no readable text in this corpus.
        self.unavailable_source_ids: set[str] = packet_ids - {
            sid for sid in self.blocks if any(p.source_id == sid and p.kind is PassageKind.SOURCE_TEXT for p in self.passages)
        }

    def _build(self) -> None:
        text = self.corpus
        n = 0
        for m in _SOURCE_OPEN.finditer(text):
            sid = m.group(1)
            content_start = m.end() + 1 if text.startswith("\n", m.end()) else m.end()
            close = text.find(_SOURCE_CLOSE, content_start)
            if close == -1:
                close = len(text)
            # Skip the "Title: …\n---\n" header; its words are metadata.
            sep = text.find("\n---\n", content_start, close)
            body_start = sep + len("\n---\n") if sep != -1 else content_start
            if sid in self.blocks:
                # A duplicated block is ambiguous evidence; index only the first.
                continue
            self.blocks[sid] = (body_start, close, _sha(text[body_start:close]))
            derived_at = text.find("[DERIVED TABLE INDEX", body_start, close)
            regions = [(body_start, derived_at if derived_at != -1 else close, PassageKind.SOURCE_TEXT)]
            if derived_at != -1:
                regions.append((derived_at, close, PassageKind.DERIVED_INDEX))
            for r_start, r_end, kind in regions:
                for s, e, k in self._windows(r_start, r_end, kind):
                    n += 1
                    p = Passage(
                        passage_id=f"S{self.tag}.{n:05d}", kind=k, start=s, end=e, text=text[s:e],
                        byte_start=self._bytes(s), byte_end=self._bytes(e), source_id=sid,
                        block_start=s - body_start, block_end=e - body_start,
                        eligible=k is PassageKind.SOURCE_TEXT,
                    )
                    self.passages.append(p)
                    self._by_id[p.passage_id] = p

    def _windows(self, start: int, end: int, kind: PassageKind):
        text = self.corpus
        if kind is PassageKind.DERIVED_INDEX:
            s, e = start, end
            while e > s and text[e - 1].isspace():
                e -= 1
            if e > s:
                yield s, e, kind
            return
        units: list[tuple[int, int, PassageKind, bool]] = []  # (s, e, kind, paragraph_start)
        para: list[_Line] = []

        def close_paragraph():
            if para:
                ps, pe = para[0].start, para[-1].end
                for k, (s, e) in enumerate(sentence_spans(text, ps, pe)):
                    units.append((s, e, PassageKind.SOURCE_TEXT, k == 0))
                para.clear()

        for ln in _lines(text, start, end):
            if not ln.text.strip():
                close_paragraph()
            elif _OMISSION.match(ln.text.strip()):
                close_paragraph()
                units.append((ln.start, ln.end, PassageKind.OMISSION_MARKER, True))
            else:
                para.append(ln)
        close_paragraph()
        cur: list[tuple[int, int]] = []

        def flush():
            if cur:
                yield_s, yield_e = cur[0][0], cur[-1][1]
                cur.clear()
                return yield_s, yield_e
            return None

        for s, e, k, para_start in units:
            if k is PassageKind.OMISSION_MARKER:
                if (w := flush()) is not None:
                    yield (*w, PassageKind.SOURCE_TEXT)
                yield s, e, k
                continue
            size = (cur[-1][1] - cur[0][0]) if cur else 0
            full = cur and (size + (e - s) > CORPUS_WINDOW_CHARS or (para_start and size >= CORPUS_WINDOW_CHARS // 2))
            if full and (w := flush()) is not None:
                yield (*w, PassageKind.SOURCE_TEXT)
            cur.append((s, e))
        if (w := flush()) is not None:
            yield (*w, PassageKind.SOURCE_TEXT)

    def get(self, passage_id: str) -> Passage | None:
        return self._by_id.get(passage_id)

    def identity(self) -> dict:
        return {
            "index_version": self.version,
            "corpus_sha256": self.corpus_sha256,
            "index_digest": self.digest,
            "tag": self.tag,
            "passages": len(self.passages),
            "sources": len(self.blocks),
            "unavailable_source_ids": sorted(self.unavailable_source_ids),
        }

    def render(self) -> str:
        """The corpus with each passage prefixed by its id, byte-for-byte
        otherwise: text between passages (block headers, blank lines) is kept."""
        out: list[str] = []
        pos = 0
        for p in self.passages:
            out.append(self.corpus[pos:p.start])
            out.append(f"[[{p.passage_id}]] ")
            out.append(p.text)
            pos = p.end
        out.append(self.corpus[pos:])
        header = (
            f"(corpus passages; index {self.version}, tag {self.tag}; cite source evidence by passage id. "
            "Passages marked as a derived table index or an omission marker are not source text.)\n"
        )
        return header + "".join(out)


def render_quotes(index: CandidateIndex | CorpusIndex, passage_ids: list[str]) -> list[dict]:
    """Code-rendered evidence for display and audit. Unknown ids are reported,
    never guessed."""
    out = []
    for pid in passage_ids:
        p = index.get(pid)
        if p is None:
            out.append({"passage_id": pid, "error": "unresolved passage id"})
            continue
        item = {"passage_id": pid, "kind": p.kind.value, "text": p.text, "start": p.start, "end": p.end}
        if p.section:
            item["section"] = p.section
        if p.source_id:
            item["source_id"] = p.source_id
        if p.table_header:
            item["table_header"] = p.table_header
        if p.lead_in_id and isinstance(index, CandidateIndex):
            lead = index.get(p.lead_in_id)
            if lead is not None and p.kind is not PassageKind.TABLE_ROW:
                item["lead_in"] = lead.text
        out.append(item)
    return out
