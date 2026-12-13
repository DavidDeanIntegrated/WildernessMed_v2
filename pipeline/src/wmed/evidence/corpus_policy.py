"""Relevance-aware corpus construction for packet-consuming stages (Phase 4).

The defect this fixes (measured 2026-09-06, wmed audit-atomicity): the
draft / verify / revise corpus was built from ALL topic-tagged sources under
fixed caps, priority-ordered by declared authority then alphabetically, so
sources the validated packet cites were dropped by the total budget while
uncited full texts stayed, and a long guideline was cut at its first 100k
characters regardless of where its cited passages lay. Sol was denied
evidence its own packet relies on. That is a provenance defect, not a token
question.

Policy (deterministic, offline):

    TIER 1  core authorities: the current guideline(s) of each lineage
            (wmed.evidence.atomicity) and designated required sources.
            Full text; never dropped by ordering; a source too large for the
            configured tier-1 limit is represented by its prefix plus every
            required passage and the condition is reported loudly.
    TIER 2  packet-cited evidence (claim, numeric, mechanistic and
            recommendation source ids). Guaranteed minimum: metadata, lead
            text, and every Phase 2 mapped passage (grade A/B/C) verbatim.
            Upgraded to full text (or prefix + passages beyond the cap) in
            citation-count order while the budget allows.
    TIER 3  uncited / background sources: lead text only, added last, first
            omitted. They can never displace a tier-1/2 requirement.

Invariants (``check_invariants``): every required passage is a verbatim
substring of the rendered corpus; every tier-1 source is full or explicitly
diagnosed; no tier-3 text is present while a requirement is missing; and a
requirement that cannot fit the total budget is a FAILURE with a diagnostic,
never a silent omission.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from enum import Enum

from pydantic import BaseModel, Field

from wmed.evidence.excerpts import CHARS_PER_TOKEN_ESTIMATE, ExcerptArtifact, MatchGrade
from wmed.models.evidence import EvidencePacket

POLICY_VERSION = "corpus-policy-v3"


class Tier(str, Enum):
    TIER1 = "tier1"
    TIER2 = "tier2"
    TIER3 = "tier3"


class Representation(str, Enum):
    FULL = "full"                  # complete extracted text
    PARTIAL = "partial"            # prefix up to the cap + every required passage beyond it
    EXCERPT_ONLY = "excerpt_only"  # metadata + lead + required passages
    LEAD = "lead"                  # metadata + lead text (tier 3)
    OMITTED = "omitted"


class CorpusPolicyConfig(BaseModel):
    per_source_cap: int = 100_000
    total_cap: int = 400_000
    #: Hard technical limit for ONE tier-1 source. Beyond it the source is
    #: represented as prefix + required passages and diagnosed.
    tier1_cap: int = 250_000
    #: Lead text kept for excerpt-only and tier-3 representations (an
    #: abstract-length opening; cut at a sentence boundary when possible).
    lead_chars: int = 2_000
    tier3_lead_chars: int = 3_000
    #: Required passages closer than this are merged into one span.
    merge_gap: int = 300
    #: Lowest excerpt grade that makes a passage required.
    min_grade: str = "C"


class RequiredPassage(BaseModel):
    source_id: str
    start_char: int
    end_char: int
    text: str
    claim_ids: list[str] = Field(default_factory=list)
    excerpt_ids: list[str] = Field(default_factory=list)
    recommendation: bool = False


class PlannedSource(BaseModel):
    source_id: str
    tier: Tier
    representation: Representation
    chars: int = 0
    full_chars: int = 0
    cited_by: int = 0
    required_passages: int = 0
    passages_beyond_cap: int = 0
    truncated: bool = False
    note: str = ""


class CorpusDiagnostics(BaseModel):
    policy_version: str = POLICY_VERSION
    total_budget: int
    per_source_cap: int
    used_chars: int = 0
    used_tokens_est: int = 0
    tier1_chars: int = 0
    tier2_full_chars: int = 0
    tier2_excerpt_chars: int = 0
    tier3_chars: int = 0
    sources_full: int = 0
    sources_partial: int = 0
    sources_excerpt_only: int = 0
    sources_lead_only: int = 0
    uncited_sources_omitted: int = 0
    packet_cited_sources_omitted: int = 0
    required_passages: int = 0
    required_excerpts_missing: list[str] = Field(default_factory=list)
    per_source_truncations: list[str] = Field(default_factory=list)
    total_corpus_truncation: bool = False
    tier1_oversize: list[str] = Field(default_factory=list)
    #: Conditions no corpus builder can repair (a tier-1 source with no
    #: stored text). Reported loudly; they do not stop the stage because
    #: the legacy builder skipped the same sources silently.
    warnings: list[str] = Field(default_factory=list)
    failures: list[str] = Field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.failures


class RelevantCorpus(BaseModel):
    text: str
    plan: list[PlannedSource]
    required: list[RequiredPassage]
    diagnostics: CorpusDiagnostics


# ----------------------------------------------------------- requirements


def _grade_ok(grade: MatchGrade, min_grade: str) -> bool:
    return "ABCD".index(grade.value) <= "ABCD".index(min_grade)


def required_passages(
    artifact: ExcerptArtifact, texts: Mapping[str, str | None], merge_gap: int = 300, min_grade: str = "C"
) -> dict[str, list[RequiredPassage]]:
    """Every mapped passage (grade ≥ ``min_grade``) per source, merged when
    spans overlap or lie within ``merge_gap`` chars, cut verbatim from the
    source text so each original excerpt is a substring of its span."""
    excerpts = {e.excerpt_id: e for e in artifact.excerpts}
    raw: dict[str, list[tuple[int, int, str, str, bool]]] = {}
    for m in artifact.mappings:
        if not _grade_ok(m.grade, min_grade):
            continue
        for eid in m.excerpt_ids:
            e = excerpts.get(eid)
            if e is None:
                continue
            raw.setdefault(e.source_id, []).append((e.start_char, e.end_char, m.claim_id, eid, m.recommendation_source))
    out: dict[str, list[RequiredPassage]] = {}
    for sid, spans in raw.items():
        text = texts.get(sid)
        if not text:
            continue
        spans.sort()
        merged: list[RequiredPassage] = []
        for s, e, cid, eid, rec in spans:
            if merged and s <= merged[-1].end_char + merge_gap:
                last = merged[-1]
                last.end_char = max(last.end_char, e)
                last.text = text[last.start_char : last.end_char]
                if cid not in last.claim_ids:
                    last.claim_ids.append(cid)
                if eid not in last.excerpt_ids:
                    last.excerpt_ids.append(eid)
                last.recommendation |= rec
            else:
                merged.append(RequiredPassage(source_id=sid, start_char=s, end_char=e, text=text[s:e],
                                              claim_ids=[cid], excerpt_ids=[eid], recommendation=rec))
        out[sid] = merged
    return out


def cited_source_ids(packet: EvidencePacket) -> dict[str, int]:
    """Source id → number of claims citing it (any kind, recommendation ids included)."""
    counts: dict[str, int] = {}
    for c in packet.claims:
        for s in {*c.source_ids, *c.recommendation_source_ids}:
            counts[s] = counts.get(s, 0) + 1
    for n in packet.numeric_claims:
        for s in {*n.source_ids, *n.recommendation_source_ids}:
            counts[s] = counts.get(s, 0) + 1
    for m in packet.mechanistic_claims:
        for s in set(m.source_ids):
            counts[s] = counts.get(s, 0) + 1
    return counts


def core_authority_ids(packet: EvidencePacket, metadata: Mapping[str, Mapping], curriculum) -> list[str]:
    """Topic-declared/registry authority, never packet evidence tier alone.

    Resolve stored fulltext variants and DOI aliases against human-authored
    registry metadata. Topic retrieval tags alone are not subject authority.
    Explicit supersession wins over expected-source designation.
    """
    from wmed.evidence.atomicity import NON_CURRENT_ROLES, guideline_lineages

    if curriculum is None or packet.topic_id not in curriculum.topics:
        return []
    topic = curriculum.topics[packet.topic_id]
    roles = guideline_lineages(packet, metadata)
    selected = []
    for sid, meta in metadata.items():
        matches = [r for r in curriculum.sources.values()
                   if sid == r.id or sid == r.id + "-fulltext"
                   or (r.identifiers.doi and str(meta.get("doi") or "").lower() == r.identifiers.doi.lower())]
        if any(not r.is_current for r in matches):
            continue
        if sid in roles and roles[sid].role in NON_CURRENT_ROLES:
            continue
        expected = any(sid == e or sid == e + "-fulltext" for e in topic.expected_sources)
        declared = any(r.is_current and packet.topic_id in r.topics
                       and (r.id in topic.expected_sources or r.authority_tier == 1) for r in matches)
        explicit = packet.topic_id in (meta.get("core_authority_for") or [])
        if expected or declared or explicit:
            selected.append(sid)
    return sorted(selected)


def assign_tiers(
    packet: EvidencePacket,
    current_guideline_ids: Iterable[str],
    designated_ids: Iterable[str],
    topic_source_ids: Iterable[str],
) -> dict[str, Tier]:
    cited = cited_source_ids(packet)
    tiers: dict[str, Tier] = {}
    packet_ids = {s.source_id for s in packet.sources}
    for sid in set(topic_source_ids) | packet_ids:
        tiers[sid] = Tier.TIER3
    for sid in cited:
        tiers[sid] = Tier.TIER2
    for sid in set(current_guideline_ids) | set(designated_ids):
        if sid in packet_ids or sid in tiers:
            tiers[sid] = Tier.TIER1
    return tiers


# --------------------------------------------------------------- rendering


def _lead(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text.rfind(". ", 0, limit)
    if cut < limit // 2:
        cut = text.rfind("\n", 0, limit)
    if cut < limit // 2:
        cut = limit
    return text[: cut + 1].rstrip()


def _header(sid: str, title: str, tier: Tier, rep: Representation, note: str = "") -> str:
    extra = f" note=\"{note}\"" if note else ""
    return f"<source id=\"{sid}\" tier=\"{tier.value[-1]}\" representation=\"{rep.value}\"{extra}>\nTitle: {title}\n---\n"


def render_source(
    sid: str, title: str, tier: Tier, rep: Representation, text: str, passages: Sequence[RequiredPassage],
    cfg: CorpusPolicyConfig, prefix_chars: int | None = None, derived: str = "",
) -> str:
    """One source block. Required passages are copied verbatim; omitted
    stretches are marked with their character ranges so the reader knows
    material was cut and where. Never paraphrases.

    ``derived`` is the table header-unit index (item 2). It is appended only
    to a FULL representation — a pairing that points into rows the budget cut
    away would be worse than no pairing — and always inside its own labelled
    block, never spliced into the source's own words. Its bytes are part of
    the block, so the planner's size arithmetic charges them to the budget."""
    if rep is Representation.FULL:
        tail = ("\n" + derived) if derived else ""
        return _header(sid, title, tier, rep) + text + tail + "\n</source>"
    parts: list[str] = []
    if rep is Representation.PARTIAL:
        cap = prefix_chars if prefix_chars is not None else cfg.per_source_cap
        parts.append(text[:cap])
        pos = cap
        for p in passages:
            if p.end_char <= cap:
                continue  # already inside the prefix
            s = max(p.start_char, pos)
            if s > pos:
                parts.append(f"\n[... {s - pos} chars omitted ({pos}-{s}) ...]\n")
            parts.append(f"[required passage chars {p.start_char}-{p.end_char}]\n" + text[p.start_char : p.end_char])
            pos = p.end_char
        if pos < len(text):
            parts.append(f"\n[... {len(text) - pos} chars omitted ({pos}-{len(text)}) ...]")
        note = "prefix plus required passages"
    elif rep is Representation.EXCERPT_ONLY:
        lead = _lead(text, cfg.lead_chars)
        parts.append("[lead text]\n" + lead)
        pos = len(lead)
        for p in passages:
            if p.end_char <= pos:
                continue
            s = max(p.start_char, pos)
            if s > pos:
                parts.append(f"\n[... {s - pos} chars omitted ({pos}-{s}) ...]\n")
            parts.append(f"[required passage chars {p.start_char}-{p.end_char}]\n" + text[p.start_char : p.end_char])
            pos = p.end_char
        if pos < len(text):
            parts.append(f"\n[... {len(text) - pos} chars omitted ({pos}-{len(text)}) ...]")
        note = "packet-cited; lead text and cited passages only"
    else:  # LEAD
        lead = _lead(text, cfg.tier3_lead_chars)
        parts.append("[lead text]\n" + lead)
        if len(lead) < len(text):
            parts.append(f"\n[... {len(text) - len(lead)} chars omitted ({len(lead)}-{len(text)}) ...]")
        note = "uncited background; lead text only"
    return _header(sid, title, tier, rep, note) + "".join(parts) + "\n</source>"


