"""Corpus discovery plan (v2) and coverage-aware corpus selection.

Bulk corpus acquisition is not question answering: the goal is a small set of
sources that together cover a topic's learning objectives (the topic plan's
``required_questions``) with a sensible mix of evidence roles, not the three
best answers to one question. It reuses the shared candidate identity
(``candidates.dedupe``), enrichment (``metadata.enrich``) and publication-type
classification (``investigation.search.document_type``) but has its own
selection rule.

Discovery plan v2 (``corpus.query_version: v2``):

    PubMed  unrestricted topic query (no publication-type filter)
            guideline / consensus publication types
            systematic review / meta-analysis
            one query per learning objective (topic AND objective terms)
            "wilderness <topic>" only for wilderness-framed domains
    Web     guideline; guideline currency; synthesis; one per objective;
            wilderness/prehospital framing only for wilderness-framed domains;
            one currency check per expected source's issuer (as v1)

No year list is added to the synthesis query (v1 appended the last three
years, a recency bias); currency is asked for explicitly instead.

Selection (``corpus.selection: coverage``), greedy over ``limit`` slots:

    eligible   the text (canonical title + abstract, else title + snippet)
               names the topic (its own search terms, else its title); otherwise deferred "not about the topic", or
               "insufficient metadata" when only a bare title was available
    each pick  most learning objectives still short of OBJECTIVE_DEPTH
               sources, then a title that names the topic, then an evidence
               role not yet represented, then most objectives overall, then a
               persistent identifier, then the stable identity
    fill       empty slots go only to "uncertain_terminology" candidates
               (topic vocabulary and objective terms without the topic
               phrase), at most `max_uncertain_fill`, recorded as uncertain;
               unrelated and bare-title candidates never fill, so fewer than
               `limit` may be selected (`corpus_shortfall` says why)
    never      provider rank for a coverage pick (rank 1 of different providers
               or queries is not comparable), year, or journal

Every selected and deferred candidate gets a recorded reason.
"""

from __future__ import annotations

from datetime import UTC, datetime

from typing import Literal

from pydantic import BaseModel, Field

from wmed.retrieval.candidates import Candidate

CORPUS_QUERY_VERSION = "2026-10-01.corpus-q2-objectives-domain-framing"
CORPUS_SELECTION_VERSION = "2026-10-02.corpus-coverage-v4-eligibility-states"
#: Sources an objective wants before it counts as covered.
OBJECTIVE_DEPTH = 2


class CorpusConfig(BaseModel):
    """``config/retrieval.yaml`` -> ``corpus``."""

    query_version: Literal["v1", "v2"] = "v1"
    selection: Literal["identifier_rank", "coverage"] = "identifier_rank"
    #: Domains whose topics are searched with wilderness / WMS / prehospital
    #: framing. A domain not listed (e.g. a future emergency-medicine or
    #: aerospace domain) gets none.
    wilderness_framed_domains: list[str] = Field(default_factory=list)
    max_objective_queries: int = Field(4, ge=0, le=8)
    #: Empty slots that uncertain-terminology candidates may fill.
    max_uncertain_fill: int = Field(3, ge=0, le=20)
    #: Run the shared enrichment stage (wmed.retrieval.metadata, bounded by
    #: `metadata_enrichment` limits) on discovery candidates before selection.
    #: Independent of `metadata_enrichment.enabled`, which governs investigations.
    enrich: bool = False


def _concise(terms: list[str], max_words: int = 4) -> list[str]:
    short = [t for t in terms if t and len(t.split()) <= max_words]
    return short or [t for t in terms if t][:1]


def objective_terms(q, n: int = 4) -> list[str]:
    return [t for t in (q.facets.get("relationship") or []) if t][:n]


