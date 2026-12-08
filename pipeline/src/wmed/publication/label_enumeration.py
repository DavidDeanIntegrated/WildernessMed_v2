"""Enumerated regulatory-label facts: does the packet represent the WHOLE list?
(2026-09-07)

A drug label enumerates some things — its CONTRAINDICATIONS above all — and a
packet claim that says "the label's contraindications are A, B, C, D" while the
stored label lists A–E is wrong in a way no other deterministic check can see:
every item it names IS in the label (grounding passes), the claim is cited,
the number check has nothing to count. The frostbite closure claim for the
heparin label carried four of five contraindications and the omission
(hypersensitivity to heparin or pork products) reached a paid verifier.

This audit is narrow by design. For each packet source that is a regulatory
label with stored text, and for each ENUMERATED section the registry knows
(today: contraindications), it parses the label's own bulleted list and asks
whether the packet claims citing that source that purport to represent the
list (they mention the section's subject) render every item. Matching is
lexical on the item's distinctive words; a weak match is UNCERTAIN, never a
failure. It does not attempt semantic completeness for a whole label.

    COMPLETE        every label item is rendered by some purporting claim
    PARTIAL         at least one item is clearly missing
    UNCERTAIN       nothing clearly missing, but a match is weak
    NOT_APPLICABLE  no claim citing this label purports to represent the list
                    (or the label has no such section)
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket
from wmed.publication.recommendation_coverage import _stem
from wmed.publication.semantics import _tokens

# ------------------------------------------------------------------ registry


class EnumeratedSection(BaseModel):
    """One label section the audit knows how to read."""

    field: str
    #: Heading line in the stored label text (the SPL adapter writes
    #: ``## CONTRAINDICATIONS`` style headings).
    heading: str
    #: A packet claim citing the label PURPORTS to represent the list when its
    #: text matches this.
    purport: str
    #: Label wording meaning the list is empty.
    none_marker: str = r"^\s*(?:\d+\s+)?[A-Z ]+\s+None\b"


SECTIONS: tuple[EnumeratedSection, ...] = (
    EnumeratedSection(
        field="contraindications",
        heading=r"^##\s+CONTRAINDICATIONS\s*$",
        purport=r"contraindicat",
    ),
)

#: Thresholds on the fraction of an item's distinctive tokens (full item, or
#: its head — the first few content words, where a bullet names its subject)
#: that a purporting claim carries.
REPRESENTED = 0.50
UNCERTAIN_FLOOR = 0.30
HEAD_TOKENS = 6

_BULLET_SPLIT = re.compile(r"\s*•\s*")
_CROSS_REF_RE = re.compile(r"\[see [^\]]*\]|\(\s*\d+(?:\.\d+)?\s*\)", re.IGNORECASE)
_TRAILING_ETC_RE = re.compile(r"\betc\.,?", re.IGNORECASE)
_NEG_RE = re.compile(r"\b(?:no|none|not|without|lists no|no formal)\b", re.IGNORECASE)
_LABEL_STOP = frozenset({
    "patients", "patient", "following", "conditions", "condition", "use", "used", "whom",
    "injection", "sodium", "label", "labels", "listed", "lists", "contraindicated",
    "contraindication", "contraindications", "e.g", "e.g.", "the", "and", "with",
})


class ItemStatus(str, Enum):
    REPRESENTED = "represented"
    UNCERTAIN = "uncertain"
    MISSING = "missing"


class EnumerationStatus(str, Enum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    UNCERTAIN = "uncertain"
    NOT_APPLICABLE = "not_applicable"


class LabelItem(BaseModel):
    text: str
    status: ItemStatus
    best_claim_id: str | None = None
    score: float = 0.0


class EnumerationFinding(BaseModel):
    source_id: str
    field: str
    status: EnumerationStatus
    label_says_none: bool = False
    items: list[LabelItem] = Field(default_factory=list)
    purporting_claim_ids: list[str] = Field(default_factory=list)
    detail: str = ""

    @property
    def missing(self) -> list[LabelItem]:
        return [i for i in self.items if i.status is ItemStatus.MISSING]

    def describe(self) -> str:
        head = f"[{self.status.value}] {self.source_id} / {self.field}"
        if self.items:
            head += f": {len(self.items)} label item(s), {len(self.missing)} missing"
        if self.detail:
            head += f" — {self.detail}"
        return head


class EnumerationReport(BaseModel):
    findings: list[EnumerationFinding] = Field(default_factory=list)

    @property
    def partial(self) -> list[EnumerationFinding]:
        return [f for f in self.findings if f.status is EnumerationStatus.PARTIAL]

    @property
    def counts(self) -> dict[str, int]:
        return {s.value: sum(1 for f in self.findings if f.status is s) for s in EnumerationStatus}

    @property
    def ok(self) -> bool:
        """No PARTIAL finding. UNCERTAIN and NOT_APPLICABLE never fail."""
        return not self.partial


# -------------------------------------------------------------------- label


def _is_label(source, metadata: Mapping | None) -> bool:
    if str(getattr(source, "type", "")).lower() == "regulatory_label":
        return True
    if getattr(source, "directness", None) is not None and str(source.directness.value if hasattr(source.directness, "value") else source.directness) == "regulatory_label":
        return True
    meta = metadata or {}
    return str(meta.get("source_type", "")).lower() == "regulatory_label"


def section_text(label_text: str, section: EnumeratedSection) -> str | None:
    """The body of the section under its heading, up to the next heading."""
    lines = label_text.splitlines()
    heading = re.compile(section.heading)
    for i, line in enumerate(lines):
        if heading.match(line.strip()):
            body: list[str] = []
            for nxt in lines[i + 1 :]:
                if nxt.startswith("## "):
                    break
                body.append(nxt)
            return "\n".join(body).strip()
    return None


def _clean_item(raw: str) -> str:
    text = _CROSS_REF_RE.sub("", raw)
    text = _TRAILING_ETC_RE.sub("", text)
    text = re.sub(r"\s+", " ", text).strip(" ,;.")
    return text


def enumerate_items(body: str, section: EnumeratedSection) -> tuple[list[str], bool]:
    """(items, label_says_none). Items are the label's bullets, cleaned and
    de-duplicated (an SPL repeats the list in its highlights)."""
    if re.match(section.none_marker, body):
        return [], True
    parts = _BULLET_SPLIT.split(body)
    items: list[str] = []
    seen: list[set[str]] = []
    for raw in parts[1:]:  # parts[0] is the introductory sentence
        text = _clean_item(raw)
        if not text:
            continue
        stems = _item_stems(text)
        if any(stems and stems <= s or (s and s <= stems) for s in seen):
            continue
        seen.append(stems)
        items.append(text)
    return items, False


def _item_stems(text: str) -> set[str]:
    core = re.sub(r"\([^)]*\)", " ", text)  # parentheticals elaborate, they do not name
    return {_stem(t) for t in _tokens(core) if t not in _LABEL_STOP}


def _head_stems(text: str) -> set[str]:
    core = re.sub(r"\([^)]*\)", " ", text)
    toks = [t for t in _tokens_ordered(core) if t not in _LABEL_STOP]
    return {_stem(t) for t in toks[:HEAD_TOKENS]}


def _tokens_ordered(text: str) -> list[str]:
    from wmed.publication.semantics import _STOPWORDS, _WORD_RE, _normalize

    return [w for w in _WORD_RE.findall(_normalize(text)) if w not in _STOPWORDS and len(w) > 2]


def _score(item: str, claim_stems: set[str]) -> float:
    full, head = _item_stems(item), _head_stems(item)
    f = len(full & claim_stems) / len(full) if full else 0.0
    h = len(head & claim_stems) / len(head) if head else 0.0
    return max(f, h)


# -------------------------------------------------------------------- audit


def audit_label_enumerations(
    packet: EvidencePacket,
    texts: Mapping[str, str | None],
    metadata: Mapping[str, Mapping] | None = None,
    sections: tuple[EnumeratedSection, ...] = SECTIONS,
) -> EnumerationReport:
    metadata = metadata or {}
    report = EnumerationReport()
    claims = [(c.id, c.claim, list(c.source_ids)) for c in packet.claims]
    claims += [(n.claim_id, n.statement, list(n.source_ids)) for n in packet.numeric_claims]
    for src in packet.sources:
        if not _is_label(src, metadata.get(src.source_id)):
            continue
        text = texts.get(src.source_id)
        if not text:
            continue
        for section in sections:
            purport = re.compile(section.purport, re.IGNORECASE)
            purporting = [(cid, ctext) for cid, ctext, sids in claims if src.source_id in sids and purport.search(ctext)]
            body = section_text(text, section)
            finding = EnumerationFinding(
                source_id=src.source_id, field=section.field, status=EnumerationStatus.NOT_APPLICABLE,
                purporting_claim_ids=[cid for cid, _ in purporting],
            )
            if body is None:
                finding.detail = "the stored label text has no such section"
                report.findings.append(finding)
                continue
            if not purporting:
                finding.detail = "no packet claim citing this label purports to represent the list"
                report.findings.append(finding)
                continue
            items, says_none = enumerate_items(body, section)
            finding.label_says_none = says_none
            if says_none:
                negated = any(_NEG_RE.search(ctext) for _, ctext in purporting)
                finding.status = EnumerationStatus.COMPLETE if negated else EnumerationStatus.UNCERTAIN
                finding.detail = (
                    "label lists none; the packet says so" if negated
                    else "label lists none but no purporting claim states that"
                )
                report.findings.append(finding)
                continue
            claim_stems = {cid: {_stem(t) for t in _tokens(ctext)} for cid, ctext in purporting}
            for item in items:
                best_cid, best = None, 0.0
                for cid, stems in claim_stems.items():
                    s = _score(item, stems)
                    if s > best:
                        best_cid, best = cid, s
                status = (
                    ItemStatus.REPRESENTED if best >= REPRESENTED
                    else ItemStatus.UNCERTAIN if best >= UNCERTAIN_FLOOR
                    else ItemStatus.MISSING
                )
                finding.items.append(LabelItem(text=item, status=status, best_claim_id=best_cid, score=round(best, 3)))
            if finding.missing:
                finding.status = EnumerationStatus.PARTIAL
                finding.detail = "missing: " + "; ".join(i.text[:80] for i in finding.missing)
            elif any(i.status is ItemStatus.UNCERTAIN for i in finding.items):
                finding.status = EnumerationStatus.UNCERTAIN
                finding.detail = "weak match: " + "; ".join(
                    i.text[:80] for i in finding.items if i.status is ItemStatus.UNCERTAIN
                )
            else:
                finding.status = EnumerationStatus.COMPLETE
            report.findings.append(finding)
    return report
