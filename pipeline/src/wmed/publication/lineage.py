"""Verification lineage: which verifier call a publication-bound record came from.

INVARIANT
    Byte-identical verification artifacts have identical verification meaning,
    wherever they sit and whatever they are called. Raw-verifier identity is
    PROVEN from structured provenance or supplied explicitly; it is never
    inferred from a pathname, and it never silently degrades to "raw is the
    bound record".

Two different objects live behind the word "verification":

BOUND
    the exact record a publication and its acceptance are bound to, by digest.

RAW
    the adversarial verifier's own call, from which any routed or adjudicated
    record ultimately derives.

They are the same object for a chapter published straight off its verifier and
different objects for one that went through `route-findings`. The published
page shows both verdicts, so getting the relationship wrong puts a verdict in
the verifier's mouth that it never gave.

WHY THIS MODULE EXISTS
    Publication used to read lineage off the FILENAME: a record whose name
    ended `-routed.json` was treated as derived and its sibling as the raw
    call, and anything else was treated as raw-equals-bound. Passing the
    durable `knowledge/published/<topic>/verification.json` — byte-identical to
    the routed record, differently named — therefore produced a DIFFERENT
    publication: the raw copy was dropped from the bundle and the page would
    have reported the routed verdict as the verifier's own. Same bytes, same
    meaning, different provenance. That is what this module removes.

HOW LINEAGE IS ESTABLISHED
    Explicitly, by the operator (`--raw-verification-file`), and checked by
    digest. What structured provenance supplies is the REQUIREMENT: the fact
    that a distinct raw artifact exists and must be produced. Three sources can
    raise that requirement, and none of them may substitute for the artifact:

    1. a lineage record written when the derived record was created,
       found by matching its bound digest — not by its path;
    2. the active publication of this topic, when it is bound to this same
       record and names a distinct raw verifier;
    3. the `-routed.json` naming convention, which is a HINT ONLY: it can
       cause a refusal and can never name, supply or imply a digest.

    When a requirement stands and no raw artifact is supplied, publication
    fails closed. It never resolves to raw-equals-bound.

RESIDUAL, stated rather than hidden
    A FIRST publication of a routed record for which no lineage record was
    written and no naming hint applies still resolves to DIRECT. Nothing in the
    repository knows otherwise: a verification record carries no parent field,
    and inventing one would rewrite immutable artifacts. `route-findings
    --write` now emits the lineage record precisely so this case reduces to
    "the derived record was made by hand", where the operator holds the truth.
"""

from __future__ import annotations

import dataclasses
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path

from wmed.ioutil import atomic_write_text
from wmed.paths import RepoPaths
from wmed.publication.identity import split_frontmatter, verification_digest

#: Suffix of a lineage record. Discovery uses it to find candidates; the
#: record's CONTENT decides whether it applies. A file's name never decides.
LINEAGE_SUFFIX = ".lineage.json"
#: The RESEARCH lineage record `wmed research-recover` writes beside a
#: recovered packet (`runs/<run>/evidence.lineage.json`, wmed.cli.commands.research). It is a
#: different record type that merely shares the suffix: it names a packet, not
#: a verifier call, and carries no `record` kind. Verification lineage records
#: are named after the derived VERIFICATION artifact (`lineage_record_path`),
#: so no verification record can take this name. Discovery skips exactly this
#: filename under `runs/`; every other `*.lineage.json` is still parsed, and a
#: malformed one still refuses publication (altitude-physiology, 2026-09-25).
RESEARCH_LINEAGE_FILENAME = "evidence.lineage.json"
LINEAGE_RECORD_KIND = "verification lineage"
_SHA_RE = re.compile(r"^[0-9a-f]{64}$")
#: Operator convenience from `route-findings --write`. Hint only: see the
#: module docstring. It may cause a refusal; it may never establish an identity.
ROUTED_SUFFIX = "-routed.json"


class Relationship(str, Enum):
    #: The bound record IS the verifier's own call.
    DIRECT = "direct"
    #: The bound record was derived from a distinct raw verifier call.
    ROUTED = "routed"


