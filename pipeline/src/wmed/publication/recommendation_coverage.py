"""Body → packet coverage of ACTIVE recommendations (2026-09-07).

The direction every other deterministic check does NOT look in. Semantic
preservation (`wmed.publication.semantics`) starts from the packet and asks
whether the chapter still means what each claim means; the structured-summary
contract binds summary items to claims; numeric preservation matches
quantities. None of them asks the converse question — does every active
management statement in the BODY rest on some packet claim at all? — so a
chapter could tell a reader to add antiseptic to a rewarming bath, splint a
frozen limb or give a dextran test dose on the strength of source text the
researcher never extracted, and pass every gate until a paid verifier read it
(frostbite, four passes, three criticals of exactly this class).

What this is: a lexical, conservative, deterministic AUDIT. It finds the
sentences that read as active guidance — should / must / do not / avoid /
recommend / consider / imperative instructions, medication and regimen
statements, evacuation advice, contraindications — and looks for a packet
clinical or numeric claim whose vocabulary the sentence (or its immediate
neighbours) renders. Each sentence is classified:

    BOUND                          a claim clearly grounds it
    CANDIDATE_BINDING              a claim plausibly grounds it; review
    UNBOUND_ACTIVE_RECOMMENDATION  active guidance with no defensible claim
    BACKGROUND                     not guidance (evidence grading, mechanism,
                                   epidemiology, narrative)
    UNCERTAIN                      weak-modality wording mixed with evidence
                                   commentary; a human decides

What this is NOT: truth verification. It never judges whether a claim is
right, only whether one exists. It is not a publication blocker on its own:
the report is written for the operator and the physician; `unbound` is the
list to clear (bind, normalize, narrow or delete) before paying a verifier.
Silence about a BACKGROUND sentence means "not guidance", never "verified".
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket
from wmed.publication.semantics import _CITATION_RE, _tokens, anchors

# --------------------------------------------------------------------- cues

#: Guidance wording. Verb forms only for "recommend": the noun in "this is a
#: weak recommendation based on low-quality evidence" is evidence grading, not
#: an instruction.
_DIRECTIVE_RE = re.compile(
    r"\b(?:should|must|do not|never|avoid\w*|recommend(?:s|ed)\b|suggest(?:s|ed)?\b|"
    r"(?:wms|aba|guideline|label|protocol)s? (?:describes?|states?|lists?|calls? for|specif\w+|advis\w+|permits?|suggests?|recommends?)|"
    r"advis\w*|permit(?:s|ted)?\b|indicated\b|contraindicat\w*|warrant\w*|consider\w*|"
    r"may be (?:given|used|administered|applied|aspirated|treated|considered|reasonable|added|started)|"
    r"can be (?:given|used|administered|started|performed)|(?:can|may) and should|"
    r"is reasonable|are reasonable|reasonable when|prefer\w*|is (?:not )?supported|are (?:not )?supported|"
    r"no recommendation|not (?:be )?(?:used|given|considered)|requires?\b|required\b|allow\w*)\b",
    re.IGNORECASE,
)
#: Strong cues: when one of these is present the sentence is guidance even if
#: it also comments on evidence quality.
_STRONG_RE = re.compile(
    r"\b(?:should|must|do not|never|avoid\w*|recommend(?:s|ed)\b|advis\w*|contraindicat\w*|"
    r"indicated\b|requires?\b|required\b|is (?:not )?supported|are (?:not )?supported|"
    r"not (?:be )?(?:used|given|considered))\b",
    re.IGNORECASE,
)
#: Imperative openers: "Give oral fluids…", "Apply topical aloe vera…".
_IMPERATIVE_RE = re.compile(
    r"^(?:give|apply|use|administer|start|continue|maintain|immerse|remove|protect|elevate|"
    r"cover|provide|transfer|evacuate|treat|assess|record|determine|inspect|allow|keep|avoid|"
    r"do not|consider|drain|aspirate|monitor|warm|rewarm|add|check|establish|classify|plan|"
    r"prepare|initiate|begin|stop|withhold|hold|reassess|obtain|ensure|place|wrap|pad|splint|"
    r"limit|restrict|refer|arrange|expect|anticipate|never|always)\b",
    re.IGNORECASE,
)
#: Evidence commentary. A sentence made of this and nothing directive is
#: BACKGROUND; one that also carries a weak modal is UNCERTAIN.
_META_EVIDENCE_RE = re.compile(
    r"\b(?:(?:weak|strong|conditional)(?:ly)? recommend\w*|quality(?:-| )evidence|"
    r"(?:no|without|lacks?|limited|little|inadequate|heterogeneous|insufficient|absent) "
    r"(?:comparative |human |randomized |clinical |direct |high-quality |frostbite-specific )*"
    r"(?:studies|study|trials?|evidence|data|validation|comparison)|"
    r"not (?:been )?(?:evaluated|studied|established|compared|validated|demonstrated|reconciled|"
    r"assessed|determined)|(?:remains?|is|are) (?:uncertain|unsettled|unclear|unknown|theoretical|"
    r"unresolved)|has not|have not|evidence (?:is|remains|for|does not|base)|based on (?:low|very low|"
    r"moderate)-quality|systematic review|retrospective|observational|animal (?:model|studies|trial)|"
    r"rat model|pig-foot|case series|expert opinion|panel'?s opinion)\b",
    re.IGNORECASE,
)
#: Evidence-limitation clauses (Raptor WP4, lesson L3-2026-09-22; repaired
#: 2026-09-23 after review). A clause saying what the EVIDENCE does not do —
#: "the sources reviewed for this chapter do not describe patient-level urgency
#: categories" — contains "do not" but instructs nothing.
#:
#: The heuristic is deliberately narrow, because a false match turns an
#: instruction into background (review repro: "Review the evidence and do not
#: provide antibiotics routinely." matched the first version):
#:
#: * the evidence noun must be the SUBJECT that OPENS a clause (after an
#:   optional discourse lead-in or coordinating conjunction), built only from
#:   closed lists of determiners, adjectives and post-modifiers — never "any
#:   words before do not";
#: * the verb must be one of describing, never of recommending: "guidelines do
#:   not recommend X" is guidance and is not matched;
#: * only that clause's own cues are set aside; every other clause of the
#:   sentence is classified on its own (imperatives after a population or
#:   condition lead-in included), and the sentence text is never edited.
_EVIDENCE_NOUN = (
    r"(?:sources?|evidence|literature|guidance|guidelines?|packet|stud(?:y|ies)|data|reviews?|"
    r"documents?|reports?|trials?|papers?|articles?|records?)"
)
_EVIDENCE_DETERMINER = r"(?:the|these|those|this|that|its|such|available|current|existing|published)"
_EVIDENCE_ADJECTIVE = (
    r"(?:available|current|existing|published|cited|reviewed|included|retrieved|comparative|randomi[sz]ed|"
    r"observational|primary|underlying|human|animal|clinical|authoritative|older|newer|recent|"
    r"systematic|controlled|prospective|retrospective)"
)
_EVIDENCE_POSTMODIFIER = (
    r"(?:reviewed|cited|retrieved|available|included|identified|examined)"
    r"(?:\s+(?:here|to date|so far|for (?:this|the) (?:chapter|topic|review|packet)|in (?:this|the) "
    r"(?:chapter|packet|review)))?"
)
_DESCRIBING_VERB = (
    r"(?:describe|establish|define|isolate|specify|provide|address|report|compare|quantify|state|identify|"
    r"include|offer|distinguish|separate|characteri[sz]e|detail|mention|examine|evaluate|assess|measure)\w*"
)
_CLAUSE_LEAD = (
    r"(?:(?:and|but|so|yet|however|moreover|nevertheless|overall|notably|currently|at present|to date|"
    r"in (?:addition|contrast|summary)|beyond [^,;:]{1,80}),?\s+)?"
)
#: A comma-bounded discourse adverb between "not" and the describing verb:
#: "the sources reviewed do not, however, define ..." (campaign 2026-09-28).
_INTERJECTION = r"(?:\s*,\s*(?:however|though|therefore|moreover|currently|yet)\s*,)?"
_EVIDENCE_LIMITATION_CLAUSE_RE = re.compile(
    rf"^\s*{_CLAUSE_LEAD}(?:{_EVIDENCE_DETERMINER}\s+)?(?:{_EVIDENCE_ADJECTIVE}\s+)?(?:[A-Za-z-]+\s+)?"
    rf"(?:{_EVIDENCE_ADJECTIVE}\s+)?{_EVIDENCE_NOUN}"
    rf"(?:\s+{_EVIDENCE_POSTMODIFIER})?\s+(?:do|does|did)\s+not{_INTERJECTION}\s+{_DESCRIBING_VERB}\b",
    re.IGNORECASE,
)
#: The object of a limitation may NAME a directive category without directing
#: anything: "the evidence does not specify the agent, dose, route, frequency,
#: maximum, or contraindications" (campaign 2026-09-28). Only these nouns, and
#: only in an object with no verb of its own; "... and nifedipine is
#: contraindicated" still falls back to the conservative class.
_OBJECT_NOUN_CUE_RE = re.compile(r"^contraindications?$", re.IGNORECASE)
_OBJECT_VERB_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being|should|must|may|might|can|could|will|would|shall|do|does|did|never|"
    r"avoid\w*|give|use)\b", re.IGNORECASE)
#: Clause boundaries: ; and :, and a comma before a coordinating conjunction.
_CLAUSE_BOUNDARY_RE = re.compile(r"[;:]|,(?=\s+(?:and|but|so|then|instead|yet)\b)", re.IGNORECASE)
#: A population or condition lead-in before an instruction: "in adults, give
#: …", "if oxygen is unavailable, descend …", "so evacuate …".
_DIRECTIVE_LEAD_RE = re.compile(
    r"^\s*(?:(?:and|but|so|then|instead|yet)\s+)?"
    r"(?:(?:in|for|among|with)\s+[^,;:]{1,60},\s*|(?:if|when|once|after|before|unless|while|where)\s+[^,;:]{1,80},\s*)?",
    re.IGNORECASE,
)


#: Words that open a DECLARATIVE clause. A clause beside an evidence
#: limitation that opens with anything else (after a conjunction or a
#: population/condition lead-in) may be an instruction the imperative list
#: does not know — "…; if oxygen is unavailable, descend immediately" — so the
#: sentence keeps its conservative pre-WP4 class rather than becoming
#: background.
_DECLARATIVE_OPENER_RE = re.compile(
    r"^(?:a|an|the|this|these|those|that|it|its|they|their|there|no|some|most|many|few|both|each|such|"
    r"which|who|whose|one|other|others|patients?|children|adults|people|clinicians|rescuers|\d)\b",
    re.IGNORECASE,
)


def _clauses(sentence: str) -> list[tuple[int, int]]:
    """(start, end) offsets of the sentence's clauses; the text is never edited."""
    spans, start = [], 0
    for m in _CLAUSE_BOUNDARY_RE.finditer(sentence):
        spans.append((start, m.start()))
        start = m.end()
    spans.append((start, len(sentence)))
    return [(a, b) for a, b in spans if sentence[a:b].strip()]


