"""Campaign money: a durable, shared, exactly-arithmetic spending account.

WHAT THIS EXISTS FOR
    A bounded evaluation campaign spends real money across several stages,
    several processes and (potentially) several restarts, against ONE ceiling.
    The rule it has to enforce, before every dispatch, is:

        settled spend + outstanding reservations + the maximum charge of the
        proposed dispatch  <=  the ceiling

    Every word of that is load-bearing:

    *   **settled spend** is measured cost, reconciled from what came back.
    *   **outstanding reservations** are money set aside for calls that have
        not settled — including calls whose outcome is UNKNOWN, which keep
        their full conservative charge until someone reconciles them against
        the provider. A timeout cannot prove whether the provider billed.
    *   **maximum charge** is a bound, not an estimate. Unknown prices,
        unknown usage and uncertain dispatch never count as zero.
    *   **the ceiling** is one number for the whole campaign. It is not per
        branch, per process, per provider, per topic or per day, and it cannot
        be reset by changing output directories or dates.

WHY IT IS ON DISK AND LOCKED
    The previous evaluation executor (retired, L6) kept its reservations in
    memory. A crash between the request and the write left money spent and no
    record, and two executors started together would each have believed the
    whole remaining budget was theirs. So: one directory, one entry file per
    reservation, atomic writes, an `flock` held across every mutation, and
    totals recomputed FROM DISK inside the lock on every call. Nothing is
    cached in a process, because a cached total is a stale total the moment a
    second process exists.

EXACT ARITHMETIC
    Everything is integer cents. Floats accumulate error, and an account that
    drifts by a cent per call is an account that eventually authorizes a call
    it should have refused. Reservations round UP to the cent; settlements
    round up too, so the recorded figure can never sit below what was billed.

WHAT IT DOES NOT CLAIM
    Not exactly-once provider billing. This can prove what WE decided and what
    we were told; it cannot prove what a provider charged. An entry whose
    dispatch outcome is unknown is reported as unknown, forever, until a human
    reconciles it against the account statement.
"""

from __future__ import annotations

import fcntl
import json
import math
import os
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from decimal import ROUND_CEILING, Decimal
from enum import Enum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from wmed.ioutil import atomic_write_text

#: Bumped when the meaning of an entry file or of the ceiling rule changes.
CAMPAIGN_SCHEMA_VERSION = 1


def usd_to_cents(value: float | str | Decimal) -> int:
    """Dollars to whole cents, always rounding UP.

    Rounding up is the only safe direction for both halves of the account: a
    reservation that rounds down under-reserves, and a settlement that rounds
    down under-records what was billed.
    """
    return int((Decimal(str(value)) * 100).to_integral_value(rounding=ROUND_CEILING))


def cents_to_usd(cents: int) -> Decimal:
    return (Decimal(cents) / 100).quantize(Decimal("0.01"))


class EntryState(str, Enum):
    """Where one paid call stands. The distinctions matter on restart.

    RESERVED        money set aside; the request has NOT been dispatched.
                    Definitely safe to release or dispatch.
    IN_FLIGHT       a dispatch was begun and has not been seen to finish.
                    NEVER auto-redispatched; becomes UNCERTAIN on recovery.
    SETTLED         a response was received and its measured cost recorded.
    UNCERTAIN       dispatched, outcome or billing unknown. Keeps its FULL
                    conservative charge reserved until human reconciliation.
    REJECTED        the provider refused the request before doing any work
                    (e.g. a validation error), and said so. Releasable, with
                    the refusal recorded.
    RELEASED        the reservation was given back without a charge, because
                    the call provably never went out.
    """

    RESERVED = "reserved"
    IN_FLIGHT = "in_flight"
    SETTLED = "settled"
    UNCERTAIN = "uncertain"
    REJECTED = "rejected"
    RELEASED = "released"


#: States that still hold money against the ceiling.
OUTSTANDING = frozenset({EntryState.RESERVED, EntryState.IN_FLIGHT, EntryState.UNCERTAIN})


