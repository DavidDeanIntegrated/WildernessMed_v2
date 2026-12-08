"""Deterministic numeric preservation: did a draft invent or alter a number?

INVARIANT
    A numeric assertion is preserved only when the system can establish
    compatibility across VALUE + UNIT + PHYSICAL DIMENSION + QUANTITY ROLE +
    CLINICAL CONTEXT. A matching number alone is never sufficient, and a
    matching NUMERATOR alone is never sufficient either.

This runs BEFORE the paid verifier. Every numeric defect the verifier used to
find cost a full verification to discover, and the revise->verify loop could
introduce one as fast as verification found it.

**Why the unit is parsed rather than looked up.** The first version of this
module mapped a unit STRING to a single dimension, which silently discarded
everything after the slash: `mg/mL` became `mass`, `°C/hour` became
`temperature`, `m/day` became `distance`. A rate, a concentration and an
absolute quantity were therefore the same assertion, and the layer certified
"rewarm at 32 °C per hour" as preserved from a claim that says the core
temperature threshold is 32 °C. Units are now PARSED into a numerator and a
denominator chain, so a compound unit keeps its shape and `mg != mg/mL`.

**Why dimension is not enough either.** Core, water, ambient and device
temperatures are all temperatures; a CPR interval, a burial duration and a
transport time are all durations; a serum concentration and an administered
amount are both about the same substance. Same dimension, different QUANTITY
ROLE. The role is derived generally — from the modifier attached to the
measured noun ("**core** temperature", "**burial** duration") — never from a
per-topic keyword list. A role the parser cannot establish is INDETERMINATE,
and an indeterminate role can never produce a PRESERVED verdict against a
packet claim whose own role is known.

**Direction of the check.** The packet's `NumericClaim`s are already structured
— drug, population, value, unit, route, frequency, indication — so the question
asked here is "does some packet claim COVER this sentence?", not "can I parse
this sentence into a claim?".

**Precision over recall, deliberately.** A false block costs a revision cycle
on a correct chapter and teaches the operator to distrust the gate. So:

- only quantities in a HIGH-RISK dimension are considered at all;
- bibliography years, sample sizes, reference numbers, percentages of a cohort
  and section numbering are excluded before anything else runs;
- a quantity whose role and context cannot be established returns
  MANUAL_REVIEW rather than passing silently OR blocking.

`NumericClaim.value` is prose, not a parsed quantity — real packets carry
values like "generally >2500; possible as low as 2000" — so a claim contributes
EVERY quantity found in its statement and in its value/unit fields.
"""

from __future__ import annotations

import os
import re
from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket, NumericClaim, NumericClaimType

# ---------------------------------------------------------------------------
# Units: atoms, then composition
# ---------------------------------------------------------------------------

#: One unit ATOM -> (dimension of that atom, canonical spelling, factor to the
#: dimension's base unit). Only atoms live here; compound units are COMPOSED
#: from them at parse time, which is what keeps `mg` and `mg/mL` distinct.
#:
#: `factor` is exact where a conversion is exact. Temperature is deliberately
#: absent from the factor mechanism: it needs an offset, and an offset applied
#: to a temperature DELTA is wrong, so temperatures convert through their own
#: function below.
UNIT_ATOMS: dict[str, tuple[str, str, float]] = {
    # mass
    # Nanograms (2026-09-07): prostacyclin-analogue infusions are labeled in
    # ng/kg/min; without the atom such a dose was invisible to every numeric
    # check, including the label-native gate.
    "ng": ("mass", "ng", 0.000001), "nanogram": ("mass", "ng", 0.000001),
    "nanograms": ("mass", "ng", 0.000001),
    "mcg": ("mass", "mcg", 0.001), "µg": ("mass", "mcg", 0.001),
    "ug": ("mass", "mcg", 0.001), "microgram": ("mass", "mcg", 0.001),
    "micrograms": ("mass", "mcg", 0.001),
    "mg": ("mass", "mg", 1.0), "milligram": ("mass", "mg", 1.0),
    "milligrams": ("mass", "mg", 1.0),
    "g": ("mass", "g", 1000.0), "gram": ("mass", "g", 1000.0),
    "grams": ("mass", "g", 1000.0),
    # body weight, kept apart from mass: "per kg" is a weight basis, and
    # treating it as mass would make mg/kg look like a plain ratio of masses.
    "kg": ("body_weight", "kg", 1.0), "kilogram": ("body_weight", "kg", 1.0),
    "kilograms": ("body_weight", "kg", 1.0),
    # volume
    "ml": ("volume", "mL", 1.0), "millilitre": ("volume", "mL", 1.0),
    "milliliter": ("volume", "mL", 1.0), "cc": ("volume", "mL", 1.0),
    "l": ("volume", "L", 1000.0), "litre": ("volume", "L", 1000.0),
    "liter": ("volume", "L", 1000.0), "litres": ("volume", "L", 1000.0),
    "liters": ("volume", "L", 1000.0),
    # dL: glucose and haemoglobin thresholds are written mg/dL, g/dL (#82).
    "dl": ("volume", "dL", 100.0), "decilitre": ("volume", "dL", 100.0), "deciliter": ("volume", "dL", 100.0),
    # amount of substance
    "mmol": ("molar_amount", "mmol", 1.0), "millimole": ("molar_amount", "mmol", 1.0),
    "millimoles": ("molar_amount", "mmol", 1.0),
    "mol": ("molar_amount", "mol", 1000.0), "mole": ("molar_amount", "mol", 1000.0),
    "meq": ("molar_amount", "mEq", 1.0),
    "iu": ("molar_amount", "IU", 1.0), "unit": ("molar_amount", "unit", 1.0),
    "units": ("molar_amount", "unit", 1.0),
    # distance
    "m": ("distance", "m", 1.0), "metre": ("distance", "m", 1.0),
    "metres": ("distance", "m", 1.0), "meter": ("distance", "m", 1.0),
    "meters": ("distance", "m", 1.0),
    "km": ("distance", "km", 1000.0), "kilometre": ("distance", "km", 1000.0),
    "kilometres": ("distance", "km", 1000.0), "kilometer": ("distance", "km", 1000.0),
    "kilometers": ("distance", "km", 1000.0),
    "ft": ("distance", "ft", 0.3048), "feet": ("distance", "ft", 0.3048),
    "foot": ("distance", "ft", 0.3048),
    # temperature (converted by function, never by factor)
    "c": ("temperature", "degC", 1.0), "°c": ("temperature", "degC", 1.0),
    "celsius": ("temperature", "degC", 1.0),
    "f": ("temperature", "degF", 1.0), "°f": ("temperature", "degF", 1.0),
    "fahrenheit": ("temperature", "degF", 1.0),
    # time
    "s": ("time", "s", 1 / 60), "sec": ("time", "s", 1 / 60),
    "secs": ("time", "s", 1 / 60), "second": ("time", "s", 1 / 60),
    "seconds": ("time", "s", 1 / 60),
    "min": ("time", "min", 1.0), "mins": ("time", "min", 1.0),
    "minute": ("time", "min", 1.0), "minutes": ("time", "min", 1.0),
    "h": ("time", "h", 60.0), "hr": ("time", "h", 60.0), "hrs": ("time", "h", 60.0),
    "hour": ("time", "h", 60.0), "hours": ("time", "h", 60.0),
    "d": ("time", "day", 1440.0),
    "day": ("time", "day", 1440.0), "days": ("time", "day", 1440.0),
    "week": ("time", "week", 10080.0), "weeks": ("time", "week", 10080.0),
    # `wk` is how ACSM writes a return-to-activity interval; a packet claim
    # recorded in it contributed nothing and the chapter's "2 to 4 weeks" was
    # refused as unsupported (heat illness, 2026-09-08).
    "wk": ("time", "week", 10080.0), "wks": ("time", "week", 10080.0),
    # YEAR: implemented as its own `age` dimension and STAGED, not enabled.
    # See AGE_ATOMS below and `year_units_enabled()`. Kept out of `time` on
    # purpose: in `time` an age cross-matches durations ("12 years" compared
    # against "1 h"), which produces the wrong finding KIND even when the
    # finding is right.
    # energy — defibrillation energy was invisible to this layer entirely
    "j": ("energy", "J", 1.0), "joule": ("energy", "J", 1.0),
    "joules": ("energy", "J", 1.0),
    # pressure
    "mmhg": ("pressure", "mmHg", 1.0), "kpa": ("pressure", "kPa", 7.50062),
    "cmh2o": ("pressure", "cmH2O", 0.735559),
    # proportion
    "%": ("proportion", "%", 1.0), "percent": ("proportion", "%", 1.0),
}

#: Year spellings, as their own dimension (backlog item 18).
#:
#: Ages are quantities the gate should see: "children under 2 years" and
#: "adults aged 65 years or older" are clinical thresholds. They are NOT
#: durations — an age in the `time` family cross-matches a rewarming interval
#: — so `age` is a separate dimension that composes with nothing.
#:
#: NOT merged into UNIT_ATOMS by default. Enabling it makes the numeric gate
#: require an evidence binding for five sentences in three PUBLISHED chapters
#: (frostbite, hypothermia, pit viper), which would block their next
#: republication until a physician reconciles them. That is a clinical
#: decision, not an engineering one: see docs/year-unit-reconciliation-2026-
#: 09-12.md for the exact sentences and `wmed audit-year-units` to regenerate
#: the list.
AGE_ATOMS: dict[str, tuple[str, str, float]] = {
    "y": ("age", "y", 1.0), "yr": ("age", "y", 1.0), "yrs": ("age", "y", 1.0),
    "year": ("age", "y", 1.0), "years": ("age", "y", 1.0),
    "yo": ("age", "y", 1.0),
    # MONTHS are deliberately absent. "infants under 6 months" is an age and
    # "3 months of therapy" is a duration, and nothing in the token decides
    # which — putting them in `age` turned frostbite's "complete demarcation
    # may take 1-3 months" into an age question. An ambiguous quantity stays
    # ambiguous until evidence resolves it; `wmed audit-numerics` already
    # reports `mo` as a unit this pipeline cannot lex, which is the true and
    # actionable statement.
}

