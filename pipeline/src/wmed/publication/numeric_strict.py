"""Strict medication-dose binding: a DIAGNOSTIC, never a gate.

STATUS
    Non-blocking. Nothing in the publication gate, the writer, adoption or
    acceptance imports this module. It answers one question for a physician:
    "if the numeric gate enforced the semantics below, which published
    sentences would it refuse, and why?" (numeric-claim safety gate, PR 1).

INVARIANT IT CHARACTERIZES
    A numeric MEDICATION claim passes only when evidence claims of ONE drug
    bind all of what the sentence asserts about that dose:

    - the drug: the packet drug that directly governs the dose, else the
      nearest packet drug the evidence doses, else the section's subject
      (a label, a single-drug sentence, a heading); an unknown word governing
      the dose, or drugs coordinated over it, make it INDETERMINATE;
    - the dose value and its unit (via the production unit parser, so
      `mg != mg/kg` exactly as in `numeric.py`), from value/unit fields that
      pair one-to-one;
    - maximum vs dose, both ways: a maximum certifies only a maximum;
    - the population, when BOTH sides state one (adult vs pediatric), read
      from the dose's semicolon clause, else its block, a label line or a
      heading;
    - every frequency the dose's clause states, from the SAME claim (and the
      same regimen step) as the dose; wording the normaliser cannot read is
      INDETERMINATE unless it repeats the claim's own frequency text;
    - the route, when both the dose's clause and the claim state one.

    Each PASS records, per attribute, whether it was `verified` (both sides
    stated it and they agree) or only not contradicted ("not_stated_in_..."),
    overall and per matched claim. Only `verified` is a statement of
    compatibility.

    The production checker (`numeric.check_numeric_preservation`) binds each
    number independently and by value: a dose can borrow a number from a claim
    about another drug, a pediatric cap can stand in for an adult dose, and a
    frequency can come from a third claim. The regression tests for PR 1
    record that class; this module reports, with reasons, what a binding
    check would say instead.

    These rules are lexical heuristics, tested case by case (tests/
    test_numeric_strict*.py); the known limits are listed in the PR 1
    REPORT (section 8 and 11).

WHAT THIS MODULE DELIBERATELY DOES NOT DO
    - It does not change `numeric.py`. Its parser extensions (hyphenated units,
      spelled-out numbers, unparseable dose-like text) live here, so production
      extraction — and therefore production blocking — is unchanged.
    - It has no synonym table. "epinephrine" in prose and "adrenaline" in a
      claim are different strings, and the mismatch is reported, not repaired.
    - It never picks one candidate when several drugs could own a number and
      the text does not say which: that is AMBIGUOUS, not a pass.
    - Anything it cannot establish is INDETERMINATE, never PASS.
"""

from __future__ import annotations

import re
from enum import Enum
from functools import lru_cache

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket, NumericClaim, NumericClaimType
from wmed.publication import numeric
from wmed.publication.numeric import NumericMention

# ---------------------------------------------------------------------------
# Scope
# ---------------------------------------------------------------------------

#: Composed dimensions that express an amount of drug given. Volumes are left
#: out on purpose: a volume is a fluid, a reconstitution or a dilution as often
#: as a dose, and binding it to a drug would need a role model this evidence
#: schema does not carry (follow-up, not PR 1).
DOSE_DIMENSIONS = frozenset(
    {"mass", "mass_per_weight", "mass_per_weight_rate", "mass_rate", "molar_amount",
     "mass_concentration"}
)

#: Words that make a `drug` field component a CLASS or a description rather
#: than a nameable intervention. "CPR drugs" cannot be found in prose by name,
#: and a class word in the lexicon would bind every sentence that mentions it.
_GENERIC_DRUG_WORDS = frozenset(
    ["drug", "drugs", "agent", "agents", "medication", "medications", "antibiotic",
     "antibiotics", "prophylaxis", "placebo", "fluid", "fluids", "solution", "therapy",
     "studied", "product", "thrombolytic", "other", "standby", "beverages", "review",
     "chemoprophylaxis", "pharmacological", "vasoactive", "anesthetic", "crystalloid",
     "antidepressants", "blockers", "rehydration", "soap", "water", "bleach", "powder",
     "sanitizer", "cream", "gel", "mixture", "air", "salts", "isotonic"]
)
#: Formulation words that qualify a drug without naming it.
_FORMULATION_WORDS = frozenset(
    ["extended", "release", "sustained", "slow", "immediate", "oral", "tablet", "tablets",
     "liquid", "short", "acting", "long"]
)

# ---------------------------------------------------------------------------
# Outcomes
# ---------------------------------------------------------------------------


class StrictReason(str, Enum):
    """WHY a dose mention bound or did not. One per mention, most specific first."""

    BOUND = "bound"
    NO_MATCHING_INTERVENTION = "no_matching_intervention"
    VALUE_MATCHES_ONLY_OTHER_INTERVENTION = "value_matches_only_other_intervention"
    VALUE_NOT_IN_INTERVENTION_CLAIMS = "value_not_in_intervention_claims"
    INCOMPATIBLE_UNIT = "incompatible_unit"
    INCOMPATIBLE_POPULATION = "incompatible_population"
    CAP_IS_NOT_A_DOSE = "cap_is_not_a_dose"
    FREQUENCY_NOT_IN_SAME_CLAIM = "frequency_not_in_same_claim"
    FREQUENCY_UNVERIFIABLE = "frequency_unverifiable"
    INCOMPATIBLE_ROUTE = "incompatible_route"
    UNPARSEABLE_DOSE_LIKE = "unparseable_dose_like"
    AMBIGUOUS_MULTIPLE_CANDIDATES = "ambiguous_multiple_candidates"
    #: The sentence gives the dose as a maximum; the claim gives it as a dose.
    DOSE_IS_NOT_A_CAP = "dose_is_not_a_cap"
    #: The sentence states how often, in words the normaliser cannot read
    #: ("every other day", "every 6-10 hours"): the frequency is asserted and
    #: unverified, so it can never pass.
    FREQUENCY_UNRECOGNIZED = "frequency_unrecognized"
    #: The claim's value and unit fields do not pair one-to-one ("2; 4" with
    #: "mg/kg; mg; mg/day"), so which unit a number carries is not established.
    AMBIGUOUS_VALUE_UNIT_PAIRING = "ambiguous_value_unit_pairing"
    #: The claim is a multi-step regimen ("8 mg once, then 4 mg every 6 h") and
    #: the step this dose belongs to, and hence its frequency, is not
    #: established.
    REGIMEN_STEP_UNRESOLVED = "regimen_step_unresolved"
    #: A drug-like name the packet does not know sits in the dose's clause, so
    #: the dose may belong to it rather than to the drug inferred from context.
    UNRECOGNIZED_INTERVENTION = "unrecognized_intervention"
    #: The sentence names no packet drug, and it contains words outside the
    #: closed dose-line vocabulary, any of which could name the drug. The
    #: section's drug is NOT inherited (fail closed).
    CONTEXT_DRUG_UNCONFIRMED = "context_drug_unconfirmed"
    #: Minimum vs dose (or maximum): "at least 125 mg" is not "125 mg".
    ROLE_MISMATCH = "role_mismatch"
    #: Structural checks (2026-10-10; only with `check_strict(..., structural=True)`), downgrading a PASS:
    #: the draft puts this dose at a different step of the claim's ordered regimen (W3) ...
    REGIMEN_ORDER_MISMATCH = "regimen_order_mismatch"
    #: ... or the draft's step order cannot be read where the claim's regimen is ordered;
    REGIMEN_ORDER_UNRESOLVED = "regimen_order_unresolved"
    #: a later block that is ESTABLISHED as continuing this dose gives another interval (W4);
    CONTINUATION_FREQUENCY_CONFLICT = "continuation_frequency_conflict"
    #: a later block that may continue this dose conflicts, or cannot be read (W4).
    CONTINUATION_ATTRIBUTION_UNCERTAIN = "continuation_attribution_uncertain"


class StrictResult(str, Enum):
    PASS = "pass"
    #: A binding check would refuse this: the evidence says something else.
    FAIL = "fail"
    #: A binding check cannot establish the claim either way. A future gate
    #: must not treat this as a pass (fail closed); a human resolves it.
    INDETERMINATE = "indeterminate"


_REASON_RESULT: dict[StrictReason, StrictResult] = {
    StrictReason.BOUND: StrictResult.PASS,
    StrictReason.NO_MATCHING_INTERVENTION: StrictResult.INDETERMINATE,
    StrictReason.VALUE_MATCHES_ONLY_OTHER_INTERVENTION: StrictResult.FAIL,
    StrictReason.VALUE_NOT_IN_INTERVENTION_CLAIMS: StrictResult.FAIL,
    StrictReason.INCOMPATIBLE_UNIT: StrictResult.FAIL,
    StrictReason.INCOMPATIBLE_POPULATION: StrictResult.FAIL,
    StrictReason.CAP_IS_NOT_A_DOSE: StrictResult.FAIL,
    StrictReason.FREQUENCY_NOT_IN_SAME_CLAIM: StrictResult.FAIL,
    StrictReason.FREQUENCY_UNVERIFIABLE: StrictResult.INDETERMINATE,
    StrictReason.INCOMPATIBLE_ROUTE: StrictResult.FAIL,
    StrictReason.UNPARSEABLE_DOSE_LIKE: StrictResult.FAIL,
    StrictReason.AMBIGUOUS_MULTIPLE_CANDIDATES: StrictResult.INDETERMINATE,
    StrictReason.DOSE_IS_NOT_A_CAP: StrictResult.FAIL,
    StrictReason.FREQUENCY_UNRECOGNIZED: StrictResult.INDETERMINATE,
    StrictReason.AMBIGUOUS_VALUE_UNIT_PAIRING: StrictResult.INDETERMINATE,
    StrictReason.REGIMEN_STEP_UNRESOLVED: StrictResult.INDETERMINATE,
    StrictReason.UNRECOGNIZED_INTERVENTION: StrictResult.INDETERMINATE,
    StrictReason.CONTEXT_DRUG_UNCONFIRMED: StrictResult.INDETERMINATE,
    StrictReason.ROLE_MISMATCH: StrictResult.FAIL,
    StrictReason.REGIMEN_ORDER_MISMATCH: StrictResult.FAIL,
    StrictReason.REGIMEN_ORDER_UNRESOLVED: StrictResult.INDETERMINATE,
    StrictReason.CONTINUATION_FREQUENCY_CONFLICT: StrictResult.FAIL,
    StrictReason.CONTINUATION_ATTRIBUTION_UNCERTAIN: StrictResult.INDETERMINATE,
}

#: When several candidate claims each fail for a different reason, the one
#: reported is the one that got FURTHEST: a claim that agreed on drug, value
#: and unit and then disagreed on frequency says more than one that never
#: matched the value. Order = how far along the binding the check reached.
_CHECK_ORDER = (
    StrictReason.INCOMPATIBLE_UNIT,
    StrictReason.VALUE_NOT_IN_INTERVENTION_CLAIMS,
    StrictReason.AMBIGUOUS_VALUE_UNIT_PAIRING,
    StrictReason.CAP_IS_NOT_A_DOSE,
    StrictReason.DOSE_IS_NOT_A_CAP,
    StrictReason.ROLE_MISMATCH,
    StrictReason.INCOMPATIBLE_POPULATION,
    StrictReason.INCOMPATIBLE_ROUTE,
    StrictReason.REGIMEN_STEP_UNRESOLVED,
    StrictReason.FREQUENCY_UNRECOGNIZED,
    StrictReason.FREQUENCY_NOT_IN_SAME_CLAIM,
    StrictReason.FREQUENCY_UNVERIFIABLE,
)

#: What a PASS can say about each attribute. Only "verified" means the
#: sentence stated the attribute AND the bound claim stated a compatible one.
#: Every other value is a statement of what was NOT checked, and the report
#: must never present it as compatibility.
ATTRIBUTE_STATES = {
    "drug": ("sentence", "context", "context_after_multi", "heading"),
    "value_unit": ("paired",),
    "role": ("dose", "maximum", "minimum"),
    "population": ("verified", "not_stated_in_sentence", "not_stated_in_claim", "mixed_in_sentence",
                   "mixed_in_claim"),
    "route": ("verified", "not_stated_in_sentence", "not_stated_in_claim"),
    "frequency": ("verified", "verified_verbatim", "not_stated_in_sentence"),
    "regimen_step": ("single_step", "paired_step", "not_needed_unresolved"),
}


class CandidateCheck(BaseModel):
    """One candidate claim, and the first attribute on which it failed (if any)."""

    claim_id: str
    drug: str | None = None
    claim_quantity: str | None = None
    failed: StrictReason | None = None
    detail: str = ""
    #: For a binding candidate: attribute -> state (see ATTRIBUTE_STATES).
    established: dict[str, str] = Field(default_factory=dict)