def plan_queries_v2(topic, cur, plan=None, config: CorpusConfig | None = None, today: datetime | None = None):
    from wmed.retrieval.discover import QueryPlan

    config = config or CorpusConfig()
    now = today or datetime.now(UTC)
    terms = _concise(topic.search_terms or [topic.title])
    primary = terms[0]
    tiab = " OR ".join(f'"{t}"[Title/Abstract]' for t in terms)
    framed = topic.domain in config.wilderness_framed_domains
    objectives = [q for q in (plan.required_questions if plan else []) if q.required][: config.max_objective_queries]

    pubmed = [
        f"({tiab})",
        f"({tiab}) AND (guideline[pt] OR practice guideline[pt] OR consensus development conference[pt])",
        f"({tiab}) AND (systematic review[pt] OR meta-analysis[pt])",
    ]
    web = [
        f"{primary} clinical practice guideline" + (" wilderness medical society" if framed else ""),
        f"{primary} guideline update {now.year}",
        f"{primary} systematic review",
    ]
    for q in objectives:
        ot = objective_terms(q)
        if ot:
            pubmed.append(f"({tiab}) AND (" + " OR ".join(ot) + ")")
            web.append(f"{primary} {' '.join(ot[:3])}")
    if framed:
        pubmed.append(f"wilderness {primary}")
        web.append(f"{primary} wilderness prehospital management evidence")
    for sid in topic.expected_sources:
        source = cur.sources.get(sid)
        if source and source.organization:
            web.append(f"{source.organization} {primary} guideline latest update")
    return QueryPlan(topic_id=topic.id, pubmed_queries=list(dict.fromkeys(pubmed)),
                     web_queries=list(dict.fromkeys(web)))


class CorpusPick(BaseModel):
    identity: str
    title: str
    selected: bool
    reason: str
    objectives: list[str] = Field(default_factory=list)
    role: str = ""
    text_basis: str = ""
    #: eligible | uncertain_terminology | uncertain_metadata | unrelated ("" on older records)
    state: str = ""
    #: relevance-assessor verdict that applied to this pick ("" = none).
    advice: str = ""


def _identity(c: Candidate) -> str:
    return (f"doi:{c.doi}" if c.doi else f"pmid:{c.pmid}" if c.pmid else f"url:{c.url}" if c.url
            else f"title:{' '.join(c.title.split()).lower()[:120]}")


#: Words in topic names that do not name a condition ("expedition medicine planning").
_VOCAB_STOP = ("medicine", "medical", "planning", "plan", "screening", "management", "treatment", "profiles",
               "profile", "outcomes", "cohort", "injury", "injuries", "illness")

#: Fewer words of title + abstract/snippet than this cannot establish that a
#: source is unrelated.
MIN_ASSESSABLE_WORDS = 20

#: Eligibility states (CorpusPick.state).
ELIGIBLE, UNCERTAIN_TERMS, UNCERTAIN_METADATA, UNRELATED = (
    "eligible", "uncertain_terminology", "uncertain_metadata", "unrelated")


def distinctive_condition_terms(plans) -> dict[str, int]:
    """Condition facet term -> number of topic plans using it. A term used by
    one plan ("rewarming", "Acclimatization") names that topic; a term shared
    by several ("cold", "altitude") names a domain."""
    df: dict[str, int] = {}
    for p in plans:
        terms = {t.strip().lower() for q in (p.required_questions or []) for t in (q.facets.get("condition") or []) if t.strip()}
        for t in terms:
            df[t] = df.get(t, 0) + 1
    return df


