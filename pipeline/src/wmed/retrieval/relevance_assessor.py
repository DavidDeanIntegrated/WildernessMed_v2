"""Optional, narrow source-relevance assessor (Jev, TypeSafe System One).

Disabled by default (`config/retrieval.yaml` -> `relevance_assessor`). Nothing
here is imported at WMOS startup; no SDK is used (the documented HTTP API is
called through `HttpProvider`, so netbudget meters every request), and the
credential `TYPESAFE_API_KEY` is read from the environment only when a request
is about to be sent, never stored or logged.

Facts verified 2026-10-02 at docs.typesafe.ai (models, api, known issues):
`jev-1.13.0` (alias `jev-latest`), $42 per 1e9 INPUT tokens, output free,
64k tokens per request (32k for state + the longest question),
`POST https://api.typesafe.ai/v1/systemone`; 429/529 are retryable. The
known-issues page says the model "guesses rather than reporting absence" and
handles lists poorly, so every judgment here is a Choice with an explicit
insufficient / not-stated / cannot-tell option, and each request carries ONE
candidate (no position effects to test by construction).

What it judges (and nothing else):
    1. assessable      is the supplied text enough to judge relevance?
    2. relationship    does it directly address the requested relationship?
    3. qualifier_*     does it match each explicit essential qualifier?
    4. document_type   when a document type is explicitly required, is it one?
    5. component_*     which components does the text address?
It does NOT judge whether a source supports a claim or is strong enough for a
recommendation; support assessment and clinical verification keep those.

Outputs are MODEL JUDGMENTS, recorded beside (never into) bibliographic
metadata, with the exact input digest; probabilities are model outputs, not
calibrated probabilities of correctness. A failed, refused, malformed or
over-budget call yields status "unavailable" and verdict "unassessed": never
"irrelevant".
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from wmed.retrieval.candidates import Candidate

ENDPOINT = "https://api.typesafe.ai/v1/systemone"
DEFAULT_MODEL = "jev-1.13.0"
USD_PER_INPUT_TOKEN = 42.0 / 1e9          # verified 2026-10-02; output tokens free
MAX_REQUEST_TOKENS = 64_000               # documented per-request limit
QUESTION_SCHEMA = "2026-10-02.relevance-v2-parts"
MAX_TEXT_WORDS = 1_800                    # keeps state well inside the 32k state budget
MAX_COMPONENTS = 6


class AssessorConfig(BaseModel):
    """`config/retrieval.yaml` -> `relevance_assessor`."""

    enabled: bool = False
    provider: Literal["jev"] = "jev"
    model: str = DEFAULT_MODEL
    #: shadow = advisory record only; select = may promote uncertain candidates.
    mode: Literal["shadow", "select"] = "shadow"
    #: Which candidates are assessed: only the deterministic selector's
    #: uncertain ones (the narrow trigger), or a bounded shortlist.
    trigger: Literal["uncertain", "shortlist"] = "uncertain"
    max_calls_per_run: int = Field(40, ge=0, le=500)
    max_usd_per_run: float = Field(0.25, ge=0.0, le=5.0)
    #: Ceiling across every run sharing the assessor ledger (settled + open).
    max_usd_project: float = Field(2.0, ge=0.0, le=50.0)
    #: CLAUDE.md: a Jev advisory suggests and never decides. `mode: select` takes
    #: effect only when this names the recorded human approval of that change.
    select_approved_by: str = ""
    relevant_threshold: float = Field(0.5, ge=0.0, le=1.0)


class AssessmentInput(BaseModel):
    question: str
    component: str = ""
    qualifiers: dict[str, str] = Field(default_factory=dict)   # population / setting / intervention / comparison
    document_requirement: str = ""                               # e.g. "a clinical practice guideline"
    components: list[str] = Field(default_factory=list)
    identity: str
    metadata: dict = Field(default_factory=dict)                 # canonical title, journal, published, publication types
    text_kind: Literal["abstract", "search_snippet", "passages", "none"] = "none"
    text: str = ""
    text_provenance: str = ""

    @property
    def text_sha256(self) -> str:
        return hashlib.sha256(self.text.encode()).hexdigest()


class Assessment(BaseModel):
    identity: str
    status: Literal["ok", "unavailable"]
    #: relevant | related | unrelated | unassessable | unassessed (call failed)
    verdict: str
    detail: str = ""
    answers: dict = Field(default_factory=dict)
    request_digest: str = ""
    text_sha256: str = ""
    requested_model: str = ""
    returned_model: str = ""
    input_tokens: int | None = None
    cost_usd: float = 0.0
    latency_s: float | None = None
    cached: bool = False
    schema_version: str = QUESTION_SCHEMA
    assessed_at: str = ""


def input_for(c: Candidate, *, question: str, component: str = "", qualifiers: dict | None = None,
              document_requirement: str = "", components: list[str] | None = None) -> AssessmentInput:
    """Source facts for one candidate: canonical metadata and ONE clearly labelled
    text (abstract > search snippet > none). No provider, rank or arm."""
    rec = c.extra.get("metadata") or {}
    f = rec.get("fields") or {}
    val = lambda k: (f.get(k) or {}).get("value")  # noqa: E731
    meta = {k: v for k, v in {"title": val("title") or c.title, "journal": val("journal") or c.extra.get("journal"),
                              "published": val("published") or c.published,
                              "publication_types": val("pubtypes") or c.extra.get("pubtypes"),
                              "url_host": (c.url or "").split("/")[2] if c.url and "://" in c.url else None}.items() if v}
    if val("abstract"):
        kind, text, prov = "abstract", val("abstract"), f"{f['abstract'].get('source')} ({f['abstract'].get('kind')})"
    elif c.snippet:
        kind, text, prov = "search_snippet", c.snippet, f"search snippet ({c.provider})"
    else:
        kind, text, prov = "none", "", "no text available"
    words = text.split()
    if len(words) > MAX_TEXT_WORDS:
        text = " ".join(words[:MAX_TEXT_WORDS]) + " [truncated]"
    ident = f"doi:{c.doi}" if c.doi else f"pmid:{c.pmid}" if c.pmid else f"url:{c.url}" if c.url else f"title:{c.title[:80]}"
    return AssessmentInput(question=question, component=component, qualifiers=dict(qualifiers or {}),
                           document_requirement=document_requirement, components=list(components or [])[:MAX_COMPONENTS],
                           identity=ident, metadata=meta, text_kind=kind, text=text, text_provenance=prov)


def build_request(inp: AssessmentInput, model: str) -> dict:
    """The exact wire body. Positive, single-condition instructions; every
    Choice has an explicit option for "the text does not say"."""
    state = {"question": inp.question, "component_to_answer": inp.component or inp.question,
             "source": {"metadata": inp.metadata, "text_kind": inp.text_kind, "text": inp.text or "(no text available)"}}
    if inp.components:
        state["question_parts"] = list(inp.components)
    if inp.qualifiers:
        state["required_qualifiers"] = inp.qualifiers
    if inp.document_requirement:
        state["required_document_type"] = inp.document_requirement
    q: dict[str, dict] = {
        "assessable": {"type": "choice", "instructions": (
            "Read `source.text` and `source.metadata`. Is there enough information to judge whether this source addresses "
            "`component_to_answer`?"), "criteria": {
            "sufficient": "The text describes what the source studies, reports or recommends clearly enough to judge.",
            "insufficient": "The text is missing, a site name, navigation or a fragment too short to judge."}},
        "relationship": {"type": "choice", "instructions": (
            "How does this source relate to `component_to_answer`"
            + (" and its `question_parts`" if inp.components else "") + "? A source that reaches a different or "
            "contradictory conclusion about the same relationship still addresses it. A source that answers one "
            "part of a question with several parts addresses that part."), "criteria": {
            "addresses": "It studies, reports or recommends on the requested relationship for this condition.",
            "addresses_part": "It studies, reports or recommends on one or more parts of the question, not all of them.",
            "related_only": "It is about the same condition or topic but none of the parts asked.",
            "unrelated": "It is about a different subject.",
            "cannot_tell": "The supplied text does not say enough to decide."}},
    }
    for name, value in sorted(inp.qualifiers.items()):
        q[f"qualifier_{name}"] = {"type": "choice", "instructions": (
            f"The question requires {name}: {value}. Does the source concern that {name}?"), "criteria": {
            "matches": f"The source concerns {value} (or a group that includes it).",
            "differs": f"The source concerns a different {name}.",
            "not_stated": f"The text does not state the {name}."}}
    if inp.document_requirement:
        q["document_type"] = {"type": "choice", "instructions": (
            f"The question requires {inp.document_requirement}. Is this source itself that kind of document?"), "criteria": {
            "is_required_type": f"The source is itself {inp.document_requirement}.",
            "other_type": "The source is another kind of document, such as a study or a review of studies.",
            "not_stated": "The text does not show what kind of document it is."}}
    for i, comp in enumerate(inp.components):
        q[f"component_{i}"] = {"type": "choice", "instructions": f"Does the source text contain information about: {comp}?",
                               "criteria": {"addresses": "The text gives information about this.",
                                            "mentions_only": "The text names it without giving information about it.",
                                            "not_in_text": "The text does not cover it."}}
    return {"state": state, "model": model, "questions": q}


def request_digest(body: dict) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def request_bound_usd(body: dict, attempts: int) -> float:
    """Worst case for one request: every attempt billed at the 64k-token maximum
    (the body cannot exceed it; the service rejects larger ones)."""
    return round(MAX_REQUEST_TOKENS * USD_PER_INPUT_TOKEN * attempts, 8)


def well_formed(body: dict, answers: dict) -> str:
    """"" when every asked Choice came back as a dict whose `choice` is one of
    that question's options with a numeric probability; otherwise why not."""
    for name, q in body["questions"].items():
        a = answers.get(name)
        if not isinstance(a, dict):
            return f"answer {name!r} missing or not an object"
        if not isinstance(a.get("choice"), str) or a.get("choice") not in q["criteria"]:
            return f"answer {name!r} choice {a.get('choice')!r} is not an option"
        probs = a.get("probabilities") or {}
        if not isinstance(probs, dict) or not all(isinstance(v, (int, float)) for v in probs.values()):
            return f"answer {name!r} probabilities are not numeric"
    return ""


