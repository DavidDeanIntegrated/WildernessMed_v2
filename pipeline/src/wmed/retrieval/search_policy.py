"""Deterministic Perplexity search options from the retrieval objective.

PRINCIPLE
    A search filter's main failure mode is silently lost recall, so filters
    are the exception: ordinary clinical-evidence and mechanism searches get
    NONE (no domain, date, country or language restriction). A filter is
    applied only when structured information — never a model call, never a
    weak text clue — says the objective needs it:

    ============================  ===============================================
    intent                        options
    ============================  ===============================================
    broad_evidence                none
    mechanism                     none (foundational physiology may be old)
    guideline_currency            updated-after / published-after window;
                                  relaxable (it finds UPDATES, it does not
                                  declare older guidance invalid)
    official_issuer               the issuer's registered official domains
                                  (curriculum/organizations.yaml); relaxable
                                  unless the objective requires that domain
    government_operational        ".gov" (+ country=US only when the objective
                                  is explicitly US); strict for a regulation
    ============================  ===============================================

    Language filters are never derived: international wilderness and
    air-medical guidance is not English-only, and the retrieval layer handles
    what it fetches. Denylists come only from explicit configuration.

Every spec records ``policy`` (intent, rules applied, issuer, reason) so a run
record shows why each request was shaped the way it was.
"""

from __future__ import annotations

import re
from datetime import UTC, date, datetime
from enum import Enum

from pydantic import BaseModel, Field

from wmed.providers.perplexity import PerplexitySearchSpec


class SearchIntent(str, Enum):
    BROAD_EVIDENCE = "broad_evidence"
    MECHANISM = "mechanism"
    GUIDELINE_CURRENCY = "guideline_currency"
    OFFICIAL_ISSUER = "official_issuer"
    GOVERNMENT_OPERATIONAL = "government_operational"


class SearchDefaults(BaseModel):
    """Production defaults every spec starts from (config/retrieval.yaml)."""

    max_results: int = 10
    search_context_size: str | None = "medium"
    #: Explicit denylist, applied only to specs without an allowlist.
    deny_domains: list[str] = Field(default_factory=list)
    #: How far back a currency search looks for an update when no dated
    #: edition is known.
    currency_window_months: int = 24


#: Document kinds an official issuer publishes (matched against
#: `desired_source_types` / objective wording). A domain filter is only ever
#: considered for these.
_OFFICIAL_DOCUMENT = re.compile(
    r"guideline|consensus|position statement|recommendation|practice standard|standard of care"
    r"|official|protocol|advisory circular|regulation|policy statement",
    re.IGNORECASE,
)
_CURRENCY = re.compile(r"\b(current|latest|newest|updated?|update[sd]?|supersed\w*|replac\w*|revis\w*)\b", re.IGNORECASE)
#: Explicit government material. Deliberately NOT a bare "regulat…": a
#: "regulatory-approved prescribing information" source type is a drug label
#: (its own retrieval route), not a request to restrict the web to .gov.
_GOVERNMENT = re.compile(
    r"\b(government(al)?|federal|agency|advisory circular|CFR|statute|public health authority)\b",
    re.IGNORECASE,
)
_US_EXPLICIT = re.compile(r"\b(US|U\.S\.|USA|United States|federal|American)\b")
_REGULATION = re.compile(r"\b(regulat\w*|CFR|statute|rule ?making|advisory circular)\b", re.IGNORECASE)
_YEAR = re.compile(r"\b(19[89]\d|20\d\d)\b")
#: A query that is itself a guideline/currency search; only these get a
#: currency window — the objective's other queries stay broad.
_GUIDELINE_QUERY = re.compile(
    r"guideline|consensus|position statement|recommendation|update|latest|current|supersed|practice standard",
    re.IGNORECASE,
)


def _months_before(d: date, months: int) -> date:
    y, m = divmod(d.year * 12 + (d.month - 1) - months, 12)
    return date(y, m + 1, min(d.day, 28))


def _spec(query: str, defaults: SearchDefaults, intent: SearchIntent, rules: list[str], **kw) -> PerplexitySearchSpec:
    domains = kw.pop("domain_filter", None) or []
    if not domains and defaults.deny_domains:
        domains = [d if d.startswith("-") else f"-{d}" for d in defaults.deny_domains]
        rules = [*rules, "configured denylist"]
    return PerplexitySearchSpec(
        query=query,
        max_results=defaults.max_results,
        search_context_size=defaults.search_context_size,
        domain_filter=domains,
        intent=intent.value,
        policy={"intent": intent.value, "rules": rules or ["no filters: broad recall"], **kw.pop("policy", {})},
        **kw,
    )


