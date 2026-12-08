"""Continuation interpretation shared by both continuation readers (Stage A, 2026-10-11).

Two readers decide whether text after a dose continues it, and their SCANS stay separate by design:

- **legacy run scan**: `strict_gate.following_frequency`. Sentence runs (`numeric_strict.units_of`), both
  directions, `_REPEAT_VOCAB` judging, one pure-repetition step past a blank line. It is the only reader with
  structural checks off, and must reproduce its verdicts exactly there (Stage A contract).
- **enhanced block scan**: `structural_checks._continuation`. Markdown blocks, forward only, admission by
  `instruction_like`, attribution rules C0-C9, per-claim agreement on the claim's frequency field.

Their segmentation, scan direction, admission vocabulary, other-drug crossing and claim comparison differ. Merging
the scans would change disabled-mode verdicts, which the contract forbids (Stage A REPORT, "Step 2").

What they share lives here, once: continuation admission, action ownership (`action_of`, `is_assessment`,
`medication_part`, `assessment_only` for the legacy reader's R8 window), and the claim-side helpers (`claim_hours`,
`claim_ranges`, `ranges`). `structural_checks` and `strict_gate` keep their old private names as aliases. Moved
verbatim from `structural_checks.py` at `74f033e4`; no behaviour change.
"""

from __future__ import annotations

import re

#: A continuation INSTRUCTION opens with repetition wording (cycle 1, 2026-10-10). Conditional continuations
#: ("If symptoms have not resolved ..., daily dosing may be continued") are deliberately not read.
_CONTINUATION_START_RE = re.compile(
    r"^(?:repeat(?:ed)?|redose|re-dose|then|thereafter|continue[ds]?|every|each|q\s*\d|once|twice|thrice|"
    r"three\s+times|four\s+times)\b", re.IGNORECASE)


#: Words a pure frequency phrase may carry besides the frequency ("Every 6 hours until improvement").
_BENIGN = frozenset(["repeat", "repeated", "redose", "dose", "doses", "the", "this", "same", "it", "then", "thereafter", "continue", "continued", "every", "each", "once", "twice", "thrice", "three", "four", "times", "daily", "a", "an", "per", "at", "hours", "hour", "h", "hr", "hrs", "minutes", "minute", "min", "days", "day", "until", "improvement", "improves", "improve", "resolve", "resolves", "resolved", "resolution", "symptoms", "persist", "persists", "as", "needed", "if", "while", "q", "bid", "tid", "qid", "qd", "od", "to", "or", "and"])
_DOSING_VERB_RE = re.compile(r"\b(?:repeat(?:ed|ing)?|redose|re-dose|give|given|administer(?:ed)?)\b", re.IGNORECASE)


_ALLOWED_EXTRA_RE = re.compile(
    r"\b(?:for\s+(?:\d+|one|two|three|four|five|seven|ten)\s+(?:days?|hours?|h|doses?|weeks?)|"
    r"as\s+needed|with\s+(?:food|meals)|orally|oral|po|iv|im|intravenous(?:ly)?|intramuscular(?:ly)?|"
    r"subcutaneous(?:ly)?|sc|by\s+mouth)\b", re.IGNORECASE)


#: Action ownership (closeout 2026-10-10). A continuation clause's ACTION and its OBJECT decide whether
#: it can continue a medication: "Repeat the dose", "Redose", "Repeat dexamethasone", "Repeat every 6 h"
#: (no object) can; "Repeat pulse oximetry", "Repeat blood pressure measurement", "Repeat the examination",
#: "Check glucose hourly" repeat an assessment and cannot. The word "repeat", list nesting and a drug name
#: elsewhere in the clause establish nothing by themselves.
_CLAUSE_VERBS = r"repeat|redose|re-dose|continue|give|administer|check|recheck|monitor|measure|reassess|assess|record|obtain"
_CLAUSE_SPLIT_RE = re.compile(rf"(?<=[.!?])\s+|\s*;\s*|,?\s+(?:and|then)\s+(?=(?:{_CLAUSE_VERBS})\b)|"
                              rf",\s+(?=(?:{_CLAUSE_VERBS})\b)", re.IGNORECASE)