class StrictFinding(BaseModel):
    topic_id: str = ""
    section: str = ""
    sentence: str
    quantity: str
    #: Character offset of this quantity in `sentence` (readiness review W1:
    #: locating it by its first occurrence analysed a repeated dose against
    #: the wrong text). None for findings without a located mention.
    offset: int | None = None
    #: Exact source position of the quantity in the text passed to
    #: `check_strict` ([start, end) character offsets), carried through Markdown
    #: handling and normalisation; with the text's hash it is the mention's
    #: stable identity (structural checks 2026-10-10). None only when no
    #: position could be established (then recorded, never guessed).
    source_start: int | None = None
    source_end: int | None = None
    #: Structural-check records for this dose (only with `structural=True`): check, status, rule,
    #: relationship, context span. A non-empty list never changes a non-pass verdict.
    structural: list[dict] = Field(default_factory=list)
    dimension: str | None = None
    #: How the quantity was read: "production" (the production extractor saw
    #: it), "thousands_separator" (production saw it, with the wrong value),
    #: "hyphenated", "spelled_number", or "unparsed".
    parse: str = "production"
    intervention: str | None = None
    #: "sentence"; "context" (an earlier sentence of the same section);
    #: "context_after_multi" (the same, after passing over a sentence that
    #: named several dosed drugs without making one the subject); "heading";
    #: or None when nothing named a drug.
    intervention_source: str | None = None
    population: str | None = None
    frequency: str | None = None
    route: list[str] = Field(default_factory=list)
    is_cap: bool = False
    matched_claim_ids: list[str] = Field(default_factory=list)
    candidates: list[CandidateCheck] = Field(default_factory=list)
    other_intervention_claim_ids: list[str] = Field(default_factory=list)
    reason: StrictReason
    detail: str = ""
    #: The production checker's verdict on the same quantity, filled in by the
    #: replay: a NumericStatus value, or "not_checked" when production never
    #: extracted it.
    current_status: str | None = None
    current_matched_claim_id: str | None = None
    #: For a PASS: attribute -> state across every matched claim. A value that
    #: differs between matched claims is reported as their sorted union, so
    #: "verified" appears only when every matched claim verified it.
    established: dict[str, str] = Field(default_factory=dict)
    #: The same, per matched claim, so a union never hides which claim
    #: verified what.
    established_by_claim: dict[str, dict[str, str]] = Field(default_factory=dict)
    #: Where the population came from: "clause", "block" (an earlier sentence
    #: of the same paragraph or list), "label" (a label line such as
    #: "Pediatric:"), "heading", or None.
    population_source: str | None = None
    #: True when the production checker skips this whole sentence as
    #: bibliographic or study prose; the strict check reads it anyway.
    production_skips_sentence: bool = False
    #: "dose", "maximum" or "minimum" as the sentence gives this number.
    role: str = "dose"
    #: True when the population was NOT verified and the bound drug's dose
    #: claims differ by population (an adult and a pediatric dose exist): the
    #: unstated population is then material, and a reviewer should know.
    population_matters: bool = False

    @property
    def result(self) -> StrictResult:
        return _REASON_RESULT[self.reason]


# ---------------------------------------------------------------------------
# Lexicon: interventions named in the packet
# ---------------------------------------------------------------------------


def _drug_terms(field: str | None) -> list[str]:
    """Nameable drug terms in a claim's `drug` field.

    "FabAV or Fab2AV" names two products; "loperamide plus antibiotic" names
    one product and one class. Only names survive: a class word would make the
    lexicon match any sentence that mentions the class.
    """
    if not field:
        return []
    out: list[str] = []
    # A parenthetical in the drug field qualifies it ("acetazolamide
    # (adults)"); it never names a second drug.
    field = re.sub(r"\([^)]*\)", " ", field)
    for part in re.split(r"\s*(?:,|;|\bor\b|\band\b|\bplus\b)\s*", field, flags=re.IGNORECASE):
        words = re.findall(r"[A-Za-z0-9%’'.-]+", part)
        if not words:
            continue
        lowered = [w.lower() for w in words]
        if any(w in _GENERIC_DRUG_WORDS for w in lowered) or population_of(part):
            continue
        core = [w for w in lowered if w not in _FORMULATION_WORDS]
        if not core:
            continue
        term = " ".join(core)
        if len(term) >= 3 and not term[0].isdigit():
            out.append(term)
    return out


class Lexicon(BaseModel):
    """drug term -> the claims whose `drug` field names it."""

    claims_by_term: dict[str, list[str]] = Field(default_factory=dict)

    @classmethod
    def of(cls, packet: EvidencePacket) -> Lexicon:
        by_term: dict[str, list[str]] = {}
        for c in packet.numeric_claims:
            for term in _drug_terms(c.drug):
                by_term.setdefault(term, []).append(c.claim_id)
        return cls(claims_by_term=by_term)

    def find(self, text: str) -> list[tuple[int, str]]:
        """(offset, term) for every lexicon term in `text`, longest term first
        at any position so "nifedipine" inside a longer name is not double counted."""
        hits: list[tuple[int, str]] = []
        taken: list[tuple[int, int]] = []
        for term in sorted(self.claims_by_term, key=len, reverse=True):
            pattern = (r"(?<![A-Za-z0-9])" + r"[\s-]+".join(map(re.escape, term.split()))
                       + r"(?![A-Za-z0-9])(?!-[A-Za-z])")
            for m in re.finditer(pattern, text, re.IGNORECASE):
                if any(m.start() < e and s < m.end() for s, e in taken):
                    continue
                taken.append(m.span())
                hits.append((m.start(), term))
        return sorted(hits)


# ---------------------------------------------------------------------------
# Population, cap, frequency, route
# ---------------------------------------------------------------------------

#: "Child-Pugh" is a hepatic-impairment score, not a population: the
#: frostbite iloprost label text reads "Child-Pugh B or C hepatic impairment".
_PEDIATRIC_RE = re.compile(
    r"\b(?:child(?![-\s]pugh)|children|childhood|pediatric|paediatric|infants?|neonat\w*|newborns?|"
    r"babies|baby|adolescents?|teens?|teenagers?|kids?|toddlers?)\b",
    re.IGNORECASE,
)
_ADULT_RE = re.compile(r"\badults?\b", re.IGNORECASE)


def population_of(text: str) -> str | None:
    """"adult", "pediatric", "mixed" or None. The marker list is deliberately
    short and is reported verbatim in the replay; nothing is inferred from age
    numbers or body weights."""
    ped, adult = bool(_PEDIATRIC_RE.search(text or "")), bool(_ADULT_RE.search(text or ""))
    if ped and adult:
        return "mixed"
    return "pediatric" if ped else "adult" if adult else None


def populations_compatible(sentence: str | None, claim: str | None) -> bool:
    """Incompatible only when BOTH sides state a single, different population."""
    if sentence in (None, "mixed") or claim in (None, "mixed"):
        return True
    return sentence == claim


_CAP_BEFORE_RE = re.compile(
    r"(?:\bmaximum(?:\s+of)?|\bmax\.?|\bup\s+to|\bnot\s+(?:to\s+)?exceed(?:s|ing)?(?:\s+a\s+total\s+of)?|"
    r"\bexceed(?:s|ing)?(?:\s+a\s+total\s+of)?|\b(?:no|not)\s+more\s+than|"
    r"\bnot\s+(?:give|use|take|administer|prescribe)\s+more\s+than|\bat\s+most|"
    r"\bceiling(?:\s+of)?|\blimit(?:ed)?\s+(?:of|to)|\bbelow|\bunder|\bless\s+than|≤|<=|<)\s*(?:of\s+)?$"
    # "The maximum ibuprofen dose is 2400 mg/d" (cold-frostbite n08): the
    # maximum names the dose a few words before the number.
    r"|\bmax(?:imum)?(?:\s+[A-Za-z-]+){0,4}\s+(?:is|of|=)\s*$",
    re.IGNORECASE,
)


#: "125 mg maximum", "250 mg (max)". Not "0.5 mg/kg (max 40 mg)": there the
#: maximum introduces the NEXT number (altitude-hape LZ5).
_CAP_AFTER_RE = re.compile(
    r"^\s*(?:\(?\s*|,\s*(?:the|a)\s+)(?:maximum|max\b\.?)(?!\s*(?:of\s+|dose\s+of\s+|:\s*)?(?:\d|\.\d))"
    r"|^\s*or\s+(?:less|lower|fewer)\b",
    re.IGNORECASE,
)
_MIN_BEFORE_RE = re.compile(
    r"(?:\bat\s+least|\bminimum(?:\s+of)?|\bmin\.?|\b(?:no|not)\s+less\s+than|\bmore\s+than|"
    r"\bgreater\s+than|≥|>=|>|\babove|\bover)\s*$",
    re.IGNORECASE,
)
_MIN_AFTER_RE = re.compile(r"^\s*(?:or\s+(?:more|greater|higher)\b|\(?\s*minimum\b|,\s*the\s+minimum\b)",
                           re.IGNORECASE)


def role_of(before: str, after: str = "") -> str:
    """How a number is given: "maximum", "minimum" or "dose"."""
    if is_cap_text(before, after):
        return "maximum"
    if _MIN_BEFORE_RE.search(before[-40:]) or _MIN_AFTER_RE.search(after[:24]):
        return "minimum"
    return "dose"


def is_cap_text(before: str, after: str = "") -> bool:
    """Is the number given as a maximum? Read before it ("maximum 4 mg",
    "do not give more than", "should not exceed a total of", "at most") and
    straight after its unit ("125 mg maximum", "250 mg (max)")."""
    return bool(_CAP_BEFORE_RE.search(before[-60:])) or bool(_CAP_AFTER_RE.search(after[:20]))


#: Words that say how often a dose is given. Normalised to an interval in
#: HOURS; a single dose is 0.0. "N times daily" is read as every 24/N hours,
#: which is the equivalence guideline tables use (WMS lists ibuprofen "600 mg
#: three times daily" for prevention and "every 8 h" for treatment); the
#: replay report names this as an assumption for physician review.
_TIMES_WORDS = {"once": 1, "one": 1, "two": 2, "twice": 2, "three": 3, "thrice": 3, "four": 4, "1": 1, "2": 2, "3": 3, "4": 4}
_LATIN = {"qd": 24.0, "od": 24.0, "bid": 12.0, "tid": 8.0, "qid": 6.0, "qds": 6.0, "tds": 8.0}
_FREQ_RE = re.compile(
    r"(?P<every>\bevery\s+(?P<n>\d+(?:\.\d+)?)(?:\s*(?:[-–]|to)\s*(?P<n2>\d+(?:\.\d+)?))?\s*"
    r"(?P<u>h|hr|hrs|hours?|min|mins|minutes?|days?|d)\b)"
    r"|(?P<q>\bq\s*(?P<qn>\d+)\s*(?:h|hr|hrs|hours?)\b)"
    r"|(?P<times>\b(?P<tw>once|twice|thrice|three|four|[1-4])(?:\s+times)?\s*(?:/|a|per)?\s*"
    r"(?:daily|day|a\s+day)\b)"
    r"|(?P<daily>\b(?:(?:once|single)\s+daily(?:\s+dose)?|daily|each\s+day|every\s+day|per\s+day|"
    r"(?<!doses\s)(?<!dose\s)a\s+day)\b)"
    r"|(?P<ndoses>\b(?P<nd>one|two|three|four|[1-4])\s+(?:divided\s+)?doses?\s+(?:a|per)\s+day\b)"
    r"|(?P<latin>\b(?:q\.?d|o\.?d|b\.?i\.?d|t\.?i\.?d|q\.?i\.?d|q\.?d\.?s|t\.?d\.?s)\b\.?)"
    r"|(?P<prn>\b(?:as\s+needed|as\s+required|prn)\b)"
    r"|(?P<single>\b(?:once|single[\s-]dose|one[\s-]time)\b)",
    re.IGNORECASE,
)
_UNIT_HOURS = {"h": 1.0, "hr": 1.0, "hrs": 1.0, "hour": 1.0, "hours": 1.0, "min": 1 / 60,
               "mins": 1 / 60, "minute": 1 / 60, "minutes": 1 / 60, "day": 24.0, "days": 24.0,
               "d": 24.0}


#: Words that announce a dosing frequency. Any of these in a dose's own text
#: that the normaliser did not read means the sentence asserts a frequency the
#: check cannot verify.
_FREQ_MARKER_RE = re.compile(
    r"\b(?:every|q\s*\d|q\.?o\.?d\.?|qhs|prn|times|daily|weekly|monthly|hourly|nightly|bedtime|"
    r"at\s+night|morning|evening|breakfast|lunch|dinner|supper|apart|"
    r"doses?\s+(?:a|per)\s+day|b\.i\.d|t\.i\.d|q\.i\.d|"
    r"bid|tid|qid|qds|tds|twice|thrice|once|as\s+needed|other\s+day|alternate\s+days?|"
    r"per\s+(?:day|week|hour|night)|a\s+(?:day|week))\b",
    re.IGNORECASE,
)


def unrecognized_frequency(text: str) -> str | None:
    """Frequency wording in `text` that `frequencies_in` did not normalise."""
    covered = [(m.start(), m.end()) for m in _FREQ_RE.finditer(text or "")
               if not (m.group("every") and m.group("n2"))]
    for m in _FREQ_MARKER_RE.finditer(text or ""):
        if not any(a <= m.start() < b for a, b in covered):
            return text[m.start(): m.end() + 24].strip()
    return None


#: "As needed" is a frequency CATEGORY, not an interval: it matches only an
#: as-needed claim, never a scheduled one.
AS_NEEDED = -1.0


def frequencies_in(text: str) -> list[tuple[int, float, str]]:
    """(offset, interval in hours, raw) for every recognised frequency.
    A single dose is 0.0 and "as needed" is AS_NEEDED."""
    out: list[tuple[int, float, str]] = []
    for m in _FREQ_RE.finditer(text or ""):
        raw = m.group(0)
        if m.group("every"):
            n = float(m.group("n"))
            if m.group("n2"):
                continue  # "every 6-10 min" is a range of intervals: not normalised
            out.append((m.start(), n * _UNIT_HOURS[m.group("u").lower()], raw))
        elif m.group("q"):
            out.append((m.start(), float(m.group("qn")), raw))
        elif m.group("times"):
            out.append((m.start(), 24.0 / _TIMES_WORDS[m.group("tw").lower()], raw))
        elif m.group("daily"):
            out.append((m.start(), 24.0, raw))
        elif m.group("ndoses"):
            out.append((m.start(), 24.0 / _TIMES_WORDS[m.group("nd").lower()], raw))
        elif m.group("latin"):
            out.append((m.start(), _LATIN[m.group(0).lower().replace(".", "")], raw))
        elif m.group("prn"):
            out.append((m.start(), AS_NEEDED, raw))
        elif m.group("single"):
            out.append((m.start(), 0.0, raw))
    return out


