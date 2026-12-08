"""Exhaustive verification units: the checklist a verifier run must dispose of.

WHY THIS EXISTS (verifier-stability review, 2026-09-15)
    Five paid helicopter-hems verifier passes read a byte-identical contract
    (17 requirements, 61 concept links, ~270 enumerated sub-items in the
    `must_explain` prose) and returned 19, 6, 1, 3 and 4 findings. Defects
    that stood unchanged in the draft for up to four passes were reported for
    the first time on the fifth, and sub-items reported on pass 1 went
    unmentioned for three passes and then came back. The model was not
    truncated (3.4k-6.8k of 12k output tokens used) and the contract was in
    every prompt. The defect was structural: the verifier's schema had
    nowhere to say "requirement X, link Y: satisfied", so the ABSENCE of a
    finding could not be told apart from the absence of an evaluation.

WHAT A UNIT IS
    One thing a verification run must positively dispose of, with a stable id
    derived deterministically from the contract (and from deterministic
    preflight), never chosen by the model:

    * GROUP — one concept link of a contract requirement
      (`<requirement>::g:<group name>`);
    * FACET — one enumerated sub-item of the requirement's `must_explain`
      prose (`<requirement>::f<nn>`), or of an explicit `facets:` list when
      the contract author supplies one;
    * ATTENTION — something deterministic preflight surfaced that only a
      semantic reader can settle: a packet numeric claim whose quantity
      appears nowhere in the draft, an organisation-attributed sentence whose
      governing citation is another organisation's source, a counted noun
      that changed between claim and draft (`preflight::<kind>:<key>`).

    Each unit must end in exactly one `DispositionState`. A run that leaves a
    unit without a disposition is INCOMPLETE, and an incomplete run cannot
    produce a publishable verdict or `publication_allowed: true` (see
    `aggregate_matrix`).

WHAT IT DELIBERATELY IS NOT
    Not a replacement for semantic judgement: whether a source supports a
    sentence is still the verifier's call. The matrix makes the verifier say,
    for every unit, WHAT it concluded — so the conclusion is auditable, can be
    reused when its dependencies have not changed (`unit_cache`), and cannot
    silently go missing.
"""

from __future__ import annotations

import hashlib
import re
from enum import Enum

from pydantic import BaseModel, Field, model_serializer

#: Bumped whenever unit derivation, the disposition schema or aggregation
#: changes meaning. Stored on every matrix; a cached unit result from another
#: version is never reused.
#: 2 (tuning cycle v2): units carry contract optionality and group concepts;
#: a PASS carries a verified `support_quote`.
MATRIX_SCHEMA_VERSION = 2


class UnitKind(str, Enum):
    GROUP = "group"
    FACET = "facet"
    ATTENTION = "attention"


class DispositionState(str, Enum):
    PASS = "pass"
    FAIL_CRITICAL = "fail_critical"
    FAIL_MAJOR = "fail_major"
    FAIL_MINOR = "fail_minor"
    NOT_APPLICABLE = "not_applicable"
    #: In scope, but the packet cannot support what the chapter must say.
    EVIDENCE_GAP = "evidence_gap"
    #: The contract asks for something no authoritative source can supply,
    #: or is itself mis-scoped. A human widens or narrows the contract.
    CONTRACT_GAP = "contract_gap"


#: States under which a unit is finished with for THIS candidate.
SATISFIED_STATES = frozenset({DispositionState.PASS, DispositionState.NOT_APPLICABLE})

#: States that must be answered by a typed finding. FAIL_MINOR included: a
#: minor never blocks, but it is still a defect somebody should see named.
FAILING_STATES = frozenset(
    {
        DispositionState.FAIL_CRITICAL,
        DispositionState.FAIL_MAJOR,
        DispositionState.FAIL_MINOR,
        DispositionState.EVIDENCE_GAP,
        DispositionState.CONTRACT_GAP,
    }
)

#: States that stop publication.
BLOCKING_STATES = FAILING_STATES - {DispositionState.FAIL_MINOR}

