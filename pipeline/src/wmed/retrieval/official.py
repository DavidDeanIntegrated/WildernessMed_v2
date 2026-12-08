"""Discovering an issuing organization's own copy of a work it published.

INVARIANT
    Failing to retrieve one representation of a KNOWN work must trigger
    alternate-representation discovery before that work is treated as lacking
    usable full text.

    And: official-host discovery creates ArtifactCandidates. It never bypasses
    identity validation, selection, or admission.

Accidental hypothermia is the case this exists for. The ERC 2025 and ELSO 2025
guidelines were both real, both authoritative, and both blocked at the
publisher — 403 at Elsevier, subscription-only at Europe PMC. Nothing in the
pipeline knew to ask the issuing bodies for their own documents, so the run
concluded the authoritative text was unavailable. It was not: both PDFs sat on
the organizations' own domains, and finding them changed what the chapter could
say about defibrillation, adrenaline and ECLS transfer.

The mechanism is deliberately narrow, because the failure mode on the other side
is "search the web harder":

    known work + known issuer + no full text yet
        -> deterministic site-scoped queries
        -> results whose HOST is structurally inside a configured domain
        -> fetched through the normal retrieval machinery
        -> identity confirmed against the TARGET work
        -> ArtifactCandidate, handed to the existing selection layer

An official host raises provenance confidence. It never proves document
identity: an organization hosts many documents, and a different guideline on the
right site is still the wrong work.

No model call anywhere. Every search is a pure function of the work's structured
metadata, so a discovery run is reproducible from its provenance record.
"""

from __future__ import annotations

from enum import Enum
from urllib.parse import urljoin, urlsplit

from pydantic import BaseModel, Field

from wmed.evidence.admission import (
    ArtifactCandidate,
    ArtifactCompleteness,
    ArtifactProvenanceClass,
    RetrievalStatus,
    ScientificWork,
    WorkIdentity,
    WorkIdentityKind,
    work_identity,
)
from wmed.models.organization import IssuingOrganization

# ---------------------------------------------------------------------------
# Whose host is this?
# ---------------------------------------------------------------------------


def registrable_host(url: str) -> str | None:
    """The host a request would actually reach, normalized.

    `urlsplit().hostname` is doing the security work here: it drops any
    `user:pass@` prefix and any `:port`, and lowercases. That is what makes
    `https://elso.org@evil.example/f.pdf` resolve to `evil.example`, which is
    where the browser would go and therefore the only host that matters.
    """
    try:
        host = urlsplit(url.strip()).hostname
    except ValueError:
        return None
    if not host:
        return None
    return host.rstrip(".").lower()


def host_is_official(url: str, org: IssuingOrganization) -> bool:
    """Structural match against the configured domains. Never substring.

    A host qualifies when it EQUALS a configured domain, or — when the
    organization allows subdomains — ends with `.` + that domain, so the match
    lands on a label boundary. `fake-elso.org` and `elso.org.evil.example` both
    fail, and they fail for the same reason: neither IS the domain, and neither
    sits under it.
    """
    host = registrable_host(url)
    if not host:
        return False
    for raw in org.official_domains:
        domain = raw.strip().rstrip(".").lower()
        if not domain:
            continue
        if host == domain:
            return True
        if org.allow_subdomains and host.endswith("." + domain):
            return True
    return False


def organization_for_host(url: str, orgs: dict[str, IssuingOrganization]):
    for org in orgs.values():
        if host_is_official(url, org):
            return org
    return None


# ---------------------------------------------------------------------------
# Who issued this work?
# ---------------------------------------------------------------------------


class IssuerBasis(str, Enum):
    """HOW the issuer was established. All four are deterministic and none of
    them is a model call or a guess from a title."""

    EXPLICIT_SOURCE_REGISTRY = "explicit_source_registry"
    STRUCTURED_ISSUER_METADATA = "structured_issuer_metadata"
    STRUCTURED_CORPORATE_AUTHOR = "structured_corporate_author"
    CONFIGURED_ALIAS_EXACT_MATCH = "configured_alias_exact_match"


ISSUER_CONFIDENCE: dict[IssuerBasis, int] = {
    IssuerBasis.EXPLICIT_SOURCE_REGISTRY: 4,
    IssuerBasis.STRUCTURED_ISSUER_METADATA: 3,
    IssuerBasis.STRUCTURED_CORPORATE_AUTHOR: 2,
    IssuerBasis.CONFIGURED_ALIAS_EXACT_MATCH: 1,
}


