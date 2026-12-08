"""Recommendation SCOPE: what a graded recommendation actually covers
(2026-09-07).

THE FAILURE CLASS THIS CATCHES
    A guideline recommends an INTERVENTION and, in the same passage, describes
    the parameters it has been given with — a temperature, a frequency, a
    duration, a dose. Nothing in the packet schema distinguishes "WMS
    recommends hydrotherapy" from "WMS recommends 37-39 C daily or twice
    daily", so an extractor that reads one sentence and the grade line under
    it will attach `recommendation: current` to the numbers. Downstream every
    deterministic gate then passes: the prose is faithful to the packet, and
    the packet is what the gates check.

    The frostbite chapter published exactly that error through eight verifier
    reads. WMS says of hydrotherapy: "Daily or twice-daily hydrotherapy at 37
    C to 39 C ... HAS BEEN RECOMMENDED in the post-thaw period. ... DATA ARE
    INSUFFICIENT TO RECOMMEND SPECIFIC TEMPERATURE, TIMING, OR DURATION of
    therapy. Recommendation: Strong recommendation, low-quality evidence."
    The grade attaches to hydrotherapy; the guideline expressly declines to
    endorse the parameters. Packet claim n34 attached it to the parameters.

WHAT THIS IS NOT
    Not a semantic recommendation engine. It reads ONE thing: an explicit,
    self-declared SCOPE DISCLAIMER in the source's own words — "data are
    insufficient to recommend a specific temperature / timing / duration /
    dose" and its close variants — and refuses a CURRENT recommendation
    status on a numeric claim that asserts one of the very dimensions the
    disclaimer names, when the claim's own quantity sits in the same passage.
    A source with no such sentence produces no finding, ever. The check
    cannot infer that a parameter is unendorsed; it can only hear the source
    say so.

TEXT DAMAGE IS THE DESIGN CONSTRAINT
    The stored WMS text is PDF-extracted, and the disclaimer survives as
    "insuf{ligature}cient to recommend speci{ligature}ct e m p e r - ature".
    `SourceIndex` already folds ligatures and soft hyphenation; per-letter
    spacing defeats any word-boundary pattern that survives that. So matching
    runs on a DENSE view — the normalized text with every space removed — and
    the patterns are written without spaces. A check that matched only clean
    typography would be a permanent no-op on the one case it exists for.
"""

from __future__ import annotations

import re
from collections.abc import Mapping

from pydantic import BaseModel, Field

from wmed.evidence.excerpts import ExcerptArtifact
from wmed.models.evidence import EvidencePacket, NumericClaimType, RecommendationStatus

#: How many sentences of context beyond the claim's mapped excerpt are read.
#: A disclaimer usually follows the described regimen by a sentence or two, and
#: the mapper sizes excerpts to support the claim, not to carry its caveats.
#: Sentences, never characters: a character margin of the same size would reach
#: into the next section, where the same digits can be genuinely recommended.
CONTEXT_SENTENCES = 2

#: "data are insufficient to recommend specific temperature, timing, or
#: duration", written densely. Deliberately narrow: the source must say it
#: cannot recommend SPECIFIC parameters.
_DISCLAIMER_RE = re.compile(
    r"(?:data|evidence|thereare(?:insufficient|inadequate)data)"
    r"(?:are|is|remain|remains)?"
    r"(?:insufficient|inadequate|lacking|toolimited)"
    r"to(?:recommend|support|establish|determine)"
    r"(?:a|the|any)?specific([a-z,]{0,90})"
)
#: The dimensions a disclaimer can name, and the claim features that assert
#: them. Only these are checked; anything else the disclaimer names is ignored.
DIMENSION_WORDS: dict[str, tuple[str, ...]] = {
    "temperature": ("temperature", "temperatures"),
    "timing": ("timing", "schedule", "interval", "frequency"),
    "duration": ("duration", "length"),
    "dose": ("dose", "dosing", "dosage"),
}
#: Which dimension a numeric claim's TYPE asserts.
_TYPE_DIMENSION: dict[NumericClaimType, str] = {
    NumericClaimType.TEMPERATURE: "temperature",
    NumericClaimType.DURATION: "duration",
    NumericClaimType.TIMING_CRITERION: "timing",
    NumericClaimType.MEDICATION_DOSE: "dose",
    NumericClaimType.MEDICATION_CONCENTRATION: "dose",
}


def dense(text: str) -> str:
    """A source's normalized text with every space and hyphen removed,
    lowercased.

    Built on `SourceIndex`'s normalization (ligatures, soft hyphenation) so
    this module owns only the collapse — the part that survives per-letter
    extraction damage. Hyphens go too: the WMS disclaimer survives extraction
    as "speci{fi}ct e m p e r - ature", where the hyphen is a line-break
    artifact `SourceIndex` could not rejoin because the newline was already a
    space. Every pattern in this module is therefore written without spaces or
    hyphens.
    """
    from wmed.evidence.excerpts import SourceIndex

    return re.sub(r"[\s\-]+", "", SourceIndex("(scope)", text).norm_low)