def verdict(answers: dict, *, threshold: float = 0.5) -> str:
    """Policy over the raw answers (kept separately, so a threshold change
    needs no new call). Unknown stays unknown."""
    def top(name):
        a = answers.get(name) or {}
        if not isinstance(a, dict):
            return None, 0.0
        try:
            return a.get("choice"), float((a.get("probabilities") or {}).get(a.get("choice"), 0.0))
        except (TypeError, ValueError, AttributeError):
            return None, 0.0

    ch, p = top("assessable")
    if ch != "sufficient":
        return "unassessable"
    rel, prel = top("relationship")
    if rel == "cannot_tell" or prel < threshold:
        return "unassessable"
    if rel == "unrelated":
        return "unrelated"
    if rel == "related_only":
        return "related"
    if rel not in ("addresses", "addresses_part"):
        return "unassessable"
    # "addresses_part" counts as relevant: answering one part is useful.
    if any(top(k)[0] == "differs" for k in answers if k.startswith("qualifier_")):
        return "related"
    return "relevant"


class JevHttpClient:
    """POST /v1/systemone through HttpProvider (bounded retries, netbudget)."""

    def __init__(self, transport=None, timeout_s: float = 30.0):
        from wmed.providers.base import HttpProvider

        self._http = HttpProvider("typesafe", transport=transport, min_interval_s=0.05, timeout_s=timeout_s)

    @property
    def attempts(self) -> int:
        return int(getattr(self._http, "max_retries", 2)) + 1

    def send(self, body: dict) -> dict:
        from wmed.safety import require_external_call_allowed

        require_external_call_allowed("typesafe", url=ENDPOINT)
        key = os.environ.get("TYPESAFE_API_KEY", "")
        if not key:
            raise RuntimeError("TYPESAFE_API_KEY is not set")
        from wmed.netbudget import NetworkBudgetRefused

        try:
            resp = self._http.request("POST", ENDPOINT, json=body, headers={"Authorization": f"Bearer {key}"})
        except NetworkBudgetRefused:
            raise  # refused before sending: travels as itself (no key in its message)
        except Exception as exc:  # noqa: BLE001 - never echo the key
            raise RuntimeError(str(exc).replace(key, "<key>")) from None
        finally:
            del key
        return resp.json()

    def close(self):
        self._http.close()