#: The severity a synthesized finding carries for a failing unit.
STATE_SEVERITY = {
    DispositionState.FAIL_CRITICAL: "critical",
    DispositionState.FAIL_MAJOR: "major",
    DispositionState.EVIDENCE_GAP: "major",
    DispositionState.CONTRACT_GAP: "major",
    DispositionState.FAIL_MINOR: "minor",
}


def _drop_defaults(data: dict, defaults: dict) -> dict:
    """Serialisation of a field added after records were written: omitted
    while it holds its default, so every earlier unit, disposition and
    matrix — and every digest over them — serialises byte-identically."""
    for key, default in defaults.items():
        if key in data and data[key] == default:
            data.pop(key)
    return data


class VerificationUnit(BaseModel):
    unit_id: str
    kind: UnitKind
    requirement_id: str | None = None
    #: Group name, facet text, or the attention item's one-line description.
    text: str
    #: sha256 of everything about the unit's DEFINITION: a changed facet
    #: wording or group definition changes this, and with it every cached
    #: disposition of the unit.
    definition_sha256: str
    #: For ATTENTION units: the preflight kind and the claim/sentence it is
    #: about, so a disposition can be traced back to the deterministic check.
    attention_kind: str | None = None
    claim_ids: list[str] = Field(default_factory=list)
    #: The contract does not promise this unit (tuning cycle v2). A GROUP is
    #: optional when the contract marks it `optional: true`; a derived FACET
    #: is optional only when its wording maps onto optional groups of its
    #: requirement and onto no required group (`facet_optionality`). An
    #: optional unit is still disposed of, but no state of it blocks.
    optional: bool = False
    #: Why `optional` is what it is: "group:<name>" for an optional group,
    #: "facet->group:<names>" for a facet mapped onto optional groups,
    #: "ambiguous:<optional>|<required>" for a facet that maps onto both — kept
    #: REQUIRED, and reported by the unit audit so a contract author can say
    #: which it is. Empty for an ordinary required unit.
    optional_basis: str = ""
    #: Contract concepts the lexical sanity check of a PASS quote may match
    #: (`wmed.verification.support`): a GROUP's own concepts; for a FACET,
    #: every concept of its requirement.
    concepts: list[str] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _serialize(self, handler):
        return _drop_defaults(handler(self), {"optional": False, "optional_basis": "", "concepts": []})


def _sha(*parts: str) -> str:
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()


# --------------------------------------------------------------- facets

#: "landing- zone", "mass- casualty": a YAML fold inside a hyphenated word.
#: Not before and/or/to: "main- and tail-rotor" is a suspended hyphen.
_FOLDED_HYPHEN = re.compile(r"(\w)- (?!(?:and|or|to)\b)(\w)")
_LEADING_JOINER = re.compile(r"^(?:and|or|with|including|plus)\s+", re.IGNORECASE)
#: A fragment carrying no content of its own ("and" left between two dashes).
_EMPTY_FRAGMENT = frozenset({"and", "or", "that", "the", "with", "to", "of"})
#: A verb that makes a comma run one statement rather than a list:
#: "that access, time, advanced-care capability and outcome benefit ARE four
#: different claims" promises one distinction, not three nouns.
_PREDICATE = re.compile(r"\b(?:are|is|was|were|kept|remain|remains|stay|stays)\b")
#: A clause that continues the header of the list just closed:
#: "what a crew can do — hoist, blood, … — MATTERS more than title".
_CONTINUATION = re.compile(r"^(?:matters?|is|are|was|were|remains?)\b")
#: A pronoun pointing back at the list header: "— what THEY mean clinically".
_BACKREF = re.compile(r"\b(?:they|them|each|it|its)\b")
#: A one-item parenthetical that qualifies what follows rather than naming an
#: item of its own: "and — where clinically meaningful — temperature, …".
_QUALIFIER = re.compile(r"^(?:where|when|if|as)\b")


def _split_depth0(text: str, separators: str) -> list[str]:
    """Split on single-character separators outside parentheses."""
    out, buf, depth = [], [], 0
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch in separators and depth == 0:
            out.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    out.append("".join(buf))
    return out


