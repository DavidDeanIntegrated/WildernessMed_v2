"""Select passages that together cover a question's explicit components.

A question such as "distinguish DCS or AGE from pulmonary barotrauma,
pneumothorax, ..., hypothermia" asks about several things. Ranking every
window by how many facet words it matches let one component (ear
barotrauma, which shares the most vocabulary) fill the slots, while the only
passage on immersion pulmonary edema never reached the assessment (sample 2,
2026-09-27). This module is the small fix: candidates per component, a greedy
choice of passages that add coverage not already represented, deduplicated
windows, then the remaining slots by relevance. No source earns a slot for
what it is; a passage earns one for what it covers.

Components come from the task (``components`` in an operator spec) or from
a deterministic reading of the question's enumeration ("from A, B, C and D").
A component that no selected passage covers is reported, with why:

    selected             a selected passage matches it
    found_not_selected   an on-topic candidate exists but the slots ran out
    extraction_blocked   it appears only in a table withheld as unreadable
    not_found            no on-topic stored passage mentions it

Only ``not_found`` justifies looking for another source; a ranking miss
(``found_not_selected``) is repaired by selecting from what is held.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping

from wmed.investigation.local import concept_groups_cover
from wmed.investigation.models import ConceptGroup, PassageRef

_ENUM_TAIL = re.compile(r"\s+(?:in|at|during|after|before|for|among|when|while)\s+[^,]*$", re.IGNORECASE)
_SPLIT = re.compile(r"\s*,\s*(?:and\s+|or\s+)?|\s+and\s+|\s+or\s+", re.IGNORECASE)
_LEAD_QUALIFIER = re.compile(r"^(?:the|a|an|diving[- ]related|acute|suspected)\s+", re.IGNORECASE)

#: Coverage states (see module docstring). Post-assessment states are
#: recorded from the assessment itself: conflict (contradictions) and the
#: assessor's per-component findings (ambiguous / source lacks detail).
SELECTED, FOUND_NOT_SELECTED, EXTRACTION_BLOCKED, NOT_FOUND = (
    "selected", "found_not_selected", "extraction_blocked", "not_found")
#: States that justify seeking another source; any other open state is a
#: local problem (selection, reading, conflict) first.
SEEK_SOURCE = frozenset({NOT_FOUND, "source_lacks_detail"})


def _terms(phrase: str) -> list[str]:
    """The phrase and, for three or more words, its last two words as a
    recorded variant ("submersion pulmonary edema" -> "pulmonary edema")."""
    words = re.sub(r"[-/]", " ", phrase).split()
    out = [" ".join(words)]
    if len(words) >= 3:
        out.append(" ".join(words[-2:]))
    return out


def _items(text: str) -> list[str]:
    text = _ENUM_TAIL.sub("", text.strip().rstrip("?.").strip())
    return [_LEAD_QUALIFIER.sub("", i).strip() for i in _SPLIT.split(text) if i and i.strip()]


MIN_COMPONENTS, MAX_COMPONENTS, MAX_ITEM_WORDS = 3, 12, 5
_NOT_A_COMPONENT = re.compile(r"\b(?:what|which|how|when|whether|why|who|should|does|do|is|are)\b|^(?:it|its|this|"
                              r"these|those|they|any|other)\b|[;:()\[\]\u201c\u201d\"]", re.IGNORECASE)


def _plain_item(item: str) -> bool:
    return 0 < len(item.split()) <= MAX_ITEM_WORDS and not _NOT_A_COMPONENT.search(item)


def question_components(question: str) -> list[ConceptGroup]:
    """Components of an enumerating question, or [] when it enumerates
    nothing. "distinguish X or Y from A, B and C" gives X, Y, A, B, C; a
    plain list after "from"/"between"/"including" needs at least three
    items to count as an enumeration."""
    q = " ".join(question.split())
    subject: list[str] = []
    listed: list[str] = []
    m = re.search(r"\b(?:distinguish|differentiate|separate|tell apart)\s+(.+?)\s+from\s+(.+)$", q, re.IGNORECASE)
    if m:
        subject, listed = _items(m.group(1)), _items(m.group(2))
    else:
        m = re.search(r"\b(?:between|including|from)\s+(.+)$", q, re.IGNORECASE)
        if m:
            listed = _items(m.group(1))
            if len(listed) < 3:
                listed = []
    if not listed:
        return []
    items = [*subject, *listed]
    # All or nothing: a parse with any clause-like item ("what roles do
    # venous tone", "it", "(b) adrenaline") is not an enumeration of
    # components, and a misread would silently reshape the selection. The
    # question then keeps the ordinary ranking (read-only scan of 190 stored
    # gap questions, closure pass 2026-09-27).
    if not MIN_COMPONENTS <= len(items) <= MAX_COMPONENTS or not all(_plain_item(i) for i in items):
        return []
    out: list[ConceptGroup] = []
    for item in items:
        if not any(g.role == item.lower() for g in out):
            out.append(ConceptGroup(role=item.lower(), terms=_terms(item.lower()), required=False))
    return out


#: A sentence naming more components than this is a LIST ("other disorders
#: include pneumothorax, pneumomediastinum, submersion pulmonary edema,
#: drowning, hypothermia"): it shows the item exists, not what distinguishes
#: it, so it earns no coverage (sample-2 probe, 2026-09-27: one such list line
#: displaced a whole textbook section on immersion pulmonary edema).
LIST_SENTENCE_COMPONENTS = 3
#: ...and a bare list ITEM on its own line ("Hypothermia", "Drowning
#: accident") says nothing about the item either: a sentence must have at
#: least this many words to count.
MIN_SENTENCE_WORDS = 8
#: ...and a sentence enumerating many things ("anaphylaxis, asthma, ...,
#: drowning, electrocution, gas embolism, ...") is a list whatever it lists.
LIST_SENTENCE_COMMAS = 5
_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")


def mentioned(p: PassageRef, components: list[ConceptGroup]) -> set[str]:
    """Components named anywhere in the passage or its heading."""
    return set(concept_groups_cover(f"{p.heading or ''}\n{p.text}", components))


def text_key(p: PassageRef) -> str:
    """The passage text with whitespace runs collapsed, and NOTHING else
    changed: case, punctuation, decimal points, signs, ranges, operators and
    unit symbols all stay ("Dose 0.5 mg" is not "Dose 0-5 mg"; "-5 °C" is not
    "5 °C"). Replaces the 2026-09-27 key that dropped every non-alphanumeric
    character (fb67312), which could merge clinically different passages."""
    return " ".join(p.text.split())


def _copy_key(p: PassageRef) -> tuple:
    return (text_key(p), tuple(p.section_path), p.locator or "")


def distinct(passages: Iterable[PassageRef], identity: Mapping[str, set[str]] | None = None) -> list[PassageRef]:
    """Passages in order; a later passage shares an earlier one's slot only
    when it is a CONFIRMED copy: whitespace-equal text, the same section path
    and locator, and a source whose identity (``identity[source_id]``: a
    verified DOI/PMID or the stored artifact's content hash) matches. The
    copy is kept in the canonical passage's ``aliases`` with its source id,
    passage id, locator and the basis. Anything uncertain stays separate:
    an extra slot costs less than silently losing evidence (identical text
    in two DIFFERENT publications is two pieces of evidence)."""
    identity = identity or {}
    out: list[PassageRef] = []
    for p in passages:
        mine = identity.get(p.source_id, set())
        twin = None
        if mine:
            twin = next((i for i, q in enumerate(out) if q.source_id != p.source_id
                         and _copy_key(q) == _copy_key(p) and identity.get(q.source_id, set()) & mine), None)
        if twin is None:
            out.append(p)
            continue
        canon = out[twin]
        basis = ", ".join(sorted(identity.get(canon.source_id, set()) & mine))
        out[twin] = canon.model_copy(update={"aliases": [*canon.aliases, {
            "source_id": p.source_id, "passage_id": p.passage_id, "locator": p.locator, "basis": basis,
            "start": p.start, "end": p.end, "text": p.text}]})
    return out


def prefer_authenticated(passages: list[PassageRef], rank: Mapping[str, int]) -> list[PassageRef]:
    """Within a confirmed-copy group, make the better-identified record the
    canonical one (lower ``rank`` wins, e.g. DOI-identified full text over
    an unidentified web copy); aliases move with it."""
    out = []
    for p in passages:
        if not p.aliases:
            out.append(p)
            continue
        group = [{"source_id": p.source_id, "passage_id": p.passage_id, "locator": p.locator, "basis": "",
                  "start": p.start, "end": p.end, "text": p.text}, *p.aliases]
        best = min(group, key=lambda a: rank.get(a["source_id"], 99))
        if best["source_id"] == p.source_id or "start" not in best:
            out.append(p)  # an alias recorded without its own offsets is never promoted
            continue
        basis = p.aliases[0]["basis"]
        rest = [{**a, "basis": basis} for a in group if a is not best]
        # The canonical passage takes the chosen record's OWN id, offsets and
        # text: offsets are per record, and a DOI-matched copy need not sit
        # at the same character positions.
        out.append(p.model_copy(update={"source_id": best["source_id"], "passage_id": best["passage_id"],
                                        "locator": best["locator"], "start": best["start"], "end": best["end"],
                                        "text": best["text"], "aliases": rest}))
    return out


# --- scope: the question's subject versus a comparison it asks about -------------------------

_COMPARE = re.compile(r"\b(?:differs?\s+from|different\s+from|compared?\s+(?:with|to)|versus|vs\.?|in\s+contrast\s+to)"
                      r"\s+(.+?)(?:[?.;]|$)", re.IGNORECASE)


def scope_terms(question: str, condition_terms: list[str]) -> tuple[list[str], list[str]]:
    """(subject terms, comparison terms) from the question's own comparison
    clause ("how does this differ from high-voltage electrical injury"). A
    condition term is a comparison term when its leading word appears in
    that clause; the rest are the subject. ([], []) without such a clause."""
    from wmed.evidence.excerpts import tokenize

    m = _COMPARE.search(" ".join(question.split()))
    if not m:
        return [], []
    clause = set(tokenize(m.group(1)))
    comp = [t for t in condition_terms if (tok := tokenize(t)) and tok[0] in clause]
    subj = [t for t in condition_terms if t not in comp]
    return (subj, comp) if comp and subj else ([], [])


def scope_of(p: PassageRef, subject: list[str], comparison: list[str]) -> str:
    """"direct" or "comparison" from the passage's section path (deepest
    decisive heading wins; a heading naming both, like a chapter title
    "Electrical and Lightning Injuries", decides nothing); "" when the path
    does not decide or is absent. Headings are context, never evidence."""
    if not subject or not comparison:
        return ""
    s_group = [ConceptGroup(role="s", terms=subject)]
    c_group = [ConceptGroup(role="c", terms=comparison)]
    for heading in reversed(p.section_path):
        s, c = bool(concept_groups_cover(heading, s_group)), bool(concept_groups_cover(heading, c_group))
        if s != c:
            return "direct" if s else "comparison"
    return ""


def select_with_scope(ranked: list[PassageRef], limit: int, subject: list[str], comparison: list[str],
                      fill: Callable[[list[PassageRef], int], list[PassageRef]]) -> list[PassageRef]:
    """For a question that compares its subject with something else: every
    passage's scope is marked; comparison-scoped passages keep a small share
    of the slots (at most max(1, limit // 6), best first) and never crowd out
    direct or unscoped evidence; unused slots go back to them."""
    marked = [p.model_copy(update={"scope": scope_of(p, subject, comparison)}) for p in ranked]
    comp = [p for p in marked if p.scope == "comparison"]
    other = [p for p in marked if p.scope != "comparison"]
    k = min(len(comp), max(1, limit // 6)) if comp else 0
    chosen = fill(other, limit - k)
    chosen += comp[:k]
    if len(chosen) < limit:
        chosen += [p for p in comp[k:]][: limit - len(chosen)]
    return chosen


def _covered(p: PassageRef, components: list[ConceptGroup]) -> set[str]:
    """Components the passage says something ABOUT: named in its heading, or
    in a sentence that is not a list of components."""
    out = set(concept_groups_cover(p.heading or "", components))
    for sentence in _SENTENCE.split(p.text):
        hit = concept_groups_cover(sentence, components)
        if hit and len(hit) <= LIST_SENTENCE_COMPONENTS and len(sentence.split()) >= MIN_SENTENCE_WORDS \
                and sentence.count(",") < LIST_SENTENCE_COMMAS:
            out.update(hit)
    return out


def _overlaps(p: PassageRef, chosen: Iterable[PassageRef]) -> bool:
    return any(c.source_id == p.source_id and not (p.end <= c.start or p.start >= c.end) for c in chosen)


def select_covering(
    components: list[ConceptGroup],
    candidates: dict[str, list[PassageRef]],
    ranked: list[PassageRef],
    limit: int,
    *,
    fill: Callable[[list[PassageRef], int], list[PassageRef]],
    blocked: dict[str, list[str]] | None = None,
    identity: Mapping[str, set[str]] | None = None,
) -> tuple[list[PassageRef], list[dict]]:
    """(selected passages, per-component coverage records).

    ``candidates`` maps each component to its on-topic candidate passages;
    ``ranked`` is the question's ordinary ranking (every required facet).
    Greedy: the passage that covers the most components not yet covered
    wins, ties broken by its relevance score, then its position; overlapping
    windows of one source are skipped. Remaining slots are filled from
    ``ranked`` by ``fill`` (the usual diversity rule), never by a passage
    that adds nothing but a slot."""
    pool: list[PassageRef] = []
    for p in distinct([*ranked, *(c for cs in candidates.values() for c in cs)], identity):
        if not any(q.passage_id == p.passage_id for q in pool):
            pool.append(p)
    cover = {p.passage_id: _covered(p, components) for p in pool}
    chosen: list[PassageRef] = []
    done: set[str] = set()
    while len(chosen) < limit:
        best, gain = None, 0
        for i, p in enumerate(pool):
            if p in chosen or _overlaps(p, chosen):
                continue
            g = len(cover[p.passage_id] - done)
            if g > gain or (g == gain and g and best is not None and p.score > best.score):
                best, gain = p, g
        if best is None or gain == 0:
            break
        chosen.append(best)
        done |= cover[best.passage_id]
    ids = {q.passage_id for q in chosen}
    rest = [p for p in distinct([*chosen, *ranked], identity)[len(chosen):]
            if p.passage_id not in ids and not _overlaps(p, chosen)]
    chosen.extend(fill(rest, limit - len(chosen)) if len(chosen) < limit else [])
    records = []
    for g in components:
        sel = [p.passage_id for p in chosen if g.role in cover.get(p.passage_id, _covered(p, components))]
        cands = [c for c in candidates.get(g.role, []) if g.role in _covered(c, components)]
        matched = sorted({t for p in chosen if p.passage_id in sel for t in g.terms
                          if concept_groups_cover(f"{p.heading or ''}\n{p.text}",
                                                  [ConceptGroup(role="t", terms=[t])])})
        listed = [p.passage_id for p in chosen if p.passage_id not in sel and g.role in mentioned(p, components)]
        if sel:
            state = SELECTED
        elif cands:
            state = FOUND_NOT_SELECTED
        elif (blocked or {}).get(g.role):
            state = EXTRACTION_BLOCKED
        else:
            state = NOT_FOUND
        records.append({"component": g.role, "terms": list(g.terms), "state": state, "passage_ids": sel,
                        "matched_terms": matched, "candidates": len(cands), "listed_only_in": listed,
                        "blocked_by": list((blocked or {}).get(g.role, []))})
    return chosen, records


def coverage_lines(records: list[dict]) -> list[str]:
    """Plain lines for the assessment's inspection-coverage block."""
    out = []
    for r in records:
        if r["state"] == SELECTED:
            continue
        why = {FOUND_NOT_SELECTED: f"{r['candidates']} on-topic candidate passage(s) exist but none was selected",
               EXTRACTION_BLOCKED: f"mentioned only in material withheld as unreadable ({', '.join(r['blocked_by'])})",
               NOT_FOUND: "no on-topic stored passage mentions it"}[r["state"]]
        out.append(f"question component '{r['component']}': no selected passage — {why}")
    return out


def recommend_next(task, *, article_states: bool | None = None) -> tuple[str, str]:
    """(action, detail): ONE next action for a finished investigation task.

    Local problems come before new sources: a component found but not
    selected is re-selected from what is held, and only a component with no
    on-topic passage (``not_found``) or whose passages lack the detail
    (``source_lacks_detail``) justifies seeking another source. Nothing is
    launched from here; the action is recorded for the operator."""
    from wmed.investigation.models import TaskStatus

    open_parts = [r for r in task.component_coverage
                  if r.get("finding") not in ("answered",) and (r["state"] != SELECTED or r.get("finding"))]
    def by(*states: str) -> list[str]:
        return [r["component"] for r in open_parts if r["state"] in states or r.get("finding") in states]

    if task.status is TaskStatus.UNRESOLVED_CONFLICT or by("conflict"):
        return "record_conflict", "record the disagreement with each side's source: " + ", ".join(by("conflict"))
    if task.status is TaskStatus.NEEDS_JUDGMENT and task.review_proposal:
        return "record_review_proposal", "physician review of the proposed extrapolation"
    if task.status is TaskStatus.SUPPORTED:
        if article_states is False:
            return "integrate_isolated_draft", "integrate the supported improvement into an isolated draft"
        return "stop_adequate", "the article need is adequately addressed"
    if task.status is TaskStatus.NO_USEFUL_ADDITION:
        return "stop_enrichment_low_value", "further optional enrichment would add little"
    if task.status is TaskStatus.NOT_ESTABLISHED:
        # #51 P7: not a resource limit and not a knowledge gap.
        return "report_not_established", ("report the answer as not established from the retrieved corpus; do "
                                          "not state a scientific knowledge gap unless a source says so")
    # Local first: a component not answered whose on-topic candidates were
    # not all shown is a selection problem, even when the passages that WERE
    # shown lacked the detail (closure-pass review, 2026-09-27: diving
    # pneumothorax/drowning/hypothermia had unshown candidates).
    unshown = [r["component"] for r in open_parts if r.get("finding") != "answered"
               and r.get("candidates", 0) > len(r.get("passage_ids") or [])]
    local = list(dict.fromkeys([*by(FOUND_NOT_SELECTED, "ambiguous"), *unshown]))
    if local:
        return "inspect_local_passage", "inspect held passages not yet examined or read reliably for: " + ", ".join(local)
    if task.status is not TaskStatus.SUPPORTED and any(
            a.outcome.failure == "network_budget_refused" for a in getattr(task, "attempts", ())):
        # The network step was refused before sending: say so, never
        # "seek a source" as if one had been sought, nor "stop at limit".
        return "resume_with_network_allowance", ("the campaign's network allowance refused the next retrieval step "
                                                 "before sending; resume with a new allowance or supply the evidence")
    seek = by(*SEEK_SOURCE)
    if seek and task.purpose != "enrichment":
        return "seek_source", ("seek a source giving distinguishing detail for: " + ", ".join(seek)
                               + " (recorded only; no retrieval is launched)")
    if task.purpose == "enrichment":
        return "stop_enrichment_low_value", "optional enrichment finished at its limit"
    return "stop_at_limit", "the resource limit was reached with the required gap still open"