def select_corpus(candidates: list[Candidate], limit: int, *, topic, plan=None, term_df: dict[str, int] | None = None,
                  max_uncertain_fill: int = 3, advice: dict[str, str] | None = None
                  ) -> tuple[list[Candidate], list[Candidate], list[CorpusPick]]:
    """``(selected, deferred, picks)`` under the coverage rule above.

    Every candidate gets one eligibility state (``CorpusPick.state``):

        eligible               the text names the topic: one of its search terms
                               (its title when it has none), or a condition facet
                               term of its plan that no other plan uses
                               (``term_df``); coverage picks come only from here
        uncertain_terminology  no topic phrase, but the text uses the topic's
                               condition vocabulary (relevant work in other
                               words, e.g. "core temperature below 32 C ...
                               rewarming"); may fill at most
                               ``max_uncertain_fill`` empty slots, those
                               naming an objective first, recorded as uncertain
        uncertain_metadata     a bare or placeholder title, or under
                               MIN_ASSESSABLE_WORDS words of text: not judged,
                               never filled automatically
        unrelated              assessable text with none of the topic's
                               condition vocabulary: never filled

    Fewer than ``limit`` are selected when the pool cannot justify more;
    ``corpus_shortfall`` reports why and which objectives stay uncovered.

    ``advice`` (identity -> relevance-assessor verdict, `relevance_assessor`
    in select mode) applies only to UNCERTAIN candidates: "relevant" lets one
    compete as eligible, "unrelated" keeps it out of the uncertain fill (it is
    recorded, never deleted); any other verdict leaves the deterministic state.
    Eligible and unrelated candidates are not changed by advice.
    """
    from wmed.evidence.excerpts import tokenize
    from wmed.investigation.local import _term_tokens
    from wmed.investigation.search import document_type
    from wmed.retrieval.candidates import _placeholder_title
    from wmed.retrieval.metadata import matching_text

    objectives = [q for q in (plan.required_questions if plan else []) if q.required]
    facet_terms = sorted({t.strip() for q in objectives for t in (q.facets.get("condition") or []) if t.strip()})
    distinctive = [t for t in facet_terms if term_df is not None and term_df.get(t.lower(), 0) <= 1]
    cond_terms = [tt for tt in (_term_tokens(t) for t in [*(topic.search_terms or [topic.title]), *distinctive]) if tt]
    vocab = [tt for tt in (_term_tokens(t) for t in [*facet_terms, *(topic.search_terms or [topic.title])]) if tt]
    from wmed.investigation.tasks import _GENERIC, FUNCTION_WORDS

    generic = _GENERIC | FUNCTION_WORDS | set(tokenize(" ".join(_VOCAB_STOP)))
    vocab_tokens = [[t] for t in sorted({t for tt in vocab for t in tt}) if len(t) >= 4 and t not in generic]

    def has(toks, term_lists) -> bool:
        return any(all(t in toks for t in tt) for tt in term_lists)

    info = []
    for c in candidates:
        text, basis = matching_text(c)
        toks = set(tokenize(text))
        covers = [q.id for q in objectives
                  if has(toks, [tt for tt in (_term_tokens(t) for t in q.facets.get("relationship") or []) if tt])]
        # Too little text to judge: a bare/placeholder title, or a short snippet
        # ("CPG WMS - Wilderness Medical Society"). Never "assessed unrelated".
        bare = basis == "title_only" or _placeholder_title(c.title) or len(text.split()) < MIN_ASSESSABLE_WORDS
        if has(toks, cond_terms):
            state = ELIGIBLE
        elif bare:
            state = UNCERTAIN_METADATA
        elif has(toks, vocab) or has(toks, vocab_tokens):
            state = UNCERTAIN_TERMS
        else:
            state = UNRELATED
        adv = (advice or {}).get(_identity(c), "") if state in (UNCERTAIN_TERMS, UNCERTAIN_METADATA) else ""
        dt, _ = document_type(c)
        role = dt if dt != "unknown" else ("web_document" if not (c.doi or c.pmid) else "unknown")
        title = (((c.extra.get("metadata") or {}).get("fields") or {}).get("title") or {}).get("value") or c.title
        info.append({"c": c, "state": state, "covers": covers, "role": role, "basis": basis, "advice": adv,
                     "vocab": sum(1 for tt in vocab_tokens if tt[0] in toks),
                     "title_about": has(set(tokenize(title)), cond_terms), "ident": _identity(c)})

    def pick(i, selected: bool, reason: str) -> CorpusPick:
        if i["advice"]:
            reason += f"; relevance assessor (advisory): {i['advice']}"
        return CorpusPick(identity=i["ident"], title=i["c"].title[:200], selected=selected, reason=reason,
                          objectives=i["covers"], role=i["role"], text_basis=i["basis"], state=i["state"],
                          advice=i["advice"])

    picks: list[CorpusPick] = []
    for i in info:
        if i["advice"] == "relevant":
            continue  # competes as eligible below
        if i["state"] == UNCERTAIN_METADATA:
            picks.append(pick(i, False, "uncertain: insufficient text to judge (bare title or short snippet); not filled"))
        elif i["state"] == UNRELATED:
            picks.append(pick(i, False, "unrelated: assessable text without the topic's condition vocabulary"))
    eligible = sorted((i for i in info if i["state"] == ELIGIBLE or i["advice"] == "relevant"), key=lambda i: i["ident"])
    count: dict[str, int] = {}
    roles: set[str] = set()
    chosen: list[dict] = []
    while eligible and len(chosen) < limit:
        def need(i):
            # An objective wants OBJECTIVE_DEPTH sources before it counts as covered.
            return sum(1 for q in i["covers"] if count.get(q, 0) < OBJECTIVE_DEPTH)

        def score(i):
            novel_role = int(i["role"] not in roles and i["role"] not in ("unknown", "web_document"))
            return (need(i), int(i["title_about"]), novel_role, len(i["covers"]), int(bool(i["c"].doi or i["c"].pmid)))
        best = max(eligible, key=score)  # first maximum = smallest identity (eligible is sorted)
        new = sorted(q for q in best["covers"] if count.get(q, 0) < OBJECTIVE_DEPTH)
        why = (f"adds coverage for objectives {new}" if new else "no objective still short of coverage")
        why += "; title names the topic" if best["title_about"] else "; topic named in abstract/snippet only"
        why += f"; role {best['role']}" + (" (new role)" if best["role"] not in roles else "")
        picks.append(pick(best, True, why))
        for q in best["covers"]:
            count[q] = count.get(q, 0) + 1
        roles.add(best["role"])
        chosen.append(best)
        eligible.remove(best)
    for i in eligible:
        picks.append(pick(i, False, f"slot limit {limit} reached; would add coverage for "
                                    f"{sorted(q for q in i['covers'] if count.get(q, 0) < OBJECTIVE_DEPTH)}"))
    # Empty slots: only UNCERTAIN_TERMINOLOGY candidates, bounded, most topic
    # vocabulary and objectives first. Unrelated and bare candidates never fill.
    uncertain = sorted((i for i in info if i["state"] == UNCERTAIN_TERMS and i["advice"] not in ("relevant", "unrelated")),
                       key=lambda i: (0 if i["covers"] else 1, -i["vocab"], -len(i["covers"]),
                                      0 if (i["c"].doi or i["c"].pmid) else 1, i["ident"]))
    room = min(limit - len(chosen), max(0, max_uncertain_fill))
    for i in uncertain[:room]:
        chosen.append(i)
        picks.append(pick(i, True, "uncertain fill: topic vocabulary without the topic phrase"
                                   + (" (names an objective)" if i["covers"] else " (no objective named)")
                                   + "; an empty slot, not a confirmed match"))
    for i in info:
        if i["state"] == UNCERTAIN_TERMS and i["advice"] == "unrelated":
            picks.append(pick(i, False, "uncertain: not filled (the relevance assessor judged it unrelated)"))
    for i in uncertain[room:]:
        picks.append(pick(i, False, "uncertain: topic vocabulary without the topic phrase; "
                                    + ("no slot left" if len(chosen) >= limit else f"uncertain-fill cap {max_uncertain_fill} reached")))
    selected = [i["c"] for i in chosen]
    sel_ids = {id(c) for c in selected}
    return selected, [c for c in candidates if id(c) not in sel_ids], picks


def corpus_shortfall(picks: list[CorpusPick], limit: int, objectives: list[str]) -> dict:
    """Why fewer than ``limit`` were selected, and which objectives no selected
    source covers (an objective named only by deferred candidates included)."""
    sel = [p for p in picks if p.selected]
    covered = {o for p in sel for o in p.objectives}
    states: dict[str, int] = {}
    for p in picks:
        if not p.selected:
            states[p.state] = states.get(p.state, 0) + 1
    out = {"requested": limit, "selected": len(sel), "uncovered_objectives": [o for o in objectives if o not in covered],
           "deferred_by_state": states}
    if len(sel) < limit:
        out["reason"] = ("the pool has no further eligible candidate; remaining candidates are "
                         + ", ".join(f"{n} {s}" for s, n in sorted(states.items())) if states else "the pool is exhausted")
    return out