# ---------------------------------------------------------------------------
# Organization registry
# ---------------------------------------------------------------------------


def resolve_issuer(name: str | None, organizations: dict) -> object | None:
    """The registered organization whose canonical name or an alias EQUALS
    ``name`` (case-insensitive). Equality, not containment: a registry entry
    is knowledge; "wms" inside a URL or a longer name is a clue."""
    if not name:
        return None
    wanted = " ".join(name.split()).lower()
    for org in organizations.values():
        if any(" ".join(n.split()).lower() == wanted for n in org.all_names):
            return org
    return None


def issuers_named_in(text: str, organizations: dict) -> list:
    """Registered organizations whose canonical name, or an all-capitals
    alias of 3+ letters as a whole word, appears in ``text``. Case-sensitive
    for acronyms: "aha" in prose is not the American Heart Association."""
    found = []
    for org in organizations.values():
        names = [org.canonical_name] + [a for a in org.aliases if a != org.canonical_name]
        for n in names:
            if n.isupper() and len(n) >= 3:
                hit = re.search(rf"(?<![A-Za-z]){re.escape(n)}(?![A-Za-z])", text)
            else:
                hit = re.search(rf"\b{re.escape(n)}\b", text, re.IGNORECASE) if len(n) > 8 else None
            if hit:
                found.append(org)
                break
    return found


# ---------------------------------------------------------------------------
# Initial discovery
# ---------------------------------------------------------------------------


def discovery_search_specs(topic, cur, plan, defaults: SearchDefaults, today: datetime | None = None
                           ) -> list[PerplexitySearchSpec]:
    """Specs for a discovery plan: every planned web query stays BROAD, and
    each expected source whose issuer is registered adds ONE official-domain
    query. Additive: no planned query loses recall to a filter."""
    specs = [
        _spec(q, defaults, SearchIntent.BROAD_EVIDENCE, [], policy={"origin": "discovery_plan"})
        for q in plan.web_queries
    ]
    primary = (topic.search_terms or [topic.title])[0]
    # One official-domain query per registered issuer, dated by the NEWEST
    # known edition among this topic's expected sources from that issuer.
    by_issuer: dict[str, tuple[object, list[str], list[int]]] = {}
    for sid in getattr(topic, "expected_sources", []) or []:
        source = cur.sources.get(sid)
        org = resolve_issuer(getattr(source, "organization", None), cur.organizations) if source else None
        if org is None or not org.official_domains:
            continue
        _, sids, years = by_issuer.setdefault(org.id, (org, [], []))
        sids.append(sid)
        if getattr(source, "year", None):
            years.append(source.year)
    for org, sids, years in by_issuer.values():
        rules = [f"official domains of registered issuer {org.id}"]
        kw: dict = {}
        if years:
            kw["published_after"] = date(max(years), 1, 1)
            rules.append(f"published on/after {max(years)} (newest known edition year): finds it and anything newer")
        specs.append(
            _spec(
                f"{org.canonical_name} {primary} guideline",
                defaults, SearchIntent.OFFICIAL_ISSUER, rules,
                domain_filter=list(org.official_domains),
                policy={"origin": "expected_source", "issuer": org.id, "source_ids": sids, "relaxable": True},
                **kw,
            )
        )
    return specs


# ---------------------------------------------------------------------------
# Targeted evidence-gap search
# ---------------------------------------------------------------------------


def gap_intent(gap, objective, scope_value: str) -> tuple[SearchIntent, list[str]]:
    """The objective's intent from the gap's STRUCTURED fields."""
    from wmed.models.gaps import GapType

    desired = " ".join(getattr(objective, "desired_source_types", []) or []) + " " + " ".join(
        getattr(gap, "desired_source_types", []) or [])
    text = f"{getattr(objective, 'objective', '')} {desired}"
    if gap.type is GapType.MECHANISM_GAP or scope_value == "broad_science":
        return SearchIntent.MECHANISM, [f"gap type {gap.type.value} / scope {scope_value}: no filters"]
    if gap.type in (GapType.SCIENTIFIC_UNCERTAINTY, GapType.CONFLICTING_EVIDENCE):
        return SearchIntent.BROAD_EVIDENCE, [f"{gap.type.value}: the literature as a whole, no filters"]
    if _GOVERNMENT.search(desired) or (_GOVERNMENT.search(text) and _OFFICIAL_DOCUMENT.search(desired)):
        return SearchIntent.GOVERNMENT_OPERATIONAL, ["desired sources name government/regulatory material"]
    # Currency must be what the OBJECTIVE asks ("has it been superseded?"), not
    # an adjective on one of several desired source types: an objective that
    # wants trials, cohorts AND "a current consensus statement" is an evidence
    # search, and dating it would drop the trials (cross-topic audit fix).
    if _OFFICIAL_DOCUMENT.search(desired) and _CURRENCY.search(getattr(objective, "objective", "")):
        return SearchIntent.GUIDELINE_CURRENCY, ["guideline-type source wanted and the objective asks what is current"]
    return SearchIntent.BROAD_EVIDENCE, ["clinical evidence: no filters"]