class MaximumCharge(BaseModel):
    """A defensible upper bound on what ONE dispatch can cost, and its basis.

    Every field is a published number or a provider-enforced limit. In
    particular ``max_input_tokens`` is the model's DOCUMENTED maximum input,
    not an estimate from the request's size: a request above it cannot be
    accepted, so no accepted request can bill more input than that. This is
    crude — it is the same figure for a small request as for a large one — but
    it is checkable, and since a reservation is released when the call settles
    at its measured cost, a loose bound costs headroom rather than money.

    The estimate fields are recorded ALONGSIDE, never in place of, the bound:
    they are what the campaign expects to spend, and reporting both is how the
    difference between "what we may spend" and "what we think we will spend"
    stays visible.
    """

    basis: Literal["bound"] = "bound"
    model: str
    #: Documented maximum input tokens for the model (provider-enforced).
    max_input_tokens: int
    #: Provider-enforced output cap sent with the request.
    max_output_tokens: int
    #: Permitted transport attempts; each one is assumed to bill in full.
    transport_attempts: int = 1
    #: The maximum documented rate of the applicable tier, per million.
    input_rate_per_million: float
    output_rate_per_million: float
    rate_source: str
    #: What the campaign EXPECTS this call to cost, and how that was derived.
    expected_usd: float | None = None
    expected_basis: str = ""

    @property
    def cents(self) -> int:
        per_attempt = (
            Decimal(self.max_input_tokens) / Decimal(1_000_000) * Decimal(str(self.input_rate_per_million))
            + Decimal(self.max_output_tokens) / Decimal(1_000_000) * Decimal(str(self.output_rate_per_million))
        )
        return usd_to_cents(per_attempt * self.transport_attempts)

    @property
    def usd(self) -> Decimal:
        return cents_to_usd(self.cents)


class CampaignAuthorization(BaseModel):
    """The written decision this campaign spends under.

    Distinct from criteria adjudication and from any clinical approval: this
    record says what may be SPENT and WHERE, and nothing about whether any
    medical claim is correct.
    """

    schema_version: Literal[1] = 1
    campaign_id: str
    assignment: str
    ceiling_usd: float
    #: Stage name -> maximum allocation. Allocations may be transferred
    #: between stages without a new authorization as long as the ceiling holds
    #: and the transfer is logged before the calls it pays for.
    allocations: dict[str, float] = Field(default_factory=dict)
    #: Directories campaign output may be written to. A dispatch aimed
    #: anywhere else is refused: an account reconstructed from the wrong place
    #: starts empty and spends the ceiling twice.
    allowed_destinations: list[str] = Field(default_factory=list)
    ledger_runs_dir: str = ""
    accounting_topic: str = ""
    provider: str = ""
    model: str = ""
    decided_by: str
    decided_on: str
    note: str = ""

    def digest(self) -> str:
        import hashlib

        return hashlib.sha256(
            json.dumps(self.model_dump(mode="json"), sort_keys=True).encode()
        ).hexdigest()


class CampaignEntry(BaseModel):
    """One reservation's durable record."""

    schema_version: Literal[1] = CAMPAIGN_SCHEMA_VERSION
    entry_id: str
    campaign_id: str
    stage: str
    #: Case and repetition identity, so a resumed run can bind work to the
    #: exact scheduled call rather than to "the next one".
    case_id: str = ""
    repetition: int = 1
    request_key: str = ""
    state: EntryState = EntryState.RESERVED
    maximum_charge: MaximumCharge
    reserved_cents: int
    settled_cents: int | None = None
    #: Set immediately BEFORE the request goes out. Its absence is what proves
    #: a call never left, which is the only condition under which a
    #: reservation may be released or a request re-dispatched.
    dispatch_started_at: str | None = None
    settled_at: str | None = None
    reason: str = ""
    #: Invocation record this entry claims, so the same money is not counted
    #: twice by the cost ledger and by this account.
    invocation_id: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
    history: list[dict] = Field(default_factory=list)

    @property
    def outstanding_cents(self) -> int:
        """Money this entry still holds against the ceiling."""
        return self.reserved_cents if self.state in OUTSTANDING else 0

    @property
    def charged_cents(self) -> int:
        """Money this entry has certainly cost."""
        return self.settled_cents or 0


