"""Print the complete curriculum with local production state and source priorities."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/src'))
from wmed.review.local import paired_review_holds


def private_state(root, topic):
    directory = root / 'runs' / topic
    pointer = directory / 'request-path'
    if not pointer.exists() or not pointer.read_text().strip():
        return 'private manuscript' if (directory / 'candidate.md').is_file() else 'awaiting chapter'
    request_id = Path(pointer.read_text().strip()).name
    readings = root / 'runs/local-review' / topic / 'readings' / request_id
    outcomes = list(readings.glob('*/summary.json'))
    if not outcomes:
        return 'awaiting independent checks'
    receipts = root / 'runs/local-review' / topic / 'edition-checks' / request_id
    pending = False
    for path in outcomes:
        summary = json.loads(path.read_bytes())
        if summary.get('request') != request_id or paired_review_holds(summary):
            return 'findings require reconciliation'
        receipt = receipts / (path.parent.name + '.json')
        if not receipt.is_file():
            pending = True
            continue
        decision = json.loads(receipt.read_bytes())
        if (decision.get('topic_id') != topic or decision.get('accepted') is not True
                or decision.get('blockers') != [] or decision.get('not_evaluated') != []):
            return 'release checks require revision'
    return 'awaiting edition acceptance' if pending else 'ready to stage'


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

def reading_list(root=ROOT):
    """Only link a private preview that belongs to the current frozen request."""
    runs = root / 'runs'
    editions = json.loads((root/'audit/editions.json').read_bytes())
    rows = list(inventory(root))
    public = sum(r['topic'] in editions for r in rows)
    lines = ['# Wilderness Medicine OS physician reading list', '',
             f'{public} of {len(rows)} chapters are public. '
             'Private drafts may contain unresolved clinical findings. '
             'Open the decision notes to see the questions for physician review, '
             'the responsible clinician and the interim action from the chapter.', '']
    labels = {'gi': 'Gastrointestinal', 'hent': 'Head, eyes, nose and throat',
              'ortho': 'Orthopedics', 'sar': 'Search and rescue'}
    for domain in sorted({r['domain'] for r in rows}):
        lines.extend(['## ' + labels.get(domain, domain.capitalize()), ''])
        for row in rows:
            if row['domain'] != domain:
                continue
            topic = row['topic']
            title = row['title']
            if topic in editions:
                link = '../docs/topics/' + topic + '/index.html'
                if row['state'] == 'original_publication':
                    state = 'Original publication'
                else:
                    state = 'Published · Needs physician review'
                    if editions[topic].get('physician_questions'):
                        state += f' · [Decision notes](../audit/{topic}/comparisons.json)'
            else:
                state = 'Private draft · ' + row['state']
                pointer = runs / topic / 'preview-path'
                request = runs / topic / 'request-path'
                link = None
                if pointer.is_file() and request.is_file():
                    preview = Path(pointer.read_text().strip()).resolve()
                    frozen = Path(request.read_text().strip()).name
                    folder = (runs/'local-review'/topic/'previews'/frozen).resolve()
                    if (frozen and preview.is_file() and preview.name == 'preview.html'
                            and preview.is_relative_to(folder) and preview.is_relative_to(runs.resolve())):
                        link = preview.relative_to(runs.resolve()).as_posix()
            text = f'[{title}]({link})' if link else title
            lines.append(f'- {text} — {state}')
        lines.append('')
    return '\n'.join(lines)


def save_list(root=ROOT):
    runs = root / 'runs'
    runs.mkdir(exist_ok=True)
    output = runs / 'Physician reading list.md'
    data = reading_list(root)
    with tempfile.NamedTemporaryFile('w', dir=runs, delete=False, encoding='utf-8') as f:
        f.write(data)
    os.replace(f.name, output)
    return output


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--remaining', action='store_true', help='Show topics without a public edition')
    p.add_argument('--json',action='store_true', help='Emit the machine-readable inventory')
    p.add_argument('--reading-list',action='store_true',help='Refresh the private physician reading list for the full curriculum')
    args=p.parse_args()
    if args.reading_list:
        if args.remaining or args.json:
            p.error('--reading-list writes the full private inventory and takes no filters')
        print(save_list())
        sys.exit(0)
    rows=list(inventory())
    if args.remaining:
        rows=[r for r in rows if r['state'] not in ('original_publication','needs_physician_review')]
    if args.json:print(json.dumps(rows,indent=2))
    else:
        for r in rows:print(f"{r['topic']:26} {r['state']:33} {r['title']}")