#: Settle outcomes whose amount is a conservative liability (billing unknown), not an observed usage estimate.
UNCERTAIN_OUTCOMES = frozenset({"uncertain", "error", "no_usage", "interrupted"})


@dataclass
class LedgerAccount:
    """One reading of a `Ledger` (all amounts usage-based; provider invoices are never read here)."""

    cap_usd: float
    #: settled at reported usage (published price x reported tokens): an observed usage ESTIMATE
    observed_usd: float = 0.0
    #: settled at the request bound because billing is unknown: a conservative LIABILITY until reconciled
    uncertain_usd: float = 0.0
    #: reserved and never settled (e.g. an interrupted call): still a liability
    open_usd: float = 0.0
    open_ids: list = field(default_factory=list)
    uncertain_ids: list = field(default_factory=list)
    duplicate_settlements: int = 0
    #: "key=value" tag -> committed amount (observed + uncertain + open) for reservations carrying that tag
    by_tag: dict = field(default_factory=dict)

    @property
    def committed_usd(self) -> float:
        return round(self.observed_usd + self.uncertain_usd + self.open_usd, 8)

    @property
    def available_usd(self) -> float:
        return round(self.cap_usd - self.committed_usd, 8)


class Ledger:
    """Reserve before sending, settle after (JSON lines), shared by every process naming the same file.

    `cap_usd` bounds observed + uncertain + open across all of them. The ceiling check and the new
    reservation happen under one exclusive ``flock`` on ``<ledger>.lock`` (the `CampaignLedger` pattern), so
    concurrent processes cannot together reserve past the cap. Reservation ids must be unique (`new_id`).
    A second settlement of an id is recorded as a duplicate and never counted. A possibly billed failure is
    settled with an uncertain outcome at its bound and stays a liability until `reconcile` records the
    amount from a provider usage record; `recover` lists open and uncertain entries and erases nothing.

    Optional `caps` bound tagged sub-totals in the same atomic check, e.g. ``{"service=jev": 2.0,
    "role=context_prep": 0.5}``: a sub-allowance can only narrow the owning ceiling, never add to it.
    """

    def __init__(self, path: Path, cap_usd: float, *, caps: dict[str, float] | None = None,
                 lock_timeout_s: float = 30.0):
        self.path, self.cap = Path(path), cap_usd
        self.caps = dict(caps or {})
        self.lock_path = self.path.with_name(self.path.name + ".lock")
        self.limits_path = self.path.with_name(self.path.name + ".limits.json")
        self.lock_timeout_s = lock_timeout_s
        #: why the effective ceiling is lower than the one requested (set by `_effective_limits`)
        self.limit_note = ""

    @staticmethod
    def new_id(prefix: str) -> str:
        """A reservation id unique across processes and hosts (time_ns alone is not)."""
        import uuid

        return f"{prefix}:{uuid.uuid4().hex}"

    @contextmanager
    def _locked(self):
        import fcntl

        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o644)
        deadline = time.monotonic() + self.lock_timeout_s
        try:
            while True:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError(f"another process holds {self.lock_path} "
                                           f"(waited {self.lock_timeout_s:.0f}s); nothing was reserved") from None
                    time.sleep(0.01)
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)

    def _rows(self):
        if not self.path.is_file():
            return []
        rows = []
        for x in self.path.read_text().splitlines():
            if not x.strip():
                continue
            try:
                rows.append(json.loads(x))
            except ValueError:
                # A torn final line (a writer killed mid-append) is not an entry; every whole row still counts.
                continue
        return rows

    def account(self, rows: list | None = None) -> LedgerAccount:
        rows = self._rows() if rows is None else rows
        acc = LedgerAccount(cap_usd=self.cap)
        reserved: dict[str, dict] = {}
        settled: dict[str, dict] = {}
        reconciled: dict[str, dict] = {}
        for r in rows:
            kind, rid = r.get("kind"), r.get("id")
            if kind == "reserve" and rid not in reserved:
                reserved[rid] = r
            elif kind == "settle":
                if rid in settled:
                    acc.duplicate_settlements += 1
                else:
                    settled[rid] = r
            elif kind == "duplicate_settle":
                acc.duplicate_settlements += 1
            elif kind == "reconcile" and rid in settled:
                reconciled[rid] = r
        for rid in [*reserved, *(i for i in settled if i not in reserved)]:
            res, st = reserved.get(rid) or {}, settled.get(rid)
            tags = {k: v for k, v in (st or {}).items() if k in ("service", "role", "owner") and v}
            tags.update(res.get("tags") or {})
            if st is None:
                amt = float(res.get("reserved_usd", 0.0))
                acc.open_usd += amt
                acc.open_ids.append(rid)
            elif rid in reconciled:
                amt = float(reconciled[rid].get("actual_usd", 0.0))
                acc.observed_usd += amt
            elif st.get("outcome") in UNCERTAIN_OUTCOMES:
                amt = float(st.get("actual_usd", 0.0))
                acc.uncertain_usd += amt
                acc.uncertain_ids.append(rid)
            else:
                amt = float(st.get("actual_usd", 0.0))
                acc.observed_usd += amt
            for k, v in tags.items():
                key = f"{k}={v}"
                acc.by_tag[key] = round(acc.by_tag.get(key, 0.0) + amt, 8)
        acc.observed_usd, acc.uncertain_usd, acc.open_usd = (round(acc.observed_usd, 8), round(acc.uncertain_usd, 8),
                                                             round(acc.open_usd, 8))
        return acc

    def totals(self) -> tuple[float, float]:
        """(settled = observed + uncertain, open)."""
        a = self.account()
        return round(a.observed_usd + a.uncertain_usd, 8), a.open_usd

    def _effective_limits(self) -> tuple[float, dict[str, float]]:
        """Under the lock: the ledger's recorded limits (`<ledger>.limits.json`, written by the first process that
        reserves) and this process's requested ones, combined so that a process can only NARROW them. A process
        asking for a larger ceiling or sub-cap than recorded gets the recorded one; raising a recorded limit is
        an operator edit of that file (an authorization), never a side effect of a caller's argument."""
        rec = {}
        if self.limits_path.is_file():
            try:
                rec = json.loads(self.limits_path.read_text())
            except ValueError as exc:
                raise RuntimeError(f"{self.limits_path} is unreadable; nothing reserved") from exc
        if not rec:
            rec = {"cap_usd": self.cap, "caps": dict(self.caps),
                   "recorded_at": datetime.now(UTC).isoformat(timespec="seconds"),
                   "note": "first reservation's limits; raising them is an operator decision (edit this file)"}
            from wmed.ioutil import atomic_write_text

            atomic_write_text(self.limits_path, json.dumps(rec, indent=1, sort_keys=True))
        cap = min(float(rec.get("cap_usd", self.cap)), self.cap)
        caps = dict(rec.get("caps") or {})
        for k, v in self.caps.items():
            caps[k] = min(float(caps[k]), v) if k in caps else v
        self.limit_note = ("" if cap == self.cap else f"requested ceiling ${self.cap} > recorded ${cap}: recorded applies")
        return cap, caps

    def record_external(self, rid: str, usd: float, *, basis: str, uncertain: bool = False, **tags) -> bool:
        """Book a charge that was incurred OUTSIDE this ledger (e.g. an investigation's own accounting) once,
        with the record it rests on. No pre-send reservation is invented: the row says it was recorded after the
        fact. Idempotent by id."""
        if not basis.strip():
            raise ValueError("an external charge needs its basis (the record it comes from)")
        if not (isinstance(usd, (int, float)) and usd >= 0 and usd == usd):
            raise ValueError("an external charge must be a non-negative amount")
        with self._locked():
            if any(r.get("id") == rid for r in self._rows()):
                return False
            self._append({"kind": "reserve", "id": rid, "reserved_usd": usd, "what": "external charge (after the fact)",
                          "after_the_fact": True, **({"tags": {k: str(v) for k, v in tags.items()}} if tags else {})})
            self._append({"kind": "settle", "id": rid, "actual_usd": usd,
                          "outcome": "uncertain" if uncertain else "ok", "basis": basis, "external": True})
            return True

    def reserve(self, rid: str, usd: float, what: str, **tags) -> bool:
        """Atomically: refuse if the ceiling (or a tagged sub-cap this reservation falls under) would be
        exceeded, else record the reservation. Raises on a reused id."""
        if usd < 0:
            raise ValueError("a reservation cannot be negative")
        tags = {k: str(v) for k, v in tags.items() if v not in (None, "")}
        with self._locked():
            rows = self._rows()
            if any(r.get("id") == rid for r in rows):
                raise ValueError(f"reservation id {rid!r} already exists in {self.path}")
            acc = self.account(rows)
            ceiling, caps = self._effective_limits()
            if acc.committed_usd + usd > ceiling + 1e-12:
                return False
            for key, cap in caps.items():
                k, _, v = key.partition("=")
                if tags.get(k) == v and acc.by_tag.get(key, 0.0) + usd > cap + 1e-12:
                    return False
            self._append({"kind": "reserve", "id": rid, "reserved_usd": usd, "what": what,
                          **({"tags": tags} if tags else {})})
            return True

    def settle(self, rid: str, usd: float, **kw) -> bool:
        """Record the outcome of a reservation once. A repeat is logged as a duplicate and not counted
        (returns False); settling an id that was never reserved raises."""
        with self._locked():
            rows = self._rows()
            if not any(r.get("kind") == "reserve" and r.get("id") == rid for r in rows):
                raise ValueError(f"no reservation {rid!r} in {self.path}")
            if any(r.get("kind") == "settle" and r.get("id") == rid for r in rows):
                self._append({"kind": "duplicate_settle", "id": rid, "ignored_usd": usd, **kw})
                return False
            self._append({"kind": "settle", "id": rid, "actual_usd": usd, **kw})
            return True

    def recover(self, *, settle_open_as_uncertain: bool = False) -> dict:
        """Open and uncertain entries. With `settle_open_as_uncertain`, each open reservation (an interrupted
        call: billing unknown) is settled at its reserved bound as an uncertain liability. Nothing is erased."""
        acc = self.account()
        if settle_open_as_uncertain:
            amounts = {r["id"]: r.get("reserved_usd", 0.0) for r in self._rows() if r.get("kind") == "reserve"}
            for rid in acc.open_ids:
                self.settle(rid, amounts.get(rid, 0.0), outcome="interrupted",
                            note="recovered after interruption: settled at the reserved bound (billing unknown)")
            acc = self.account()
        return {"open_ids": acc.open_ids, "open_usd": acc.open_usd, "uncertain_ids": acc.uncertain_ids,
                "uncertain_usd": acc.uncertain_usd, "observed_usd": acc.observed_usd,
                "committed_usd": acc.committed_usd, "cap_usd": self.cap}

    def reconcile(self, rid: str, usd: float, basis: str) -> bool:
        """Replace an uncertain liability with the amount a provider usage record shows (`basis` names it)."""
        if not basis.strip():
            raise ValueError("a reconciliation needs its basis (the provider record it rests on)")
        with self._locked():
            acc = self.account()
            if rid not in acc.uncertain_ids:
                return False
            self._append({"kind": "reconcile", "id": rid, "actual_usd": usd, "basis": basis})
            return True

    def _append(self, row):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps({**row, "at": datetime.now(UTC).isoformat(timespec="seconds")}) + "\n"
        with self.path.open("a+b") as fh:
            # A writer killed mid-append leaves a torn last line; start on a fresh line so this row is whole.
            fh.seek(0, os.SEEK_END)
            if fh.tell():
                fh.seek(-1, os.SEEK_END)
                if fh.read(1) != b"\n":
                    line = "\n" + line
            fh.write(line.encode())
            fh.flush()
            os.fsync(fh.fileno())