class CampaignAccount(BaseModel):
    """The account as it stands, recomputed from disk."""

    campaign_id: str
    ceiling_cents: int
    settled_cents: int = 0
    outstanding_cents: int = 0
    uncertain_cents: int = 0
    entries: int = 0
    by_stage_settled: dict[str, int] = Field(default_factory=dict)
    by_stage_outstanding: dict[str, int] = Field(default_factory=dict)
    by_state: dict[str, int] = Field(default_factory=dict)

    @property
    def committed_cents(self) -> int:
        return self.settled_cents + self.outstanding_cents

    @property
    def available_cents(self) -> int:
        return self.ceiling_cents - self.committed_cents

    def render(self) -> list[str]:
        lines = [
            f"campaign:      {self.campaign_id}",
            f"ceiling:       ${cents_to_usd(self.ceiling_cents)}",
            f"settled:       ${cents_to_usd(self.settled_cents)}",
            f"outstanding:   ${cents_to_usd(self.outstanding_cents)}"
            + (f"  (of which UNCERTAIN ${cents_to_usd(self.uncertain_cents)})"
               if self.uncertain_cents else ""),
            f"available:     ${cents_to_usd(self.available_cents)}",
            f"entries:       {self.entries}"
            + (f"  ({', '.join(f'{k}={v}' for k, v in sorted(self.by_state.items()))})"
               if self.by_state else ""),
        ]
        if self.uncertain_cents:
            lines.append(
                "  NOTE: uncertain entries keep their full conservative charge reserved. "
                "Reconcile them against the provider account before assuming that money back."
            )
        return lines


class CeilingExceeded(RuntimeError):
    """A dispatch was refused because it did not fit the ceiling."""


class EntryConflict(RuntimeError):
    """An entry was asked to make a transition its state does not allow."""


