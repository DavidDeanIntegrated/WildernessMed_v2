"""Diagnose why a question is not answered, from signals the system already has.

    packet claims matching every required facet        -> CANDIDATES only: their
                                                          passages join the assessment
                                                          (word overlap never answers)
    a verifier WRITING finding naming packet claims
      ... that the article does not state               -> ARTICLE_DEFECT
    store passages matching every required facet
      (chosen to cover the question's components)
      ... in a source the packet already holds          -> PASSAGE_OVERLOOKED
      ... in a source the packet does not hold          -> PACKET_OMITTED
    a relevant work held only as abstract/metadata      -> ARTIFACT_INCOMPLETE
    a relevant work whose stored file yields no text    -> EXTRACTION_FAILED
    a relevant work whose full text is challenge-blocked -> INACCESSIBLE
    the question itself is declared uncertain/conflicting/judgment
                                                          -> the matching terminal class
    otherwise                                            -> NOT_DISCOVERED

A verifier allegation is an input to this, not a conclusion: a finding that
"the article lacks X" is diagnosed ARTICLE_DEFECT only when X is in fact in
the packet and visible in the request; otherwise it is an evidence question.
"""

from __future__ import annotations

from collections.abc import Mapping

from pydantic import BaseModel, Field

from wmed.investigation.coverage import (
    distinct,
    prefer_authenticated,
    question_components,
    scope_of,
    scope_terms,
    select_covering,
    select_with_scope,
)
from wmed.investigation.local import LocalEvidenceIndex, concept_groups_cover
from wmed.investigation.models import Diagnosis, InvestigationTask, PassageRef

WEAK_ARTIFACTS = frozenset({"abstract", "landing_page", "metadata_only"})
#: Request-context statuses under which a claim's support is not visible.
NOT_VISIBLE = frozenset({"not_in_request", "no_mapped_passage"})


class DiagnosisResult(BaseModel):
    diagnosis: Diagnosis
    detail: str
    packet_claim_ids: list[str] = Field(default_factory=list)
    passages: list[PassageRef] = Field(default_factory=list)
    incomplete_sources: list[str] = Field(default_factory=list)
    unextractable_sources: list[str] = Field(default_factory=list)
    inaccessible_sources: list[str] = Field(default_factory=list)
    context_gaps: list[str] = Field(default_factory=list)
    #: Per-component coverage of ``passages`` (wmed.investigation.coverage).
    coverage: list[dict] = Field(default_factory=list)


def packet_items(packet) -> list[tuple[str, str, list[str]]]:
    items = [(c.id, c.claim, list(c.source_ids)) for c in packet.claims]
    items += [(n.claim_id, n.statement, list(n.source_ids)) for n in packet.numeric_claims]
    items += [(m.id, m.claim, list(m.source_ids)) for m in packet.mechanistic_claims]
    return items


def diverse(ranked: list, limit: int, *, per_source: int) -> list:
    """The best ``limit`` passages, at most ``per_source`` from any one source
    unless too few sources match to fill the slots (then backfilled in rank
    order). A long paper whose methods mention a facet word in many windows
    otherwise crowds out every other source: the HAPE trial took 10 of the top
    24 windows for an onset-timing question while a textbook's direct
    statement ranked 13th (repair cycle 2, pass 2, 2026-09-26)."""
    chosen, skipped, count = [], [], {}
    for p in ranked:
        if count.get(p.source_id, 0) < per_source:
            chosen.append(p)
            count[p.source_id] = count.get(p.source_id, 0) + 1
        else:
            skipped.append(p)
        if len(chosen) == limit:
            return chosen
    return (chosen + skipped)[:limit]


def _required_roles(task: InvestigationTask) -> set[str]:
    return {g.role for g in task.concepts if g.required and g.terms}