class LineageError(Exception):
    """Raw lineage could not be established. Publication fails closed.

    `kind` is one of:
      "unresolved"      a distinct raw artifact is required and was not supplied
      "mismatch"        the supplied raw artifact is not the required one
      "incoherent"      a lineage record contradicts itself
      "malformed"       a lineage record does not parse as one
      "topic_mismatch"  a lineage record for this record names another topic
    """

    def __init__(self, kind: str, detail: str) -> None:
        super().__init__(f"{kind}: {detail}")
        self.kind = kind
        self.detail = detail


@dataclass(frozen=True)
class RawRequirement:
    """Structured evidence that the bound record has a distinct raw parent.

    `raw_sha256` is None when the source can establish THAT a distinct raw
    exists without naming it — the filename hint, which is deliberately never
    allowed to name a digest.
    """

    raw_sha256: str | None
    source: str


@dataclass(frozen=True)
class VerificationLineage:
    topic_id: str
    bound_sha256: str
    raw_sha256: str
    relationship: Relationship
    #: The raw artifact's bytes, to be persisted beside the bound record. None
    #: when raw IS bound: the convention keeps one copy of one object.
    raw_text: str | None
    #: What proved a distinct raw was required, for the operator's benefit.
    #: Advisory prose, and deliberately NOT part of identity: which source
    #: demanded the artifact can depend on where the operator happened to keep
    #: the file, and two lineages naming the same two records ARE the same
    #: lineage. Equality here is what the path-invariance property compares.
    requirements: tuple[str, ...] = dataclasses.field(default=(), compare=False)

    @property
    def is_routed(self) -> bool:
        return self.relationship is Relationship.ROUTED


def _digest_of(text: str, *, what: str) -> str:
    from wmed.models.run import VerificationRecord

    try:
        return verification_digest(VerificationRecord.model_validate_json(text))
    except Exception as exc:
        raise LineageError(
            "malformed", f"{what} does not parse as a verification record ({type(exc).__name__})"
        ) from exc


# ---------------------------------------------------------------------------
# Lineage records
# ---------------------------------------------------------------------------


def lineage_record(topic_id: str, *, bound_sha256: str, raw_sha256: str, now: datetime | None = None) -> dict:
    """The structured statement that `bound` was derived from `raw`.

    New metadata about two existing artifacts. Neither artifact is touched: a
    verification record is immutable evidence of what a verifier said, and its
    digest is what every binding in the repository names it by.
    """
    return {
        "record": LINEAGE_RECORD_KIND,
        "topic_id": topic_id,
        "bound_verification_sha256": bound_sha256,
        "raw_verification_sha256": raw_sha256,
        "relationship": Relationship.ROUTED.value,
        "derived_at": (now or datetime.now(UTC)).isoformat(),
    }


def write_lineage_record(
    path: Path, topic_id: str, *, bound_text: str, raw_text: str, now: datetime | None = None
) -> Path:
    """Write the lineage record for a derived verification artifact."""
    rec = lineage_record(
        topic_id,
        bound_sha256=_digest_of(bound_text, what="the derived record"),
        raw_sha256=_digest_of(raw_text, what="the originating record"),
        now=now,
    )
    atomic_write_text(path, json.dumps(rec, indent=2) + "\n")
    return path


def lineage_record_path(derived: Path) -> Path:
    """Where the lineage record for a derived verification artifact lives.

    Beside it, for a human reading the directory. Resolution never uses this:
    records are matched by the digest they name.
    """
    return derived.with_name(derived.name.removesuffix(".json") + LINEAGE_SUFFIX)