_BOLD_LABEL_RE = re.compile(r"^\*\*(.+?):\*\*\s*")
_HEADING_RE = re.compile(r"^(#{1,3})\s+(.*?)\s*$")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\*(])")

#: Sections that never carry guidance a reader acts on; skipped entirely.
SKIPPED_SECTIONS = frozenset({"references"})

#: Binding thresholds. `own_cs` = fraction of a claim's distinctive tokens
#: present in the sentence itself; `win_cs` = the same over the sentence plus
#: one neighbour (a claim often renders across two sentences); `ss` = fraction
#: of the sentence's own content tokens found in the claim. A neighbour may
#: strengthen a binding the sentence itself began; it may never supply one.
BOUND_OWN = 0.50
BOUND_OWN_WITH_WINDOW = 0.35
BOUND_WINDOW = 0.60
BOUND_SENTENCE_SIDE = 0.60
BOUND_SENTENCE_SIDE_MIN_OWN = 0.25
CANDIDATE_OWN = 0.30
CANDIDATE_SENTENCE_SIDE = 0.40
CANDIDATE_WINDOW = 0.50
#: A neighbour-driven candidate still needs the sentence itself to carry some
#: of the claim; otherwise the neighbour is the one rendering it.
CANDIDATE_WINDOW_MIN_OWN = 0.15
#: Tokens present in more than this fraction of the packet's claims say which
#: chapter this is, not which claim a sentence renders; they are not scored.
GENERIC_TOKEN_FRACTION = 0.12
GENERIC_TOKEN_MIN_CLAIMS = 3
#: Provenance and reporting words: they say WHO said something, never what.
PROVENANCE_TOKENS = frozenset({
    "wms", "aba", "guideline", "guidelines", "label", "labels", "labeled", "states", "state",
    "describes", "describe", "recommends", "recommended", "recommendation", "recommendations",
    "current", "typical", "typically", "protocol", "protocols", "suggests", "permits", "also",
    "final", "cited", "reports", "reported", "panel",
})