class RelevanceAssessor:
    def __init__(self, cfg: AssessorConfig, *, cache_dir: Path, ledger: Ledger, client=None):
        self.cfg, self.cache_dir, self.ledger = cfg, Path(cache_dir), ledger
        self._client = client
        self.calls = 0
        self.spent = 0.0
        self.records: list[Assessment] = []

    def _get_client(self):
        if self._client is None:
            self._client = JevHttpClient()
        return self._client

    def _cache_path(self, digest: str) -> Path:
        return self.cache_dir / f"{digest[:40]}.json"

    def assess(self, inp: AssessmentInput) -> Assessment:
        body = build_request(inp, self.cfg.model)
        digest = request_digest(body)
        base = dict(identity=inp.identity, request_digest=digest, text_sha256=inp.text_sha256,
                    requested_model=self.cfg.model, assessed_at=datetime.now(UTC).isoformat(timespec="seconds"))
        cp = self._cache_path(digest)
        if cp.is_file():
            try:
                hit = json.loads(cp.read_text())
                if (hit.get("request_digest") == digest and hit.get("returned_model") == self.cfg.model
                        and not well_formed(body, hit.get("answers") or {})):
                    a = Assessment(**{**base, "status": "ok", "answers": hit["answers"], "returned_model": hit["returned_model"],
                                      "input_tokens": hit.get("input_tokens"), "cached": True,
                                      "verdict": verdict(hit["answers"], threshold=self.cfg.relevant_threshold)})
                    self.records.append(a)
                    return a
            except (OSError, ValueError, KeyError, TypeError):
                pass
        if inp.text_kind == "none":
            # Nothing to judge: recorded as such without a call.
            a = Assessment(**base, status="ok", verdict="unassessable", detail="no text supplied; not sent")
            self.records.append(a)
            return a
        client = self._get_client()
        attempts = getattr(client, "attempts", 3)
        bound = request_bound_usd(body, attempts)
        if self.calls >= self.cfg.max_calls_per_run or self.spent + bound > self.cfg.max_usd_per_run:
            return self._fail(base, "run limit reached (calls or $); not sent")
        rid = Ledger.new_id(f"jev:relevance:{digest[:16]}")
        if not self.ledger.reserve(rid, bound, f"jev relevance {inp.identity[:60]}"):
            return self._fail(base, "project ceiling would be exceeded; not sent")
        self.calls += 1
        t = time.monotonic()
        try:
            resp = client.send(body)
        except Exception as exc:  # noqa: BLE001 - recorded; deterministic selection stands
            from wmed import netbudget
            from wmed.safety import EngineeringOfflineViolation

            if isinstance(exc, (netbudget.NetworkBudgetRefused, EngineeringOfflineViolation)) or "is not set" in str(exc):
                # Refused before anything was sent: nothing can have been billed.
                self.ledger.settle(rid, 0.0, outcome="refused_before_send")
                self.calls -= 1
            else:
                # A transport failure may still have been billed: settle at the bound.
                self.ledger.settle(rid, bound, outcome="uncertain", note="transport failure: settled at bound, billing unknown")
                self.spent += bound
            return self._fail(base, f"{type(exc).__name__}: {str(exc)[:160]}")
        latency = round(time.monotonic() - t, 3)
        answers = resp.get("answers") if isinstance(resp, dict) else None
        answers = answers if isinstance(answers, dict) else {}
        returned = str((resp or {}).get("model") or "") if isinstance(resp, dict) else ""
        raw_tokens = ((resp or {}).get("usage") or {}).get("input_tokens") if isinstance(resp, dict) else None
        if not isinstance(raw_tokens, (int, float)) or raw_tokens <= 0:
            # Billing unknown: book the bound, keep the deterministic decision.
            self.ledger.settle(rid, bound, outcome="uncertain", note="usage missing: settled at bound, billing unknown")
            self.spent += bound
            return self._fail(base | {"returned_model": returned, "latency_s": latency}, "malformed: usage missing")
        tokens = int(raw_tokens)
        usd = round(tokens * USD_PER_INPUT_TOKEN, 8)
        self.ledger.settle(rid, usd, outcome="ok", input_tokens=tokens, returned_model=returned)
        self.spent += usd
        problem = well_formed(body, answers) or ("" if returned == self.cfg.model else f"returned model {returned!r}")
        if problem:
            return self._fail(base | {"returned_model": returned, "input_tokens": tokens, "cost_usd": usd, "latency_s": latency},
                              f"malformed: {problem}")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        cp.write_text(json.dumps({"request_digest": digest, "schema": QUESTION_SCHEMA, "requested_model": self.cfg.model,
                                  "returned_model": returned, "answers": answers, "input_tokens": tokens,
                                  "request": body}, sort_keys=True))
        a = Assessment(**{**base, "status": "ok", "answers": answers, "returned_model": returned, "input_tokens": tokens,
                          "cost_usd": usd, "latency_s": latency,
                          "verdict": verdict(answers, threshold=self.cfg.relevant_threshold)})
        self.records.append(a)
        return a

    def _fail(self, base: dict, why: str) -> Assessment:
        a = Assessment(**base, status="unavailable", verdict="unassessed", detail=why)
        self.records.append(a)
        return a


