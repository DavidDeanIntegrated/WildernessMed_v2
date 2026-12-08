"""Deterministic evidence-tier policy check (spec §11).

The researcher assigns each packet source a free-text ``type`` and an
``evidence_tier``. This module checks each assignment against the configured
keyword policy: the strongest (lowest-numbered) tier any matched keyword
justifies is the strongest tier the source may claim. Over-claimed tiers are
DOWNGRADED to the justified floor — code may weaken an evidence claim, never
strengthen one. A source matching several keywords gets the most generous of
them (e.g. "guideline landing page" may claim tier 1); content quality beyond
that is the verifier's job, not a string match's.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

from wmed.ioutil import read_yaml
from wmed.models.evidence import EvidencePacket


class TierPolicy(BaseModel):
    keyword_min_tier: dict[str, int] = Field(default_factory=dict)
    default_min_tier: int = 3


class TierAdjustment(BaseModel):
    source_id: str
    type: str
    claimed_tier: int
    justified_tier: int


def load_policy(config_dir: Path) -> TierPolicy:
    f = config_dir / "evidence-policy.yaml"
    if not f.is_file():
        return TierPolicy()
    return TierPolicy.model_validate(read_yaml(f) or {})


def justified_min_tier(source_type: str, policy: TierPolicy) -> int:
    lowered = source_type.lower()
    matched = [t for kw, t in policy.keyword_min_tier.items() if kw.lower() in lowered]
    return min(matched) if matched else policy.default_min_tier


def apply_tier_policy(
    packet: EvidencePacket, policy: TierPolicy
) -> tuple[EvidencePacket, list[TierAdjustment]]:
    """Return the packet with over-claimed tiers downgraded, plus the record
    of every downgrade made. The input packet is not mutated."""
    adjustments: list[TierAdjustment] = []
    new_sources = []
    for src in packet.sources:
        floor = justified_min_tier(src.type, policy)
        if src.evidence_tier < floor:
            adjustments.append(
                TierAdjustment(
                    source_id=src.source_id,
                    type=src.type,
                    claimed_tier=src.evidence_tier,
                    justified_tier=floor,
                )
            )
            src = src.model_copy(update={"evidence_tier": floor})
        new_sources.append(src)
    if not adjustments:
        return packet, []
    return packet.model_copy(update={"sources": new_sources}), adjustments