def _dash_segments(text: str) -> list[str]:
    """Split on spaced em/en dashes (and a spaced hyphen) outside parentheses."""
    marked = re.sub(r"\s[—–]\s|\s-\s", "\x00", text)
    return _split_depth0(marked, "\x00")


def _clean(part: str) -> str:
    part = _LEADING_JOINER.sub("", part.strip().strip("—–-").strip())
    # Only empties and bare joiners are dropped: a two-letter item ("O2",
    # "GI") is a promise like any other.
    return "" if len(part) < 2 or part.lower() in _EMPTY_FRAGMENT else part


def _expand_parenthetical(item: str) -> list[str]:
    """"the crew models (nurse/paramedic, physician-staffed, SAR crews)" ->
    one facet per parenthesised entry, each carrying the clause it belongs to."""
    m = re.match(r"^(.*?)\s*\(([^()]*,[^()]*)\)\s*(.*)$", item)
    if not m:
        return [item]
    header = " ".join(x for x in (m.group(1), m.group(3)) if x).strip()
    entries = [e.strip() for e in m.group(2).split(",") if e.strip()]
    if not entries:
        return [item]
    return [f"{header} — {e}" if header else e for e in entries]


def _clause_items(segment: str) -> list[str]:
    """Items of one clause: `;` and `,` outside parentheses, a colon list
    carrying its header, predicate runs kept whole, "not …" joined back."""
    items: list[str] = []
    for clause in _split_depth0(segment, ";"):
        raw = [_clean(p) for p in _split_depth0(clause, ",")]
        raw = [p for p in raw if p]
        colon_header = ""
        parts: list[str] = []
        for p in raw:
            if ": " in p and not colon_header:
                colon_header, first = (x.strip() for x in p.split(": ", 1))
                parts.append(f"{colon_header} — {first}")
            elif colon_header:
                parts.append(f"{colon_header} — {p}")
            else:
                parts.append(p)
        merged: list[str] = []
        run: list[str] = []
        for p in parts:
            if p.lower().startswith("not ") and (merged or run):
                target = run if run else merged
                target[-1] = f"{target[-1]}, {p}"
                continue
            if _PREDICATE.search(p):
                if run:
                    merged.append(", ".join([*run, p]))
                    run = []
                else:
                    merged.append(p)
            elif len(p.split()) <= 3 and not colon_header:
                run.append(p)
            else:
                merged.extend(run)
                run = []
                merged.append(p)
        merged.extend(run)
        for p in merged:
            items.extend(_expand_parenthetical(p))
    return items


def derive_facets(requirement) -> list[str]:
    """The enumerated sub-items a requirement promises, in order.

    An explicit `facets:` list on the requirement wins — the contract author's
    own statement of the checklist. Otherwise the `must_explain` prose is read
    structurally (verifier-stability hardening, 2026-09-15): a dash-enclosed
    list is one list whose items each carry its header ("the preflight
    stabilisation framework — batteries and power"), a parenthesised list is
    expanded the same way, a colon introduces a list, a comma run closed by a
    verb ("…are four different claims") is one statement, and nothing is
    split inside parentheses. The first version split on every comma and dash
    and produced fragments such as "the crew models (nurse/paramedic" and
    "SAR crews)". The split still never merges two list items into one.
    """
    explicit = [f.strip() for f in (getattr(requirement, "facets", None) or []) if f.strip()]
    if explicit:
        return explicit
    text = " ".join((requirement.must_explain or "").split())
    text = _FOLDED_HYPHEN.sub(r"\1-\2", text)
    segments = _dash_segments(text)
    out: list[str] = []
    header = ""
    pending_qualifier = ""
    n = len(segments)
    for idx, seg in enumerate(segments):
        enclosed = idx % 2 == 1 and idx < n - 1
        items = _clause_items(seg)
        if enclosed and len(items) == 1 and _QUALIFIER.match(items[0]):
            pending_qualifier = items[0]
            continue
        if enclosed:
            header = ""
            if out:
                header = out.pop()
                if len(header.split()) <= 2 and out:
                    header = f"{out.pop()}, {header}"
            out.extend(f"{header} — {i}" if header else i for i in items)
            continue
        if header and items:
            if _CONTINUATION.match(items[0]):
                items[0] = f"{header} {items[0]}"
            elif " — " not in items[0] and (
                _BACKREF.search(items[0]) or items[0].lower().startswith("that ")
            ):
                items[0] = f"{header} — {items[0]}"
        if pending_qualifier:
            first_clause = _clause_items(_split_depth0(seg, ";")[0])
            items = [f"{i} ({pending_qualifier})" if k < len(first_clause) else i for k, i in enumerate(items)]
            pending_qualifier = ""
        header = ""
        out.extend(items)
    return out