#: numerator dimension + denominator dimensions -> the composed dimension name.
#: Anything not named here composes to "<numerator>_per_<denominator>", which is
#: still a DISTINCT dimension — an unnamed compound never collapses into its
#: numerator.
COMPOSED_DIMENSIONS: dict[tuple[str, tuple[str, ...]], str] = {
    ("temperature", ()): "absolute_temperature",
    ("temperature", ("time",)): "temperature_rate",
    ("mass", ()): "mass",
    ("mass", ("volume",)): "mass_concentration",
    ("mass", ("body_weight",)): "mass_per_weight",
    ("mass", ("body_weight", "time")): "mass_per_weight_rate",
    ("mass", ("time",)): "mass_rate",
    ("molar_amount", ()): "molar_amount",
    ("molar_amount", ("volume",)): "molar_concentration",
    ("volume", ()): "volume",
    ("volume", ("time",)): "flow_rate",
    ("distance", ()): "distance",
    ("distance", ("time",)): "distance_rate",
    ("time", ()): "time",
    ("energy", ()): "energy",
    ("pressure", ()): "pressure",
    ("proportion", ()): "proportion",
    ("count", ()): "count",
    ("count", ("time",)): "frequency",
    ("body_weight", ()): "body_weight",
    ("age", ()): "age",
}

#: Dimensions whose numbers are actionable enough to gate on. `proportion` is
#: excluded: an incidence percentage is epidemiology, and blocking on those
#: would flag most of a Risk Factors section.
HIGH_RISK_DIMENSIONS = frozenset(
    {
        "absolute_temperature", "temperature_rate",
        "mass", "mass_concentration", "mass_per_weight", "mass_per_weight_rate",
        "mass_rate",
        "molar_amount", "molar_concentration",
        "volume", "flow_rate",
        # Per-body-weight volumes, amounts and energies (#82, 2026-10-08):
        # "20 mL/kg IV", "6 to 8 mL/kg" tidal volume, "100 units/kg" heparin,
        # "2 J/kg" defibrillation were parsed but never checked.
        "volume_per_body_weight", "volume_per_body_weight_per_time",
        "molar_amount_per_body_weight", "molar_amount_per_body_weight_per_time",
        "energy_per_body_weight",
        "distance", "distance_rate",
        "time", "frequency",
        "energy", "pressure",
        "count",
        # An age is a clinical threshold ("children under 2 years"), so it
        # gates like one. Reachable only while the year atoms are enabled
        # (AGE_ATOMS / year_units_enabled), which is off by default.
        "age",
    }
)


def year_units_enabled() -> bool:
    """Is the year/age atom active in this process?

    Off by default. Turned on by ``WMED_YEAR_UNITS=1`` so the engineering can
    be exercised, audited and tested without changing what the publication
    gate demands of eight published chapters. Enabling it in production is a
    physician's call, not a flag someone flips.
    """
    return os.environ.get("WMED_YEAR_UNITS", "").strip() in {"1", "true", "yes", "on"}


def unit_atoms() -> dict[str, tuple[str, str, float]]:
    """The atom table this process lexes with."""
    return {**UNIT_ATOMS, **AGE_ATOMS} if year_units_enabled() else UNIT_ATOMS


class Unit(BaseModel):
    """A parsed unit expression, numerator and denominators kept apart."""

    raw: str
    numerator: str            # canonical atom spelling, e.g. "mg"
    denominators: tuple[str, ...] = ()   # canonical atoms, e.g. ("mL",)
    dimension: str
    #: The dimension of the NUMERATOR ATOM alone, recorded at parse time. It is
    #: stored rather than derived because deriving it meant looking the
    #: canonical spelling ("degC") back up in a table keyed by raw spellings
    #: ("c", "°c"), which silently failed and took the rate-vs-absolute check
    #: with it.
    numerator_dimension: str
    #: Factor from this unit to the dimension's base unit. None for
    #: temperature, which converts by function.
    factor: float | None = None

    @property
    def normalized(self) -> str:
        return "/".join((self.numerator, *self.denominators))

    @property
    def base_dimension(self) -> str:
        """The dimension of the NUMERATOR alone.

        Used to recognise that `°C` and `°C/hour` are the same physical FAMILY,
        and therefore that swapping one for the other is a dimension mismatch
        worth blocking rather than two unrelated quantities.
        """
        return self.numerator_dimension


#: Trailing words that qualify a unit without being one. "per dose" says which
#: dose the milligrams are, not what they measure.
DROPPABLE_UNIT_TAILS = frozenset(["dose", "doses", "administration", "application"])

#: SI PRODUCT NOTATION. Guidelines write a rate as `°C·h⁻¹` at least as often as
#: `°C/h`, and the two are the same physical quantity. Before this, the
#: middle-dot form was unparseable, so a rate claim was read as an absolute
#: quantity and a correct chapter sentence was convicted of a dimension
#: violation. `mL·kg⁻¹·h⁻¹`, `L·min⁻¹` and `mg·kg⁻¹` are the same shape.
_PRODUCT_SEPARATORS = "·⋅∙"
#: Superscript digits, for reciprocal exponents written the typographic way.
_SUPERSCRIPT_DIGITS = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4"}
#: An exponent suffix on a unit atom: ⁻¹ / ^-1 / -1 / −1 / (-1). The
#: parenthesised spelling is how a researcher transcribes a superscript the
#: source set in type ("mmol L(-1)"); it is stored that way in a published
#: packet, so it is vocabulary this parser is answerable for.
#: The minus may be an ASCII hyphen, a true minus sign or an EN DASH: a
#: typeset "mL·h⁻¹" copied from a PDF arrives as "mL·h–1" (U+2013) as often as
#: "mL·h-1", and the 2026-09-06 pit-viper packet stored the Fab2AV infusion
#: rates exactly so. Unparsed, a rate claim contributed no quantity at all and
#: the chapter's correct "25 mL·h⁻¹" was convicted of being a wrong dilution
#: VOLUME (2026-09-07 paired benchmark, both arms). The dash forms are still
#: accepted only where the hyphen already was: after a product separator.
_EXPONENT_MINUS = "-−–"
_EXPONENT_RE = re.compile(
    rf"(?:\^\s*([{_EXPONENT_MINUS}]?)\s*(\d)|([{_EXPONENT_MINUS}])\s*(\d)|(⁻)([⁰¹²³⁴])|()([⁰¹²³⁴])"
    rf"|\(\s*([{_EXPONENT_MINUS}]?)\s*(\d)\s*\))$"
)

_UNIT_WORD = r"[°µ%A-Za-z][A-Za-z0-9]*|%"
#: A unit atom, optionally carrying a UNICODE exponent. ASCII `-1` is
#: deliberately NOT accepted on a leading atom in free text: "mg-1" in prose is
#: far more likely a hyphenated phrase than a reciprocal milligram. It IS
#: accepted after a product separator, which is unambiguous unit context.
_UNIT_ATOM_SUP = rf"(?:{_UNIT_WORD})(?:⁻?[⁰¹²³⁴])?"
_UNIT_ATOM_ANY = rf"(?:{_UNIT_WORD})(?:⁻?[⁰¹²³⁴]|\^?[{_EXPONENT_MINUS}]\d|\([{_EXPONENT_MINUS}]?\d\))?"
#: Every registered atom, longest first, for the one place the lexer must know
#: the vocabulary before parsing: SPACED SI notation.
_KNOWN_ATOM = "|".join(
    sorted((re.escape(a) for a in {**UNIT_ATOMS, **AGE_ATOMS}), key=len, reverse=True)
)
#: An explicit exponent in any accepted spelling: ⁻¹ / ^-1 / -1 / (-1).
_EXPLICIT_EXPONENT = rf"(?:⁻?[⁰¹²³⁴]|\^?\s*[{_EXPONENT_MINUS}]\s*\d|\(\s*[{_EXPONENT_MINUS}]?\s*\d\s*\))"
#: SPACED SI PRODUCT NOTATION. Journals set a concentration as `mmol L⁻¹` with a
#: thin space and no dot, and a researcher transcribes it as "mmol L−1" or
#: "mmol L(-1)". With no separator the whole string was one unknown atom, so a
#: stored CONCENTRATION contributed nothing structured — and its statement,
#: lexed without the spaced denominator, yielded a bare AMOUNT. That is the
#: silent denominator loss this module exists to prevent, reached by a
#: different door. Whitespace is a product separator ONLY when the next token
#: is a registered atom carrying an explicit exponent: "7 mmol L−1" composes,
#: "12 h post-1" and "30 mg twice" do not.
_SPACED_EXPONENT_SEP = rf"\s+(?=(?:{_KNOWN_ATOM}){_EXPLICIT_EXPONENT}(?![^\W\d_]))"
_SPACED_EXPONENT_SEP_RE = re.compile(_SPACED_EXPONENT_SEP, re.IGNORECASE)
_UNIT_SEP = rf"(?:\s*[/{_PRODUCT_SEPARATORS}]\s*|\s+per\s+|{_SPACED_EXPONENT_SEP})"
#: A unit written as a bare reciprocal, where the NUMBER is the numerator:
#: `45/min`. Boundary safety is structural rather than a lookahead — the atom is
#: captured whole and then looked up EXACTLY in `UNIT_ATOMS`, so `45/minimum`
#: captures "minimum", finds nothing, and yields no quantity.
#: The trailing guard mirrors the comparator's: a hyphen continuing into a
#: letter means a compound word ("45/second-line"), not a unit.
_UNIT_RECIPROCAL = rf"(?:/\s*(?:{_UNIT_ATOM_SUP})(?!-[^\W\d_]))"
_UNIT_EXPR = (
    rf"(?:{_UNIT_RECIPROCAL}"
    rf"|(?:{_UNIT_ATOM_SUP})(?:{_UNIT_SEP}(?:{_UNIT_ATOM_ANY})){{0,3}})"
)