class CoverageStatus(str, Enum):
    BOUND = "bound"
    CANDIDATE_BINDING = "candidate_binding"
    UNBOUND_ACTIVE_RECOMMENDATION = "unbound_active_recommendation"
    BACKGROUND = "background"
    UNCERTAIN = "uncertain"
    #: A recorded physician statement (`wmed.publication.physician_statements`),
    #: reproduced verbatim with its label. Reported, never counted as unbound.
    PHYSICIAN_JUDGEMENT = "physician_judgement"


class CoverageFinding(BaseModel):
    section: str
    sentence: str
    status: CoverageStatus
    cues: list[str] = Field(default_factory=list)
    best_claim_id: str | None = None
    best_claim_text: str | None = None
    #: Fraction of the claim's distinctive tokens in the sentence itself.
    claim_side: float = 0.0
    #: The same over the sentence plus its immediate neighbours.
    window_side: float = 0.0
    #: Fraction of the sentence's content tokens found in the claim.
    sentence_side: float = 0.0

    def describe(self) -> str:
        head = f"[{self.status.value}] {self.section}: {self.sentence[:160]}"
        if self.best_claim_id:
            head += (
                f"  (best {self.best_claim_id}: claim {self.claim_side:.2f}, window {self.window_side:.2f}, "
                f"sentence {self.sentence_side:.2f})"
            )
        return head


