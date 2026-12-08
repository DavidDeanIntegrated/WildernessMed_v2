"""Which representation of a scientific work is the usable evidence artifact?

INVARIANTS
    Source authority and artifact retrievability are ORTHOGONAL.

    A retrieval failure describes a retrieval path, not the existence or the
    authority of the scientific work behind it.

    A landing page, abstract, metadata record or search snippet must never
    silently become equivalent to full text.

    Several URLs for one scientific work must not inflate the source count.

The pipeline conflated four different things, and hypothermia showed what that
costs. `source_id_for(doi, pmid, url)` falls back to `web-<hash(url)>`, so the
SAME work reached by two paths with no shared persistent id became two sources —
which is how the ELSO 2025 guideline ended up in one chapter twice, once as
`doi-10-1097-mat-…` and once as an organisation-hosted full text. Retrieval
stored whatever came back with 300 characters of text, so an HTTP 200 landing
page and a full guideline were the same kind of object. Which representation won
depended on the ORDER of an if-chain in `retrieve_candidates` and on which
clients happened to be passed. And a 403 from a publisher was recorded as a
free-text skip reason, indistinguishable from a parse failure or a work that
genuinely does not exist.

This module separates them:

    ScientificWork      the work itself, identified by DOI/PMID/…
      ArtifactCandidate  one retrievable representation of it
        completeness     how much of the work the artifact actually contains
        provenance       who served it
        retrieval        what happened when we asked
      SelectedArtifact   the one deterministic winner, with its reason

No model call, no network, no topic-specific rule. Everything here is pure over
its inputs, which is what lets selection be order-independent and idempotent.
"""

from __future__ import annotations

import re
from enum import Enum

from pydantic import BaseModel, Field

from wmed.models.source import AssertionKind

# ---------------------------------------------------------------------------
# Identity: the WORK, not the URL
# ---------------------------------------------------------------------------


class WorkIdentityKind(str, Enum):
    """How confidently two artifacts are known to be the same work.

    Ordered by confidence, and the order is load-bearing: a bibliographic
    fallback must never outrank a persistent identifier when the two disagree.
    """

    DOI = "doi"
    PMID = "pmid"
    OTHER_PERSISTENT_ID = "other_persistent_id"
    #: Normalized title + issuer/journal + year. Deliberately conservative: it
    #: merges only on an EXACT match of all three, because a fuzzy title match
    #: that merges two different guidelines silently destroys one of them.
    BIBLIOGRAPHIC = "bibliographic"
    #: No shared identity established. Never merged with anything.
    UNIDENTIFIED = "unidentified"


IDENTITY_CONFIDENCE: dict[WorkIdentityKind, int] = {
    WorkIdentityKind.DOI: 4,
    WorkIdentityKind.PMID: 3,
    WorkIdentityKind.OTHER_PERSISTENT_ID: 2,
    WorkIdentityKind.BIBLIOGRAPHIC: 1,
    WorkIdentityKind.UNIDENTIFIED: 0,
}


class WorkIdentity(BaseModel):
    kind: WorkIdentityKind
    value: str

    @property
    def key(self) -> str:
        return f"{self.kind.value}:{self.value}"

    @property
    def confidence(self) -> int:
        return IDENTITY_CONFIDENCE[self.kind]


def _norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def work_identity(
    *,
    doi: str | None = None,
    pmid: str | None = None,
    other_id: str | None = None,
    title: str | None = None,
    issuer: str | None = None,
    year: str | int | None = None,
    locator: str | None = None,
) -> WorkIdentity:
    """The identity of the WORK an artifact represents.

    A URL is an artifact locator, never a work identity: two URLs can serve one
    work and one URL can serve several. When nothing persistent is known the
    identity falls back to the locator and is marked UNIDENTIFIED, so grouping
    keeps such artifacts apart rather than guessing.
    """
    if doi:
        return WorkIdentity(kind=WorkIdentityKind.DOI, value=doi.strip().lower())
    if pmid:
        return WorkIdentity(kind=WorkIdentityKind.PMID, value=str(pmid).strip())
    if other_id:
        return WorkIdentity(
            kind=WorkIdentityKind.OTHER_PERSISTENT_ID, value=other_id.strip().lower()
        )
    # All three, exactly, or nothing. Two of three is where a fallback starts
    # merging different editions of the same guideline.
    if title and issuer and year:
        return WorkIdentity(
            kind=WorkIdentityKind.BIBLIOGRAPHIC,
            value=f"{_norm_title(title)}|{_norm_title(issuer)}|{str(year).strip()}",
        )
    return WorkIdentity(kind=WorkIdentityKind.UNIDENTIFIED, value=(locator or "").strip())


# ---------------------------------------------------------------------------
# What an artifact IS
# ---------------------------------------------------------------------------


class ArtifactCompleteness(str, Enum):
    """How much of the work this artifact actually contains.

    HTTP 200 is not on this list, because HTTP 200 is not a fact about content.
    """

    FULL_TEXT = "full_text"
    PARTIAL_TEXT = "partial_text"
    ABSTRACT = "abstract"
    LANDING_PAGE = "landing_page"
    METADATA_ONLY = "metadata_only"


#: How USABLE a representation is, independent of who served it. Completeness
#: leads selection: a repository's full text is worth more than an issuer's
#: metadata record, because the question is what the evidence says.
USABILITY: dict[ArtifactCompleteness, int] = {
    ArtifactCompleteness.FULL_TEXT: 5,
    ArtifactCompleteness.PARTIAL_TEXT: 4,
    ArtifactCompleteness.ABSTRACT: 3,
    ArtifactCompleteness.LANDING_PAGE: 2,
    ArtifactCompleteness.METADATA_ONLY: 1,
}


