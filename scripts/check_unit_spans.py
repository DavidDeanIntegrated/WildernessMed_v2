"""Apply the original contract-unit span check to a reader's own worksheet."""
import argparse
import json
from pathlib import Path

from wmed.models.evidence import EvidencePacket
from wmed.verification.support import DraftIndex, check_pass_support
from wmed.verification.unit_cache import section_digests
from wmed.verification.units import UnitDisposition, VerificationUnit


def check(handoff, response):
    packet = EvidencePacket.model_validate_json((handoff / 'packet.json').read_bytes())
    meta = json.loads((handoff / 'review.json').read_bytes())
    units = {u.unit_id: u for u in map(VerificationUnit.model_validate, meta['units'])}
    markdown = (handoff / 'candidate.md').read_text()
    draft = DraftIndex.build(markdown)
    sections = section_digests(markdown)
    claim_ids = ({c.id for c in packet.claims} | {c.claim_id for c in packet.numeric_claims}
                 | {c.id for c in packet.mechanistic_claims})
    answer = json.loads(response.read_bytes())
    worksheet = json.loads((handoff / 'worksheet.json').read_bytes())
    if answer['request'] != worksheet['request']:
        raise ValueError('The review and worksheet identify different requests')
    errors = []
    for raw in answer['verification'].get('unit_dispositions', []):
        item = UnitDisposition.model_validate(raw)
        unit = units[item.unit_id]
        if item.state.value == 'pass' and unit.kind.value != 'attention':
            verdict = check_pass_support(unit, item, draft, sections, claim_ids)
            if not verdict.valid:
                errors.append((item.unit_id, verdict.category, verdict.reason))
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('handoff', type=Path)
    parser.add_argument('response', type=Path)
    args = parser.parse_args()
    problems = check(args.handoff, args.response)
    for unit_id, category, reason in problems:
        print(f'{unit_id} [{category}] {reason}')
    print(f'{len(problems)} rejected support spans. Final release also checks completeness and clinical findings.')
    raise SystemExit(bool(problems))