def gap_search_specs(gap, objective, queries: list[str], organizations: dict, scope_value: str,
                     defaults: SearchDefaults, today: datetime | None = None) -> list[PerplexitySearchSpec]:
    today_d = (today or datetime.now(UTC)).date()
    intent, why = gap_intent(gap, objective, scope_value)
    desired = " ".join(getattr(objective, "desired_source_types", []) or []) + " " + " ".join(
        getattr(gap, "desired_source_types", []) or [])
    objective_text = f"{getattr(objective, 'objective', '')} {desired}"
    issuers = issuers_named_in(objective_text, organizations) if _OFFICIAL_DOCUMENT.search(desired) else []
    base_policy = {"origin": "gap_search", "gap_id": gap.id, "gap_type": gap.type.value}
    specs: list[PerplexitySearchSpec] = []
    for q in queries:
        if intent in (SearchIntent.MECHANISM, SearchIntent.BROAD_EVIDENCE) and not issuers:
            specs.append(_spec(q, defaults, intent, why, policy=base_policy))
            continue
        if intent is SearchIntent.GOVERNMENT_OPERATIONAL:
            strict = bool(_REGULATION.search(objective_text))
            kw = {"country": "US"} if _US_EXPLICIT.search(objective_text) else {}
            rules = [*why, 'domain ".gov"'] + (["country US: objective is explicitly US"] if kw else [])
            if strict:
                rules.append("strict: a regulation must come from the government source; never relaxed")
            specs.append(_spec(q, defaults, intent, rules, domain_filter=[".gov"], strict_domain=strict,
                               policy={**base_policy, "relaxable": not strict}, **kw))
            continue
        named = [o for o in issuers if o.official_domains and any(
            re.search(rf"(?<![A-Za-z]){re.escape(n)}(?![A-Za-z])", q, re.IGNORECASE)
            for n in o.all_names if len(n) >= 3)]
        if named:
            domains = sorted({d for o in named for d in o.official_domains})[:20]
            rules = [*why, "official domains of registered issuer(s) named in the objective and this query: "
                     + ", ".join(o.id for o in named)]
            kw = {}
            if intent is SearchIntent.GUIDELINE_CURRENCY:
                kw, crules = _currency_window(objective_text, today_d, defaults)
                rules += crules
            specs.append(_spec(q, defaults, SearchIntent.OFFICIAL_ISSUER, rules, domain_filter=domains,
                               policy={**base_policy, "issuers": [o.id for o in named], "relaxable": True}, **kw))
            continue
        if intent is SearchIntent.GUIDELINE_CURRENCY and _GUIDELINE_QUERY.search(q):
            kw, crules = _currency_window(objective_text, today_d, defaults)
            specs.append(_spec(q, defaults, intent, [*why, *crules], policy={**base_policy, "relaxable": True}, **kw))
            continue
        specs.append(_spec(q, defaults, SearchIntent.BROAD_EVIDENCE, ["clinical evidence: no filters"],
                           policy=base_policy))
    return specs


def _currency_window(text: str, today: date, defaults: SearchDefaults) -> tuple[dict, list[str]]:
    """A known edition year means "published after it"; otherwise "updated in
    the last N months". Both are relaxed once if they find nothing."""
    years = [int(y) for y in _YEAR.findall(text) if 1980 <= int(y) <= today.year]
    if years:
        y = max(years)
        return {"published_after": date(y, 1, 1)}, [f"published on/after {y}, the newest edition year the objective names"]
    after = _months_before(today, defaults.currency_window_months)
    return {"updated_after": after}, [f"last updated within {defaults.currency_window_months} months"]