_ROUTES = {
    "oral": r"\b(?:oral|orally|po|by\s+mouth)\b",
    "intravenous": r"\b(?:iv|intravenous|intravenously)\b",
    "intramuscular": r"\b(?:im|intramuscular|intramuscularly)\b",
    "intraosseous": r"\b(?:io|intraosseous)\b",
    "inhaled": r"\b(?:inhaled|inhalation|nebuli[sz]ed)\b",
    "subcutaneous": r"\b(?:sc|subcutaneous|subcutaneously|subcut)\b",
    "intra-arterial": r"\bintra-?arterial(?:ly)?\b",
    "topical": r"\btopical(?:ly)?\b",
}


def routes_in(text: str) -> set[str]:
    return {name for name, pat in _ROUTES.items() if re.search(pat, text or "", re.IGNORECASE)}


# ---------------------------------------------------------------------------
# The claim side: what dose does each claim itself assert?
# ---------------------------------------------------------------------------


class ClaimDose(BaseModel):
    mention: NumericMention
    is_cap: bool = False
    #: "dose", "maximum" or "minimum" (is_cap mirrors "maximum").
    role: str = "dose"
    #: "structured" (value/unit fields), "statement" (fallback when the fields
    #: give nothing) or "statement_cap" (a maximum the statement adds).
    origin: str = "structured"
    #: False when the claim's value and unit fields do not pair one-to-one, so
    #: the unit this number carries is a guess (a cross-product).
    paired: bool = True
    #: Dosing intervals (hours; 0.0 = single dose) that belong to THIS dose,
    #: or None when the claim states no recognisable frequency.
    intervals: list[float] | None = None
    #: "single_step" (the claim has one interval, or none), "paired_step" (a
    #: multi-step regimen whose step for this dose was established) or
    #: "unresolved" (a multi-step regimen and the step is not established).
    step: str = "single_step"


_STEP_SPLIT_RE = re.compile(r",?\s*\b(?:then|followed\s+by)\b\s*", re.IGNORECASE)
_CAP_WORD_RE = re.compile(r"\b(?:max(?:imum)?|ceiling|up\s+to|not\s+to\s+exceed)\b", re.IGNORECASE)
_DOSE_IN_TEXT_RE = re.compile(
    rf"({numeric._NUMBER})\s*(?:mg|mcg|µg|g|ng|iu|units?|meq|mmol|vials?)\b", re.IGNORECASE
)


def _mention_is_cap(m: NumericMention) -> bool:
    return _mention_role(m) == "maximum"


def _mention_role(m: NumericMention) -> str:
    start = m.offset or 0
    return role_of(m.sentence[:start], m.sentence[start + len(m.raw):])


_ANY_DRUGLIKE_RE = re.compile(r"[A-Za-z][A-Za-z-]{3,}")


def _statement_number_is_own(m: NumericMention, own_terms: set[str]) -> bool:
    """Is the drug nearest this number in the claim's statement the claim's
    own drug (or is no other drug-like name nearer)?"""
    text, at = m.sentence, m.offset or 0
    own = [mm.start() for t in own_terms
           for mm in re.finditer(r"(?<![A-Za-z])" + re.escape(t) + r"(?![A-Za-z])", text, re.IGNORECASE)]
    if not own:
        return True
    nearest_own = min(abs(o - at) for o in own)
    for mm in _DRUG_STEM_RE.finditer(text):
        if mm.group(0).lower() in own_terms:
            continue
        if abs(mm.start() - at) < nearest_own:
            return False
    for mm in _ANY_DRUGLIKE_RE.finditer(text[:at]):
        word = mm.group(0).lower()
        if word in own_terms or word in _GOVERNING_WORDS or population_of(word):
            continue
        # A word directly before the number (only filler between) governs it.
        between = text[mm.end():at]
        if re.fullmatch(r"[\s,(]*", between) and abs(mm.start() - at) < nearest_own:
            return False
    return True


def _intervals(text: str) -> list[float]:
    return sorted({h for _, h, _ in frequencies_in(text or "")})


def _step_of(claim: NumericClaim, value_offset: int | None, number: float) -> tuple[list[float] | None, str]:
    """The intervals that belong to one dose of a claim, and how sure that is.

    One interval (or none) in the claim: it belongs to every dose. Several
    intervals: the claim is a multi-step regimen ("once, then every 6 h"),
    and a dose takes the intervals of ITS step:
    - value and frequency split into the same number of "then" steps: by
      position ("8 loading dose, then 4" with "once, then every 6 h");
    - a single-step value: the frequency steps that do not name a different
      dose ("once (initial dose), then 4 mg every 6 hours" for the 8 mg
      claim leaves "once");
    - otherwise the step is unresolved, and a frequency in the sentence can
      be neither confirmed nor refuted against it.
    """
    whole = _intervals(claim.frequency or "") or _intervals(claim.statement or "")
    if len(whole) <= 1:
        return (whole or None), "single_step"
    f_steps = _STEP_SPLIT_RE.split(claim.frequency or "")
    v_steps = _STEP_SPLIT_RE.split(claim.value or "")
    if value_offset is not None and len(v_steps) > 1 and len(v_steps) == len(f_steps):
        cursor, index = 0, 0
        for i, part in enumerate(v_steps):
            at = (claim.value or "").find(part, cursor)
            if at <= value_offset:
                index = i
            cursor = at + len(part)
        mine = _intervals(f_steps[index])
        if mine:
            return mine, "paired_step"
    if value_offset is not None and len(v_steps) == 1 and len(f_steps) > 1:
        own = [st for st in f_steps
               if all(_same_number(d, number) for d in _DOSE_IN_TEXT_RE.findall(st))]
        if len(own) == 1 and _intervals(own[0]):
            return _intervals(own[0]), "paired_step"
    return whole, "unresolved"


def _same_number(token: str, number: float) -> bool:
    """Is a whole numeric token this number? A malformed token is no number."""
    try:
        return abs(numeric.to_float(token) - number) <= 1e-9
    except ValueError:
        return False


def claim_doses(claim: NumericClaim, count_units: frozenset[str]) -> list[ClaimDose]:
    """The dose quantities a claim ITSELF asserts.

    The structured `value`/`unit` fields are the claim's own number. When both
    hold the same number of `;`-separated parts they are paired by POSITION:
    "1.25; maximum 125" with "mg/kg/dose; mg/dose" asserts 1.25 mg/kg and a
    125 mg cap — not 125 mg/kg and 1.25 mg, which is what the production
    cross-product also produces. When they do NOT pair (several unit parts and
    a different number of value parts) every combination is still listed, but
    marked `paired=False`, and a binding that rests on one is ambiguous, never
    a pass. A single unit part pairs with every value part.

    The statement is used only when the fields give nothing, because a
    statement often quotes other numbers for comparison ("direct comparison
    with 125 mg every 12 h is lacking"); with fields present, the statement
    contributes only its maxima.
    """
    out: list[ClaimDose] = []
    value, unit_field = (claim.value or "").strip(), (claim.unit or "").strip()
    freq_cap = bool(_CAP_WORD_RE.search(claim.frequency or "")) and not re.search(r"\d", claim.frequency or "")
    if value and unit_field:
        v_parts = [p.strip() for p in value.split(";")]
        u_parts = [p.strip() for p in unit_field.split(";")]
        aligned = len(v_parts) == len(u_parts) or len(u_parts) == 1
        if len(v_parts) == len(u_parts):
            pairs = list(zip(v_parts, u_parts))
        else:
            pairs = [(v, u) for v in v_parts for u in u_parts]
        cursor = 0
        offsets: dict[str, int] = {}
        for v in v_parts:
            at = value.find(v, cursor)
            offsets.setdefault(v, at)
            cursor = at + len(v)
        numbers_total = sum(len(_VALUE_NUMBER_RE.findall(v)) for v in v_parts)
        for v_text, u_text in pairs:
            units = numeric._units_of_field(u_text, count_units)
            for unit in units:
                if unit.dimension not in DOSE_DIMENSIONS and unit.dimension != "count":
                    continue
                for m in _VALUE_NUMBER_RE.finditer(v_text):
                    # One reader for every number (`numeric.to_float`): a
                    # decimal comma is a decimal mark here too ("0,5" is 0.5,
                    # not 5), and a malformed value asserts no dose at all.
                    try:
                        n1 = numeric.to_float(m.group(1))
                        n2 = numeric.to_float(m.group(2)) if m.group(2) else None
                    except ValueError:
                        continue
                    paired = aligned and not (len(units) > 1 and len(_VALUE_NUMBER_RE.findall(v_text)) > 1)
                    intervals, step = _step_of(claim, offsets.get(v_text, 0) + m.start(), n1)
                    out.append(
                        ClaimDose(
                            mention=NumericMention(
                                raw=f"{m.group(0).strip()} {unit.normalized}",
                                value=n1, value_end=n2, unit_raw=u_text, unit=unit,
                                sentence=claim.statement or "",
                            ),
                            # A maximum is written in the value ("maximum 125")
                            # or, for a one-number claim, in the frequency
                            # field ("daily maximum").
                            is_cap=is_cap_text(v_text[: m.start()], v_text[m.end():])
                            or (freq_cap and numbers_total == 1),
                            role=role_of(v_text[: m.start()], v_text[m.end():]),
                            paired=paired, intervals=intervals, step=step,
                        )
                    )
    structured = bool(out)
    # Fields that parse to a quantity that is NOT a dose (a duration "8 h", a
    # temperature) are still the claim's own number: such a claim asserts no
    # dose, and its statement's "1 g" belongs to another claim (trauma-shock
    # n10). The statement is the fallback only when the fields give no
    # readable quantity at all.
    fields_readable = bool(value and unit_field and numeric._units_of_field(unit_field, count_units))
    # The claim's own statement can say that its structured number is a
    # MAXIMUM ("The maximum ibuprofen dose is 2400 mg/d", cold-frostbite n08)
    # even when the value field is a bare "2400". Such a number is a cap, and
    # must not certify a sentence that gives it as the dose.
    statement_mentions = [_thousands(m)[0] for m in numeric.extract_mentions(claim.statement or "", count_units)]
    statement_caps = [m for m in statement_mentions if _mention_is_cap(m)]
    for d in out:
        if d.is_cap:
            d.role = "maximum"
        if not d.is_cap and any(numeric.mentions_compatible(d.mention, c) for c in statement_caps):
            d.is_cap = True
            d.role = "maximum"
    own_terms = set(_drug_terms(claim.drug))
    # A value field with numbers but no readable unit ("125") still says
    # WHICH number is the claim's: only statement numbers equal to it count.
    value_numbers = numeric.numbers_in(value) if value else set()
    fallback_values = {
        m.value for m in statement_mentions
        if m.dimension in DOSE_DIMENSIONS or m.dimension == "count"
    }
    for mention in statement_mentions:
        if mention.dimension not in DOSE_DIMENSIONS and mention.dimension != "count":
            continue
        if not structured and fields_readable:
            continue
        if not structured and value_numbers and mention.value not in value_numbers:
            continue
        # A statement often quotes another drug's dose for comparison ("Unlike
        # ibuprofen 400 mg every 8 h, acetazolamide 125 mg ..."). A number
        # whose nearest drug-like word is not this claim's drug is not this
        # claim's dose.
        if not _statement_number_is_own(mention, own_terms):
            continue
        role = _mention_role(mention)
        cap = role == "maximum"
        # With structured fields present, the statement contributes only its
        # MAXIMA: "0.15 mg/kg per dose every 6 h, maximum 4 mg per dose" keeps
        # the cap in prose (or in `frequency`), and the cap is this claim's
        # own. A cap can only ever certify a sentence that also states a
        # maximum, so this cannot let a dose through.
        if structured and not cap:
            continue
        intervals, step = _step_of(claim, None, mention.value)
        out.append(ClaimDose(
            mention=mention, is_cap=cap, role=role,
            origin="statement_cap" if structured else "statement",
            intervals=intervals, step=step,
            # A statement-only claim quoting several dose values ("125 mg is as
            # effective as 250 mg") does not say which is its own.
            paired=structured or bool(value_numbers) or len(fallback_values) <= 1,
        ))
    return out


_VALUE_NUMBER_RE = re.compile(
    rf"(?<![\w.])({numeric._NUMBER})(?:\s*(?:[-–—]|to)\s*({numeric._NUMBER}))?"
)


def claim_frequencies(claim: NumericClaim) -> list[float] | None:
    """Every interval the claim asserts, from its frequency field and, failing
    that, its statement. None means NO recognisable frequency at all — which
    is different from stating one that differs. Per-dose intervals, which
    respect regimen steps, are `ClaimDose.intervals`."""
    found = _intervals(claim.frequency or "") or _intervals(claim.statement or "")
    return found or None


# ---------------------------------------------------------------------------
# The draft side: blocks, sections, dose mentions
# ---------------------------------------------------------------------------

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_BLOCK_START_RE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+|\|)")


class TextUnit(BaseModel):
    """One sentence, with the section it sits in and the blocks before it."""

    section: str
    heading_chain: list[str]
    sentence: str
    block_index: int
    #: Paragraph run: consecutive non-blank lines (list items, table rows and
    #: wrapped lines of one run share it); a heading shares the run of the
    #: first block beneath it. The strict gate reads cross-sentence context
    #: within a run, from THESE units, so it never re-segments the text
    #: (independent review round 7, finding 1).
    run_index: int = 0


def units_of(markdown: str) -> list[TextUnit]:
    """Sentences grouped by section, in reading order.

    The production `numeric.sentences` splitter is applied to each block, so a
    sentence here is the same string the production checker reports.
    """
    return [u for u, _ in units_with_spans(markdown)]


def units_with_spans(markdown: str) -> tuple[tuple[TextUnit, tuple[int, ...]], ...]:
    """Cached: the diagnostic and its structural checks read one document's units once
    (callers treat the units as read-only)."""
    return _units_with_spans(markdown)