class ArtifactProvenanceClass(str, Enum):
    """WHO served this representation. Not a medical authority judgement — the
    evidence tier system owns that, and a body's guideline is exactly as
    authoritative whether the issuer or a publisher served the bytes."""

    ISSUER_ORGANIZATION = "issuer_organization"
    PUBLISHER = "publisher"
    TRUSTED_REPOSITORY = "trusted_repository"
    BIBLIOGRAPHIC_DATABASE = "bibliographic_database"
    OTHER = "other"


PROVENANCE_RANK: dict[ArtifactProvenanceClass, int] = {
    ArtifactProvenanceClass.ISSUER_ORGANIZATION: 4,
    ArtifactProvenanceClass.PUBLISHER: 3,
    ArtifactProvenanceClass.TRUSTED_REPOSITORY: 2,
    ArtifactProvenanceClass.BIBLIOGRAPHIC_DATABASE: 1,
    ArtifactProvenanceClass.OTHER: 0,
}


class RetrievalStatus(str, Enum):
    """What happened when we asked for this artifact.

    Kept separate from completeness and from authority on purpose. The three
    answer different questions and collapsing them is what let "the publisher
    said 403" become "the evidence does not exist".
    """

    SUCCESS = "success"
    NOT_FOUND = "not_found"
    ACCESS_DENIED = "access_denied"
    PAYWALLED_OR_SUBSCRIPTION = "paywalled_or_subscription"
    PARSE_FAILURE = "parse_failure"
    NETWORK_FAILURE = "network_failure"
    UNSUPPORTED_FORMAT = "unsupported_format"
    NOT_ATTEMPTED = "not_attempted"
    #: The publisher answered with a human-verification layer (Cloudflare
    #: "verify you are human", an Akamai reference page, ...). A statement
    #: about the automated client, never about the work: the same URL is
    #: typically readable in a browser, and a human-verified browser session
    #: is the sanctioned way through (wmed.retrieval.browser).
    CHALLENGE_BLOCKED = "challenge_blocked"
    #: A sign-in wall (401, or a login form where the document should be).
    AUTHENTICATION_REQUIRED = "authentication_required"
    #: 429. Bounded retry after the server's own Retry-After; never a loop.
    RATE_LIMITED = "rate_limited"
    #: A previously verified browser profile met the challenge again. The
    #: remedy is one more human verification, not a retry loop and not an
    #: abstract-only downgrade.
    BROWSER_SESSION_EXPIRED_OR_RECHALLENGED = "browser_session_expired_or_rechallenged"
    #: The bytes came back fine and are a DIFFERENT WORK: the document
    #: declares a persistent identifier that is not the one we asked for.
    #: Distinct from NOT_FOUND, which says the work was not there, and from
    #: PARSE_FAILURE, which says we could not read what came back. Accepting
    #: such a download silently is how a chapter ends up citing a paper
    #: nobody chose (backlog item 10).
    IDENTITY_MISMATCH = "identity_mismatch"
    #: The document arrived and was measured over the fetcher's size ceiling,
    #: so this client never read it. A statement about OUR policy, not about
    #: the work: the full text demonstrably exists at that URL, and the
    #: sanctioned way in is a manual download plus `wmed ingest
    #: --retrieval-method manual`. Recorded as PARSE_FAILURE until 2026-09-15,
    #: which read as "we could not make sense of it" and invited a retry that
    #: could only fail the same way.
    SIZE_REFUSED = "size_refused"


#: Statuses that say something about THIS PATH and nothing about the work.
#: None of them may be read as "no full text exists" or "the science is unknown".
PATH_LIMITED_STATUSES = frozenset(
    {
        RetrievalStatus.ACCESS_DENIED,
        RetrievalStatus.PAYWALLED_OR_SUBSCRIPTION,
        RetrievalStatus.NETWORK_FAILURE,
        RetrievalStatus.PARSE_FAILURE,
        RetrievalStatus.UNSUPPORTED_FORMAT,
        RetrievalStatus.NOT_FOUND,
        RetrievalStatus.NOT_ATTEMPTED,
        RetrievalStatus.CHALLENGE_BLOCKED,
        RetrievalStatus.AUTHENTICATION_REQUIRED,
        RetrievalStatus.RATE_LIMITED,
        RetrievalStatus.BROWSER_SESSION_EXPIRED_OR_RECHALLENGED,
        RetrievalStatus.SIZE_REFUSED,
    }
)

#: Path statuses a persisted, human-verified browser session is expected to
#: resolve. Paywalls and sign-in walls are not on the list: a session that
#: passed a bot check has no entitlement it did not have before.
BROWSER_RESOLVABLE_STATUSES = frozenset(
    {RetrievalStatus.CHALLENGE_BLOCKED, RetrievalStatus.BROWSER_SESSION_EXPIRED_OR_RECHALLENGED}
)


class FullTextAvailability(str, Enum):
    """What is known about the WORK's full text, independent of which
    representation happens to be stored.

    A source can hold an abstract AND carry ``challenge_blocked`` here: the
    abstract is what we have, the challenge is what stands between us and the
    rest. Collapsing the two into ``completeness: abstract`` is exactly the
    provenance loss this enum exists to prevent.
    """

    RETRIEVED = "retrieved"
    #: Seen, measured, and larger than this client reads. The full text exists
    #: and a human can supply it; nothing about the work is unknown.
    SIZE_REFUSED = "size_refused"
    CHALLENGE_BLOCKED = "challenge_blocked"
    PAYWALLED = "paywalled"
    AUTHENTICATION_REQUIRED = "authentication_required"
    RATE_LIMITED = "rate_limited"
    TRANSIENT_FETCH_ERROR = "transient_fetch_error"
    PARSE_FAILED = "parse_failed"
    NOT_FOUND = "not_found"
    #: The official route was reached, answered normally, and offered no more
    #: than an abstract. The only member that is a statement about the WORK's
    #: public representation rather than about a retrieval path — and it is
    #: reachable only through a successful, unchallenged official fetch.
    ABSTRACT_ONLY_CONFIRMED = "abstract_only_confirmed"
    NOT_ATTEMPTED = "not_attempted"
    #: Attempted; weaker representation held; no route answered conclusively.
    UNRESOLVED = "unresolved"