def parse_unit(text: str, count_units: frozenset[str] | None = None) -> Unit | None:
    """Parse a unit EXPRESSION into numerator and denominators.

    The whole point of this function is that it refuses to throw the
    denominator away.

    `count_units` are the counting nouns the PACKET itself quantifies ("beat",
    "shock"). A counting noun is a unit atom of dimension `count`, and it may
    stand as the NUMERATOR of a compound: `beats/min` is a count over time,
    which is the frequency dimension this vocabulary already has. Until this,
    a count noun was recognised only bare, so a claim stored as `<40 beats/min`
    contributed nothing structured and the article's `<40/min` was
    uncomparable against it. No noun is registered here; the packet declares
    its own, exactly as `count_units_of` has always derived them.
    """
    raw = (text or "").strip()
    if not raw:
        return None
    # "mmol L−1" is "mmol·L⁻¹" set without the dot. Normalising the separator
    # here means the product path below — exponent handling included — is the
    # single authority on what the expression means.
    raw = _SPACED_EXPONENT_SEP_RE.sub(_PRODUCT_SEPARATORS[0], raw)
    # Split on `/`, ` per ` AND the SI product separators. A product-separated
    # atom is a denominator when it carries a negative exponent, which is what
    # makes `mL·kg⁻¹·h⁻¹` and `mL/kg/h` the same unit.
    pieces = [
        p.strip()
        for p in re.split(rf"/|\bper\b|[{_PRODUCT_SEPARATORS}]", raw, flags=re.IGNORECASE)
        if p.strip()
    ]
    if not pieces:
        return None
    had_product = any(sep in raw for sep in _PRODUCT_SEPARATORS)
    parts: list[str] = []
    inverted: list[bool] = []
    for piece in pieces:
        stem, exponent = _split_exponent(piece, allow_ascii=had_product)
        if exponent is None:
            parts.append(stem)
            inverted.append(False)
            continue
        if exponent not in (-1, 1):
            return None  # m², s⁻² and friends are outside this vocabulary
        parts.append(stem)
        inverted.append(exponent == -1)
    atoms: list[tuple[str, str, float]] = []
    for part in parts:
        atom = unit_atoms().get(part.lower().replace(" ", ""))
        if atom is None and not atoms:
            atom = _count_atom(part, count_units)
        if atom is None:
            # "mg/kg per dose" is a real weight-based dose whose tail is a
            # DESCRIPTOR, not a unit. Dropping it keeps paediatric dosing
            # visible to the dimension check. Dropping an unknown DENOMINATOR
            # is the opposite — it is precisely the collapse this module
            # exists to prevent — so only a listed descriptor, and only in
            # final position, may be discarded.
            if atoms and part.lower().strip() in DROPPABLE_UNIT_TAILS:
                break
            return None
        atoms.append(atom)
    parts = parts[: len(atoms)]
    inverted = inverted[: len(atoms)]

    # In slash form every atom after the first is a denominator. In product
    # form the exponent says so. A product atom with a POSITIVE exponent after
    # the first would be a genuine product unit (N·m); this vocabulary has
    # none, so fail closed rather than silently treating it as a denominator.
    if had_product and any(not inv for inv in inverted[1:]):
        return None

    # A BARE RECIPROCAL: `45/min`, or a lone `min⁻¹`. The number itself is the
    # numerator, so the single atom is a DENOMINATOR — "45 per minute" is a
    # frequency, not forty-five minutes. Until this, `min⁻¹` parsed as plain
    # minutes and a heart-rate threshold was compared against a duration; the
    # live chapter carries `<45/min` three times and `<40/min` once, and both
    # numeric layers were blind to all four.
    leading_separator = bool(re.match(rf"^\s*(?:/|\bper\b|[{_PRODUCT_SEPARATORS}])", raw, re.IGNORECASE))
    if len(atoms) == 1 and (leading_separator or inverted[0]):
        den_dim, den_name, den_factor = atoms[0]
        return Unit(
            raw=raw,
            numerator="",
            denominators=(den_name,),
            # Reuses the existing composed dimension for a dimensionless count
            # over time. No new dimension vocabulary, and `frequency` is already
            # on the high-risk list.
            dimension=COMPOSED_DIMENSIONS.get(("count", (den_dim,)), f"per_{den_dim}"),
            numerator_dimension="count",
            factor=1.0 / den_factor if den_factor else None,
        )

    num_dim, num_name, num_factor = atoms[0]
    den_dims = tuple(a[0] for a in atoms[1:])
    den_names = tuple(a[1] for a in atoms[1:])
    dimension = COMPOSED_DIMENSIONS.get(
        (num_dim, den_dims), "_per_".join((num_dim, *den_dims))
    )
    factor: float | None = None
    if num_dim != "temperature":
        factor = num_factor
        for atom in atoms[1:]:
            factor /= atom[2]
    return Unit(
        raw=raw,
        numerator=num_name,
        denominators=den_names,
        dimension=dimension,
        numerator_dimension=num_dim,
        factor=factor,
    )


def _count_atom(word: str, count_units: frozenset[str] | None) -> tuple[str, str, float] | None:
    """A counting noun the packet quantifies, as a unit atom of dimension count.

    The canonical spelling is the noun's stem, so `beats/min` and `shocks/min`
    stay DIFFERENT units of the same dimension — a count of beats does not
    convert to a count of shocks — while a bare reciprocal (`/min`), whose
    count is unspecified, is compatible with either.
    """
    if not count_units:
        return None
    stem = word.strip().lower().rstrip("s")
    if stem and stem in count_units:
        return ("count", stem, 1.0)
    return None


def _split_exponent(piece: str, allow_ascii: bool) -> tuple[str, int | None]:
    """Separate a unit atom from a trailing exponent.

    `allow_ascii` gates the bare `-1` form to expressions that already contain a
    product separator. Outside that context an ASCII hyphen-digit is far more
    likely to be a hyphenated phrase than a reciprocal unit, and the brief is
    explicit that `-1` must not be reinterpreted globally.
    """
    m = _EXPONENT_RE.search(piece)
    if not m:
        return piece, None
    sign_ascii, digit_ascii = m.group(1), m.group(2)
    hyphen, digit_h = m.group(3), m.group(4)
    sup_minus, sup_digit = m.group(5), m.group(6)
    plain_sup = m.group(8)
    sign_paren, digit_paren = m.group(9), m.group(10)
    stem = piece[: m.start()].strip()
    if not stem:
        return piece, None
    if digit_paren is not None:  # "(−1)" is as explicit as "^-1"
        return stem, -int(digit_paren) if sign_paren in _EXPONENT_MINUS and sign_paren else int(digit_paren)
    if sup_digit is not None:
        value = int(_SUPERSCRIPT_DIGITS[sup_digit])
        return stem, -value if sup_minus else value
    if plain_sup is not None:
        return stem, int(_SUPERSCRIPT_DIGITS[plain_sup])
    if digit_ascii is not None:  # explicit ^ form is unambiguous
        return stem, -int(digit_ascii) if sign_ascii in _EXPONENT_MINUS and sign_ascii else int(digit_ascii)
    if digit_h is not None and allow_ascii and hyphen in _EXPONENT_MINUS:
        return stem, -int(digit_h)
    return piece, None


def dimension_of(unit: str) -> str | None:
    """The composed dimension of a unit expression, or None if unrecognised."""
    parsed = parse_unit(unit)
    return parsed.dimension if parsed else None


# ---------------------------------------------------------------------------
# Comparing values
# ---------------------------------------------------------------------------

#: Cross-unit comparison carries rounding (9843 ft for 3000 m), so it gets a
#: relative tolerance. Same-unit comparison does not: 125 mg and 126 mg are
#: different doses and must stay different.
CROSS_UNIT_REL_TOL = 0.002
#: Absolute temperature tolerance, in °C. A tenth of a degree is below any
#: clinical threshold in use and above float noise from an F->C conversion.
TEMPERATURE_ABS_TOL = 0.1


def _to_celsius(value: float, unit: Unit) -> float:
    return (value - 32.0) / 1.8 if unit.numerator == "degF" else value


def _delta_to_celsius(value: float, unit: Unit) -> float:
    """A temperature DELTA converts by scale only — never by offset.

    `1 °C/hour` and `1.8 °F/hour` are the same rewarming rate; `1 °C` and
    `1.8 °F` are not the same temperature. Keeping these two conversions in
    separate functions is the whole safeguard.
    """
    return value / 1.8 if unit.numerator == "degF" else value


def values_compatible(a_value: float, a_unit: Unit, b_value: float, b_unit: Unit) -> bool:
    """Do two quantities assert the same thing?

    Requires the same composed dimension first, so a rate can never equal an
    absolute quantity however the numbers line up.
    """
    if a_unit.dimension != b_unit.dimension:
        return False
    # Two NAMED counts must name the same thing: 40 beats/min is not 40
    # shocks/min however the numbers line up. An UNNAMED count (`/min`) is
    # compatible with a named one, because it asserts a rate without saying
    # what is counted — role and context decide whether it is the same
    # assertion, exactly as for every other quantity.
    if (
        a_unit.numerator_dimension == "count"
        and a_unit.numerator
        and b_unit.numerator
        and a_unit.numerator != b_unit.numerator
    ):
        return False
    if a_unit.base_dimension == "temperature":
        if a_unit.dimension == "absolute_temperature":
            return abs(_to_celsius(a_value, a_unit) - _to_celsius(b_value, b_unit)) <= TEMPERATURE_ABS_TOL
        left, right = _delta_to_celsius(a_value, a_unit), _delta_to_celsius(b_value, b_unit)
        return abs(left - right) <= TEMPERATURE_ABS_TOL / 2
    if a_unit.factor is None or b_unit.factor is None:
        return a_unit.normalized == b_unit.normalized and a_value == b_value
    left, right = a_value * a_unit.factor, b_value * b_unit.factor
    if a_unit.normalized == b_unit.normalized:
        return left == right
    scale = max(abs(left), abs(right), 1e-12)
    return abs(left - right) / scale <= CROSS_UNIT_REL_TOL


# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------

#: A number, read as ONE whole token: digits joined by any interior "." or
#: "," separators. The token is always taken whole, never entered after a
#: separator (`(?<!\d[.,])`) and never stopped before one that is followed by
#: a digit (`(?![.,]?\d)`), and `to_float` then accepts it or refuses it as a
#: whole. Until 2026-10-07 the parts were read separately: "1,000.5 mg" was
#: extracted as "000.5 mg" (0.5 mg) and "12,345.67 mg" as 345.67 mg, and a
#: packet value "1,000.5" asserted both 1000 and 5 (numeric gate PR 2, item 1).
_NUMBER = r"(?<!\d[.,])\d+(?:[.,]\d+)*(?![.,]?\d)"
#: The written forms `to_float` reads. A comma before exactly three digits,
#: after a group of 1-3 leading digits that does not start with 0, is a
#: THOUSANDS separator ("1,000 mg", "5,000 m", "1,000.5 mg"); a single comma
#: in any other position is a decimal mark ("0,5 mg", "0,500 mg", "12,5 mg"),
#: as it always was. Every other shape ("1,000,5", "1.000,5", "10,00,000",
#: "1,234,56", "1.2.3") is MALFORMED: which number it means is not
#: established, so no number is read from it at all.
_THOUSANDS_FORM = re.compile(r"[1-9]\d{0,2}(?:,\d{3})+(?:\.\d+)?")
_PLAIN_FORM = re.compile(r"\d+(?:[.,]\d+)?")


