"""Print a public-safe index of frozen revisions for a published, checked edition."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from check_editions import ROOT
from wmed.review.instruction_check import identity as instruction_identity
from wmed.review.local import FILES, encode


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def history(topic, revisions, root=ROOT):
    edition = read(root / 'audit/editions.json')[topic]
    if edition['status'] != 'needs_physician_review':
        raise ValueError('Revision history requires an independently checked edition.')
    result = []
    versions = [p for p in revisions.iterdir() if p.is_dir() and re.fullmatch(r'v[0-9]+', p.name)]
    for version in sorted(versions, key=lambda p: int(p.name[1:])):
        primary = version / 'primary'
        independent = version / 'independent'
        if read(primary / 'review.json')['topic'] != topic:
            raise ValueError(f'{version.name}: worksheet is for another chapter')
        request = read(primary / 'worksheet.json')['request']
        candidate = digest(primary / 'candidate.md')
        fixed_hashes = read(primary / 'hashes.json')
        if set(fixed_hashes) != FILES or hashlib.sha256(encode(fixed_hashes)).hexdigest() != request:
            raise ValueError(f'{version.name}: invalid primary request identity')
        for name, expected in fixed_hashes.items():
            if digest(primary / name) != expected:
                raise ValueError(f'{version.name}: changed frozen input {name}')
        materials = {name: (independent / name).read_bytes()
                     for name in ('candidate.md', 'packet.json', 'corpus.txt', 'instructions.md')}
        for name in ('candidate.md', 'packet.json', 'corpus.txt'):
            if hashlib.sha256(materials[name]).hexdigest() != fixed_hashes[name]:
                raise ValueError(f'{version.name}: the two readers received different {name}')
        exact_id = instruction_identity(materials)
        if exact_id != (independent / 'identity.txt').read_text().strip():
            raise ValueError(f'{version.name}: invalid independent request identity')
        row = dict(revision=version.name, request=request, manuscript_sha256=candidate,
                   published_version=edition['request'] == request and edition['manuscript_sha256'] == candidate)
        for role, handoff, identity in [('primary', primary, request), ('independent', independent, exact_id)]:
            path = handoff / 'response.json'
            if not path.is_file():
                row[role] = None
                continue
            answer = read(path)
            if answer['request'] != identity:
                raise ValueError(f'{version.name}: reader returned a different request')
            checks = answer['challenges'] if role == 'primary' else answer['rows']
            review = dict(response_sha256=digest(path), comparisons=len(checks))
            if role == 'primary':
                verification = answer['verification']
                review['verdict'] = verification['verdict']
                review['findings'] = [{k: issue[k] for k in ('issue_id', 'severity', 'finding_class', 'location') if k in issue}
                                      for issue in verification.get('issues', [])]
            else:
                review['open_instructions'] = [dict(id=r['id'], outcome=r['outcome'], candidate_quote=r['candidate_quote'])
                                               for r in checks if r['outcome'] != 'supported']
            row[role] = review
        result.append(row)
    if not any(r['published_version'] for r in result):
        raise ValueError('The edition in the register is missing from the supplied revisions.')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('topic')
    parser.add_argument('revisions', type=Path)
    args = parser.parse_args()
    print(json.dumps(history(args.topic, args.revisions), ensure_ascii=False, indent=2))