#: Availabilities that call for a browser session or a manual file, and the
#: message the pipeline surfaces for them. Never an abstract-only downgrade.
BROWSER_OR_MANUAL_AVAILABILITY = frozenset(
    {FullTextAvailability.CHALLENGE_BLOCKED, FullTextAvailability.SIZE_REFUSED}
)


class RetrievalLimitation(str, Enum):
    """What a failed or partial retrieval is allowed to conclude.

    The three below are statements about RETRIEVAL. There is deliberately no
    member meaning "the science is unknown": that is a conclusion about
    evidence, it belongs to the gap loop, and no retrieval outcome may promote
    itself into it.
    """

    ARTIFACT_RETRIEVAL_FAILED = "artifact_retrieval_failed"
    NO_USABLE_FULL_TEXT_RETRIEVED_YET = "no_usable_full_text_retrieved_yet"
    CURRENT_RETRIEVAL_POLICY_EXHAUSTED = "current_retrieval_policy_exhausted"


class ArtifactCandidate(BaseModel):
    """One retrievable representation of one scientific work."""

    locator: str
    identity: WorkIdentity
    retrieval: RetrievalStatus = RetrievalStatus.NOT_ATTEMPTED
    completeness: ArtifactCompleteness | None = None
    provenance: ArtifactProvenanceClass = ArtifactProvenanceClass.OTHER
    content_sha256: str | None = None
    parsed: bool = False
    #: Where the pointer came from. Discovery provenance, never evidence.
    discovered_by: dict = Field(default_factory=dict)
    note: str = ""

    @property
    def usable(self) -> bool:
        """Retrieved, parsed, and known to contain something.

        A search snippet is discovery provenance and never reaches this.
        """
        return (
            self.retrieval is RetrievalStatus.SUCCESS
            and self.parsed
            and self.completeness is not None
        )

    @property
    def rank(self) -> tuple:
        """Deterministic total order. Completeness leads, provenance breaks
        completeness ties, identity confidence breaks those, and the content
        digest is a stable final tie-break so two equally-ranked artifacts
        never depend on discovery order."""
        return (
            1 if self.usable else 0,
            USABILITY.get(self.completeness, 0) if self.completeness else 0,
            PROVENANCE_RANK[self.provenance],
            self.identity.confidence,
            1 if self.parsed else 0,
            self.content_sha256 or "",
            self.locator,
        )


class SelectedArtifact(BaseModel):
    artifact: ArtifactCandidate | None = None
    reason: str = ""


class ScientificWork(BaseModel):
    """One work and every representation of it we know about."""

    identity: WorkIdentity
    title: str = ""
    artifacts: list[ArtifactCandidate] = Field(default_factory=list)

    @property
    def selected(self) -> SelectedArtifact:
        return select_artifact(self.artifacts)

    @property
    def limitation(self) -> RetrievalLimitation | None:
        """What retrieval can honestly say — and it is never about the science."""
        chosen = self.selected.artifact
        if chosen is not None and chosen.completeness is ArtifactCompleteness.FULL_TEXT:
            return None
        if chosen is not None:
            return RetrievalLimitation.NO_USABLE_FULL_TEXT_RETRIEVED_YET
        if any(a.retrieval in PATH_LIMITED_STATUSES for a in self.artifacts):
            return RetrievalLimitation.ARTIFACT_RETRIEVAL_FAILED
        return RetrievalLimitation.CURRENT_RETRIEVAL_POLICY_EXHAUSTED


def select_artifact(artifacts: list[ArtifactCandidate]) -> SelectedArtifact:
    """The strongest usable representation, deterministically.

    Not a naive provenance hierarchy: an issuer's landing page loses to a
    publisher's full text, because the chapter needs what the work SAYS. Only
    when two artifacts carry the same amount of the work does who served it
    decide.
    """
    usable = [a for a in artifacts if a.usable]
    if not usable:
        return SelectedArtifact(
            artifact=None,
            reason=(
                "no usable representation retrieved yet — "
                + ", ".join(sorted({a.retrieval.value for a in artifacts}))
                if artifacts
                else "no artifacts known"
            ),
        )
    best = max(usable, key=lambda a: a.rank)
    others = [a for a in usable if a is not best]
    reason = (
        f"strongest usable representation of this work: "
        f"{best.completeness.value} from {best.provenance.value}"
    )
    if others:
        reason += (
            "; beat "
            + ", ".join(
                sorted(f"{a.completeness.value}/{a.provenance.value}" for a in others)
            )
        )
    return SelectedArtifact(artifact=best, reason=reason)


def group_by_work(artifacts: list[ArtifactCandidate]) -> list[ScientificWork]:
    """Collapse artifacts onto the works they represent.

    UNIDENTIFIED artifacts are never merged with each other: without a shared
    persistent identifier, "these look like the same paper" is a guess, and a
    wrong guess deletes evidence.
    """
    works: dict[str, ScientificWork] = {}
    for i, art in enumerate(artifacts):
        key = (
            art.identity.key
            if art.identity.kind is not WorkIdentityKind.UNIDENTIFIED
            else f"unidentified:{i}:{art.locator}"
        )
        works.setdefault(key, ScientificWork(identity=art.identity)).artifacts.append(art)
    # Stable output order, independent of how the artifacts arrived.
    return sorted(works.values(), key=lambda w: w.identity.key)