class MalformedNumber(ValueError):
    """A numeric token whose separators do not form one readable number."""


def to_float(text: str) -> float:
    """A whole numeric token as written, optionally signed.

    Raises `MalformedNumber` (a `ValueError`) for a token that is not one of
    the readable forms; callers must never fall back to reading a part of it.
    """
    t = text.strip().replace("−", "-")
    if not t.isascii():
        # Non-ASCII digits ("１,000") match `\d` but not the ASCII thousands
        # form, so they were read as a decimal comma: 1.0 instead of 1000
        # (independent review 2026-10-08, finding 6). Not read at all.
        raise MalformedNumber(f"not one readable number (non-ASCII digits): {text!r}")
    sign = -1.0 if t.startswith("-") else 1.0
    body = t[1:].lstrip() if t[:1] in ("-", "+") else t
    if _THOUSANDS_FORM.fullmatch(body):
        return sign * float(body.replace(",", ""))
    if _PLAIN_FORM.fullmatch(body):
        return sign * float(body.replace(",", "."))
    raise MalformedNumber(f"not one readable number: {text!r}")


#: A whole numeric token as written, for code that keys on the numeral's text.
NUMBER_TOKEN_RE = re.compile(_NUMBER)


#: A leading sign is a SIGN only when it is not sitting between two numbers,
#: where it is a range separator. En and em dashes are therefore never signs:
#: "1–2 °C" is a range, "−30 °C" is thirty below zero.
_SIGN = r"(?<![\d\w])([-−])?\s*"
QUANTITY_RE = re.compile(
    rf"(?<![\w.]){_SIGN}(?P<num>{_NUMBER})"
    # The second endpoint may carry its own sign: "-5 to -10 °C", "−5–−10 °C".
    # Until 2026-10-07 it could not, so such a range was read as its second
    # endpoint alone and the first was never checked.
    rf"(?:\s*(?:[-–—]|\bto\b)\s*(?P<sign2>[-−](?=\d))?(?P<num2>{_NUMBER}))?"
    # A hyphen joins the number to a DOSE unit in "a 40-mg dose" or "a single
    # 40-IU dose"; without this the dose was never extracted, so never
    # checked. Restricted to mass and amount atoms: "a 3-day course" and
    # "a 2-h interval" are compound adjectives this layer has never read as
    # quantities, and widening them is a separate decision.
    rf"(?:\s*|-(?=(?:mg|mcg|µg|ug|g|ng|iu|units?|meq|mmol)\b))"
    rf"(?P<unit>{_UNIT_EXPR})",
    re.IGNORECASE,
)

#: A `value` field that is ENTIRELY a range: "35 to 32", "1–2". A field with
#: several independent numbers ("generally >2500; possible as low as 2000") is
#: not a range and keeps its existing per-number treatment.
_VALUE_RANGE_RE = re.compile(
    rf"^\s*([-−]?(?:{_NUMBER}))\s*(?:to|–|—|-)\s*([-−]?(?:{_NUMBER}))\s*$",
    re.IGNORECASE,
)

#: Contexts in which a number is bibliographic or descriptive, never
#: actionable. Checked against the sentence, and these win over everything.
#: Markers that make the WHOLE SENTENCE bibliographic or study prose. A
#: reference line or a recruitment sentence has no clinical quantity in it at
#: all, so discarding the sentence is right.
BENIGN_SENTENCE_RE = re.compile(
    r"\breference[sd]?\b|\bcitation\b|\bet al\b|\bdoi\b|\bpmid\b"
    r"|\bparticipants?\b|\bpatients? were enrolled\b|\bsample size\b",
    re.IGNORECASE,
)

#: Markers that make ONE NUMBER benign, wherever it sits. These are local facts
#: about a specific number — a cohort size, a publication year, a p-value, a
#: figure label — and they say nothing about other numbers beside them.
#:
#: This split is the fix. Applied sentence-wide, one benign year erased every
#: quantity sharing its sentence: the published chapter's ELSO threshold
#: `<40/min` was invisible to this gate because the same sentence opened with
#: "ELSO 2025:". The comparator saw the threshold; the canonical gate did not.
#:
#: The year lookahead is preserved exactly: a year-shaped number followed by a
#: unit is an altitude or a dose, not a citation, and `2025 m` must stay a
#: quantity.
BENIGN_QUANTITY_RE = re.compile(
    r"\bn\s*=\s*\d+"
    r"|\b(?:19|20)\d{2}\b(?!\s*(?:m|ft|mg|mcg|ml))"
    r"|\bp\s*[<=>]\s*0?\.\d+"
    r"|\b(?:95|99)\s*%\s*(?:ci|confidence)"
    r"|\btable\s+\d+|\bfigure\s+\d+|\bsection\s+\d+",
    re.IGNORECASE,
)

#: The union, kept so anything importing the old name matches as it always did.
BENIGN_CONTEXT_RE = re.compile(
    f"{BENIGN_SENTENCE_RE.pattern}|{BENIGN_QUANTITY_RE.pattern}", re.IGNORECASE
)