class IssuerMatch(BaseModel):
    organization_id: str
    basis: IssuerBasis
    matched_on: str = ""

    @property
    def confidence(self) -> int:
        return ISSUER_CONFIDENCE[self.basis]


def _norm(s: str) -> str:
    return " ".join((s or "").split()).strip().lower()


def _by_name(name: str, orgs: dict[str, IssuingOrganization]) -> IssuingOrganization | None:
    """EXACT match against a canonical name or a configured alias.

    Exact, because "contains ERC" matches a great many strings that are not the
    European Resuscitation Council.
    """
    wanted = _norm(name)
    if not wanted:
        return None
    for org in orgs.values():
        if any(_norm(n) == wanted for n in org.all_names):
            return org
    return None


def match_issuer(
    orgs: dict[str, IssuingOrganization],
    *,
    registry_organization: str | None = None,
    issuer_metadata: str | None = None,
    corporate_author: str | None = None,
) -> IssuerMatch | None:
    """Establish the issuing body from STRUCTURED fields only.

    A title is not a structured field. "ERC guidelines for…" in a title tells
    you what the document is about, not who published it, and a registry that
    trusted titles would send site-scoped queries to the wrong organization.
    Returns None when nothing structured says — and then discovery does not run
    rather than inventing an issuer.
    """
    for value, basis in (
        (registry_organization, IssuerBasis.EXPLICIT_SOURCE_REGISTRY),
        (issuer_metadata, IssuerBasis.STRUCTURED_ISSUER_METADATA),
        (corporate_author, IssuerBasis.STRUCTURED_CORPORATE_AUTHOR),
    ):
        if value and (org := _by_name(value, orgs)):
            return IssuerMatch(organization_id=org.id, basis=basis, matched_on=value)
    return None


# ---------------------------------------------------------------------------
# When to look
# ---------------------------------------------------------------------------


class DiscoverySkip(str, Enum):
    """Why official discovery did not run. Each is a fact about POLICY, and
    none of them says anything about the science."""

    FULL_TEXT_ALREADY_SELECTED = "full_text_already_selected"
    ISSUER_UNKNOWN = "issuer_unknown"
    NO_OFFICIAL_DOMAIN_CONFIGURED = "no_official_domain_configured"


class DiscoveryTrigger(BaseModel):
    run: bool
    skip: DiscoverySkip | None = None
    organization_id: str | None = None
    reason: str = ""


def should_discover(
    work: ScientificWork,
    issuer: IssuerMatch | None,
    orgs: dict[str, IssuingOrganization],
) -> DiscoveryTrigger:
    """Is it worth asking the issuer for its own document?

    Two separate questions, and only the second is answered here: which artifact
    would WIN if we had it is the selection layer's business; whether to spend
    another retrieval attempt discovering it is this one's. A work that already
    has full text is left alone — this is retrieval completion, not mirroring.
    """
    selected = work.selected.artifact
    if selected is not None and selected.completeness is ArtifactCompleteness.FULL_TEXT:
        return DiscoveryTrigger(
            run=False,
            skip=DiscoverySkip.FULL_TEXT_ALREADY_SELECTED,
            reason="a usable full text is already selected for this work",
        )
    if issuer is None:
        return DiscoveryTrigger(
            run=False,
            skip=DiscoverySkip.ISSUER_UNKNOWN,
            reason="no structured field establishes who issued this work",
        )
    org = orgs.get(issuer.organization_id)
    if org is None or not org.official_domains:
        return DiscoveryTrigger(
            run=False,
            skip=DiscoverySkip.NO_OFFICIAL_DOMAIN_CONFIGURED,
            organization_id=issuer.organization_id,
            reason="the issuer is known but no official domain is configured for it",
        )
    return DiscoveryTrigger(
        run=True,
        organization_id=org.id,
        reason=(
            "the strongest representation of this work is weaker than full text and its "
            f"issuer ({org.canonical_name}) has configured official domains"
        ),
    )


# ---------------------------------------------------------------------------
# What to ask
# ---------------------------------------------------------------------------