# ---------------------------------------------------------------------------
# Retrieved is not admitted
# ---------------------------------------------------------------------------

#: What each representation may be used to establish, composed with — never
#: replacing — the existing role/authority rules in `wmed.models.source`. An
#: artifact must satisfy BOTH: the source's role must permit the assertion, and
#: the representation must actually contain enough of the work to carry it.
#:
#: The asymmetry is the point. An abstract can support what an abstract states;
#: it cannot support a dose that appears only in the methods section. A landing
#: page names a guideline; it is not that guideline's recommendations.
COMPLETENESS_ASSERTIONS: dict[ArtifactCompleteness, frozenset[AssertionKind]] = {
    ArtifactCompleteness.FULL_TEXT: frozenset(AssertionKind),
    ArtifactCompleteness.PARTIAL_TEXT: frozenset(AssertionKind),
    #: Efficacy, epidemiology and mechanism are routinely stated in abstracts.
    #: Doses, evacuation criteria, treatment hierarchies and safety profiles
    #: are not, and an abstract that happens to contain one is still not the
    #: document a physician would act from.
    ArtifactCompleteness.ABSTRACT: frozenset(
        {
            AssertionKind.EFFICACY,
            AssertionKind.EPIDEMIOLOGY,
            AssertionKind.MECHANISM,
            AssertionKind.DIAGNOSTIC_ACCURACY,
            AssertionKind.INDICATION,
        }
    ),
    ArtifactCompleteness.LANDING_PAGE: frozenset(),
    ArtifactCompleteness.METADATA_ONLY: frozenset(),
}


def may_support(completeness: ArtifactCompleteness | None, assertion: AssertionKind) -> bool:
    """May a representation of this completeness carry this class of claim?

    A successful HTTP response is not on the input list, and that is deliberate.
    """
    if completeness is None:
        return False
    return assertion in COMPLETENESS_ASSERTIONS[completeness]


# ---------------------------------------------------------------------------
# Classification from what actually came back
# ---------------------------------------------------------------------------

_LANDING_MARKERS = (
    "purchase access",
    "get access",
    "subscribe",
    "sign in to read",
    "buy article",
    "add to cart",
    "institutional login",
    "download pdf",
)
_ABSTRACT_MARKERS = ("abstract", "summary")
#: A full document argues; it has sections and it cites. Structural, not
#: semantic — this is a floor, not a judgement about quality.
_FULL_TEXT_MARKERS = ("references", "bibliography", "methods", "discussion", "conclusion")

FULL_TEXT_MIN_CHARS = 8000
PARTIAL_TEXT_MIN_CHARS = 2500
ABSTRACT_MIN_CHARS = 300


#: Institutional-repository RECORD pages (Pure, DSpace, EPrints): a citation
#: record ABOUT a work, with export formats and a file link. Strict mode only
#: (issue #51 case 1: the Brighton Pure record stored as partial_text).
_REPOSITORY_RECORD_MARKERS = (
    "research output",
    "cite this",
    "bibtex",
    "access to document",
    "original language",
    "publication status",
    "number of pages",
    "export citation",
    "ty  - jour",
    "permalink",
)
#: A sentence that argues: at least eight words and terminal punctuation.
_PROSE_SENTENCE = re.compile(r"[A-Za-z][^.!?\n]{40,}?[a-z)\]%0-9][.!?](?:\s|$)")
PROSE_MIN_SENTENCES_SHORT = 3
PROSE_MIN_SENTENCES_PARTIAL = 8
_TRUNCATED_ABSTRACT = re.compile(r"\(abstract truncated at \d+ words\)", re.IGNORECASE)


_STRUCTURED_ABSTRACT_HEADS = re.compile(
    r"(?:^|\n)\s*(background|objectives?|aims?|design|setting|patients|participants|interventions?|"
    r"methods|measurements|results|conclusions?)\s*:", re.IGNORECASE)


def prose_sentences(text: str) -> int:
    flat = re.sub(r"\s+", " ", text or "")
    return sum(1 for m in _PROSE_SENTENCE.finditer(flat) if len(m.group(0).split()) >= 8)


def structured_abstract_heads(text: str) -> int:
    return len({m.group(1).lower() for m in _STRUCTURED_ABSTRACT_HEADS.finditer(text or "")})


#: A reference-list heading, and what an entry in one looks like.
_REFERENCE_HEAD = re.compile(r"\b(?:references|bibliography|literature cited|works cited)\b", re.IGNORECASE)
_REFERENCE_ENTRY = re.compile(r"\bet al\b|\b(?:19|20)\d{2}\s*[;:,.)]|\bdoi\s*:?\s*10\.\d{4,}", re.IGNORECASE)
REFERENCE_MIN_ENTRIES = 5


def reference_entries(text: str) -> int:
    """Citation-like entries after the LAST reference-list heading in the
    second half of the text (0 when there is none). Structural evidence that
    the document runs to its end; never a judgement about quality."""
    body = text or ""
    half = len(body) // 2
    heads = [m for m in _REFERENCE_HEAD.finditer(body) if m.start() >= half]
    if not heads:
        return 0
    return len(_REFERENCE_ENTRY.findall(body[heads[-1].end():]))


