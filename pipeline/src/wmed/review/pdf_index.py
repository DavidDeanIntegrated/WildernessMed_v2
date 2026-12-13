"""Locate PDF page breaks in a new reading without changing any source passage."""
from __future__ import annotations

import logging
import re
from pathlib import Path

from wmed.evidence.store import EvidenceStore

log = logging.getLogger(__name__)


def page_lines(body: str, pages: list[str], first_line: int) -> list[tuple[int, int, int]]:
    """Match entire pages in order. Skip empty pages but preserve their numbering."""
    # Use the same line folding as evidence.extract.pypdf_text. No fuzzy matches.
    clean = lambda t: re.sub(r"\n\s*\n+", "\n\n", t).strip()
    if not pages or clean("\n".join(pages)) != body:
        return []
    offsets = []
    pos = 0
    line = first_line
    for number, page in enumerate(pages, 1):
        text = clean(page)
        if not text:
            continue
        while pos < len(body) and body[pos].isspace():
            line += body[pos] == "\n"
            pos += 1
        if not body.startswith(text, pos):
            return []
        last = line + text.count("\n")
        offsets.append((number, line, last))
        pos += len(text)
        line = last
    return offsets if pos == len(body) else []


def with_pdf_index(corpus: str, root: Path, texts: dict[str, str | None]) -> str:
    """Append a navigation aid OUTSIDE the quotable source blocks, for both readers."""
    store = EvidenceStore(root)
    entries = []
    for header in re.finditer(r'^<source id="([^"]+)" [^\n]*representation="full"[^\n]*>\n', corpus, re.M):
        sid = header[1]
        body = texts.get(sid)
        if not body or not store.exists(sid):
            continue
        path = store.load(sid).content_file
        if not path or not path.lower().endswith('.pdf'):
            continue
        delimiter = corpus.find('\n---\n', header.end())
        end = corpus.find('\n</source>', header.end())
        start = delimiter + len('\n---\n')
        if delimiter < 0 or start + len(body) > end or not corpus.startswith(body, start):
            continue
        try:
            from pypdf import PdfReader
            pages = [p.extract_text() or '' for p in PdfReader(store.dir_for(sid) / path).pages]
        except Exception as exc:
            # The original text may have come from a fallback PDF extractor.
            log.warning("Skipping page locators for %s (%s)", sid, type(exc).__name__)
            continue
        matches = page_lines(body, pages, 1 + corpus.count('\n', 0, start))
        if matches:
            entries.append(sid + '  ' + '  '.join(f'{n}={lo}-{hi}' for n, lo, hi in matches))
    if not entries:
        return corpus
    return corpus + '\n\n' + '\n'.join([
        'PDF page index for navigation only. Do not quote as evidence.',
        'PDF page=first-last line in corpus.txt, counting from 1. Blank pages are skipped.',
        'Printed numbers may appear at the END of the page in extracted text. Check both boundaries.',
        *entries, '',
    ])
