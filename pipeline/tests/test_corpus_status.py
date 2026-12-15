"""The local list must not mix verdicts or previews from separate readings."""
import json
from pathlib import Path

import pytest


@pytest.fixture
def private(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / 'scripts'))
    import corpus_status as status
    for d in ['curriculum', 'audit', 'runs/demo']:
        (tmp_path/d).mkdir(parents=True)
    (tmp_path/'audit/editions.json').write_text('{}')
    (tmp_path/'curriculum/topics.yaml').write_text(
        '- {id: demo, domain: sar, priority: high, title: Example}')
    (tmp_path/'runs/demo/request-path').write_text('requests/current')
    d = tmp_path/'runs/local-review/demo'
    r = d/'readings/current/read1'
    r.mkdir(parents=True)
    summary = dict(request='current', status='pass', open_challenges=[],
                   open_instruction_ids=[], unreviewed_sections=[])
    (r/'summary.json').write_text(json.dumps(summary))
    (d/'edition-checks/current').mkdir(parents=True)
    return status, tmp_path, d


def test_receipt_must_match_reading_and_every_section_must_be_closed(private):
    status, root, d = private
    receipt = d/'edition-checks/current/old.json'
    receipt.write_text(json.dumps(dict(topic_id='demo', accepted=True, blockers=[], not_evaluated=[])))
    assert status.private_state(root, 'demo') == 'awaiting edition acceptance'
    receipt.rename(receipt.with_name('read1.json'))
    assert status.private_state(root, 'demo') == 'ready to stage'
    path = d/'readings/current/read1/summary.json'
    summary = json.loads(path.read_bytes())
    summary['open_challenges'] = ['S09']
    path.write_text(json.dumps(summary))
    assert status.private_state(root, 'demo') == 'findings require reconciliation'


def test_changing_request_invalidates_preview_and_receipt(private):
    status, root, d = private
    page = d/'previews/current/preview1/preview.html'
    page.parent.mkdir(parents=True)
    page.touch()
    (root/'runs/demo/preview-path').write_text(str(page))
    assert 'previews/current/' in status.save_list(root).read_text()
    (root/'runs/demo/request-path').write_text('requests/changed')
    result = status.save_list(root).read_text()
    assert 'Example' in result and 'Private draft' in result
    assert 'previews/current/' not in result
    assert 'awaiting independent checks' in result
