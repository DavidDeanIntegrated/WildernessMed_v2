"""Deterministic verification preflight: what code can find before a paid call.

Verifier-stability review, 2026-09-15. Of the 33 findings five helicopter-hems
passes returned, several needed no semantic reasoning to DISCOVER — only to
confirm:

* V5-I01: packet numeric claim nx1 (1.27%-1.52% per 500 ft; 12.7%-16.2% at
  5,000 ft) appeared in NONE of the five drafts. Four passes could have seen
  it; the fifth reported it.
* V5-I04: a sentence attributed to FAA guidance carried no citation of its
  own, and the next citation in its paragraph was a county protocol.
  Present from draft 3; reported on pass 5.
* V4-I01: packet claim n12 says "10 or more HAAs"; the draft said "10 or
  more aircraft". Introduced in draft 2; reported on pass 4.

Each is a lexical fact about the draft and the packet. Each is NOT, by
itself, certainly a defect — a chapter may legitimately omit a number, and
an attribution can be supported by a citation two sentences on. So this
module splits its output in two:

* BLOCKING — failures that are defects whatever a reader concludes:
  citations that resolve to no packet source, and reader-bibliography
  integrity. These already block downstream; surfacing them before the paid
  call saves the call.
* ATTENTION units — candidate defects that the verifier MUST dispose of, one
  by one, in the same run (`wmed.verification.units`). Discovery becomes
  deterministic and exhaustive; the judgement stays semantic.

Deliberately NOT attempted, because a regex would be a false-positive
generator: whether a cited source supports a sentence, whether a knowledge-gap
statement contradicts evidence the packet holds, whether a population was
broadened in meaning rather than in words.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from wmed.models.evidence import EvidencePacket
from wmed.verification.units import VerificationUnit, attention_unit

_NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
_CITE_RE = re.compile(r"\[@([a-z0-9][a-z0-9-]*)\]")
#: Values too generic to anchor a claim ("1", "0").
_TRIVIAL_NUMBERS = frozenset({"0", "1"})


class PreflightReport(BaseModel):
    topic_id: str
    blocking: list[str] = Field(default_factory=list)
    attention_units: list[VerificationUnit] = Field(default_factory=list)
    #: Plain counts for the run record.
    summary: dict[str, int] = Field(default_factory=dict)

    @property
    def ok_to_spend(self) -> bool:
        return not self.blocking


def _body(markdown: str) -> str:
    from wmed.publication.identity import split_frontmatter

    _, body = split_frontmatter(markdown)
    return body


def _numbers(text: str) -> list[str]:
    return [n.replace(",", "") for n in _NUM_RE.findall(text or "")]


def _canonical_number(n: str) -> str:
    """'5,000' -> '5000', '0.20' -> '0.2', '6.00' -> '6.0': the same quantity
    written two ways must not look unrepresented."""
    n = n.replace(",", "")
    if "." in n:
        # Keep one decimal place: "6.0" must not match every bare "6" in a
        # chapter, while "0.20" and "0.2" are the same written quantity.
        n = n.rstrip("0")
        if n.endswith("."):
            n += "0"
    return n or "0"


def unrepresented_numeric_claims(packet: EvidencePacket, markdown: str) -> list:
    """Packet numeric claims NONE of whose quantities appear in the draft body.

    Numbers are compared canonically on both sides: thousands separators and
    trailing decimal zeros are ignored ("5,000" == "5000", "0.20" == "0.2").
    A claim with no non-trivial number is skipped: it has nothing to look for.
    """
    body_numbers = {_canonical_number(n) for n in _NUM_RE.findall(_CITE_RE.sub(" ", _body(markdown)))}
    out = []
    for claim in packet.numeric_claims:
        values = {_canonical_number(v) for v in _NUM_RE.findall(claim.value or "")} - _TRIVIAL_NUMBERS
        if not values:
            continue
        if not values & body_numbers:
            out.append(claim)
    return out


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[])")
_LEADING_CITES = re.compile(r"^((?:\[@[a-z0-9][a-z0-9-]*\]\s*)+)")


def _sentences(paragraph: str) -> list[str]:
    """Sentences with their trailing citations kept ON them.

    The writer puts citations after the full stop ("... level. [@src]"), so a
    naive split hands the citation to the NEXT sentence. Leading citations of a
    fragment are moved back to the sentence they close.
    """
    out: list[str] = []
    for part in _SENTENCE_SPLIT.split(paragraph.strip()):
        m = _LEADING_CITES.match(part)
        if m and out:
            out[-1] = f"{out[-1]} {m.group(1).strip()}"
            part = part[m.end():]
        if part.strip():
            out.append(part.strip())
    return out


_ATTRIBUTION_VERB = (
    r"(?:guidance|guideline|guidelines|states?|recommends?|requires?|advises?|"
    r"rule|rules|regulations?|standards?|protocol|position statement|says)"
)


def _organisation_tokens(packet: EvidencePacket) -> dict[str, list[str]]:
    """Acronym-like organisation tokens that lead a packet source id.

    `faa-aim-10-2-3-landing-zone-safety` -> FAA. Identifier schemes (doi,
    pmid, web) are not organisations and are skipped; so is any token longer
    than six letters, which is a word, not an acronym.
    """
    skip = {"doi", "pmid", "pmc", "web", "isbn", "the"}
    orgs: dict[str, list[str]] = {}
    for s in packet.sources:
        head = s.source_id.split("-", 1)[0]
        if head.isalpha() and 2 <= len(head) <= 6 and head not in skip:
            orgs.setdefault(head.upper(), []).append(s.source_id)
    return orgs


_CONNECTORS = frozenset({"of", "for", "and", "the", "&", "on", "in"})


def _title_names_organisation(title: str, org: str) -> bool:
    """Does a source title name the organisation, by acronym or in full?

    "FAA Aeronautical Information Manual" names FAA; "Society of Critical Care
    Medicine Guidelines" names SCCM (capitalised words, connectors skipped).
    """
    if re.search(rf"\b{re.escape(org)}\b", title):
        return True
    words = re.findall(r"[A-Za-z&]+", title)
    target = org.lower()
    for start, word in enumerate(words):
        if not word[:1].isupper():
            continue
        initials = ""
        for w in words[start:]:
            if w.lower() in _CONNECTORS:
                continue
            if not w[:1].isupper():
                break
            initials += w[0].lower()
            if initials == target:
                return True
            if not target.startswith(initials):
                break
    return False


def _url_names_organisation(url: str, org: str) -> bool:
    host = re.sub(r"^[a-z]+://", "", (url or "").lower()).split("/", 1)[0]
    return any(part == org.lower() for part in host.split("."))


def _organisation_members(
    packet: EvidencePacket, source_metadata: dict[str, dict] | None
) -> dict[str, set[str]]:
    """Every packet source that belongs to each organisation token.

    An id prefix is the first signal (and the only one without metadata). The
    store's title and URL are the second: the SCCM heat-stroke guideline is
    stored as `doi-10-1097-ccm-…`, and its title spells the society out.
    Cross-topic audit (2026-09-15): without this, a sentence attributing a
    recommendation to SCCM and citing that guideline was flagged. Free-text
    packet notes are deliberately NOT used — a note saying a county protocol
    covers what "the FAA sources do not name" is not an FAA source.
    """
    tokens = _organisation_tokens(packet)
    members = {org: set(ids) for org, ids in tokens.items()}
    for s in packet.sources:
        meta = (source_metadata or {}).get(s.source_id) or {}
        for org in tokens:
            if _title_names_organisation(meta.get("title") or "", org) or _url_names_organisation(
                meta.get("url") or "", org
            ):
                members[org].add(s.source_id)
    return members


def load_source_metadata(evidence_dir, source_ids) -> dict[str, dict]:
    """Title and URL of each stored source, where the store has them."""
    import json
    from pathlib import Path

    out: dict[str, dict] = {}
    for sid in source_ids:
        path = Path(evidence_dir) / sid / "metadata.json"
        try:
            meta = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        out[sid] = {"title": meta.get("title") or "", "url": meta.get("url") or ""}
    return out


def attribution_mismatches(
    packet: EvidencePacket, markdown: str, source_metadata: dict[str, dict] | None = None
) -> list[dict]:
    """Sentences that name an organisation's guidance but whose GOVERNING
    citation is not that organisation's source.

    The governing citation of a sentence is its own `[@id]`s, or — when it
    carries none — the first citation that follows it in the same paragraph,
    which is how a reader attaches it. Only organisations that lead a packet
    source id are considered, so the check can never ask for a source the
    packet does not hold.
    """
    orgs = _organisation_tokens(packet)
    if not orgs:
        return []
    members = _organisation_members(packet, source_metadata)
    pattern = re.compile(
        r"^(?:[A-Z][a-z]+\s+){0,2}(?:the\s+)?(" + "|".join(re.escape(o) for o in sorted(orgs))
        + r")\b[^.;]{0,50}?\b" + _ATTRIBUTION_VERB
    )
    out: list[dict] = []
    for paragraph in re.split(r"\n\s*\n", _body(markdown)):
        sentences = _sentences(paragraph)
        for n, sentence in enumerate(sentences):
            m = pattern.search(_CITE_RE.sub("", sentence))
            if not m:
                continue
            org = m.group(1)
            governing = _CITE_RE.findall(sentence)
            if not governing:
                for later in sentences[n + 1:]:
                    governing = _CITE_RE.findall(later)
                    if governing:
                        break
            if not governing:
                continue
            if any(sid in members[org] for sid in governing):
                continue
            out.append(
                {
                    "organisation": org,
                    "sentence": sentence.strip()[:240],
                    "governing_citations": governing,
                    "organisation_sources": sorted(members[org]),
                }
            )
    return out


#: Units that are measurements, not counted things. A changed word after one
#: of these is a unit question the numeric checker already owns.
_MEASURE_UNITS = frozenset(
    {"%", "mg", "g", "kg", "ml", "l", "mmhg", "ft", "feet", "m", "km", "min", "minutes",
     "h", "hours", "s", "seconds", "c", "f", "°c", "°f", "miles", "nm", "mph", "kph",
     "days", "weeks", "months", "years", "units", "times", "breaths", "beats", "degrees",
     "meters", "metres", "inches", "liters", "litres", "percent", "points", "joules", "volts",
     "amperes", "kilograms", "grams", "milligrams", "micrograms", "millimeters", "centimeters"}
)
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z-]*")


def _initials(words: list[str]) -> str:
    return "".join(w[0] for w in words if w).lower()


def count_noun_changes(packet: EvidencePacket, markdown: str) -> list[dict]:
    """A counted noun that differs between a numeric claim and the draft.

    Narrow on purpose (tightened by the 2026-09-15 cross-topic audit, where
    the first version flagged "2 days" against an unrelated "2 L/min"):

    * the claim's quantity is a whole number and its unit a PLURAL word that
      is not a measurement or time unit ("10 or more HAAs", "6 vials");
    * the claim is flagged only when NO draft occurrence of its exact value
      phrase is followed by the unit, its singular, an abbreviation it
      starts with, or an expansion whose initials spell it ("helicopter air
      ambulances" for "HAAs") — one unrelated occurrence of a bare number is
      not a changed noun.

    Anything flagged is surfaced for a reader, never auto-failed.
    """
    body = _CITE_RE.sub(" ", _body(markdown))
    out: list[dict] = []
    for claim in packet.numeric_claims:
        unit = (claim.unit or "").strip()
        value = (claim.value or "").strip()
        if not unit or not value or ";" in unit or not _WORD_RE.fullmatch(unit):
            continue
        u = unit.lower()
        if u in _MEASURE_UNITS or len(u) < 3 or not u.endswith("s"):
            continue
        numbers = _NUM_RE.findall(value)
        if not numbers or any(not n.replace(",", "").isdigit() for n in numbers):
            continue
        accepted = {u, u.rstrip("s")}
        mismatches: list[list[str]] = []
        matched = False
        for m in re.finditer(rf"(?<![\w.-]){re.escape(value)}(?![\w])", body):
            following = _WORD_RE.findall(body[m.end(): m.end() + 60])[:4]
            if not following:
                continue
            first = following[0].lower()
            if (
                first in accepted
                or first.rstrip("s") in accepted
                or any(_initials(following[:k]) == u.rstrip("s") for k in (2, 3, 4))
            ):
                matched = True
                break
            mismatches.append(following)
        if matched or not mismatches:
            continue
        out.append(
            {
                "claim_id": claim.claim_id,
                "claim_phrase": f"{value} {unit}",
                "draft_phrase": f"{value} {' '.join(mismatches[0][:3])}",
            }
        )
    return out


def run_preflight(
    topic_id: str,
    markdown: str,
    packet: EvidencePacket,
    source_metadata: dict[str, dict] | None = None,
) -> PreflightReport:
    """Every deterministic check, before any model is paid to read the draft."""
    from wmed.publication.references import integrity_reasons
    from wmed.writing.writer import draft_citations

    blocking: list[str] = []
    packet_ids = {s.source_id for s in packet.sources}
    unknown = sorted(set(draft_citations(markdown)) - packet_ids)
    if unknown:
        blocking.append("UNKNOWN_CITATIONS: draft cites sources absent from the packet: " + ", ".join(unknown))
    blocking.extend(integrity_reasons(markdown))

    units: list[VerificationUnit] = []
    numeric = unrepresented_numeric_claims(packet, markdown)
    for c in numeric:
        units.append(
            attention_unit(
                "numeric_unrepresented",
                c.claim_id,
                f"{c.claim_id}: {c.value} {c.unit or ''}".rstrip(),
                claim_ids=[c.claim_id],
            )
        )
    attributions = attribution_mismatches(packet, markdown, source_metadata)
    for n, a in enumerate(attributions, start=1):
        units.append(
            attention_unit(
                "attribution_citation",
                f"{a['organisation'].lower()}-{n:02d}",
                f"{a['organisation']} sentence governed by {', '.join(a['governing_citations'])} "
                f"(its sources: {', '.join(a['organisation_sources'][:3])}): “{a['sentence'][:160]}”",
            )
        )
    nouns = count_noun_changes(packet, markdown)
    for a in nouns:
        units.append(
            attention_unit(
                "count_noun",
                a["claim_id"],
                f"{a['claim_id']} counts “{a['claim_phrase']}”; the draft says “{a['draft_phrase']}”",
                claim_ids=[a["claim_id"]],
            )
        )
    return PreflightReport(
        topic_id=topic_id,
        blocking=blocking,
        attention_units=units,
        summary={
            "blocking": len(blocking),
            "numeric_unrepresented": len(numeric),
            "attribution_citation": len(attributions),
            "count_noun": len(nouns),
        },
    )
