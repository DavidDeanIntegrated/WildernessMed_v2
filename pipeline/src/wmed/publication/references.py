"""Reader reference integrity, in BOTH directions.

INVARIANT
    Every citation in the prose resolves to a listed reference, and every
    listed reference is cited by the prose. Neither direction may be waived by
    a model's opinion that the references looked fine.

Only one direction was ever enforced. `apply_deterministic_overrides` computes
citations MINUS packet sources and forces `references_verified` false when a
citation resolves to nothing — a real check, and the reason a chapter can never
cite a source the packet does not hold. Nothing computed the other direction, so
a bibliography could list an entry the article never cites and every gate would
pass: acceptance consults `references_verified`, and a passing verifier sets it
true, after which the criterion is skipped entirely.

Proven on a generic topic with no medical vocabulary in it: body cites `src-a`
and `src-b`, bibliography lists `src-a`, `src-b`, `src-c`, verifier reports
`references_verified: true`, and `wmed accept` returned ACCEPTED without ever
mentioning `src-c`. The live pit-viper candidate carried two such entries.

WHY IT MATTERS TO A READER
    A reference list is a promise that each entry supports something in the
    chapter. An entry nothing cites is either a citation the writer dropped —
    in which case a claim silently lost its support — or a source that was
    never used, which misrepresents what the chapter rests on. The gate cannot
    tell which, so it refuses and names the entries.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from wmed.writing.writer import draft_citations

#: Where the bibliography starts. The writer emits `## References`; the heading
#: level is not load-bearing and neither is case.
_REFERENCES_HEADING_RE = re.compile(r"^\s*#{1,6}\s*References\s*$", re.IGNORECASE | re.MULTILINE)

#: A reference ENTRY, in every shape the writer has emitted. The site's own
#: renderer recognises exactly these two — `` `source-id` `` (inline code) and
#: `**source-id**` (bold) — and it learned the hard way that recognising one
#: shape silently produced citation superscripts pointing at anchors that were
#: never generated. The trailing period sits inside the bold in some drafts and
#: outside it in others, so it is optional here.
#:
#: The identifier pattern is deliberately the SAME character class the citation
#: parser uses, so an id cannot be "listed" in a form that could never be cited.
_ENTRY_RE = re.compile(
    r"^\s*[-*]\s*(?:`\s*([a-z0-9][a-z0-9-]*)\s*\.?\s*`|\*\*\s*([a-z0-9][a-z0-9-]*)\s*\.?\s*\*\*)"
)


class ReferenceIntegrity(BaseModel):
    """What the prose cites, what the bibliography lists, and the gaps.

    `unresolved` and `unused` are the two directions; `duplicates` is a
    separate property of the list itself and is deliberately not folded into
    either, because set arithmetic would hide a repeated entry entirely.
    """

    cited: list[str] = Field(default_factory=list)
    listed: list[str] = Field(default_factory=list)
    #: Cited in the prose, absent from the bibliography.
    unresolved: list[str] = Field(default_factory=list)
    #: Listed in the bibliography, never cited in the prose.
    unused: list[str] = Field(default_factory=list)
    #: Listed more than once.
    duplicates: list[str] = Field(default_factory=list)
    #: A References heading exists. Its ABSENCE is already refused upstream:
    #: `REQUIRED_SECTIONS` lists References, `validate_draft` requires every
    #: one, and its result is `ReportMeta.schema_valid`, which the publication
    #: gate blocks on. So this module never has to invent that rule.
    heading_present: bool = True
    #: A heading with reader citations under it but NOT ONE parseable entry.
    #: This is its own failure and not "nothing to compare against": every
    #: citation in the chapter then points at a bibliography entry that does
    #: not exist. Packet resolution does not cover it — that a source is in the
    #: evidence packet says nothing about whether a READER can look it up — and
    #: the site's renderer turns the result into superscripts linking to
    #: anchors that were never generated, which is invisible until someone
    #: clicks one.
    empty_bibliography: bool = False

    @property
    def ok(self) -> bool:
        return not (
            self.unresolved or self.unused or self.duplicates or self.empty_bibliography
        )


def bibliography_ids(markdown: str) -> tuple[list[str], bool]:
    """Reference ids in order of appearance, and whether a bibliography exists.

    Reads only the lines below the References heading, so a bulleted list
    elsewhere in the chapter is never mistaken for a reference entry. Lines
    that are not entries — headings, explanatory notes, prose — are skipped
    rather than guessed at: an entry is recognised by its identifier, and
    anything without one is not a reader reference.
    """
    m = _REFERENCES_HEADING_RE.search(markdown)
    if m is None:
        return [], False
    out: list[str] = []
    for line in markdown[m.end():].splitlines():
        if _REFERENCES_HEADING_RE.match(line):
            break
        hit = _ENTRY_RE.match(line)
        if hit:
            out.append(hit.group(1) or hit.group(2))
    return out, True


def check_reference_integrity(markdown: str) -> ReferenceIntegrity:
    """Both directions, deterministically, from the chapter alone."""
    body = markdown
    m = _REFERENCES_HEADING_RE.search(markdown)
    if m is not None:
        body = markdown[: m.start()]
    cited = list(dict.fromkeys(draft_citations(body)))
    listed, heading = bibliography_ids(markdown)
    seen: set[str] = set()
    duplicates = sorted({sid for sid in listed if sid in seen or seen.add(sid)})
    listed_set = set(listed)
    empty = bool(heading and cited and not listed)
    return ReferenceIntegrity(
        cited=cited,
        listed=list(dict.fromkeys(listed)),
        # Reported per-citation only when there IS a bibliography to be missing
        # from. When there is none at all, `empty_bibliography` says so once
        # instead of naming every citation in the chapter.
        unresolved=sorted(set(cited) - listed_set) if listed else [],
        unused=sorted(listed_set - set(cited)),
        duplicates=duplicates,
        heading_present=heading,
        empty_bibliography=empty,
    )


def integrity_reasons(markdown: str) -> list[str]:
    """Gate-facing reasons, naming the identifiers.

    "references = false" tells an operator nothing they can act on; the whole
    point of a deterministic check is that it can say which entry.
    """
    r = check_reference_integrity(markdown)
    reasons: list[str] = []
    if r.empty_bibliography:
        reasons.append(
            "EMPTY_OR_UNPARSEABLE_READER_BIBLIOGRAPHY: the References section carries no "
            "parseable entry, so these citations resolve to nothing a reader can look up: "
            + ", ".join(r.cited)
        )
    if r.unused:
        reasons.append("UNUSED_READER_REFERENCES: " + ", ".join(r.unused))
    if r.unresolved:
        reasons.append("UNRESOLVED_READER_CITATIONS: " + ", ".join(r.unresolved))
    if r.duplicates:
        reasons.append("DUPLICATE_READER_REFERENCES: " + ", ".join(r.duplicates))
    return reasons
