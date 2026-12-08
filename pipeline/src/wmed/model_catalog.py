"""What the pipeline knows about each model, kept in config instead of code.

Stages never name a model: they ask `RoleClients` for a ROLE (writer,
verifier, ...) and ``models.yaml roles:`` says which model fills it. What the
code needs to know ABOUT that model — whether it takes the explicit prompt-
cache fields, its documented context window (a conservative input bound),
any reservation rates above the pricing page — lives in the ``catalog:`` block of the same file, one entry per
model, each with its source. Prices stay in ``pricing.yaml`` (versioned, so a
historical cost is never recomputed).

Adopting a new model is therefore config only: a ``pricing.yaml`` entry, a
``catalog:`` entry, then point the role at it (docs/operations.md, "Adopt a
new model"). ``wmed validate`` refuses a role whose model has no catalog or
pricing entry, and `RoleClients.get` refuses to hand one out, so a missing
fact fails loudly instead of silently changing behaviour (the 2026-09-22
gpt-6 switch silently turned the writer's prompt cache off because the
explicit-cache check was a hardcoded "gpt-5.6" prefix).

Every request's recorded usage names the provider and model that served it
(`wmed.costing.StageUsage`), so records say which model was used no matter
what the catalog later says.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ReservationRates(BaseModel):
    """Reservation-only rates ABOVE the pricing snapshot.

    Used where an independent source quotes a higher figure than the
    authoritative pricing page: reserving at the higher figure is free,
    reserving at the lower one and being wrong is not. Recording always uses
    ``pricing.yaml``.
    """

    model_config = ConfigDict(extra="forbid")

    input_per_million: float = Field(gt=0)
    output_per_million: float = Field(gt=0)
    source: str = Field(min_length=1)


class ModelSpec(BaseModel):
    """One model's documented facts. Every number carries its ``source``."""

    model_config = ConfigDict(extra="forbid")

    provider: str = Field(min_length=1)
    #: Reporting bucket for trial metrics ("sol" = the decision tier, "luna" =
    #: the organising tier). Replaces matching on the model's name.
    family: str = Field(min_length=1)
    #: Whether the provider accepts the explicit prompt-cache fields
    #: (``prompt_cache_key`` / ``prompt_cache_options`` / breakpoint) for it.
    explicit_cache: bool = False
    #: The provider's documented CONTEXT WINDOW (input + output tokens). It is
    #: used as a conservative upper bound on billable input — no request's
    #: input can exceed the whole window — and NOT as a documented maximum-
    #: input limit: a provider may accept any input up to the window minus
    #: the output requested, so a smaller "max input" cannot be assumed.
    #: (2026-09-22: a 922,000 "max input" once recorded here was 1,050,000 -
    #: 128,000, not a documented figure; review of PR #38.)
    context_window_tokens: int | None = Field(default=None, gt=0)
    max_output_tokens: int | None = Field(default=None, gt=0)
    reservation_rates: ReservationRates | None = None
    source: str = Field(min_length=1)


class ModelNotInCatalog(LookupError):
    """A role names a model the catalog has no entry for."""


class ModelCatalog(BaseModel):
    """The ``catalog:`` block of models.yaml, keyed by model id."""

    models: dict[str, ModelSpec] = Field(default_factory=dict)

    def spec(self, model: str | None) -> ModelSpec | None:
        return self.models.get((model or "").strip())

    def require(self, model: str, *, provider: str | None = None, role: str | None = None) -> ModelSpec:
        where = f" (models.yaml role {role})" if role else ""
        spec = self.spec(model)
        if spec is None:
            raise ModelNotInCatalog(
                f"model {model!r}{where} has no entry in models.yaml catalog:; add its documented "
                "facts there before using it (docs/operations.md, 'Adopt a new model')"
            )
        if provider is not None and spec.provider != provider:
            raise ModelNotInCatalog(
                f"model {model!r}{where} is served by {provider!r} but its catalog entry says {spec.provider!r}"
            )
        return spec

    def supports_explicit_cache(self, provider: str, model: str) -> bool:
        spec = self.spec(model)
        return spec is not None and spec.explicit_cache and spec.provider == (provider or "").strip().lower()

    def input_bound_tokens(self, model: str) -> int | None:
        """Conservative upper bound on a request's billable input: the
        documented context window (see ``ModelSpec.context_window_tokens``)."""
        spec = self.spec(model)
        return spec.context_window_tokens if spec is not None else None

    def reservation_rates(self, model: str) -> ReservationRates | None:
        spec = self.spec(model)
        return spec.reservation_rates if spec is not None else None

    def family(self, model: str) -> str | None:
        spec = self.spec(model)
        return spec.family if spec is not None else None