def jats_structure(raw: bytes | str) -> dict | None:
    """Structural facts of a JATS XML document (PMC efetch), or None when the
    bytes are not JATS. PMC withholds ``<body>`` for articles outside its
    open-access subset: front matter + abstract arrive, and no length of that
    makes it an article (issue #51; Liptzin 2018, PMC5905943, 2026-09-25)."""
    head = raw[:200_000] if isinstance(raw, bytes) else raw[:200_000].encode("utf-8", "replace")
    low = head.lower()
    if b"<article" not in low or (b"<front" not in low and b"<article-meta" not in low):
        return None
    return {
        "has_body": b"<body" in low,
        "sections": low.count(b"<sec"),
        "has_abstract": b"<abstract" in low,
        "has_ref_list": b"<ref-list" in low,
    }


def jats_completeness(raw: bytes | str) -> tuple[ArtifactCompleteness, str] | None:
    """The structural CEILING a JATS document allows, or None (not JATS, or
    JATS whose body is present: the text rule then decides)."""
    j = jats_structure(raw)
    if j is None or j["has_body"]:
        return None
    if j["has_abstract"]:
        return ArtifactCompleteness.ABSTRACT, "jats-no-body"
    return ArtifactCompleteness.METADATA_ONLY, "jats-no-body-no-abstract"


_COMPLETENESS_RANK = {
    ArtifactCompleteness.METADATA_ONLY: 0,
    ArtifactCompleteness.LANDING_PAGE: 0,
    ArtifactCompleteness.ABSTRACT: 1,
    ArtifactCompleteness.PARTIAL_TEXT: 2,
    ArtifactCompleteness.FULL_TEXT: 3,
}


def weaker(a: ArtifactCompleteness, b: ArtifactCompleteness) -> ArtifactCompleteness:
    return a if _COMPLETENESS_RANK[a] <= _COMPLETENESS_RANK[b] else b


class EffectiveCompleteness(BaseModel):
    """What a STORED artifact's content supports, beside what its label says.

    Only positive structural evidence lowers a label (a JATS deposit without
    a body, a challenge page, a repository record, text with no prose). Length
    never raises or lowers anything, and nothing here is written back: a
    stale label is REPORTED (``wmed evidence-reclassify``) and ignored by the
    strict workflow, never silently rewritten."""

    label: ArtifactCompleteness | None
    effective: ArtifactCompleteness | None
    stale: bool = False
    rule: str = ""


def effective_completeness(label: str | ArtifactCompleteness | None, raw: bytes | None, text: str | None,
                           *, method: str = "") -> EffectiveCompleteness:
    lab = ArtifactCompleteness(label) if label else None
    if lab is None:
        return EffectiveCompleteness(label=None, effective=None, rule="no-label")
    if method.startswith(("human_browser", "manual")) and not raw:
        return EffectiveCompleteness(label=lab, effective=lab, rule="human-ingest")
    ceiling: tuple[ArtifactCompleteness, str] | None = None
    if raw:
        ceiling = jats_completeness(raw)
        if ceiling is None and raw[:1024].lstrip()[:1] == b"<":
            from wmed.retrieval.challenge import FetchKind, classify_response

            cls = classify_response(requested_url="stored:", final_url=None, status_code=200, body=raw,
                                    content_type="text/html", extended=True)
            if cls.kind is FetchKind.CHALLENGE_BLOCKED:
                ceiling = (ArtifactCompleteness.METADATA_ONLY, "stored-challenge-page:" + ",".join(cls.signals[:4]))
    if ceiling is None and text is not None and lab in (ArtifactCompleteness.PARTIAL_TEXT, ArtifactCompleteness.FULL_TEXT):
        strict, rule = completeness_rule(text, strict=True)
        if strict in (ArtifactCompleteness.LANDING_PAGE, ArtifactCompleteness.METADATA_ONLY, ArtifactCompleteness.ABSTRACT):
            ceiling = (strict, rule)
    if ceiling is None:
        return EffectiveCompleteness(label=lab, effective=lab, rule="label-consistent")
    eff = weaker(lab, ceiling[0])
    return EffectiveCompleteness(label=lab, effective=eff, stale=eff != lab, rule=ceiling[1])


def abstract_truncated(text: str) -> bool:
    """PubMed marks an abstract it cut: '(ABSTRACT TRUNCATED AT 250 WORDS)'."""
    return bool(_TRUNCATED_ABSTRACT.search(text or ""))