def disclaimers(dense_text: str) -> list[tuple[str, set[str]]]:
    """(matched text, dimensions) for every explicit scope disclaimer."""
    out: list[tuple[str, set[str]]] = []
    for m in _DISCLAIMER_RE.finditer(dense_text):
        tail = m.group(1)
        dims = {dim for dim, words in DIMENSION_WORDS.items() if any(w in tail for w in words)}
        if dims:
            out.append((m.group(0), dims))
    return out


def claim_dimensions(claim) -> set[str]:
    """Which parameter dimensions a numeric claim asserts."""
    dims: set[str] = set()
    t = _TYPE_DIMENSION.get(claim.type)
    if t:
        dims.add(t)
    if claim.frequency:
        dims.add("timing")
    return dims


class ScopeFinding(BaseModel):
    claim_id: str
    source_id: str
    dimensions: list[str]
    disclaimer: str
    excerpt_ids: list[str] = Field(default_factory=list)

    def describe(self) -> str:
        return (
            f"{self.claim_id}: recommendation=current asserts {'/'.join(self.dimensions)}, but the very "
            f"passage of {self.source_id} this claim is mapped to declines to recommend it — "
            f"\"{self.disclaimer}\". The grade in that passage covers the intervention, not these "
            "parameters: describe them without a recommendation status, or cite a source that "
            "recommends them."
        )


class ScopeReport(BaseModel):
    checked: int = 0
    sources_with_disclaimers: list[str] = Field(default_factory=list)
    findings: list[ScopeFinding] = Field(default_factory=list)

    @property
    def blocking(self) -> list[str]:
        return [f.describe() for f in self.findings]

    @property
    def ok(self) -> bool:
        return not self.findings


def audit_recommendation_scope(
    packet: EvidencePacket,
    texts: Mapping[str, str | None],
    artifact: ExcerptArtifact | None = None,
) -> ScopeReport:
    """Refuse a CURRENT recommendation status on parameters the source's OWN
    passage explicitly declines to recommend. Offline; no model.

    Localization is the whole safety of this check. The disclaimer must sit in
    the excerpt the deterministic mapper already chose for THIS claim and THIS
    source — not merely somewhere in the document. The WMS frostbite guideline
    recommends a 37-39 C rewarming bath in one section and declines to
    recommend a 37-39 C hydrotherapy temperature in another; the digits are
    identical and only the mapped passage tells them apart.
    """
    from wmed.evidence.excerpts import map_packet

    report = ScopeReport()
    candidates = [
        c for c in packet.numeric_claims
        if c.recommendation is RecommendationStatus.CURRENT and claim_dimensions(c)
    ]
    report.checked = len(candidates)
    if not candidates:
        return report
    if artifact is None:
        artifact = map_packet(packet, texts, packet_file="(in-memory)", packet_sha256="0" * 64)
    excerpts = {e.excerpt_id: e for e in artifact.excerpts}
    mapped: dict[tuple[str, str], list[str]] = {}
    for m in artifact.mappings:
        mapped.setdefault((m.claim_id, m.source_id), []).extend(m.excerpt_ids)
    windows: dict[str, list[tuple[int, int]]] = {}

    def passage(sid: str, ids: list[str]) -> str:
        """The claim's mapped excerpt(s) plus CONTEXT_SENTENCES of context.

        The mapper sizes an excerpt to support the claim, so a disclaimer one
        or two sentences later can fall outside it — that is how the real WMS
        passage and a differently laid out one diverge. The context is counted
        in SENTENCES, not characters, so it never reaches into a neighbouring
        section the way a fixed character margin would.
        """
        from wmed.evidence.excerpts import SourceIndex

        if sid not in windows:
            windows[sid] = SourceIndex(sid, texts.get(sid) or "").spans
        spans = windows[sid]
        if not spans:
            return " ".join(excerpts[i].text for i in ids)
        lo = max(0, min(excerpts[i].sentence_start for i in ids) - CONTEXT_SENTENCES)
        hi = min(len(spans) - 1, max(excerpts[i].sentence_end for i in ids) + CONTEXT_SENTENCES)
        index = SourceIndex(sid, texts.get(sid) or "")
        return index.norm[spans[lo][0] : spans[hi][1]]

    for claim in candidates:
        dims = claim_dimensions(claim)
        for sid in claim.recommendation_source_ids:
            ids = [i for i in mapped.get((claim.claim_id, sid), []) if i in excerpts]
            if not ids:
                continue
            found = disclaimers(dense(passage(sid, ids)))
            if found and sid not in report.sources_with_disclaimers:
                report.sources_with_disclaimers.append(sid)
            for text, ddims in found:
                shared = sorted(dims & ddims)
                if shared:
                    report.findings.append(
                        ScopeFinding(
                            claim_id=claim.claim_id, source_id=sid, dimensions=shared,
                            disclaimer=text, excerpt_ids=ids,
                        )
                    )
                    break
    return report