#: Verbs whose object decides the action ("repeat X", "continue X").
_OBJECT_VERB_RE = re.compile(r"\b(?:repeat(?:ed|ing)?|continue[sd]?)\b", re.IGNORECASE)
#: Verbs that administer by themselves.
_ADMINISTER_RE = re.compile(r"\b(?:redose|re-dose|give|given|administer(?:ed)?)\b", re.IGNORECASE)
#: Verbs that may open an assessment ("Check glucose hourly", "Repeat pulse oximetry ...").
_ASSESS_VERB_RE = re.compile(r"^(?:check|recheck|monitor|measure|reassess|assess|record|obtain)\b", re.IGNORECASE)
_ASSESS_OPEN_RE = re.compile(r"^(?:repeat(?:ed)?|continue[sd]?|check|recheck|monitor|measure|reassess|assess|record|"
                             r"obtain)\b", re.IGNORECASE)
#: Where a verb's object ends: a frequency, a condition, a time or a number.
_OBJECT_END_RE = re.compile(r"\b(?:every|each|once|twice|thrice|daily|hourly|q|in|after|following|if|unless|until|as|"
                            r"while|when|for|at|up|to|before|during|with|x)\b|\d|[,(.]", re.IGNORECASE)
#: Object words that leave the medication as the thing repeated.
_DETERMINERS = frozenset(["the", "a", "an", "this", "that", "these", "those", "same", "it", "its", "them", "one",
                          "previous", "prior", "initial", "first", "last", "next", "another", "further", "additional"])
_DOSE_OBJECTS = frozenset(["dose", "doses", "dosing", "administration", "injection", "injections", "infusion", "bolus",
                           "boluses", "tablet", "tablets", "medication", "medications", "drug", "treatment", "regimen",
                           "orally", "oral", "po", "iv", "im", "intravenous", "intravenously", "intramuscular",
                           "intramuscularly", "subcutaneous", "subcutaneously", "sc"])
#: An ASSESSMENT clause is recognised by an allowlist, never by the absence of a medication signal (commit
#: security reviews of dfa361c8/e9e6feed/6ed73431: every signal list leaked - "reinject", "take it", "and the
#: same", a brand name, the drug coordinated into the object). After its verb, EVERY word must be an assessment
#: head or modifier, a frequency/function word or a number, with at least one head; a temporal "after each dose"
#: phrase is removed first. Anything else - the drug's name, "it", "same", an unknown verb - is not an assessment.
#: Analytes and "rate" are modifiers only: "repeat the glucose" or "repeat sodium bicarbonate" may be a medication.
_ASSESSMENT_HEADS = frozenset([
    "oximetry", "saturation", "saturations", "spo2", "sao2", "sats", "pressure", "pressures", "bp", "pulse", "pulses",
    "vitals", "signs", "observations", "obs", "measurement", "measurements", "examination", "examinations", "exam",
    "exams", "assessment", "assessments", "reassessment", "check", "checks", "monitoring", "temperature", "temperatures",
    "ecg", "ekg", "ultrasound", "imaging", "scan", "gcs", "labs", "test", "tests", "testing", "level", "levels",
    "auscultation", "inr", "radiograph", "x-ray", "count", "counts", "panel", "gas", "gases"])
_ASSESSMENT_MODIFIERS = frozenset([
    "blood", "arterial", "venous", "serum", "capillary", "refill", "oxygen", "vital", "heart", "respiratory", "rate",
    "neurologic", "neurological", "neuro", "mental", "status", "physical", "focused", "bedside", "full", "core",
    "rectal", "laboratory", "urine", "output", "weight", "glucose", "sodium", "potassium", "electrolyte", "electrolytes",
    "lactate", "coagulation", "fibrinogen", "platelet", "platelets", "patient", "patient's"])