class CoverageReport(BaseModel):
    sentences: int = 0
    findings: list[CoverageFinding] = Field(default_factory=list)

    def by_status(self, status: CoverageStatus) -> list[CoverageFinding]:
        return [f for f in self.findings if f.status is status]

    @property
    def unbound(self) -> list[CoverageFinding]:
        return self.by_status(CoverageStatus.UNBOUND_ACTIVE_RECOMMENDATION)

    @property
    def candidates(self) -> list[CoverageFinding]:
        return self.by_status(CoverageStatus.CANDIDATE_BINDING)

    @property
    def uncertain(self) -> list[CoverageFinding]:
        return self.by_status(CoverageStatus.UNCERTAIN)

    @property
    def physician_judgement(self) -> list[CoverageFinding]:
        return self.by_status(CoverageStatus.PHYSICIAN_JUDGEMENT)

    @property
    def counts(self) -> dict[str, int]:
        return {s.value: len(self.by_status(s)) for s in CoverageStatus}

    @property
    def ok(self) -> bool:
        """No unbound active recommendation. Candidates and uncertain
        sentences are reported for a human, not counted against the draft."""
        return not self.unbound


# ---------------------------------------------------------------- sentences


def _clean(text: str) -> str:
    text = _CITATION_RE.sub("", text)
    text = _BOLD_LABEL_RE.sub("", text.strip())
    return " ".join(text.replace("**", "").split())