def _parse_lineage(path: Path) -> dict:
    try:
        rec = json.loads(path.read_text())
    except Exception as exc:
        raise LineageError("malformed", f"{path.name} is not readable JSON ({type(exc).__name__})") from exc
    if not isinstance(rec, dict) or rec.get("record") != LINEAGE_RECORD_KIND:
        raise LineageError("malformed", f"{path.name} is not a {LINEAGE_RECORD_KIND} record")
    for field in ("topic_id", "bound_verification_sha256", "raw_verification_sha256"):
        if not isinstance(rec.get(field), str) or not rec[field]:
            raise LineageError("malformed", f"{path.name} has no {field}")
    for field in ("bound_verification_sha256", "raw_verification_sha256"):
        if not _SHA_RE.match(rec[field]):
            raise LineageError("malformed", f"{path.name}: {field} is not a sha256 digest")
    if rec.get("relationship") not in (None, Relationship.ROUTED.value, Relationship.DIRECT.value):
        raise LineageError("malformed", f"{path.name}: unknown relationship {rec['relationship']!r}")
    return rec


def _lineage_records(paths: RepoPaths, topic_id: str) -> list[tuple[Path, dict]]:
    """Every lineage record that could speak about this topic's publication."""
    found: list[Path] = []
    if paths.runs.is_dir():
        found.extend(
            p for p in sorted(paths.runs.glob(f"*-{topic_id}/*{LINEAGE_SUFFIX}"))
            if p.name != RESEARCH_LINEAGE_FILENAME
        )
    if paths.verification.is_dir():
        found.extend(sorted(paths.verification.glob(f"*{LINEAGE_SUFFIX}")))
    return [(p, _parse_lineage(p)) for p in found]


# ---------------------------------------------------------------------------
# Requirements
# ---------------------------------------------------------------------------


def _published_requirement(paths: RepoPaths, topic_id: str, bound_sha256: str) -> RawRequirement | None:
    """The active publication, when it is bound to THIS record and names a
    distinct raw verifier. Durable, tracked, and readable from a clean clone —
    which is what makes a replacement's lineage provable without `runs/`."""
    report = paths.reports / f"{topic_id}.md"
    if not report.is_file():
        return None
    fm, _ = split_frontmatter(report.read_text())
    v = (fm or {}).get("verification") or {}
    bound, raw = v.get("sha256"), v.get("raw_sha256")
    if not isinstance(bound, str) or not isinstance(raw, str):
        return None
    if bound != bound_sha256 or raw == bound:
        return None
    return RawRequirement(
        raw_sha256=raw,
        source=(
            f"the active publication of {topic_id}, which is bound to this same record and "
            f"names raw verifier {raw[:12]}…"
        ),
    )


def _naming_hint(bound_path: Path | None, bound_sha256: str) -> RawRequirement | None:
    """HINT ONLY. `route-findings --write` names a derived record after its
    source, so the name is evidence that a distinct raw call happened. It is
    NOT evidence of which call: this returns a requirement with no digest, so
    the convention can refuse a publication and can never fill one in."""
    if bound_path is None or not bound_path.name.endswith(ROUTED_SUFFIX):
        return None
    sibling = bound_path.with_name(bound_path.name[: -len(ROUTED_SUFFIX)] + ".json")
    if not sibling.is_file():
        # The originating record is NOT beside it. That is a reason to refuse,
        # never a reason to conclude the bound record is the verifier's own:
        # an absent file is absence of evidence. The old code refused here for
        # the same reason, and losing that would have been a weakening.
        return RawRequirement(
            raw_sha256=None,
            source=(
                f"{bound_path.name} is named as a derived record and its originating record "
                f"is not beside it at {sibling.name} (naming convention: a hint, never an "
                "identity)"
            ),
        )
    try:
        if _digest_of(sibling.read_text(), what=sibling.name) == bound_sha256:
            return None
    except LineageError:
        pass
    return RawRequirement(
        raw_sha256=None,
        source=(
            f"{bound_path.name} is named as a derived record and {sibling.name} beside it is a "
            "different record (naming convention: a hint, never an identity)"
        ),
    )