def facet_optionality(requirement, facet: str) -> tuple[bool, str]:
    """Does a DERIVED facet belong to explicitly optional contract content?

    Automatic facet derivation may make verification more exhaustive; it may
    never turn content the contract author marked `optional: true` into a
    publication requirement. The facet's item wording (after its list header,
    without qualifiers) is matched against the concepts of every group of its
    own requirement, exactly as the coverage checker matches concepts:

    * no group matches, or only required groups: REQUIRED;
    * only optional groups match: OPTIONAL;
    * both: AMBIGUOUS — kept required (a facet can be a promise the prose
      makes in its own right), and recorded so the unit audit surfaces it
      instead of silently deciding.

    An explicit `facets:` list is the author's own checklist: its entries map
    the same way.
    """
    from wmed.verification.support import _concept_matches, _fold

    groups = list(getattr(requirement, "required_groups", []) or [])
    optional_groups = [g for g in groups if getattr(g, "optional", False)]
    if not optional_groups:
        return False, ""
    item = facet.rsplit(" — ", 1)[-1]
    item = re.sub(r"\([^)]*\)", " ", item)
    folded = " ".join(re.findall(r"[a-z0-9]+", _fold(item)))
    matched = [g for g in groups if any(_concept_matches(c, folded) for c in g.concepts)]
    opt = sorted(g.name for g in matched if getattr(g, "optional", False))
    req = sorted(g.name for g in matched if not getattr(g, "optional", False))
    if opt and not req:
        return True, "facet->group:" + ",".join(opt)
    if opt and req:
        return False, "ambiguous:" + ",".join(opt) + "|" + ",".join(req)
    return False, ""


def contract_units(contract) -> list[VerificationUnit]:
    """Every GROUP and FACET unit a contract requires, in contract order."""
    if contract is None:
        return []
    units: list[VerificationUnit] = []
    for req in getattr(contract, "requirements", []) or []:
        req_sha = _sha(req.id, " ".join((req.must_explain or "").split()))
        for group in getattr(req, "required_groups", []) or []:
            gdef = group.model_dump_json() if hasattr(group, "model_dump_json") else str(group)
            optional = bool(getattr(group, "optional", False))
            units.append(
                VerificationUnit(
                    unit_id=f"{req.id}::g:{group.name}",
                    kind=UnitKind.GROUP,
                    requirement_id=req.id,
                    text=group.name + (" (optional)" if optional else ""),
                    definition_sha256=_sha(req_sha, gdef),
                    optional=optional,
                    optional_basis=f"group:{group.name}" if optional else "",
                    concepts=list(getattr(group, "concepts", []) or []),
                )
            )
        req_concepts = list(
            dict.fromkeys(c for g in getattr(req, "required_groups", []) or [] for c in g.concepts)
        ) or list(getattr(req, "concepts", []) or [])
        for n, facet in enumerate(derive_facets(req), start=1):
            optional, basis = facet_optionality(req, facet)
            # Optionality is part of what the unit IS: an optional facet has a
            # different definition digest from the same words required. A
            # required facet's digest is unchanged from schema version 1.
            parts = [req_sha, str(n), facet] + (["optional"] if optional else [])
            units.append(
                VerificationUnit(
                    unit_id=f"{req.id}::f{n:02d}",
                    kind=UnitKind.FACET,
                    requirement_id=req.id,
                    text=facet,
                    definition_sha256=_sha(*parts),
                    optional=optional,
                    optional_basis=basis,
                    concepts=req_concepts,
                )
            )
    return units