_FREQUENCY_WORDS = frozenset([
    "every", "each", "q", "hourly", "daily", "hours", "hour", "h", "hr", "hrs", "min", "mins", "minute", "minutes",
    "once", "twice", "times", "per", "day", "days", "until", "for", "at", "least", "then", "thereafter", "and", "or",
    "the", "a", "an", "of", "to", "in", "during", "while", "stable", "improvement"])
#: A temporal phrase that names the dose without repeating it ("... every 15 minutes after each dose"): at
#: most one qualifier and one other word (a drug name) before "dose", never a coordinator ("after arrival and
#: dose every 2 hours", re-review of 7450cc21), and it must END the clause (differential fuzz: "after the dose
#: hourly" may state the dosing interval); "with the dose" is not one. Nothing may follow it in the clause but
#: a terminator: "after the dose, every 2 hours", "after the dose) hourly" and "after the dose?every 2 hours"
#: may state the dosing interval (commit security reviews of ecb3cf85 and af1aed79, merge review 2026-10-11).
_DOSE_TIME_RE = re.compile(r"\b(?:after|following|before)\s+(?:each|every|the|a|an)?\s*"
                           r"(?:(?:initial|first|loading|next|previous|prior|last|single|same|subsequent)\s+)?"
                           r"(?:(?!(?:and|or|then|plus|hourly|daily|nightly|weekly|monthly|every|each|once|twice)\b)[a-z]+\s+)?"
                           r"doses?\b(?=\s*[.!?;]?\s*$)",
                           re.IGNORECASE)
#: Noun phrases of the object: EVERY run of assessment vocabulary must end in an assessment head ("blood
#: glucose level", "oxygen saturation"), so a modifier that may be a medication (oxygen, potassium, glucose)
#: never rides on a neighbouring head through "and", "then", "to", "until" or a comma ("pulse oximetry and
#: oxygen", "SpO2 then potassium"; commit security reviews of e9e6feed and af1aed79, merge review 2026-10-11).
_GAS_SAMPLES = frozenset(["blood", "arterial", "venous", "capillary"])
_RATE_HEADS_RE = re.compile(r"\b(?:heart|respiratory|pulse)\s+rates?\b", re.IGNORECASE)


#: Routine typography of published chapters, mapped to ASCII before the allowlist's ASCII-only test (merge review
#: 2026-10-11): dashes in "every 15–30 minutes", a typographic apostrophe, non-breaking spaces, "SpO₂".
_TYPOGRAPHY = str.maketrans({"\u2013": "-", "\u2014": "-", "\u2212": "-", "\u2019": "'", "\u00a0": " ",
                             "\u202f": " ", "\u2009": " ", "\u2082": "2"})


def _strip_dose_time(m: re.Match) -> str:
    """Remove a temporal dose phrase, unless it carries a frequency itself ("after the bid dose", "after the prn
    dose"; commit security review of cc34648a): then it is kept, and its words fail the allowlist."""
    from wmed.publication.numeric_strict import frequencies_in, unrecognized_frequency

    span = m.group(0)
    return span if frequencies_in(span) or unrecognized_frequency(span) is not None else " "


def _is_assessment(first: str) -> bool:
    """Allowlist: an assessment verb whose whole remainder is assessment vocabulary, frequencies and numbers,
    every noun phrase of assessment vocabulary ending in an assessment head."""
    verb = _ASSESS_OPEN_RE.match(first)
    if verb is None:
        return False
    rest = _DOSE_TIME_RE.sub(_strip_dose_time, first[verb.end():].translate(_TYPOGRAPHY)).lower()
    if not rest.isascii():
        return False  # a word outside the allowlist's alphabet (commit security review of 02a578ca)
    words = {w for w in re.findall(r"[a-z0-9'-]+", rest) if not w[0].isdigit()}
    if not (words & _ASSESSMENT_HEADS and words <= _ASSESSMENT_HEADS | _ASSESSMENT_MODIFIERS | _FREQUENCY_WORDS):
        return False
    vocabulary = _ASSESSMENT_HEADS | _ASSESSMENT_MODIFIERS
    phrase: list[str] = []
    for token in re.findall(r"[a-z0-9'-]+|[^a-z0-9'\s-]", _RATE_HEADS_RE.sub(" pulse ", rest)) + ["."]:
        if token[0].isdigit() and re.search(r"[a-z]", token):
            return False  # a quantity glued to its unit ("4mg", "15l"; review of 02a578ca)
        if token in ("gas", "gases") and not (phrase and phrase[-1] in _GAS_SAMPLES):
            return False  # "oxygen gas" may be the medication; "blood gas" is a test (review of 02a578ca)
        if token in vocabulary:
            phrase.append(token)
            continue
        if phrase and phrase[-1] not in _ASSESSMENT_HEADS:
            return False  # a modifier with no head of its own
        phrase = []
    return True