@lru_cache(maxsize=8)
def _units_with_spans(markdown: str) -> tuple[tuple[TextUnit, tuple[int, ...]], ...]:
    """`units_of`, each unit with the index in `markdown` of every character of
    its sentence (structural checks 2026-10-10: a dose keeps its exact source
    position through Markdown handling and normalisation, so a repeated
    sentence is never re-located by its first text match)."""
    out: list[tuple[TextUnit, tuple[int, ...]]] = []
    headings: list[tuple[int, str]] = []
    block: list[tuple[str, int]] = []  # (line text, source offset of its first character)
    block_index = 0
    run_index = 0
    run_has_body = False  # the current run holds non-heading text

    def flush() -> None:
        nonlocal block, block_index
        if not block:
            return
        text = "\n".join(t for t, _ in block)
        where: list[int] = []
        for k, (t, at) in enumerate(block):
            where.extend(range(at, at + len(t)))
            if k + 1 < len(block):
                where.append(at + len(t))  # the joining newline: the end of this line
        chain = [h for _, h in headings]
        for s, idx in numeric.sentences_with_spans(text):
            out.append((TextUnit(section=chain[-1] if chain else "", heading_chain=chain,
                                 sentence=s, block_index=block_index, run_index=run_index),
                        tuple(where[i] for i in idx)))
        block_index += 1
        block = []

    offset = 0
    for line, with_end in zip(markdown.splitlines(), markdown.splitlines(True)):
        line_at = offset
        offset += len(with_end)
        m = _HEADING_RE.match(line)
        if m:
            flush()
            run_index += 1
            run_has_body = False
            level = len(m.group(1))
            headings = [(lv, h) for lv, h in headings if lv < level]
            # The heading is text too: "## Ibuprofen 4 mg every 12 h" was never
            # examined (independent review round 6, finding A), while the
            # production check reads it. It is its own unit under its parents.
            title = m.group(2).strip()
            block = [(title, line_at + m.start(2) + (len(m.group(2)) - len(m.group(2).lstrip())))]
            flush()
            headings = headings + [(level, title)]
            continue
        if not line.strip():
            had = bool(block)
            flush()
            if had or run_has_body:
                run_index += 1
                run_has_body = False
            continue
        if _BLOCK_START_RE.match(line) and block:
            flush()
        block.append((line, line_at))
        run_has_body = True
    flush()
    return tuple(out)


_SPELLED = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20,
    "twenty-five": 25, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "hundred": 100, "one hundred": 100, "two hundred": 200,
    "two hundred fifty": 250, "five hundred": 500, "thousand": 1000, "one thousand": 1000,
}
#: Dose unit atoms the strict extractor recognises after a hyphen or a spelled
#: number. Mass and amount only: the scope of this module.
_DOSE_ATOMS = (
    r"mg|mcg|µg|ug|g|ng|milligrams?|micrograms?|grams?|nanograms?|meq|mmol|iu|units?"
)
_HYPHEN_DOSE_RE = re.compile(
    rf"(?<![\w.])(?P<num>{numeric._NUMBER})-(?P<unit>(?:{_DOSE_ATOMS})(?:/kg)?)(?![A-Za-z])",
    re.IGNORECASE,
)
_SPELLED_DOSE_RE = re.compile(
    r"(?<![A-Za-z-])(?P<word>" + "|".join(sorted(map(re.escape, _SPELLED), key=len, reverse=True))
    + rf")[\s-]+(?P<unit>(?:{_DOSE_ATOMS})(?:/kg)?)(?![A-Za-z])",
    re.IGNORECASE,
)
#: A number glued to a dose-unit-looking token the parser does not know, or a
#: drug name followed by a bare number: dose-shaped text this module cannot
#: read, which must surface rather than escape.
_UNKNOWN_UNIT_RE = re.compile(
    rf"(?<![\w.]){numeric._NUMBER}\s*(?P<tok>(?:mgs|mgm|mcgs|gm|gms|tabs?|tablets?|caps?|capsules?|"
    r"puffs?|sprays?|drops?|ampoules?|amps?)\b)",
    re.IGNORECASE,
)


_THOUSANDS_RE = re.compile(r"^[-−]?\s*[1-9]\d{0,2},\d{3}")


def _thousands(m: NumericMention) -> tuple[NumericMention, str]:
    """Record a number written with a thousands separator.

    Production reads the whole token since the shared-parser fixes ("1,000
    mg" is 1000 mg, "1,000.5 mg" is 1000.5 mg), so the value is production's
    own; this only marks the mention's provenance for the replay. It once
    re-read the value from the leading "1,000" alone, which would have turned
    a correct 1000.5 back into 1000.
    """
    if not _THOUSANDS_RE.match(m.raw):
        return m, "production"
    return m, "thousands_separator"


def _hyphen_and_spelled(sentence: str, count_units: frozenset[str]) -> list[tuple[NumericMention, str]]:
    out: list[tuple[NumericMention, str]] = []
    for m in _HYPHEN_DOSE_RE.finditer(sentence):
        unit = numeric.parse_unit(m.group("unit"), count_units)
        if unit is None or unit.dimension not in DOSE_DIMENSIONS:
            continue
        try:
            value = numeric.to_float(m.group("num"))
        except ValueError:
            continue  # reported by the malformed-number path
        out.append((NumericMention(raw=m.group(0), value=value, unit_raw=m.group("unit"),
                                   unit=unit, sentence=sentence, offset=m.start()), "hyphenated"))
    for m in _SPELLED_DOSE_RE.finditer(sentence):
        unit = numeric.parse_unit(m.group("unit"), count_units)
        if unit is None or unit.dimension not in DOSE_DIMENSIONS:
            continue
        value = float(_SPELLED[" ".join(m.group("word").lower().replace("-", " ").split()).replace(
            "twenty five", "twenty-five")])
        out.append((NumericMention(raw=m.group(0), value=value, unit_raw=m.group("unit"), unit=unit,
                                   sentence=sentence, offset=m.start()), "spelled_number"))
    return out


# ---------------------------------------------------------------------------
# Binding
# ---------------------------------------------------------------------------


_CLAUSE_BREAK_RE = re.compile(r";")


def _clause_span(sentence: str, offset: int) -> tuple[int, int]:
    starts = [m.end() for m in _CLAUSE_BREAK_RE.finditer(sentence) if m.start() < offset]
    ends = [m.start() for m in _CLAUSE_BREAK_RE.finditer(sentence) if m.start() >= offset]
    return (starts[-1] if starts else 0), (ends[0] if ends else len(sentence))


def _clause(sentence: str, offset: int) -> str:
    """The clause a dose sits in, split on semicolons only. Population is read
    here and not across the whole sentence: in "dexamethasone 8 mg once, then
    4 mg every 6 hours; for children it lists 0.15 mg/kg", the children are
    not the 8 mg patients. A parenthetical stays in its clause: "125 mg every
    12 hours (for children)" is a child's dose."""
    a, b = _clause_span(sentence, offset)
    return sentence[a:b]


def _segment(sentence: str, start: int, next_start: int | None) -> str:
    """The text a dose's own frequency and route are read from: from the dose
    to the next dose in the same sentence (or the end)."""
    return sentence[start: next_start if next_start is not None else len(sentence)]


def _check_candidate(
    q: NumericMention, q_cap: bool, q_pop: str | None, q_freqs: list[float],
    q_routes: set[str], claim: NumericClaim, doses: list[ClaimDose],
    unread: tuple[str | None, str] = (None, ""),
) -> CandidateCheck:
    """Bind one dose mention to one claim, attribute by attribute.

    Every claim dose with the right value is tried; the first that binds every
    stated attribute wins, otherwise the failure that got furthest is reported.
    """
    base = CandidateCheck(claim_id=claim.claim_id, drug=claim.drug)
    if not doses:
        return base.model_copy(update={"failed": StrictReason.VALUE_NOT_IN_INTERVENTION_CLAIMS,
                                       "detail": "the claim asserts no dose quantity"})
    same_dim = [d for d in doses if d.mention.dimension == q.dimension]
    if not same_dim:
        return base.model_copy(update={
            "failed": StrictReason.INCOMPATIBLE_UNIT,
            "claim_quantity": ", ".join(d.mention.raw for d in doses),
            "detail": f"{q.raw} is {q.dimension}; the claim asserts "
                      + ", ".join(sorted({d.mention.dimension for d in doses})),
        })
    value_ok = [d for d in same_dim if numeric.mentions_compatible(q, d.mention)]
    if not value_ok:
        return base.model_copy(update={
            "failed": StrictReason.VALUE_NOT_IN_INTERVENTION_CLAIMS,
            "claim_quantity": ", ".join(d.mention.raw for d in same_dim),
            "detail": f"{q.raw} is not the claim's value",
        })
    failures: list[CandidateCheck] = []
    for hit in value_ok:
        result = _check_dose(q, q_cap, q_pop, q_freqs, q_routes, claim, hit, base, unread)
        if result.failed is None:
            return result
        failures.append(result)
    return max(failures, key=lambda c: _CHECK_ORDER.index(c.failed))


def _check_dose(q, q_cap, q_pop, q_freqs, q_routes, claim, hit: ClaimDose, base,
                unread: tuple[str | None, str] = (None, "")) -> CandidateCheck:
    upd: dict = {"claim_quantity": hit.mention.raw}

    def fail(reason: StrictReason, detail: str) -> CandidateCheck:
        return base.model_copy(update={**upd, "failed": reason, "detail": detail})

    if not hit.paired:
        return fail(StrictReason.AMBIGUOUS_VALUE_UNIT_PAIRING,
                    f"the claim's value {claim.value!r} and unit {claim.unit!r} do not pair "
                    f"one-to-one, so {hit.mention.raw} is a guessed combination")
    q_role = q_cap  # the sentence's role: "dose", "maximum" or "minimum"
    if hit.role != q_role:
        if hit.role == "maximum" and q_role == "dose":
            return fail(StrictReason.CAP_IS_NOT_A_DOSE,
                        f"the claim's {hit.mention.raw} is a maximum; the sentence gives {q.raw} as the dose")
        if q_role == "maximum" and hit.role == "dose":
            return fail(StrictReason.DOSE_IS_NOT_A_CAP,
                        f"the sentence gives {q.raw} as a maximum; the claim gives {hit.mention.raw} as a dose")
        return fail(StrictReason.ROLE_MISMATCH,
                    f"the sentence gives {q.raw} as a {q_role}; the claim gives {hit.mention.raw} as a {hit.role}")
    established = {"value_unit": "paired", "role": q_role}

    c_pop = population_of(claim.population or "")
    if not populations_compatible(q_pop, c_pop):
        return fail(StrictReason.INCOMPATIBLE_POPULATION,
                    f"sentence population {q_pop}; claim population {claim.population!r}")
    established["population"] = (
        "not_stated_in_sentence" if q_pop is None
        else "mixed_in_sentence" if q_pop == "mixed"
        else "not_stated_in_claim" if c_pop is None
        else "mixed_in_claim" if c_pop == "mixed"
        else "verified"
    )

    c_routes = routes_in(claim.route or "")
    if q_routes and c_routes and not q_routes <= c_routes:
        return fail(StrictReason.INCOMPATIBLE_ROUTE,
                    f"sentence route {sorted(q_routes)}; claim route {claim.route!r}")
    established["route"] = (
        "not_stated_in_sentence" if not q_routes
        else "not_stated_in_claim" if not c_routes
        else "verified"
    )

    unread_text, after = unread
    verbatim = False
    if unread_text is not None:
        # Wording the normaliser cannot read is verified only when it repeats
        # the claim's OWN frequency text ("in 4 divided doses with meals and at
        # bedtime", gi n15). Anything else is unverified, never a pass.
        own = " ".join((claim.frequency or "").lower().split())
        text = " ".join(after.lower().split())
        rest = text.replace(own, " ", 1) if own else text
        rest_ok = unrecognized_frequency(rest) is None and all(
            any(abs(h - c) < 1e-6 for c in (hit.intervals or [])) for _, h, _ in frequencies_in(rest)
        )
        # The claim's own wording verifies only when NOTHING else in the
        # window speaks of frequency ("4 mg daily, or every other day" does).
        if own and own in text and rest_ok:
            verbatim = True
        else:
            return fail(StrictReason.FREQUENCY_UNRECOGNIZED,
                        f"the sentence states a frequency the check cannot read ({unread_text!r}) and it "
                        f"is not the claim's own wording ({claim.frequency!r})")
    if q_freqs:
        if hit.intervals is None:
            return fail(StrictReason.FREQUENCY_UNVERIFIABLE,
                        f"the claim states no recognisable frequency ({claim.frequency!r})")
        # EVERY frequency the sentence gives this dose must be the claim's:
        # "every 12 hours, or every 6 hours in severe cases" asserts both.
        matches = all(any(abs(qf - h) < 1e-6 for h in hit.intervals) for qf in q_freqs)
        q_freq = next((qf for qf in q_freqs if not any(abs(qf - h) < 1e-6 for h in hit.intervals)),
                      q_freqs[0])
        if hit.step == "unresolved":
            if matches:
                return fail(StrictReason.REGIMEN_STEP_UNRESOLVED,
                            f"{claim.claim_id} is a multi-step regimen ({claim.value!r} / "
                            f"{claim.frequency!r}); which step {hit.mention.raw} is, and so its "
                            "frequency, is not established")
            return fail(StrictReason.FREQUENCY_NOT_IN_SAME_CLAIM,
                        f"sentence interval {_fmt_interval(q_freq)}; claim frequency {claim.frequency!r}")
        if not matches:
            step = " for this step of the regimen" if hit.step == "paired_step" else ""
            return fail(StrictReason.FREQUENCY_NOT_IN_SAME_CLAIM,
                        f"sentence interval {_fmt_interval(q_freq)}; claim frequency "
                        f"{claim.frequency!r}{step}")
        established["frequency"] = "verified"
    else:
        established["frequency"] = "not_stated_in_sentence"
    if verbatim:
        established["frequency"] = "verified_verbatim"
    established["regimen_step"] = "paired_step" if hit.step == "paired_step" else "single_step"
    if hit.step == "unresolved":
        # No frequency in the sentence, so nothing depends on the step; but
        # the step is not established either, and the record says so.
        established["regimen_step"] = "not_needed_unresolved"
    return base.model_copy(update={**upd, "established": established})


