"""Print the complete curriculum with local production state and source priorities."""
import argparse
import json
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
def private_state(root, topic):
    directory = root / 'runs' / topic
    pointer = directory / 'request-path'
    if not pointer.exists() or not pointer.read_text().strip():
        return 'private manuscript' if (directory / 'candidate.md').is_file() else 'awaiting chapter'
    request_id = Path(pointer.read_text().strip()).name
    readings = root / 'runs/local-review' / topic / 'readings' / request_id
    outcomes = [json.loads(p.read_bytes())['status'] for p in readings.glob('*/summary.json')]
    if not outcomes:
        return 'awaiting independent checks'
    if any(outcome != 'pass' for outcome in outcomes):
        return 'findings require reconciliation'
    receipts = root / 'runs/local-review' / topic / 'edition-checks' / request_id
    decisions = [json.loads(p.read_bytes())['accepted'] for p in receipts.glob('*.json')]
    if False in decisions:
        return 'release checks require revision'
    return 'ready to stage' if decisions else 'awaiting edition acceptance'


def inventory(root=ROOT):
    editions = json.loads((root/'audit/editions.json').read_bytes())
    topics = yaml.safe_load((root/'curriculum/topics.yaml').read_text())
    for item in topics:
        topic = item['id']
        state = editions.get(topic, {}).get('status')
        if not state:
            state = private_state(root, topic)
        yield {'topic':topic, 'title':item['title'], 'domain':item['domain'],
               'priority':item['priority'], 'state':state, 'expected_sources':item.get('expected_sources',[])}

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--remaining', action='store_true', help='Show topics without a public edition')
    p.add_argument('--json',action='store_true', help='Emit the machine-readable inventory')
    args=p.parse_args()
    rows=list(inventory())
    if args.remaining:
        rows=[r for r in rows if r['state'] not in ('original_publication','needs_physician_review')]
    if args.json:print(json.dumps(rows,indent=2))
    else:
        for r in rows:print(f"{r['topic']:26} {r['state']:33} {r['title']}")
