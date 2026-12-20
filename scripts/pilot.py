"""Private pilot policy, event records and reporting. No publication authority."""
import csv
import json
import re
import time
import uuid
from pathlib import Path
from collections import Counter
from wmed.ioutil import atomic_write_text

ACTIONS = {
    'error': 'correct and retest', 'source': 'retrieve original or narrow claim',
    'conflict': 'compare populations and resolve conditionally',
    'repeat': 'recheck evidence, prior decision and new harm',
    'editorial': 'batch edits', 'scope': 'cross-reference or defer',
    'judgment': 'document inference and exceptions',
    'uncertainty': 'support interim action or hold',
    'policy': 'name physician owner and interim action',
}
SEVERITIES = {'critical','major','minor','editorial','judgment','uncertainty','policy'}


def route(row):
    if row['severity'] not in SEVERITIES or type(row['unsafe']) is not bool:
        raise ValueError('Classify clinical impact')
    return 'hold and correct' if row['unsafe'] else ACTIONS[row['kind']]


def assessment(findings, rows):
    if len(findings) != len(rows):
        return False
    return all(row['finding'] == finding and row['action'] == route(row)
               and row['response'].strip() and row['evidence'].strip()
               for finding,row in zip(findings,rows))


def register(state, topic, packet, ids):
    import hashlib
    result = {}
    for path in (state/'decisions').glob('*.json'):
        record = json.loads(path.read_bytes())
        if topic not in record['chapters']:
            continue
        key = record['id']
        if key in result or key != path.stem:
            raise ValueError('Duplicate or misplaced decision')
        result[key] = record
    for key in ids:
        rec = result[key]
        for field in ('question population setting alternatives facts physiology preferred '
                      'exceptions certainty verification physician locators').split():
            if not isinstance(rec[field],str) or not rec[field].strip():
                raise ValueError(field)
        if rec['evidence_date'] != packet['evidence_through']:
            raise ValueError('Revisit decision date')
        sources = {s['source_id']:s for s in packet['sources']}
        if not rec['sources'] or any(sources.get(s['source_id']) != s for s in rec['sources']):
            raise ValueError('Revisit source version')
        if hashlib.sha256((state/'decisions'/f'{key}.json').read_bytes()).hexdigest() != ids[key]:
            raise ValueError('Decision changed')
    return result


def metrics(log):
    text = log.read_text(errors='replace') if log.exists() else ''
    totals = re.findall(r'(?m)^tokens used\n([\d,]+)$',text)
    data = {'cli_tokens':int(totals[-1].replace(',','')) if totals else None,
            'limited':bool(re.search(r'(?im)^.*ERROR:.*(?:usage limit|rate limit|quota exceeded)',text))}
    for line in text.splitlines():
        if line.startswith('{"type":"turn.completed"'):
            for k,v in json.loads(line).get('usage',{}).items():
                if k in ('input_tokens','output_tokens','cached_input_tokens'):
                    data[k] = data.get(k,0)+v
    return data


def track(directory, role, worker, run):
    directory.mkdir(exist_ok=True,parents=True)
    path = directory/(uuid.uuid4().hex+'.json')
    start = time.time()
    event = dict(worker=str(worker),role=role,stage='final',started=start,status='running',
                 topic=directory.parent.parent.name, request=directory.parent.name,
                 revision=worker.parent.parent.name)
    def flush():
        atomic_write_text(path,json.dumps(event,indent=2))
    flush()
    try:
        run()
        event['status']='validated'
    except BaseException:
        event['status']='interrupted or failed'
        raise
    finally:
        event.update(metrics(Path(worker)/'execution.log'),seconds=time.time()-start)
        if event['limited'] and event['status']!='validated':
            event['status']='usage limit'
        flush()


def dashboard(state, topics, inventory):
    rows=list(inventory())
    editions=json.loads((state.parents[1]/'audit/editions.json').read_bytes())
    print(f'{len(editions)}/{len(rows)} public, {len(rows)-len(editions)} remaining')
    with (state.parent/'Usage by chapter.csv').open() as f:
        baseline={r[0]:int(r[4]) for r in list(csv.reader(f))[1:]}
    failures=Counter()
    for stem,(topic,start) in topics.items():
        events=[json.loads(p.read_bytes()) for p in (state/topic).glob('*/events/*.json')]
        cost=sum(e.get('cli_tokens') or 0 for e in events)
        missing=sum(e.get('cli_tokens') is None for e in events)
        for e in events:
            if e['status']!='validated':
                failures[e['role'],e['status']]+=e.get('cli_tokens') or 0
        status=next(r['state'] for r in rows if r['topic']==topic)
        findings=[json.loads(p.read_bytes()) for p in (state/topic).glob('*/findings.json')]
        print(topic,status,'historical CLI',baseline[stem], 'final CLI',cost if events and not missing else 'unknown',
              'missing',missing,'attempts',dict(Counter(e['status'] for e in events)),
              'rounds',len(findings),'cumulative objections',sum(len(f['objections']) for f in findings))
    print('Failed CLI totals by role and status (missing excluded)',failures.most_common())
    print('CLI totals are proxies. Cached input is part of input. Subscription usage unavailable.')


def recover(directory):
    """Call only under the coordinator lock. Never mark a worker as validated here."""
    for path in directory.glob('*.json'):
        event=json.loads(path.read_bytes())
        if event['status']=='running':
            log=Path(event['worker'])/'execution.log'
            event.update(metrics(log),status='interrupted')
            if event['limited']:
                event['status']='usage limit'
            atomic_write_text(path,json.dumps(event,indent=2))


def comparisons(primary,independent,prior):
    from difflib import get_close_matches
    rows=[]
    for role,items in [('primary',primary['verification']['issues']),('independent',independent['rows'])]:
        for item in items:
            if role=='independent' and item['outcome']=='supported':
                continue
            reason=item['description'] if role=='primary' else item['reason']
            match=get_close_matches(reason.casefold(),[s.casefold() for s in prior],n=1,cutoff=.68)
            rows.append(dict(role=role,id=item.get('issue_id',item.get('id')),
                             severity=item.get('severity','requires classification'),
                             category=item.get('finding_class',item.get('outcome')),
                             reason=reason,possible_repeat=bool(match)))
    return rows