def _fmt_interval(hours: float | None) -> str | None:
    if hours is None:
        return None
    if hours == AS_NEEDED:
        return "as needed"
    if hours == 0:
        return "single dose"
    return f"every {hours:g} h" if hours >= 1 else f"every {hours * 60:g} min"


def check_strict(packet: EvidencePacket, markdown: str, topic_id: str = "", *,
                 structural: bool = False) -> list[StrictFinding]:
    """Every dose-like mention in the text, with a strict binding verdict.

    `structural=True` adds the regimen-order and continuation checks
    (`wmed.publication.structural_checks`) as a MONOTONE post-pass: a PASS may
    be kept or downgraded with a traceable reason; a non-pass is never touched.
    The default (False) is byte-identical to the checker before 2026-10-10.
    """
    findings = _check_strict(packet, markdown, topic_id)
    if not structural:
        return findings
    from dataclasses import asdict

    from wmed.publication.structural_checks import structural_results, worst

    out = list(findings)
    for i, results in structural_results(packet, markdown, findings).items():
        records = [asdict(r) for r in results]
        w = worst(results)
        update: dict = {"structural": records}
        if w is not None:
            update |= {"reason": StrictReason(w.reason),
                       "detail": f"{w.detail} [{w.check}: {w.rule}]"}
        out[i] = findings[i].model_copy(update=update)
    return out


def _check_strict(packet: EvidencePacket, markdown: str, topic_id: str = "") -> list[StrictFinding]:
    """Every dose-like mention in the text, with a strict binding verdict.

    Scope: a quantity in a dose dimension that (a) has a packet drug named in
    its sentence, an earlier block of its section, or its heading; or (b) has
    a value some drug-bearing claim asserts. Anything else — a nutrition
    target with no drug in the evidence model — is outside medication scope
    and not reported.

    Where each attribute is read from:
    - drug: the sentence (the named drug nearest the dose owns it), else the
      section context (`_context_drugs`);
    - frequency and route: the dose's WINDOW — its own semicolon clause, from
      the clause start for the first dose of the clause (so "Every 12 hours,
      give dexamethasone 4 mg" is read), up to the next dose;
    - population: the dose's clause (parentheses included), else an earlier
      sentence of the same block, a label line or a heading of the section;
    - maximum: the words before the number and straight after its unit.
    """
    lex = Lexicon.of(packet)
    claims = {c.claim_id: c for c in packet.numeric_claims}
    drug_claim_ids = [c.claim_id for c in packet.numeric_claims if c.drug]
    # Counting nouns ("vials") that a DOSE claim uses as its unit. Taken from
    # medication_dose claims only: a drug claim about an approval age would
    # otherwise make "years" a dose unit.
    dose_counts = frozenset(
        u for c in packet.numeric_claims
        if c.drug and c.type is NumericClaimType.MEDICATION_DOSE
        for u in numeric.count_units_of(EvidencePacket.model_construct(numeric_claims=[c]))
    )
    doses = {cid: claim_doses(claims[cid], dose_counts) for cid in drug_claim_ids}
    vocabulary = _dose_line_vocabulary(packet)
    dose_count_words = frozenset({w for u in dose_counts for w in (u, u + "s")})

    findings: list[StrictFinding] = []
    spanned = units_with_spans(markdown)
    units = [u for u, _ in spanned]
    first_finding = 0
    for idx, u in enumerate(units):
        s = u.sentence
        _place(findings, first_finding, spanned[idx - 1][1] if idx else ())  # previous unit's findings
        first_finding = len(findings)
        # Production drops a "bibliographic" sentence whole ("referenced",
        # "participants"); a dose in one is still a dose, so it is read here
        # and the finding records that production would not have seen it.
        skipped_by_production = bool(numeric.BENIGN_SENTENCE_RE.search(s))
        benign = [b.span() for b in numeric.BENIGN_QUANTITY_RE.finditer(s)]
        malformed: list[numeric.MalformedQuantity] = []
        mentions: list[tuple[NumericMention, str]] = [
            _thousands(m) for m in numeric.extract_mentions(s, dose_counts, malformed)
            if (m.dimension in DOSE_DIMENSIONS or (m.dimension == "count" and m.unit.numerator in dose_counts))
        ]
        if skipped_by_production:
            malformed = []
            mentions = [
                _thousands(m) for m in _extract_ignoring_benign_sentence(s, dose_counts, malformed)
                if (m.dimension in DOSE_DIMENSIONS or (m.dimension == "count" and m.unit.numerator in dose_counts))
            ]
        seen = {m.offset for m, _ in mentions}
        mentions += [mp for mp in _hyphen_and_spelled(s, dose_counts) if mp[0].offset not in seen]
        mentions.sort(key=lambda mp: mp[0].offset or 0)

        named = lex.find(s)
        context_drugs, ctx_source, ctx_index = ([], None, None)
        intervening: list[str] = []
        if not named:
            context_drugs, ctx_source, ctx_index = _context_drugs(lex, units, idx, doses)
            if ctx_index is not None:
                # Every sentence between the one that settled the drug and this
                # dose: a drug named there ("Aspirin is the alternative.") is a
                # nearer candidate than the section's subject.
                # The settling sentence itself counts: "If acetazolamide is not
                # tolerated, use aspirin." settles nothing about the next dose.
                for k in range(max(ctx_index, 0), idx):
                    intervening += _candidate_drugs(units[k].sentence, lex)

        for t in _unparsed(s, lex):
            if any(a <= t[0] < b for a, b in benign):
                continue
            findings.append(StrictFinding(
                topic_id=topic_id, section=u.section, sentence=s, quantity=t[1], parse="unparsed",
                intervention=(named or context_drugs or [(0, None)])[0][1],
                intervention_source="sentence" if named else ctx_source,
                reason=StrictReason.UNPARSEABLE_DOSE_LIKE,
                production_skips_sentence=skipped_by_production,
                detail=f"dose-like text {t[1]!r} that the numeric parser cannot read; it would "
                       "escape every numeric check",
            ))

        # A dose unit whose number is malformed ("1,000,5 mg", "1.000,5 mg")
        # has no value to bind; reading a part of it is the defect this
        # replaces. It fails, whatever drug the sentence names.
        for bad in malformed:
            if bad.dimension not in DOSE_DIMENSIONS and bad.dimension != "count":
                continue
            findings.append(StrictFinding(
                topic_id=topic_id, section=u.section, sentence=s, quantity=bad.raw, parse="malformed_number",
                dimension=bad.dimension,
                intervention=(named or context_drugs or [(0, None)])[0][1],
                intervention_source="sentence" if named else ctx_source,
                reason=StrictReason.UNPARSEABLE_DOSE_LIKE,
                production_skips_sentence=skipped_by_production,
                detail=f"{bad.raw!r}: the number's separators do not form one readable value, so no "
                       "dose can be read from it",
            ))

        sentence_findings: list[tuple[StrictFinding, int, int]] = []
        for i, (q, parse) in enumerate(mentions):
            start = q.offset or 0
            end = min(start + len(q.raw), len(s))
            c_start, c_end = _clause_span(s, start)
            prev_in_clause = any(c_start <= (m.offset or 0) < start for m, _ in mentions[:i])
            nxt = mentions[i + 1][0].offset if i + 1 < len(mentions) else None
            w_start = start if prev_in_clause else c_start
            # The window runs to the next dose or the end of the sentence: a
            # semicolon does not end what is said about this dose ("4 mg;
            # repeat every 12 hours").
            w_end = nxt if nxt is not None else len(s)
            # The window minus the dose itself: "1100 mg per day" is a daily
            # amount, and its "per day" is unit, not frequency.
            window = s[w_start:start] + " " + s[end:w_end]
            q_role = role_of(s[:start], s[end:])
            q_pop = population_of(_clause(s, start))
            pop_source = "clause" if q_pop else None
            if q_pop is None:
                q_pop, pop_source = _context_population(units, idx)
            q_freqs = sorted({h for _, h, _ in frequencies_in(window)})
            # Unreadable frequency wording anywhere in the window is
            # unverified ("Every other day, give dexamethasone 4 mg").
            q_unread_freq = unrecognized_frequency(window)
            q_routes = routes_in(window)

            dosed = {t for _, t in _dose_capable(named, lex, doses)}
            drugs, source = _owner(s, named, start, end, dosed), "sentence"
            if not named:
                drugs, source = context_drugs, ctx_source

            value_owners = sorted({
                cid for cid in drug_claim_ids
                if any(numeric.mentions_compatible(q, d.mention) for d in doses[cid])
            })
            if not drugs and not value_owners:
                continue  # outside medication scope

            f = StrictFinding(
                topic_id=topic_id, section=u.section, sentence=s, quantity=q.raw, offset=q.offset,
                dimension=q.dimension, parse=parse, intervention_source=source,
                population=q_pop, population_source=pop_source,
                frequency=", ".join(_fmt_interval(h) for h in q_freqs) or None,
                route=sorted(q_routes), is_cap=q_role == "maximum", role=q_role,
                reason=StrictReason.BOUND, production_skips_sentence=skipped_by_production,
            )
            # The dose's own semicolon clause is what must be a dose line:
            # "Adult AMS: 250 mg orally every 12 hours; this is the studied
            # regimen, and lower doses have not been established" asserts the
            # dose in its first clause and comments on it in the second.
            clause_text = _clause(s, start)
            if source != "sentence":
                c0, c1 = _clause_span(s, start)
                other = s[:c0] + " " + s[c1:]
                strangers = (_dose_line_strangers(clause_text, vocabulary | dose_count_words)
                             + _candidate_drugs(other, lex) + intervening)
            elif not lex.find(clause_text):
                # The sentence names a packet drug, but not in THIS dose's
                # clause ("Acetazolamide is first line; aspirin, 125 mg every
                # 12 hours, is second"): the clause must be a dose line.
                strangers = _dose_line_strangers(clause_text, vocabulary | dose_count_words)
            else:
                strangers = []
            strangers = list(dict.fromkeys(strangers))
            stranger = _stranger(s, start, end, lex, drugs if source == "sentence" else [])
            if strangers and (drugs or value_owners):
                finding = f.model_copy(update={
                    "intervention": "/".join(dict.fromkeys(t for _, t in drugs)) or None,
                    "reason": StrictReason.CONTEXT_DRUG_UNCONFIRMED,
                    "other_intervention_claim_ids": value_owners,
                    "detail": f"no packet drug is named in this dose's clause, and "
                              f"{', '.join(map(repr, strangers[:4]))} could name one; the drug is not inherited "
                              "from context",
                })
            elif stranger is not None and (drugs or value_owners):
                finding = f.model_copy(update={
                    "intervention": stranger,
                    "reason": StrictReason.UNRECOGNIZED_INTERVENTION,
                    "other_intervention_claim_ids": value_owners,
                    "detail": f"{stranger!r} directly governs {q.raw} and is not a drug the packet "
                              "knows, so the dose cannot be attributed to a packet drug"
                              + (f" (the section's drug is {drugs[0][1]})" if drugs and source != "sentence"
                                 else ""),
                })
            else:
                finding = _bind(f, q, q_role, q_pop, q_freqs, q_routes, drugs, s, start,
                                lex, claims, doses, value_owners, unread=(q_unread_freq, window))
            sentence_findings.append((finding, c_start, c_end))
        findings.extend(_maxima_in_their_doses_claim(sentence_findings, claims))
    if units:
        _place(findings, first_finding, spanned[-1][1])
    return findings


def _place(findings: list, first: int, smap: tuple[int, ...]) -> None:
    """Set the source span of findings[first:] (all from one unit) from that unit's
    character map. A quantity with no offset is located in its own sentence; if
    it cannot be located, the span stays None (recorded, never guessed)."""
    for k in range(first, len(findings)):
        f = findings[k]
        if not smap or f.source_start is not None:
            continue
        at = f.offset
        if at is None or f.sentence[at:at + len(f.quantity)] != f.quantity:
            hits = [i for i in range(len(f.sentence)) if f.sentence.startswith(f.quantity, i)]
            at = hits[0] if len(hits) == 1 else None
        if at is None or at + len(f.quantity) > len(smap) or not f.quantity:
            continue
        findings[k] = f.model_copy(update={"source_start": smap[at],
                                           "source_end": smap[at + len(f.quantity) - 1] + 1})


def _extract_ignoring_benign_sentence(
    sentence: str, count_units: frozenset[str], malformed: list | None = None
) -> list[NumericMention]:
    """Production's extractor, for a sentence its sentence-level filter drops.
    Number-level benign markers (years, n =, p-values) still apply."""
    marker = numeric.BENIGN_SENTENCE_RE
    masked = marker.sub(lambda m: "x" * len(m.group(0)), sentence)
    out = []
    bad: list = []
    for m in numeric.extract_mentions(masked, count_units, bad):
        out.append(m.model_copy(update={"sentence": sentence}))
    if malformed is not None:
        malformed.extend(b.model_copy(update={"sentence": sentence}) for b in bad)
    return out


_COORDINATION_RE = re.compile(r"\s*,?\s*(?:or|and|and/or|/|versus|vs\.?)\s*,?\s*", re.IGNORECASE)