def corpus_advice(candidates: list[Candidate], picks, *, topic, plan, assessor: RelevanceAssessor,
                  states: tuple[str, ...] = ("uncertain_terminology", "uncertain_metadata")) -> dict[str, str]:
    """Assess the deterministic selector's UNCERTAIN corpus candidates (the
    narrow trigger) for relevance to the topic's learning objectives.
    Returns identity -> verdict; every assessment stays in `assessor.records`."""
    from wmed.retrieval.corpus import _identity

    want = {p.identity for p in picks if p.state in states}
    objectives = [q.question for q in (plan.required_questions if plan else []) if q.required]
    question = (f"Is this source about {topic.title} and useful for teaching it? Learning objectives: "
                + "; ".join(objectives[:MAX_COMPONENTS]))
    advice: dict[str, str] = {}
    for c in candidates:
        ident = _identity(c)
        if ident not in want or ident in advice:
            continue
        inp = input_for(c, question=question, component=f"{topic.title} (the topic itself)", components=objectives)
        advice[ident] = assessor.assess(inp).verdict
    return advice


#: How an assessor verdict changes a v2 band (shortlist mode); None = keep the deterministic band.
_BAND_FOR_VERDICT = {"relevant": None, "related": "topic_only", "unrelated": "irrelevant"}


