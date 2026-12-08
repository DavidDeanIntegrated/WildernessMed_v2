"""Mechanistic-reasoning blocks (David's clinical review, 2026-08-28).

The pipeline's default rule is absolute: content the evidence packet does not
support is a critical error. That rule protects ACTIONABLE claims — doses,
thresholds, indications, evacuation criteria — and it does not change.

But a physician reading a pathophysiology section wants to know WHY, and the
"why" is often standard physiology that no altitude guideline restates. This
module defines a second, explicitly labeled claim class for that:

    > **Mechanism (established):** carbonic anhydrase inhibition ... [@src]
    > **Mechanism (inferred):** no direct trial has isolated this step; on
    > first principles ...

Rules enforced deterministically here (models cannot self-certify):

1. A mechanism block must carry one of the two labels. "established" asserts
   the mechanism is documented in the corpus and must cite a source;
   "inferred" openly marks reasoning that goes beyond the retrieved evidence.
2. NEITHER kind may contain a drug dose or dosing frequency. Mechanism
   explains; it never prescribes. This is the hard boundary that keeps
   reasoning from smuggling in actionable numbers, and it is why the
   "unsupported content is critical" rule can stay intact everywhere else.
3. An "inferred" block must not cite a source as if the source stated the
   inference — inferred blocks may cite premises, but the label is what the
   reader sees, so the verifier is told to check premise/inference honesty.

Publication is gated on ``mechanism_ok``; a malformed or dose-bearing
mechanism block blocks the report exactly like a schema failure.
"""

from __future__ import annotations

import re

from pydantic import BaseModel

from wmed.models.evidence import EvidencePacket

# A blockquote paragraph opening with a bold Mechanism label.
BLOCK_RE = re.compile(
    r"^>\s*\*\*Mechanism\s*(?:\(([^)]*)\))?\s*:?\*\*\s*:?\s*(.*)$",
    re.IGNORECASE,
)
VALID_KINDS = ("established", "inferred")

# Dose and frequency patterns. Deliberately narrow: physiological magnitudes
# (mmHg, %, °C, metres) are descriptive and allowed; drug amounts and dosing
# schedules are not.
_DOSE_UNITS = r"(?:mg|mcg|µg|ug|g|mL|ml|L|mmol|mEq|IU|units?)"
DOSE_RE = re.compile(
    rf"\b\d+(?:\.\d+)?\s*{_DOSE_UNITS}\b(?:\s*/\s*(?:kg|day|dose|h|hr|hour))?",
    re.IGNORECASE,
)
FREQUENCY_RE = re.compile(
    r"\b(?:q\d+\s*h|(?:once|twice|three times|four times)\s+(?:a|per)\s+day"
    r"|every\s+\d+(?:\s*-\s*\d+)?\s*(?:h|hr|hours|min|minutes)"
    r"|b\.?i\.?d\.?|t\.?i\.?d\.?|q\.?i\.?d\.?|q\.?h\.?s\.?)\b",
    re.IGNORECASE,
)
CITE_RE = re.compile(r"\[@([a-z0-9][a-z0-9-]*)\]")

# Blatantly prescriptive phrasing. The adversarial verifier is the real
# enforcement for indications (judgement, not pattern matching), but these
# phrases are unambiguous enough to reject deterministically — a live draft
# put "used for prevention in HAPE-susceptible individuals" inside a
# mechanism block (2026-08-28).
PRESCRIPTIVE_RE = re.compile(
    r"\b(?:indicated for|first[- ]line|treatment of choice|should (?:be given|receive|be used)"
    r"|is (?:used|recommended) for (?:prevention|treatment|prophylaxis)"
    r"|prophylaxis (?:in|for) (?:patients|people|individuals))\b",
    re.IGNORECASE,
)


class MechanismBlock(BaseModel):
    kind: str  # "established" | "inferred" | "" when unlabeled
    text: str
    line: int
    citations: list[str] = []


def find_blocks(markdown: str) -> list[MechanismBlock]:
    """Parse labeled mechanism blockquotes, joining their continuation lines."""
    blocks: list[MechanismBlock] = []
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        m = BLOCK_RE.match(lines[i].strip())
        if not m:
            i += 1
            continue
        kind = (m.group(1) or "").strip().lower()
        parts = [m.group(2).strip()]
        start = i
        i += 1
        while i < len(lines) and lines[i].lstrip().startswith(">"):
            nxt = lines[i].lstrip()[1:].strip()
            if BLOCK_RE.match(nxt):
                break  # a new labeled block starts here
            parts.append(nxt)
            i += 1
        text = " ".join(p for p in parts if p).strip()
        blocks.append(
            MechanismBlock(
                kind=kind,
                text=text,
                line=start + 1,
                citations=CITE_RE.findall(text),
            )
        )
    return blocks


def validate_mechanism(markdown: str) -> list[str]:
    """Return problems; empty means the mechanism blocks are well-formed."""
    problems: list[str] = []
    for b in find_blocks(markdown):
        where = f"mechanism block at line {b.line}"
        if b.kind not in VALID_KINDS:
            problems.append(
                f"{where}: label must be 'established' or 'inferred' (got {b.kind or 'none'!r})"
            )
        if dose := DOSE_RE.search(b.text):
            problems.append(
                f"{where}: contains a drug dose ({dose.group(0)!r}); mechanism blocks "
                "explain, they never prescribe — move dosing into cited chapter text"
            )
        if freq := FREQUENCY_RE.search(b.text):
            problems.append(
                f"{where}: contains a dosing frequency ({freq.group(0)!r}); mechanism "
                "blocks may not carry dosing instructions"
            )
        if rx := PRESCRIPTIVE_RE.search(b.text):
            problems.append(
                f"{where}: contains a clinical indication ({rx.group(0)!r}); naming who a "
                "drug is for belongs in the cited management sections, not in a mechanism block"
            )
        if b.kind == "established" and not b.citations:
            problems.append(
                f"{where}: labelled 'established' but cites no source; either cite the "
                "source that documents it or relabel it 'inferred'"
            )
        if not b.text:
            problems.append(f"{where}: empty mechanism block")
    return problems


def validate_mechanistic_claims(packet: EvidencePacket) -> list[str]:
    """The same hard boundary, applied to STRUCTURED mechanistic claims.

    Research-depth upgrade §15 moves the established/inferred labels out of the
    prose and into packet data. The rule that made those labels safe has to
    move with them: mechanism explains, it never prescribes. Without this, a
    dose deleted from a rendered mechanism block could simply reappear in the
    packet field the writer is told to explain from.

    A no-op for packets with no mechanistic claims, which is every packet
    written before the upgrade.
    """
    problems: list[str] = []
    for mc in packet.mechanistic_claims:
        where = f"mechanistic claim {mc.id!r}"
        for text, field in ((mc.claim, "claim"), (mc.explanation, "explanation")):
            if not text:
                continue
            if dose := DOSE_RE.search(text):
                problems.append(
                    f"{where}: {field} contains a drug dose ({dose.group(0)!r}); "
                    "mechanism explains, it never prescribes"
                )
            if freq := FREQUENCY_RE.search(text):
                problems.append(
                    f"{where}: {field} contains a dosing frequency ({freq.group(0)!r})"
                )
            if rx := PRESCRIPTIVE_RE.search(text):
                problems.append(
                    f"{where}: {field} contains a clinical indication ({rx.group(0)!r}); "
                    "naming who a drug is for belongs in the cited management sections"
                )
        if not mc.claim.strip():
            problems.append(f"{where}: empty claim")
    return problems
