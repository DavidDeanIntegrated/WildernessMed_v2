"""Typed loaders for the YAML configuration files under config/."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from wmed.costing import BudgetConfig, PricingConfig
from wmed.ioutil import read_yaml
from wmed.model_catalog import ModelCatalog
from wmed.retrieval.corpus import CorpusConfig
from wmed.retrieval.metadata import EnrichmentLimits
from wmed.retrieval.relevance_assessor import AssessorConfig


class SystemConfig(BaseModel):
    timezone: str = "America/Phoenix"
    cadence: str = "weekly"
    site_name: str = "Wilderness Medicine OS"
    env_file: str | None = None


class FetcherConfig(BaseModel):
    max_bytes: int = 10 * 1024 * 1024


class PerplexityRescueConfig(BaseModel):
    """Perplexity Agent API SOURCE RESCUE (docs/perplexity-search.md).

    Second tier: runs only for a retrieval deficiency that normal discovery
    left open, returns candidate locators parsed from the agent's structured
    search results (never its prose), and is disabled by default because the
    Agent API documents no cap on web-search invocations inside a step, so no
    worst-case cost can be computed before the request is sent. There is no
    "interactions per objective" knob: one interaction per objective is
    structural, and a setting that could not change it would mislead.
    """

    enabled: bool = False
    #: Agent API model (provider/model). Must have token pricing reported by
    #: the API's usage.cost; see the rescue module for accounting. No default:
    #: the Agent API's model list is Perplexity's, not the catalog's, so the
    #: model is chosen explicitly when rescue is enabled.
    model: str | None = None
    max_steps: int = Field(default=1, ge=1, le=3)
    max_output_tokens: int = Field(default=1024, ge=256, le=4000)
    #: Results per web_search call inside the agent (API range 1-50).
    max_results_per_search: int = Field(default=8, ge=1, le=20)
    max_candidates: int = Field(default=8, ge=1, le=20)

    @model_validator(mode="after")
    def _enabled_needs_model(self):
        if self.enabled and not (self.model or "").strip():
            raise ValueError("retrieval.perplexity.rescue: enabled but no model; name an Agent API model")
        return self


class PerplexityConfig(BaseModel):
    """Perplexity Search API (source discovery). Every limit below is the
    API's own documented limit (verified 2026-09-15); an invalid config fails
    at load time instead of on the first paid request."""

    enabled: bool = True
    #: Results wanted per query (API: 1-20 per request).
    max_results: int = Field(default=10, ge=1, le=20)
    #: low / medium / high. WMOS ranks candidates on title+snippet and fetches
    #: the full artifact later; see docs/perplexity-search.md for the smoke-test
    #: comparison behind the default.
    search_context_size: str = "medium"
    #: Queries sharing one request when their options are identical (API max 5).
    batch_size: int = Field(default=5, ge=1, le=5)
    #: One relaxation of a filtered request that returned nothing.
    filter_relaxation: bool = True
    #: Explicit denylist for specs without an allowlist. Empty by default: WMOS
    #: ranks and admits sources downstream, so no permanent web blacklist.
    deny_domains: list[str] = Field(default_factory=list, max_length=20)
    currency_window_months: int = Field(default=24, ge=1, le=120)
    rescue: PerplexityRescueConfig = Field(default_factory=PerplexityRescueConfig)

    @model_validator(mode="after")
    def _valid(self) -> PerplexityConfig:
        if self.search_context_size not in ("low", "medium", "high"):
            raise ValueError(
                f"retrieval.perplexity.search_context_size must be low/medium/high, got {self.search_context_size!r}"
            )
        from wmed.providers.perplexity import PerplexitySearchSpec

        if self.deny_domains:
            # Validates every entry with the request model's own rules.
            PerplexitySearchSpec(query="x", domain_filter=[d if d.startswith("-") else f"-{d}" for d in self.deny_domains])
        return self

    def search_defaults(self):
        from wmed.retrieval.search_policy import SearchDefaults

        return SearchDefaults(
            max_results=self.max_results,
            search_context_size=self.search_context_size,
            deny_domains=list(self.deny_domains),
            currency_window_months=self.currency_window_months,
        )


class OpenAISearchFallbackConfig(BaseModel):
    enabled: bool = False


class GeminiSearchConfig(BaseModel):
    """Google web search via Gemini, as a BOUNDED fallback to Perplexity (§12.3).

    Off by default and deliberately: per executed Google query this costs
    roughly 3-14 times what Perplexity Search does ($5 per 1000 requests,
    1-5 queries per request), so it is
    worth spending only when primary discovery has actually come up short.
    """

    enabled: bool = False
    model: str = "gemini-3.5-flash-lite"
    #: Maximum accepted Google queries in one completed interaction. NOT a
    #: pre-spend cap: the API decides how many queries an interaction runs
    #: (one live interaction ran six against a setting of five), and nothing
    #: on this side can stop the sixth after the POST is sent. Excess is
    #: detected after the response, recorded as ``search_budget_exceeded``,
    #: and prevents further escalation; the URLs already paid for are kept.
    #: The HARD bound is structural and has no knob: one interaction per
    #: objective — ``discover()`` issues exactly one POST and the composite
    #: never re-escalates — and a setting that could not change that would
    #: only mislead whoever set it.
    max_search_queries: int = 5
    max_urls: int = 8


class ResearchStageConfig(BaseModel):
    max_chars_per_source: int = 20_000
    max_total_chars: int = 300_000
    max_output_tokens: int = 16_000
    writer_max_output_tokens: int = 30_000
    verifier_max_output_tokens: int = 12_000
    #: EXPERIMENTAL (verifier-stability review 2026-09-15; its v2 calibration
    #: FAILED Stage A on support-quote enforcement). True: legacy `wmed
    #: verify` sends the exhaustive verification-unit checklist for a topic
    #: with a contract, requires a disposition per unit and enforces verbatim
    #: support quotes lexically (wmed.verification.units / support). False
    #: (default, as on main): the free-form request main sends — same input
    #: text and schema; see
    #: docs/verifier-redesign-2026-09-15/follow-up/compatibility-with-main.md
    #: for the exact remaining prompt delta. Selecting True also needs a raised
    #: `verifier_max_output_tokens` (the v2 cycle used 40000).
    verifier_matrix: bool = False
    #: Verifier contract/evidence redesign (2026-09-15). Which verifier ENGINE
    #: `wmed verify` runs. "legacy" (default) = exactly the path above,
    #: governed by `verifier_matrix`. "criteria" = authored criteria,
    #: passage-addressed evidence and code-derived conclusions
    #: (wmed.verification.criteria_engine); it refuses a topic whose contract
    #: has no eligible authored criteria and never falls back to "legacy".
    #: `wmed verify --engine` overrides this per call.
    verifier_engine: Literal["legacy", "criteria"] = "legacy"
    #: Criteria engine capacity preflight: an estimated input (characters /
    #: 3.5, deliberately conservative) above this is refused BEFORE any
    #: provider call, never truncated to fit.
    criteria_max_input_tokens: int = 400_000
    #: Output cap for the criteria engine (`wmed verify --engine criteria` and
    #: its evaluation commands). Separate from `verifier_max_output_tokens` so
    #: the default legacy request keeps main's cap (12000) while a criteria
    #: answer (one result per criterion with passage ids) has headroom.
    criteria_max_output_tokens: int = 40_000
    # Research-depth upgrade Phase B. The analyzer reads the packet, not the
    # corpus, so it needs far less headroom than the researcher.
    gap_analyzer_max_output_tokens: int = 8_000
    gap_max_gaps: int = 12
    #: Phase 4. Which corpus the packet-consuming stages (draft / verify /
    #: revise) read: "legacy" = all topic-tagged sources under the caps;
    #: "relevance" = wmed.evidence.corpus_policy (tier-1 authorities full,
    #: packet-cited passages guaranteed, uncited sources last). Default stays
    #: legacy until David switches it.
    corpus_policy: str = "legacy"
    tier1_cap: int = 250_000
    #: Phase 4 deterministic packet rules (wmed.evidence.packet_rules) applied
    #: after schema validation in the researcher retry loop.
    hard_packet_rules: bool = True
    #: Phase 8 (2026-09-07). What the writer does when its first draft fails
    #: ONLY the clinical-summary contract while the markdown passed:
    #: "off" = the existing full writer retry (production default);
    #: "deterministic" = try code-only rebinding first, then the full retry;
    #: "model" = deterministic first, then ONE small summary-repair call on the
    #: writer model with the frozen draft, then the full retry if that fails.
    writer_summary_repair: str = "off"
    summary_repair_max_output_tokens: int = 12_000
    #: Phase 8. "off" = requests unchanged; "explicit" = the writer sends a
    #: stable prompt_cache_key, prompt_cache_options{mode: explicit} and an
    #: explicit breakpoint at the end of its stable evidence context so a
    #: validation retry can read the prefix back. Off until benchmarked.
    writer_prompt_cache: str = "off"
    #: The same control for the RESEARCH stage (backlog item 20). The
    #: researcher already orders its input cache-friendly — corpus first, the
    #: validation feedback appended last — so an explicit breakpoint at the
    #: end of the corpus lets a retry read the whole first request back. Off
    #: by default: a cache WRITE is billed at a premium, so whether it pays
    #: back depends on how often the retry fires, and that is a measurement,
    #: not an assumption. Per-attempt cache reads and writes are recorded
    #: either way.
    researcher_prompt_cache: str = "off"
    #: Claim-level recovery of a rejected research packet (2026-09-17, §5).
    #: True: a packet the validation retry refused is rechecked claim by
    #: claim under the current extraction, optional failing claims are
    #: omitted with the reason recorded, and required failing claims go to
    #: the shared investigation controller under `recovery_max_cost_usd`
    #: before the stage gives up. False: the pre-2026-09-17 refusal.
    recover_rejected_packets: bool = True
    recovery_investigate: bool = True
    recovery_max_cost_usd: float = 1.5
    #: Stage limit for the investigation `run-next` opens on a topic WITHOUT
    #: an approved contract, over the provisional plan's uncovered required
    #: teaching questions (§7). Advisory scope earns a small bounded budget,
    #: not the contract-readiness stage limit.
    plan_readiness_max_cost_usd: float = 3.0


class EvidenceClosureConfig(BaseModel):
    """§11/§25 caps for the gap-search and closure loop.

    Defaults here are deliberately the conservative end of the spec's ranges:
    a missing config file must not mean "unbounded".
    """

    enabled: bool = True
    max_rounds: int = 3
    max_gaps_per_round: int = 5
    automatic_search_for: list[str] = Field(default_factory=lambda: ["critical", "high"])
    moderate_if_budget_allows: bool = True
    max_queries_per_gap: int = 6
    max_candidates_per_gap: int = 8
    max_new_sources: int = 20
    max_search_requests: int = 10
    max_sol_calls: int = 3
    max_cost_usd: float = 1.50
    stop_if: dict[str, bool] = Field(default_factory=dict)


class CoverageGovernanceConfig(BaseModel):
    """Stage 2: policy for adjudicating a verifier's challenge to a contract.

    Defaults are the conservative end on purpose. Wrongly accepting a challenge
    spends a research round and widens a chapter's promised scope; wrongly
    rejecting one leaves an advisory on the record for a human. Only the second
    is recoverable, so a missing config file must not mean "accept".
    """

    enabled: bool = True
    already_covered_threshold: float = 0.60
    unrelated_threshold: float = 0.35
    require_justification: bool = True
    auto_research_on_deficiency: bool = False


class BrowserConfig(BaseModel):
    """Persistent, human-verified browser sessions (wmed.retrieval.browser).

    Nothing here evades anything: a headed Chromium with an ordinary
    persistent profile, in which a human completes the publisher's own
    verification once. The profile then answers ordinary navigation until the
    publisher's cookie expires.
    """

    enabled: bool = True
    #: Repo-relative; gitignored via `.cache/`. Created 0700.
    profiles_dir: str = ".cache/browser-profiles"
    #: How long `wmed browser-login` waits for the human, in seconds.
    login_timeout_s: int = 900
    page_timeout_s: int = 45
    #: Where the VNC bridge to the headed browser listens. Loopback only —
    #: reached through an SSH tunnel, never exposed.
    vnc_port: int = 5901
    display_size: str = "1280x900"
    #: Unprivileged system user to run Chromium as. Chromium refuses to
    #: enable its renderer sandbox for a root process, so a pipeline running
    #: as root has had to pass --no-sandbox — the layer that contains a
    #: renderer compromise while the browser reads untrusted publisher HTML
    #: (backlog item 12). Naming a user here makes the launcher drop
    #: privileges to it and KEEP the sandbox. Unset (the default) preserves
    #: today's behaviour exactly, and the launcher says out loud that the
    #: sandbox is off rather than implying it is on.
    run_as_user: str | None = None


class DiscoveryWorkflowConfig(BaseModel):
    """Issue #51 evidence discovery-and-retrieval workflow
    (``wmed.retrieval.workflow``; docs/engineering/retrieval-discovery-workflow.md).

    OFF by default. While off, retrieval behaves exactly as before: the
    ``find-evidence`` command refuses, and ``retrieve-source`` runs the
    legacy cascade. On: ``find-evidence`` runs, and ``retrieve-source``
    enriches identifiers ($0 E-utilities) and runs the STRICT cascade
    (extended challenge classification, strict completeness, bibliographic
    identity, PMC API first). Revert = set ``enabled: false``.
    Retrieval services are free (PubMed/PMC E-utilities, Unpaywall).

    ``assessor: support`` (the default once enabled) judges candidate
    passages with ONE bounded model call per question
    (``wmed.research.support_assessor``: quotes bound to the inspected text,
    attribution kept per publication, novel extrapolations returned as review
    proposals). It is paid, so ``find-evidence`` refuses it outside a campaign
    scope (``--campaign``); ``none`` returns unassessed candidates at $0. The
    investigation controller uses the same assessor in place of the gap
    reviewer while ``enabled`` is true, with the same admission gates.
    """

    enabled: bool = False
    assessor: Literal["support", "none"] = "support"
    #: Hard cap on support-assessor calls per find-evidence run.
    max_assessments_per_run: int = Field(10, ge=0, le=30)
    max_query_formulations: int = Field(3, ge=1, le=3)
    max_locations_per_work: int = Field(4, ge=1, le=8)
    max_related_works: int = Field(2, ge=0, le=4)
    #: How long a challenge / 403 / 5xx answer is replayed from the fetch
    #: cache before the same URL is asked again (the legacy default is 900 s).
    failure_cache_ttl_s: int = Field(21_600, ge=900)


class RetrievalConfig(BaseModel):
    max_results_per_query: int = 8
    #: Shared bibliographic enrichment before selection (wmed.retrieval.metadata).
    metadata_enrichment: EnrichmentLimits = Field(default_factory=EnrichmentLimits)
    #: Corpus discovery plan and retrieval-slot selection (wmed.retrieval.corpus).
    corpus: CorpusConfig = Field(default_factory=CorpusConfig)
    #: Optional source-relevance assessor (Jev); disabled (wmed.retrieval.relevance_assessor).
    relevance_assessor: AssessorConfig = Field(default_factory=AssessorConfig)
    discovery_workflow: DiscoveryWorkflowConfig = Field(default_factory=DiscoveryWorkflowConfig)
    fetcher: FetcherConfig = Field(default_factory=FetcherConfig)
    browser: BrowserConfig = Field(default_factory=BrowserConfig)
    #: Publisher session boundaries and official route tables
    #: (wmed.retrieval.publishers). Empty = registrable-domain keys, generic
    #: routes only.
    publisher_families: list[dict] = Field(default_factory=list)
    perplexity: PerplexityConfig = Field(default_factory=PerplexityConfig)
    openai_search_fallback: OpenAISearchFallbackConfig = Field(
        default_factory=OpenAISearchFallbackConfig
    )
    gemini_google: GeminiSearchConfig = Field(default_factory=GeminiSearchConfig)


class PublicationConfig(BaseModel):
    max_revision_cycles: int = 2
    git_commit: bool = True
    #: Must a chapter carry a structured clinical summary? False keeps the
    #: pre-2026-09-11 behaviour, where absence is valid and only malformation
    #: blocks. True makes a missing block a blocking problem at adoption and
    #: at the publication gate, so a summary cannot vanish unnoticed between a
    #: writer retry and a published chapter (backlog item 26). Malformation
    #: blocks either way.
    clinical_summary_required: bool = False
    #: Must a verification record carry a COMPLETE per-unit verification
    #: matrix before acceptance (verifier-stability review 2026-09-15)?
    #: False: records written before matrices existed stay acceptable and are
    #: named as legacy; a record that HAS a matrix must still be complete
    #: either way. True: a record without one is refused. Off by default so
    #: republication of already-published chapters is not broken.
    verification_matrix_required: bool = False


class ModelRoles(BaseModel):
    """Which model fills each pipeline role (spec §16).

    Values are bare model names so every existing call site and dry-run cost
    estimate (``cfg.pricing.models[cfg.models.roles.researcher]``) keeps
    working. The PROVIDER for each role lives in ``ModelsConfig.role_providers``
    and is resolved through ``ModelsConfig.assignment(role)``.
    """

    query_planner: str
    researcher: str
    writer: str
    verifier: str
    clerical: str


ROLE_NAMES: tuple[str, ...] = tuple(ModelRoles.model_fields)


class RoleAssignment(BaseModel):
    """A role's resolved (provider, model) pair."""

    provider: str
    model: str