def attention_unit(kind: str, key: str, text: str, claim_ids: list[str] | None = None,
                   requirement_id: str | None = None) -> VerificationUnit:
    return VerificationUnit(
        unit_id=f"preflight::{kind}:{key}",
        kind=UnitKind.ATTENTION,
        requirement_id=requirement_id,
        text=text,
        definition_sha256=_sha(kind, key, text),
        attention_kind=kind,
        claim_ids=list(claim_ids or []),
    )


def units_digest(units: list[VerificationUnit]) -> str:
    return _sha(*(f"{u.unit_id}={u.definition_sha256}" for u in units))


#: One-line explanation per attention kind, printed once above its items
#: instead of once per item.
_ATTENTION_HEADINGS = {
    "numeric_unrepresented": (
        "packet numeric claims whose quantities appear nowhere in the draft — for each: "
        "pass = the draft does represent the finding (in other words, rounded, or as the "
        "conclusion the number supports); not_applicable = the draft neither states nor needs "
        "it, because no contract requirement or draft statement depends on it; fail_* = a "
        "requirement or a draft statement needs it and it is missing"
    ),
    "attribution_citation": (
        "sentences attributed to an organisation but governed by another organisation's citation"
    ),
    "count_noun": "counted nouns that differ between a packet claim and the draft — same population?",
}


def render_unit_checklist(units: list[VerificationUnit]) -> str:
    """The checklist as the verifier reads it: every id, grouped by requirement.

    Placed AFTER the draft in the prompt — the last thing read before
    answering — because the model's own reading order is what failed.

    Compact on purpose (hardening pass): a list header shared by consecutive
    facets ("the preflight stabilisation framework — …") is printed once, a
    link's name is its id, and an attention kind's explanation is printed once.
    The unit definitions (and their digests) keep the full text; only the
    rendering is shortened, because the helicopter-hems request otherwise sat
    on the 272k-token long-context pricing boundary.
    """
    if not units:
        return ""
    lines = [
        "\n\n## Required verification units — dispose of EVERY one\n",
        (
            "Return `unit_dispositions` with EXACTLY one entry per unit id below; no id may be "
            "omitted, repeated or invented. States: pass, fail_critical, fail_major, fail_minor, "
            "not_applicable, evidence_gap, contract_gap. Any state other than pass/not_applicable "
            "MUST name the `issue_ids` of the typed issue(s) in `issues` that explain it (give each "
            "issue its own `issue_id`, e.g. I01, and set its `requirement_id` and `unit_ids`). A "
            "pass names the draft section(s) where the unit is satisfied in `draft_sections` and "
            "the packet claim id(s) it relies on in `claim_ids`. A run that leaves any unit "
            "undisposed is incomplete and cannot pass. `::g:` ids are the contract's concept "
            "links (named by the id); `::f` ids are enumerated sub-items.\n"
        ),
        (
            "\nPASS EVIDENCE. Every `::g:` or `::f` unit you mark pass MUST carry `support_quote`: a "
            "short span (about 5 to 25 words) copied character-for-character from the draft under "
            "review. Code checks that the span occurs in the draft, that `draft_sections` are the "
            "draft's own headings (e.g. `Management/Landing-zone operations`) and that `claim_ids` "
            "exist in the packet; a pass that fails any check is rejected and blocks. The quote must "
            "itself demonstrate the concept required by this unit. Do not quote a nearby paragraph "
            "merely because it comes from the correct section. If no short span in the article "
            "demonstrates the concept, the unit cannot be PASS. A quote that shows only the broader "
            "parent topic (cabin constraints in general for `acceleration`; analgesia for "
            "`analgesia and sedation`; generic trauma for rural trauma; the phrase \"helicopter "
            "shopping\" for what helicopter shopping IS; a landing-zone reconnaissance orbit for "
            "disaster reconnaissance; mere use of military aircraft for COORDINATION with military "
            "and government assets) does not demonstrate it. Prefer a span that names the concept "
            "in the unit's own terms. Leave `note` empty on a pass.\n"
        ),
        (
            "\nOPTIONAL UNITS. Units marked (optional) are content the contract allows but does not "
            "promise. If the draft teaches one, dispose pass with a quote; if it does not, dispose "
            "not_applicable with a one-line note — never a failing state — and never fail a required "
            "unit only because optional content is absent.\n"
        ),
        (
            "\nPREFLIGHT ATTENTION UNITS (`preflight::` ids) need no quote. pass and not_applicable "
            "are NOT interchangeable there: pass means the flagged item IS represented or adequately "
            "accounted for in the draft; not_applicable means it imposes no requirement on this "
            "article and needs no representation.\n"
        ),
    ]
    current: object = object()
    header = ""
    for u in units:
        group_key = u.requirement_id if u.kind is not UnitKind.ATTENTION else f"attention:{u.attention_kind}"
        if group_key != current:
            current = group_key
            header = ""
            if u.kind is UnitKind.ATTENTION:
                lines.append(
                    f"\n### preflight: {_ATTENTION_HEADINGS.get(u.attention_kind or '', u.attention_kind)}"
                )
            else:
                lines.append(f"\n### {u.requirement_id}")
        opt = " (optional)" if u.optional and u.kind is UnitKind.FACET else ""
        if u.kind is UnitKind.GROUP:
            lines.append(f"- `{u.unit_id}`" + (" (optional)" if u.optional or u.text.endswith("(optional)") else ""))
        elif u.kind is UnitKind.FACET and " — " in u.text:
            head, tail = u.text.rsplit(" — ", 1)
            if head != header:
                header = head
                lines.append(f"- {head}:")
            lines.append(f"  - `{u.unit_id}` {tail}{opt}")
        else:
            header = ""
            lines.append(f"- `{u.unit_id}` {u.text}{opt}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------- dispositions


class UnitDisposition(BaseModel):
    unit_id: str
    state: DispositionState
    draft_sections: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)
    issue_ids: list[str] = Field(default_factory=list)
    note: str = ""
    #: Set when the disposition was carried forward from an earlier run whose
    #: dependencies are unchanged (`unit_cache`), naming that run.
    reused_from_verification: str | None = None
    #: A PASS's evidence: a short span copied verbatim from the draft, checked
    #: by `wmed.verification.support.check_pass_support` (tuning cycle v2).
    support_quote: str = ""

    @model_serializer(mode="wrap")
    def _serialize(self, handler):
        return _drop_defaults(handler(self), {"support_quote": ""})


