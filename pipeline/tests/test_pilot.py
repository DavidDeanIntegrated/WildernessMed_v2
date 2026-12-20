import json
from pathlib import Path

import pytest


@pytest.fixture
def policy(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
    import pilot

    return pilot


@pytest.mark.parametrize(
    "kind,severity,unsafe,expected",
    [
        ("error", "major", True, "hold"),
        ("judgment", "judgment", False, "document"),
        ("conflict", "uncertainty", False, "compare"),
        ("repeat", "minor", False, "recheck"),
        ("repeat", "critical", True, "hold"),
        ("scope", "editorial", False, "cross-reference"),
        ("policy", "policy", False, "name physician"),
    ],
)
def test_reassessment(policy, kind, severity, unsafe, expected):
    row = {
        "kind": kind,
        "severity": severity,
        "unsafe": unsafe,
        "finding": ["x", "detail"],
        "evidence": "edition and location",
        "response": "resolution",
    }
    row["action"] = policy.route(row)
    assert row["action"].startswith(expected)
    assert policy.assessment([row["finding"]], [row])
    assert not policy.assessment([row["finding"]], [])
    assert not policy.assessment([row["finding"]], [dict(row, evidence="")])


def test_interrupted_attempt(policy, tmp_path):
    worker = tmp_path / "v1" / "reader-attempts" / "primary-1"
    worker.mkdir(parents=True)
    (worker / "execution.log").write_text("ERROR: usage limit\ntokens used\n1,231\n")
    events = tmp_path / "topic" / "request" / "events"
    with pytest.raises(KeyboardInterrupt):
        policy.track(events, "primary", worker, lambda: (_ for _ in ()).throw(KeyboardInterrupt()))
    data = json.loads(next(events.glob("*.json")).read_text())
    assert data["status"] == "usage limit" and data["cli_tokens"] == 1231
    assert policy.metrics(tmp_path / "missing")["cli_tokens"] is None


@pytest.mark.parametrize(
    "change", ["SBP < 90", "SBP <= 90", "card without exception", "dose twice daily"]
)
def test_changed_instruction(policy, change):
    import staged_review as review

    def packet(text):
        return {"claims": [{"id": "A", "claim": text}]}

    assert review.compare(packet("SBP < 90"), packet(change)) == (
        [] if change == "SBP < 90" else ["A"]
    )


@pytest.mark.parametrize("name", ["candidate.md", "packet.json"])
def test_mutated_seal(policy, tmp_path, name):
    import staged_review as review

    (tmp_path / name).write_text("original")
    hashes = {name: review.digest(b"original")}
    identity = review.digest(review.encode(hashes))
    (tmp_path / "hashes.json").write_bytes(review.encode(hashes))
    review.read_bundle(tmp_path, {name}, expected_identity=identity)
    (tmp_path / name).write_text("modified")
    with pytest.raises(ValueError):
        review.read_bundle(tmp_path, {name}, expected_identity=identity)


def test_repeat_stays_open(policy):
    rows = policy.comparisons(
        {"verification": {"issues": []}},
        {
            "rows": [
                {"id": "a", "outcome": "supported"},
                {"id": "b", "outcome": "unsupported", "reason": "Dose differs from label"},
            ]
        },
        ["Dose differs from label"],
    )
    assert len(rows) == 1 and rows[0]["possible_repeat"] and rows[0]["id"] == "b"


def test_recover_hard_stop(policy, tmp_path):
    path = tmp_path / "event.json"
    path.write_text(json.dumps({"status": "running", "worker": str(tmp_path)}))
    policy.recover(tmp_path)
    assert json.loads(path.read_text())["status"] == "interrupted"


def test_audit_requires_card_and_all_changes(policy, tmp_path, monkeypatch):
    import staged_review as review

    monkeypatch.setattr(review, "RUN", tmp_path)
    monkeypatch.setattr(review, "STATE", tmp_path)
    (tmp_path / "packet.json").write_text("{}")
    review.save(
        tmp_path / "checklist.json", {"topic": ".", "prior_objections": [], "changed_claims": ["x"]}
    )
    audit = dict.fromkeys(
        [
            "scenario",
            "boundary",
            "harm",
            "field",
            "card",
            "exceptions",
            "synthesis",
            "adversarial",
            "resolution",
        ],
        "checked",
    )
    audit.update(
        checklist=review.digest((tmp_path / "checklist.json").read_bytes()),
        checked=[],
        claims=["x"],
        decisions={"x": "digest"},
        open=False,
    )
    for patch in [{"card": ""}, {"open": True}, {"claims": []}, {"checklist": "stale"}]:
        review.save(tmp_path / "audit-v2.json", dict(audit, **patch))
        assert not review.ready(tmp_path)
    review.save(tmp_path / "audit-v2.json", audit)
    with pytest.raises(KeyError):
        review.ready(tmp_path)


def test_session_checkpoint(policy, tmp_path):
    args = (tmp_path, "v1", "primary", "fresh-reader")
    policy.observe_session(*args, "started")
    policy.observe_session(*args, "validated")
    policy.observe_session(*args, "validated")
    event = json.loads(next((tmp_path / "events").glob("*.json")).read_bytes())
    assert event["seconds"] >= 0 and event["cli_tokens"] is None
    with pytest.raises(ValueError):
        policy.observe_session(*args, "interrupted")


def test_two_failed_rounds_require_strategy_not_automatic_stop(policy, tmp_path, monkeypatch):
    import staged_review as review

    monkeypatch.setattr(review, "RUN", tmp_path)
    monkeypatch.setattr(review, "objections", lambda _: [("A", "dose conflict")])
    base = tmp_path / "hemorrhage-revisions"
    for n in (13, 14, 15):
        folder = base / f"v{n}"
        folder.mkdir(parents=True)
        if n < 15:
            review.save(folder / "bound-result.json", {"status": "held"})
    assert review.current("hemorrhage") is None
    item = {
        "severity": "major",
        "unsafe": True,
        "kind": "error",
        "finding": ["A", "dose conflict"],
        "evidence": "Table and label",
        "response": "Corrected before new freeze",
        "action": "hold and correct",
    }
    review.save(base / "v14" / "reassessment.json", [item])
    assert review.current("hemorrhage") == base / "v15"


def test_counters_are_separate(policy, tmp_path):
    log = tmp_path / "execution.log"
    log.write_text(
        '{"type":"turn.completed","usage":{"input_tokens":20,"cached_input_tokens":15,"output_tokens":9}}\ntokens used\n14\n'
    )
    data = policy.metrics(log)
    assert data["cli_tokens"] == 14
    assert (
        data["input_tokens"] == 20
        and data["cached_input_tokens"] == 15
        and data["output_tokens"] == 9
    )