class ProviderSettings(BaseModel):
    """Per-provider settings (models.yaml ``providers:`` block).

    ``options`` is passed to the client constructor verbatim and applies to
    every model served by the provider; ``models`` holds per-MODEL request
    options applied only when that model is called. What either means is
    provider-specific (for Ollama: ``think`` -> the request's top-level
    ``think`` field, ``options`` -> its sampling ``options`` object)::

        providers:
          ollama:
            models:
              glm-5.3: {think: low}      # only glm-5.3; glm-5.3-flash unaffected

    A role mapping may also carry these keys directly (``researcher: {provider:
    ollama, model: glm-5.3, think: low}``); they are folded into ``models``
    for that model, and two roles that disagree about the same model are
    rejected rather than silently resolved.
    """

    options: dict = Field(default_factory=dict)
    models: dict[str, dict] = Field(default_factory=dict)


class ModelsConfig(BaseModel):
    """models.yaml. Two equivalent spellings per role, mixable in one file::

        provider: openai              # default for roles given as a bare string
        roles:
          verifier: gpt-6-sol         # -> (openai, gpt-6-sol)
          researcher:
            provider: ollama
            model: glm-5.3            # -> (ollama, glm-5.3)

    The bare-string form is the original format and stays fully supported.
    """

    provider: str = "openai"
    roles: ModelRoles
    role_providers: dict[str, str] = Field(default_factory=dict)
    providers: dict[str, ProviderSettings] = Field(default_factory=dict)
    #: What the code knows about each model (``catalog:`` block; see
    #: `wmed.model_catalog`). Keyed by model id.
    catalog: ModelCatalog = Field(default_factory=ModelCatalog)

    @field_validator("catalog", mode="before")
    @classmethod
    def _wrap_catalog(cls, value):
        if isinstance(value, dict) and "models" not in value:
            return {"models": value}
        return value

    @model_validator(mode="before")
    @classmethod
    def _split_role_forms(cls, data):
        if not isinstance(data, dict):
            return data
        roles = data.get("roles")
        if not isinstance(roles, dict):
            return data
        data = dict(data)
        default = data.get("provider", "openai")
        flat: dict[str, str] = {}
        role_providers = dict(data.get("role_providers") or {})
        providers = {
            k: (dict(v) if isinstance(v, dict) else v) for k, v in (data.get("providers") or {}).items()
        }
        for role, spec in roles.items():
            if isinstance(spec, dict):
                if "model" not in spec:
                    raise ValueError(f"models.yaml role {role!r}: mapping form needs a 'model'")
                flat[role] = spec["model"]
                provider = str(spec.get("provider") or default)
                role_providers[role] = provider
                extra = {k: v for k, v in spec.items() if k not in ("provider", "model")}
                if extra:
                    block = providers.setdefault(provider, {})
                    if not isinstance(block, dict):
                        raise ValueError(f"models.yaml providers.{provider} must be a mapping")
                    per_model = block.setdefault("models", {}).setdefault(spec["model"], {})
                    for k, v in extra.items():
                        if k in per_model and per_model[k] != v:
                            raise ValueError(
                                f"models.yaml: conflicting {k!r} for {provider}/{spec['model']} "
                                f"({per_model[k]!r} vs {v!r} on role {role!r})"
                            )
                        per_model[k] = v
            else:
                flat[role] = spec
                role_providers.setdefault(role, default)
        data["roles"] = flat
        data["role_providers"] = role_providers
        if providers:
            data["providers"] = providers
        return data

    def model_options(self, provider: str, model: str) -> dict:
        """Per-model request options for ``provider``/``model`` (``{}`` if none)."""
        settings = self.providers.get(provider)
        return dict(settings.models.get(model, {})) if settings else {}

    def provider_for(self, role: str) -> str:
        return self.role_providers.get(role, self.provider)

    def assignment(self, role: str) -> RoleAssignment:
        if role not in ROLE_NAMES:
            raise KeyError(f"unknown model role {role!r}; expected one of {ROLE_NAMES}")
        return RoleAssignment(provider=self.provider_for(role), model=getattr(self.roles, role))

    def assignments(self) -> dict[str, RoleAssignment]:
        return {r: self.assignment(r) for r in ROLE_NAMES}

    def catalog_problems(self) -> list[str]:
        """Every role must name a model the catalog describes, on the same provider."""
        problems = []
        for role, a in self.assignments().items():
            try:
                self.catalog.require(a.model, provider=a.provider, role=role)
            except LookupError as exc:
                problems.append(str(exc))
        return problems


