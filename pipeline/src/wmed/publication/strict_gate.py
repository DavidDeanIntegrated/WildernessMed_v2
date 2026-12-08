"""Numeric-claim gate PR 2: strict dose binding as a publication condition.

`wmed.publication.numeric_strict` (PR 1, #126) is a diagnostic: it says, for
every medication dose in a chapter, whether ONE evidence claim states that
drug, value, unit, role, population, frequency and route together. This module
turns its verdicts into blocking reasons for the publication-path call sites:

- `gate._current_state_failures` (every publication route);
- `gate._basis_still_holds` for the NUMERIC_CLAIMS dimension;
- `adoption.validate_for_adoption`;
- `wmed accept` (`verification.acceptance.evaluate`).

It never relaxes the production checker (`check_numeric_preservation`): it can
only ADD reasons.

OFF BY DEFAULT. The switch and every policy the physician has not decided live
in `config/numeric-strict-gate.yaml` (resolved from the behaviour root, like
publication holds). A missing file is OFF, which is today's behaviour. When
`enabled: true`, every policy must be set explicitly; an unset or unknown
value makes the gate refuse EVERYTHING with a configuration reason (fail
closed), so enabling it can never silently adopt a default clinical policy.
`enabled: false` is OFF whatever else the file says (problems in the rest of
the file are kept as `warnings`); a file that cannot be read, or an `enabled`
that is not a boolean, refuses everything (decision recorded in the PR 2
REPORT, after the 2026-10-08 independent review).

Policies (REPORT §10 of the PR 1 record; decision sheet in
docs/engineering/numeric-strict-enforcement-2026-10-08/DECISIONS.md):

- `indeterminate`: `block` | `report`. An INDETERMINATE verdict is never a
  pass; `report` only means it does not block (the audit still lists it).
- `population_unverified`: `block` | `report`. A PASS whose population was not
  verified although the drug's evidence has adult AND pediatric doses.
- `frequency_equivalence`: `same_form` | `normalized`. Under `same_form`,
  "twice daily" is not taken as "every 12 hours" (or "daily" as "every 24
  hours"): a PASS that rests on such a cross-form match is treated as
  INDETERMINATE. Under `normalized` it passes, as the diagnostic does.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import cache, lru_cache
from pathlib import Path

CONFIG_NAME = "numeric-strict-gate.yaml"

POLICY_VALUES: dict[str, tuple[str, ...]] = {
    "indeterminate": ("block", "report"),
    "population_unverified": ("block", "report"),
    "frequency_equivalence": ("same_form", "normalized"),
    # Readiness phase 2026-10-08 (decision N4): which offline name list the
    # "another drug owns this dose" rule uses. "none" is an explicit choice.
    "drug_dictionary": ("none", "rxnorm-prescribable-2026-10-05"),
    # Structural checks 2026-10-10 (W3 regimen order, W4 continuations): extra items for doses the
    # existing checks pass, added to them, never replacing them. "none" is an explicit choice.
    "structural_checks": ("none", "regimen-order+continuation-2026-10-10"),
}

REASON_PREFIX = "unsupported dose binding"


@dataclass(frozen=True)
class StrictGatePolicy:
    enabled: bool = False
    indeterminate: str | None = None
    population_unverified: str | None = None
    frequency_equivalence: str | None = None
    #: Offline drug-name list for the "another drug owns this dose" rule:
    #: "none" or a versioned list id (readiness phase 2026-10-08, decision N4).
    drug_dictionary: str | None = None
    #: "none" or the structural-check version (`structural_checks.STRUCTURAL_VERSION`).
    structural_checks: str | None = None
    #: Where the policy came from: a config path, or "default (no config file)".
    source: str = "default (no config file)"
    #: Configuration problems. Non-empty means: if this gate might be on, it
    #: refuses everything (see `config_reasons`).
    problems: tuple[str, ...] = field(default_factory=tuple)

    #: Problems in a config that says `enabled: false` (a misspelt policy
    #: value prepared in advance). They do not switch anything on; they are
    #: reported so the typo is found before enabling.
    warnings: tuple[str, ...] = field(default_factory=tuple)

    @property
    def active(self) -> bool:
        """True when this gate contributes reasons: enabled, or the switch
        itself (or the file) cannot be read. `enabled: false` is OFF whatever
        else the file says."""
        return self.enabled or bool(self.problems)


#: An explicitly disabled policy (what a valid `enabled: false` file loads as).
OFF = StrictGatePolicy(source="explicit off")


def resolve_config_dir() -> tuple[Path | None, str]:
    """The behaviour-root config directory, resolved the way every CLI command
    resolves it (`RepoPaths(find_root())`: `WMED_BEHAVIOR_ROOT`, else `WMED_ROOT`,
    else upward from the working directory). (None, why) when no repository
    can be found."""
    import os

    from wmed.paths import RepoPaths, RootNotFoundError, find_root

    behavior = os.environ.get("WMED_BEHAVIOR_ROOT", "").strip()
    if behavior:
        # Behaviour (config) comes from WMED_BEHAVIOR_ROOT whatever the data root.
        return Path(behavior).expanduser().resolve() / "config", ""
    try:
        return RepoPaths(find_root()).config, ""
    except RootNotFoundError as exc:
        return None, str(exc)


def load_policy(config_dir: Path | None = None) -> StrictGatePolicy:
    """The policy in `<config_dir>/numeric-strict-gate.yaml`.

    CONFIGURATION CONTRACT (closeout 2026-10-08, after the "no repository root
    -> OFF" fail-open was reviewed). The file is REQUIRED, like
    `publication-holds.yaml`:

    - a valid file with `enabled: false`  -> OFF (an explicit, recorded choice);
    - `enabled: true` with every decision -> ON with those policies;
    - the file is missing                 -> refuses (MISSING);
    - no repository can be resolved       -> refuses (UNRESOLVED);
    - unreadable / duplicate keys / non-boolean `enabled` / undecided when on
                                           -> refuses (INVALID).

    A caller that knows its repository passes `config_dir` (the publisher
    passes `paths.config`); `None` resolves it like the CLI does. Failing to
    find or read the policy is never treated as permission to skip the check.
    """
    if config_dir is None:
        config_dir, why = resolve_config_dir()
        if config_dir is None:
            why_not = (f"UNRESOLVED: no repository configuration could be located ({why}); "
                       "set WMED_ROOT / WMED_BEHAVIOR_ROOT or pass the policy explicitly")
            return StrictGatePolicy(source="unresolved", problems=(why_not,))
    path = Path(config_dir) / CONFIG_NAME
    if not path.exists():
        missing = (f"MISSING: required file {path} does not exist; an environment without the strict gate "
                   "writes `enabled: false` explicitly")
        return StrictGatePolicy(source=str(path), problems=(missing,))
    import yaml

    try:
        doc = yaml.load(path.read_text(encoding="utf-8"), Loader=_NoDuplicateKeysLoader)
    except (OSError, UnicodeDecodeError, yaml.YAMLError, ValueError, TypeError) as exc:
        return StrictGatePolicy(source=str(path), problems=(f"INVALID: {path.name} is unreadable: {exc}",))
    try:
        return policy_from_mapping(doc, source=str(path))
    except (TypeError, ValueError) as exc:  # e.g. an unhashable (list/dict) key
        return StrictGatePolicy(source=str(path), problems=(f"INVALID: {path.name} has an unusable structure: {exc}",))


def _no_duplicate_keys_loader():
    import yaml

    class Loader(yaml.SafeLoader):
        """SafeLoader that refuses duplicate keys. PyYAML keeps the LAST of
        two equal keys silently, so a file can read as `enabled: true` to a
        reviewer and load as `enabled: false` (a parser differential that fails
        open). Refused instead: an unreadable file refuses everything."""

    def construct_mapping(loader, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in seen:
                raise ValueError(f"duplicate key {key!r} at line {key_node.start_mark.line + 1}")
            seen.add(key)
        return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)

    Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
    return Loader


_NoDuplicateKeysLoader = _no_duplicate_keys_loader()


def policy_from_mapping(doc: object, *, source: str = "mapping") -> StrictGatePolicy:
    if not isinstance(doc, dict):
        return StrictGatePolicy(source=source, problems=(f"{source}: expected a mapping",))
    problems: list[str] = []
    enabled = doc.get("enabled")
    switch_unreadable = not isinstance(enabled, bool)
    if switch_unreadable:
        # `enabled: "false"` or `enabled: yes-ish`: whether the gate is on is
        # not established, so it refuses (fail closed).
        problems.append(f"`enabled` must be true or false, not {enabled!r}")
        enabled = False
    if enabled:
        for key in ("decided_by", "decided_on"):
            if not str(doc.get(key) or "").strip():
                problems.append(f"enabling the gate requires a recorded `{key}`")
    policies = doc.get("policies") or {}
    if not isinstance(policies, dict):
        problems.append("`policies` must be a mapping")
        policies = {}
    unknown = sorted(str(k) for k in set(policies) - set(POLICY_VALUES))
    if unknown:
        problems.append(f"unknown policy key(s): {', '.join(unknown)}")
    values: dict[str, str | None] = {}
    for key, allowed in POLICY_VALUES.items():
        entry = policies.get(key)
        value = entry.get("value") if isinstance(entry, dict) else entry
        if value is None:
            values[key] = None
            if enabled:
                problems.append(f"policy `{key}` is undecided; enabling the gate requires one of {allowed}")
            continue
        if value not in allowed:
            problems.append(f"policy `{key}` is {value!r}; expected one of {allowed}")
            values[key] = None
            continue
        values[key] = value
    dictionary = values.get("drug_dictionary")
    if dictionary not in (None, "none"):
        try:
            drug_names(dictionary)
        except (OSError, ValueError) as exc:
            # A chosen list that cannot be read is a configuration problem (the
            # gate refuses with its documented reason), never a crash at a
            # publication entry point (readiness review, C2/C4).
            problems.append(f"drug-name list `{dictionary}` cannot be read: {type(exc).__name__}: {exc}"[:300])
    if enabled is False and not switch_unreadable:
        # The switch says OFF: the rest of the file cannot turn anything on.
        return StrictGatePolicy(enabled=False, source=source, warnings=tuple(problems))
    return StrictGatePolicy(enabled=enabled, source=source, problems=tuple(problems), **values)


def config_reasons(policy: StrictGatePolicy) -> list[str]:
    return [f"numeric strict dose gate misconfigured ({policy.source}): {p}" for p in policy.problems]


# ---------------------------------------------------------------------------
# Frequency form (the `frequency_equivalence` policy)
# ---------------------------------------------------------------------------


def _frequency_forms(text: str) -> list[tuple[float, str]]:
    """(interval hours, form) for each recognised frequency in `text`.

    form: "interval" (every N h, qNh), "per_day" (N times daily, BID, daily,
    N doses a day), "as_needed" or "single".
    """
    from wmed.publication.numeric_strict import _FREQ_RE, frequencies_in

    forms: list[tuple[float, str]] = []
    by_offset = {m.start(): m for m in _FREQ_RE.finditer(text or "")}
    for offset, hours, _raw in frequencies_in(text):
        m = by_offset.get(offset)
        if m is None:
            continue
        if m.group("every") or m.group("q"):
            form = "interval"
        elif m.group("prn"):
            form = "as_needed"
        elif m.group("single"):
            form = "single"
        else:
            form = "per_day"
        forms.append((hours, form))
    return forms


def _claim_steps(claim) -> list[list[tuple[float, str]]]:
    """The frequency forms of each regimen step of a claim ("then" /
    "followed by" steps, as the diagnostic splits them)."""
    from wmed.publication.numeric_strict import _STEP_SPLIT_RE

    freq = claim.frequency or ""
    steps = [st for st in _STEP_SPLIT_RE.split(freq) if st.strip()]
    if not steps:
        return [_frequency_forms(claim.statement or "")]
    return [_frequency_forms(st) for st in steps]


def cross_form_frequency(finding, packet) -> str | None:
    """Why this PASS rests on an unapproved frequency equivalence, or None.

    True when a frequency in the sentence matched a bound claim only through
    normalisation across forms: the sentence says "twice daily" and the claim
    says "every 12 hours", or the reverse. Conservative: any matching interval
    of the sentence without a same-form counterpart in the claim counts.
    """
    if not finding.established or not finding.established.get("frequency", "").startswith("verified"):
        return None
    # No early return for `verified_verbatim`: the sentence may repeat the
    # claim's wording AND add a cross-form frequency (review round 3, finding 2).
    claims = {c.claim_id: c for c in packet.numeric_claims}
    # The diagnostic reads frequency from the dose's window with the dose text
    # removed ("twice 4 mg daily" -> "twice daily"); read both that and the raw
    # sentence so a stitched reading cannot escape the comparison (review
    # round 3, finding 1).
    import re

    # Remove the dose only where it stands as its own token: "4 mg" must not
    # be cut out of "24 mg/day" (review round 4: that left "2 /day", read as
    # a per-day frequency — a false refusal).
    de_dosed = re.sub(rf"(?<![\w.,]){re.escape(finding.quantity)}(?![\w])", " ", finding.sentence)
    sentence_forms = sorted(set(_frequency_forms(finding.sentence)) | set(_frequency_forms(de_dosed)))
    for cid in finding.matched_claim_ids:
        claim = claims.get(cid)
        if claim is None:
            continue
        steps = _claim_steps(claim)
        all_forms = [fm for st in steps for fm in st]
        for hours, form in sentence_forms:
            # Every step of the claim that has this interval must say it in the
            # sentence's form. Which step the dose belongs to is NOT guessed
            # here: guessing let one step vouch for another (independent review
            # 2026-10-08, rounds 1-2). A regimen that states the interval in
            # two forms is therefore unresolved even for a same-form sentence
            # (fail closed).
            at = sorted({f for h, f in all_forms if abs(hours - h) < 1e-6})
            if at and at != [form]:
                return (
                    f"frequency matched {cid} only across forms or ambiguously (sentence {form}, claim "
                    f"{'/'.join(at)}); frequency equivalence is not an approved policy"
                )
        claim_hours = {h for h, _ in all_forms}
        if sentence_forms and not any(any(abs(h - c) < 1e-6 for c in claim_hours) for h, _ in sentence_forms):
            # The diagnostic verified a frequency this check cannot locate in
            # the claim's own wording: unresolved, never a pass.
            return (f"the frequency verified against {cid} is not stated in the claim's frequency wording in "
                    "any form this check reads")
    return None


# ---------------------------------------------------------------------------
# A frequency stated outside the dose's sentence (closeout continuation §5.2)
# ---------------------------------------------------------------------------


def _runs(markdown: str) -> tuple[tuple[str, ...], ...]:
    """Sentences grouped by paragraph run, from the diagnostic's own units
    (`numeric_strict.units_of`), so a finding's sentence is always found."""
    return _runs_cached(markdown or "")


@lru_cache(maxsize=8)
def _runs_cached(markdown: str) -> tuple[tuple[str, ...], ...]:
    return tuple(tuple(s for s, _ in run) for run in _runs_with_chains(markdown or ""))


@lru_cache(maxsize=8)
def _runs_with_chains(markdown: str) -> tuple[tuple[tuple[str, tuple[str, ...]], ...], ...]:
    """Runs as (sentence, heading chain) pairs, so a continuation into the next
    run can stay inside the dose's own section."""
    from wmed.publication.numeric_strict import units_of

    runs: dict[int, list[tuple[str, tuple[str, ...]]]] = {}
    for u in units_of(markdown):
        runs.setdefault(u.run_index, []).append((u.sentence, tuple(u.heading_chain)))
    return tuple(tuple(v) for _, v in sorted(runs.items()))


import re as _re

#: Words a sentence may contain and still be read as "the same dose, at this
#: frequency" ("Repeat every 6 hours.", "Then twice daily."). Anything else
#: leaves the frequency unbound.
#: Words a continuation sentence past a blank line may also carry (a sub-heading
#: "Frequency", "Dosing interval").
_CONTINUATION_EXTRA = frozenset(["frequency", "dosing", "interval", "schedule", "maintenance", "until", "descent",
                                 "symptoms", "resolve", "improve", "needed", "as"])

_REPEAT_VOCAB = frozenset(
    ["repeat", "repeated", "repeating", "repeats", "give", "given", "then", "thereafter", "after", "afterwards", "every", "each", "q", "h", "hr", "hrs", "hour", "hours", "min", "mins", "minute", "minutes", "day", "days", "daily", "once", "twice", "thrice", "times", "a", "an", "the", "per", "at", "intervals", "interval", "dose", "doses", "same", "this", "it", "continue", "continued", "one", "two", "three", "four", "bid", "tid", "qid", "qd", "od", "frequency"]
)


#: "attribution_uncertain": a frequency that CONFLICTS with the claim, read where
#: its owner is not established (after another packet drug's sentence, or across
#: a blank line). Not a confirmed contradiction, and labelled so (readiness
#: phase 2026-10-08, §5.4).
_RANK = {"fail": 4, "attribution_uncertain": 3, "indeterminate": 2, "pass": 1}


#: Merge review of #149 (2026-10-11): once R8 sets an assessment sentence aside, a later bare repetition ("Repeat
#: every 6 hours") may repeat the assessment or the dose. An interval that MATCHES the claim does not establish which
#: (interpretation before evidence matching), so the hold stays, as it was before R8. A conflicting interval still
#: fails. A repetition that names the dose or the drug ("Repeat the dose ...", "Repeat dexamethasone ...") is not
#: ambiguous.
_AMBIGUOUS_REPEAT = ("indeterminate", ("a repetition follows an assessment instruction, and which action it repeats "
                                       "is not established (an interval that matches the claim does not establish it)"))


def _names_the_dose(sentence: str, own_drug: str) -> bool:
    from wmed.publication.continuation import _BACKREF_RE

    low = sentence.lower()
    named = bool(own_drug) and _re.search(rf"(?<![a-z0-9]){_re.escape(own_drug)}(?![a-z0-9])", low) is not None
    return bool(_BACKREF_RE.search(sentence)) or named or bool(_re.search(r"\b(?:dose|doses|dosing)\b", low))


def _assessment_only(text: str, own_drug: str) -> bool:
    """Stage A, R8: see `continuation.assessment_only` (the shared interpretation)."""
    from wmed.publication.continuation import assessment_only

    return assessment_only(text, own_drug)


def following_frequency(finding, packet, markdown: str, *, same_form: bool = True,
                        action_ownership: bool = False) -> tuple[str, str] | None:
    """(result, detail) for frequencies stated in OTHER sentences around the
    dose (same paragraph run, as `units_of` segments it; list items and table
    rows of one run, and a heading with the first block beneath it, count as
    one paragraph), or
    None when there are none.

    Every occurrence of the dose's sentence is examined. Around each, the
    sentences before and after it are read until a sentence that holds a dose
    or names another packet drug (its frequency belongs to that). Every
    frequency sentence found is judged and the worst result wins:

    - bound (pass / fail against the claim) only when the dose's sentence holds
      a single dose, the frequency sentence consists of repetition vocabulary
      and the drug's own name, and the bound claim is a SINGLE-step regimen;
    - otherwise INDETERMINATE: which dose or which regimen step it belongs to,
      or what it means, is not established. A cross-sentence frequency is never
      matched against "any step" of a multi-step regimen (review round 5).

    `action_ownership` (Stage A, R8; on only with structural checks): a sentence whose
    every frequency-bearing clause is clearly an ASSESSMENT ("Repeat pulse oximetry
    every 15 minutes", by the structural allowlist) supplies no medication frequency
    and is not judged. Mixed, ambiguous or medication sentences are judged as before.
    """
    from wmed.publication.numeric import extract_mentions
    from wmed.publication.numeric_strict import (
        DOSE_DIMENSIONS,
        frequencies_in,
        unrecognized_frequency,
    )

    own_drug = (finding.intervention or "").lower()
    drugs = {(c.drug or "").lower() for c in packet.numeric_claims if c.drug}
    other_drugs = {d for d in drugs if d and d != own_drug}
    claims = {c.claim_id: c for c in packet.numeric_claims}
    bound = [claims[cid] for cid in finding.matched_claim_ids if cid in claims]
    own_doses = [m for m in extract_mentions(finding.sentence) if m.dimension in DOSE_DIMENSIONS]

    from wmed.publication.numeric import count_units_of

    counts = count_units_of(packet)

    @cache
    def has_dose(sentence: str) -> bool:
        # Any administered quantity ends the scan, counted ones included
        # ("2 vials IV every 6 h" is a different dose; tox-pit-viper replay).
        return any(m.dimension in DOSE_DIMENSIONS or m.dimension == "count"
                   for m in extract_mentions(sentence, counts))

    @cache
    def judge(nxt: str) -> tuple[str, str] | None:
        low = nxt.lower()
        freqs = frequencies_in(nxt)
        unread = unrecognized_frequency(nxt)
        if not freqs and unread is None:
            return None
        words = (set(_re.findall(r"[a-z]+", low)) - _REPEAT_VOCAB - set(_re.findall(r"[a-z]+", own_drug)))
        where = f"({nxt[:120]!r})"
        # An unread frequency next to a read one ("every 12 hours, then every
        # hour") is not judged by the read one alone (review round 6, C).
        if len(own_doses) != 1 or not freqs or unread is not None or words:
            return ("indeterminate", (f"a frequency is stated in another sentence {where} and which dose it belongs "
                                     "to, or what it means, is not established"))
        if not bound or any(len(_claim_steps(c)) > 1 for c in bound):
            return ("indeterminate", (f"a frequency is stated in another sentence {where} for a multi-step regimen; "
                                     "which step it belongs to is not established"))
        claim_forms = [fm for c in bound for st in _claim_steps(c) for fm in st]
        claim_hours = {h for h, _ in claim_forms}
        stated = {h for _, h, _ in freqs}
        if not stated <= claim_hours:
            return ("fail", f"the frequency stated in another sentence {where} is not the bound claim's")
        if same_form:
            for hours, form in _frequency_forms(nxt):
                at = sorted({f2 for h2, f2 in claim_forms if abs(hours - h2) < 1e-6})
                if at and at != [form]:
                    return ("indeterminate", (f"the frequency stated in another sentence {where} matches the claim "
                                             f"only across forms ({form} vs {'/'.join(at)})"))
        return ("pass", "")

    def unbound(r: tuple[str, str]) -> tuple[str, str]:
        if r[0] == "fail":
            return ("attribution_uncertain", (f"{r[1]}; another packet drug is named between it and the dose, so the "
                                              "conflict is with a frequency whose drug is not established"))
        return ("indeterminate", (f"{r[1] or 'a frequency is stated in another sentence'}; another packet drug "
                                 "is named between it and the dose, so which drug it belongs to is not established"))

    def pure_repetition(sentence: str) -> bool:
        words = set(_re.findall(r"[a-z]+", sentence.lower()))
        return bool(words) and words <= (_REPEAT_VOCAB | _CONTINUATION_EXTRA | set(_re.findall(r"[a-z]+", own_drug)))

    results: list[tuple[str, str]] = []
    seen: set[tuple] = set()
    runs = _runs(markdown)
    if not any(finding.sentence in para for para in runs):
        # One segmenter now; if the dose's sentence is still not found, its
        # context was not read, which is not a pass.
        return ("indeterminate", ("the dose's sentence could not be located in the text, so frequencies stated "
                                  "around it were not read"))
    chained = _runs_with_chains(markdown or "")
    for r_index, para in enumerate(runs):
        for i, sentence in enumerate(para):
            if sentence != finding.sentence:
                continue
            reached_end = True
            set_aside_forward = False
            for step in (-1, 1):
                j = i + step
                crossed = False
                set_aside = False  # R8 set an assessment sentence aside on this side of the dose
                while 0 <= j < len(para):
                    other = para[j]
                    if has_dose(other):
                        if step == 1:
                            reached_end = False
                        break
                    names_other = any(d in other.lower() for d in other_drugs)
                    names_own = bool(own_drug) and own_drug in other.lower() and not names_other
                    # A sentence naming another packet drug is judged too, and
                    # every frequency at or beyond it is unbound: it may be that
                    # drug's (review round 6, D: it used to end the scan unjudged).
                    # One that names the dose's OWN drug re-establishes it
                    # (readiness review F3).
                    crossed = (crossed or names_other) and not names_own
                    # repeated sentences: judge each once (with R8 the window matters too, so a sentence reached
                    # from two dose occurrences is judged for each; independent review of c9252373)
                    visit = (id(para), j, crossed) + ((i, step) if action_ownership else ())
                    if visit not in seen:
                        seen.add(visit)
                        r = judge(other)
                        # R8 (Stage A): the WINDOW between the dose and this sentence, read in order, decides
                        # whether its frequency belongs to a clearly identified assessment, so an earlier
                        # frequency-less medication clause ("Redose as needed. Check BP every 15 minutes.")
                        # keeps it; never after another packet drug is named (commit security review of 01596554).
                        window = para[i + 1:j + 1] if step == 1 else para[j:i]
                        if (r is not None and action_ownership and not crossed and r[0] == "indeterminate"
                                and _assessment_only(" ".join(window), own_drug)):
                            r, set_aside = None, True
                            set_aside_forward = set_aside_forward or step == 1
                        elif r is not None and action_ownership and set_aside and r[0] == "pass" \
                                and not _names_the_dose(other, own_drug):
                            r = _AMBIGUOUS_REPEAT  # merge review of #149: agreement does not establish ownership
                        if r is not None:
                            results.append(unbound(r) if crossed and r[0] != "indeterminate" else r)
                    if step == 1 and crossed:
                        reached_end = False
                    j += step
            # One step past a blank line, inside the dose's own section: a loose
            # list item, a sub-heading under a heading dose, or a next paragraph
            # that only says "Repeat every …". Only pure repetition sentences are
            # read there; a conflict is attribution-uncertain, a match passes
            # (readiness phase 2026-10-08: these were wrong PASSes).
            if reached_end and r_index + 1 < len(chained):
                chain = chained[r_index][i][1]
                # Same section, a subsection, or a sibling subsection under the
                # same parent (a drug card: "### Dose" then "### Frequency"); a
                # sibling only continues if its heading is itself repetition
                # vocabulary, which pure_repetition() checks below.
                parent = chain[:-1] if chain else chain
                for nxt, nxt_chain in chained[r_index + 1]:
                    if nxt_chain[:len(parent)] != parent or has_dose(nxt):
                        break
                    if any(d in nxt.lower() for d in other_drugs):
                        # Names another packet drug: judged, never skipped; any
                        # frequency there is attribution-uncertain (scoped
                        # re-review of a10930c8, finding 4). Then the scan stops.
                        r = judge(nxt)
                        if r is not None:
                            results.append(r if r[0] == "indeterminate" else
                                           ("attribution_uncertain", (f"{r[1] or 'a frequency'} (names another "
                                                                     "packet drug, across a blank line)")))
                        break
                    if not _re.search(r"[a-z]", nxt.lower()):
                        continue  # a bare list marker ("2.")
                    if not pure_repetition(nxt):
                        break  # a new section heading or ordinary prose ends the continuation
                    r = judge(nxt)
                    if r is None:
                        continue
                    if r[0] == "fail" and own_drug and own_drug in nxt.lower():
                        results.append(r)  # names the dose's own drug: an established conflict (review F3)
                    elif r[0] == "fail":
                        results.append(("attribution_uncertain", (f"{r[1]} (across a blank line, so its dose is "
                                                                  "not established)")))
                    elif r[0] == "indeterminate":
                        results.append(r)
                    elif action_ownership and set_aside_forward and not _names_the_dose(nxt, own_drug):
                        results.append(_AMBIGUOUS_REPEAT)  # past a blank line, after a set-aside assessment
    if not results:
        return None
    return max(results, key=lambda r: _RANK[r[0]])


# ---------------------------------------------------------------------------
# Unknown names near a dose (closeout continuation §5.3; residuals o1/v5)
# ---------------------------------------------------------------------------


#: Who says it and where — words that name a source or a setting, not a drug
#: ("the FabAV manufacturer recommends", "in the field at 12 mg/kg/day"). A
#: closed list, recorded with its replay evidence (REPORT round 5).
_ATTRIBUTION_WORDS = frozenset(
    ["manufacturer", "manufacturers", "label", "labels", "labelling", "labeling", "guideline", "guidelines", "review", "reviews", "authors", "author", "trial", "trials", "study", "studies", "field", "prehospital", "hospital", "setting", "settings", "emergency", "department", "ed", "wms", "erc", "icar", "aha", "who", "cdc", "nice", "society", "commission", "panel"]
)


#: Verbs whose subject is a source, not a drug ("the manufacturer recommends").
_REPORTING_VERBS = frozenset(
    ["recommends", "recommend", "recommended", "states", "state", "stated", "advises", "advise", "advised",
     "suggests", "suggest", "suggested", "describes", "describe", "described", "lists", "list", "listed",
     "notes", "note", "noted", "specifies", "specify", "specified", "endorses", "endorse", "endorsed", "reports"]
)
#: A word joined to the drug by a coordinator, immediately before it ("with" is
#: not one: "Prophylaxis with acetazolamide 125 mg", review round 7).
_COORDINATED_RE = _re.compile(r"([A-Za-z][A-Za-z0-9-]*)\s*,?\s*(?:or|and|plus|versus|vs\.?|/)\s*$",
                              _re.IGNORECASE)
#: What may govern an attribution word between a drug and its dose.
_ATTRIBUTION_GOVERNORS = frozenset(["the", "a", "an", "in", "per", "by", "from", "to", "of", "at", "on", "according"])


_CLAUSE_SPLIT_RE = _re.compile(r"[,;]|\b(?:although|though|whereas|while|but|after|before|unlike|instead of)\b",
                               _re.IGNORECASE)


_DICTIONARY_DIR = Path(__file__).resolve().parents[1] / "data" / "drug_names"


@lru_cache(maxsize=4)
def drug_names(dictionary: str) -> frozenset[str]:
    """The versioned name list `dictionary` minus the reviewed exclusions.
    A missing list is an error, never an empty set (that would pass silently)."""
    path = _DICTIONARY_DIR / f"{dictionary}.txt"
    names = {ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}
    excl = {ln.strip() for ln in (_DICTIONARY_DIR / "exclusions.txt").read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")}
    if not names:
        raise ValueError(f"drug-name list {dictionary} is empty")
    return frozenset(names - excl)


def dictionary_drug_before_dose(finding, dictionary: str | None) -> str | None:
    """Why another drug may own this dose, or None: a name from the chosen list
    stands before the dose in its clause and is not the bound drug.

    A dictionary IDENTIFIES names; it does not establish dosing support,
    grammatical ownership, negation or sequence, and absence from it never shows
    a word is not a drug (that is what the vocabulary rule is for)."""
    if not dictionary or dictionary == "none":
        return None
    drug = (finding.intervention or "").lower()
    names = drug_names(dictionary)
    sentence = finding.sentence
    low = sentence.lower()
    q_at = _dose_at(finding)
    if q_at < 0:
        return None
    # Commas do NOT end the scan here ("Aspirin, acetazolamide 125 mg" is an
    # apposition or a list); ";" and the clause words do.
    parts = [(m.start(), m.end()) for m in _CLAUSE_SPLIT_RE.finditer(sentence) if m.group(0) != ","]
    parts += [(m.start(), m.end()) for m in _re.finditer(r":", sentence)]  # "…prevention: acetazolamide 125 mg"
    start = max([e for b, e in parts if e <= q_at] + [_since_previous_dose(finding, low, q_at)], default=0)
    head = low[start:q_at]
    words = _re.findall(r"[a-z0-9][a-z0-9-]*", head)
    found = []
    for n in range(4, 0, -1):
        for k in range(len(words) - n + 1):
            name = " ".join(words[k:k + n])
            if name in names and name != drug and name not in drug.split() and name not in found \
                    and not any(name in f for f in found):
                # A name the text itself excludes ("…, not dexamethasone, …")
                # cannot own the dose.
                at = head.find(name)
                if at >= 0 and _NEGATION_CUE_RE.search(head[max(0, at - 40):at]):
                    continue
                found.append(name)
    if found:
        return (f"{', '.join(found[:3])} (drug-name list {dictionary}) stands before the dose in its clause, where "
                f"{drug or 'no drug'} is the bound drug; the dose's drug is not established")
    return None


def listed_drug_governing_dose(finding, dictionary: str | None, packet_drugs: set[str]) -> str | None:
    """The listed drug (not a packet drug) whose name directly precedes this
    dose with only dose-line words between them ("Give ibuprofen 4 mg",
    "ibuprofen is given at 4 mg"), or None."""
    if not dictionary or dictionary == "none":
        return None
    from wmed.publication import numeric
    from wmed.publication.numeric_strict import _DOSE_LINE_WORDS, _GOVERNING_WORDS

    names = drug_names(dictionary)
    low = finding.sentence.lower()
    q_at = _dose_at(finding)
    if q_at < 0:
        return None
    floor = _since_previous_dose(finding, low, q_at)
    parts = [m.end() for m in _re.finditer(r";|\.(?=\s)", low[:q_at]) if m.end() > floor]
    floor = max([floor, *parts])
    words = [w.group(0) for w in _re.finditer(r"[a-z][a-z0-9-]*", low[floor:q_at])]
    filler = set(_DOSE_LINE_WORDS) | set(_GOVERNING_WORDS) | {a.lower() for a in numeric.UNIT_ATOMS}
    # Governs directly: the name is the FIRST content word of the dose's region
    # and only filler stands between it and the dose; punctuation is allowed
    # ("Ibuprofen: 4 mg", "- **Ibuprofen:** 4 mg"). A listed word after other
    # content ("In patients with low magnesium 4 mg") does not (review F1/F6).
    k = 0
    while k < len(words) and words[k] in filler:
        k += 1
    for n in (3, 2, 1):
        name = " ".join(words[k:k + n])
        if k + n <= len(words) and name in names and name not in packet_drugs \
                and all(w in filler for w in words[k + n:]):
            return name
    return None


#: A cue that the drug named right after it is NOT the dose's drug ("Aspirin,
#: not acetazolamide, 125 mg"; "rather than", "instead of", "in place of", "nor",
#: "unlike", "replaces", "substitute for", "as an alternative to", "except",
#: "other than"). Bounded grammar: only immediately before the drug's name.
_NEGATION_CUE_RE = _re.compile(
    r"(?:\bnot|\brather\s+than|\binstead\s+of|\bin\s+place\s+of|\bnor|\bunlike|\breplac(?:es|ed|ing)|"
    r"\bsubstitut\w*\s+for|\bas\s+an?\s+alternative\s+to|\bexcept(?:\s+for)?|\bother\s+than)\s*[(\[,]?\s*$",
    _re.IGNORECASE)


@lru_cache(maxsize=256)
def _dose_spans(sentence: str) -> tuple[tuple[int, int], ...]:
    """(start, end) of every DOSE mention in the sentence, read by the
    diagnostic's own extractor (production mentions plus hyphenated and spelled
    forms), dose dimensions only — so "diluted in 1 L" or "oxygen at 2 L/min"
    is never a previous dose (scoped re-review of a10930c8, finding 1)."""
    from wmed.publication import numeric
    from wmed.publication.numeric_strict import DOSE_DIMENSIONS, _hyphen_and_spelled

    spans = []
    for m in numeric.extract_mentions(sentence):
        if m.dimension in DOSE_DIMENSIONS and m.offset is not None:
            spans.append((m.offset, m.offset + len(m.raw)))
    for m, _ in _hyphen_and_spelled(sentence, frozenset()):
        if m.dimension in DOSE_DIMENSIONS and m.offset is not None:
            spans.append((m.offset, m.offset + len(m.raw)))
    return tuple(sorted(set(spans)))


def _since_previous_dose(finding, low: str, q_at: int) -> int:
    """Start of the text that belongs to THIS dose: after the previous DOSE in
    the sentence ("A 125 mg …, or B rather than A at 125 mg": the second dose's
    text starts after the first) — readiness review W1."""
    return max((e for b, e in _dose_spans(finding.sentence) if e <= q_at and b < q_at), default=0)


def _dose_at(finding) -> int:
    """Where THIS dose is in its sentence: the located mention's offset, else
    the first occurrence (findings without an offset)."""
    off = getattr(finding, "offset", None)
    if off is not None and finding.sentence[off:off + 1]:
        return off
    return finding.sentence.lower().find(finding.quantity.lower())


def negated_bound_drug(finding) -> str | None:
    """Why the bound drug cannot be the dose's owner, or None: every mention of
    it before the dose is negated or substituted ("Use aspirin rather than
    acetazolamide at 125 mg"). A dictionary is not needed for this: the text
    itself says the packet drug is not the one dosed (readiness phase §5.3)."""
    drug = (finding.intervention or "").lower()
    if not drug or finding.intervention_source != "sentence":
        return None
    low = finding.sentence.lower()
    q_at = _dose_at(finding)
    floor = _since_previous_dose(finding, low, q_at) if q_at >= 0 else 0
    before = [m.start() for m in _re.finditer(_re.escape(drug), low) if (q_at < 0 or m.start() < q_at)
              and m.start() >= floor]
    if not before:
        return None
    if all(_NEGATION_CUE_RE.search(low[max(0, o - 40):o]) for o in before):
        return (f"{drug} is named only as what is NOT given or what is replaced before the dose; the dose's drug is "
                "not established")
    return None


def unknown_name_near_dose(finding) -> str | None:
    """Why this PASS rests on a drug attribution an unknown word could
    contradict, or None.

    The diagnostic binds a dose to the nearest PACKET drug, and trusts words
    from the packet's own population/indication fields; a drug the packet does
    not know ("After acetazolamide, aspirin is given at 125 mg", residual o1;
    "Acetazolamide: - Aspirin, 125 mg" with "aspirin" in a population field,
    residual v5) is then invisible. Without a drug dictionary, absence from
    the vocabulary cannot show a word is NOT a drug, so:

    - drug named in the sentence but not in the dose's own clause, and the
      clause holds a word outside the dose-line vocabulary -> unresolved;
    - drug inherited from context/heading: left to the diagnostic (residual
      v5 stays open until a drug dictionary is decided).
    """
    from wmed.publication import numeric
    from wmed.publication.numeric_strict import (
        _DOSE_LINE_WORDS,
        _FORMULATION_ABBREVIATIONS,
        _GOVERNING_WORDS,
        population_of,
    )

    drug = (finding.intervention or "").lower()
    if not drug:
        return None
    vocab = (set(_DOSE_LINE_WORDS) | set(_GOVERNING_WORDS) | {a.lower() for a in numeric.UNIT_ATOMS}
             | _ATTRIBUTION_WORDS)
    vocab |= set(_re.findall(r"[a-z]+", drug))

    def strangers(text: str, *, strict: bool = False) -> list[str]:
        # strict: between the drug and its dose a source/setting word is exempt
        # only as the object of an article or preposition ("ibuprofen in the
        # field at 12 mg/kg/day") or as the subject of a reporting verb ("the
        # FabAV manufacturer recommends 2 vials"), not where a drug name would
        # stand ("After acetazolamide label is given at 125 mg", round 6).
        out = []
        tokens = _re.findall(r"[A-Za-z][A-Za-z0-9-]+", text)
        for k, w in enumerate(tokens):
            lw = w.lower()
            words = vocab
            prev = tokens[k - 1].lower() if k else ""
            nxt = tokens[k + 1].lower() if k + 1 < len(tokens) else ""
            if (strict and lw in _ATTRIBUTION_WORDS and prev not in _ATTRIBUTION_GOVERNORS
                    and nxt not in _REPORTING_VERBS):
                words = vocab - _ATTRIBUTION_WORDS
            parts = [x for x in lw.split("-") if x]
            if (lw in words or population_of(lw) or lw in _FORMULATION_ABBREVIATIONS or lw in out
                    or all(x in words or x in _FORMULATION_ABBREVIATIONS for x in parts)):
                continue
            out.append(lw)
        return out

    sentence = finding.sentence
    at = _dose_at(finding)
    # The diagnostic's clause splits at ";" only; a drug name in another
    # comma/conjunction-separated part of the sentence does not govern this
    # dose ("After acetazolamide, aspirin is given at 125 mg").
    clause = sentence
    if at >= 0:
        parts = [(m.start(), m.end()) for m in _CLAUSE_SPLIT_RE.finditer(sentence)]
        start = max([e for b, e in parts if e <= at], default=0)
        end = min([b for b, e in parts if b >= at + len(finding.quantity)], default=len(sentence))
        clause = sentence[start:end]
    if finding.intervention_source == "sentence":
        low_clause = clause.lower()
        if drug in low_clause:
            # The drug is in the dose's clause; an unknown word before the dose
            # may still own it: between the drug and the dose ("After
            # acetazolamide aspirin is given at 125 mg", round 5 F4), before
            # the drug ("Aspirin or acetazolamide 125 mg"), or anywhere before
            # the dose when the drug is named only after it ("Aspirin is given
            # at 125 mg … taking acetazolamide") (round 6, B).
            q_at = (at - start) if at >= 0 else -1  # this dose, clause-relative
            if q_at < 0 or q_at > len(low_clause):
                return None
            d_at = low_clause.rfind(drug, 0, q_at)
            if d_at >= 0:
                between = strangers(clause[d_at + len(drug):q_at], strict=True)
                if between:
                    return (f"{', '.join(between[:3])} stands between {drug} and the dose; the dose's drug is not "
                            "established")
                # Before the drug, only a name coordinated with it ("Aspirin or
                # acetazolamide 125 mg"); a whole-clause rule refused 10 benign
                # attributions on the published corpus ("CDC pediatric travel
                # guidance describes azithromycin 10 mg/kg").
                co = _COORDINATED_RE.search(clause[:d_at])
                before = strangers(co.group(1)) if co else []
            else:
                before = strangers(clause[:q_at])
            if before:
                return (f"{', '.join(before[:3])} precedes the dose in its clause, where {drug} is the bound drug; "
                        "the dose's drug is not established")
            return None
        odd = strangers(clause)
        if odd:
            return (f"the dose's clause names {', '.join(odd[:3])!s}, not {drug}, which is named elsewhere in the "
                    "sentence; the dose's drug is not established")
        return None
    # Drug inherited from context/heading: the diagnostic's own vocabulary
    # check (CONTEXT_DRUG_UNCONFIRMED) applies. It trusts the packet's
    # population/indication words, so a drug named only there (residual v5)
    # is not recognised; telling "aspirin" from "AMS" there needs a drug
    # dictionary (decision B4). A gate-level word rule flagged 17 benign
    # label lines on the published corpus, so it is not used.
    return None


# ---------------------------------------------------------------------------
# The gate
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class StrictGateItem:
    """One dose the gate refuses (blocking) or only reports."""

    quantity: str
    sentence: str
    result: str
    reason: str
    detail: str
    blocking: bool
    #: The dose's offset in `sentence` (None when unknown).
    offset: int | None = None
    #: The dose's exact source span in the text evaluated (mention identity), when established.
    source_start: int | None = None
    source_end: int | None = None

    def describe(self) -> str:
        return f"{REASON_PREFIX}: {self.quantity} ({self.reason}): {self.detail}"[:400]


def evaluate_strict(packet, markdown: str, policy: StrictGatePolicy, topic_id: str = "") -> list[StrictGateItem]:
    """Every dose the strict check does not establish, under `policy`.

    Assumes the policy is enabled and valid (`strict_gate_reasons` checks).
    A PASS appears only when a policy turns it into an unresolved item.
    """
    from wmed.publication.numeric_strict import StrictResult, check_strict

    items: list[StrictGateItem] = []

    def add(f, result: str, reason: str, detail: str, blocking: bool) -> None:
        items.append(StrictGateItem(quantity=f.quantity, sentence=f.sentence, result=result, reason=reason,
                                    detail=detail, blocking=blocking, offset=getattr(f, "offset", None),
                                    source_start=getattr(f, "source_start", None),
                                    source_end=getattr(f, "source_end", None)))

    packet_drugs = {(c.drug or "").lower() for c in packet.numeric_claims if c.drug}
    base_findings = check_strict(packet, markdown, topic_id)
    for f in base_findings:
        if f.result is not StrictResult.PASS:
            # With a drug-name list, an unrecognised name that IS a listed drug
            # with no packet claim is a confirmed incompatibility, not an
            # uncertainty: the dose is attributed to a drug the evidence does not
            # cover. It blocks under every policy (readiness criterion C6) WHEN
            # the drug governs the dose; a lead-in before it ("For headache,
            # ibuprofen 4 mg") is limitation W5 and stays unresolved.
            if (f.reason.value in ("context_drug_unconfirmed", "unrecognized_intervention")
                    and policy.drug_dictionary not in (None, "none")):
                governing = listed_drug_governing_dose(f, policy.drug_dictionary, packet_drugs)
                if governing:
                    # Only a listed drug DIRECTLY governing the dose ("Give
                    # ibuprofen 4 mg") is a confirmed incompatibility; a listed
                    # word elsewhere ("in patients with low magnesium, 125 mg")
                    # stays unresolved (readiness review F1).
                    add(f, "fail", "dose_attributed_to_drug_without_packet_claim",
                        f"{governing} is a listed drug ({policy.drug_dictionary}) with no packet claim and directly "
                        f"governs this dose; {f.detail or ''}".rstrip("; "), True)
                    continue
            add(f, f.result.value, f.reason.value, f.detail or "",
                f.result is StrictResult.FAIL or policy.indeterminate == "block")
            continue
        # A PASS: every policy check runs, and each unresolved attribute is its
        # own item. None of them stops the others (independent review round 1
        # finding 1; commit security review "policy masking", 2026-10-08).
        indeterminate_blocks = policy.indeterminate == "block"
        odd = unknown_name_near_dose(f)
        if odd:
            add(f, "indeterminate", "unknown_name_near_dose", odd, indeterminate_blocks)
        negated = negated_bound_drug(f)
        if negated:
            add(f, "indeterminate", "bound_drug_negated", negated, indeterminate_blocks)
        other = dictionary_drug_before_dose(f, policy.drug_dictionary)
        if other:
            add(f, "indeterminate", "dictionary_drug_before_dose", other, indeterminate_blocks)
        # Frequencies in OTHER sentences are read whether or not the dose's own
        # sentence states one (review round 5).
        after = following_frequency(f, packet, markdown, same_form=policy.frequency_equivalence != "normalized",
                                    action_ownership=policy.structural_checks not in (None, "none"))
        if after is not None and after[0] == "fail":
            add(f, "fail", "frequency_after_sentence_conflicts", after[1], True)
        elif after is not None and after[0] == "attribution_uncertain":
            add(f, "indeterminate", "frequency_conflict_attribution_uncertain", after[1], indeterminate_blocks)
        elif after is not None and after[0] == "indeterminate":
            add(f, "indeterminate", "frequency_after_sentence_unbound", after[1], indeterminate_blocks)
        if f.population_matters:
            add(f, "pass_population_unverified", "population_unverified",
                ("the drug's evidence has adult and pediatric doses and this sentence's "
                 f"population was not verified ({f.established.get('population')})"),
                policy.population_unverified == "block")
        if policy.frequency_equivalence == "same_form":
            why = cross_form_frequency(f, packet)
            if why:
                add(f, "indeterminate", "frequency_equivalence_unapproved", why, indeterminate_blocks)
    if policy.structural_checks not in (None, "none"):
        # Structural checks 2026-10-10: a UNION with the items above, computed on the same base
        # findings. Every existing item stays as it is, so no block can be lost; a dose the checks
        # above passed may gain an item here (fail: blocking; unresolved: per `indeterminate`).
        from wmed.publication.structural_checks import structural_results, worst

        for i, results in structural_results(packet, markdown, base_findings).items():
            w = worst(results)
            if w is None:
                continue
            f = base_findings[i]
            add(f, "fail" if w.status == "fail" else "indeterminate", w.reason, f"{w.detail} [{w.check}: {w.rule}]",
                w.status == "fail" or policy.indeterminate == "block")
    return items


#: Attribute states that mean the sentence and the bound claim were compared.
#: Anything else (not stated, mixed, step not needed/unresolved) is reported
#: as NOT checked (numeric_strict.ATTRIBUTE_STATES).
_CHECKED_STATES = {
    "drug": ("sentence", "context", "context_after_multi", "heading"),
    "value_unit": ("paired",),
    "role": ("dose", "maximum", "minimum"),
    "regimen_step": ("single_step", "paired_step"),
    "population": ("verified",),
    "route": ("verified",),
    "frequency": ("verified", "verified_verbatim"),
}


def strict_gate_coverage(packet, markdown: str, policy: StrictGatePolicy, topic_id: str = "") -> list[dict]:
    """One record per dose the diagnostic read: its verdict under `policy`, and
    for a PASS which attributes were VERIFIED against the bound claim and which
    were not (readiness criterion C8). A PASS here means "bound to a packet
    claim with these attributes checked", never "clinically validated"."""
    from wmed.publication.numeric_strict import StrictResult, check_strict

    items = evaluate_strict(packet, markdown, policy, topic_id)
    out: list[dict] = []
    for f in check_strict(packet, markdown, topic_id):
        own = [i for i in items if i.quantity == f.quantity and i.sentence == f.sentence
               and getattr(i, "offset", None) == getattr(f, "offset", None)]
        est = f.established or {}
        verified = {k: v for k, v in est.items() if v in _CHECKED_STATES.get(k, ())} if not own else {}
        unverified = {k: v for k, v in est.items() if k not in verified}
        out.append({
            "quantity": f.quantity, "sentence": f.sentence[:240], "diagnostic": f.result.value,
            "verdict": ("blocked" if any(i.blocking for i in own) else "reported" if own
                        else "pass" if f.result is StrictResult.PASS else f.result.value),
            "reasons": sorted({i.reason for i in own}),
            "bound_claims": list(f.matched_claim_ids),
            # attribute -> state (numeric_strict.ATTRIBUTE_STATES); "checked" means the
            # sentence and the bound claim were compared for it.
            "verified_attributes": verified,
            "not_verified_attributes": unverified,
        })
    return out


def strict_gate_reasons(
    packet,
    markdown: str | None,
    *,
    policy: StrictGatePolicy | None = None,
    topic_id: str = "",
    inputs_missing: str | None = None,
) -> list[str]:
    """Blocking reasons this gate adds. [] when the gate is off.

    `inputs_missing` names an absent or unreadable input (no packet, no
    candidate). With the gate on, that refuses: a check that could not run is
    not a check that passed.
    """
    policy = load_policy() if policy is None else policy
    if not policy.active:
        return []
    if policy.problems:
        return config_reasons(policy)
    if inputs_missing:
        return [f"numeric strict dose gate could not run: {inputs_missing}"]
    if packet is None or markdown is None:
        return ["numeric strict dose gate could not run: packet or candidate text not supplied"]
    return [i.describe() for i in evaluate_strict(packet, markdown, policy, topic_id) if i.blocking]