def _action_of(clause: str, own_drug: str) -> str | None:
    """What a clause repeats: 'medication', 'assessment', 'unestablished' (neither established: "Repeat the
    irrigation", "Monitor SpO2 and reinject"), or None (not a continuation clause)."""
    first = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", clause.strip())
    first = re.sub(r"^[*_\s]+", "", first)
    if own_drug and first.lower().startswith(own_drug):
        first = first[len(own_drug):].lstrip(" :,-")
    if _is_assessment(first):
        return "assessment"
    if _ASSESS_VERB_RE.match(first):
        return "unestablished"  # an assessment verb with anything else in its clause
    if not _instruction_like(first, own_drug):
        return None
    verb = _OBJECT_VERB_RE.search(first)
    administer = _ADMINISTER_RE.search(first)
    if verb is None or (administer is not None and administer.start() < verb.start()):
        return "medication"  # redose / give / administer, or a pure frequency phrase
    rest = first[verb.end():]
    end = _OBJECT_END_RE.search(rest)
    words = set(re.findall(r"[a-z0-9-]+", (rest[:end.start()] if end else rest).lower()))
    words -= _DETERMINERS | set(re.findall(r"[a-z0-9-]+", own_drug))
    if not words or words <= _DOSE_OBJECTS:
        return "medication"
    return "unestablished"


def _clauses(text: str) -> list[tuple[int, int, bool]]:
    """[start, end) clause spans of a block (sentences, ';', a coordinated new verb), each with whether
    the NEXT clause continues the same sentence (a frequency stated later in a sentence may scope over an
    earlier verb: "Repeat the dose, check SpO2 and record BP every 2 hours")."""
    out, at = [], 0
    for m in _CLAUSE_SPLIT_RE.finditer(text):
        if m.start() > at:
            same = ";" not in m.group(0) and not (m.start() > 0 and text[m.start() - 1] in ".!?")
            out.append((at, m.start(), same))
        at = m.end()
    if at < len(text):
        out.append((at, len(text), False))
    return out


def _medication_part(text: str, own_drug: str) -> tuple[str, bool, str] | None:
    """The part of an admitted continuation block that can continue a medication, as
    (text, established_allowed, why). Assessment clauses are removed; their frequencies are not the
    medication's. None when nothing medication-like with a frequency remains (an assessment only).
    `established_allowed` is False when an action with a frequency is not established as the medication,
    or a frequency may scope over a medication clause and an assessment together."""
    from wmed.publication.numeric_strict import frequencies_in, unrecognized_frequency

    def has_freq(t: str) -> bool:
        return bool(frequencies_in(t)) or unrecognized_frequency(t) is not None

    spans = _clauses(text)
    kinds = [_action_of(text[a:b], own_drug) for a, b, _ in spans]
    if "assessment" not in kinds and "unestablished" not in kinds:
        return text, True, ""  # as before this rule: the whole block
    keep: list[str] = []
    allowed, why = True, ""
    pending = False  # this sentence holds a medication/unestablished clause with no frequency of its own
    for (a, b, same_next), kind in zip(spans, kinds, strict=True):
        clause = text[a:b]
        if kind == "assessment":
            if pending and has_freq(clause):
                keep.append(clause)  # "Repeat the dose and check BP every hour": scope not established
                allowed, why = False, "its frequency may belong to an assessment coordinated with it"
        else:
            if kind in ("medication", "unestablished", None) and not has_freq(clause):
                pending = pending or kind in ("medication", "unestablished")
            if kind == "unestablished" and has_freq(clause):
                allowed, why = False, "what the instruction repeats is not established as the medication"
            keep.append(clause)
        # `pending` is NOT reset at a sentence end (independent review of c453d13e): the sentence splitter also
        # splits after an abbreviation ("i.v., and check BP every 2 hours"), so a frequency anywhere later in the
        # block may scope back over a frequency-less medication clause; it stays not established.
    part = ". ".join(keep)
    if not part or not has_freq(part):
        return None
    return part, allowed, why