class Config(BaseModel):
    system: SystemConfig
    models: ModelsConfig
    budgets: BudgetConfig
    pricing: PricingConfig
    retrieval: RetrievalConfig
    research: ResearchStageConfig
    evidence_closure: EvidenceClosureConfig
    coverage_governance: CoverageGovernanceConfig
    publication: PublicationConfig
    config_dir: Path = Field(exclude=True)


def load_config(config_dir: Path) -> Config:
    retrieval_file = config_dir / "retrieval.yaml"
    research_file = config_dir / "research.yaml"
    publication_file = config_dir / "publication.yaml"
    closure_file = config_dir / "evidence-closure.yaml"
    governance_file = config_dir / "coverage-governance.yaml"
    return Config(
        system=SystemConfig.model_validate(read_yaml(config_dir / "system.yaml") or {}),
        models=ModelsConfig.model_validate(read_yaml(config_dir / "models.yaml")),
        budgets=BudgetConfig.model_validate(read_yaml(config_dir / "budgets.yaml") or {}),
        pricing=PricingConfig.model_validate(read_yaml(config_dir / "pricing.yaml")),
        retrieval=RetrievalConfig.model_validate(
            read_yaml(retrieval_file) or {} if retrieval_file.is_file() else {}
        ),
        research=ResearchStageConfig.model_validate(
            read_yaml(research_file) or {} if research_file.is_file() else {}
        ),
        evidence_closure=EvidenceClosureConfig.model_validate(
            read_yaml(closure_file) or {} if closure_file.is_file() else {}
        ),
        coverage_governance=CoverageGovernanceConfig.model_validate(
            read_yaml(governance_file) or {} if governance_file.is_file() else {}
        ),
        publication=PublicationConfig.model_validate(
            read_yaml(publication_file) or {} if publication_file.is_file() else {}
        ),
        config_dir=config_dir,
    )