class CampaignLedger:
    """The on-disk account. Every mutation happens inside an ``flock``."""

    def __init__(self, directory: Path, authorization: CampaignAuthorization) -> None:
        self.dir = Path(directory)
        self.authorization = authorization
        self.entries_dir = self.dir / "entries"
        self.entries_dir.mkdir(parents=True, exist_ok=True)
        self.lock_path = self.dir / "lock"
        auth_path = self.dir / "authorization.json"
        if not auth_path.exists():
            atomic_write_text(
                auth_path, json.dumps(authorization.model_dump(mode="json"), indent=2) + "\n"
            )

    # --- locking ---------------------------------------------------------

    @contextmanager
    def _locked(self, *, timeout: float = 30.0):
        """Exclusive access for the whole campaign, across processes.

        A shared account with two writers and no lock is not an account. The
        timeout exists so a stale holder becomes a visible error rather than a
        hang; it never silently proceeds without the lock.
        """
        from wmed.safety import require_high_risk_action_allowed

        require_high_risk_action_allowed("campaign mutation", f"lock on {self.dir}")
        self.lock_path.touch(exist_ok=True)
        fd = os.open(self.lock_path, os.O_RDWR)
        deadline = time.monotonic() + timeout
        try:
            while True:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError(
                            f"another campaign process holds {self.lock_path} "
                            f"(waited {timeout:.0f}s); nothing was dispatched"
                        ) from None
                    time.sleep(0.05)
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)

    # --- reading ---------------------------------------------------------

    def _entry_path(self, entry_id: str) -> Path:
        safe = "".join(c if c.isalnum() or c in "-_.#" else "_" for c in entry_id)
        return self.entries_dir / f"{safe}.json"

    def read_entries(self) -> list[CampaignEntry]:
        """Every entry, from disk, every time. Never cached."""
        out = []
        for path in sorted(self.entries_dir.glob("*.json")):
            out.append(CampaignEntry.model_validate_json(path.read_text()))
        return out

    def get(self, entry_id: str) -> CampaignEntry | None:
        path = self._entry_path(entry_id)
        if not path.is_file():
            return None
        return CampaignEntry.model_validate_json(path.read_text())

    def account(self) -> CampaignAccount:
        entries = self.read_entries()
        account = CampaignAccount(
            campaign_id=self.authorization.campaign_id,
            ceiling_cents=usd_to_cents(self.authorization.ceiling_usd),
            entries=len(entries),
        )
        for entry in entries:
            account.settled_cents += entry.charged_cents
            account.outstanding_cents += entry.outstanding_cents
            if entry.state is EntryState.UNCERTAIN:
                account.uncertain_cents += entry.reserved_cents
            account.by_state[entry.state.value] = account.by_state.get(entry.state.value, 0) + 1
            if entry.charged_cents:
                account.by_stage_settled[entry.stage] = (
                    account.by_stage_settled.get(entry.stage, 0) + entry.charged_cents
                )
            if entry.outstanding_cents:
                account.by_stage_outstanding[entry.stage] = (
                    account.by_stage_outstanding.get(entry.stage, 0) + entry.outstanding_cents
                )
        return account

    # --- writing ---------------------------------------------------------

    def _write(self, entry: CampaignEntry, event: str, detail: str = "") -> CampaignEntry:
        from wmed.safety import require_high_risk_action_allowed

        require_high_risk_action_allowed("campaign mutation", f"{event} {entry.entry_id}")
        entry.updated_at = datetime.now(UTC).isoformat()
        entry.history = [
            *entry.history,
            {"at": entry.updated_at, "event": event, "state": entry.state.value, "detail": detail},
        ]
        atomic_write_text(
            self._entry_path(entry.entry_id),
            json.dumps(entry.model_dump(mode="json"), indent=2) + "\n",
        )
        return entry

    def reserve(
        self,
        entry_id: str,
        *,
        stage: str,
        maximum_charge: MaximumCharge,
        case_id: str = "",
        repetition: int = 1,
        request_key: str = "",
        destination: Path | None = None,
    ) -> CampaignEntry:
        """Set money aside for one call, or refuse.

        Refuses — before anything is dispatched and before a client is built —
        when the charge does not fit the ceiling, when the destination is not
        an authorized one, or when this entry already exists in a state that
        holds money. The last check is what makes a resumed run idempotent
        instead of double-reserving.
        """
        with self._locked():
            if destination is not None and self.authorization.allowed_destinations:
                resolved = Path(destination).resolve()
                allowed = [Path(d).resolve() for d in self.authorization.allowed_destinations]
                if not any(resolved == a or a in resolved.parents for a in allowed):
                    raise CeilingExceeded(
                        f"destination {resolved} is not an authorized campaign destination"
                    )
            existing = self.get(entry_id)
            if existing is not None and existing.state is not EntryState.RELEASED:
                raise EntryConflict(
                    f"entry {entry_id} already exists in state {existing.state.value}; "
                    "a resumed run reuses it rather than reserving again"
                )
            account = self.account()
            charge = maximum_charge.cents
            if account.committed_cents + charge > account.ceiling_cents:
                raise CeilingExceeded(
                    f"${cents_to_usd(charge)} maximum charge does not fit: "
                    f"settled ${cents_to_usd(account.settled_cents)} + outstanding "
                    f"${cents_to_usd(account.outstanding_cents)} + this call would exceed the "
                    f"${cents_to_usd(account.ceiling_cents)} ceiling "
                    f"(available ${cents_to_usd(account.available_cents)})"
                )
            # The stage's allocation is a limit too, not only a planning note:
            # a phase authorized for $X must refuse the request that would take
            # it past $X even while the ceiling still has room.
            allocation = self.authorization.allocations.get(stage)
            if allocation is not None:
                stage_committed = account.by_stage_settled.get(stage, 0) + account.by_stage_outstanding.get(stage, 0)
                if stage_committed + charge > usd_to_cents(allocation):
                    raise CeilingExceeded(
                        f"${cents_to_usd(charge)} maximum charge does not fit allocation {stage!r}: "
                        f"committed ${cents_to_usd(stage_committed)} of ${allocation:.2f} "
                        f"(left ${cents_to_usd(usd_to_cents(allocation) - stage_committed)})"
                    )
            entry = CampaignEntry(
                entry_id=entry_id,
                campaign_id=self.authorization.campaign_id,
                stage=stage,
                case_id=case_id,
                repetition=repetition,
                request_key=request_key,
                maximum_charge=maximum_charge,
                reserved_cents=charge,
                # Re-reserving a released entry keeps its history: the record
                # of a call that was set up and abandoned is part of the audit
                # trail, not noise to be overwritten.
                history=list(existing.history) if existing is not None else [],
            )
            return self._write(entry, "reserved", f"bound ${maximum_charge.usd}")

    def mark_dispatching(self, entry_id: str) -> CampaignEntry:
        """Record the intent to dispatch, BEFORE the request goes out.

        This write is the difference between "the process died before the call"
        and "the process died during the call", and therefore between a
        reservation that may be released and one that may not.
        """
        with self._locked():
            entry = self._require(entry_id)
            if entry.state is not EntryState.RESERVED:
                raise EntryConflict(
                    f"entry {entry_id} is {entry.state.value}, not reserved; refusing to dispatch"
                )
            entry.state = EntryState.IN_FLIGHT
            entry.dispatch_started_at = datetime.now(UTC).isoformat()
            return self._write(entry, "dispatching")

    def settle(
        self, entry_id: str, measured_usd: float, *, invocation_id: str = "", detail: str = ""
    ) -> CampaignEntry:
        """Record what the call actually cost and release the rest.

        A measured cost ABOVE the reservation is recorded as measured and
        flagged: the bound was supposed to make that impossible, so it is
        evidence the bound's basis is wrong, and the campaign stops rather
        than quietly absorbing it.
        """
        with self._locked():
            entry = self._require(entry_id)
            if entry.state in (EntryState.SETTLED, EntryState.RELEASED):
                raise EntryConflict(f"entry {entry_id} is already {entry.state.value}")
            measured = usd_to_cents(measured_usd)
            entry.settled_cents = measured
            entry.state = EntryState.SETTLED
            entry.settled_at = datetime.now(UTC).isoformat()
            entry.invocation_id = invocation_id or entry.invocation_id
            over = measured > entry.reserved_cents
            if over:
                entry.reason = (
                    f"MEASURED ${cents_to_usd(measured)} EXCEEDS the ${cents_to_usd(entry.reserved_cents)} "
                    "bound; the bound's basis is wrong and the campaign must stop"
                )
            written = self._write(entry, "settled", detail or entry.reason)
            if over:
                raise CeilingExceeded(written.reason)
            return written

    def mark_uncertain(self, entry_id: str, reason: str) -> CampaignEntry:
        """Dispatched, outcome unknown. Keeps the full conservative charge."""
        with self._locked():
            entry = self._require(entry_id)
            entry.state = EntryState.UNCERTAIN
            entry.reason = reason
            return self._write(entry, "uncertain", reason)

    def mark_rejected(self, entry_id: str, reason: str) -> CampaignEntry:
        """The provider refused the request and said so: no charge."""
        with self._locked():
            entry = self._require(entry_id)
            entry.state = EntryState.REJECTED
            entry.reason = reason
            entry.settled_cents = 0
            return self._write(entry, "rejected", reason)

    def release(self, entry_id: str, reason: str) -> CampaignEntry:
        """Give the money back — only for a call that provably never went out."""
        with self._locked():
            entry = self._require(entry_id)
            if entry.dispatch_started_at is not None:
                raise EntryConflict(
                    f"entry {entry_id} recorded a dispatch at {entry.dispatch_started_at}; "
                    "its charge stays reserved until the outcome is reconciled"
                )
            entry.state = EntryState.RELEASED
            entry.reason = reason
            return self._write(entry, "released", reason)

    def reconcile(self, entry_id: str, *, settled_usd: float | None, reason: str) -> CampaignEntry:
        """A human's authoritative answer for an uncertain entry.

        ``settled_usd=None`` means "it was never billed": the reservation is
        released. A figure means "it was billed this much". Either way the
        reason is recorded, because this is the one transition that rests on
        someone reading an account statement rather than on anything the
        pipeline observed.
        """
        with self._locked():
            entry = self._require(entry_id)
            if entry.state is not EntryState.UNCERTAIN:
                raise EntryConflict(
                    f"entry {entry_id} is {entry.state.value}; only an uncertain entry is reconciled"
                )
            if settled_usd is None:
                entry.state = EntryState.RELEASED
                entry.settled_cents = 0
            else:
                entry.state = EntryState.SETTLED
                entry.settled_cents = usd_to_cents(settled_usd)
                entry.settled_at = datetime.now(UTC).isoformat()
            entry.reason = f"reconciled: {reason}"
            return self._write(entry, "reconciled", reason)

    def _require(self, entry_id: str) -> CampaignEntry:
        entry = self.get(entry_id)
        if entry is None:
            raise EntryConflict(f"no campaign entry {entry_id}")
        return entry

    # --- recovery --------------------------------------------------------

    def recover(self) -> list[CampaignEntry]:
        """Classify what a restart found, changing nothing that is ambiguous.

        An IN_FLIGHT entry becomes UNCERTAIN: a dispatch was begun and this
        process cannot know whether the provider served or billed it. It is
        NEVER re-dispatched automatically and its charge stays reserved.
        A RESERVED entry is left alone: it provably never went out, so it is
        still dispatchable.
        """
        changed = []
        for entry in self.read_entries():
            if entry.state is EntryState.IN_FLIGHT:
                changed.append(
                    self.mark_uncertain(
                        entry.entry_id,
                        f"a dispatch begun at {entry.dispatch_started_at} was interrupted; "
                        "billing unknown, never re-dispatched automatically",
                    )
                )
        return changed

    def transfer(self, *, source: str, target: str, usd: float, reason: str, create_target: bool = False) -> dict:
        """Move an allocation between stages, logged BEFORE the calls it pays for.

        Allocations are planning limits inside the ceiling; the ceiling itself
        is never moved. The log is what makes "we ran out of pilot money and
        took it from contingency" a decision someone can read rather than an
        absence of a refusal.
        """
        with self._locked():
            allocations = dict(self.authorization.allocations)
            if create_target and target not in allocations:
                # A NEW, separately enforced stage limit carved out of an existing
                # allocation (for example one assignment's authorized spend). Only
                # by explicit request: a typo must never mint an unlimited stage.
                allocations[target] = 0.0
            if source not in allocations or target not in allocations:
                raise EntryConflict(f"unknown allocation stage: {source!r} -> {target!r}")
            amount = Decimal(str(usd))
            if Decimal(str(allocations[source])) < amount:
                raise CeilingExceeded(
                    f"allocation {source} holds ${allocations[source]}, less than ${amount}"
                )
            allocations[source] = float(Decimal(str(allocations[source])) - amount)
            allocations[target] = float(Decimal(str(allocations[target])) + amount)
            total = sum(Decimal(str(v)) for v in allocations.values())
            if usd_to_cents(total) > usd_to_cents(self.authorization.ceiling_usd):
                raise CeilingExceeded("allocations would exceed the ceiling")
            self.authorization = self.authorization.model_copy(update={"allocations": allocations})
            atomic_write_text(
                self.dir / "authorization.json",
                json.dumps(self.authorization.model_dump(mode="json"), indent=2) + "\n",
            )
            record = {
                "at": datetime.now(UTC).isoformat(),
                "source": source,
                "target": target,
                "usd": float(amount),
                "reason": reason,
                "allocations_after": allocations,
            }
            log = self.dir / "transfers.json"
            existing = json.loads(log.read_text()) if log.is_file() else []
            atomic_write_text(log, json.dumps([*existing, record], indent=2) + "\n")
            return record

    def stage_spent_cents(self, stage: str) -> int:
        account = self.account()
        return account.by_stage_settled.get(stage, 0) + account.by_stage_outstanding.get(stage, 0)

    def stage_available_cents(self, stage: str) -> int | None:
        """Allocation left for a stage, or None when the stage has no allocation."""
        allocation = self.authorization.allocations.get(stage)
        if allocation is None:
            return None
        return usd_to_cents(allocation) - self.stage_spent_cents(stage)