def task_input(task, c: Candidate, *, requirement=None) -> AssessmentInput:
    """Assessor input for an investigation task: the question, its components,
    the explicit qualifiers the task's facets require, and a document type
    only when the task explicitly requires one."""
    from wmed.investigation.search import search_components

    quals = {}
    for g in task.concepts:
        if g.role in ("population", "intervention", "setting") and g.required and g.terms:
            quals[g.role] = " / ".join(g.terms[:4])
    doc = ""
    if requirement is not None and requirement.kind in ("guideline", "specific_source"):
        doc = "a clinical practice guideline, consensus statement or official recommendation" + (
            f" issued by {requirement.issuer}" if requirement.issuer else "")
    comps = [" / ".join(g.terms[:3]) for g in search_components(task)]
    return input_for(c, question=task.question, component=task.question, qualifiers=quals,
                     document_requirement=doc, components=comps)


def shortlist_advice(task, ranked, assessor: RelevanceAssessor, *, k: int = 8, requirement=None) -> dict[int, str]:
    """Assess the top-k of a v2 ranking (one request each). Returns id(ranked
    item) -> verdict for the items assessed."""
    out: dict[int, str] = {}
    for r in ranked[:k]:
        out[id(r)] = assessor.assess(task_input(task, r.candidate, requirement=requirement)).verdict
    return out