def _owner(sentence: str, named: list[tuple[int, str]], start: int, end: int,
           dosed: set[str]) -> list[tuple[int, str]]:
    """The drugs that may own a dose in a sentence that names drugs (fail closed).

    - A named drug that DIRECTLY governs the dose owns it, whether or not the
      packet doses it: "start heparin 125 mg", "125 mg of dexamethasone".
    - Otherwise, if exactly one named drug is one the packet doses, it owns
      the dose ("nifedipine for a child whose response to oxygen ... at
      0.5 mg/kg": oxygen is not dosed in mass).
    - Otherwise every dosed named drug is a candidate owner, and the binding
      reports AMBIGUOUS ("use dexamethasone instead of acetazolamide, at
      125 mg"). Nearness is never used to choose.
    - Drugs coordinated with the owner ("X or Y", "X, or Y,", "X and Y",
      "X versus Y") over one dose all own it: ambiguous.
    """
    if not named:
        return []
    candidates = [w for w in (_governing_word(sentence, start), _following_word(sentence, end)) if w]
    owner = next((t for w in candidates for _, t in named if w.lower() in t.split()), None)
    if owner is None:
        dosed_named = sorted({t for _, t in named if t in dosed})
        if len(dosed_named) > 1:
            return [(o, t) for o, t in named if t in dosed]
        if len(dosed_named) == 1:
            owner = dosed_named[0]
        else:
            owner = _nearest_term(named, start) or named[0][1]
    group = {owner}
    ordered = sorted(named)
    changed = True
    while changed:
        changed = False
        for (o1, t1), (o2, t2) in zip(ordered, ordered[1:]):  # noqa: RUF007 - offsets, not values
            if _COORDINATION_RE.fullmatch(sentence[o1 + len(t1):o2]) and (t1 in group) != (t2 in group):
                group |= {t1, t2}
                changed = True
    return [(o, t) for o, t in named if t in group]


def _maxima_in_their_doses_claim(
    rows: list[tuple[StrictFinding, int, int]], claims: dict[str, NumericClaim],
) -> list[StrictFinding]:
    """A maximum belongs to the dose it qualifies: in "1.5 mg/kg once daily
    (maximum 40 mg)" the 40 mg must bind the claim the 1.5 mg/kg binds, not
    another claim whose statement also says "max 40 mg"."""
    out: list[StrictFinding] = []
    for f, c_start, c_end in rows:
        if f.is_cap and f.result is StrictResult.PASS:
            dose_rows = [
                g for g, a, _ in rows
                if a == c_start and not g.is_cap and g.result is StrictResult.PASS and g is not f
            ]
            if dose_rows:
                allowed = set().union(*(set(g.matched_claim_ids) for g in dose_rows))
                kept = [cid for cid in f.matched_claim_ids if cid in allowed]
                cap_pops = {population_of(claims[c].population or "") for c in f.matched_claim_ids}
                dose_pops = {population_of(claims[c].population or "") for c in allowed}
                clash = any(not populations_compatible(a, b) for a in cap_pops for b in dose_pops)
                if not kept and clash:
                    # "Acetazolamide 125 mg every 12 hours, maximum 250 mg per
                    # dose": the dose binds the ADULT claim and the maximum
                    # binds only the PEDIATRIC cap. A maximum for another
                    # population does not qualify this dose.
                    f = f.model_copy(update={
                        "reason": StrictReason.INCOMPATIBLE_POPULATION, "matched_claim_ids": [],
                        "detail": f"the maximum binds {', '.join(f.matched_claim_ids)} (population "
                                  f"{sorted(p or 'unstated' for p in cap_pops)}), but the dose it qualifies "
                                  f"binds {', '.join(sorted(allowed))} (population "
                                  f"{sorted(p or 'unstated' for p in dose_pops)})",
                    })
                elif not kept:
                    # The evidence states the maximum as its OWN claim, apart
                    # from the dose's (cold-frostbite: dose n07, maximum n08),
                    # for the same population: kept, and said so.
                    f = f.model_copy(update={
                        "detail": f.detail + f" (the maximum is its own claim, separate from the dose's "
                                             f"claim(s) {', '.join(sorted(allowed))})",
                    })
                elif kept != f.matched_claim_ids:
                    f = f.model_copy(update={
                        "matched_claim_ids": kept,
                        "established_by_claim": {k: v for k, v in f.established_by_claim.items() if k in kept},
                        "detail": f.detail + f" (restricted to the claim(s) of its dose: {', '.join(kept)})",
                    })
        out.append(f)
    return out


def _bind(f, q, q_cap, q_pop, q_freqs, q_routes, drugs, s, start, lex, claims, doses, value_owners,
          unread=(None, "")):
    if not drugs:
        return f.model_copy(update={
            "reason": StrictReason.NO_MATCHING_INTERVENTION,
            "other_intervention_claim_ids": value_owners,
            "detail": f"no packet drug is named in the sentence or its section; {q.raw} is asserted "
                      f"by {', '.join(value_owners)}",
        })
    terms = list(dict.fromkeys(t for _, t in drugs))
    by_term: dict[str, list[CandidateCheck]] = {}
    for term in terms:
        # Only claims that assert a dose are candidates: a duration or a
        # timing claim about the same drug cannot own a milligram value.
        by_term[term] = [
            _check_candidate(q, q_cap, q_pop, q_freqs, q_routes, claims[cid], doses[cid], unread)
            for cid in lex.claims_by_term[term]
            if doses.get(cid)
        ]
    bound_terms = [t for t, cs in by_term.items() if any(c.failed is None for c in cs)]
    all_checks = [c for cs in by_term.values() for c in cs]
    if bound_terms:
        # More than one owner means the text does not say whose dose this is:
        # coordinated drugs ("acetazolamide or dexamethasone at 4 mg"), two
        # equidistant drugs, or a label and a nearer mention that disagree.
        if len(terms) > 1:
            return f.model_copy(update={
                "intervention": "/".join(terms),
                "candidates": all_checks,
                "reason": StrictReason.AMBIGUOUS_MULTIPLE_CANDIDATES,
                "detail": f"{len(terms)} interventions could own {q.raw} ({', '.join(terms)}) and the "
                          f"text does not say which; claims of {', '.join(bound_terms)} bind it",
            })
        term = bound_terms[0]
        bound = [c for c in by_term[term] if c.failed is None]
        matched = [c.claim_id for c in bound]
        established = {"drug": f.intervention_source or "sentence"}
        for key in ("value_unit", "role", "population", "route", "frequency", "regimen_step"):
            established[key] = "|".join(sorted({c.established.get(key, "") for c in bound}))
        by_claim = {c.claim_id: {"drug": established["drug"], **c.established} for c in bound}
        drug_pops = {population_of(claims[cid].population or "") for cid in lex.claims_by_term[term]
                     if doses.get(cid)}
        population_matters = established["population"] != "verified" and {"adult", "pediatric"} <= drug_pops
        verified = [k for k, v in established.items() if v == "verified"]
        unchecked = [f"{k}: {v}" for k, v in established.items()
                     if k in ("population", "route", "frequency") and v != "verified"]
        return f.model_copy(update={
            "intervention": term, "candidates": all_checks, "matched_claim_ids": matched,
            "reason": StrictReason.BOUND, "established": established, "established_by_claim": by_claim,
            "population_matters": population_matters,
            "detail": f"bound to {', '.join(matched)} on drug ({established['drug']}), value and unit "
                      f"({established['role']})"
                      + (f"; verified {', '.join(verified)}" if verified else "")
                      + (f"; NOT checked: {'; '.join(unchecked)}" if unchecked else ""),
        })

    # Nothing binds. Report the candidate that got furthest.
    intervention = terms[0] if len(terms) == 1 else "/".join(terms)
    other = [cid for cid in value_owners if cid not in {c.claim_id for c in all_checks}]
    reached = [c for c in all_checks if c.failed is not None]
    best = max(reached, key=lambda c: _CHECK_ORDER.index(c.failed)) if reached else None
    value_level = (StrictReason.VALUE_NOT_IN_INTERVENTION_CLAIMS, StrictReason.INCOMPATIBLE_UNIT)
    if other and (best is None or best.failed in value_level):
        return f.model_copy(update={
            "intervention": intervention, "candidates": all_checks,
            "other_intervention_claim_ids": other,
            "reason": StrictReason.VALUE_MATCHES_ONLY_OTHER_INTERVENTION,
            "detail": f"{q.raw} is asserted only by claims about another intervention "
                      f"({', '.join(other)}), not by any {intervention} claim",
        })
    if best is None:
        return f.model_copy(update={
            "intervention": intervention, "reason": StrictReason.VALUE_NOT_IN_INTERVENTION_CLAIMS,
            "detail": f"no {intervention} claim in the packet asserts a dose quantity",
        })
    near = [c for c in reached if c.failed == best.failed]
    return f.model_copy(update={
        "intervention": intervention, "candidates": all_checks,
        "other_intervention_claim_ids": other, "reason": best.failed,
        "detail": f"{best.claim_id}: {best.detail}"
                  + (f" (and {len(near) - 1} more claim(s) failing the same way)" if len(near) > 1 else ""),
    })


#: International nonproprietary-name STEMS that mark a word as a drug name.
#: Used only to notice a drug the packet does not know; a brand name or a
#: stem not listed here is not caught (REPORT, limitations).
_DRUG_STEM_RE = re.compile(
    r"\b[A-Za-z]{3,}(?:azole|prazole|olol|pril|sartan|dipine|statin|cillin|mycin|micin|floxacin|"
    r"cycline|vir|parin|setron|tron|triptan|azepam|azolam|barbital|caine|profen|fenac|semide|"
    r"thiazide|lukast|terol|sone|olone|afil|gliptin|glitazone|formin|tidine|oxetine|triptyline|"
    r"pam|zepine|peridol|lamide|pramide|mab|nib|platin|rubicin|navir|conazole)\b"
    r"|\bcef[a-z]{4,}\b",
    re.IGNORECASE,
)


def _unknown_drug_near(sentence: str, offset: int, lex: Lexicon,
                       sentence_drugs: list[tuple[int, str]]) -> str | None:
    """A drug-like word the packet does not know, in the dose's own clause and
    nearer the dose than any packet drug named in the sentence."""
    clause_start = max([m.end() for m in _CLAUSE_BREAK_RE.finditer(sentence) if m.start() < offset],
                       default=0)
    clause_end = min([m.start() for m in _CLAUSE_BREAK_RE.finditer(sentence) if m.start() >= offset],
                     default=len(sentence))
    known = [(o, o + len(t)) for o, t in lex.find(sentence)]
    nearest_known = min((abs(o - offset) for o, _ in sentence_drugs), default=None)
    best: tuple[int, str] | None = None
    for m in _DRUG_STEM_RE.finditer(sentence, clause_start, clause_end):
        if any(a <= m.start() < b for a, b in known):
            continue
        distance = abs(m.start() - offset)
        if nearest_known is not None and distance >= nearest_known:
            continue
        if best is None or distance < best[0]:
            best = (distance, m.group(0))
    return best[1] if best else None


#: Words that may stand directly before a dose without naming what is dosed:
#: verbs of giving and recommending, determiners, dose-role words, routes and
#: formulations. Any OTHER word directly governing a dose ("aspirin 125 mg",
#: "give ondansetron 4 mg") may be the drug, and when the packet does not know
#: it the dose cannot be attributed to a packet drug. A list of function
#: words, deliberately — not a list of drugs.
_GOVERNING_WORDS = frozenset(
    ["a", "an", "the", "of", "at", "to", "as", "is", "are", "was", "were", "be", "been", "being", "then", "and", "or", "with", "by", "for", "from", "in", "on", "per", "give", "gives", "given", "giving", "take", "takes", "taken", "start", "starts", "started", "starting", "continue", "continued", "add", "added", "use", "uses", "used", "using", "dose", "doses", "dosing", "dosage", "regimen", "regimens", "amount", "total", "single", "initial", "initially", "loading", "maintenance", "additional", "further", "second", "first", "repeat", "repeated", "subsequent", "subsequently", "usual", "recommended", "recommends", "recommend", "suggested", "suggests", "suggest", "standard", "typical", "studied", "lists", "list", "listed", "allows", "allow", "permits", "permit", "considers", "consider", "considering", "describes", "describe", "advises", "advise", "reports", "report", "received", "receive", "administered", "administer", "approximately", "about", "around", "roughly", "up", "most", "maximum", "max", "more", "than", "not", "no", "exceed", "exceeds", "exceeding", "least", "minimum", "min", "followed", "by", "after", "before", "orally", "oral", "iv", "im", "io", "po", "sc", "intravenous", "intravenously", "intramuscular", "intramuscularly", "intraosseous", "subcutaneous", "subcutaneously", "inhaled", "nebulized", "topical", "bolus", "infusion", "extended", "release", "slow", "sustained", "immediate", "tablet", "tablets", "capsule", "capsules", "preparation", "formulation", "divided", "daily", "once", "twice", "adult", "adults", "child", "children", "pediatric", "paediatric", "infant", "infants", "adolescent", "adolescents", "patients", "patient", "people", "persons", "person", "dose:", "every", "hourly", "h", "hours", "weight", "body", "kg", "range", "ranges", "starts"]
)


#: Words that may sit between a drug name and its dose without being either:
#: articles, routes, formulations and dose-role adjectives ("ibuprofen a
#: single oral 600 mg dose" still has ibuprofen as the nearest content word).
_FORMULATION_ABBREVIATIONS = frozenset(["er", "xr", "xl", "sr", "ir", "cr", "la", "dr", "odt", "ec"])
_INDICATION_WORDS = frozenset(["prophylaxis", "treatment", "prevention", "therapy", "regimen"])
_SKIP_BEFORE_DOSE = frozenset(
    ["a", "an", "the", "single", "initial", "loading", "maintenance", "additional", "further", "second", "first", "repeat", "total", "usual", "recommended", "standard", "typical", "daily", "extended", "release", "slow", "sustained", "immediate", "oral", "orally", "iv", "im", "io", "po", "sc", "intravenous", "intravenously", "intramuscular", "intramuscularly", "intraosseous", "inhaled", "nebulized", "subcutaneous", "subcutaneously", "topical", "bolus", "studied", "suggested"]
)