def diagnose(
    task: InvestigationTask,
    packet,
    index: LocalEvidenceIndex,
    store_metadata: Mapping[str, dict],
    *,
    context_status: Mapping[str, list[str]] | None = None,
    article_text: str | None = None,
    passage_limit: int = 12,
    expand: Mapping[str, list[str]] | None = None,
    assessed_sources: set[str] | None = None,
) -> DiagnosisResult:
    required = _required_roles(task)
    held = {s.source_id for s in packet.sources}

    # 1. Sources retrieved FOR this question and not yet assessed come first:
    # retrieval already judged them relevant, and a lexical match elsewhere
    # must not end the investigation before they are read.
    # Held sources are included: fetched once for another question, a source
    # is still read for THIS one.
    linked = (set(task.existing_source_ids) | set(task.associated_sources)) - set(assessed_sources or ())
    if linked:
        linked_passages = [p for p in index.search(task, limit=passage_limit, require_all=False, expand=expand,
                                                   source_ids=linked)]
        for sid in sorted(linked - {p.source_id for p in linked_passages}):
            lead = index.lead(sid)
            if lead is not None:
                linked_passages.append(lead)
        if linked_passages:
            return DiagnosisResult(diagnosis=Diagnosis.PACKET_OMITTED, passages=linked_passages,
                                   detail="source(s) retrieved for this question are not yet assessed: "
                                          f"{', '.join(sorted({p.source_id for p in linked_passages}))}")

    # 2. Packet claims. Word overlap NOMINATES evidence; it never establishes
    # that a required question is answered (closure repair, 2026-09-27). The
    # original diving I04 task closed as "supported" at $0 on a PFO-mechanism
    # claim and an imaging claim the verifier had itself cited as inadequate.
    # Matching claims become candidates: their sources' passages join the
    # bounded assessment, which decides, and the normal admission gates close
    # the gap. No record binds an earlier resolution to this question, scope
    # and evidence (a resumed run simply never re-diagnoses a finished task),
    # so no lexical $0 closure remains. One narrow exception: a verifier
    # WRITING finding that names packet claims the article fails to state is
    # routed to revision on the verifier's judgment, not on word overlap.
    scoped = task.source_scope != "general"
    wanted = set(task.required_source_ids)
    items = packet_items(packet)
    if task.origin.kind.value == "verifier_finding" and task.origin.finding_class == "writing":
        held_ids = {cid for cid, _t, _s in items}
        named = [cid for cid in task.existing_claim_ids if cid in held_ids]
        if named and article_text is not None and not _article_states(article_text, task):
            return DiagnosisResult(diagnosis=Diagnosis.ARTICLE_DEFECT, packet_claim_ids=named,
                                   detail=f"the verifier found the article omits content of packet claim(s) "
                                          f"{', '.join(named)}")
    # A claim already assessed for THIS question and found not to answer it
    # (``discounted_claim_ids``, e.g. this task's own partial premise) is not
    # nominated again; claims a verifier rejected stay available as background.
    nominated_claims = [cid for cid, text, sids in items
                        if cid not in set(task.discounted_claim_ids)
                        and (not scoped or set(sids) & wanted)
                        and required and required <= set(concept_groups_cover(text, task.concepts))]
    nominated_sources = sorted({sid for cid, _t, sids in items if cid in set(nominated_claims) for sid in sids}
                               - set(assessed_sources or ()))
    nominated = [p for p in index.search(task, limit=passage_limit, require_all=False, expand=expand,
                                         source_ids=nominated_sources) if p.matched_roles] if nominated_sources else []
    note = (f"; packet claim(s) {', '.join(nominated_claims)} match the question's words and are candidates for "
            "assessment, not an answer") if nominated_claims else ""

    if task.declared_conflict:
        return DiagnosisResult(diagnosis=Diagnosis.CONFLICTING_EVIDENCE,
                               detail="the originating question records conflicting evidence")

    if scoped:
        # Each required source is searched SEPARATELY (a comparison needs
        # both sides), falling back to its best partial matches: a question
        # about what a source says may be answered by its absence.
        order = list(dict.fromkeys(task.required_source_ids))
        absent = [sid for sid in order if sid not in index.sources]
        per = max(2, passage_limit // max(1, len(order)))
        passages = []
        for sid in order:
            if sid in absent or sid in set(assessed_sources or ()):
                continue
            got = index.search(task, limit=per, source_ids=[sid], expand=expand) or \
                index.search(task, limit=per, source_ids=[sid], require_all=False, expand=expand)
            passages.extend(got)
        if not passages:
            return DiagnosisResult(diagnosis=Diagnosis.NOT_DISCOVERED,
                                   detail=("required source(s) not in the evidence store: " + ", ".join(absent))
                                   if absent else "no passage of the required source(s) matches the question")
        note = f"; required source(s) not in the store: {', '.join(absent)}" if absent else ""
        diag = Diagnosis.PASSAGE_OVERLOOKED if any(p.source_id in held for p in passages) else Diagnosis.PACKET_OMITTED
        return DiagnosisResult(diagnosis=diag, passages=passages,
                               detail=f"{len(passages)} passage(s) from the required source(s){note}")

    ranked = [p for p in index.search(task, limit=passage_limit * 4, expand=expand)
              if p.source_id not in set(assessed_sources or ())]
    for p in nominated:  # a nominated claim's passages are candidates too
        if not any(q.passage_id == p.passage_id for q in ranked):
            ranked.append(p)
    # A confirmed copy (same stored artifact or verified identifier, same
    # text, section and locator) shares one slot and is kept as an alias.
    identity = source_identities(store_metadata)
    ranked = distinct(ranked, identity)
    per_source = max(2, passage_limit // 4)
    components = task.components or question_components(task.question)
    condition = [t for g in task.concepts if g.role == "condition" for t in g.terms]
    subject, comparison = scope_terms(task.question, condition)
    coverage: list[dict] = []
    if components and ranked:
        topic = getattr(packet, "topic_id", None)
        cands = component_candidates(task, components, index, held, topic, passage_limit, expand,
                                     set(assessed_sources or ()))
        blocked = _withheld_mentions(components, store_metadata, held, topic, index)
        passages, coverage = select_covering(components, cands, ranked, passage_limit,
                                             fill=lambda rest, n: diverse(rest, n, per_source=per_source),
                                             blocked=blocked, identity=identity)
    elif subject:
        passages = select_with_scope(ranked, passage_limit, subject, comparison,
                                     fill=lambda rest, n: diverse(rest, n, per_source=per_source))
    else:
        passages = diverse(ranked, passage_limit, per_source=per_source)
    passages = prefer_authenticated(passages, _identity_rank(store_metadata))
    if subject:
        passages = [p if p.scope else p.model_copy(update={"scope": scope_of(p, subject, comparison)})
                    for p in passages]
    if passages:
        in_packet = [p for p in passages if p.source_id in held]
        open_parts = [r["component"] for r in coverage if r["state"] != "selected"]
        cov = (f"; components covered {len(coverage) - len(open_parts)}/{len(coverage)}"
               + (f" (not covered: {', '.join(open_parts)})" if open_parts else "")) if coverage else ""
        if in_packet:
            return DiagnosisResult(diagnosis=Diagnosis.PASSAGE_OVERLOOKED, passages=passages, coverage=coverage,
                                   packet_claim_ids=nominated_claims,
                                   detail=f"{len(in_packet)} passage(s) in held sources answer every required facet"
                                          f"{cov}{note}")
        return DiagnosisResult(diagnosis=Diagnosis.PACKET_OMITTED, passages=passages, coverage=coverage,
                               packet_claim_ids=nominated_claims,
                               detail=f"{len(passages)} stored passage(s) outside the packet answer every required "
                                      f"facet{cov}{note}")

    partial = index.search(task, limit=passage_limit, require_all=False, expand=expand)
    related = {p.source_id for p in partial if len(set(p.matched_roles) & required) >= max(1, len(required) - 1)}
    incomplete = sorted(s for s in related if (store_metadata.get(s, {}).get("artifact") or {}).get("completeness") in WEAK_ARTIFACTS)
    blocked = sorted(
        s for s in related
        if (store_metadata.get(s, {}).get("artifact") or {}).get("full_text_availability") == "challenge_blocked"
    )
    unextractable = sorted(
        s for s, meta in store_metadata.items()
        if s in set(task.existing_source_ids) | set(task.associated_sources) and s not in index.sources
        and (meta.get("artifact") or {}).get("completeness") not in (None, "metadata_only")
    )
    if unextractable:
        return DiagnosisResult(diagnosis=Diagnosis.EXTRACTION_FAILED, unextractable_sources=unextractable, passages=partial,
                               detail=f"stored file(s) yield no text: {', '.join(unextractable)}")
    if incomplete and not blocked:
        return DiagnosisResult(diagnosis=Diagnosis.ARTIFACT_INCOMPLETE, incomplete_sources=incomplete, passages=partial,
                               detail=f"relevant work(s) held only as abstract/metadata: {', '.join(incomplete)}")
    if blocked:
        return DiagnosisResult(diagnosis=Diagnosis.INACCESSIBLE, inaccessible_sources=blocked, passages=partial,
                               detail=f"full text challenge-blocked for {', '.join(blocked)}")
    if task.declared_judgment:
        return DiagnosisResult(diagnosis=Diagnosis.EDITORIAL_JUDGMENT, passages=partial,
                               detail="the question asks for a judgment no admitted evidence states")
    if task.declared_uncertainty:
        return DiagnosisResult(diagnosis=Diagnosis.SCIENTIFIC_UNCERTAINTY, passages=partial,
                               detail="the originating question records genuine scientific uncertainty")
    if task.facets_derived and not assessed_sources:
        # Once per task: after the first assessment the relaxed candidates
        # have had their reading, and the question goes to discovery.
        relaxed = _relaxed_derived(task, index, held, getattr(packet, "topic_id", None), passage_limit, expand,
                                   set(assessed_sources or ()), per_source)
        if relaxed:
            in_packet = [p for p in relaxed if p.source_id in held]
            diag = Diagnosis.PASSAGE_OVERLOOKED if in_packet else Diagnosis.PACKET_OMITTED
            return DiagnosisResult(diagnosis=diag, passages=relaxed,
                                   detail=f"{len(relaxed)} on-topic passage(s) match the condition and one derived "
                                          "relationship facet (relaxed derived facets: word overlap nominates "
                                          "candidates for assessment, never an answer)")
    return DiagnosisResult(diagnosis=Diagnosis.NOT_DISCOVERED, passages=partial,
                           detail="no stored passage answers every required facet")


def _relaxed_derived(task: InvestigationTask, index: LocalEvidenceIndex, held: set[str], topic: str | None,
                     limit: int, expand, assessed: set[str], per_source: int) -> list[PassageRef]:
    """Bounded fallback for DERIVED facets only (repair R1, 2026-09-28).

    Derived relationship facets are the question's rarest words, ANDed; a
    held source that answers the question in other words (a chapter on
    oxygen debt that never says "rebleeding") matched nothing and the
    question was declared undiscovered. Here the derived relationship facets
    are relaxed to ANY ONE of them (matched in the passage text), and the
    condition may be met by the window or by the source being on topic (held
    by the packet or tagged with its topic — the rule component_candidates
    uses). Population, setting and other facets stay required. At most
    ``limit`` passages; they are candidates for the assessment only."""
    from wmed.investigation.models import ConceptGroup

    rel = [t for g in task.concepts if g.role == "relationship" and g.required for t in g.terms]
    if not rel or not any(g.role == "condition" and g.terms for g in task.concepts):
        return []
    concepts = [ConceptGroup(role="relationship", terms=list(dict.fromkeys(rel)), required=True)]
    concepts += [g.model_copy(update={"required": False}) if g.role == "condition" else g
                 for g in task.concepts if g.role != "relationship"]
    probe = task.model_copy(update={"concepts": concepts})
    on_topic = on_topic_sources(index, held, topic)
    found = [p for p in index.search(probe, limit=limit * 4, expand=expand)
             if p.source_id not in assessed and ("condition" in p.matched_roles or p.source_id in on_topic)]
    return diverse(found, limit, per_source=per_source)


def on_topic_sources(index: LocalEvidenceIndex, held: set[str], topic: str | None) -> set[str]:
    """Sources about the packet's topic as a whole: held by the packet or
    tagged with its topic (the store spans every topic)."""
    return {sid for sid, src in index.sources.items() if sid in held or (topic and topic in (src.topics or []))}


def _article_states(article_text: str, task: InvestigationTask) -> bool:
    import re

    required = _required_roles(task)
    for para in re.split(r"\n\s*\n", article_text):
        if required <= set(concept_groups_cover(para, task.concepts)):
            return True
    return False


def component_candidates(task: InvestigationTask, components, index: LocalEvidenceIndex, held: set[str],
                         topic: str | None, limit: int, expand, assessed: set[str]) -> dict[str, list[PassageRef]]:
    """On-topic candidate passages for each component. On topic = the window
    also matches the question's condition, or its source is held by the
    packet or tagged with the packet's topic: the store spans every topic, and
    a hypothermia chapter from another topic is not a diving passage."""
    from wmed.investigation.models import ConceptGroup

    condition = [g for g in task.concepts if g.role == "condition" and g.terms]
    on_topic = on_topic_sources(index, held, topic)
    out: dict[str, list[PassageRef]] = {}
    for comp in components:
        probe = task.model_copy(update={"concepts": [ConceptGroup(role="component", terms=comp.terms, required=True),
                                                     *[g.model_copy(update={"required": False}) for g in condition]]})
        found = [p for p in index.search(probe, limit=limit * 2, expand=expand)
                 if p.source_id not in assessed
                 and (p.source_id in on_topic or "condition" in p.matched_roles)]
        out[comp.role] = found[:limit]
    return out


def _withheld_mentions(components, store_metadata: Mapping[str, dict], held: set[str], topic: str | None,
                       index: LocalEvidenceIndex) -> dict[str, list[str]]:
    """Components named only in a table withheld as unreadable (caption)."""
    out: dict[str, list[str]] = {}
    for sid, meta in store_metadata.items():
        src = index.sources.get(sid)
        if sid not in held and not (src is not None and topic and topic in (src.topics or [])):
            continue
        for t in (meta.get("book") or {}).get("tables", []):
            if str(t.get("status", "")).startswith("recovered"):
                continue
            hit = concept_groups_cover(str(t.get("caption") or ""), components)
            for role in hit:
                out.setdefault(role, []).append(f"{sid} Table {t.get('label')}")
    return out


def source_identities(store_metadata: Mapping[str, dict]) -> dict[str, set[str]]:
    """What reliably identifies each stored record as a work or artifact: a
    DOI or PMID recorded on it, and its stored content hash (byte-identical
    stored artifacts are the same artifact). Titles and URLs are not used."""
    out: dict[str, set[str]] = {}
    for sid, meta in store_metadata.items():
        keys = set()
        if meta.get("doi"):
            keys.add(f"doi:{str(meta['doi']).lower()}")
        if meta.get("pmid"):
            keys.add(f"pmid:{meta['pmid']}")
        if meta.get("content_hash"):
            keys.add(f"content:{meta['content_hash']}")
        out[sid] = keys
    return out


def _identity_rank(store_metadata: Mapping[str, dict]) -> dict[str, int]:
    """Lower is the better canonical record: DOI/PMID-identified full text,
    then identified, then full text, then anything else."""
    rank = {}
    for sid, meta in store_metadata.items():
        identified = bool(meta.get("doi") or meta.get("pmid"))
        full = (meta.get("artifact") or {}).get("completeness") == "full_text"
        rank[sid] = 0 if identified and full else 1 if identified else 2 if full else 3
    return rank