class MatrixCompleteness(BaseModel):
    expected: int = 0
    disposed: int = 0
    missing_unit_ids: list[str] = Field(default_factory=list)
    duplicate_unit_ids: list[str] = Field(default_factory=list)
    unknown_unit_ids: list[str] = Field(default_factory=list)
    #: Failing units whose `issue_ids` resolve to no typed issue.
    failing_without_issue: list[str] = Field(default_factory=list)
    #: Units disposed pass/not_applicable while a BLOCKING typed issue names
    #: them. The finding wins: the unit is treated as failing.
    pass_contradicted: list[str] = Field(default_factory=list)
    #: Model output for a disposition that did not validate.
    malformed: list[str] = Field(default_factory=list)
    #: Contract-unit PASSes code refused to certify (tuning cycle v2), unit id
    #: -> "<category>: <reason>" (category quote/section/claim/lexical). Not
    #: incompleteness — the unit was answered — but a PASS nobody can audit:
    #: blocking unless the unit is optional.
    pass_rejected: dict[str, str] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def _serialize(self, handler):
        return _drop_defaults(handler(self), {"pass_rejected": {}})

    @property
    def complete(self) -> bool:
        # Structurally incomplete: a required unit undisposed, disposed twice,
        # a disposition that did not validate, or one for a unit id the run
        # never issued. The prompt forbids invented ids; an answer that
        # invents them has not followed the checklist it was given, so it is
        # not an exhaustive acceptance matrix (hardening pass 2026-09-15).
        # `failing_without_issue` and `pass_contradicted` are NOT
        # incompleteness: they are complete answers whose consequences code
        # settles deterministically (a synthesized blocking finding; the
        # finding wins over the pass).
        return not (
            self.missing_unit_ids
            or self.duplicate_unit_ids
            or self.malformed
            or self.unknown_unit_ids
        )