def load_authorization(path: Path) -> CampaignAuthorization:
    return CampaignAuthorization.model_validate_json(Path(path).read_text())


def open_ledger(directory: Path) -> CampaignLedger:
    """Reopen an existing campaign from its own authorization record."""
    directory = Path(directory)
    auth = load_authorization(directory / "authorization.json")
    return CampaignLedger(directory, auth)


def bound_for_openai_call(
    *,
    model: str,
    pricing,
    documented_max_input_tokens: int,
    max_output_tokens: int,
    transport_attempts: int = 1,
    rate_source: str,
    conservative_input_rate_per_million: float | None = None,
    conservative_output_rate_per_million: float | None = None,
    expected_usd: float | None = None,
    expected_basis: str = "",
) -> MaximumCharge:
    """The maximum charge for one call, from documented numbers only.

    Input is bounded by the model's documented maximum input, which the
    provider enforces; output by the cap we send. Rates are the highest
    documented rate that could apply — the long-context tier's cache-write
    rate for input, the long-context output rate — because a request of
    unknown token count may land in either tier. Where an independent source
    quotes a HIGHER figure than the authoritative page, the caller passes it
    as the conservative rate: reserving at the higher figure is free, while
    reserving at the lower one and being wrong is not.
    """
    price = getattr(pricing, "models", {}).get(model)
    if price is None:
        raise CeilingExceeded(f"model {model!r} is not in the pricing snapshot; no bound can be built")
    lc = price.long_context
    tier = lc if lc is not None else price
    input_rate = max(
        float(tier.input_per_million),
        float(getattr(tier, "cache_write_input_per_million", None) or 0.0),
    )
    if conservative_input_rate_per_million is not None:
        input_rate = max(input_rate, float(conservative_input_rate_per_million))
    output_rate = float(tier.output_per_million)
    if conservative_output_rate_per_million is not None:
        output_rate = max(output_rate, float(conservative_output_rate_per_million))
    if documented_max_input_tokens <= 0 or max_output_tokens <= 0:
        raise CeilingExceeded("a bound needs a positive documented input limit and output cap")
    return MaximumCharge(
        model=model,
        max_input_tokens=documented_max_input_tokens,
        max_output_tokens=max_output_tokens,
        transport_attempts=max(1, transport_attempts),
        input_rate_per_million=input_rate,
        output_rate_per_million=output_rate,
        rate_source=rate_source,
        expected_usd=expected_usd,
        expected_basis=expected_basis,
    )


def chars_estimate_usd(*, chars: int, chars_per_token: float, overhead_tokens: int, model: str,
                       pricing, max_output_tokens: int) -> float:
    """The EXPECTED cost of a request, for planning and reporting only.

    Kept in the same module as the bound so the two are never confused: this
    figure may not be used to reserve money, and the bound may not be
    presented as a forecast.
    """
    tokens = math.ceil(chars / chars_per_token) + overhead_tokens
    price = pricing.models[model].tier_for(tokens)
    rate = max(float(price.input_per_million), float(price.cache_write_input_per_million or 0.0))
    return round(tokens / 1e6 * rate + max_output_tokens / 1e6 * float(price.output_per_million), 6)
