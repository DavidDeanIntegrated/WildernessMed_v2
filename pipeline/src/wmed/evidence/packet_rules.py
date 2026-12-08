"""Deterministic packet rules on top of schema validation (Phase 4).

HARD rules reject a packet (the researcher gets one retry with the problems
as feedback, exactly like ``validate_packet``). They are enabled only where
the false-positive risk is low and the evidence needed to judge is complete:

    H1  a `current` recommendation whose ``recommendation_source_ids`` are
        all superseded or dated guidance;
    H2  a non-comparison claim that co-cites the current and a superseded
        edition of the SAME guideline lineage;
    H3  a numeric claim with a quantity that occurs nowhere in the text of
        any cited source whose stored text is full or substantial, when at
        least one such source is cited;
    H5  a numeric claim whose structured ``value``/``unit`` fields contradict
        its own statement — the statement gives the number only with a
        DIFFERENT unit (a 24-hour period recorded as a 24-mg dose);
    (A recommendation source with full text and no mapped passage is a SOFT
    warning: on calibration every such hit was a mapper miss.)

SOFT warnings are recorded for review, never enforced. Abstract-only or
missing text never makes a claim "unsupported": it yields the distinct
"insufficient source text" diagnostic.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from enum import Enum

from pydantic import BaseModel, Field

from wmed.evidence.atomicity import (
    _COMPARISON_RE,
    _YEAR_RE,
    EVALUABLE,
    NON_CURRENT_ROLES,
    GuidelineRole,
    SourceCompleteness,
    classify_source,
    compound_signals,
    guideline_lineages,
    provenance_flags,
)
from wmed.evidence.excerpts import (
    ClaimKindLabel,
    ExcerptArtifact,
    MatchGrade,
    SourceIndex,
    claim_quantities,
    map_packet,
    quantity_present,
    tokenize,
)
from wmed.models.evidence import EvidencePacket


class Severity(str, Enum):
    HARD = "hard"
    SOFT = "soft"
    INSUFFICIENT = "insufficient_source_text"


class Finding(BaseModel):
    rule: str
    severity: Severity
    claim_id: str
    source_ids: list[str] = Field(default_factory=list)
    detail: str

    def __str__(self) -> str:
        return f"{self.claim_id}: [{self.rule}] {self.detail}"


class PacketCheck(BaseModel):
    hard: list[Finding] = Field(default_factory=list)
    soft: list[Finding] = Field(default_factory=list)
    insufficient: list[Finding] = Field(default_factory=list)

    @property
    def problems(self) -> list[str]:
        return [str(f) for f in self.hard]


def _quantity_in_source(q, idx: SourceIndex) -> bool:
    return any(quantity_present(q, toks) for toks in idx.tokens)


def check_packet(
    packet: EvidencePacket,
    texts: Mapping[str, str | None],
    metadata: Mapping[str, Mapping] | None = None,
    artifact: ExcerptArtifact | None = None,
    derived_texts: Mapping[str, str | None] | None = None,
    protected_ids: Sequence[str] = (),
) -> PacketCheck:
    """``derived_texts`` is the table header-unit index of each source
    (``wmed.evidence.tables``), kept apart from the verbatim ``texts``.

    A quantity the source states only as a bare cell under a united column
    header IS in the source, but our reading of it is an inference about the
    table's layout. H3 therefore stops calling it absent and reports it as a
    SOFT finding naming the derivation, so "the source does not say this"
    and "the source says this in a table we had to interpret" stay
    distinguishable (backlog item 2).
    """
    metadata = metadata or {}
    derived_texts = derived_texts or {}
    types = {s.source_id: s.type for s in packet.sources}
    completeness = {sid: classify_source(len(texts.get(sid) or ""), types.get(sid, ""), metadata.get(sid))[0]
                    for sid in types}
    # ``protected_ids``: the topic's own declared current guideline(s), which
    # an unrelated newer source may not reclassify as DATED (item 14).
    guideline = guideline_lineages(packet, metadata, protected_ids)
    roles = {s: g.role for s, g in guideline.items()}
    if artifact is None:
        artifact = map_packet(packet, texts, packet_file="(in-memory)", packet_sha256="0" * 64)
    grades = {(m.claim_id, m.source_id): m for m in artifact.mappings}
    indexes: dict[str, SourceIndex] = {}
    derived_indexes: dict[str, list[list[str]]] = {}
    out = PacketCheck()

    def idx_for(sid: str) -> SourceIndex | None:
        if sid not in indexes and texts.get(sid):
            indexes[sid] = SourceIndex(sid, texts[sid])
        return indexes.get(sid)

    def derived_idx_for(sid: str) -> list[list[str]] | None:
        """Token lists, one per derived value-and-unit pairing, so a quantity
        can only match an inferred pairing and never the provenance text
        (row labels, header wording) printed beside it."""
        if sid not in derived_indexes and derived_texts.get(sid):
            from wmed.evidence.tables import derived_pairings

            derived_indexes[sid] = [tokenize(p) for p in derived_pairings(derived_texts[sid])]
        return derived_indexes.get(sid)

    items = [(c.id, ClaimKindLabel.CLINICAL, c.claim, list(c.source_ids), c.recommendation, list(c.recommendation_source_ids))
             for c in packet.claims]
    items += [(n.claim_id, ClaimKindLabel.NUMERIC, n.statement, list(n.source_ids), n.recommendation, list(n.recommendation_source_ids))
              for n in packet.numeric_claims]
    items += [(m.id, ClaimKindLabel.MECHANISTIC, m.claim, list(m.source_ids), None, []) for m in packet.mechanistic_claims]

    # H4 (2026-09-07): a LABEL-NATIVE claim may rest only on sources that carry
    # the REGULATORY_LABEL_NATIVE role — an authenticated official label. A
    # page reproducing label text, a guideline or a trial cannot carry a claim
    # that says "approved for" or "labeled regimen".
    native_sources = {
        s.source_id for s in packet.sources
        if any(str(getattr(r, "value", r)) == "regulatory_label_native" for r in s.evidence_roles)
    }
    for c in [*packet.claims, *packet.numeric_claims]:
        if getattr(c, "label_native", None) is None:
            continue
        cid = c.id if hasattr(c, "id") else c.claim_id
        bad = [sid for sid in c.source_ids if sid not in native_sources]
        if bad:
            out.hard.append(Finding(rule="label_native_claim_from_non_label_source", severity=Severity.HARD, claim_id=cid,
                                    source_ids=bad, detail=(
                                        f"label_native={getattr(c.label_native, 'value', c.label_native)} but {bad} are not "
                                        "authenticated regulatory labels; only the official label establishes label-native facts")))

    # H5 (2026-09-17): the structured fields and the statement are two
    # readings of one quantity and must agree on the unit. Checked before any
    # source is consulted, because it needs none.
    from wmed.evidence.quantity import structured_field_contradictions

    for n in packet.numeric_claims:
        for problem in structured_field_contradictions(n.value, n.unit, n.statement):
            out.hard.append(Finding(rule="structured_fields_contradict_statement", severity=Severity.HARD,
                                    claim_id=n.claim_id, source_ids=list(n.source_ids), detail=problem))

    for cid, kind, text, sids, rec, rec_sids in items:
        rec_value = rec.value if rec else None
        # H1
        if rec_value == "current" and rec_sids and all(roles.get(s) in NON_CURRENT_ROLES for s in rec_sids):
            out.hard.append(Finding(rule="current_status_from_non_current_guidance", severity=Severity.HARD, claim_id=cid,
                                    source_ids=rec_sids, detail=(
                                        f"recommendation=current but recommendation_source_ids {rec_sids} are "
                                        f"{'/'.join(sorted({roles[s].value for s in rec_sids}))} guidance; cite the current guideline or mark the status superseded")))
        # H2: same-lineage current + superseded, no comparison wording
        by_lineage: dict[str, set[GuidelineRole]] = {}
        for s in sids:
            g = guideline.get(s)
            if g:
                by_lineage.setdefault(g.lineage, set()).add(g.role)
        compares = bool(_COMPARISON_RE.search(text)) or len({m.group(0) for m in _YEAR_RE.finditer(text)}) >= 2
        for lineage, rs in by_lineage.items():
            if GuidelineRole.CURRENT in rs and GuidelineRole.SUPERSEDED in rs and not compares:
                out.hard.append(Finding(rule="co_cites_current_and_superseded_edition", severity=Severity.HARD, claim_id=cid,
                                        source_ids=[s for s in sids if s in guideline and guideline[s].lineage == lineage],
                                        detail="cites the current and a superseded edition of the same guideline without comparing them; "
                                               "cite the current edition, or make it an explicit comparison claim"))
        # H3: numeric quantity absent from every evaluable cited source's whole text
        if kind is ClaimKindLabel.NUMERIC:
            qs = claim_quantities(text)
            evaluable = [s for s in sids if completeness.get(s) in EVALUABLE and idx_for(s)]
            if qs and evaluable:
                missing = [q for q in qs if not any(_quantity_in_source(q, idx_for(s)) for s in evaluable)]
                # Second look, in the table header-unit index only: a value
                # the source prints as a bare cell under "Time (min)".
                in_table = [
                    q for q in missing
                    if any(
                        derived_idx_for(s) and any(quantity_present(q, toks) for toks in derived_idx_for(s))
                        for s in evaluable
                    )
                ]
                absent_everywhere = [q.raw for q in missing if q not in in_table]
                for q in in_table:
                    out.soft.append(Finding(rule="quantity_only_in_derived_table_index", severity=Severity.SOFT, claim_id=cid,
                                            source_ids=evaluable, detail=(
                                                f"quantity {q.raw!r} appears in the cited source only as a table cell whose unit comes "
                                                "from its column header, row header or a scoped table note (see the derived table index "
                                                "for the exact declaration); the pairing is wmed's reading of the table, so quote the cell "
                                                "and the declaration rather than presenting the combined form as the source's words")))
                if absent_everywhere:
                    out.hard.append(Finding(rule="quantity_absent_from_all_full_text_sources", severity=Severity.HARD, claim_id=cid,
                                            source_ids=evaluable, detail=(
                                                f"quantity {sorted(set(absent_everywhere))} occurs nowhere in the full text of cited source(s) "
                                                f"{evaluable}; use the number as the source writes it or cite the source that states it")))
            for s in sids:
                if completeness.get(s) not in EVALUABLE:
                    out.insufficient.append(Finding(rule="insufficient_source_text", severity=Severity.INSUFFICIENT, claim_id=cid,
                                                    source_ids=[s], detail=f"{s} stored text is {completeness.get(s, 'unknown') and completeness[s].value}; quantity support cannot be evaluated"))
        # Recommendation source with full text and no mapped passage. SOFT:
        # calibration on altitude-ams (2026-09-06) showed every such hit was a
        # mapper miss on narrative recommendation wording (ibuprofen as a
        # second-line option, nifedipine for HAPE-susceptible people), so the
        # excerpt mapper's recall is not strong enough to reject on.
        for s in rec_sids:
            m = grades.get((cid, s))
            if completeness.get(s) in EVALUABLE and (m is None or m.grade is MatchGrade.D):
                out.soft.append(Finding(rule="recommendation_source_without_mapped_passage", severity=Severity.SOFT, claim_id=cid, source_ids=[s],
                                        detail=f"recommendation_source_id {s} has full text but the mapper found no passage; review the attribution"))
            elif completeness.get(s) not in EVALUABLE:
                out.insufficient.append(Finding(rule="insufficient_source_text", severity=Severity.INSUFFICIENT, claim_id=cid, source_ids=[s],
                                                detail=f"recommendation source {s} stored text is incomplete; authority cannot be verified"))
        # SOFT
        signals, _elements = compound_signals(text, len(claim_quantities(text)), None, roles, sids)
        for sig in signals:
            if sig in ("semicolon_clauses", "multiple_sentences", "contrast_conjunction", "multiple_regimen_elements",
                       "multiple_quantities", "historical_and_current", "cites_current_and_superseded_guideline"):
                out.soft.append(Finding(rule=sig, severity=Severity.SOFT, claim_id=cid, source_ids=sids, detail="review claim structure"))
        if len(sids) > 1:
            out.soft.append(Finding(rule="multi_source_claim", severity=Severity.SOFT, claim_id=cid, source_ids=sids,
                                    detail="several sources on one claim; each must state it"))
        for s in sids:
            m = grades.get((cid, s))
            # #51 P6 (SOFT): the cited source's held text is an ABSTRACT, it is
            # present, and the mapper finds no passage of it stating the
            # claim. Distinct from `insufficient_source_text` (which says only
            # that the text is short): this says the text in hand does not
            # carry the proposition (case 9, Bärtsch 1997 / diuretics). SOFT
            # until a precision run against the verifier's
            # citation_misattribution findings (proposal P6).
            if (completeness.get(s) is SourceCompleteness.ABSTRACT_ONLY and (texts.get(s) or "").strip()
                    and (m is None or m.grade is MatchGrade.D)):
                out.soft.append(Finding(rule="cited_source_lacks_proposition", severity=Severity.SOFT, claim_id=cid,
                                        source_ids=[s], detail=(
                                            f"{s} is held as an abstract and the mapper found no passage of it "
                                            "stating this claim; check the claim against a source that states it, "
                                            "or retrieve the full text (a lead, not a refutation)")))
            if m is not None and m.grade is MatchGrade.C:
                out.soft.append(Finding(rule="grade_c_mapping", severity=Severity.SOFT, claim_id=cid, source_ids=[s], detail="paraphrase; support plausible, review"))
            if completeness.get(s) not in EVALUABLE and kind is not ClaimKindLabel.NUMERIC:
                out.insufficient.append(Finding(rule="insufficient_source_text", severity=Severity.INSUFFICIENT, claim_id=cid, source_ids=[s],
                                                detail=f"{s} stored text is incomplete; support cannot be evaluated"))
        for f in provenance_flags(text, sids, rec_value, rec_sids, guideline, {s: (grades[(cid, s)].grade.value if (cid, s) in grades else "D") for s in sids}, claim_quantities(text)):
            if f.startswith("names_"):
                out.soft.append(Finding(rule=f, severity=Severity.SOFT, claim_id=cid, source_ids=sids, detail="a guideline year is named but no cited source carries it"))
        if kind is ClaimKindLabel.MECHANISTIC and len(sids) > 1:
            out.soft.append(Finding(rule="mechanistic_synthesis", severity=Severity.SOFT, claim_id=cid, source_ids=sids, detail="multi-source mechanistic synthesis"))
    return out