def _instruction_like(text: str, own_drug: str) -> bool:
    """Is this block a dose-continuation INSTRUCTION: it opens with repetition wording AND either names
    a dosing verb (repeat/redose/give/administer) or is a pure frequency phrase? (Review MEDIUM-3:
    "Continue neurologic checks every 2 hours" and "Every 24 hours, reassess" are not dosing.)"""
    first = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", text.strip())  # the list marker before the split ("2. Every")
    first = re.sub(r"^[*_\s]+", "", first)
    first = re.split(r"(?<=[.!?])\s+", first, maxsplit=1)[0]
    if own_drug and first.lower().startswith(own_drug):
        first = first[len(own_drug):].lstrip(" :,-")
    if not _CONTINUATION_START_RE.match(first):
        return False
    if _DOSING_VERB_RE.search(first):
        return True
    first = _ALLOWED_EXTRA_RE.sub(" ", first)  # routes, durations, "as needed" (review cycle 3)
    words = set(re.findall(r"[a-z]+", first.lower())) - set(re.findall(r"[a-z]+", own_drug))
    return words <= _BENIGN


_RANGE_RE = re.compile(r"\bevery\s+(\d+(?:\.\d+)?)\s*(?:to|-|–)\s*(\d+(?:\.\d+)?)\s*(h|hrs?|hours?|min(?:utes?)?)\b",
                       re.IGNORECASE)


def _ranges(text: str) -> set[tuple[float, float, str]]:
    return {(float(a), float(b), u.lower()[0]) for a, b, u in _RANGE_RE.findall(text or "")}


def _claim_hours(claim) -> list[float]:
    """The intervals a continuation is compared with: the claim's own frequency field only, and none when that
    field holds unread frequency wording (a claimed range aside, which `_claim_ranges` compares). The statement is
    never read here. It may give another drug's interval or a negated one, even as its only interval ("4 mg; do not
    repeat every 6 hours"); every narrower statement rule tried in the merge review leaked (commit security reviews
    of 196277c8, afe5fe4e and cc34648a). No interval means the comparison is unresolved."""
    from wmed.publication.numeric_strict import frequencies_in, unrecognized_frequency

    field = claim.frequency or ""
    if unrecognized_frequency(_RANGE_RE.sub(" ", field)) is not None:
        return []
    return [h for _, h, _ in frequencies_in(field)]


def _claim_ranges(claim) -> set[tuple[float, float, str]]:
    """The interval ranges of the claim's own frequency field; never the statement (see `_claim_hours`)."""
    return _ranges(claim.frequency or "")


_BACKREF_RE = re.compile(r"\b(?:repeat(?:ing)?\s+(?:this|the|that)(?:\s+same)?\s+dose|redose|re-dose)\b",
                         re.IGNORECASE)


def assessment_only(text: str, own_drug: str) -> bool:
    """Stage A, R8: does every frequency-bearing clause of `text` (one sentence, or the window of sentences between
    a dose and a later one, in reading order) repeat a clearly identified assessment, by the action-ownership rules
    (`medication_part`, whose frequency scope spans the whole text)? Ambiguous objects, medication clauses, mixed
    clauses and an earlier frequency-less medication clause keep it (False)."""
    return _medication_part(text, own_drug.split("/")[0]) is None


# Public names of the shared interpretation.
action_of = _action_of
is_assessment = _is_assessment
medication_part = _medication_part
instruction_like = _instruction_like
claim_hours = _claim_hours
claim_ranges = _claim_ranges
ranges = _ranges