def body_sentences(markdown: str) -> list[tuple[str, str]]:
    """(section, sentence) for every prose sentence of the body, in order.
    Headings, tables, code fences and the References section are skipped;
    list bullets are sentences; bold bullet labels are dropped."""
    out: list[tuple[str, str]] = []
    section = "(preamble)"
    skip = False
    in_fence = False
    for raw in markdown.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not line:
            continue
        m = _HEADING_RE.match(line)
        if m:
            title = m.group(2)
            if len(m.group(1)) <= 2:
                section = title
            else:
                section = f"{section.split(' / ')[0]} / {title}"
            skip = section.split(" / ")[0].lower() in SKIPPED_SECTIONS
            continue
        if skip or line.startswith("|"):
            continue
        line = re.sub(r"^[-*+]\s+", "", line)
        line = re.sub(r"^\d+\.\s+", "", line)
        line = _CITATION_RE.sub("", line)
        for part in _SENTENCE_SPLIT.split(line):
            s = _clean(part)
            if len(s.split()) >= 4:
                out.append((section, s))
    return out


def _classify_whole(sentence: str) -> tuple[bool, bool, list[str], str | None]:
    """(strong, imperative, directive cues, imperative opener) of one span."""
    cues = sorted({m.group(0).lower() for m in _DIRECTIVE_RE.finditer(sentence)})
    opener = _IMPERATIVE_RE.match(sentence)
    return bool(_STRONG_RE.search(sentence)), opener is not None, cues, (
        opener.group(0).split()[0].lower() if opener else None
    )


def classify_sentence_baseline(sentence: str) -> tuple[str, list[str]]:
    """The classification before WP4, unchanged: used for every sentence
    without an evidence-limitation clause and as the conservative fallback."""
    strong, imperative, cues, _ = _classify_whole(sentence)
    meta = bool(_META_EVIDENCE_RE.search(sentence))
    if imperative:
        cues.append("imperative:" + sentence.split()[0].lower())
    if strong or imperative:
        return "active", cues
    if cues:
        return ("uncertain" if meta else "active"), cues
    return "background", cues


def _directive_in_object(rest: str) -> bool:
    """Whether the text after an evidence limitation's verb carries a
    directive cue — other than a directive-category noun named as the
    object of a verbless object phrase (_OBJECT_NOUN_CUE_RE)."""
    found = [m.group(0) for r in (_DIRECTIVE_RE, _STRONG_RE) for m in r.finditer(rest)]
    if not found:
        return False
    return not (all(_OBJECT_NOUN_CUE_RE.match(c) for c in found) and not _OBJECT_VERB_RE.search(rest))


def classify_sentence(sentence: str) -> tuple[str, list[str]]:
    """'active' | 'uncertain' | 'background', with the cues that decided it."""
    spans = _clauses(sentence)
    limitations = [(a, b) for a, b in spans if _EVIDENCE_LIMITATION_CLAUSE_RE.match(sentence[a:b])]
    if not limitations:
        return classify_sentence_baseline(sentence)
    # Each remaining clause is read on its own; the limitation clauses'
    # own "do not" is the only cue set aside.
    strong = imperative = False
    cues: list[str] = []
    for a, b in spans:
        clause = sentence[a:b]
        if (a, b) in limitations:
            m = _EVIDENCE_LIMITATION_CLAUSE_RE.match(clause)
            if _directive_in_object(clause[m.end():]):
                # A directive word after the limitation ("... do not describe
                # dosing and nifedipine is contraindicated ...") cannot be told
                # apart from the evidence statement's object: stay conservative.
                return classify_sentence_baseline(sentence)
            cues.append(f"evidence-limitation[{a}:{a + m.end()}]:{clause[: m.end()].strip().lower()}")
            continue
        c_strong, _, c_cues, _ = _classify_whole(clause)
        lead = _DIRECTIVE_LEAD_RE.match(clause)
        rest = clause[lead.end():].strip() if lead else clause.strip()
        opener = _IMPERATIVE_RE.match(rest)
        if opener is None and not _DECLARATIVE_OPENER_RE.match(rest):
            # Cannot show this clause is declarative: keep the conservative
            # class the sentence had before WP4.
            return classify_sentence_baseline(sentence)
        strong = strong or c_strong
        if opener is not None:
            imperative = True
            cues.append(f"imperative:{opener.group(0).split()[0].lower()}")
        cues.extend(c_cues)
    directive = any(not c.startswith(("evidence-limitation", "imperative")) for c in cues)
    if strong or imperative:
        return "active", cues
    if directive:
        return "uncertain", cues  # a weak directive beside evidence commentary
    return "background", cues