class VerificationMatrix(BaseModel):
    schema_version: int = MATRIX_SCHEMA_VERSION
    units_sha256: str = ""
    expected_unit_ids: list[str] = Field(default_factory=list)
    dispositions: list[UnitDisposition] = Field(default_factory=list)
    completeness: MatrixCompleteness = Field(default_factory=MatrixCompleteness)
    #: Stored, not recomputed on read: the aggregate as it stood when the
    #: record was written. `acceptance` re-derives it from dispositions.
    complete: bool = False
    blocking_unit_ids: list[str] = Field(default_factory=list)
    #: Units the contract does not promise; no state of one blocks.
    optional_unit_ids: list[str] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _serialize(self, handler):
        return _drop_defaults(handler(self), {"optional_unit_ids": []})

    def by_unit(self) -> dict[str, UnitDisposition]:
        return {d.unit_id: d for d in self.dispositions}


def parse_dispositions(raw) -> tuple[list[UnitDisposition], list[str]]:
    """The model's `unit_dispositions`, validated one entry at a time.

    An entry that does not validate is reported as malformed rather than
    dropped: a dropped entry would make its unit look merely missing, and a
    malformed matrix is incomplete either way.
    """
    out: list[UnitDisposition] = []
    malformed: list[str] = []
    for n, item in enumerate(raw or []):
        try:
            out.append(UnitDisposition.model_validate(item))
        except Exception as exc:  # noqa: BLE001 — every validation failure is reported
            uid = item.get("unit_id") if isinstance(item, dict) else None
            malformed.append(f"#{n} {uid or '?'}: {str(exc).splitlines()[0][:160]}")
    return out, malformed


def check_completeness(
    units: list[VerificationUnit],
    dispositions: list[UnitDisposition],
    issues,
    malformed: list[str] | None = None,
) -> MatrixCompleteness:
    """Pure: does this set of dispositions account for every required unit?"""
    expected = [u.unit_id for u in units]
    expected_set = set(expected)
    seen: dict[str, int] = {}
    for d in dispositions:
        seen[d.unit_id] = seen.get(d.unit_id, 0) + 1
    issue_ids = {i.issue_id for i in issues if i.issue_id}
    by_unit = {d.unit_id: d for d in dispositions}
    failing_without_issue = sorted(
        d.unit_id
        for d in dispositions
        if d.unit_id in expected_set
        and d.state in FAILING_STATES
        and not any(ref in issue_ids for ref in d.issue_ids)
    )
    from wmed.models.run import NON_BLOCKING_FINDING_CLASSES

    named_by_blocking: set[str] = set()
    for i in issues:
        if i.severity == "minor" or i.finding_class in NON_BLOCKING_FINDING_CLASSES:
            continue
        named_by_blocking.update(i.unit_ids)
    pass_contradicted = sorted(
        uid
        for uid in named_by_blocking
        if uid in by_unit and by_unit[uid].state in SATISFIED_STATES
    )
    return MatrixCompleteness(
        expected=len(expected),
        disposed=len(expected_set & set(seen)),
        missing_unit_ids=[uid for uid in expected if uid not in seen],
        duplicate_unit_ids=sorted(uid for uid, c in seen.items() if c > 1),
        unknown_unit_ids=sorted(uid for uid in seen if uid not in expected_set),
        failing_without_issue=failing_without_issue,
        pass_contradicted=pass_contradicted,
        malformed=list(malformed or []),
    )


# ---------------------------------------------------- semantic identity

#: Finding classes that say "something the contract promises is not taught".
_COVERAGE_CLASSES = frozenset({"missing_contract_concept", "evidence_inadequate"})
_CITATION_CLASSES = frozenset({"citation_misattribution", "citation_placement_unambiguous"})
_REQ_ID_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)+")
_NOISE = re.compile(r"[^a-z0-9 ]+")