def official_queries(
    org: IssuingOrganization,
    *,
    doi: str | None = None,
    title: str | None = None,
    year: str | int | None = None,
) -> list[str]:
    """Deterministic, site-scoped, and derived only from structured metadata.

    No medical keywords, no topic terms, no rewriting. The DOI comes first
    because it identifies the work; the title is the fallback and carries the
    year when one is known. Reproducible from the provenance record, which is
    what makes a discovery run auditable rather than anecdotal.
    """
    out: list[str] = []
    for raw in org.official_domains:
        domain = raw.strip().rstrip(".").lower()
        if not domain:
            continue
        if doi:
            out.append(f'site:{domain} "{doi}"')
        if title:
            q = f'site:{domain} "{title.strip()}"'
            if year:
                q += f" {year}"
            out.append(q)
    return out


# ---------------------------------------------------------------------------
# What came back
# ---------------------------------------------------------------------------


class RejectionReason(str, Enum):
    NOT_OFFICIAL_HOST = "not_official_host"
    RETRIEVAL_FAILED = "retrieval_failed"
    DIFFERENT_WORK = "different_work"
    IDENTITY_UNCONFIRMED = "identity_unconfirmed"


class ConsideredResult(BaseModel):
    url: str
    accepted: bool
    rejection: RejectionReason | None = None
    detail: str = ""


def same_work(target: WorkIdentity, found: WorkIdentity) -> bool:
    """Is this the work we were looking for?

    Unchanged rules. An official host raises confidence about PROVENANCE and
    proves nothing about identity, so nothing here is relaxed because the bytes
    came from the right organization. UNIDENTIFIED never matches anything,
    including another UNIDENTIFIED.
    """
    if WorkIdentityKind.UNIDENTIFIED in (target.kind, found.kind):
        return False
    return target.kind is found.kind and target.value == found.value


#: Link text and attributes that suggest a document asset rather than site
#: navigation. Deterministic scoring, not a crawler heuristic.
ASSET_HINTS = ("pdf", "download", "full text", "fulltext", "guideline", "document")


def asset_links(html: str, base_url: str, *, limit: int = 3) -> list[str]:
    """Document-looking links on a page, in deterministic order.

    Bounded on purpose: one landing page, a handful of candidate assets, no
    recursion. This is the difference between "follow the link the page offers"
    and building a crawler.
    """
    import re

    scored: list[tuple[int, int, str]] = []
    for i, m in enumerate(
        re.finditer(r"<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", html, re.IGNORECASE | re.DOTALL)
    ):
        href, text = m.group(1), re.sub(r"<[^>]+>", " ", m.group(2))
        blob = f"{href} {text}".lower()
        score = sum(1 for h in ASSET_HINTS if h in blob)
        if score:
            scored.append((-score, i, urljoin(base_url, href)))
    seen: set[str] = set()
    out: list[str] = []
    for _, _, url in sorted(scored):
        if url not in seen:
            seen.add(url)
            out.append(url)
        if len(out) >= limit:
            break
    return out


class OfficialDiscovery(BaseModel):
    """Everything a later reader needs to know about one discovery attempt."""

    work: WorkIdentity
    organization_id: str | None = None
    ran: bool = False
    skip: DiscoverySkip | None = None
    queries: list[str] = Field(default_factory=list)
    provider: str = ""
    considered: list[ConsideredResult] = Field(default_factory=list)
    artifacts: list[ArtifactCandidate] = Field(default_factory=list)
    reason: str = ""

    @property
    def found_full_text(self) -> bool:
        return any(
            a.completeness is ArtifactCompleteness.FULL_TEXT and a.usable for a in self.artifacts
        )


class RetrievedAsset(BaseModel):
    """What a caller's fetch returned, in the terms this module needs."""

    final_url: str
    status: RetrievalStatus
    completeness: ArtifactCompleteness | None = None
    text: str = ""
    content_sha256: str | None = None
    doi: str | None = None
    pmid: str | None = None
    title: str | None = None
    is_html: bool = False


