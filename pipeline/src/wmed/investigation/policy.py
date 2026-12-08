"""Investigation policy registry (config/investigation.yaml).

Routing by evidence need, broadening vocabulary and the adaptation table. The
registry is data so a new kind of question is a reviewed config entry, not a
code path for one topic.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Literal

import yaml

from pydantic import BaseModel, Field, field_validator

from wmed.investigation.models import Budget, EvidenceNeed, Strategy

#: Normalized document types used as selection aids (issue #95), most
#: specific first; NOT an evidence hierarchy and not a risk-of-bias rating.
#: `wmed.investigation.search.document_type` maps documented publication
#: types onto them; "unknown" means no usable metadata, never low quality.
DOCUMENT_TYPES = ("guideline", "systematic_review", "randomized_trial", "observational", "case_report",
                  "technical_report", "review", "unknown")


class NeedRoute(BaseModel):
    issuer_domains: list[str] = Field(default_factory=list)
    source_types: list[str] = Field(default_factory=list)
    query_terms: list[str] = Field(default_factory=list)
    pubmed_filter: str = ""
    #: Document types this kind of question favors AMONG candidates whose
    #: relevance + authority score is already equal (issue #95). Empty = no
    #: preference (the conservative fallback).
    preferred_document_types: list[str] = Field(default_factory=list)

    @field_validator("preferred_document_types")
    @classmethod
    def _known_types(cls, v: list[str]) -> list[str]:
        bad = [t for t in v if t not in DOCUMENT_TYPES or t == "unknown"]
        if bad:
            raise ValueError(f"unknown preferred_document_types {bad}; allowed {list(DOCUMENT_TYPES[:-1])}")
        return v


class IssuerSeries(BaseModel):
    """A publication series an institution itself issues: an explicit,
    reviewed mapping, so a DOI-bearing institutional report keeps issuer
    attribution without inferring it from hosting, affiliation or title."""

    issuer: str  # the issuer's domain, as written in NeedRoute.issuer_domains
    name: str
    doi_prefixes: list[str] = Field(default_factory=list)  # lower case, e.g. "10.15585/mmwr."
    journals: list[str] = Field(default_factory=list)  # PubMed journal abbreviations, exact (case-insensitive)

    @field_validator("doi_prefixes")
    @classmethod
    def _narrow_prefixes(cls, v: list[str]) -> list[str]:
        # A registrant AND a series stem ending in a separator: a bare
        # registrant ("10.1002/") would claim a whole publisher.
        bad = [p for p in v if not re.fullmatch(r"10\.\d{4,9}/[a-z0-9][a-z0-9._-]*[./]", p)]
        if bad:
            raise ValueError(f"doi_prefixes {bad} must be lower case '10.NNNN/<series stem>' ending in '.' or '/'")
        return v


class SearchSettings(BaseModel):
    """Which query planner and ranker the investigation uses (versioned in
    every trace). One of each is active; the other stays for rollback and
    for replaying older traces. See wmed.investigation.search."""

    #: v1+v2 = both plans' queries; each plan's web queries go as their own request
    #: (the configuration evaluated in experiments/search-eval-2026-10-02).
    query_version: Literal["v1", "v2", "v1+v2"] = "v1"
    #: v1 = main 2026-10-01 (title + snippet); v2 = relevance bands, authority
    #: within a band, complementary slots (wmed.investigation.search).
    ranking_version: Literal["v1", "v2"] = "v1"


class PassageSelection(BaseModel):
    """Which passages fill the limited assessment slots (wmed.investigation.pool). v1 = the selection as
    before (diagnosis / search); pool-v1 = that selection first, then further strict and partial local
    matches, coverage and required-source passages pinned, the rest filled in pool order or, when the
    passage_objective model-advisory role is ACTIVE (config/jev.yaml), in its priority order. Lower-ranked
    candidates are deferred, never deleted: the bounded follow-up still reaches them."""

    #: NOT VALIDATED (experiments/jev-production-2026-10-02/RESULTS.md): pool-v1 failed its fresh evaluation and is
    #: kept only for replay; pool-v1.1 was safe but underpowered (14 wilderness tasks). Production stays v1.
    version: Literal["v1", "pool-v1", "pool-v1.1"] = "v1"
    strict_limit: int = Field(12, ge=1, le=60)
    partial_limit: int = Field(16, ge=0, le=60)


class PassageHygiene(BaseModel):
    """Deterministic repair of the assessment input (wmed.investigation.hygiene): exclude reference-list and
    boilerplate windows (never protected ones) and extend very short windows within their section. Changes
    what is assessed, so it is part of step identity when enabled."""

    enabled: bool = False
    min_words: int = Field(40, ge=10, le=200)


class CandidateCapture(BaseModel):
    """Observational candidate-pool snapshots (wmed.investigation.capture). Never changes what is assessed."""

    enabled: bool = False


class BookReferenceConfig(BaseModel):
    """Private whole-book renditions (wmed.evidence.book_reference) the
    controller may consult for LEADS when nothing local answers a question.
    Empty (the default) = off. A lead is $0, offline and never evidence."""

    run_dirs: list[str] = Field(default_factory=list)


class InvestigationPolicy(BaseModel):
    version: int = 1
    budget: Budget = Field(default_factory=Budget)
    needs: dict[EvidenceNeed, NeedRoute] = Field(default_factory=dict)
    setting_qualifiers: list[str] = Field(default_factory=list)
    synonyms: dict[str, list[str]] = Field(default_factory=dict)
    adaptation: dict[str, list[Strategy]] = Field(default_factory=dict)
    book_reference: BookReferenceConfig = Field(default_factory=BookReferenceConfig)
    issuer_series: list[IssuerSeries] = Field(default_factory=list)
    search: SearchSettings = Field(default_factory=SearchSettings)
    passage_selection: PassageSelection = Field(default_factory=PassageSelection)
    candidate_capture: CandidateCapture = Field(default_factory=CandidateCapture)
    passage_hygiene: PassageHygiene = Field(default_factory=PassageHygiene)

    def route(self, need: EvidenceNeed) -> NeedRoute:
        return self.needs.get(need) or NeedRoute()

    def next_strategies(self, failure: str | None) -> list[Strategy]:
        return list(self.adaptation.get(failure or "", []))

    def expand_terms(self, terms: list[str]) -> list[str]:
        """Terms plus every configured synonym of any of them (order kept)."""
        out: list[str] = []
        low = {t.lower() for t in terms}
        for t in terms:
            if t not in out:
                out.append(t)
        for key, alts in self.synonyms.items():
            group = {key.lower(), *(a.lower() for a in alts)}
            if low & group:
                for a in [key, *alts]:
                    if a not in out:
                        out.append(a)
        return out

    @property
    def digest(self) -> str:
        # book_reference is left out: a lead is never a step, so it must not
        # change step identity (or the digest of an unchanged configuration).
        # passage_selection at its default (v1) is left out too, so an unchanged configuration keeps its
        # digest (and resumable step keys); any other selection is part of step identity.
        # candidate_capture is observation only: it never changes a step, so it is never part of step identity.
        exclude = ({"book_reference", "candidate_capture"}
                   | ({"passage_selection"} if self.passage_selection == PassageSelection() else set())
                   | ({"passage_hygiene"} if self.passage_hygiene == PassageHygiene() else set()))
        return hashlib.sha256(json.dumps(self.model_dump(mode="json", exclude=exclude),
                                         sort_keys=True).encode()).hexdigest()


def load_policy(config_dir: Path) -> InvestigationPolicy:
    path = Path(config_dir) / "investigation.yaml"
    if not path.is_file():
        return InvestigationPolicy()
    return InvestigationPolicy.model_validate(yaml.safe_load(path.read_text()) or {})