# ------------------------------------------------------------------ plan


def plan_corpus(
    packet: EvidencePacket,
    artifact: ExcerptArtifact,
    texts: Mapping[str, str | None],
    titles: Mapping[str, str],
    tiers: Mapping[str, Tier],
    cfg: CorpusPolicyConfig | None = None,
    tier3_order: Sequence[str] | None = None,
    derived: Mapping[str, str] | None = None,
    pinned: Sequence[Mapping] | None = None,
    *, complete_packet: bool = False,
) -> RelevantCorpus:
    """Deterministic plan + rendering. Pure: same inputs, same bytes.

    ``pinned`` are reviewed passages an investigation found necessary for a
    claim's support to be visible (``source_id``, ``start``, ``end``,
    ``text``). Each is re-cut from the current source text and must still be
    the same bytes; they join the required passages of their (tier 1/2)
    source, and a pin that no longer matches, or whose source is not in the
    corpus plan, is a FAILURE, never a silent drop."""
    cfg = cfg or CorpusPolicyConfig()
    derived = derived or {}
    packet_ids = {s.source_id for s in packet.sources}
    if complete_packet:
        # File-based review can search the entire extraction. Retrieval priority
        # is separate from the clinical evidence grades recorded in the packet.
        tiers = dict(tiers)
        for sid in packet_ids:
            if tiers.get(sid) is not Tier.TIER1:
                tiers[sid] = Tier.TIER2
        limit = max((len(texts.get(s) or "") for s, t in tiers.items() if t is not Tier.TIER3), default=0)
        cfg = cfg.model_copy(update={"per_source_cap": max(limit, cfg.per_source_cap),
                                     "tier1_cap": max(limit, cfg.tier1_cap)})
    req = required_passages(artifact, texts, cfg.merge_gap, cfg.min_grade)
    pin_failures: list[str] = []
    for pin in pinned or ():
        sid, start, end = pin["source_id"], int(pin["start"]), int(pin["end"])
        text = texts.get(sid) or ""
        if text[start:end] != pin.get("text"):
            pin_failures.append(f"pinned passage {sid}:{start}-{end} no longer matches the stored source text")
            continue
        if tiers.get(sid) not in (Tier.TIER1, Tier.TIER2):
            pin_failures.append(f"pinned passage {sid}:{start}-{end} is in a source outside tiers 1-2; it cannot be guaranteed")
            continue
        rows = req.setdefault(sid, [])
        rows.append(RequiredPassage(source_id=sid, start_char=start, end_char=end, text=text[start:end],
                                    claim_ids=list(pin.get("claim_ids") or ["pinned"]), excerpt_ids=[str(pin.get("passage_id", "pin"))]))
        rows.sort(key=lambda r: r.start_char)
        merged: list[RequiredPassage] = []
        for r in rows:
            if merged and r.start_char <= merged[-1].end_char + cfg.merge_gap:
                last = merged[-1]
                last.end_char = max(last.end_char, r.end_char)
                last.text = text[last.start_char:last.end_char]
                last.claim_ids = list(dict.fromkeys([*last.claim_ids, *r.claim_ids]))
                last.excerpt_ids = list(dict.fromkeys([*last.excerpt_ids, *r.excerpt_ids]))
            else:
                merged.append(r)
        req[sid] = merged
    cited = cited_source_ids(packet)
    diag = CorpusDiagnostics(total_budget=cfg.total_cap, per_source_cap=cfg.per_source_cap)
    diag.required_passages = sum(len(v) for v in req.values())
    diag.failures.extend(pin_failures)
    plan: dict[str, PlannedSource] = {}
    blocks: dict[str, str] = {}

    def size_of(sid: str, rep: Representation, prefix: int | None = None) -> int:
        return len(render_source(sid, titles.get(sid, ""), tiers[sid], rep, texts[sid] or "", req.get(sid, []), cfg, prefix, derived.get(sid, "")))

    have_text = {sid for sid, t in texts.items() if t}
    t1 = sorted((s for s, t in tiers.items() if t is Tier.TIER1 and s in have_text), key=lambda s: (-cited.get(s, 0), s))
    t2 = sorted((s for s, t in tiers.items() if t is Tier.TIER2 and s in have_text), key=lambda s: (-cited.get(s, 0), s))
    t3 = [s for s in (tier3_order or sorted(s for s, t in tiers.items() if t is Tier.TIER3)) if s in have_text and tiers.get(s) is Tier.TIER3]
    for sid, t in tiers.items():
        if sid not in have_text and (t is not Tier.TIER3 or sid in {s.source_id for s in packet.sources}):
            plan[sid] = PlannedSource(source_id=sid, tier=t, representation=Representation.OMITTED, cited_by=cited.get(sid, 0),
                                      note="no extractable text")
            if t is Tier.TIER1:
                diag.warnings.append(f"tier-1 source {sid} has no extractable text in the store; nothing to include")
            if sid in req:
                diag.required_excerpts_missing.extend(f"{sid}:{p.start_char}-{p.end_char}" for p in req[sid])

    SEP = 2  # the "\n\n" between blocks counts against the budget
    used = 0
    # Tier-2 minimum (excerpt-only) is reserved for everyone before tier 1
    # is sized: a required passage outranks a guideline's uncited tail.
    minimum: dict[str, int] = {sid: size_of(sid, Representation.EXCERPT_ONLY) + SEP for sid in t2}
    if complete_packet:
        # Reserve whole blocks including titles, derived table indexes and separators.
        # The original total allowance is still available for background leads.
        minimum = {sid: size_of(sid, Representation.FULL) + SEP for sid in t2}
        budget = cfg.total_cap + sum(minimum.values()) + sum(size_of(s, Representation.FULL) + SEP for s in t1)
        cfg = cfg.model_copy(update={"total_cap": budget})
        diag.total_budget = budget
    reserve = sum(minimum.values())
    # Pass 1: tier-1 full where it fits; a tier-1 source larger than the
    # tier-1 limit, or one whose full text would push required tier-2
    # evidence out of the budget, becomes prefix + required passages, with
    # the prefix chosen deterministically to fill what is left. Loud.
    t1_prefix: dict[str, int | None] = {}
    for sid in t1:
        full = len(texts[sid] or "")
        t1_prefix[sid] = None if full <= cfg.tier1_cap else cfg.tier1_cap
        if t1_prefix[sid] is not None:
            diag.tier1_oversize.append(sid)
            diag.per_source_truncations.append(f"{sid}: tier-1 source {full} chars exceeds tier1_cap {cfg.tier1_cap}; prefix + required passages")

    def t1_size(sid: str) -> int:
        rep = Representation.FULL if t1_prefix[sid] is None else Representation.PARTIAL
        return size_of(sid, rep, t1_prefix[sid]) + SEP

    while t1 and sum(t1_size(s) for s in t1) + reserve > cfg.total_cap:
        # Shrink the still-shrinkable tier-1 source with the LOWEST citation
        # density (citing claims per character of full text), largest first
        # among equals: its uncited text buys the least evidence per
        # character. v2 took the largest regardless, so the guideline most
        # claims rest on lost its context first (measured 2026-09-16: a
        # 29-claim, 80k-char guideline cut to a 1,460-char prefix while a
        # 3-claim, 70k-char page stayed full). Density, not raw count, so a
        # short page cited twice is not cut to save a few thousand characters.
        cands = [s for s in t1 if (t1_prefix[s] or len(texts[s] or "")) > 1_000]
        if not cands:
            break
        big = min(cands, key=lambda s: (cited.get(s, 0) / max(1, len(texts[s] or "")), -t1_size(s), s))
        others = sum(t1_size(s) for s in t1 if s != big)
        allowed = cfg.total_cap - reserve - others
        bare = size_of(big, Representation.PARTIAL, 0) + SEP  # header + required passages only
        new_prefix = max(1_000, min(len(texts[big] or ""), allowed - bare))
        if t1_prefix[big] is not None and new_prefix >= t1_prefix[big]:
            new_prefix = max(1_000, t1_prefix[big] // 2)
        t1_prefix[big] = new_prefix
        diag.per_source_truncations.append(
            f"{big}: tier-1 full text ({len(texts[big] or ''):,} chars) would displace required tier-2 evidence; prefix cut to {new_prefix:,} chars plus every required passage"
        )
        if big not in diag.tier1_oversize:
            diag.tier1_oversize.append(big)
    for sid in t1:
        full = len(texts[sid] or "")
        prefix = t1_prefix[sid]
        rep = Representation.FULL if prefix is None else Representation.PARTIAL
        block = render_source(sid, titles.get(sid, ""), Tier.TIER1, rep, texts[sid] or "", req.get(sid, []), cfg, prefix, derived.get(sid, ""))
        blocks[sid] = block
        used += len(block) + SEP
        plan[sid] = PlannedSource(source_id=sid, tier=Tier.TIER1, representation=rep, chars=len(block), full_chars=full,
                                  cited_by=cited.get(sid, 0), required_passages=len(req.get(sid, [])),
                                  passages_beyond_cap=sum(1 for p in req.get(sid, []) if p.end_char > cfg.per_source_cap),
                                  truncated=rep is not Representation.FULL)
    if used + reserve > cfg.total_cap:
        diag.failures.append(
            f"tier-1 ({used:,} chars) plus the minimum tier-2 representation ({reserve:,} chars) exceed the total budget "
            f"{cfg.total_cap:,}: required evidence cannot fit"
        )
    # Pass 2b: upgrade tier-2 to full / partial in priority order.
    for sid in t2:
        full = len(texts[sid] or "")
        others = reserve - minimum[sid]
        rep, prefix = Representation.EXCERPT_ONLY, None
        if full <= cfg.per_source_cap and used + size_of(sid, Representation.FULL) + SEP + others <= cfg.total_cap:
            rep = Representation.FULL
        elif full > cfg.per_source_cap:
            partial = size_of(sid, Representation.PARTIAL) + SEP
            if used + partial + others <= cfg.total_cap:
                rep = Representation.PARTIAL
                diag.per_source_truncations.append(f"{sid}: {full} chars > per-source cap {cfg.per_source_cap}; prefix + required passages")
        block = render_source(sid, titles.get(sid, ""), Tier.TIER2, rep, texts[sid] or "", req.get(sid, []), cfg, prefix, derived.get(sid, ""))
        if used + len(block) + SEP > cfg.total_cap and rep is Representation.EXCERPT_ONLY:
            # Even the minimum does not fit: loud failure, and the passages are recorded missing.
            diag.failures.append(f"{sid}: minimum representation ({len(block):,} chars) does not fit the remaining budget")
            diag.required_excerpts_missing.extend(f"{sid}:{p.start_char}-{p.end_char}" for p in req.get(sid, []))
            plan[sid] = PlannedSource(source_id=sid, tier=Tier.TIER2, representation=Representation.OMITTED, full_chars=full,
                                      cited_by=cited.get(sid, 0), required_passages=len(req.get(sid, [])), note="budget exhausted")
            reserve -= minimum[sid]
            continue
        blocks[sid] = block
        used += len(block) + SEP
        reserve -= minimum[sid]
        plan[sid] = PlannedSource(source_id=sid, tier=Tier.TIER2, representation=rep, chars=len(block), full_chars=full,
                                  cited_by=cited.get(sid, 0), required_passages=len(req.get(sid, [])),
                                  passages_beyond_cap=sum(1 for p in req.get(sid, []) if p.end_char > cfg.per_source_cap),
                                  truncated=rep is not Representation.FULL)
    # Pass 3: tier-3 lead text with what is left; never when a requirement is missing.
    for sid in t3:
        if diag.required_excerpts_missing or diag.failures:
            plan[sid] = PlannedSource(source_id=sid, tier=Tier.TIER3, representation=Representation.OMITTED, cited_by=0,
                                      full_chars=len(texts[sid] or ""), note="withheld: a required passage is missing")
            continue
        block = render_source(sid, titles.get(sid, ""), Tier.TIER3, Representation.LEAD, texts[sid] or "", [], cfg)
        if used + len(block) + SEP > cfg.total_cap:
            plan[sid] = PlannedSource(source_id=sid, tier=Tier.TIER3, representation=Representation.OMITTED, cited_by=0,
                                      full_chars=len(texts[sid] or ""), note="budget exhausted")
            diag.total_corpus_truncation = True
            continue
        blocks[sid] = block
        used += len(block) + SEP
        plan[sid] = PlannedSource(source_id=sid, tier=Tier.TIER3, representation=Representation.LEAD, chars=len(block),
                                  full_chars=len(texts[sid] or ""), truncated=len(block) < len(texts[sid] or ""))

    if complete_packet:
        for sid in sorted(packet_ids):
            if not (texts.get(sid) or "").strip() or plan[sid].representation is not Representation.FULL:
                diag.failures.append(f"{sid}: missing complete local extraction for packet source")
    order = [*t1, *t2, *t3]
    text = "\n\n".join(blocks[s] for s in order if s in blocks)
    for p in plan.values():
        if p.representation is Representation.FULL:
            diag.sources_full += 1
        elif p.representation is Representation.PARTIAL:
            diag.sources_partial += 1
        elif p.representation is Representation.EXCERPT_ONLY:
            diag.sources_excerpt_only += 1
        elif p.representation is Representation.LEAD:
            diag.sources_lead_only += 1
        elif p.tier is Tier.TIER3:
            diag.uncited_sources_omitted += 1
        else:
            diag.packet_cited_sources_omitted += 1
        if p.tier is Tier.TIER1:
            diag.tier1_chars += p.chars
        elif p.tier is Tier.TIER2:
            if p.representation is Representation.EXCERPT_ONLY:
                diag.tier2_excerpt_chars += p.chars
            else:
                diag.tier2_full_chars += p.chars
        else:
            diag.tier3_chars += p.chars
    diag.used_chars = len(text)
    diag.used_tokens_est = round(len(text) / CHARS_PER_TOKEN_ESTIMATE)
    if len(text) > cfg.total_cap and not diag.failures:
        diag.failures.append(f"rendered corpus {len(text):,} chars exceeds the total budget {cfg.total_cap:,}")
    all_req = [p for ps in req.values() for p in ps]
    corpus = RelevantCorpus(text=text, plan=[plan[s] for s in sorted(plan, key=lambda s: (tiers[s].value, s))],
                            required=all_req, diagnostics=diag)
    diag.failures.extend(f for f in check_invariants(corpus, tiers) if f not in diag.failures)
    return corpus


# ------------------------------------------------------------- invariants


def check_invariants(corpus: RelevantCorpus, tiers: Mapping[str, Tier]) -> list[str]:
    """Independent re-check of the guarantees on the RENDERED text."""
    failures: list[str] = []
    text = corpus.text
    missing = [p for p in corpus.required if p.text and p.text not in text]
    for p in missing:
        failures.append(f"required passage {p.source_id}:{p.start_char}-{p.end_char} (claims {', '.join(p.claim_ids)}) is not in the corpus verbatim")
    for p in corpus.plan:
        if p.tier is Tier.TIER1 and p.representation not in (Representation.FULL, Representation.PARTIAL) and p.full_chars > 0:
            failures.append(f"tier-1 source {p.source_id} is {p.representation.value}")
    t3_present = [p.source_id for p in corpus.plan if p.tier is Tier.TIER3 and p.representation is not Representation.OMITTED]
    if missing and t3_present:
        failures.append(f"{len(t3_present)} uncited tier-3 source(s) present while {len(missing)} required passage(s) are missing")
    for p in corpus.plan:
        if p.tier is not Tier.TIER3 and p.representation is Representation.OMITTED and p.required_passages:
            failures.append(f"packet-cited source {p.source_id} omitted with {p.required_passages} required passage(s)")
    return failures