def completeness_rule(text: str, *, method: str = "", strict: bool = False) -> tuple[ArtifactCompleteness, str]:
    """``(completeness, rule)`` — which branch decided, so a fallthrough is
    visible in the record (issue #51 §5 ``completeness_rule``)."""
    body = (text or "").strip()
    lowered = body.lower()
    if method.startswith("pubmed"):
        return ArtifactCompleteness.ABSTRACT, "bibliographic-api"
    if not body:
        return ArtifactCompleteness.METADATA_ONLY, "empty"
    if len(body) < ABSTRACT_MIN_CHARS:
        return ArtifactCompleteness.METADATA_ONLY, "under-abstract-min"
    landing_hits = sum(1 for m in _LANDING_MARKERS if m in lowered)
    structure_hits = sum(1 for m in _FULL_TEXT_MARKERS if m in lowered)
    if landing_hits >= 2 and len(body) < FULL_TEXT_MIN_CHARS:
        return ArtifactCompleteness.LANDING_PAGE, "landing-markers"
    if strict:
        repo_hits = sum(1 for m in _REPOSITORY_RECORD_MARKERS if m in lowered)
        if repo_hits >= 3 or (repo_hits >= 2 and (len(body) < FULL_TEXT_MIN_CHARS or structure_hits < 2)):
            return ArtifactCompleteness.LANDING_PAGE, f"repository-record-markers:{repo_hits}"
    if strict and len(body) >= FULL_TEXT_MIN_CHARS and structure_hits >= 2:
        # Strict: length and section words are not enough — a truncated
        # preview has both. The document must also END like an article: a
        # reference list with citation-like entries after its heading.
        refs = reference_entries(body)
        if refs >= REFERENCE_MIN_ENTRIES:
            return ArtifactCompleteness.FULL_TEXT, f"full-text-structure+references:{refs}"
        return ArtifactCompleteness.PARTIAL_TEXT, f"no-reference-list:{refs}"
    if len(body) >= FULL_TEXT_MIN_CHARS and structure_hits >= 2:
        return ArtifactCompleteness.FULL_TEXT, "full-text-structure"
    if not strict:
        if len(body) >= PARTIAL_TEXT_MIN_CHARS:
            return ArtifactCompleteness.PARTIAL_TEXT, "length-fallthrough"
        if any(m in lowered[:400] for m in _ABSTRACT_MARKERS):
            return ArtifactCompleteness.ABSTRACT, "abstract-marker"
        return ArtifactCompleteness.PARTIAL_TEXT, "short-fallthrough"
    # Strict: length alone never makes text. It must read as prose.
    prose = prose_sentences(body)
    if len(body) < FULL_TEXT_MIN_CHARS and structure_hits < 2 and structured_abstract_heads(body) >= 3:
        # A structured abstract (BACKGROUND: ... RESULTS: ...) is an abstract
        # at any length under the full-text floor.
        return ArtifactCompleteness.ABSTRACT, "structured-abstract"
    if len(body) >= PARTIAL_TEXT_MIN_CHARS:
        if prose >= PROSE_MIN_SENTENCES_PARTIAL:
            return ArtifactCompleteness.PARTIAL_TEXT, f"prose:{prose}"
        return ArtifactCompleteness.METADATA_ONLY, f"no-prose:{prose}"
    if any(m in lowered[:400] for m in _ABSTRACT_MARKERS):
        return ArtifactCompleteness.ABSTRACT, "abstract-marker"
    if prose >= PROSE_MIN_SENTENCES_SHORT:
        # Short, but real prose (a research letter, a correspondence). Kept
        # as partial text; the strict cascade does not let it END a search.
        return ArtifactCompleteness.PARTIAL_TEXT, f"short-prose:{prose}"
    return ArtifactCompleteness.METADATA_ONLY, f"short-no-prose:{prose}"


def classify_completeness(text: str, *, method: str = "", strict: bool = False) -> ArtifactCompleteness:
    """What did we actually get? Deterministic and structural.

    Retrieval METHOD is evidence too: an abstract fetched from a bibliographic
    API is an abstract however long it runs, and no amount of boilerplate makes
    a publisher's paywall page into a document.

    ``strict`` (issue #51, default False = unchanged) recognizes repository
    record pages as landing pages and never labels text ``partial_text`` on
    length alone: it must contain prose sentences.
    """
    if strict:
        return completeness_rule(text, method=method, strict=True)[0]
    body = (text or "").strip()
    lowered = body.lower()
    if method.startswith("pubmed"):
        return ArtifactCompleteness.ABSTRACT
    if not body:
        return ArtifactCompleteness.METADATA_ONLY
    if len(body) < ABSTRACT_MIN_CHARS:
        return ArtifactCompleteness.METADATA_ONLY

    landing_hits = sum(1 for m in _LANDING_MARKERS if m in lowered)
    structure_hits = sum(1 for m in _FULL_TEXT_MARKERS if m in lowered)
    # A page that mostly sells access is a landing page whatever its length.
    if landing_hits >= 2 and len(body) < FULL_TEXT_MIN_CHARS:
        return ArtifactCompleteness.LANDING_PAGE
    if len(body) >= FULL_TEXT_MIN_CHARS and structure_hits >= 2:
        return ArtifactCompleteness.FULL_TEXT
    if len(body) >= PARTIAL_TEXT_MIN_CHARS:
        return ArtifactCompleteness.PARTIAL_TEXT
    if any(m in lowered[:400] for m in _ABSTRACT_MARKERS):
        return ArtifactCompleteness.ABSTRACT
    return ArtifactCompleteness.PARTIAL_TEXT


def status_from_http(status_code: int | None, *, error: str = "") -> RetrievalStatus:
    """Map a transport outcome onto what it means for the ARTIFACT.

    Not onto what it means for the work: nothing here may conclude that the
    science is absent.
    """
    text = (error or "").lower()
    if status_code == 200:
        return RetrievalStatus.SUCCESS
    if "challenge" in text or "verify you are" in text or "human verification" in text:
        return RetrievalStatus.CHALLENGE_BLOCKED
    if status_code == 429 or "rate limit" in text or "too many requests" in text:
        return RetrievalStatus.RATE_LIMITED
    if status_code == 401 or "sign in" in text or "login" in text:
        return RetrievalStatus.AUTHENTICATION_REQUIRED
    if status_code == 402:
        return RetrievalStatus.PAYWALLED_OR_SUBSCRIPTION
    if status_code == 403:
        return RetrievalStatus.ACCESS_DENIED
    if status_code == 404:
        return RetrievalStatus.NOT_FOUND
    if "paywall" in text or "subscription" in text:
        return RetrievalStatus.PAYWALLED_OR_SUBSCRIPTION
    if "denied" in text or "forbidden" in text or "robots" in text:
        return RetrievalStatus.ACCESS_DENIED
    if re.search(r"\bhttp 403\b", text):
        return RetrievalStatus.ACCESS_DENIED
    if "timeout" in text or "connection" in text or "network" in text or "dns" in text:
        return RetrievalStatus.NETWORK_FAILURE
    if "no text extractor" in text or "unsupported" in text:
        return RetrievalStatus.UNSUPPORTED_FORMAT
    if "parse" in text or "extractable text" in text or "bot-challenge" in text:
        return RetrievalStatus.PARSE_FAILURE
    if status_code is not None and status_code >= 500:
        return RetrievalStatus.NETWORK_FAILURE
    return RetrievalStatus.PARSE_FAILURE


