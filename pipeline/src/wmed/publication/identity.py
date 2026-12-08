"""Artifact identity: which exact bytes were approved (Stage 5).

INVARIANT
    An approval binds to the artifact that was approved, and to nothing else.
    A physician who reads a chapter and approves it has approved THAT chapter.
    If a sentence changes afterwards, the approval is no longer evidence about
    the artifact in hand, and any authorization derived from it must lapse.

The digest therefore covers everything a reader sees plus the frontmatter
fields whose value could change what the chapter MEANS (its identity, its
topic, the evidence window, the source list). It deliberately excludes the
fields that publication itself rewrites — status, dates, the verification and
acceptance blocks — because those change between the approved candidate and
the published file without changing one word of medicine. Hashing them would
make every approval self-invalidating at the moment of publication.

Structured values are hashed, not YAML text: the same frontmatter re-emitted by
`yaml.safe_dump` differs in quoting and flow style while meaning the same
thing, and an identity check that fails on quoting is an identity check nobody
can use.
"""

from __future__ import annotations

import hashlib
import json

import yaml

_FM_BOUNDARY = "---\n"

#: Frontmatter fields that are part of the artifact's meaning. Anything not
#: listed is treated as publication bookkeeping and excluded from identity.
#: An allowlist, like the other gate policies: a field added later is excluded
#: until someone decides it belongs, rather than silently breaking every
#: existing approval the first time publication touches it.
IDENTITY_FRONTMATTER_FIELDS = (
    "id",
    "title",
    "domain",
    "evidence_through",
    "sources",
    "related",
    # The structured clinical summary is MEANING: a physician approves it by
    # approving the chapter. Absent on every chapter published before it
    # existed, and absent keys do not enter the header, so those digests are
    # unchanged (test_clinical_summary::test_live_digests_unchanged).
    "clinical_summary",
)

#: Fields publication rewrites; listed only so the exclusion is documented
#: where someone changing `finalize_frontmatter` will read it.
VOLATILE_FRONTMATTER_FIELDS = (
    "created",
    "last_updated",
    "status",
    "published",
    "verification",
    "acceptance",
)


def split_frontmatter(text: str) -> tuple[dict | None, str]:
    """Return (frontmatter dict, body). (None, text) when absent/invalid."""
    if not text.startswith(_FM_BOUNDARY):
        return None, text
    end = text.find("\n---\n", len(_FM_BOUNDARY))
    if end == -1:
        return None, text
    try:
        fm = yaml.safe_load(text[len(_FM_BOUNDARY) : end + 1])
    except yaml.YAMLError:
        return None, text
    if not isinstance(fm, dict):
        return None, text
    return fm, text[end + len("\n---\n") :].lstrip("\n")


def canonical_body(body: str) -> str:
    """Whitespace-canonical body.

    Minimal on purpose: line endings, trailing spaces, and trailing blank
    lines. Collapsing whitespace harder would hide markdown structure — a list
    item merged into a paragraph reads differently to a physician — and the
    whole point of the digest is to notice that.
    """
    lines = [line.rstrip() for line in body.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    return "\n".join(lines).strip("\n") + "\n"


def canonical_candidate(draft_text: str) -> str:
    """The identity-bearing content of a draft, as a stable string."""
    fm, body = split_frontmatter(draft_text)
    subset = {k: (fm or {}).get(k) for k in IDENTITY_FRONTMATTER_FIELDS if (fm or {}).get(k) is not None}
    header = json.dumps(subset, sort_keys=True, ensure_ascii=False, default=str)
    return header + "\n" + canonical_body(body)


def candidate_digest(draft_text: str) -> str:
    """sha256 of the canonicalized artifact. Stable across publication."""
    return hashlib.sha256(canonical_candidate(draft_text).encode("utf-8")).hexdigest()


def packet_digest(packet_text: str | bytes) -> str:
    """sha256 of the EXACT frozen evidence packet file.

    Raw bytes, deliberately — not `EvidencePacket.model_dump_json()`. A
    verification record is received from a model and re-serialized, so hashing
    its canonical model form is right; a packet is a frozen artifact read off
    disk and never re-emitted. Hashing the model would make a pydantic upgrade
    or a new optional field change the digest of a packet nobody touched, and
    every stored binding would lapse for a reason that has nothing to do with
    the evidence. `EvidencePacket` has already grown fields twice.
    """
    data = packet_text.encode("utf-8") if isinstance(packet_text, str) else packet_text
    return hashlib.sha256(data).hexdigest()


def verification_digest(record) -> str:
    """sha256 of a verification record, canonicalized the way acceptance reads it.

    Issue ids are assigned first, because that is the form adjudications are
    written against: fingerprinting the raw record while reconciling the
    id-assigned one would make an acceptance record valid and invalid at the
    same time.

    The per-issue content ``fingerprint`` is EXCLUDED. It is derived from the
    fields already inside this digest, so it adds no information — and
    including it would have changed the digest of every verification record
    ever written, invalidating the binding of all eight published chapters
    (backlog item 22). Anything else added to the record still changes the
    digest, as it must.
    """
    from wmed.models.run import assign_issue_ids

    record = assign_issue_ids(record)
    return hashlib.sha256(
        record.model_dump_json(exclude=digest_exclusions(record)).encode("utf-8")
    ).hexdigest()


def digest_exclusions(record) -> dict:
    """Fields left out of `verification_digest` for THIS record.

    The fingerprint always (see above). The fields added by the
    verifier-stability review (2026-09-15) — `verification_matrix` on the
    record, `requirement_id` and `unit_ids` on each issue — only while they
    hold their empty defaults: a record written before they existed then
    serializes byte-for-byte as it did, and every stored binding still
    verifies, while a record that CARRIES a matrix or a requirement id has
    that content inside its digest, where tampering with it breaks the
    binding.
    """
    per_issue: dict = {}
    for n, issue in enumerate(record.issues):
        fields = {"fingerprint"}
        if issue.requirement_id is None:
            fields.add("requirement_id")
        if not issue.unit_ids:
            fields.add("unit_ids")
        per_issue[n] = fields
    exclude: dict = {"issues": per_issue} if per_issue else {}
    if record.verification_matrix is None:
        exclude["verification_matrix"] = True
    if getattr(record, "criteria_evaluation", None) is None:
        exclude["criteria_evaluation"] = True
    return exclude
