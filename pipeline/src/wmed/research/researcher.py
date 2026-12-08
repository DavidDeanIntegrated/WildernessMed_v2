"""Sol researcher: frozen evidence corpus -> validated evidence packet (§17).

Context guardrail (spec §30): per-source and total character caps keep routine
Sol calls far below the long-context pricing boundary; truncation is explicit
in the prompt so the model knows material was cut.

The model gets ONE retry: if its packet fails pydantic or cross-validation,
the errors are fed back once. A second failure raises — failure must be safe,
not papered over.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from wmed.costing import StageUsage
from wmed.evidence.extract import extract_source_text
from wmed.evidence.store import EvidenceStore
from wmed.models.evidence import EvidencePacket, research_packet_schema, validate_packet
from wmed.models.topic import Topic
from wmed.prompting import CachePlan, feedback_block


class CorpusEntry(BaseModel):
    retrieval_notice: str | None = None
    source_id: str
    title: str
    text: str
    truncated: bool = False
    #: Table cells paired with the unit their column header declares
    #: (backlog item 2). Kept OUT of ``text`` so nothing can quote it as the
    #: source's own words; rendered under its own label so the model can see
    #: that "0.16" in a "Time (min)" column is 0.16 minutes.
    derived_index: str = ""


class ResearchOutcome(BaseModel):
    packet: EvidencePacket
    usage: list[StageUsage] = Field(default_factory=list)
    sources_used: list[str] = Field(default_factory=list)
    sources_skipped: list[dict] = Field(default_factory=list)
    retried: bool = False


class CorpusBudgetError(RuntimeError):
    """Required evidence did not fit the context budget.

    Backlog item 6. A source dropped by ``max_total_chars`` used to be a line
    in a ``skipped`` list that five of seven callers discarded, so a stage
    could run on a corpus missing the very guideline the topic is about and
    say nothing. When the caller names its required sources, a drop is a
    failure with the numbers needed to act on it, not a silent omission.
    """

    def __init__(self, message: str, *, dropped: list[dict] | None = None) -> None:
        super().__init__(message)
        self.dropped = list(dropped or [])


class ResearchError(RuntimeError):
    """The researcher produced no acceptable packet.

    Like ``WriterError`` (0eb87d3), the failure carries the metered spend and
    the last rejected artifact: a rejected packet still cost two full Sol
    calls, and the ledger has to see them. Before 2026-09-11 this exception
    carried nothing, so every rejected research invocation vanished from the
    accounting (backlog item 19; three topics in a row).
    """

    def __init__(
        self,
        message: str,
        *,
        usage: list[StageUsage] | None = None,
        problems: list[str] | None = None,
        raw: object = None,
        retried: bool = False,
    ) -> None:
        super().__init__(message)
        self.usage = list(usage or [])
        self.problems = list(problems or [])
        self.raw = raw
        self.retried = retried


def corpus_priority(store: EvidenceStore, sid: str, priority_ids: Sequence[str]) -> tuple:
    """Ordering key deciding who gets the context budget FIRST.

    The budget is finite, so whatever sorts last is silently dropped. Ordering
    by source id alphabetically means a tier-1 guideline can lose its place to
    unrelated papers as the corpus grows — this ranks authority instead:
    declared expected sources, then human-ingested full texts (someone
    deliberately obtained them), then everything else.
    """
    for i, pid in enumerate(priority_ids):
        if sid == pid or sid.startswith(f"{pid}-"):
            return (0, i, sid)
    try:
        rec = store.load(sid)
        if any(p.method == "manual" for p in rec.provenance):
            return (1, 0, sid)
    except (OSError, ValueError):
        pass
    return (2, 0, sid)


def build_corpus(
    store: EvidenceStore,
    topic_id: str,
    max_chars_per_source: int,
    max_total_chars: int,
    priority_ids: Sequence[str] = (),
    only_ids: Sequence[str] | None = None,
    required_ids: Sequence[str] = (),
) -> tuple[list[CorpusEntry], list[dict]]:
    """``only_ids`` restricts the corpus to specific sources.

    The gap reviewer uses it to see ONLY newly retrieved evidence: §27 says do
    not re-research the whole topic each round, and re-reading 400k characters
    to judge six new papers would cost more than the judgement is worth.

    ``required_ids`` are sources the caller cannot proceed without. Dropping
    one for budget raises ``CorpusBudgetError`` rather than returning a corpus
    that merely looks complete (item 6). Default empty, so every existing
    caller behaves exactly as before.

    Every entry in the returned ``skipped`` list carries ``chars``,
    ``required`` and a ``reason``, and a truncated source is reported there as
    well as flagged on its entry, so operator output and the durable run
    record can both show what was left out and why.
    """
    from wmed.evidence.admission import full_text_notice

    entries: list[CorpusEntry] = []
    skipped: list[dict] = []
    total = 0
    required = set(required_ids)
    wanted = set(only_ids) if only_ids is not None else None
    ordered = sorted(store.list_ids(), key=lambda s: corpus_priority(store, s, priority_ids))
    for sid in ordered:
        if wanted is not None and sid not in wanted:
            continue
        rec = store.load(sid)
        # An explicitly requested source is included even if its topic tags do
        # not yet mention this topic — gap search may have just added it.
        if wanted is None and topic_id not in rec.metadata.get("topics", []):
            continue
        if rec.content_file is None:
            skipped.append({"source_id": sid, "reason": full_text_notice(rec.metadata) or "no content file",
                            "chars": 0, "required": sid in required})
            continue
        content = (store.dir_for(sid) / rec.content_file).read_bytes()
        extracted = extract_source_text(content, rec.content_file)
        text = extracted.text
        if not text:
            skipped.append({"source_id": sid, "reason": f"no text extractor for {rec.content_file}",
                            "chars": 0, "required": sid in required})
            continue
        full_chars = len(text)
        truncated = full_chars > max_chars_per_source
        text = text[:max_chars_per_source]
        # The derived table index is real context the model reads, so it is
        # charged to the same budget as the text it accompanies. Counting only
        # `text` would silently overrun max_total_chars by however many
        # header-unit pairings the source's tables produce (items 2 and 6).
        derived = "" if truncated else extracted.derived_index
        cost = len(text) + len(derived)
        if total + cost > max_total_chars:
            entry = {
                "source_id": sid,
                "reason": "total context budget reached",
                "chars": full_chars,
                "derived_chars": len(derived),
                "budget_remaining": max(0, max_total_chars - total),
                "required": sid in required,
            }
            skipped.append(entry)
            if sid in required:
                raise CorpusBudgetError(
                    f"required source {sid} ({full_chars:,} chars of text plus {len(derived):,} derived) "
                    f"does not fit the remaining context budget ({max_total_chars - total:,} of "
                    f"{max_total_chars:,} chars). Raise research.max_total_chars, section-extract the "
                    "source, or drop lower-priority sources — do not proceed on a corpus missing it.",
                    dropped=[entry],
                )
            continue
        if truncated:
            skipped.append({
                "source_id": sid,
                "reason": f"truncated to {max_chars_per_source:,} of {full_chars:,} chars by max_chars_per_source",
                "chars": full_chars,
                "kept_chars": len(text),
                "required": sid in required,
                "included": True,
            })
        total += cost
        entries.append(
            CorpusEntry(
                source_id=sid,
                retrieval_notice=full_text_notice(rec.metadata),
                title=str(rec.metadata.get("title", "")),
                text=text,
                truncated=truncated,
                # Only meaningful for text that was not cut: a derived
                # pairing pointing into truncated-away rows would mislead.
                derived_index=derived,
            )
        )
    return entries, skipped


def render_corpus(entries: list[CorpusEntry]) -> str:
    blocks = []
    for e in entries:
        trunc = " [TRUNCATED]" if e.truncated else ""
        if e.retrieval_notice:
            trunc += f" [RETRIEVAL: {e.retrieval_notice}]"
        derived = f"\n{e.derived_index}" if e.derived_index else ""
        blocks.append(
            f"<source id=\"{e.source_id}\">{trunc}\nTitle: {e.title}\n---\n{e.text}{derived}\n</source>"
        )
    return "\n\n".join(blocks)


def _schema() -> dict:
    """Pinned to the fields this stage's prompt actually asks for.

    Structured gaps and mechanistic claims exist on the packet model but are
    produced by dedicated later stages, not smuggled into this one by virtue
    of appearing in the schema.
    """
    return research_packet_schema()


def run_research(
    topic: Topic,
    client,  # OpenAIClient-compatible
    model: str,
    store: EvidenceStore,
    prompt_template: str,
    max_chars_per_source: int = 20_000,
    max_total_chars: int = 300_000,
    max_output_tokens: int = 16_000,
    priority_ids: Sequence[str] = (),
    hard_packet_rules: bool = True,
    observer=None,
    required_ids: Sequence[str] = (),
    cache: CachePlan | None = None,
    protected_ids: Sequence[str] = (),
) -> ResearchOutcome:
    """``hard_packet_rules`` adds the Phase 4 deterministic rules
    (wmed.evidence.packet_rules) to the validation the retry enforces; they
    judge the packet against the same source text the model read."""
    entries, skipped = build_corpus(
        store, topic.id, max_chars_per_source, max_total_chars, priority_ids,
        required_ids=required_ids,
    )
    if not entries:
        # Nothing was sent, so there is nothing to account for.
        raise ResearchError(f"no usable evidence in corpus for topic {topic.id}")
    available = {e.source_id for e in entries}

    instructions = prompt_template.format(
        topic_title=topic.title,
        topic_id=topic.id,
        domain=topic.domain,
        corpus="(corpus is provided in the input)",
    )
    # Cache-friendly order (wmed.prompting): the corpus — identical between a
    # call and its validation retry — comes first; the per-run metadata the
    # packet must echo comes last; retry feedback is appended after that.
    input_text = (
        "## Source corpus\n"
        + render_corpus(entries)
        + "\n\n## Run metadata (copy into the packet)\n"
        f"topic_id: {topic.id}\n"
        f"generated_at: {datetime.now(UTC).isoformat()}\n"
        f"evidence_through: {datetime.now(UTC).date().isoformat()}\n"
    )

    usage_log: list[StageUsage] = []
    feedback = ""
    retried = False
    first_response_id: str | None = None
    for attempt in range(2):
        extra: dict = {}
        if cache is not None:
            # Explicit prompt cache (backlog item 20), the same abstraction
            # the writer uses. The breakpoint sits at the END of the stable
            # evidence context — corpus plus run metadata — and BEFORE the
            # validation feedback, which is the only part that differs
            # between an attempt and its retry. Caching never changes what
            # the model reads: the two blocks concatenate to the same string.
            from wmed.providers.openai import CacheControl

            extra["cache"] = CacheControl(
                key=cache.key,
                mode=cache.mode,
                ttl=cache.ttl,
                breakpoint_after=len(input_text),
                comparison_response_id=first_response_id if attempt else None,
            )
        raw, usage = client.respond_json(
            model=model,
            instructions=instructions,
            input_text=input_text + feedback,
            max_output_tokens=max_output_tokens,
            schema_name="evidence_packet",
            schema=_schema(),
            **extra,
        )
        if attempt == 0:
            first_response_id = getattr(client, "last_response_id", None)
        usage_log.append(usage)
        # Record the round-trip BEFORE validation can reject it (item 19):
        # the money is already spent and the raw answer is the only evidence
        # of what was bought.
        attempt_rec = observer.attempt(usage, outcome="unobserved", raw=raw) if observer else None
        try:
            packet = EvidencePacket.model_validate(raw)
            problems = validate_packet(packet, available)
            if hard_packet_rules and not problems:
                problems = packet_rule_problems(packet, entries, store, protected_ids=protected_ids)
        except ValidationError as exc:
            problems = [str(exc)]
            packet = None
        if observer is not None and attempt_rec is not None:
            observer.update_attempt(
                attempt_rec,
                outcome="ok" if (packet is not None and not problems) else "rejected",
                problems=problems,
            )
        if packet is not None and not problems:
            return ResearchOutcome(
                packet=packet,
                usage=usage_log,
                sources_used=sorted(available),
                sources_skipped=skipped,
                retried=retried,
            )
        if attempt == 0:
            retried = True
            feedback = feedback_block("packet", problems, limit=500)
        else:
            raise ResearchError(
                f"evidence packet failed validation after retry: {problems[:5]}",
                usage=usage_log,
                problems=problems,
                raw=raw,
                retried=retried,
            )
    raise AssertionError("unreachable")


def packet_rule_problems(
    packet: EvidencePacket,
    entries: list[CorpusEntry],
    store: EvidenceStore,
    protected_ids: Sequence[str] = (),
) -> list[str]:
    """Hard findings of the deterministic packet rules, phrased as feedback.
    Uses the corpus text the model actually read (already capped) and the
    store's metadata; soft warnings and insufficient-text diagnostics are not
    problems and are not returned."""
    from wmed.evidence.packet_rules import check_packet

    texts = {e.source_id: e.text for e in entries}
    derived = {e.source_id: e.derived_index for e in entries if e.derived_index}
    metadata = {}
    for sid in {s.source_id for s in packet.sources}:
        try:
            metadata[sid] = store.load(sid).metadata
        except (OSError, ValueError):
            continue
    return check_packet(
        packet, texts, metadata, derived_texts=derived, protected_ids=protected_ids
    ).problems


def load_prompt(prompts_dir: Path, name: str) -> str:
    return (prompts_dir / name).read_text(encoding="utf-8")
