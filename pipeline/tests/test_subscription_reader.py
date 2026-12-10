"""The optional Codex CLI dispatcher must fail closed on billing and incomplete reads."""
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

from wmed.review.local import encode, digest
from wmed.review.instruction_check import identity


@pytest.fixture
def cli(tmp_path, monkeypatch):
    scripts = Path(__file__).resolve().parents[2] / 'scripts'
    monkeypatch.syspath_prepend(str(scripts))
    spec = importlib.util.spec_from_file_location('read_with_codex', scripts / 'read_with_codex.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, 'ROOT', tmp_path)
    handoff = tmp_path / 'runs' / 'revision' / 'independent'
    handoff.mkdir(parents=True)
    payload = {k: b'fixture' for k in module.INSTRUCTION_FILES - {'identity.txt'}}
    payload['identity.txt'] = (identity(payload) + '\n').encode()
    for name, data in payload.items():
        (handoff / name).write_bytes(data)
    (handoff / 'hashes.json').write_bytes(encode({name: digest(data) for name, data in payload.items()}))
    return module, handoff


def test_api_login_cannot_dispatch_reader(cli, monkeypatch):
    module, handoff = cli
    def login_only(command, **kwargs):
        assert command == ['codex', 'login', 'status']
        return subprocess.CompletedProcess(command, 0, '', 'Logged in using an API key')
    monkeypatch.setattr(module.subprocess, 'run', login_only)
    with pytest.raises(ValueError, match='ChatGPT login'):
        module.read(handoff)
    assert not (handoff / 'response.json').exists()


def test_failed_cli_cannot_install_partial_response(cli, monkeypatch):
    module, handoff = cli
    monkeypatch.setenv('OPENAI_API_KEY', 'test-placeholder')
    def mock_cli(command, **kwargs):
        assert 'OPENAI_API_KEY' not in kwargs['env']
        if 'login' in command:
            return subprocess.CompletedProcess(command, 0, '', 'Logged in using ChatGPT')
        assert '--ephemeral' in command and 'forced_login_method="chatgpt"' in command
        work = Path(kwargs['cwd'])
        assert {p.name for p in work.iterdir()} == module.INSTRUCTION_FILES | {'hashes.json'}
        (work / 'response.json').write_text(json.dumps({'incomplete': True}))
        return subprocess.CompletedProcess(command, 1)
    monkeypatch.setattr(module.subprocess, 'run', mock_cli)
    with pytest.raises(ValueError, match='Codex returned 1'):
        module.read(handoff)
    assert not (handoff / 'response.json').exists()
    assert len(list(handoff.parent.glob('reader-attempts/*/response.json'))) == 1