def raw_requirements(
    paths: RepoPaths,
    topic_id: str,
    bound_sha256: str,
    *,
    bound_path: Path | None = None,
) -> list[RawRequirement]:
    """Everything the repository knows that says a distinct raw artifact exists.

    Raises LineageError for records that cannot be trusted at all — a malformed
    lineage record, one that contradicts itself, or one that claims this exact
    bound record for another topic. Silence is not an option there: a lineage
    record nobody can read is exactly the state this module refuses to publish
    through.
    """
    reqs: list[RawRequirement] = []
    for path, rec in _lineage_records(paths, topic_id):
        if rec["bound_verification_sha256"] == rec["raw_verification_sha256"]:
            raise LineageError(
                "incoherent",
                f"{path.name} names one record as both the bound and the raw verification "
                f"({rec['bound_verification_sha256'][:12]}…)",
            )
        if rec["bound_verification_sha256"] != bound_sha256:
            continue
        if rec["topic_id"] != topic_id:
            raise LineageError(
                "topic_mismatch",
                f"{path.name} describes this exact bound record {bound_sha256[:12]}… but names "
                f"topic {rec['topic_id']!r}, not {topic_id!r}",
            )
        reqs.append(
            RawRequirement(
                raw_sha256=rec["raw_verification_sha256"],
                source=f"lineage record {path.name} (raw {rec['raw_verification_sha256'][:12]}…)",
            )
        )
    pub = _published_requirement(paths, topic_id, bound_sha256)
    if pub is not None:
        reqs.append(pub)
    hint = _naming_hint(bound_path, bound_sha256)
    if hint is not None:
        reqs.append(hint)

    pinned = {r.raw_sha256 for r in reqs if r.raw_sha256}
    if len(pinned) > 1:
        raise LineageError(
            "incoherent",
            "structured lineage disagrees about the raw verifier: "
            + ", ".join(sorted(f"{s[:12]}…" for s in pinned)),
        )
    return reqs


# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------


def resolve_verification_lineage(
    paths: RepoPaths,
    topic_id: str,
    *,
    bound_text: str,
    raw_text: str | None = None,
    bound_path: Path | None = None,
) -> VerificationLineage:
    """Establish the raw/bound relationship from content, never from paths.

    `bound_path` is accepted for ONE purpose: the naming convention may raise a
    requirement. Nothing about the returned lineage depends on it otherwise, and
    a valid publication input set resolves identically under any filename.
    """
    bound_sha = _digest_of(bound_text, what="the publication-bound record")
    reqs = raw_requirements(paths, topic_id, bound_sha, bound_path=bound_path)
    sources = tuple(r.source for r in reqs)

    if raw_text is None:
        if reqs:
            pinned = next((r.raw_sha256 for r in reqs if r.raw_sha256), None)
            want = f" Supply the record whose digest is {pinned}." if pinned else ""
            raise LineageError(
                "unresolved",
                "a distinct raw verifier record is required and none was supplied: "
                + "; ".join(sources)
                + "."
                + want,
            )
        return VerificationLineage(
            topic_id=topic_id,
            bound_sha256=bound_sha,
            raw_sha256=bound_sha,
            relationship=Relationship.DIRECT,
            raw_text=None,
        )

    raw_sha = _digest_of(raw_text, what="the raw verifier record")
    if raw_sha == bound_sha:
        # CANONICALISATION, not tolerance. Supplying the bound record as its own
        # raw is a statement that the publication is direct, and it is recorded
        # as one: a second identical copy would only invite the two to drift.
        # It is a contradiction only when something says a distinct raw exists.
        if reqs:
            raise LineageError(
                "mismatch",
                "the supplied raw record IS the publication-bound record, but a distinct raw "
                "verifier is required: " + "; ".join(sources),
            )
        return VerificationLineage(
            topic_id=topic_id,
            bound_sha256=bound_sha,
            raw_sha256=bound_sha,
            relationship=Relationship.DIRECT,
            raw_text=None,
        )

    for r in reqs:
        if r.raw_sha256 and r.raw_sha256 != raw_sha:
            raise LineageError(
                "mismatch",
                f"the supplied raw record hashes to {raw_sha[:12]}…, but {r.source} requires "
                f"{r.raw_sha256[:12]}…",
            )
    return VerificationLineage(
        topic_id=topic_id,
        bound_sha256=bound_sha,
        raw_sha256=raw_sha,
        relationship=Relationship.ROUTED,
        raw_text=raw_text,
        requirements=sources,
    )