def _following_word(sentence: str, end: int) -> str | None:
    """The content word right AFTER a dose's unit: "2 mg intravenous
    epinephrine", "125 mg of aspirin". Routes, articles and "of" are skipped;
    a function word, punctuation or a number means none."""
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9-]*|\d|[:;.,()]", sentence[end:]):
        token = m.group(0)
        if not token[0].isalpha():
            return None
        lowered = token.lower()
        if lowered in _SKIP_BEFORE_DOSE or lowered == "of" or lowered in _FORMULATION_ABBREVIATIONS:
            continue
        if (lowered in _GOVERNING_WORDS or lowered in _DOSE_LINE_WORDS or lowered in numeric.UNIT_ATOMS
                or lowered in _INDICATION_WORDS):
            return None
        tail = sentence[end + m.start():]
        if _FREQ_RE.match(tail) or _FREQ_MARKER_RE.match(tail):
            return None  # "q6h", "BID", "weekly": a frequency, not a drug
        return token
    return None


def _governing_word(sentence: str, offset: int) -> str | None:
    """The content word immediately before the number at `offset`.

    Articles, routes and dose-role words are skipped, and so is a
    parenthetical aside ("Ibuprofen (if tolerated) 125 mg"). The first word
    left is the candidate. A function word, a comma, colon or semicolon, or
    another number means nothing names a drug right before this dose, and
    the answer is None.
    """
    text = sentence[:offset]
    while True:
        stripped = re.sub(r"\([^()]*\)\s*$", "", text.rstrip())
        if stripped == text.rstrip():
            break
        text = stripped
    for m in reversed(list(re.finditer(r"[A-Za-z][A-Za-z0-9-]*|\d|[:;.,]", text))):
        token = m.group(0)
        if token in (":", ";", ".", ",") or token[0].isdigit():
            return None
        lowered = token.lower()
        if lowered in _SKIP_BEFORE_DOSE or lowered in _FORMULATION_ABBREVIATIONS:
            continue
        if lowered in _GOVERNING_WORDS or lowered in numeric.UNIT_ATOMS or lowered in _INDICATION_WORDS:
            return None
        return token
    return None


def _stranger(sentence: str, offset: int, end: int, lex: Lexicon,
             sentence_drugs: list[tuple[int, str]]) -> str | None:
    """A word that may name a drug the packet does not know, and that is
    closer to the dose than any packet drug: the word directly governing the
    dose when it is not a function word, a population word or a packet drug;
    or a drug-stem word in the dose's clause."""
    known_terms = set(lex.claims_by_term)
    nearest_known = min((abs(o - offset) for o, _ in sentence_drugs), default=None)
    for word, at in ((_governing_word(sentence, offset), None), (_following_word(sentence, end), end)):
        if word is None:
            continue
        lowered = word.lower()
        # A word that is only PART of a packet drug name ("chloride" of
        # sodium chloride) is not that drug: the whole term must be there.
        if any(lowered == t or lowered in t.split() and _term_at(sentence, t, offset) for t in known_terms):
            continue
        if population_of(lowered):
            continue
        pos = sentence.rfind(word, 0, offset) if at is None else at
        if nearest_known is None or abs(pos - offset) < nearest_known:
            return word
    return _unknown_drug_near(sentence, offset, lex, sentence_drugs)


def _term_at(sentence: str, term: str, offset: int) -> bool:
    """Is the whole packet term written in the sentence near this offset?"""
    pattern = r"(?<![A-Za-z0-9])" + r"[\s-]+".join(map(re.escape, term.split())) + r"(?![A-Za-z0-9])"
    return any(abs(m.start() - offset) < 80 for m in re.finditer(pattern, sentence, re.IGNORECASE))


#: Words a DOSE LINE may contain without naming what is dosed: a sentence of
#: only these (plus numbers, units and the packet's own population and
#: indication words) may take its drug from the section. Anything else could
#: be the drug ("Aspirin: 125 mg", "Switch to aspirin 125 mg", "it retains
#: the 0.5 ng/kg/min starting rate"), so the section's drug is not inherited.
_DOSE_LINE_WORDS = frozenset(
    ["every", "hour", "hours", "h", "hr", "hrs", "min", "mins", "minute", "minutes", "day", "days", "d", "week", "weeks", "wk", "month", "months", "daily", "nightly", "twice", "thrice", "three", "four", "five", "six", "once", "times", "time", "divided", "dose", "doses", "dosing", "each", "after", "before", "until", "symptoms", "resolve", "resolved", "if", "needed", "required", "per", "kg", "body", "weight", "then", "followed", "by", "for", "up", "to", "with", "without", "meals", "food", "or", "and", "the", "a", "an", "of", "in", "on", "at", "is", "are", "be", "may", "can", "only", "also", "this", "these", "that", "it", "its", "they", "their", "regimen", "regimens", "maximum", "max", "minimum", "total", "initial", "initially", "single", "loading", "maintenance", "repeat", "repeated", "additional", "further", "second", "first", "starting", "start", "rate", "given", "give", "take", "use", "used", "recommended", "studied", "listed", "suggested", "considered", "consider", "alternative", "alternatively", "preferred", "option", "options", "adult", "adults", "child", "children", "pediatric", "paediatric", "infant", "infants", "adolescent", "adolescents", "patient", "patients", "oral", "orally", "iv", "im", "io", "po", "sc", "intravenous", "intravenously", "intramuscular", "intramuscularly", "inhaled", "subcutaneous", "topical", "bolus", "infusion", "over", "not", "no", "than", "more", "less", "least", "most", "as", "extended", "release", "slow", "sustained", "immediate", "tablet", "tablets", "capsule", "capsules", "preparation"]
)


def _dose_line_vocabulary(packet: EvidencePacket) -> frozenset[str]:
    words = set(_DOSE_LINE_WORDS) | set(_GOVERNING_WORDS) | {a.lower() for a in numeric.UNIT_ATOMS}
    for c in packet.numeric_claims:
        if not c.drug:
            continue
        for field in (c.population, c.indication, c.route, c.frequency):
            words |= {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z]+", field or "")}
    return frozenset(words)


def _dose_line_strangers(sentence: str, vocabulary: frozenset[str]) -> list[str]:
    """Words of a drug-less sentence outside the dose-line vocabulary."""
    out: list[str] = []
    for word in re.findall(r"[A-Za-z][A-Za-z0-9]+", sentence):
        lowered = word.lower()
        if lowered in vocabulary or population_of(lowered) or lowered in _FORMULATION_ABBREVIATIONS:
            continue
        if lowered not in out:
            out.append(lowered)
    return out


_GIVING_VERB_RE = re.compile(
    r"\b(?:use|uses|using|give|gives|giving|take|takes|start|starts|switch\s+to|try|tries|prescribe|"
    r"prescribes|administer|administers|add|adds|consider|considers|prefer|prefers)\s+(?:the\s+|a\s+|an\s+)?"
    r"([A-Za-z][A-Za-z0-9-]+)",
    re.IGNORECASE,
)
_CLAUSE_SUBJECT_RE = re.compile(
    r"(?:^|[.;:]\s*|^\s*[-*]\s*)([A-Za-z][A-Za-z0-9-]+)\s+(?:is|are|was|were|may|can|should|could|must)\b",
)
_NOT_A_NAME = frozenset(
    ["it", "this", "that", "these", "those", "there", "here", "which", "what", "who", "they", "we", "you", "he", "she", "one", "each", "both", "either", "neither", "the", "a", "an", "all", "some", "any", "no", "none", "dose", "doses", "dosing", "regimen", "regimens", "treatment", "therapy", "prophylaxis", "prevention", "evidence", "data", "use", "dosage", "label", "guideline", "guidelines", "review", "trial", "trials", "study", "studies", "only", "also", "then", "thus", "however", "therefore", "because", "although", "while", "when", "where", "whether", "if", "so", "such"]
)


def _candidate_drugs(text: str, lex: Lexicon) -> list[str]:
    """Words in prose that may NAME a drug the packet does not know.

    Three lexical signals, each one a place drug names stand: a drug-stem
    word; the object of a giving verb ("use aspirin", "switch to aspirin");
    a clause subject followed by is/are/may/can/should ("Aspirin is the
    alternative"). Packet drug terms are not candidates. A drug written in
    none of these positions is not found (REPORT, residual risks).
    """
    known = {w for t in lex.claims_by_term for w in t.split()}
    out: list[str] = []
    found = [m.group(0) for m in _DRUG_STEM_RE.finditer(text)]
    found += [m.group(1) for m in _GIVING_VERB_RE.finditer(text)]
    found += [m.group(1) for m in _CLAUSE_SUBJECT_RE.finditer(text)]
    for word in found:
        lowered = word.lower()
        if (lowered in known or lowered in _NOT_A_NAME or lowered in _GOVERNING_WORDS
                or lowered in numeric._STOPWORDS or population_of(lowered)):
            continue
        if lowered not in out:
            out.append(lowered)
    return out


_LABEL_LINE_RE = re.compile(r"\s*[^.:;]{1,40}:\s*")


def _context_population(units: list[TextUnit], idx: int) -> tuple[str | None, str | None]:
    """The population an earlier sentence of the same block, a label line
    ("Pediatric:") or a heading of the same section gives a dose whose own
    clause names none. Never crosses into another section."""
    here = units[idx]
    for j in range(idx - 1, -1, -1):
        prev = units[j]
        if prev.heading_chain != here.heading_chain:
            break
        pop = population_of(prev.sentence)
        if pop is None:
            continue
        if prev.block_index == here.block_index:
            return pop, "block"
        if _LABEL_LINE_RE.fullmatch(prev.sentence):
            return pop, "label"
    for heading in reversed(here.heading_chain):
        pop = population_of(heading)
        if pop is not None:
            return pop, "heading"
    return None, None


def _nearest_term(drugs: list[tuple[int, str]], offset: int) -> str | None:
    if not drugs:
        return None
    ranked = sorted(drugs, key=lambda d: abs(d[0] - offset))
    if len(ranked) > 1 and abs(ranked[0][0] - offset) == abs(ranked[1][0] - offset) and ranked[0][1] != ranked[1][1]:
        return None
    return ranked[0][1]


def _dose_capable(found: list[tuple[int, str]], lex: Lexicon, doses: dict) -> list[tuple[int, str]]:
    """Only drugs the packet doses can own a dose. "with oxygen" or "with
    heparin for 3-5 d" beside a tPA dose names a drug whose claims carry no
    mass quantity, and must not make the tPA dose ambiguous."""
    return [(o, t) for o, t in found if any(doses.get(cid) for cid in lex.claims_by_term[t])]


def _rival_subject(sentence: str, found: list[tuple[int, str]]) -> bool:
    first_off, first_term = found[0]
    for o, t in found[1:]:
        if t == first_term:
            continue
        if _COORDINATION_RE.fullmatch(sentence[first_off + len(first_term):o]):
            return True
        if re.match(r"\s+(?:is|are|was|were|may|can|should|could|must)\b", sentence[o + len(t):]):
            return True
    return False


def _context_drugs(
    lex: Lexicon, units: list[TextUnit], idx: int, doses: dict
) -> tuple[list[tuple[int, str]], str | None, int | None]:
    """The drug an earlier sentence of the SAME section makes the subject.

    Walking back, the first sentence that settles it wins:
    - a LABEL sentence, "Acetazolamide: ..." (a bold lead-in in the source);
    - a sentence naming exactly one dosed drug;
    - a sentence that BEGINS with a dosed drug ("Dexamethasone is an
      alternative for ... who cannot use acetazolamide").
    A sentence naming several dosed drugs without making one the subject
    settles nothing and is passed over (recorded as "context_after_multi");
    if nothing settles it, the section heading is tried, and then the answer
    is "no drug". Never crosses into another section.
    """
    here = units[idx]
    passed_over = False
    settled: tuple[list[tuple[int, str]], str] | None = None
    for j in range(idx - 1, -1, -1):
        prev = units[j]
        if prev.heading_chain != here.heading_chain:
            break
        found = _dose_capable(lex.find(prev.sentence), lex, doses)
        if not found:
            continue
        terms = {t for _, t in found}
        first_off, first_term = found[0]
        label = re.match(r"\s*([^:]{1,120}):", prev.sentence)
        tag = "context_after_multi" if passed_over else "context"
        # A SUBJECT sentence settles the section's drug: a label of any length
        # ("Dexamethasone for adults with HACE who cannot descend ...:"), a
        # sentence that begins with the drug ("Dexamethasone - for HACE."), or
        # a bare drug name (a bold lead-in without a colon).
        subject = bool(label and first_off < label.end()) or first_off == 0
        is_label = bool(label and first_off < label.end())
        if subject and not is_label and len(terms) > 1 and _rival_subject(prev.sentence, found):
            # A subject sentence whose OTHER dosed drug is coordinated with
            # the first ("X or Y may be used") or is itself a clause subject
            # ("X is not recommended here; Y is used instead") does not settle
            # which one the following dose is. A drug merely mentioned ("X is
            # an alternative for people who cannot use Y") does not compete.
            return [(o, t) for o, t in found], "context_conflict", j
        if subject:
            # A LABEL governs what follows it. If a nearer sentence already
            # settled a DIFFERENT drug ("Dexamethasone: ... It does not speed
            # acclimatization as acetazolamide does. - Adults: 125 mg"), the
            # two disagree, and the subject is ambiguous, not the nearer one.
            if settled is not None and settled[0][0][1] != first_term:
                return [settled[0][0], (first_off, first_term)], "context_conflict", j
            return [(first_off, first_term)], tag, j
        if settled is None:
            # A passing single-drug mention settles TENTATIVELY: an earlier
            # subject sentence naming another drug makes the subject
            # ambiguous ("Dexamethasone: ... It does not speed acclimatization
            # as acetazolamide does. - Adults: 125 mg").
            if len(terms) == 1:
                settled = (found[:1], tag, j)
            else:
                passed_over = True
    if settled is not None:
        return settled
    for heading in reversed(here.heading_chain):
        found = _dose_capable(lex.find(heading), lex, doses)
        if len({t for _, t in found}) == 1:
            first = next((k for k in range(idx) if units[k].heading_chain == here.heading_chain), idx)
            return found[:1], "heading", first - 1
    return [], None, None