def apply_shortlist_advice(ranked, advice: dict[int, str]):
    """A re-banded copy of a v2 ranking: "related"/"unrelated" verdicts demote a
    shortlisted item; "relevant", "unassessable" and "unassessed" keep the
    deterministic band. Order inside bands is unchanged."""
    from wmed.investigation.search import BAND_ORDER

    out = []
    for r in ranked:
        new = _BAND_FOR_VERDICT.get(advice.get(id(r), ""), None)
        if new and BAND_ORDER[new] > BAND_ORDER[r.band]:
            r = r.model_copy(update={"band": new})
        out.append(r)
    return sorted(out, key=lambda r: r.key)


def requirement_advice(task, ranked, assessor: RelevanceAssessor, *, requirement, shortlist: dict[int, str] | None = None,
                       k: int = 8, extra: int = 6) -> set[int]:
    """Explicit source requirement check (guideline / named issuer) before slot
    allocation. Assesses the top-k plus up to `extra` further candidates the
    deterministic rules would consider guidance; returns id(ranked item) of
    those Jev judges BOTH the required document type (p >= threshold) and
    relevant. Unknown, failed or below-threshold answers confirm nothing."""
    from wmed.investigation.search import SELECTABLE_BANDS, guidance_evidence

    if requirement is None or requirement.kind not in ("guideline", "specific_source"):
        return set()
    pool = list(ranked[:k]) + [r for r in ranked[k:] if r.band in SELECTABLE_BANDS and guidance_evidence(r)][:extra]
    confirmed: set[int] = set()
    for r in pool:
        a = assessor.assess(task_input(task, r.candidate, requirement=requirement))
        dt = (a.answers or {}).get("document_type") or {}
        p = float((dt.get("probabilities") or {}).get("is_required_type", 0.0))
        if a.verdict == "relevant" and dt.get("choice") == "is_required_type" and p >= assessor.cfg.relevant_threshold:
            confirmed.add(id(r))
    return confirmed