#: Single letters that are GRADE recommendation grades as often as units.
_GRADE_LETTERS = frozenset(["a", "b", "c", "d", "e"])

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n{2,}|\n(?=[-*#|])")
_CITATION_RE = re.compile(r"\[@[a-z0-9-]+\]")
_MD_NOISE = re.compile(r"[*_`#>]|\|")
_WORD_RE = re.compile(r"[a-z][a-z-]+")
#: Every word, single letters included. Used only for adjacency.
_ANY_WORD_RE = re.compile(r"[a-z]+")

_STOPWORDS = frozenset(
    ["the", "a", "an", "and", "or", "of", "to", "in", "for", "with", "at", "on", "by", "is", "are", "be", "been", "was", "were", "that", "this", "these", "those", "it", "its", "as", "from", "not", "no", "than", "then", "when", "while", "which", "who", "whom", "whose", "may", "might", "can", "could", "should", "would", "will", "shall", "must", "do", "does", "did", "has", "have", "had", "if", "but", "so", "such", "other", "another", "each", "per", "about", "above", "below", "under", "over", "least", "most", "more", "less", "up", "down", "into", "out", "there", "here", "any", "all", "both", "either", "neither", "give", "given", "giving", "use", "used", "using", "reach", "reaches", "reached", "keep", "kept", "within", "after", "before", "during", "until", "every", "one", "two", "first", "second", "third"]
)

#: The NOUN a dimension is measured by, per physical family. A role modifier is
#: whatever qualifies that noun — "**core** temperature", "**burial** duration",
#: "**serum** concentration". This vocabulary is keyed by DIMENSION and applies
#: to every topic equally; it is not, and must not become, a per-chapter word
#: list.
DIMENSION_NOUNS: dict[str, tuple[str, ...]] = {
    "temperature": ("temperature", "temperatures", "temp"),
    "time": ("time", "times", "duration", "interval", "intervals", "period", "delay", "window"),
    "mass": ("dose", "doses", "dosage", "amount", "concentration"),
    "molar_amount": ("concentration", "level", "levels", "amount", "dose"),
    "distance": ("altitude", "elevation", "distance", "depth", "height"),
    "volume": ("volume", "flow", "rate"),
    "energy": ("energy", "output", "shock"),
    "pressure": ("pressure", "pressures"),
    "count": ("number", "count", "attempts", "shocks"),
}
#: Nouns that name a measurement in any dimension. They are the thing being
#: qualified, so they are never themselves the qualifier.
_GENERIC_MEASURE_NOUNS = frozenset(["rate", "level", "levels", "threshold"])

#: Words that may stand BETWEEN the measured noun and its number. A quantity
#: belongs to the noun it connects to through comparators and prepositions —
#: "an interruption interval OF NO MORE THAN 5 minutes", "a core temperature
#: BELOW 32 °C". As soon as a content word intervenes, the number belongs to a
#: different phrase: in "when the recommended ascent RATE IS FOLLOWED AND 4–7
#: days after faster ascent", the days do not measure the ascent rate. Distance
#: alone cannot tell those apart, and guessing at it produced a false role
#: mismatch on the published altitude chapter.
_ROLE_FILLER = frozenset(
    ["of", "no", "more", "than", "less", "fewer", "at", "below", "above", "under",
     "over", "up", "to", "about", "approximately", "around", "roughly", "exceeding",
     "greater", "lower", "higher", "the", "a", "an", "is", "was", "are", "were", "be",
     "being", "reaching", "reach", "reaches", "near", "nearly", "least", "most",
     "exceeds", "within", "up to", "down", "as"]
)
#: Safety bound on the filler walk, so a long run of prepositions cannot reach
#: back into an unrelated clause.
ROLE_ANCHOR_MAX_DISTANCE = 6


class RoleSource(str, Enum):
    """WHERE a quantity's role came from, in descending order of authority.

    The role says WHAT THE NUMBER MEASURES — a core temperature, a rewarming
    rate, a burial duration. Recording its provenance is what stops incidental
    descriptive metadata from being treated as a measured quantity: an
    `indication` of "severity classification" or "hyperkalemia" describes the
    clinical situation, not the thing measured, and comparing it against a
    draft's "core temperature" produced contradictions that were not
    contradictions.

    UNKNOWN is a real answer and is never treated as agreement OR as conflict.
    """

    EXPLICIT_STRUCTURED = "explicit_structured"
    LOCAL_STATEMENT = "local_statement"
    LOCAL_CONTEXT = "local_context"
    UNKNOWN = "unknown"


class NumericMention(BaseModel):
    """One quantity as it appears in text, with everything needed to compare it.

    `raw` keeps the token exactly as written, so a surprising classification can
    be traced back to what the parser actually saw.
    """

    raw: str
    value: float
    #: The SECOND endpoint when the quantity is written as a range. A range is
    #: one assertion: "35 to 32 °C" is the mild-hypothermia band, not the
    #: number 35. Emitting only the first endpoint lost the second entirely and
    #: let a single endpoint stand in for the whole band.
    value_end: float | None = None
    sign: str = ""
    unit_raw: str
    unit: Unit
    sentence: str = ""
    #: Character offset of the number within `sentence`, when read from prose.
    #: Locality needs it: a sentence carrying two `/min` thresholds has two
    #: "min" tokens, and proximity measured from the FIRST one lets one
    #: threshold borrow the other's neighbourhood.
    offset: int | None = None
    #: Modifier tokens qualifying the measured noun. EMPTY means the role could
    #: not be established — which is different from an empty role, and is
    #: treated as "do not conclude agreement".
    role_tokens: frozenset[str] = frozenset()
    #: Where those tokens came from. Only a role read off a MEASURED NOUN may
    #: take part in a mismatch decision.
    role_source: RoleSource = RoleSource.UNKNOWN

    @property
    def dimension(self) -> str:
        return self.unit.dimension

    @property
    def is_range(self) -> bool:
        return self.value_end is not None

    @property
    def endpoints(self) -> tuple[float, ...]:
        return (self.value,) if self.value_end is None else (self.value, self.value_end)

    @property
    def span(self) -> tuple[float, float]:
        """Normalised low/high. Written order is kept in `value`/`value_end`,
        because "35 to 32 °C" is meaningful as written and must not be silently
        reordered, but comparison is order-insensitive."""
        lo, hi = sorted(self.endpoints * (2 if self.value_end is None else 1))[:2]
        return lo, hi

    @property
    def role_known(self) -> bool:
        """A role is known only when it was read off the measured noun.

        `role_tokens` alone is not enough: descriptive metadata can produce
        tokens that look like a role and are not one.
        """
        return bool(self.role_tokens) and self.role_source in (
            RoleSource.EXPLICIT_STRUCTURED,
            RoleSource.LOCAL_STATEMENT,
        )

    def __str__(self) -> str:  # pragma: no cover - display only
        return self.raw


#: The pre-rewrite name. Kept so existing callers and tests that speak of a
#: "quantity" keep working; the model simply carries more now.
Quantity = NumericMention


#: A leading markdown list marker. Stripped before parsing, because "- 2 mg"
#: is a bullet followed by a dose, not minus two milligrams — and a sign error
#: on a drug dose is the worst kind of false positive this layer can produce.
_LIST_MARKER_RE = re.compile(r"^\s*[-*+\u2022]\s+")


#: Spelled-out temperature units. Packets and guidelines write "32 degrees C"
#: as often as "32 °C", and an unrecognised unit means the quantity is not
#: checked at all — the silent non-coverage failure this rewrite exists to
#: remove. Normalising the SPELLING is safe; normalising the SCALE is not, so
#: C and F stay distinct here as everywhere else.
_SPELLED_TEMPERATURE_RE = re.compile(
    r"\bdeg(?:ree)?s?\s*(c|celsius|centigrade|f|fahrenheit)\b", re.IGNORECASE
)


def _normalize(text: str) -> str:
    text = _SPELLED_TEMPERATURE_RE.sub(
        lambda m: "°C" if m.group(1).lower().startswith(("c",)) else "°F", text
    )
    return _MD_NOISE.sub(" ", _CITATION_RE.sub(" ", text))


def sentences(markdown: str) -> list[str]:
    out: list[str] = []
    for raw in _SENTENCE_SPLIT.split(_normalize(markdown)):
        cleaned = " ".join(_LIST_MARKER_RE.sub("", raw).split())
        if cleaned:
            out.append(cleaned)
    return out


def _mapped_sub(pattern: re.Pattern, repl, text: str, where: list[int]) -> tuple[str, list[int]]:
    """`pattern.sub(repl, text)` that also carries, for every output character,
    the source index of the character it came from (a replacement maps to the
    start of the text it replaced)."""
    out: list[str] = []
    idx: list[int] = []
    last = 0
    for m in pattern.finditer(text):
        out.append(text[last:m.start()])
        idx.extend(where[last:m.start()])
        r = repl(m) if callable(repl) else repl
        out.append(r)
        idx.extend([where[m.start()] if m.start() < len(where) else where[-1]] * len(r))
        last = m.end()
    out.append(text[last:])
    idx.extend(where[last:])
    return "".join(out), idx


def sentences_with_spans(markdown: str) -> list[tuple[str, tuple[int, ...]]]:
    """`sentences(markdown)`, each with the index in `markdown` of every one of
    its characters, so a quantity read from a normalised sentence keeps its exact
    source position (structural checks 2026-10-10: mention identity). The
    sentence strings are identical to `sentences()` (tested on every published
    chapter); `sentences()` itself is unchanged."""
    where = list(range(len(markdown)))
    text, where = _mapped_sub(
        _SPELLED_TEMPERATURE_RE, lambda m: "°C" if m.group(1).lower().startswith(("c",)) else "°F", markdown, where)
    text, where = _mapped_sub(_CITATION_RE, " ", text, where)
    text, where = _mapped_sub(_MD_NOISE, " ", text, where)
    out: list[tuple[str, tuple[int, ...]]] = []
    start = 0
    pieces = []
    for m in _SENTENCE_SPLIT.finditer(text):
        pieces.append((start, m.start()))
        start = m.end()
    pieces.append((start, len(text)))
    for a, b in pieces:
        raw, rw = text[a:b], where[a:b]
        raw, rw = _mapped_sub(_LIST_MARKER_RE, "", raw, rw)
        # " ".join(raw.split()): keep each word's characters, one space between words.
        chars: list[str] = []
        idx: list[int] = []
        for w in re.finditer(r"\S+", raw):
            if chars:
                chars.append(" ")
                idx.append(rw[w.start() - 1])
            chars.append(w.group(0))
            idx.extend(rw[w.start():w.end()])
        cleaned = "".join(chars)
        if cleaned:
            out.append((cleaned, tuple(idx)))
    return out


#: A signed number, where a leading minus is a SIGN rather than a range
#: separator. "1-2" is a range because the dash follows a digit; "-30" is
#: thirty below zero. Sub-zero ambient and water temperatures are the reason
#: this matters, and a packet claim that reads its own value as the opposite
#: number is the worst possible failure of a preservation check.
_SIGNED_NUMBER = re.compile(rf"(?<![\d\w])([-−])?\s*({_NUMBER})")


def numbers_in(text: str) -> set[float]:
    """Every number in a string, as signed floats. `NumericClaim.value` is prose."""
    out: set[float] = set()
    for m in _SIGNED_NUMBER.finditer(text or ""):
        try:
            value = to_float(m.group(2))
        except ValueError:
            continue
        out.add(-value if m.group(1) in ("-", "−") else value)
    return out


def _content_words(text: str) -> list[str]:
    return [w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS and len(w) > 2]


#: Words with their case, for the attribution check below.
_CASED_WORD_RE = re.compile(r"[A-Za-z]+")


def _is_attribution(word: str, index: int) -> bool:
    """Is this qualifier a PROPER NOUN — a body, a score, a named thing?

    "the ERC threshold of <45/min" qualifies `threshold` with ERC, and ERC says
    whose threshold it is, not what it measures. Reading it as a role convicted
    a correct sentence of measuring "erc" where the packet measured "heart".
    The rule is lexical and general: an acronym anywhere, or a capitalised
    word that is not the first word of the sentence, names rather than
    measures. It is skipped like a noun, so "the ERC core temperature" still
    finds "core", and "the ERC threshold" is INDETERMINATE — which never
    convicts — rather than wrong. No organisation is named here, and no
    registry is consulted: the same rule serves a body this repository has
    never heard of.
    """
    if len(word) >= 2 and word.isupper():
        return True
    return index > 0 and word[0].isupper()


def role_tokens_for(text_before: str, text_after: str, unit: Unit) -> frozenset[str]:
    """The modifier ATTACHED to the measured noun nearest this quantity.

    "core temperature of 32 °C" yields {core}; "water temperature" yields
    {water}; "burial duration" yields {burial}. "trekking to at least 3000 m"
    yields nothing, because there is no measured noun to qualify — and an
    unanchored number must not be convicted of describing the wrong thing
    merely because its neighbouring verbs differ.

    Only the word IMMEDIATELY preceding the measured noun counts. Reaching
    further back picks up whatever verb happens to sit there — "freezes at a
    temperature of", "is a temperature of" — and two correct sentences then
    look like a role mismatch. A determiner or preposition in that slot means
    the text does not say what is being measured, which is INDETERMINATE, not
    a mismatch.
    """
    nouns = set(DIMENSION_NOUNS.get(unit.base_dimension, ())) | _GENERIC_MEASURE_NOUNS
    # Tokenised INCLUDING single-letter words. `_WORD_RE` drops them, which
    # made "deliver a shock energy of 200 J" look as though "deliver"
    # qualified the noun: adjacency is only meaningful if the determiner
    # standing in the way is actually in the list. Case is kept alongside,
    # because it is the one lexical signal that separates WHAT is measured
    # from WHOSE assertion it is.
    cased = _CASED_WORD_RE.findall(text_before.replace("-", " "))
    words = [w.lower() for w in cased]

    # Walk left through filler to the measured noun. Anything else stops us.
    i = len(words) - 1
    steps = 0
    while i >= 0 and words[i] not in nouns:
        if words[i] not in _ROLE_FILLER or steps >= ROLE_ANCHOR_MAX_DISTANCE:
            return frozenset()
        i -= 1
        steps += 1
    if i < 0:
        return frozenset()

    for j in range(i - 1, max(-1, i - 3), -1):
        candidate = words[j]
        if candidate in nouns or candidate in _GENERIC_MEASURE_NOUNS:
            continue  # "shock energy", "core body temperature"
        if _is_attribution(cased[j], j):
            continue  # "the ERC threshold": whose, not what
        if candidate in _STOPWORDS or candidate in _ROLE_FILLER or len(candidate) <= 2:
            return frozenset()  # a determiner: nothing is being qualified
        return frozenset({candidate})
    return frozenset()


_UNSUPPORTED_NUMBER_RE = re.compile(
    # A decimal tail ("1 000.5 mg") and a hyphenated unit ("1 000-mg", ".4-mg")
    # belong to the same unsupported number; thin space U+2009 too (review of
    # b601580d, finding 4: these were still read as "000.5 mg" / dropped).
    r"(?P<num>(?<![\w.,])\.\d+|(?<![\w.,])\d{1,3}(?:[ \u00a0\u202f\u2009]\d{3})+(?:[.,]\d+)?(?!\d))"
    r"(?:\s*|-)(?P<unit>[A-Za-zµμ°%][A-Za-zµμ/%°]*(?:\s*/\s*[A-Za-z]+)*)"
)


class MalformedQuantity(BaseModel):
    """A high-risk unit whose number is not one readable token ("1,000,5 mg")."""

    raw: str
    dimension: str
    sentence: str
    offset: int


def extract_mentions(
    markdown: str,
    count_units: frozenset[str] | None = None,
    malformed: list[MalformedQuantity] | None = None,
) -> list[NumericMention]:
    """High-risk quantities in the text, each with its unit, dimension and role.

    `count_units` are counting nouns the PACKET itself uses ("attempt",
    "shock"). Counts are extracted only for nouns the evidence actually
    quantifies, so the layer gains "six shocks vs one shock" without starting to
    flag "two patients".

    A high-risk unit whose number is malformed yields no mention; it is
    appended to `malformed` when a list is given, so that a caller can refuse
    it instead of losing it.
    """
    out: list[NumericMention] = []
    for sentence in sentences(markdown):
        if BENIGN_SENTENCE_RE.search(sentence):
            continue
        # Written forms this reader does NOT support next to a unit (#82): a
        # leading decimal (".4 mg", a recognised medication-error form) and a
        # space as thousands separator ("1 000 mg"). Neither is guessed: each
        # is a malformed quantity (production blocks with mismatch=format), and
        # the digits are not also read as another number ("000 mg").
        unsupported_spans: list[tuple[int, int]] = []
        for um in _UNSUPPORTED_NUMBER_RE.finditer(sentence):
            unit = parse_unit(um.group("unit"), count_units)
            if unit is None or unit.dimension not in HIGH_RISK_DIMENSIONS:
                continue
            # Never read as another number ("000 mg"). A caller on the CHECKED
            # side (a draft, a claim being verified) passes `malformed` and
            # refuses it; without a list the span is dropped, which is
            # fail-closed only on the SUPPORTING side (packet claims, a prior
            # draft, a label): fewer supported values, more blocks. Re-review
            # of 72908776: the old reading ("2 500 mL" as 2500 and 500 mL)
            # certified a wrong "500 mL" draft.
            unsupported_spans.append(um.span("num"))
            if malformed is None:
                continue
            malformed.append(MalformedQuantity(raw=" ".join(um.group(0).split()), dimension=unit.dimension,
                                               sentence=sentence, offset=um.start("num")))
        # Benign spans are computed once per sentence and then compared against
        # each candidate's OWN digits. The scope is deliberately the smallest
        # deterministic one that separates "2025 guideline" from "<40/min" in
        # the same sentence: the characters of the number itself.
        benign_spans = [b.span() for b in BENIGN_QUANTITY_RE.finditer(sentence)]
        for m in QUANTITY_RE.finditer(sentence):
            num_start, num_end = m.span("num")
            if any(start < num_end and num_start < end for start, end in benign_spans):
                continue
            if any(start <= num_start < end for start, end in unsupported_spans):
                continue
            sign = m.group(1) or ""
            number, second, unit_text = m.group("num"), m.group("num2"), m.group("unit")
            unit = parse_unit(unit_text, count_units)
            if unit is None:
                continue
            if unit.dimension not in HIGH_RISK_DIMENSIONS:
                continue
            # "1C", "2B", "1D" are GRADE recommendation grades, not quantities.
            # A real quantity carries a degree sign or a space; a grade has
            # neither, and guideline-derived chapters are full of them.
            if unit_text.lower() in _GRADE_LETTERS and not re.search(r"[\s°]", m.group(0)):
                continue
            try:
                value = to_float(number)
                value_end = to_float(second) if second else None
            except ValueError:
                if malformed is not None:
                    malformed.append(
                        MalformedQuantity(
                            raw=" ".join(m.group(0).split()), dimension=unit.dimension,
                            sentence=sentence, offset=num_start,
                        )
                    )
                continue
            if sign in ("-", "−"):
                value = -value
            if value_end is not None and m.group("sign2"):
                value_end = -value_end
            out.append(
                NumericMention(
                    raw=" ".join(m.group(0).split()),
                    value=value,
                    value_end=value_end,
                    sign="-" if sign else "",
                    unit_raw=unit_text.strip(),
                    unit=unit,
                    sentence=sentence,
                    offset=num_start,
                    **_role_fields(
                        role_tokens_for(sentence[: m.start()], sentence[m.end() :], unit)
                    ),
                )
            )
    return out


def _role_fields(tokens: frozenset[str]) -> dict:
    """Role tokens plus their provenance, for a mention read from prose."""
    return {
        "role_tokens": tokens,
        "role_source": RoleSource.LOCAL_STATEMENT if tokens else RoleSource.UNKNOWN,
    }


def extract_quantities(
    markdown: str, count_units: frozenset[str] | None = None
) -> list[NumericMention]:
    """Backward-compatible alias for :func:`extract_mentions`."""
    return extract_mentions(markdown, count_units)


# ---------------------------------------------------------------------------
# The packet side
# ---------------------------------------------------------------------------

_DIMENSIONS_BY_TYPE: dict[NumericClaimType, set[str]] = {
    NumericClaimType.MEDICATION_DOSE: {
        "mass", "mass_per_weight", "mass_per_weight_rate", "volume", "molar_amount"
    },
    NumericClaimType.MEDICATION_CONCENTRATION: {"mass_concentration", "molar_concentration"},
    NumericClaimType.TEMPERATURE: {"absolute_temperature", "temperature_rate"},
    NumericClaimType.ALTITUDE: {"distance", "distance_rate"},
    NumericClaimType.PRESSURE: {"pressure"},
    NumericClaimType.OXYGEN_TARGET: {"pressure", "proportion", "flow_rate"},
    NumericClaimType.FLUID_VOLUME: {"volume", "flow_rate"},
    NumericClaimType.TIMING_CRITERION: {"time", "frequency"},
    NumericClaimType.DURATION: {"time"},
    NumericClaimType.EVACUATION_THRESHOLD: {"distance", "time"},
    NumericClaimType.RESUSCITATION_CRITERION: {"energy", "count", "time"},
}


def count_units_of(packet: EvidencePacket) -> frozenset[str]:
    """Counting nouns the packet quantifies, taken from its own unit fields.

    Derived from the evidence rather than declared here, so the layer counts
    what a chapter's own guidelines count and nothing else.
    """
    out: set[str] = set()
    for claim in packet.numeric_claims:
        for part in re.split(r"[;,/]| per ", (claim.unit or "").strip()):
            token = part.strip().lower()
            if token and token not in unit_atoms() and re.fullmatch(r"[a-z-]{3,}", token):
                out.add(token.rstrip("s"))
    return frozenset(out)


def _units_of_field(field: str, count_units: frozenset[str]) -> list[Unit]:
    """Every unit a claim's `unit` field names.

    Researchers write compound fields — "m; m/day", "hours and m" — for a claim
    that genuinely asserts two quantities. Parsing the field as a single unit
    fails, and the claim then contributes nothing at all to the comparison,
    which is strictly worse than reading both units: a correct ascent-rate
    claim ("m; m/day") looked like a missing dimension and blocked a published
    sentence. Widening here can only ever ADD a packet quantity to compare
    against, never remove one.
    """
    whole = parse_unit(field, count_units)
    if whole is not None:
        return [whole]
    out: list[Unit] = []
    for part in re.split(r"[;,]|\band\b", field):
        parsed = parse_unit(part, count_units)
        if parsed is not None and parsed.normalized not in {u.normalized for u in out}:
            out.append(parsed)
    return out


def claim_mentions(claim: NumericClaim, count_units: frozenset[str]) -> list[NumericMention]:
    """Every quantity a packet claim asserts, from its fields and its statement.

    A claim carries the same quantity twice — once structured in `value`/`unit`,
    once in the prose of `statement` — and only the prose says what is being
    measured. So the structured mention INHERITS the role of the statement
    quantity with the same value, and falls back to the claim's own
    indication/drug fields when the statement does not say.
    """
    statement_mentions = extract_mentions(claim.statement or "", count_units)

    def role_for(value: float, dimension: str) -> frozenset[str]:
        """The role of the STATEMENT quantity carrying this value.

        There is deliberately no fallback to `indication` or `drug`. Those
        fields say what the number is FOR, not what it measures; treating
        "Severity classification" as the role of 32 °C convicted a correct
        sentence that called the same number a core temperature. An
        unestablished role is UNKNOWN, and UNKNOWN never convicts.
        """
        for m in statement_mentions:
            if m.role_known and m.dimension == dimension and m.value == value:
                return m.role_tokens
        for m in statement_mentions:
            if m.role_known and m.dimension == dimension:
                return m.role_tokens
        return frozenset()

    mentions: list[NumericMention] = []
    if claim.value and claim.unit:
        for value_text, unit_text in _value_unit_pairs(claim.value, claim.unit):
            mentions.extend(_structured_mentions(claim, value_text, unit_text, count_units, role_for))
    mentions.extend(statement_mentions)
    return mentions


def _value_unit_pairs(value: str, unit: str) -> list[tuple[str, str]]:
    """Which value text goes with which unit text.

    When both fields hold the same number (more than one) of `;`-separated
    parts they are paired by POSITION: "1.25; maximum 125" with
    "mg/kg/dose; mg/dose" is 1.25 mg/kg and 125 mg. Crossing them, as this
    layer did until 2026-10-07, also asserted 125 mg/kg and 1.25 mg — values
    no source states, which then certified a draft that wrote them (numeric-
    claim gate PR 1). Any other shape keeps the whole-field reading.
    """
    v_parts = [p.strip() for p in value.split(";")]
    u_parts = [p.strip() for p in unit.split(";")]
    if len(v_parts) > 1 and len(v_parts) == len(u_parts):
        return list(zip(v_parts, u_parts))
    return [(value, unit)]


def _structured_mentions(claim, value_text, unit_text, count_units, role_for) -> list[NumericMention]:
    """Quantities one value text asserts in one unit text (a whole field, or
    one positional pair of `;` parts)."""
    mentions: list[NumericMention] = []
    span = _VALUE_RANGE_RE.match(value_text or "")
    for unit in _units_of_field(unit_text, count_units):
        if unit.dimension not in HIGH_RISK_DIMENSIONS:
            continue
        if span:
            try:
                first, second = to_float(span.group(1)), to_float(span.group(2))
            except ValueError:
                # A malformed endpoint ("1,000,5 to 2") asserts no number: the
                # claim certifies nothing, exactly as a malformed single value
                # does. Raising here stopped every publication check on the
                # topic (independent review 2026-10-08, finding 3).
                continue
            mentions.append(
                NumericMention(
                    raw=f"{first:g} to {second:g} {unit.normalized}",
                    value=first,
                    value_end=second,
                    unit_raw=claim.unit,
                    unit=unit,
                    sentence=claim.statement or "",
                    **_role_fields(role_for(first, unit.dimension)),
                )
            )
            continue
        for number in sorted(numbers_in(value_text)):
            mentions.append(
                NumericMention(
                    raw=f"{number:g} {unit.normalized}",
                    value=number,
                    unit_raw=claim.unit,
                    unit=unit,
                    sentence=claim.statement or "",
                    **_role_fields(role_for(number, unit.dimension)),
                )
            )
    return mentions


def claim_dimensions(claim: NumericClaim, count_units: frozenset[str] | None = None) -> set[str]:
    """Dimensions a packet claim speaks to."""
    dims = {m.dimension for m in claim_mentions(claim, count_units or frozenset())}
    if not dims:
        dims |= _DIMENSIONS_BY_TYPE.get(claim.type, set())
    return dims


def claim_values(claim: NumericClaim) -> set[float]:
    """Every number the claim asserts, from its value field AND its statement."""
    return numbers_in(claim.value or "") | numbers_in(claim.statement or "")


def context_tokens(claim: NumericClaim) -> set[str]:
    """Distinguishing words from the claim's structured context fields.

    Structured fields only — drug, population, indication, route, frequency.
    The free-text statement is deliberately excluded: it usually restates the
    whole sentence, which would make every claim match every sentence.
    """
    parts = [claim.drug, claim.population, claim.indication, claim.route, claim.frequency]
    text = " ".join(p for p in parts if p).lower()
    return {w for w in _WORD_RE.findall(text) if w not in _STOPWORDS and len(w) > 3}


def _context_overlap(claim: NumericClaim, sentence: str) -> float:
    tokens = context_tokens(claim)
    if not tokens:
        return 0.0
    words = {w for w in _WORD_RE.findall(sentence.lower())}
    return len(tokens & words) / len(tokens)


#: How much of a claim's structured context must appear in the sentence before
#: the claim is considered to be ABOUT that sentence. Low, because the context
#: fields are verbose ("Adults at low to moderate ascent risk") and a chapter
#: paraphrases them; the QUANTITY match is what carries the weight.
CONTEXT_MIN_OVERLAP = 0.25


# ---------------------------------------------------------------------------
# Findings
# ---------------------------------------------------------------------------


class NumericStatus(str, Enum):
    PRESERVED = "preserved"
    SUPPORTED_ADDITION = "supported_addition"
    SUPPORTED_MODIFICATION = "supported_modification"
    UNSUPPORTED_ADDITION = "unsupported_addition"
    UNSUPPORTED_MODIFICATION = "unsupported_modification"
    MANUAL_REVIEW = "manual_review"


class MismatchKind(str, Enum):
    """WHY a quantity failed, when it failed.

    Kept separate from `NumericStatus` rather than added to it: the status says
    what happens (block, ask a human, pass) and every consumer already switches
    on that. A dimension mismatch and a role mismatch are both blocking
    modifications; conflating cause with consequence would mean every reader of
    the status had to learn the new members.
    """

    VALUE = "value"
    DIMENSION = "dimension"
    ROLE = "role"
    SIGN = "sign"
    #: The number itself is malformed ("1,000,5 mg"): no value can be read.
    FORMAT = "format"


#: Statuses that must stop a paid verifier call.
BLOCKING_STATUSES = frozenset(
    {NumericStatus.UNSUPPORTED_ADDITION, NumericStatus.UNSUPPORTED_MODIFICATION}
)


class NumericFinding(BaseModel):
    quantity: str
    dimension: str
    status: NumericStatus
    sentence: str
    mismatch: MismatchKind | None = None
    matched_claim_id: str | None = None
    nearest_claim_id: str | None = None
    nearest_values: list[str] = Field(default_factory=list)
    detail: str = ""

    @property
    def is_blocking(self) -> bool:
        return self.status in BLOCKING_STATUSES

    def describe(self) -> str:
        head = f"{self.quantity} ({self.status.value}"
        head += f", {self.mismatch.value} mismatch)" if self.mismatch else ")"
        if self.nearest_claim_id:
            near = ", ".join(self.nearest_values) or "no comparable value"
            head += f"; nearest packet claim {self.nearest_claim_id} carries {near}"
        return f"{head}: {self.detail or self.sentence[:160]}"


class NumericReport(BaseModel):
    checked: int = 0
    findings: list[NumericFinding] = Field(default_factory=list)

    @property
    def blocking(self) -> list[NumericFinding]:
        return [f for f in self.findings if f.is_blocking]

    @property
    def manual_review(self) -> list[NumericFinding]:
        return [f for f in self.findings if f.status is NumericStatus.MANUAL_REVIEW]

    @property
    def ok(self) -> bool:
        return not self.blocking


def was_there_before_exact(q: NumericMention, prior: set | None) -> bool:
    return prior is not None and (q.value, q.dimension) in prior


# ---------------------------------------------------------------------------
# The comparison
# ---------------------------------------------------------------------------


def _roles_disjoint(draft: NumericMention, packet: NumericMention) -> bool:
    """A ROLE mismatch needs positive evidence from BOTH sides.

    The draft side must be anchored on a measured noun, because that is what
    makes "water temperature" a claim about water rather than a sentence that
    happens to mention water. Without that anchor the answer is "unknown", and
    unknown never convicts.
    """
    if not draft.role_known or not packet.role_known:
        return False
    return not (draft.role_tokens & packet.role_tokens)


def _describe_roles(draft: NumericMention, packet: NumericMention) -> str:
    return (
        f"the draft measures {'/'.join(sorted(draft.role_tokens))} while the packet claim "
        f"measures {'/'.join(sorted(packet.role_tokens))}"
    )


def mentions_compatible(a: NumericMention, b: NumericMention) -> bool:
    """Do two quantities assert the same thing, ranges included?

    A RANGE is one assertion. A range matches only another range with the same
    two endpoints; a single value never satisfies a range, because "32 °C" does
    not say what "32 to 35 °C" says. Written order is not required to match —
    "35 to 32" and "32 to 35" describe the same band — but both endpoints are.
    """
    if a.is_range != b.is_range:
        return False
    if not a.is_range:
        return values_compatible(a.value, a.unit, b.value, b.unit)
    (a_lo, a_hi), (b_lo, b_hi) = a.span, b.span
    return values_compatible(a_lo, a.unit, b_lo, b.unit) and values_compatible(
        a_hi, a.unit, b_hi, b.unit
    )


def shares_an_endpoint(a: NumericMention, b: NumericMention) -> bool:
    """Does a single value coincide with one end of a range (or vice versa)?

    Not agreement — the draft is asserting less than the packet does, or more —
    but not a contradiction either. It is the honest MANUAL_REVIEW case.
    """
    if a.is_range == b.is_range or a.dimension != b.dimension:
        return False
    return any(
        values_compatible(x, a.unit, y, b.unit) for x in a.endpoints for y in b.endpoints
    )


def unreadable_unit_claims(packet: EvidencePacket) -> dict[str, str]:
    """Packet claims whose ``unit`` field the lexer cannot read at all.

    Such a claim contributes no structured quantity to the comparison, so a
    draft sentence that renders it correctly is reported as an unsupported
    addition. That is an EXTRACTION limitation, not unsupported content, and
    no amount of re-prompting the writer can fix it — the distinction item 25
    asks for. Maps claim_id -> the unreadable unit field.
    """
    counts = count_units_of(packet)
    out: dict[str, str] = {}
    for c in packet.numeric_claims:
        field = (c.unit or "").strip()
        if field and not _units_of_field(field, counts):
            out[c.claim_id] = field
    return out


def unreadable_unit_values(packet: EvidencePacket) -> dict[str, tuple[str, str]]:
    """Numerals asserted by a claim whose unit field cannot be lexed.

    Maps the numeral (as written) to ``(claim_id, unit_field)``. A draft
    quantity with the same numeral is far more likely to be that claim
    rendered correctly than a number invented from nowhere, and the
    difference decides whether re-prompting the writer can help at all.
    """
    out: dict[str, tuple[str, str]] = {}
    for claim_id, field in unreadable_unit_claims(packet).items():
        claim = next(c for c in packet.numeric_claims if c.claim_id == claim_id)
        numerals = set(NUMBER_TOKEN_RE.findall(claim.statement or ""))
        if claim.value:
            numerals.update(NUMBER_TOKEN_RE.findall(str(claim.value)))
        for n in numerals:
            out.setdefault(n, (claim_id, field))
    return out


def check_numeric_preservation(
    packet: EvidencePacket, draft_markdown: str, prior_markdown: str | None = None
) -> NumericReport:
    """Classify every high-risk quantity in the draft against the packet.

    `prior_markdown` — the last medically evaluated draft — distinguishes an
    ADDITION from a MODIFICATION. Without it everything unsupported is reported
    as an addition, which is the same block for the same reason.
    """
    report = NumericReport()
    counts = count_units_of(packet)
    claims = list(packet.numeric_claims)
    by_claim: dict[str, list[NumericMention]] = {
        c.claim_id: claim_mentions(c, counts) for c in claims
    }
    prior_quantities = (
        {(q.value, q.dimension) for q in extract_mentions(prior_markdown, counts)}
        if prior_markdown is not None
        else None
    )

    malformed: list[MalformedQuantity] = []
    for q in extract_mentions(draft_markdown, counts, malformed):
        report.checked += 1
        was_there_before = was_there_before_exact(q, prior_quantities)

        # 1. A packet quantity that agrees on dimension, unit-family AND value.
        compatible: list[tuple[NumericClaim, NumericMention]] = [
            (c, m) for c in claims for m in by_claim[c.claim_id] if mentions_compatible(q, m)
        ]
        if compatible:
            report.findings.append(_classify_compatible(q, compatible))
            continue

        # 2. No agreeing quantity. Is any claim demonstrably ABOUT this
        #    sentence? If one is, the draft has changed what it asserts.
        related = [
            c
            for c in claims
            if _context_overlap(c, q.sentence) >= CONTEXT_MIN_OVERLAP
            or any(
                m.role_known and q.role_known and (m.role_tokens & q.role_tokens)
                for m in by_claim[c.claim_id]
            )
        ]
        partial = [
            (c, m)
            for c in claims
            for m in by_claim[c.claim_id]
            if shares_an_endpoint(q, m)
        ]
        if partial:
            claim, mention = partial[0]
            report.findings.append(
                NumericFinding(
                    quantity=q.raw, dimension=q.dimension,
                    status=NumericStatus.MANUAL_REVIEW, sentence=q.sentence,
                    nearest_claim_id=claim.claim_id, nearest_values=[mention.raw],
                    detail=(
                        f"{q.raw} shares an endpoint with packet claim {claim.claim_id} "
                        f"({mention.raw}) but is not the same assertion: one is a range and "
                        "the other a single value"
                    ),
                )
            )
            continue

        finding = _classify_unmatched(q, related, by_claim, claims, was_there_before)
        report.findings.append(finding)
    # A malformed number cannot agree with any packet value, and reading a
    # part of it is how "1,000.5 mg" once became 0.5 mg. It blocks.
    for bad in malformed:
        report.checked += 1
        report.findings.append(
            NumericFinding(
                quantity=bad.raw, dimension=bad.dimension,
                status=NumericStatus.UNSUPPORTED_ADDITION, mismatch=MismatchKind.FORMAT,
                sentence=bad.sentence,
                detail=f"{bad.raw}: the number is not one readable value (separators do not form a "
                "single number), so it cannot be compared with the packet",
            )
        )
    return report


def _role_supported(q: NumericMention, m: NumericMention) -> bool:
    """Is the draft quantity measuring the same thing as the packet quantity?

    Two ways to establish it, and the second is what keeps the gate usable on
    real prose. A chapter does not repeat "core temperature" in every sentence;
    it says "rewarm at a rate of 2 °C/hour" in a paragraph that has already said
    what is being rewarmed. So:

    1. both sides name what they measure and the names overlap; or
    2. the draft does not name it, but the sentence contains the word the packet
       claim measures.

    Route 2 is deliberately unavailable when the draft DOES name what it
    measures: a sentence about water temperature must not be rescued by the
    word "core" appearing elsewhere in it.
    """
    if q.role_known and m.role_known:
        return bool(q.role_tokens & m.role_tokens)
    if not q.role_known and m.role_known:
        return _role_word_near(q, m.role_tokens)
    return False


#: How near the quantity a packet claim's own subject word must appear before
#: it counts as saying what the number measures. Without proximity, "AMS"
#: anywhere in a long epidemiology sentence rescued an altitude the packet
#: asserts only for staged-ascent studies — silently retiring a MANUAL_REVIEW
#: the previous layer had correctly raised on the published chapter.
ROLE_PROXIMITY_WORDS = 5


def _role_word_near(q: NumericMention, role_tokens: frozenset[str]) -> bool:
    """Does the packet claim's own measured word sit within a few words of THIS
    quantity? Anchored on the mention's recorded offset when it has one; the
    old first-occurrence-of-the-unit-word anchor let the second `/min` in a
    sentence measure its distance from the first."""
    tokens = list(_ANY_WORD_RE.finditer(q.sentence.lower()))
    words = [t.group(0) for t in tokens]
    anchor = None
    if q.offset is not None:
        for i, t in enumerate(tokens):
            if t.start() >= q.offset:
                anchor = i
                break
    else:
        raw_first = _ANY_WORD_RE.findall(q.raw.lower())
        for i, w in enumerate(words):
            if raw_first and w == raw_first[-1]:
                anchor = i
                break
    if anchor is None:
        return False
    near = set(words[max(0, anchor - ROLE_PROXIMITY_WORDS) : anchor + ROLE_PROXIMITY_WORDS + 1])
    return bool(role_tokens & near)


def _role_or_context_supported(
    q: NumericMention, claim: NumericClaim, m: NumericMention
) -> bool:
    """Role agreement, or failing that the claim's structured context.

    A dosing bullet under a drug heading — "125 mg orally every 12 hours" —
    names neither the drug nor what it measures, and demanding that it do so
    turns a correct chapter into a page of manual reviews. The claim's own
    drug/population/indication fields carry that aboutness, and they are the
    same fields this layer has always used. The rescue is available ONLY to an
    unanchored draft quantity: a sentence that DOES say it is measuring water
    temperature can never be rescued into a core-temperature claim.
    """
    if _role_supported(q, m):
        return True
    return not q.role_known and _context_overlap(claim, q.sentence) >= CONTEXT_MIN_OVERLAP


def _classify_compatible(
    q: NumericMention, compatible: list[tuple[NumericClaim, NumericMention]]
) -> NumericFinding:
    """The number, its unit family and its dimension agree. Does its ROLE?"""
    agreeing = [(c, m) for c, m in compatible if _role_or_context_supported(q, c, m)]
    if agreeing:
        claim, _ = max(agreeing, key=lambda cm: _context_overlap(cm[0], q.sentence))
        return NumericFinding(
            quantity=q.raw, dimension=q.dimension, status=NumericStatus.PRESERVED,
            sentence=q.sentence, matched_claim_id=claim.claim_id,
        )

    disjoint = [(c, m) for c, m in compatible if _roles_disjoint(q, m)]
    if disjoint and len(disjoint) == len(compatible):
        claim, mention = disjoint[0]
        return NumericFinding(
            quantity=q.raw, dimension=q.dimension,
            status=NumericStatus.UNSUPPORTED_MODIFICATION, mismatch=MismatchKind.ROLE,
            sentence=q.sentence, nearest_claim_id=claim.claim_id,
            nearest_values=[mention.raw],
            detail=(
                f"{q.raw} matches a packet value but not what it measures: "
                f"{_describe_roles(q, mention)}"
            ),
        )

    # Role unknown on at least one side and not rescued. Fall back to structured
    # context, which is what this layer used before roles existed — but a packet
    # claim whose own measured noun the draft never names cannot certify it.
    claim, mention = max(compatible, key=lambda cm: _context_overlap(cm[0], q.sentence))
    overlap = _context_overlap(claim, q.sentence)
    if overlap >= CONTEXT_MIN_OVERLAP and not mention.role_known:
        return NumericFinding(
            quantity=q.raw, dimension=q.dimension, status=NumericStatus.PRESERVED,
            sentence=q.sentence, matched_claim_id=claim.claim_id,
        )
    if mention.role_known and not q.role_known:
        detail = (
            f"{q.raw} matches packet claim {claim.claim_id}, which measures "
            f"{'/'.join(sorted(mention.role_tokens))}; this sentence does not say what it "
            "measures, so agreement cannot be established"
        )
    elif overlap > 0.0:
        detail = (
            f"{q.raw} appears in packet claim {claim.claim_id}, but that claim only loosely "
            "concerns this sentence"
        )
    else:
        detail = (
            f"{q.raw} occurs in the packet (claim {claim.claim_id}) but shares no context "
            "with this sentence; check the attribution by hand"
        )
    return NumericFinding(
        quantity=q.raw, dimension=q.dimension, status=NumericStatus.MANUAL_REVIEW,
        sentence=q.sentence, nearest_claim_id=claim.claim_id,
        nearest_values=[mention.raw], detail=detail,
    )


def _classify_unmatched(
    q: NumericMention,
    related: list[NumericClaim],
    by_claim: dict[str, list[NumericMention]],
    claims: list[NumericClaim],
    was_there_before: bool,
) -> NumericFinding:
    if related:
        # Same physical family, different composed dimension: a rate written
        # where the packet asserts an absolute quantity, or a concentration
        # where it asserts an amount. This is the class that used to pass.
        for claim in related:
            for m in by_claim[claim.claim_id]:
                if (
                    m.unit.base_dimension == q.unit.base_dimension
                    and m.dimension != q.dimension
                ):
                    status = (
                        NumericStatus.MANUAL_REVIEW
                        if was_there_before
                        else NumericStatus.UNSUPPORTED_MODIFICATION
                    )
                    return NumericFinding(
                        quantity=q.raw, dimension=q.dimension, status=status,
                        mismatch=MismatchKind.DIMENSION, sentence=q.sentence,
                        nearest_claim_id=claim.claim_id, nearest_values=[m.raw],
                        detail=(
                            f"the draft states {q.raw} ({q.dimension}) where packet claim "
                            f"{claim.claim_id} asserts {m.raw} ({m.dimension}); a "
                            f"{q.dimension} is not a {m.dimension}"
                        ),
                    )
        same_dimension = [
            (c, m) for c in related for m in by_claim[c.claim_id] if m.dimension == q.dimension
        ]
        if same_dimension:
            claim, m = same_dimension[0]
            status = (
                NumericStatus.MANUAL_REVIEW
                if was_there_before
                else NumericStatus.UNSUPPORTED_MODIFICATION
            )
            return NumericFinding(
                quantity=q.raw, dimension=q.dimension, status=status,
                mismatch=MismatchKind.VALUE, sentence=q.sentence,
                nearest_claim_id=claim.claim_id,
                nearest_values=sorted({x.raw for x in by_claim[claim.claim_id]}),
                detail=(
                    "the packet's claim on this subject asserts a different value; "
                    f"the draft states {q.raw}"
                    if status is NumericStatus.UNSUPPORTED_MODIFICATION
                    else f"{q.raw} disagrees with the packet claim on this subject but "
                    "was already present in the previously evaluated draft"
                ),
            )

    anywhere = [
        (c, m) for c in claims for m in by_claim[c.claim_id] if m.dimension == q.dimension
    ]
    if not anywhere:
        return NumericFinding(
            quantity=q.raw, dimension=q.dimension, status=NumericStatus.MANUAL_REVIEW,
            sentence=q.sentence,
            detail=f"the packet carries no {q.dimension} claim to compare against",
        )
    status = (
        NumericStatus.MANUAL_REVIEW if was_there_before else NumericStatus.UNSUPPORTED_ADDITION
    )
    return NumericFinding(
        quantity=q.raw, dimension=q.dimension, status=status, mismatch=MismatchKind.VALUE,
        sentence=q.sentence,
        nearest_values=sorted({m.raw for _, m in anywhere})[:8],
        detail=(
            f"no packet {q.dimension} claim asserts {q.raw}"
            if status is NumericStatus.UNSUPPORTED_ADDITION
            else f"{q.raw} is unsupported but predates this revision"
        ),
    )