# ------------------------------------------------------------------ binding


def _stem(tok: str) -> str:
    """Crude suffix stripping so "thawing" meets "thaw" and "actively" meets
    "active". A heuristic for an audit, not a lexicon."""
    if len(tok) <= 4 or tok[0].isdigit():
        return tok
    for suf in ("ing", "ies", "ed", "es", "ly", "s"):
        if tok.endswith(suf) and len(tok) - len(suf) >= 4:
            tok = tok[: -len(suf)] + ("y" if suf == "ies" else "")
            break
    if len(tok) > 6 and tok.endswith("e"):
        tok = tok[:-1]
    return tok


def _stems(text: str) -> set[str]:
    """Stems for binding, with sentence punctuation removed first.

    ``semantics._WORD_RE`` deliberately admits ``.`` so that decimals and
    abbreviations survive tokenization ("0.5", "e.g."). The side effect is
    that a claim's LAST word keeps the full stop — 143 of this packet's 163
    claims carried one — and ``symptoms.`` can never meet ``symptom-directed``
    in the body. The token is not merely lost: it still sits in the claim's
    distinctive set, inflating the denominator that ``_frac`` divides by. So
    the audit both fails to see a real match and marks the claim harder to
    satisfy for having a final word at all.

    Stripped only here, for this audit's own comparison. Tokens beginning
    with a digit are left alone so "0.5" and "37.5" are untouched, and the
    shared tokenizer — which several other modules depend on — is unchanged.
    """
    return {_stem(t[0].isdigit() and t or t.rstrip(".")) for t in _tokens(text)}


def _claim_texts(packet: EvidencePacket) -> list[tuple[str, str]]:
    """The claims an ACTIVE RECOMMENDATION may be bound to.

    Mechanistic claims are deliberately excluded. This audit asks one
    question — does this piece of active guidance have a claim behind it —
    and ``wmed.publication.mechanism.validate_mechanistic_claims`` enforces
    the rule that makes the answer never "a mechanistic one": mechanism
    explains, it never prescribes. A mechanistic claim therefore cannot
    legitimately ground a recommendation, and including them did two kinds
    of harm on the first packet that actually carried any (frostbite,
    2026-09-08):

    * it let one become a sentence's BEST match — a differential-diagnosis
      sentence matched an iloprost mechanism claim at 0.12 and displaced the
      compartment-syndrome claim that genuinely supported it;
    * worse, it moved the generic-token cutoff, which scales with the size
      of this pool. Twenty-one mechanism claims discussing rewarming pushed
      the stem ``rewarm`` over that cutoff, so it was struck from BOTH sides
      of the comparison — and an analgesia recommendation that had shared
      exactly that word with its claim dropped from 0.333 to 0.25 and fell
      out of CANDIDATE_BINDING into UNBOUND. Nothing about the evidence had
      changed. The more the packet said about rewarming, the less credit a
      rewarming recommendation received.

    Background and mechanism prose needs no binding, so nothing legitimate
    loses support by their exclusion.
    """
    out = [(c.id, c.claim) for c in packet.claims]
    out += [(n.claim_id, n.statement) for n in packet.numeric_claims]
    return out


def generic_tokens(claim_stems: dict[str, set[str]]) -> set[str]:
    if not claim_stems:
        return set()
    counts: dict[str, int] = {}
    for toks in claim_stems.values():
        for t in toks:
            counts[t] = counts.get(t, 0) + 1
    # A small packet has no statistics: a token needs to recur in several
    # claims before it can be called generic, whatever the fraction says.
    cutoff = max(GENERIC_TOKEN_FRACTION * len(claim_stems), GENERIC_TOKEN_MIN_CLAIMS)
    return {t for t, n in counts.items() if n > cutoff} | {_stem(t) for t in PROVENANCE_TOKENS}