def _unparsed(sentence: str, lex: Lexicon) -> list[tuple[int, str]]:
    """Dose-shaped text the parsers cannot read: a number glued to an unknown
    dose-unit token, or a packet drug immediately followed by a bare number."""
    out = [(m.start(), m.group(0)) for m in _UNKNOWN_UNIT_RE.finditer(sentence)]
    for off, term in lex.find(sentence):
        tail = sentence[off + len(term):]
        m = re.match(r"\s+(\d+(?:\.\d+)?)(?![\d.,]\d)(?!\s*(?:[-–]|to)?\s*\d)(?=\s*(?:$|[,;.)]|every|q\d|daily|"
                     r"once|twice|orally|po\b|iv\b|im\b|by\b|at\b|for\b))", tail, re.IGNORECASE)
        if m:
            out.append((off, sentence[off: off + len(term) + m.end()].strip()))
    return out


# ---------------------------------------------------------------------------
# Replay over the published corpus
# ---------------------------------------------------------------------------


def annotate_current(findings: list[StrictFinding], packet: EvidencePacket, markdown: str) -> None:
    """Attach the PRODUCTION checker's verdict on the same quantity.

    Joined on (sentence, quantity as written). A strict mention production
    never extracted — a hyphenated or spelled dose — is "not_checked", which
    is exactly the silent non-coverage PR 1 is characterising.
    """
    report = numeric.check_numeric_preservation(packet, markdown)
    pool: dict[tuple[str, str], list[numeric.NumericFinding]] = {}
    for f in report.findings:
        pool.setdefault((f.sentence, f.quantity), []).append(f)
    for f in findings:
        hits = pool.get((f.sentence, f.quantity))
        if f.parse not in ("production", "thousands_separator") or not hits:
            f.current_status = "not_checked"
            continue
        cur = hits.pop(0) if len(hits) > 1 else hits[0]
        f.current_status = cur.status.value
        f.current_matched_claim_id = cur.matched_claim_id or cur.nearest_claim_id


def current_passes(status: str | None) -> bool:
    """Does the production gate let this quantity through today?

    MANUAL_REVIEW does not block (`numeric.BLOCKING_STATUSES`), and neither
    does a quantity production never extracted.
    """
    return status not in {s.value for s in numeric.BLOCKING_STATUSES}


class ChapterReplay(BaseModel):
    topic_id: str
    report_path: str
    packet_path: str
    candidate_sha256: str
    accepted_candidate_sha256: str | None = None
    packet_sha256: str | None = None
    findings: list[StrictFinding] = Field(default_factory=list)
    #: Inputs the replay needed and did not find, or could not read. A chapter
    #: with any entry here was NOT replayed (or not fully), and says so.
    missing: list[str] = Field(default_factory=list)

    @property
    def identity_ok(self) -> bool:
        return self.accepted_candidate_sha256 == self.candidate_sha256


def replay_published(root) -> list[ChapterReplay]:
    """Strict replay over every published chapter and its durable packet.

    Reads `knowledge/reports/<topic>.md` and
    `knowledge/published/<topic>/evidence-packet.json`, the same pair the
    publication provenance check binds. Writes nothing.

    Every topic that has EITHER a report or a published directory gets an
    entry. One whose report, packet or acceptance record is absent or
    unreadable is listed with `missing` set rather than silently skipped: a
    replay that quietly covers 19 of 20 chapters would read as clean.
    """
    from pathlib import Path

    from wmed.models.acceptance import FinalAcceptanceRecord
    from wmed.publication.identity import candidate_digest, packet_digest
    from wmed.publication.publish import split_frontmatter

    root = Path(root)
    reports_dir = root / "knowledge" / "reports"
    published_dir = root / "knowledge" / "published"
    topics = sorted(
        {p.stem for p in reports_dir.glob("*.md")}
        | {p.name for p in published_dir.iterdir() if p.is_dir()} if published_dir.is_dir()
        else {p.stem for p in reports_dir.glob("*.md")}
    )
    out: list[ChapterReplay] = []
    for tid in topics:
        report = reports_dir / f"{tid}.md"
        pdir = published_dir / tid
        packet_path = pdir / "evidence-packet.json"
        acc_path = pdir / "final-acceptance.json"
        entry = ChapterReplay(
            topic_id=tid,
            report_path=str(report.relative_to(root)),
            packet_path=str(packet_path.relative_to(root)),
            candidate_sha256="",
        )
        missing: list[str] = []
        text = None
        if not report.is_file():
            missing.append(f"report {entry.report_path}")
        else:
            try:
                text = report.read_text()
            except (OSError, UnicodeDecodeError) as exc:
                missing.append(f"report {entry.report_path} cannot be read: {exc.__class__.__name__}")
        packet = None
        packet_text = None
        if not packet_path.is_file():
            missing.append(f"evidence packet {entry.packet_path}")
        else:
            try:
                packet_text = packet_path.read_text()
            except (OSError, UnicodeDecodeError) as exc:
                missing.append(f"evidence packet {entry.packet_path} cannot be read: {exc.__class__.__name__}")
        if packet_text is not None:
            entry.packet_sha256 = packet_digest(packet_text)
            try:
                packet = EvidencePacket.model_validate_json(packet_text)
            except ValueError as exc:
                missing.append(f"evidence packet {entry.packet_path} does not parse: {str(exc)[:120]}")
        if acc_path.is_file():
            try:
                entry.accepted_candidate_sha256 = (
                    FinalAcceptanceRecord.model_validate_json(acc_path.read_text()).candidate_sha256
                )
            except (ValueError, OSError) as exc:
                missing.append(f"final acceptance {acc_path.relative_to(root)} does not parse: {str(exc)[:120]}")
        else:
            missing.append(f"final acceptance {acc_path.relative_to(root)}")
        if text is not None:
            entry.candidate_sha256 = candidate_digest(text)
        if text is not None and packet is not None:
            _, body = split_frontmatter(text)
            entry.findings = check_strict(packet, body, topic_id=tid)
            annotate_current(entry.findings, packet, body)
        entry.missing = missing
        out.append(entry)
    return out


def replay_rows(replays: list[ChapterReplay]) -> list[dict]:
    """One flat, machine-readable row per in-scope dose mention."""
    rows: list[dict] = []
    for ch in replays:
        for f in ch.findings:
            rows.append({
                "topic_id": ch.topic_id,
                "section": f.section,
                "sentence": f.sentence,
                "quantity": f.quantity,
                "parse": f.parse,
                "dimension": f.dimension,
                "intervention": f.intervention,
                "intervention_source": f.intervention_source,
                "population": f.population,
                "frequency": f.frequency,
                "route": f.route,
                "is_cap": f.is_cap,
                "matched_claim_ids": f.matched_claim_ids,
                "established": f.established,
                "established_by_claim": f.established_by_claim,
                "population_source": f.population_source,
                "population_matters": f.population_matters,
                "role": f.role,
                "production_skips_sentence": f.production_skips_sentence,
                "other_intervention_claim_ids": f.other_intervention_claim_ids,
                "reason": f.reason.value,
                "detail": f.detail,
                "current_status": f.current_status,
                "current_claim_id": f.current_matched_claim_id,
                "current_gate": "pass" if current_passes(f.current_status) else "block",
                "strict_gate": f.result.value,
                "newly_failing": current_passes(f.current_status) and f.result is not StrictResult.PASS,
                "binding_changed": (
                    f.result is StrictResult.PASS
                    and f.current_matched_claim_id is not None
                    and f.current_matched_claim_id not in f.matched_claim_ids
                ),
            })
    return rows


def replay_document(replays: list[ChapterReplay]) -> dict:
    """The replay artifact: identities, per-chapter counts, rows."""
    rows = replay_rows(replays)
    warnings = [] if replays else [
        "no published chapters found (no knowledge/reports/*.md, no knowledge/published/*/)"
    ]
    return {
        "record": "numeric-claim strict replay (diagnostic; non-blocking)",
        "warnings": warnings,
        "chapters": [
            {
                "topic_id": ch.topic_id,
                "report": ch.report_path,
                "packet": ch.packet_path,
                "candidate_sha256": ch.candidate_sha256,
                "accepted_candidate_sha256": ch.accepted_candidate_sha256,
                "identity_ok": ch.identity_ok,
                "packet_sha256": ch.packet_sha256,
                "missing_inputs": ch.missing,
                "replayed": not any(m.startswith(("report", "evidence packet")) for m in ch.missing),
                "dose_mentions": len(ch.findings),
                "strict": {r.value: sum(1 for f in ch.findings if f.result is r) for r in StrictResult},
            }
            for ch in replays
        ],
        "totals": {
            "chapters": len(replays),
            "dose_mentions": len(rows),
            "strict_pass": sum(r["strict_gate"] == "pass" for r in rows),
            "strict_fail": sum(r["strict_gate"] == "fail" for r in rows),
            "strict_indeterminate": sum(r["strict_gate"] == "indeterminate" for r in rows),
            "current_block": sum(r["current_gate"] == "block" for r in rows),
            "newly_failing": sum(r["newly_failing"] for r in rows),
            "binding_changed": sum(r["binding_changed"] for r in rows),
            "not_checked_by_production": sum(r["current_status"] == "not_checked" for r in rows),
            "pass_population_unverified_where_it_matters": sum(
                r["strict_gate"] == "pass" and r["population_matters"] for r in rows
            ),
            "chapters_with_missing_inputs": sum(bool(ch.missing) for ch in replays),
            "chapters_not_replayed": sum(
                any(m.startswith(("report", "evidence packet")) for m in ch.missing) for ch in replays
            ),
        },
        "rows": rows,
    }


def render_markdown(doc: dict) -> str:
    """A concise human report of a replay document."""
    t = doc["totals"]
    out = [
        "# Numeric-claim strict replay (diagnostic, non-blocking)",
        "",
        f"- chapters replayed: **{t['chapters']}**; in-scope medication dose mentions: **{t['dose_mentions']}**",
        (
            f"- strict result: **{t['strict_pass']} pass**, **{t['strict_fail']} fail**, "
            f"**{t['strict_indeterminate']} indeterminate**"
        ),
        f"- current gate blocks: **{t['current_block']}**; **newly failing under strict: {t['newly_failing']}**",
        f"- strict binding differs from the current gate's claim: **{t['binding_changed']}**",
        f"- quantities production never extracted: **{t['not_checked_by_production']}**",
        (f"- chapters with missing or unreadable inputs: **{t['chapters_with_missing_inputs']}** "
         f"(not replayed: **{t['chapters_not_replayed']}**)"),
        "",
        "## Chapters",
        "",
        "| topic | identity | dose mentions | pass | fail | indeterminate |",
        "|---|---|---|---|---|---|",
    ]
    for ch in doc["chapters"]:
        s = ch["strict"]
        out.append(
            f"| {ch['topic_id']} | {'ok' if ch['identity_ok'] else 'MISMATCH'} `{ch['candidate_sha256'][:12]}` "
            f"| {ch['dose_mentions']} | {s['pass']} | {s['fail']} | {s['indeterminate']} |"
        )

    def table(title: str, rows: list[dict]) -> None:
        out.extend(["", f"## {title}", ""])
        if not rows:
            out.append("None.")
            return
        out.append("| topic | quantity | intervention (source) | population | frequency | strict claim(s) | "
                   "current | reason | sentence |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            sentence = r["sentence"].replace("|", "\\|")
            out.append(
                f"| {r['topic_id']} | {r['quantity']} | {r['intervention'] or '-'} ({r['intervention_source'] or '-'}) "
                f"| {r['population'] or '-'} | {r['frequency'] or '-'} | {', '.join(r['matched_claim_ids']) or '-'} "
                f"| {r['current_status']} → {r['current_claim_id'] or '-'} | {r['reason']} | {sentence[:220]} |"
            )

    missing = [ch for ch in doc["chapters"] if ch["missing_inputs"]]
    out.extend(["", "## Missing or unreadable replay inputs", ""])
    out.extend([f"- {ch['topic_id']}: {'; '.join(ch['missing_inputs'])}" for ch in missing] or ["None."])

    rows = doc["rows"]
    passing = [r for r in rows if r["strict_gate"] == "pass"]
    out.extend(["", "## What the passing bindings establish", "",
                ("Only `verified` means the sentence stated the attribute and the bound claim stated a "
                 "compatible one. Every other state records what was NOT checked."), "",
                "| attribute | state | passing mentions |", "|---|---|---|"])
    for key in ("drug", "value_unit", "role", "population", "route", "frequency", "regimen_step"):
        counts: dict[str, int] = {}
        for r in passing:
            state = r["established"].get(key, "")
            counts[state] = counts.get(state, 0) + 1
        for state, n in sorted(counts.items()):
            out.append(f"| {key} | {state} | {n} |")

    table("Newly failing under strict matching", [r for r in rows if r["newly_failing"]])
    table("Passing, but population not verified for a drug dosed differently by population",
          [r for r in rows if r["strict_gate"] == "pass" and r["population_matters"]])
    table("Strict binding differs from the current gate's claim",
          [r for r in rows if r["binding_changed"]])
    table("Quantities production never extracted",
          [r for r in rows if r["current_status"] == "not_checked"])
    table("Quantities re-read with a thousands separator",
          [r for r in rows if r["parse"] == "thousands_separator"])
    return "\n".join(out) + "\n"
