"""Which evidence packet a stage reads, and the relevance-aware corpus built
from it (moved out of `wmed.cli`, #122: domain code imported these from the
CLI). The CLI calls these at call time, so a test patches one place."""

from __future__ import annotations

import json
from pathlib import Path

from wmed.paths import RepoPaths


def _display_path(path: Path, root: Path) -> str:
    """Repo-relative display form, degrading to the absolute path."""
    try:
        return str(path.resolve().relative_to(root))
    except ValueError:
        return str(path)


def latest_run_file(paths: RepoPaths, topic_id: str, name: str) -> Path | None:
    runs = sorted(paths.runs.glob(f"*-{topic_id}/{name}"))
    return runs[-1] if runs else None


def resolve_packet(paths: RepoPaths, topic_id: str, explicit: Path | None = None) -> Path | None:
    """Which evidence packet a post-research stage must read.

    THREE RULES, in order, and the order is the whole point.

    EXPLICIT WINS. An operator who names a packet is making a decision, and no
    default may quietly override it — not even to "upgrade" a base packet to a
    frozen one.

    A FROZEN PACKET BEATS THE BASE ONE. `close-gaps` freezes
    `final-evidence-packet.json` only once deterministic coverage says the
    chapter can explain what its contract promises, and that packet is what the
    writer is allowed to know. Falling back to the pre-closure `evidence.json`
    while a frozen packet sits beside it discards every claim closure added.

    THE BASE PACKET ONLY WHEN NOTHING IS FROZEN — the legitimate pre-freeze
    case, which is how a topic reaches a first draft at all.

    Six commands already did exactly this inline while `draft`, `verify` and
    `revise` read the base packet unconditionally, so an orchestrated run could
    close gaps, freeze an enriched packet, then write and verify the chapter
    from the packet closure had superseded and gate publication against the
    other one. Live consequence on pit-viper: 16 of 31 citations in a chapter
    written from the frozen packet did not resolve against the base packet, and
    the verifier reported them as fabricated.

    Nothing here reads topic state. Which evidence an artifact is judged
    against is a fact about the artifact, not about where the topic sits in its
    lifecycle.
    """
    if explicit is not None:
        return explicit
    finals = sorted(paths.runs.glob(f"*-{topic_id}/final-evidence-packet.json"))
    return finals[-1] if finals else latest_run_file(paths, topic_id, "evidence.json")


def registry_priority_ids(cur, topic_id: str) -> list[str]:
    """The topic's priority sources, as the REGISTRY names them."""
    topic = cur.topics[topic_id]
    ordered = list(topic.expected_sources)
    mapped = [
        s for s in cur.sources.values() if topic_id in s.topics and s.id not in ordered
    ]
    ordered.extend(s.id for s in sorted(mapped, key=lambda s: (s.authority_tier, s.id)))
    return ordered


def store_metadata(store, sid: str) -> dict:
    try:
        return dict(store.load(sid).metadata)
    except (OSError, ValueError):
        return {}


def priority_ids(cur, topic_id: str, store=None) -> list[str]:
    """Sources that must get the context budget first: the topic's declared
    expected sources, then registry sources mapped to it by authority tier.
    Without this, a growing corpus can push a tier-1 guideline out of the
    budget purely on alphabetical order.

    With a ``store``, each registry id is also resolved to the ids the source
    is actually STORED under (backlog item 7). The store is dominated by
    DOI-minted ids, and matching a registry id only by itself or a
    ``-fulltext`` suffix meant a declared tier-1 guideline held no priority at
    all — the exact way the budget kept losing the guideline the topic is
    about."""
    registry = registry_priority_ids(cur, topic_id)
    if store is None:
        return registry
    from wmed.evidence.registry_ids import resolve_priority_ids

    stored = {sid: store_metadata(store, sid) for sid in store.list_ids()}
    resolved, _ = resolve_priority_ids(registry, cur.sources, stored)
    return resolved


def pinned_passages(paths: RepoPaths, topic_id: str) -> list[dict]:
    """Reviewed passages an investigation pinned so a claim's support reaches
    the request (`knowledge/investigation/<topic>/pinned-passages.json`).
    Absent file: no pins, and the corpus bytes are exactly what they were."""
    f = paths.knowledge / "investigation" / topic_id / "pinned-passages.json"
    return json.loads(f.read_text()) if f.is_file() else []


def relevant_corpus(paths: RepoPaths, cfg, cur, topic_id: str, packet_file: Path | None = None,
                     extra_pins: list[dict] | None = None, *, complete_packet: bool = False):
    """The Phase 4 relevance-aware corpus for a topic's packet (offline).

    Returns (RelevantCorpus, packet, artifact, texts). Tier 1 = current
    guideline(s) per lineage plus the topic's declared expected sources;
    tier 2 = packet-cited; tier 3 = the remaining topic-tagged sources in the
    legacy priority order."""
    import hashlib

    from wmed.evidence.corpus_policy import (
        CorpusPolicyConfig,
        assign_tiers,
        core_authority_ids,
        plan_corpus,
    )
    from wmed.evidence.excerpts import (
        WindowConfig,
        extractor_label,
        load_derived_indexes,
        load_source_texts,
        map_packet,
    )
    from wmed.evidence.store import EvidenceStore
    from wmed.models.evidence import EvidencePacket
    from wmed.research.researcher import corpus_priority

    store = EvidenceStore(paths.evidence)
    published = paths.knowledge / "published" / topic_id / "evidence-packet.json"
    packet_file = packet_file or (published if published.is_file() else resolve_packet(paths, topic_id, None))
    if packet_file is None or not packet_file.is_file():
        raise FileNotFoundError(f"no evidence packet for {topic_id}")
    raw = packet_file.read_bytes()
    packet = EvidencePacket.model_validate_json(raw)
    topic_ids = [s for s in store.list_ids() if topic_id in (store.load(s).metadata.get("topics") or [])]
    ids = sorted({*topic_ids, *(s.source_id for s in packet.sources)})
    texts, meta = load_source_texts(store, ids)
    metadata = {sid: store.load(sid).metadata for sid in ids if store.exists(sid)}
    art = map_packet(packet, texts, packet_file=_display_path(packet_file, paths.root), packet_sha256=hashlib.sha256(raw).hexdigest(),
                     window=WindowConfig(), source_meta=meta, corpus_cap=cfg.research.max_chars_per_source, extractor=extractor_label())
    current = core_authority_ids(packet, metadata, cur)
    tiers = assign_tiers(packet, current, [], topic_ids)
    priority = priority_ids(cur, topic_id, store) if cur is not None and topic_id in cur.topics else ()
    order = sorted((s for s in ids if tiers.get(s) is not None), key=lambda s: corpus_priority(store, s, priority))
    titles = {sid: str(metadata.get(sid, {}).get("title") or "") for sid in ids}
    policy = CorpusPolicyConfig(per_source_cap=cfg.research.max_chars_per_source, total_cap=cfg.research.max_total_chars,
                                tier1_cap=cfg.research.tier1_cap)
    # The derived table header-unit index travels with the corpus so the
    # writer and verifier read the same table facts the researcher did
    # (item 2); its bytes are charged to the same budget (item 6).
    corpus = plan_corpus(
        packet, art, texts, titles, tiers, policy, tier3_order=order,
        derived=load_derived_indexes(store, ids),
        complete_packet=complete_packet,
        pinned=[*pinned_passages(paths, topic_id), *(extra_pins or [])],
    )
    return corpus, packet, art, texts
