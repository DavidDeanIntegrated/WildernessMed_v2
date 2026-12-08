"""Semantic preservation for actionable clinical claims (David, 2026-08-28).

The Phase F style upgrade made the prose better and, in the same pass, broke
two guideline criteria. Both failures were of one kind: the *meaning* of an
actionable claim changed while every individual word stayed defensible.

    packet: "may be used when descent is delayed OR oxygen is unavailable"
    draft:  "may be used when descent is delayed AND oxygen is unavailable"

    packet: prophylaxis for MODERATE-to-HIGH risk ascent
    draft:  prophylaxis for LOW-to-MODERATE risk ascent

Neither is a wrong number, so numeric verification does not see it. Neither is
an uncited claim, so citation checking does not see it. Both were caught by an
LLM verifier — at roughly $0.6 a pass, after a $0.7 draft, and only because it
happened to look. This module catches that class deterministically, at draft
time, for nothing.

Scope is deliberately narrow: HIGH-RISK, ACTIONABLE claims only — every
`NumericClaim`, plus `Claim`s in the treatment, prevention and evacuation
categories. Those are the sentences where a changed meaning changes what
somebody does to a patient. Explanatory prose is out of scope; that is the
verifier's job and it should stay that way.

The method is a semantic fingerprint. Extract, from the packet's own wording,
the features that carry clinical force — logical connectives, modality,
negation, risk stratum, population, route — then find the draft sentence that
renders that claim and compare. Any comparison needs a match, and matching is
the weak point, so it is deliberately conservative: no match, no finding.
Silence here means "not checked", never "verified", which is why this module
NARROWS a gate and never opens one.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from wmed.models.evidence import Claim, ClaimCategory, EvidencePacket, NumericClaim

#: Claim categories whose wording changes what a clinician does.
ACTIONABLE_CATEGORIES = frozenset(
    {ClaimCategory.TREATMENT, ClaimCategory.PREVENTION, ClaimCategory.EVACUATION}
)

# Modality, ordered weakest to strongest. Escalating a "may consider" into a
# "must" invents a mandate the evidence does not carry; de-escalating a "should"
# into a "may" quietly withdraws one.
# Patterns, not bare words: "is recommended" and "intravenously" are how these
# actually appear, and `\brecommend\b` matches neither. Inflection is the rule
# in clinical prose, so every stem ends open.
_MODALITY_LEVELS = (
    (r"may\b", 1), (r"might\b", 1), (r"can\b", 1), (r"consider\w*", 1), (r"option\w*", 1),
    (r"suggest\w*", 2), (r"reasonable\b", 2),
    (r"recommend\w*", 3), (r"should\b", 3), (r"indicat\w*", 3),
    (r"must\b", 4), (r"always\b", 4), (r"never\b", 4), (r"requir\w*", 4), (r"mandator\w*", 4),
)

_RISK_STRATA = ("low", "moderate", "high", "very high")

# "no more than 500 m/day" carries the same restriction as "should not increase
# by more than 500 m/day". Missing the bare "no" made the checker report a lost
# negation that was there all along, in different words. Likewise "X is
# unavailable" restates "X cannot be achieved / obtained" (2026-09-07: a
# faithful summary line was rejected twice, and a full writer retry spent, for
# that lexical gap alone).
_NEGATION_RE = re.compile(
    r"\b(?:not|no|never|neither|nor|avoid\w*|contraindicat\w*|unnecessary|"
    r"without|insufficient|cannot|lacks?|absent|fails?|unable|precludes?|"
    r"unavailab\w*|unachievable|unobtainable|impossible)\b",
    re.IGNORECASE,
)
_ROUTES = (
    (r"oral\w*", "oral"), (r"po\b", "oral"),
    (r"intramuscular\w*", "intramuscular"), (r"im\b", "intramuscular"),
    (r"intravenous\w*", "intravenous"), (r"iv\b", "intravenous"),
    (r"sublingual\w*", "sublingual"), (r"inhal\w*", "inhaled"),
    (r"nebuli[sz]\w*", "nebulized"), (r"rectal\w*", "rectal"),
    (r"subcutaneous\w*", "subcutaneous"),
)

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n")
_CITATION_RE = re.compile(r"\[@[a-z0-9][a-z0-9-]*\]")
_WORD_RE = re.compile(r"[a-z0-9.]+")

# Words too common to help identify which sentence renders which claim.
_STOPWORDS = frozenset({
    "the", "a", "an", "and", "or", "of", "to", "in", "for", "with", "at", "on",
    "is", "are", "be", "may", "can", "should", "must", "not", "if", "when",
    "as", "by", "from", "that", "this", "these", "those", "it", "its", "their",
})


class SemanticFinding(BaseModel):
    claim_id: str
    kind: str
    detail: str
    packet_text: str
    draft_text: str

    @property
    def is_critical(self) -> bool:
        """Only reversals that REMOVE a restriction gate publication.

        A draft that adds a caveat the packet did not state is usually being
        careful, not wrong, so `negation_added` is advisory. Turning an OR into
        an AND, or dropping a "should not", withholds or permits treatment
        against the source — those block.
        """
        return self.kind in ("connective_narrowed", "negation_lost")


class SemanticReport(BaseModel):
    checked: int = 0
    matched: int = 0
    unmatched_claim_ids: list[str] = Field(default_factory=list)
    findings: list[SemanticFinding] = Field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.findings

    @property
    def critical(self) -> list[SemanticFinding]:
        return [f for f in self.findings if f.is_critical]


def _normalize(text: str) -> str:
    return _CITATION_RE.sub("", text).lower()


def _tokens(text: str) -> set[str]:
    return {w for w in _WORD_RE.findall(_normalize(text)) if w not in _STOPWORDS and len(w) > 2}


def modality(text: str) -> int:
    """Strongest modal force present; 0 when the text is purely descriptive."""
    low = _normalize(text)
    return max((lvl for pat, lvl in _MODALITY_LEVELS if re.search(rf"\b{pat}", low)), default=0)


def connectives(text: str) -> set[str]:
    low = _normalize(text)
    found = set()
    if re.search(r"\bor\b", low):
        found.add("or")
    if re.search(r"\band\b", low):
        found.add("and")
    return found


def risk_strata(text: str) -> set[str]:
    low = _normalize(text)
    return {s for s in _RISK_STRATA if re.search(rf"\b{s}[- ]risk\b", low)}


def routes(text: str) -> set[str]:
    low = _normalize(text)
    return {name for pat, name in _ROUTES if re.search(rf"\b{pat}", low)}


def has_negation(text: str) -> bool:
    return bool(_NEGATION_RE.search(_normalize(text)))


def draft_sentences(markdown: str) -> list[str]:
    body = markdown.split("## References")[0]
    out: list[str] = []
    for raw in _SENTENCE_SPLIT.split(body):
        s = raw.strip().lstrip("-*+ ").strip()
        if len(s.split()) >= 4 and not s.startswith("#"):
            out.append(s)
    return out


#: A packet claim usually renders across more than one sentence. Comparing
#: against a single sentence made the checker announce that negations and
#: alternatives had been dropped when they were simply in the next sentence —
#: 14 "critical" findings on the first real draft, almost all spurious. A gate
#: that noisy is worse than no gate, so matching assembles a WINDOW.
WINDOW_RADIUS = 2

#: Below this, the window is not confidently rendering the claim and nothing is
#: reported. Silence means "not checked", never "verified".
MIN_OVERLAP = 0.34

#: Reversal findings (connective, negation) are only trustworthy when the
#: window clearly covers the claim; a partial match reverses too easily.
STRONG_OVERLAP = 0.55


def _overlap(target: set[str], text: str) -> float:
    toks = _tokens(text)
    return len(target & toks) / len(target) if target and toks else 0.0


def anchors(claim_text: str, sentences: list[str], limit: int = 4) -> set[str]:
    """The claim's most DISTINCTIVE tokens — drug names, numbers, syndromes.

    Overall word overlap is not enough to identify which passage renders a
    clinical claim: "acetazolamide 250 mg every 12 h" shares most of its
    vocabulary with every other dosing sentence in the chapter, and on the
    first real draft that produced matches as wrong as a tadalafil sentence
    compared against a dexamethasone claim. Anchors are the rare tokens; a
    window that lacks them is not rendering this claim, whatever its overlap.
    """
    target = _tokens(claim_text)
    if not target or not sentences:
        return set()
    freq = {tok: sum(1 for s in sentences if tok in _tokens(s)) for tok in target}
    # Rarest first; a token appearing almost everywhere anchors nothing.
    ranked = sorted(freq.items(), key=lambda kv: (kv[1], -len(kv[0])))
    ceiling = max(1, len(sentences) // 4)
    return {tok for tok, f in ranked[:limit] if f <= ceiling}


def _anchors_present(anchor_set: set[str], text: str) -> bool:
    if not anchor_set:
        return False  # nothing distinctive to key on: refuse to claim a match
    present = anchor_set & _tokens(text)
    needed = len(anchor_set) if len(anchor_set) <= 2 else len(anchor_set) - 1
    return len(present) >= needed


def best_match(
    claim_text: str, sentences: list[str], min_overlap: float = MIN_OVERLAP
) -> str | None:
    """The passage of the draft most likely to be rendering this claim.

    Finds the best single sentence, then grows a window over its neighbours
    while they keep adding claim vocabulary — so a criterion split across two
    sentences is compared as the reader meets it, not as the splitter left it.
    """
    window, _ = match_window(claim_text, sentences, min_overlap)
    return window


def match_window(
    claim_text: str, sentences: list[str], min_overlap: float = MIN_OVERLAP
) -> tuple[str | None, float]:
    text, score, _ = match_window_detail(claim_text, sentences, min_overlap)
    return text, score


def match_window_detail(
    claim_text: str, sentences: list[str], min_overlap: float = MIN_OVERLAP
) -> tuple[str | None, float, str]:
    """``(window, score, centre_sentence)``.

    The window is grown to maximize CLAIM-VOCABULARY overlap, so it can pull
    in a neighbour that shares wording but makes its own separate statement.
    That is right for judging whether the chapter renders the claim, and
    wrong for judging whether the chapter NEGATES it: a neighbouring "do not
    exceed 16 mg" then reads as a negation of a claim about something else
    (backlog item 33). The centre sentence — the single sentence that
    actually renders the claim — is returned so a reversal check can be made
    on it alone.
    """
    target = _tokens(claim_text)
    if not target or not sentences:
        return None, 0.0, ""
    scores = [_overlap(target, s) for s in sentences]
    centre = max(range(len(sentences)), key=lambda i: scores[i])
    if scores[centre] <= 0:
        return None, 0.0, ""

    anchor_set = anchors(claim_text, sentences)
    lo = hi = centre
    best_text, best_score = sentences[centre], scores[centre]
    for _ in range(WINDOW_RADIUS):
        candidates = []
        if lo > 0:
            candidates.append(("lo", " ".join(sentences[lo - 1 : hi + 1])))
        if hi + 1 < len(sentences):
            candidates.append(("hi", " ".join(sentences[lo : hi + 2])))
        grown = False
        for side, text in candidates:
            score = _overlap(target, text)
            if score > best_score + 1e-9:
                best_text, best_score = text, score
                if side == "lo":
                    lo -= 1
                else:
                    hi += 1
                grown = True
                break
        if not grown:
            break
    if best_score < min_overlap or not _anchors_present(anchor_set, best_text):
        return None, best_score, sentences[centre]
    return best_text, best_score, sentences[centre]


def negation_survives_anywhere(
    claim_text: str, sentences: list[str], anchor_set: set[str] | None = None
) -> bool:
    """Does ANY part of the chapter that talks about this claim negate it?

    A window-scoped negation check is unreliable and was wrong on the first
    real draft: the packet claim "descent is effective ... a person with HACE
    should not descend alone" renders in the field summary, the evacuation
    section and the pearls, so the matched window carried the first clause and
    the negation lived three sections away. Scope the check to the document.
    """
    if anchor_set is None:
        # Key on the NEGATED CLAUSE, not the whole claim. "Descent is effective
        # for any degree of AMS or HACE ...; a person with HACE should not
        # descend alone" anchors on "effective"/"indicated", which appear
        # nowhere near the four places the chapter says "must not descend
        # alone". The restriction is what has to survive, so the restriction is
        # what we look for.
        clauses = [c for c in re.split(r"[;,]| and | but ", claim_text) if has_negation(c)]
        anchor_set = anchors(" ".join(clauses) or claim_text, sentences)
    if not anchor_set:
        return True  # nothing to key on; assume preserved rather than accuse
    return any(has_negation(s) for s in sentences if anchor_set & _tokens(s))


def compare_semantics(
    claim_id: str,
    packet_text: str,
    draft_text: str,
    confident: bool = True,
    centre_text: str | None = None,
) -> list[SemanticFinding]:
    """Compare one claim's wording against the passage that renders it.

    ``confident`` reflects how completely the matched passage covers the claim.
    Reversal findings are suppressed when it is False: on a partial match,
    "the negation is missing" usually means "the rest of the sentence is
    elsewhere", and a false accusation about a clinical claim is worse than a
    missed one — the adversarial verifier is still downstream.
    """
    findings: list[SemanticFinding] = []

    def add(kind: str, detail: str) -> None:
        findings.append(
            SemanticFinding(
                claim_id=claim_id, kind=kind, detail=detail,
                packet_text=packet_text[:300], draft_text=draft_text[:300],
            )
        )

    p_conn, d_conn = connectives(packet_text), connectives(draft_text)
    # The failure that motivated this module: alternatives become requirements.
    if confident and "or" in p_conn and "or" not in d_conn and "and" in d_conn:
        add(
            "connective_narrowed",
            "the packet joins these criteria with OR (either suffices); the draft "
            "joins them with AND, which withholds the intervention from patients "
            "the source includes",
        )

    p_neg = has_negation(packet_text)
    # A LOST negation is judged on the whole window: the chapter may express
    # it in the next sentence and still have expressed it. An ADDED negation
    # is judged on the CENTRE sentence only — the one that renders this claim
    # — because a neighbour's own qualifier is a statement about something
    # else, and reading it as a reversal was the recurring false advisory
    # (item 33). When no centre is supplied the behaviour is unchanged.
    d_neg_window = has_negation(draft_text)
    d_neg_centre = has_negation(centre_text if centre_text is not None else draft_text)
    if not confident:
        p_neg = d_neg_window = d_neg_centre = False
    if p_neg and not d_neg_window:
        add("negation_lost", "the packet states this negatively; the draft does not")
    elif d_neg_centre and not p_neg:
        add("negation_added", "the draft negates a claim the packet states positively")

    p_mod, d_mod = modality(packet_text), modality(draft_text)
    if p_mod and d_mod and d_mod > p_mod:
        add("modality_escalated", f"recommendation strength raised ({p_mod} -> {d_mod})")
    elif p_mod and d_mod and d_mod < p_mod:
        add("modality_weakened", f"recommendation strength lowered ({p_mod} -> {d_mod})")

    p_risk, d_risk = risk_strata(packet_text), risk_strata(draft_text)
    if p_risk and d_risk and p_risk != d_risk:
        add(
            "population_altered",
            f"risk stratum changed ({', '.join(sorted(p_risk))} -> "
            f"{', '.join(sorted(d_risk))}); this changes who the recommendation covers",
        )

    p_route, d_route = routes(packet_text), routes(draft_text)
    if p_route and d_route and not (p_route & d_route):
        add(
            "route_altered",
            f"route changed ({', '.join(sorted(p_route))} -> {', '.join(sorted(d_route))})",
        )
    return findings


def actionable_claims(packet: EvidencePacket) -> list[tuple[str, str]]:
    """(claim_id, authoritative wording) for every high-risk actionable claim."""
    out: list[tuple[str, str]] = []
    for nc in packet.numeric_claims:
        assert isinstance(nc, NumericClaim)
        out.append((nc.claim_id, nc.statement))
    for c in packet.claims:
        assert isinstance(c, Claim)
        if c.category in ACTIONABLE_CATEGORIES:
            out.append((c.id, c.claim))
    return out


def check_semantic_preservation(packet: EvidencePacket, draft_markdown: str) -> SemanticReport:
    """Deterministic check that the draft preserves what actionable claims MEAN.

    A claim with no matching draft sentence is reported as unmatched, not as a
    violation: the chapter is not obliged to render every packet claim, and a
    confident accusation from a weak match would be worse than silence.
    """
    sentences = draft_sentences(draft_markdown)
    report = SemanticReport()
    for claim_id, packet_text in actionable_claims(packet):
        report.checked += 1
        match, score, centre = match_window_detail(packet_text, sentences)
        if match is None:
            report.unmatched_claim_ids.append(claim_id)
            continue
        report.matched += 1
        findings = compare_semantics(
            claim_id, packet_text, match, confident=score >= STRONG_OVERLAP, centre_text=centre
        )
        # A lost negation is only real if the chapter negates it NOWHERE.
        if any(f.kind == "negation_lost" for f in findings) and negation_survives_anywhere(
            packet_text, sentences
        ):
            findings = [f for f in findings if f.kind != "negation_lost"]
        report.findings.extend(findings)
    return report