def status_from_classification(kind) -> RetrievalStatus:
    """``FetchKind`` (what one exchange was) -> ``RetrievalStatus`` (what it
    means for the artifact). Imported lazily to keep this module free of the
    retrieval package."""
    from wmed.retrieval.challenge import FetchKind

    return {
        FetchKind.DOCUMENT: RetrievalStatus.SUCCESS,
        FetchKind.CHALLENGE_BLOCKED: RetrievalStatus.CHALLENGE_BLOCKED,
        FetchKind.AUTHENTICATION_REQUIRED: RetrievalStatus.AUTHENTICATION_REQUIRED,
        FetchKind.PAYWALLED: RetrievalStatus.PAYWALLED_OR_SUBSCRIPTION,
        FetchKind.RATE_LIMITED: RetrievalStatus.RATE_LIMITED,
        FetchKind.TRANSIENT_FETCH_ERROR: RetrievalStatus.NETWORK_FAILURE,
        FetchKind.NOT_FOUND: RetrievalStatus.NOT_FOUND,
        FetchKind.ACCESS_DENIED: RetrievalStatus.ACCESS_DENIED,
        FetchKind.ROBOTS_BLOCKED: RetrievalStatus.ACCESS_DENIED,
        FetchKind.PARSE_FAILED: RetrievalStatus.PARSE_FAILURE,
        FetchKind.NON_DOCUMENT: RetrievalStatus.PARSE_FAILURE,
        FetchKind.TOO_LARGE: RetrievalStatus.SIZE_REFUSED,
        FetchKind.NETWORK_BUDGET_REFUSED: RetrievalStatus.NOT_ATTEMPTED,
    }[kind]


#: Which full-text availability each path status implies, when the path in
#: question was an OFFICIAL full-text route. Ordered by what should win when
#: several routes were tried: a challenge outranks a not-found, because the
#: challenged route is the one a browser session would open.
_AVAILABILITY_FOR_STATUS: dict[RetrievalStatus, FullTextAvailability] = {
    RetrievalStatus.CHALLENGE_BLOCKED: FullTextAvailability.CHALLENGE_BLOCKED,
    RetrievalStatus.BROWSER_SESSION_EXPIRED_OR_RECHALLENGED: FullTextAvailability.CHALLENGE_BLOCKED,
    RetrievalStatus.PAYWALLED_OR_SUBSCRIPTION: FullTextAvailability.PAYWALLED,
    RetrievalStatus.AUTHENTICATION_REQUIRED: FullTextAvailability.AUTHENTICATION_REQUIRED,
    RetrievalStatus.RATE_LIMITED: FullTextAvailability.RATE_LIMITED,
    RetrievalStatus.NETWORK_FAILURE: FullTextAvailability.TRANSIENT_FETCH_ERROR,
    RetrievalStatus.ACCESS_DENIED: FullTextAvailability.UNRESOLVED,
    RetrievalStatus.PARSE_FAILURE: FullTextAvailability.PARSE_FAILED,
    RetrievalStatus.UNSUPPORTED_FORMAT: FullTextAvailability.PARSE_FAILED,
    RetrievalStatus.NOT_FOUND: FullTextAvailability.NOT_FOUND,
    RetrievalStatus.SIZE_REFUSED: FullTextAvailability.SIZE_REFUSED,
}
#: Blocking outcomes first: any of these on an official route means the
#: question of the full text is OPEN, whatever the other routes said.
_BLOCKING_PRIORITY = [
    FullTextAvailability.CHALLENGE_BLOCKED,
    FullTextAvailability.AUTHENTICATION_REQUIRED,
    FullTextAvailability.PAYWALLED,
    FullTextAvailability.RATE_LIMITED,
    FullTextAvailability.TRANSIENT_FETCH_ERROR,
    FullTextAvailability.PARSE_FAILED,
    # A file we can see and measure is the most recoverable blocker on the
    # list, so it sorts last among the blocking ones — but it still blocks:
    # nothing may conclude "no full text" from it.
    FullTextAvailability.SIZE_REFUSED,
]
_RESIDUAL_PRIORITY = [FullTextAvailability.UNRESOLVED, FullTextAvailability.NOT_FOUND]


def full_text_availability(
    stored: ArtifactCompleteness | None,
    official_statuses: list[RetrievalStatus],
    *,
    official_document_seen: bool = False,
) -> FullTextAvailability:
    """Combine what is stored with what the official routes answered.

    ``official_statuses`` are the outcomes of the official full-text routes
    only (publisher HTML/PDF, first-party alternates, browser session) — not
    of bibliographic APIs, which by construction return abstracts and say
    nothing about the full text's existence.
    """
    if stored in (ArtifactCompleteness.FULL_TEXT, ArtifactCompleteness.PARTIAL_TEXT):
        return FullTextAvailability.RETRIEVED
    if not official_statuses:
        return FullTextAvailability.NOT_ATTEMPTED
    found = {
        _AVAILABILITY_FOR_STATUS[s]
        for s in official_statuses
        if s in _AVAILABILITY_FOR_STATUS
    }
    for candidate in _BLOCKING_PRIORITY:
        if candidate in found:
            return candidate
    if official_document_seen and stored is ArtifactCompleteness.ABSTRACT:
        # An official route answered normally and held no more than an
        # abstract, and nothing blocked any other route — the one situation
        # where "abstract only" is a finding rather than a failure.
        return FullTextAvailability.ABSTRACT_ONLY_CONFIRMED
    for candidate in _RESIDUAL_PRIORITY:
        if candidate in found:
            return candidate
    return FullTextAvailability.UNRESOLVED


