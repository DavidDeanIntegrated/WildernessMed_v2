"""Structural checks on strict-diagnostic findings (2026-10-10): regimen ORDER (W3) and dose
CONTINUATIONS across Markdown blocks (W4).

Monotone by construction. They read only findings the strict diagnostic already PASSED, never
re-bind a dose to another drug or claim, and can only keep a pass or downgrade it with a
traceable reason:

    not_applicable  the check has nothing to judge here         -> the existing verdict stands
    pass            applicable and the relationship holds       -> the existing verdict stands
    fail            applicable and an incompatibility is established
    unresolved      applicable but ambiguous, unsupported or unparsed

Everything quantitative is production code: doses from `numeric.extract_mentions`, caps from
`numeric_strict.role_of`, frequencies from `frequencies_in` / `unrecognized_frequency`, drug names
from the packet `Lexicon`, units and sentences from `units_with_spans`. New here is only the
structure: which doses form one ordered regimen, and which later blocks may continue a dose.

Regimen order (W3). A regimen is a run of doses of ONE drug joined by step links. The claim's
order is read from its statement (cross-checked against its value field); the draft's from the
dose's sentence. Grammar (regular; a hand-written reader, Lark considered and not needed):

    regimen := step (LINK step)*          LINK := then | followed by | thereafter | after which |
                                                  subsequently | increase(d)/reduce(d) to
             | step AFTER step            "8 mg every 6 h after a 4 mg loading dose": temporal
                                          order is reversed; AFTER needs a role word on the
                                          later-written step, else unresolved
    step    := ROLE? DOSE ROLE?           ROLE: initial/first/start/loading/bolus (initial) or
                                          maintenance/subsequent (later); "maximum" etc. = cap

Anything else between two doses (",", ";", "or", a population word) separates regimens. The
check applies when every bound claim is a multi-step regimen AND the draft states >= 2 steps or
a role word for the dose. A dose in the wrong position, or a role word contradicting the claim's
step, fails; a draft that cannot be read as an ordered regimen is unresolved.

Continuations (W4). markdown-it-py gives the block structure (headings, paragraphs, list items,
nesting, thematic breaks) with exact source spans; the dose's block is found by the finding's
source span. Later blocks of the same section that state a frequency and no dose of their own are
candidate continuations, until a heading or a block holding a dose. A candidate is ESTABLISHED
only when it is a child list item of the dose's item or names the dose's own drug (and no other
packet drug); every other relationship (next paragraph, sibling item, after a thematic break,
after a block naming another drug, a dose block naming several drugs) is PLAUSIBLE: adjacency is
evidence of a possible relationship, not proof of ownership. A conflicting frequency fails when
established and is unresolved when plausible; a matching one changes nothing; an unreadable one,
or any for a multi-step claim, is unresolved.

Action ownership (closeout 2026-10-10). A candidate block is split into clauses and each clause's
action is read from its verb and object (`_action_of`): "redose"/"give", "repeat the dose",
"repeat <own drug>" or "repeat every 6 h" continue the medication; "repeat pulse oximetry",
"repeat the examination", "check glucose hourly" (an assessment verb, or an object made only of
assessment heads and modifiers, with no dose named elsewhere in the clause) do not, and their
frequencies are dropped. A block holding only
assessments is skipped and the scan goes on (a later continuation is then only plausible). An
object that is neither (`"repeat the irrigation"`), or a frequency that may scope over a coordinated
dose and assessment ("repeat the dose and check blood pressure every hour"), is never established
(C7): child-list nesting, a drug name or a back-reference no longer establish it alone.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

from wmed.publication.continuation import (  # noqa: F401 - shared interpretation; old names kept (Stage A)
    _ADMINISTER_RE,
    _ALLOWED_EXTRA_RE,
    _ASSESS_OPEN_RE,
    _ASSESS_VERB_RE,
    _ASSESSMENT_HEADS,
    _ASSESSMENT_MODIFIERS,
    _BACKREF_RE,
    _BENIGN,
    _CLAUSE_SPLIT_RE,
    _CLAUSE_VERBS,
    _CONTINUATION_START_RE,
    _DETERMINERS,
    _DOSE_OBJECTS,
    _DOSE_TIME_RE,
    _DOSING_VERB_RE,
    _FREQUENCY_WORDS,
    _GAS_SAMPLES,
    _OBJECT_END_RE,
    _OBJECT_VERB_RE,
    _RANGE_RE,
    _RATE_HEADS_RE,
    _TYPOGRAPHY,
    _action_of,
    _claim_hours,
    _claim_ranges,
    _clauses,
    _instruction_like,
    _is_assessment,
    _medication_part,
    _ranges,
    _strip_dose_time,
)

STRUCTURAL_VERSION = "regimen-order+continuation-2026-10-10"

NOT_APPLICABLE, PASS, FAIL, UNRESOLVED = "not_applicable", "pass", "fail", "unresolved"

_LINK_RE = re.compile(r"\b(?:then|followed\s+by|thereafter|after\s+which|subsequently|"
                      r"(?:increase|reduce)d?\s+to)\b", re.IGNORECASE)
_INITIAL_RE = re.compile(r"\b(?:initial(?:ly)?|first\s+dose|start(?:ing)?|begin(?:ning)?|loading|bolus)\b",
                         re.IGNORECASE)
#: Words that end a dose's own phrase: a role word beyond them belongs to another step (review of 94e03a6c,
#: MEDIUM-1: "4 mg initially and 2 mg after each loose stool" made 2 mg "initial").
_PHRASE_END_RE = re.compile(r"[,;]|\b(?:and|or|plus|then|followed\s+by|thereafter|after|following)\b", re.IGNORECASE)
#: "after"/"following" that directly introduces the other dose: "... after (an) (initial|loading) <dose>"
#: (review MEDIUM-2: any "after" between two doses was read as a reversal).
_AFTER_DOSE_RE = re.compile(r"\b(?:after|following)\s+(?:(?:a|an|the)\s+)?(?:(?:initial|loading|first|single)\s+)?$",
                            re.IGNORECASE)
_LATER_RE = re.compile(r"\b(?:maintenance|subsequent(?:ly)?)\b", re.IGNORECASE)
_SEPARATOR_RE = re.compile(r"[;]|\bor\b|\b(?:adults?|children|child|pediatric|paediatric|infants?)\b", re.IGNORECASE)


@dataclass(frozen=True)
class StructuralResult:
    check: str  # regimen_order | continuation
    status: str  # not_applicable | pass | fail | unresolved
    reason: str
    detail: str
    #: The rule that established or questioned the relationship (stable ids, listed in the module doc).
    rule: str = ""
    #: The relationship asserted ("step 1 of [4.0, 8.0]", "continuation: every 2 h").
    relationship: str = ""
    #: Supporting context in the source text: the regimen's sentence or the continuation block,
    #: [start, end) offsets into the document passed to `structural_results`, or None.
    context_span: tuple[int, int] | None = None


@dataclass(frozen=True)
class _Step:
    start: int  # offset in the text read
    end: int
    value: float
    cap: bool
    role: str | None  # initial | later | None
    #: The step's OWN frequency: read (production `frequencies_in`) between this dose and the next one.
    frequency_h: tuple[float, ...] = ()


def _doses(text: str, counts: frozenset[str]) -> list[_Step]:
    """Dose mentions of `text`, in order, with cap flag (production extractor and role reader)."""
    from wmed.publication import numeric
    from wmed.publication.numeric_strict import DOSE_DIMENSIONS, role_of

    malformed: list = []
    out = []
    for m in numeric.extract_mentions(text, counts, malformed):
        if m.offset is None or not (m.dimension in DOSE_DIMENSIONS or m.dimension == "count"):
            continue
        end = m.offset + len(m.raw)
        out.append(_Step(m.offset, end, m.value, role_of(text[:m.offset], text[end:]) == "maximum", None))
    return sorted(out, key=lambda s: s.start)


def _with_roles(text: str, steps: list[_Step], lo: int = 0, hi: int | None = None) -> list[_Step]:
    """A role word between the previous and the next dose, nearest this dose."""
    hi = len(text) if hi is None else hi
    out = []
    for i, s in enumerate(steps):
        left = text[(steps[i - 1].end if i else lo):s.start]
        right = text[s.end:(steps[i + 1].start if i + 1 < len(steps) else hi)]
        # Only the dose's own phrase: from the last phrase boundary before it to the first one after it.
        left = _PHRASE_END_RE.split(left)[-1]
        right = _PHRASE_END_RE.split(right)[0]
        # The cue nearest the dose wins ("8 mg initial dose and 4 mg maintenance dose").
        cues = [(len(left) - m.end(), kind) for kind, rx in (("initial", _INITIAL_RE), ("later", _LATER_RE))
                for m in rx.finditer(left)]
        cues += [(m.start(), kind) for kind, rx in (("initial", _INITIAL_RE), ("later", _LATER_RE))
                 for m in rx.finditer(right)]
        if re.search(r"\bfirst\s*$", left, re.IGNORECASE):  # "after the first 8 mg" (review cycle 3)
            cues.append((0, "initial"))
        role = min(cues)[1] if cues else None
        own_span = text[s.end:(steps[i + 1].start if i + 1 < len(steps) else hi)]
        freq = tuple(sorted({h for _, h, _ in _frequencies(own_span)}))
        out.append(_Step(s.start, s.end, s.value, s.cap, role, freq))
    return out


def _frequencies(text: str):
    from wmed.publication.numeric_strict import frequencies_in

    return frequencies_in(text)


def _groups(text: str, steps: list[_Step]) -> list[list[_Step]] | None:
    """Ordered regimens (temporal order) among `steps` (all one drug's). None when two adjacent
    doses are joined by 'after' with no role word that fixes the order (unreadable)."""
    groups: list[list[_Step]] = []
    cur: list[_Step] = []
    for i, s in enumerate(steps):
        if s.cap:
            continue
        if not cur:
            cur = [s]
            continue
        between = text[cur[-1].end:s.start]
        if _LINK_RE.search(between) and not _SEPARATOR_RE.search(between):
            cur.append(s)
        elif _AFTER_DOSE_RE.search(between) and not _SEPARATOR_RE.search(between):
            # "<A> ... after a <B> loading dose": B came first, if B carries an initial role.
            if s.role == "initial" and cur[-1].role != "initial":
                cur.insert(len(cur) - 1, s)
            else:
                return None
        else:
            groups.append(cur)
            cur = [s]
    if cur:
        groups.append(cur)
    return groups


def claim_sequence(claim, counts: frozenset[str]) -> list[float] | None:
    """The claim's dose steps in order (caps excluded), from its statement, when the claim is a
    multi-step regimen whose steps the value field also states. None otherwise."""
    from wmed.publication import numeric

    text = claim.statement or ""
    steps = _with_roles(text, _doses(text, counts))
    groups = _groups(text, steps)
    if not groups:
        return None
    longest = max(groups, key=len)
    if len(longest) < 2:
        return None
    values = numeric.numbers_in(claim.value or "")
    seq = [s.value for s in longest]
    if not all(v in values for v in seq):
        return None  # the statement and the value field disagree: not established
    return seq


def _regimen_order(f, packet, claims_by_id, lex, counts, ctx=None) -> StructuralResult:
    bound = [claims_by_id[c] for c in f.matched_claim_ids if c in claims_by_id]
    all_seqs = [claim_sequence(c, counts) for c in bound]
    if not bound or all(s is None for s in all_seqs):
        return StructuralResult("regimen_order", NOT_APPLICABLE, "", "no bound claim is an ordered regimen",
                                rule="R0-claim-not-multistep")
    # Mixed bindings (a single-step and an ordered claim both bound): judge against the ordered claims; a
    # conflict there is unresolved, not a pass - which regimen governs is not established (security review).
    single_bound = [c.claim_id for c, q in zip(bound, all_seqs, strict=True) if q is None]
    bound = [c for c, q in zip(bound, all_seqs, strict=True) if q is not None]
    seqs = [q for q in all_seqs if q is not None]
    s = f.sentence
    own = (f.intervention or "").split("/")[0].lower()
    named = lex.find(s)
    # The dose's segment: between the nearest mentions of OTHER packet drugs around it.
    others = [o for o, t in named if t.lower() != own]
    lo = max([o for o in others if o < (f.offset or 0)] or [0])
    hi = min([o for o in others if o > (f.offset or 0)] or [len(s)])
    steps = _with_roles(s, [d for d in _doses(s, counts) if lo <= d.start < hi], lo, hi)
    target = next((d for d in steps if d.start == f.offset), None)
    if target is not None and target.cap:
        return StructuralResult("regimen_order", NOT_APPLICABLE, "", "the dose is a cap", rule="R0-cap")
    if target is None:
        # The claim IS an ordered regimen, but the step reader cannot read this dose (e.g. a spelled
        # number): its step is not established - unresolved, never a pass (security review, fail-open).
        return StructuralResult("regimen_order", UNRESOLVED, "regimen_order_unresolved",
                                f"the claim is an ordered regimen and the step reader cannot read {f.quantity!r}",
                                rule="R4-dose-unread", context_span=ctx)
    groups = _groups(s, steps)
    if groups is None:
        return StructuralResult("regimen_order", UNRESOLVED, "regimen_order_unresolved",
                                f"'after' joins two doses of {own} without a role word that fixes their order",
                                rule="R2-after-without-role", context_span=ctx)
    group = next(g for g in groups if target in g)
    k = group.index(target) + 1
    if len(group) < 2 and target.role is None:
        return StructuralResult("regimen_order", NOT_APPLICABLE, "", "a single dose with no step role",
                                rule="R0-single-unlabelled")
    verdicts = []
    for c, seq in zip(bound, seqs, strict=True):
        positions = [i + 1 for i, v in enumerate(seq) if v == target.value]
        if not positions:
            verdicts.append((UNRESOLVED, f"{c.claim_id}: {target.value:g} is not one of its steps {seq}"))
        elif len(group) >= 2:
            if len(group) > len(seq):
                verdicts.append((UNRESOLVED, f"{c.claim_id}: the draft states {len(group)} steps, the claim {len(seq)}"))
            elif k in positions:
                verdicts.append((PASS, ""))
            else:
                verdicts.append((FAIL, (f"{c.claim_id}: {target.value:g} is step {positions} of {seq}; the draft puts it "
                                       f"at step {k} of {[g.value for g in group]}")))
        elif target.role == "initial":
            verdicts.append((PASS, "") if 1 in positions else
                            (FAIL, (f"{c.claim_id}: the draft calls {target.value:g} the initial dose; the claim's "
                                   f"first step is {seq[0]:g}")))
        else:  # later
            verdicts.append((PASS, "") if any(p > 1 for p in positions) else
                            (FAIL, (f"{c.claim_id}: the draft calls {target.value:g} a later dose; it is the claim's "
                                   f"first step")))
    relationship = (f"step {k} of {[g.value for g in group]}" if len(group) >= 2 else f"{target.role} dose") + (
        f", own frequency {list(target.frequency_h)} h" if target.frequency_h else "")
    rule = "R1-ordered-steps" if len(group) >= 2 else "R3-role-word"
    if any(v == PASS for v, _ in verdicts):
        return StructuralResult("regimen_order", PASS, "", "", rule=rule, relationship=relationship, context_span=ctx)
    if all(v == FAIL for v, _ in verdicts) and single_bound:
        return StructuralResult("regimen_order", UNRESOLVED, "regimen_order_unresolved",
                                "; ".join(d for _, d in verdicts) + f"; a single-step claim ({', '.join(single_bound)}) "
                                "is also bound, so which regimen this sentence states is not established",
                                rule="R5-mixed-binding", relationship=relationship, context_span=ctx)
    if all(v == FAIL for v, _ in verdicts):
        return StructuralResult("regimen_order", FAIL, "regimen_order_mismatch", "; ".join(d for _, d in verdicts),
                                rule=rule, relationship=relationship, context_span=ctx)
    return StructuralResult("regimen_order", UNRESOLVED, "regimen_order_unresolved",
                            "; ".join(d for _, d in verdicts if d), rule=rule, relationship=relationship,
                            context_span=ctx)


# ---------------------------------------------------------------- continuations


@dataclass
class Block:
    index: int
    kind: str  # heading | paragraph | list_item | hr | code | table
    start: int
    end: int
    level: int = 0
    list_id: int | None = None
    parent_item: int | None = None


@lru_cache(maxsize=16)
def blocks_of(markdown: str) -> tuple[Block, ...]:
    """Block structure with exact source spans (markdown-it-py line maps -> character offsets)."""
    from markdown_it import MarkdownIt

    tokens = MarkdownIt("commonmark").enable("table").parse(markdown)
    starts = [0] + [m.end() for m in re.finditer(r"\r\n|\r|\n", markdown)] + [len(markdown)]

    def span(tok) -> tuple[int, int]:
        a, b = tok.map
        s, e = starts[a], starts[min(b, len(starts) - 1)]
        while e > s and markdown[e - 1] in "\r\n":
            e -= 1
        return s, e

    out: list[Block] = []
    lists: list[int] = []
    items: list[int] = []
    n_lists = 0
    for tok in tokens:
        t = tok.type
        if t == "heading_open":
            out.append(Block(len(out), "heading", *span(tok), level=int(tok.tag[1])))
        elif t in ("bullet_list_open", "ordered_list_open"):
            n_lists += 1
            lists.append(n_lists)
        elif t in ("bullet_list_close", "ordered_list_close"):
            lists.pop()
        elif t == "list_item_open":
            out.append(Block(len(out), "list_item", *span(tok), list_id=lists[-1],
                             parent_item=items[-1] if items else None))
            items.append(len(out) - 1)
        elif t == "list_item_close":
            items.pop()
        elif t == "paragraph_open" and not items:
            out.append(Block(len(out), "paragraph", *span(tok)))
        elif t == "hr":
            out.append(Block(len(out), "hr", *span(tok)))
        elif t in ("fence", "code_block"):
            out.append(Block(len(out), "code", *span(tok)))
        elif t == "table_open":
            out.append(Block(len(out), "table", *span(tok)))
    # A parent item's own span ends where its first child item starts.
    for b in out:
        kids = [c for c in out if c.parent_item == b.index]
        if kids:
            b.end = kids[0].start
            while b.end > b.start and markdown[b.end - 1] in " \t\r\n":
                b.end -= 1
    return tuple(out)


def _block_at(blocks: tuple[Block, ...], pos: int) -> Block | None:
    """The innermost block holding `pos`; None inside a table or code block (not interpreted here:
    a table's rows are not flattened into prose)."""
    hits = [b for b in blocks if b.start <= pos < b.end and b.kind != "hr"]  # a heading dose too (security review)
    if not hits:
        return None
    b = min(hits, key=lambda b: b.end - b.start)
    return None if b.kind in ("table", "code") else b


def _continuation(f, packet, markdown, claims_by_id, lex, counts) -> StructuralResult:
    from wmed.publication.numeric_strict import frequencies_in, unrecognized_frequency

    if f.source_start is None:
        return StructuralResult("continuation", UNRESOLVED, "continuation_attribution_uncertain",
                                "the dose's source position is not established, so its block cannot be read",
                                rule="C9-location-unresolved")
    blocks = blocks_of(markdown)
    b = _block_at(blocks, f.source_start)
    if b is None:
        return StructuralResult("continuation", NOT_APPLICABLE, "", "the dose is not inside a block (or in a table)",
                                rule="C0-no-block")
    own = (f.intervention or "").split("/")[0].lower()
    own_block_drugs = {t.lower() for _, t in lex.find(markdown[b.start:b.end])}
    crossed: list[str] = []
    candidates: list[tuple[Block, str, str]] = []
    for nb in blocks[b.index + 1:]:
        if nb.kind == "heading":
            break
        if nb.kind in ("code", "table"):
            break  # structure not interpreted here: it ends the scan (review LOW)
        if nb.kind == "hr":
            crossed.append("after a thematic break")
            continue
        text = markdown[nb.start:nb.end]
        if _doses(text, counts):
            break  # another dose: a new statement
        names = {t.lower() for _, t in lex.find(text)}
        if _instruction_like(text, own) and not frequencies_in(text) and unrecognized_frequency(text) is None:
            # A continuation or assessment instruction with no frequency of its own ("Repeat pulse oximetry.")
            # does not end the scan: a later continuation is then only plausible (independent review of c453d13e).
            crossed.append(f"after a block naming {sorted(names - {own})}" if names - {own}
                           else "after an instruction with no frequency")
            continue
        if not _instruction_like(text, own):
            # Ordinary prose is not a continuation (cycle 1: a trial description or another instruction that
            # happens to hold an interval was read as one). It ends the scan unless it names another packet
            # drug, after which any continuation is only plausible (W4: "Acetazolamide may be added.").
            if names - {own}:
                crossed.append(f"after a block naming {sorted(names - {own})}")
                continue
            break
        if names - {own}:
            break  # the frequency is stated for the other drug it names
        part = _medication_part(text, own)
        if part is None:
            # An assessment ("Repeat pulse oximetry every 15 minutes") supplies no medication frequency,
            # whatever its nesting or the drug it mentions. The scan goes on past it, and a later
            # continuation is then only plausible (closeout 2026-10-10).
            crossed.append("after an assessment instruction")
            continue
        text, action_established, action_why = part
        if nb.parent_item is not None and nb.parent_item == b.index:
            status, why, rule = "established", "a child list item of the dose's item", "C1-child-item"
        elif own and own in {t.lower() for _, t in lex.find(text)}:  # in the medication part itself
            status, why, rule = "established", "it names the dose's own drug", "C2-names-own-drug"
        elif (_BACKREF_RE.search(text) and not candidates and not crossed
              and len(_doses(markdown[b.start:b.end], counts)) == 1 and len(own_block_drugs) <= 1):
            status, why, rule = ("established", "'repeat the dose' with a unique antecedent (one dose, one drug)",
                                 "C3-unique-antecedent")
        else:
            status, why, rule = "plausible", ("a sibling list item" if nb.kind == "list_item" and nb.list_id == b.list_id
                                              else "the next block"), "C4-adjacency-only"
        if status == "established" and crossed:
            status, why, rule = "plausible", f"{why}, but {crossed[-1]}", "C5-crossed"
        if status == "established" and len(own_block_drugs - {own}) > 0:
            status, why, rule = "plausible", f"{why}, but the dose's block names several drugs", "C6-several-drugs"
        if status == "established" and not action_established:
            status, why, rule = "plausible", f"{why}, but {action_why}", "C7-action-not-established"
        candidates.append((nb, status, why, rule, text))
    if not candidates:
        return StructuralResult("continuation", NOT_APPLICABLE, "", "no later block states a frequency for it",
                                rule="C0-no-candidate")
    bound = [claims_by_id[c] for c in f.matched_claim_ids if c in claims_by_id]

    worst = StructuralResult("continuation", PASS, "", "", rule="C0-agrees")
    for nb, status, why, rule, text in candidates:
        where = f"{text[:100]!r} ({why})"
        span = (nb.start, nb.end)
        stated = sorted({h for _, h, _ in frequencies_in(text)})
        rel = f"continuation ({status}): {stated or 'unread'} h"
        unread = unrecognized_frequency(text)
        per_claim = [set(_claim_hours(c)) for c in bound]  # each bound claim on its own (review of afe5fe4e)
        if (unread is not None and bound and not any(claim_sequence(c, counts) for c in bound)  # review of cc34648a
                and _ranges(text) and all(_ranges(text) <= _claim_ranges(c) for c in bound)
                and all(set(stated) <= h for h in per_claim)
                and unrecognized_frequency(_RANGE_RE.sub(" ", text)) is None):
            # its unread range is one the claim states ("every 6 to 8 hours"); any read one agrees too, and no
            # OTHER unread frequency is left ("or every other day", "or hourly"; commit security review of
            # 196277c8, merge review 2026-10-11)
            continue
        if unread is not None or not stated:
            r = StructuralResult("continuation", UNRESOLVED, "continuation_attribution_uncertain",
                                 f"a later block {where} states a frequency that is not read", rule=rule,
                                 relationship=rel, context_span=span)
        elif not bound or any(claim_sequence(c, counts) for c in bound):
            r = StructuralResult("continuation", UNRESOLVED, "continuation_attribution_uncertain",
                                 f"a later block {where} states a frequency for a multi-step regimen; its step is "
                                 "not established", rule=rule, relationship=rel, context_span=span)
        else:
            if all(h and set(stated) <= h for h in per_claim):
                continue
            if not all(per_claim) or any(set(stated) <= h for h in per_claim):
                # A bound claim's frequency is not read, or the bound claims disagree among themselves: not
                # established either way - unresolved, never a silent pass (security reviews, fail-open). The
                # verbatim-wording agreement (`_said_by`) was unreachable once agreement needs the claim's own
                # field, and is removed (independent review of afe5fe4e).
                r = StructuralResult("continuation", UNRESOLVED, "continuation_attribution_uncertain",
                                     f"a later block {where} states a frequency, and the bound claims' frequencies "
                                     "are not read or do not agree, so they cannot be compared", rule=rule,
                                     relationship=rel, context_span=span)
                if _RANK[r.status] > _RANK[worst.status]:
                    worst = r
                continue
            if status == "established":
                r = StructuralResult("continuation", FAIL, "continuation_frequency_conflict",
                                     f"a later block {where} gives the dose another interval than the claim",
                                     rule=rule, relationship=rel, context_span=span)
            else:
                r = StructuralResult("continuation", UNRESOLVED, "continuation_attribution_uncertain",
                                     f"a later block {where} gives another interval than the claim; that it belongs to "
                                     "this dose is plausible, not established", rule=rule, relationship=rel,
                                     context_span=span)
        if _RANK[r.status] > _RANK[worst.status]:
            worst = r
    return worst


_RANK = {NOT_APPLICABLE: 0, PASS: 1, UNRESOLVED: 2, FAIL: 3}


def structural_results(packet, markdown: str, findings) -> dict[int, list[StructuralResult]]:
    """For every PASS finding (by its index in `findings`), the two checks' results."""
    from wmed.publication import numeric
    from wmed.publication.numeric_strict import Lexicon, StrictResult, units_with_spans

    lex = Lexicon.of(packet)
    counts = numeric.count_units_of(packet)
    claims_by_id = {c.claim_id: c for c in packet.numeric_claims}
    sentence_spans = [(m[0], m[-1] + 1) for _, m in units_with_spans(markdown) if m]
    out: dict[int, list[StructuralResult]] = {}
    for i, f in enumerate(findings):
        if f.result is not StrictResult.PASS:
            continue
        ctx = None
        if f.source_start is not None:
            ctx = next(((a, b) for a, b in sentence_spans if a <= f.source_start < b), None)
        out[i] = [_regimen_order(f, packet, claims_by_id, lex, counts, ctx),
                  _continuation(f, packet, markdown, claims_by_id, lex, counts)]
    return out


def worst(results: list[StructuralResult]) -> StructuralResult | None:
    """The result that downgrades a pass (fail over unresolved), or None."""
    bad = [r for r in results if r.status in (FAIL, UNRESOLVED)]
    return max(bad, key=lambda r: _RANK[r.status]) if bad else None