def discover_official_artifacts(
    work: ScientificWork,
    issuer: IssuerMatch | None,
    orgs: dict[str, IssuingOrganization],
    *,
    search,  # (query: str) -> list[str] of result URLs
    retrieve,  # (url: str) -> RetrievedAsset
    provider: str = "",
    doi: str | None = None,
    title: str | None = None,
    year: str | int | None = None,
    max_results: int = 5,
    follow_links: bool = True,
) -> OfficialDiscovery:
    """Ask an issuing organization for its own copy of a work, carefully.

    `search` and `retrieve` are injected so this is provider-neutral and so
    tests need no network. Returns the candidates it built; it does NOT select,
    admit, or store anything — that is the existing layer's job, and routing
    around it is how an "official" artifact would acquire authority it has not
    earned.
    """
    trigger = should_discover(work, issuer, orgs)
    if not trigger.run:
        return OfficialDiscovery(
            work=work.identity,
            organization_id=trigger.organization_id,
            ran=False,
            skip=trigger.skip,
            reason=trigger.reason,
        )

    org = orgs[trigger.organization_id]
    queries = official_queries(org, doi=doi, title=title, year=year)
    out = OfficialDiscovery(
        work=work.identity,
        organization_id=org.id,
        ran=True,
        queries=queries,
        provider=provider,
        reason=trigger.reason,
    )

    urls: list[str] = []
    for q in queries:
        for url in search(q) or []:
            if url not in urls:
                urls.append(url)
        if len(urls) >= max_results:
            break
    urls = urls[:max_results]

    followed = 0
    while urls:
        url = urls.pop(0)
        if not host_is_official(url, org):
            out.considered.append(
                ConsideredResult(
                    url=url,
                    accepted=False,
                    rejection=RejectionReason.NOT_OFFICIAL_HOST,
                    detail=f"host {registrable_host(url)!r} is not inside a configured domain",
                )
            )
            continue

        asset = retrieve(url)
        if asset.status is not RetrievalStatus.SUCCESS:
            out.considered.append(
                ConsideredResult(
                    url=url,
                    accepted=False,
                    rejection=RejectionReason.RETRIEVAL_FAILED,
                    detail=asset.status.value,
                )
            )
            continue

        # PROVENANCE follows the FINAL host. A click that starts at the issuer
        # and lands at a publisher retrieved a publisher's artifact, and
        # labelling it otherwise would launder the provenance.
        final_org = organization_for_host(asset.final_url, orgs)
        if final_org is not None and final_org.id == org.id:
            provenance = ArtifactProvenanceClass.ISSUER_ORGANIZATION
        else:
            # The bytes came from somewhere else. Which publisher is not
            # knowable here and does not matter; what matters is that this is
            # NOT the issuer's own copy, and recording it as one would launder
            # the provenance of a redirect.
            provenance = ArtifactProvenanceClass.PUBLISHER

        found = work_identity(
            doi=asset.doi, pmid=asset.pmid, title=asset.title, locator=asset.final_url
        )
        if not same_work(work.identity, found):
            # A landing page for the right work often carries no identifier of
            # its own; the linked asset may. Follow at most one, once.
            if (
                follow_links
                and asset.is_html
                and followed == 0
                and asset.completeness is not ArtifactCompleteness.FULL_TEXT
            ):
                followed = 1
                links = [u for u in asset_links(asset.text, asset.final_url) if host_is_official(u, org)]
                urls = links + urls
                out.considered.append(
                    ConsideredResult(
                        url=url,
                        accepted=False,
                        rejection=RejectionReason.IDENTITY_UNCONFIRMED,
                        detail=(
                            f"page carries no matching identifier; following {len(links)} "
                            "linked asset(s) once"
                        ),
                    )
                )
                continue
            out.considered.append(
                ConsideredResult(
                    url=url,
                    accepted=False,
                    rejection=(
                        RejectionReason.DIFFERENT_WORK
                        if found.kind is not WorkIdentityKind.UNIDENTIFIED
                        else RejectionReason.IDENTITY_UNCONFIRMED
                    ),
                    detail=f"identity {found.key} does not match target {work.identity.key}",
                )
            )
            continue

        out.considered.append(ConsideredResult(url=url, accepted=True, detail=asset.final_url))
        out.artifacts.append(
            ArtifactCandidate(
                locator=asset.final_url,
                identity=work.identity,
                retrieval=RetrievalStatus.SUCCESS,
                completeness=asset.completeness,
                provenance=provenance,
                content_sha256=asset.content_sha256,
                parsed=asset.completeness is not None,
                discovered_by={"provider": provider, "queries": queries, "via": url},
                note="official-asset discovery",
            )
        )
    return out