def full_text_notice(metadata: dict | None) -> str | None:
    """The one-line status a corpus listing shows for a source whose
    authoritative full text is held back by a retrieval path. None when the
    stored representation is full text or nothing is known."""
    art = ((metadata or {}).get("artifact") or {})
    avail = art.get("full_text_availability")
    if not avail or avail in (FullTextAvailability.RETRIEVED.value, FullTextAvailability.NOT_ATTEMPTED.value):
        return None
    key = art.get("browser_publisher_key") or art.get("challenge_publisher_key") or ""
    if avail == FullTextAvailability.CHALLENGE_BLOCKED.value:
        hint = f" — run `wmed browser-login {key}`" if key else ""
        return f"AUTHORITATIVE FULL TEXT REQUIRES BROWSER SESSION ({key or 'publisher'}){hint}"
    if avail == FullTextAvailability.ABSTRACT_ONLY_CONFIRMED.value:
        return "abstract-only representation confirmed at the official route"
    return f"full text {avail.replace('_', ' ')} at the official route (retrieval fact, not a scientific one)"


#: How a retrieval METHOD maps onto who served the bytes. Deliberately only the
#: paths whose host is structurally known — the sanctioned NCBI APIs, and an
#: open-access deposit located through Unpaywall.
METHOD_PROVENANCE: dict[str, ArtifactProvenanceClass] = {
    "pubmed-efetch": ArtifactProvenanceClass.BIBLIOGRAPHIC_DATABASE,
    "pmc-efetch": ArtifactProvenanceClass.TRUSTED_REPOSITORY,
    "unpaywall-oa": ArtifactProvenanceClass.TRUSTED_REPOSITORY,
}


def provenance_class_for(
    method: str, *, declared: str | None = None
) -> ArtifactProvenanceClass:
    """Who served this representation.

    A plain web fetch resolves to OTHER unless something DECLARED the class —
    a manual ingest, or the source registry. Telling an issuing organisation's
    own site apart from a publisher's requires knowing which body issued the
    work, and inferring that from URL shape is exactly the domain heuristic this
    phase must not invent. The next phase, organisation-hosted asset discovery,
    is what will supply that knowledge; until then the model can carry the
    distinction and the classifier stays honest about not knowing it.
    """
    if declared:
        try:
            return ArtifactProvenanceClass(declared)
        except ValueError:
            return ArtifactProvenanceClass.OTHER
    for prefix, cls in METHOD_PROVENANCE.items():
        if method.startswith(prefix):
            return cls
    return ArtifactProvenanceClass.OTHER


# ---------------------------------------------------------------------------
# Freeze
# ---------------------------------------------------------------------------


class UpgradeDecision(BaseModel):
    """What a newly retrieved representation may do to the selected artifact."""

    upgrades: bool
    frozen: bool
    reason: str
    selected_before: str | None = None
    selected_after: str | None = None


def plan_upgrade(
    work: ScientificWork, candidate: ArtifactCandidate, *, frozen: bool
) -> UpgradeDecision:
    """Would this artifact replace the selection, and is it allowed to?

    Before freeze a stronger representation of the SAME work replaces a weaker
    one and the logical source count does not move — one work, one source, more
    provenance. After freeze it does not: the packet a chapter was written and
    verified against is not something a later retrieval may edit. The artifact
    still enters the store for a future revision to use.
    """
    before = work.selected.artifact
    after = select_artifact([*work.artifacts, candidate]).artifact
    changes = (after is not None) and (before is None or after.locator != before.locator)
    if not changes:
        return UpgradeDecision(
            upgrades=False,
            frozen=frozen,
            reason="the selected representation is already at least as strong",
            selected_before=before.locator if before else None,
            selected_after=before.locator if before else None,
        )
    if frozen:
        return UpgradeDecision(
            upgrades=False,
            frozen=True,
            reason=(
                "a stronger representation exists but the evidence packet is frozen; "
                "it is recorded for a future revision and the frozen packet is unchanged"
            ),
            selected_before=before.locator if before else None,
            selected_after=before.locator if before else None,
        )
    return UpgradeDecision(
        upgrades=True,
        frozen=False,
        reason="stronger representation of the same work; one source, more provenance",
        selected_before=before.locator if before else None,
        selected_after=after.locator if after else None,
    )


class WorkProvenance(BaseModel):
    """What a frozen packet should be able to say about one source."""

    work: WorkIdentity
    title: str = ""
    selected_locator: str | None = None
    selected_completeness: ArtifactCompleteness | None = None
    selected_provenance: ArtifactProvenanceClass | None = None
    selected_retrieval: RetrievalStatus | None = None
    selection_reason: str = ""
    alternate_locators: list[str] = Field(default_factory=list)
    limitation: RetrievalLimitation | None = None


def work_provenance(work: ScientificWork) -> WorkProvenance:
    sel = work.selected
    a = sel.artifact
    return WorkProvenance(
        work=work.identity,
        title=work.title,
        selected_locator=a.locator if a else None,
        selected_completeness=a.completeness if a else None,
        selected_provenance=a.provenance if a else None,
        selected_retrieval=a.retrieval if a else None,
        selection_reason=sel.reason,
        alternate_locators=sorted(x.locator for x in work.artifacts if a is None or x is not a),
        limitation=work.limitation,
    )


def source_counts(works: list[ScientificWork]) -> dict[str, int]:
    """One work with three representations is ONE source and THREE artifacts."""
    return {
        "scientific_works": len(works),
        "artifact_representations": sum(len(w.artifacts) for w in works),
        "works_with_full_text": sum(
            1
            for w in works
            if (a := w.selected.artifact) is not None
            and a.completeness is ArtifactCompleteness.FULL_TEXT
        ),
    }