def finding_family(issue) -> str:
    """What KIND of defect, coarser than `finding_class` and stable across
    the rewordings a sampler produces: coverage (a promised concept is not
    taught), citation, summary (the structured clinical summary), or fidelity
    (a sentence says something other than its evidence)."""
    fc = getattr(issue.finding_class, "value", issue.finding_class)
    it = getattr(issue.issue_type, "value", issue.issue_type)
    if (issue.location or "").strip().lower().startswith("clinical_summary/"):
        return "summary"
    if fc in _COVERAGE_CLASSES or it in ("research_gap", "evidence"):
        return "coverage"
    if fc in _CITATION_CLASSES or it == "citation":
        return "citation"
    if it == "contract_challenge":
        return "contract"
    return "fidelity"


def literal_requirement_id(issue, contract_ids) -> str | None:
    """A contract requirement id the finding names in so many words."""
    if getattr(issue, "requirement_id", None) in contract_ids:
        return issue.requirement_id
    text = f"{issue.description} {issue.location or ''}"
    named = [m for m in _REQ_ID_RE.findall(text) if m in contract_ids]
    return named[0] if len(set(named)) >= 1 and len(set(named)) == 1 else None


def _primary_section(location: str | None) -> str:
    first = re.split(r"[/,;]| and ", (location or "").strip(), maxsplit=1)[0]
    return " ".join(_NOISE.sub(" ", first.lower()).split())


def infer_requirement_ids(issues, contract_ids) -> dict[int, tuple[str | None, str]]:
    """Requirement id per issue (by position), and how it was established.

    1. `literal` — the structured field, or exactly one contract id named in
       the text;
    2. `claims` — otherwise, the requirement that the finding's packet claim
       ids most often co-occur with among LITERALLY-labelled findings of the
       same topic (a strict majority; ties establish nothing);
    3. `none`.

    Never similarity of wording: that is the thing that failed.
    """
    contract_ids = set(contract_ids)
    out: dict[int, tuple[str | None, str]] = {}
    votes: dict[str, dict[str, int]] = {}
    for n, issue in enumerate(issues):
        rid = literal_requirement_id(issue, contract_ids)
        if rid:
            out[n] = (rid, "literal")
            for cid in issue.related_claim_ids:
                votes.setdefault(cid, {}).setdefault(rid, 0)
                votes[cid][rid] += 1
    for n, issue in enumerate(issues):
        if n in out:
            continue
        tally: dict[str, int] = {}
        for cid in issue.related_claim_ids:
            for rid, c in votes.get(cid, {}).items():
                tally[rid] = tally.get(rid, 0) + c
        if tally:
            ranked = sorted(tally.items(), key=lambda kv: -kv[1])
            if len(ranked) == 1 or ranked[0][1] > ranked[1][1]:
                out[n] = (ranked[0][0], "claims")
                continue
        out[n] = (None, "none")
    return out


def semantic_key(issue, requirement_id: str | None = None) -> str:
    """A finding's CONCEPTUAL identity, for clustering across passes.

    `finding_fingerprint` hashes the full normalised description, so every
    rewording is a new finding — correct for a ledger that must never merge
    two different complaints, and the reason five helicopter-hems passes
    showed "33 distinct, 0 repeats". This key answers the other question —
    is this the SAME concept coming back? — and is used for reporting and
    clustering only. It never closes, merges or adjudicates a ledger entry.

    coverage findings: family + requirement (an omission has no location);
    everything else: family + requirement-or-section (+ summary entry id).
    """
    family = finding_family(issue)
    rid = requirement_id or getattr(issue, "requirement_id", None)
    if family == "summary":
        entry = (issue.location or "").split("/")[1:2]
        return f"sem:summary:{entry[0] if entry else '?'}"
    if family in ("coverage", "contract") and rid:
        return f"sem:{family}:{rid}"
    anchor = rid or f"section={_primary_section(issue.location)}"
    return f"sem:{family}:{anchor}"