def _frac(part: set[str], whole: set[str]) -> float:
    return len(part & whole) / len(whole) if whole else 0.0


def audit_recommendation_coverage(
    packet: EvidencePacket, markdown: str, physician_statements: Sequence[str] = ()
) -> CoverageReport:
    """Classify every body sentence; bind the active ones to packet claims.

    `physician_statements` are the topic's recorded physician statements
    (`wmed.publication.physician_statements`). A sentence that is exactly one of
    them, label included, is PHYSICIAN_JUDGEMENT; nothing else is affected."""
    from wmed.publication.physician_statements import matches as _is_statement

    sents = body_sentences(markdown)
    report = CoverageReport(sentences=len(sents))
    claims = _claim_texts(packet)
    raw_claim_stems = {cid: _stems(text) for cid, text in claims}
    generic = generic_tokens(raw_claim_stems)
    claim_stems = {cid: toks - generic for cid, toks in raw_claim_stems.items()}
    plain = [s for _, s in sents]
    claim_anchors = {cid: {_stem(a) for a in anchors(text, plain)} for cid, text in claims}
    sent_stems = [_stems(s) - generic for s in plain]

    for i, (section, sentence) in enumerate(sents):
        if physician_statements and _is_statement(sentence, physician_statements):
            report.findings.append(
                CoverageFinding(section=section, sentence=sentence, status=CoverageStatus.PHYSICIAN_JUDGEMENT)
            )
            continue
        kind, cues = classify_sentence(sentence)
        if kind == "background":
            report.findings.append(CoverageFinding(section=section, sentence=sentence, status=CoverageStatus.BACKGROUND))
            continue
        own = sent_stems[i]
        neighbours = set()
        if i > 0:
            neighbours |= sent_stems[i - 1]
        if i + 1 < len(sents):
            neighbours |= sent_stems[i + 1]
        window = own | neighbours
        best = None  # (rank, own_cs, win_cs, ss, cid, text)
        for cid, text in claims:
            ct = claim_stems[cid]
            if not ct:
                continue
            own_cs, win_cs, ss = _frac(own, ct), _frac(window, ct), _frac(ct, own)
            rank = (max(own_cs, ss), own_cs, ss, win_cs)
            if best is None or rank > best[0]:
                best = (rank, own_cs, win_cs, ss, cid, text)
        if best is None:
            own_cs = win_cs = ss = 0.0
            cid = text = None
        else:
            _, own_cs, win_cs, ss, cid, text = best
        anchored = cid is not None and (not claim_anchors[cid] or bool(claim_anchors[cid] & window))
        if cid is not None and (
            (own_cs >= BOUND_OWN and anchored)
            or (own_cs >= BOUND_OWN_WITH_WINDOW and win_cs >= BOUND_WINDOW and anchored)
            or (ss >= BOUND_SENTENCE_SIDE and own_cs >= BOUND_SENTENCE_SIDE_MIN_OWN)
        ):
            status = CoverageStatus.BOUND
        elif cid is not None and (
            own_cs >= CANDIDATE_OWN
            or ss >= CANDIDATE_SENTENCE_SIDE
            or (win_cs >= CANDIDATE_WINDOW and own_cs >= CANDIDATE_WINDOW_MIN_OWN)
        ):
            status = CoverageStatus.CANDIDATE_BINDING
        elif kind == "uncertain":
            status = CoverageStatus.UNCERTAIN
        else:
            status = CoverageStatus.UNBOUND_ACTIVE_RECOMMENDATION
        if kind == "uncertain" and status is CoverageStatus.CANDIDATE_BINDING:
            status = CoverageStatus.UNCERTAIN
        report.findings.append(
            CoverageFinding(
                section=section, sentence=sentence, status=status, cues=cues,
                best_claim_id=cid, best_claim_text=text,
                claim_side=round(own_cs, 3), window_side=round(win_cs, 3), sentence_side=round(ss, 3),
            )
        )
    return report
