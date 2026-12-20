"""Private, resumable three-topic verification pilot. No publishing or provider client."""

import argparse
import difflib
import fcntl
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline/src"))
from check_unit_spans import check as spans
from pilot import (
    assessment,
    comparisons,
    dashboard,
    observe_session,
    recover,
    register,
    track,
)
from wmed.curriculum.loader import load_curriculum
from wmed.ioutil import atomic_write_text
from wmed.models.evidence import EvidencePacket
from wmed.paths import RepoPaths
from wmed.publication.identity import split_frontmatter
from wmed.publication.numeric import check_numeric_preservation
from wmed.publication.semantics import check_semantic_preservation
from wmed.review.local import (
    FILES,
    check_curriculum_identity,
    check_instruction,
    check_packet_corpus,
    check_primary,
    digest,
    encode,
    finish,
    instruction_check,
    paired_review_holds,
    read_bundle,
)
from wmed.writing.writer import accept_clinical_summary, draft_citations

RUN = ROOT / "runs"
STATE = RUN / "pilot-01"
TOPICS = {
    "hemorrhage": ("trauma-hemorrhage", 13),
    "tick": ("id-tickborne", 11),
    "marinetrauma": ("marine-trauma", 4),
}
ROLES = ("primary", "independent")


def load(path):
    return json.loads(path.read_bytes())


def save(path, data):
    atomic_write_text(path, encode(data).decode())


def objections(r):
    a, b = [load(r / role / "response.json") for role in ROLES]
    return [(x["issue_id"], x["description"]) for x in a["verification"]["issues"]] + [
        (x["id"], x["reason"]) for x in b["rows"] if x["outcome"] != "supported"
    ]


def compare(old, new):
    before = {c["id"]: c for c in old["claims"]}
    after = {c["id"]: c for c in new["claims"]}
    return sorted(
        k for k in before.keys() | after.keys() if before.get(k) != after.get(k)
    )


def preflight(t, r):
    p = RUN / t
    q = Path((p / "request-path").read_text().strip())
    files = read_bundle(q, FILES)
    meta = json.loads(files["review.json"])
    if meta["topic"] != t or meta["workflow"] != "codex-clinical-review-v3":
        raise ValueError("Wrong topic or rubric")
    if files != read_bundle(r / "primary", FILES, expected_identity=q.name):
        raise ValueError("Stale primary")
    exact = instruction_check.material(files, meta["instruction_protocol"].encode())
    for name, data in exact.items():
        if (r / "independent" / name).read_bytes() != data:
            raise ValueError("Stale instruction handoff")
    for name in ["packet.json", "candidate.md"]:
        if (p / name).read_bytes() != files[name]:
            raise ValueError("Unfrozen edits")
    fm, body = split_frontmatter(files["candidate.md"].decode())
    check_curriculum_identity(load_curriculum(RepoPaths(ROOT)), t, fm)
    packet = EvidencePacket.model_validate_json(files["packet.json"])
    check_packet_corpus(packet, files["corpus.txt"].decode())
    claims = [c.id for c in packet.claims]
    if len(set(claims)) != len(claims) or set(draft_citations(body)) - set(
        re.findall(r'^<source id="([^"]+)"', files["corpus.txt"].decode(), re.MULTILINE)
    ):
        raise ValueError("Duplicate claim or missing original")
    _, card = accept_clinical_summary(fm.get("clinical_summary"), packet, body)
    if (
        packet.topic_id != t
        or card
        or check_numeric_preservation(packet, body).blocking
        or check_semantic_preservation(packet, body).critical
        or re.search(r"\{[A-Za-z][A-Za-z0-9-]*\}", body)
    ):
        raise ValueError(f"{t}: clinical preflight held {card}")
    return q


def prepare(stem, r):
    t, _start = TOPICS[stem]
    q = preflight(t, r)
    d = STATE / t / q.name
    d.mkdir(parents=True, exist_ok=True)
    prev = [
        v
        for v in r.parent.glob("v[0-9]*")
        if v.name[1:].isdigit()
        and int(v.name[1:]) < int(r.name[1:])
        and (v / "bound-result.json").exists()
    ]
    prev.sort(key=lambda v: int(v.name[1:]))
    if not prev:
        raise ValueError("Missing previous bound review")
    old = prev[-1]
    findings = objections(old)
    history = [text.lower() for v in prev[:-1] for _, text in objections(v)]
    scope = ROOT / "curriculum/topic-plans" / f"{t}.yaml"
    resolution = (r / "author-resolution.md").read_text()
    if not resolution.strip():
        raise ValueError("Missing author reconciliation")
    changes = compare(load(old / "primary/packet.json"), load(q / "packet.json"))
    diff = "\n".join(
        difflib.unified_diff(
            (old / "primary/candidate.md").read_text().splitlines(),
            (q / "candidate.md").read_text().splitlines(),
            n=2,
            lineterm="",
        )
    )
    atomic_write_text(d / "changes.diff", diff)
    review = {
        "topic": t,
        "request": q.name,
        "baseline": old.name,
        "revision": r.name,
        "scope_sha256": digest(scope.read_bytes()),
        "author_reconciliation": resolution,
        "changed_claims": changes,
        "diff_sha256": digest(diff.encode()),
        "prior_objections": [
            {
                "id": key,
                "finding": text,
                "possible_repeat": bool(
                    difflib.get_close_matches(text.lower(), history, n=1, cutoff=0.68)
                ),
            }
            for key, text in findings
        ],
    }

    def numbers(bundle):
        return {
            row["claim_id"]: row
            for row in load(bundle / "packet.json")["numeric_claims"]
        }

    before, after = numbers(old / "primary"), numbers(q)
    review["numeric_changes"] = {
        k: [before.get(k), after.get(k)]
        for k in sorted(before.keys() | after.keys())
        if before.get(k) != after.get(k)
    }
    review["prior_decisions"] = sorted(register(STATE, t, load(q / "packet.json"), {}))
    save(d / "checklist.json", review)
    save(
        d / "focus.json",
        {
            "request": str(q),
            "changed": [
                c for c in load(q / "packet.json")["claims"] if c["id"] in changes
            ],
            "removed": sorted(
                set(changes) - {c["id"] for c in load(q / "packet.json")["claims"]}
            ),
            "originals": str(q / "corpus.txt"),
            "candidate": str(q / "candidate.md"),
            "objections": review["prior_objections"],
        },
    )
    print(
        stem,
        r.name,
        q.name[:10],
        len(changes),
        "changed claims",
        len(findings),
        "objections",
    )
    return q, d


def current(stem):
    _t, start = TOPICS[stem]
    base = RUN / (stem + "-revisions")
    revisions = sorted(
        (int(v.name[1:]), v)
        for v in base.glob("v[0-9]*")
        if v.name[1:].isdigit() and int(v.name[1:]) >= start
    )
    if not revisions:
        return base / f"v{start}"
    fails = 0
    for n, r in revisions:
        bound = r / "bound-result.json"
        if not bound.exists():
            continue
        if load(bound)["status"] == "pass":
            if r == revisions[-1][1]:
                return r
            continue
        fails += 1
        if fails >= 2:
            path = r / "reassessment.json"
            if not path.exists() or not assessment(
                [list(x) for x in objections(r)], load(path)
            ):
                print(stem, r.name, "reassess findings before further paired review")
                return None
    n, r = revisions[-1]
    return base / f"v{n + 1}" if (r / "bound-result.json").exists() else r


def ready(d):
    path = d / "audit-v2.json"
    if not path.exists():
        return False
    audit = load(path)
    review = load(d / "checklist.json")
    required = (
        "scenario",
        "boundary",
        "harm",
        "field",
        "card",
        "exceptions",
        "synthesis",
        "adversarial",
        "resolution",
    )
    if not (
        audit.get("checklist") == digest((d / "checklist.json").read_bytes())
        and sorted(audit["checked"])
        == sorted(i["id"] for i in review["prior_objections"])
        and sorted(audit["claims"]) == sorted(review["changed_claims"])
        and all(audit[k].strip() for k in required)
        and audit.get("open") is False
        and audit.get("decisions")
    ):
        return False
    register(
        STATE,
        review["topic"],
        load(RUN / review["topic"] / "packet.json"),
        audit["decisions"],
    )
    return True


def validate(r, role):
    handoff = r / role
    response = handoff / "response.json"
    if role == "primary":
        check_primary(handoff, response)
        if spans(handoff, response):
            raise ValueError("Rejected unit spans")
    else:
        check_instruction(handoff, response)


def dispatch(r, role, d):
    import uuid

    worker = r / "reader-attempts" / (role + "-" + uuid.uuid4().hex)
    track(
        d / "events",
        role,
        worker,
        lambda: subprocess.run(
            [sys.executable, ROOT / "scripts/read_with_codex.py", r / role],
            check=True,
            env=dict(os.environ, WMED_ATTEMPT=worker.name.split("-")[-1]),
        ),
    )


def note_session(r, role, d):
    response = r / role / "response.json"
    events = d / "events"
    if any(
        json.loads(e.read_bytes()).get("role") == role
        and json.loads(e.read_bytes()).get("status") == "validated"
        for e in events.glob("*.json")
    ):
        return
    observe_session(d, r.name, role, load(response)["reviewer"], "validated")


def run(stem, r, q, d):
    if not ready(d):
        raise ValueError("Complete targeted audit before dispatch")
    for role in ROLES:
        if preflight(TOPICS[stem][0], r) != q:
            raise ValueError("Changed request during dispatch")
        if not (r / role / "response.json").exists():
            dispatch(r, role, d)
        validate(r, role)
        note_session(r, role, d)
    if preflight(TOPICS[stem][0], r) != q or not ready(d):
        raise ValueError("Inputs changed during review")
    res = finish(q, *(r / role / "response.json" for role in ROLES))
    summary = load(res / "summary.json")
    holds = paired_review_holds(summary)
    if not holds:
        result = subprocess.run(
            [
                sys.executable,
                ROOT / "scripts/review_edition.py",
                q,
                *(r / role / "response.json" for role in ROLES),
            ],
            capture_output=True,
            check=False,
            text=True,
            env=dict(os.environ, PYTHONPATH=str(ROOT / "pipeline/src")),
        )
        atomic_write_text(r / "eligibility.log", result.stdout + result.stderr)
        result.check_returncode()
    if holds and summary["status"] == "pass":
        raise ValueError(str(holds))
    prior = [x["finding"] for x in load(d / "checklist.json")["prior_objections"]]
    rows = comparisons(*(load(r / role / "response.json") for role in ROLES), prior)
    save(
        d / "findings.json",
        {
            "holds": holds,
            "objections": objections(r),
            "comparisons": rows,
            "response_hashes": {
                role: digest((r / role / "response.json").read_bytes())
                for role in ROLES
            },
        },
    )
    save(
        r / "bound-result.json",
        {
            "topic": TOPICS[stem][0],
            "status": summary["status"],
            "reading": str(res),
            "request": str(q),
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["prepare", "run", "dashboard"])
    parser.add_argument("topics", nargs="*")
    args = parser.parse_args()
    STATE.mkdir(exist_ok=True, mode=0o700)
    if args.mode == "dashboard":
        from corpus_status import inventory

        dashboard(STATE, TOPICS, inventory)
        sys.exit()
    failed = False
    with (STATE / "batch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for stem in args.topics or TOPICS:
            try:
                r = current(stem)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                print(stem, exc, file=sys.stderr)
                failed = True
                continue
            if r is None:
                failed = True
                continue
            if not r.exists():
                failed = True
                print(stem, "awaiting revision")
                continue
            try:
                q, d = prepare(stem, r)
                recover(d / "events")
                if (r / "bound-result.json").exists():
                    for role in ROLES:
                        validate(r, role)
                    hashes = load(d / "findings.json")["response_hashes"]
                    if any(
                        digest((r / role / "response.json").read_bytes())
                        != hashes[role]
                        for role in ROLES
                    ):
                        raise ValueError("Bound reading changed")
                    if load(r / "bound-result.json")["request"] != str(q):
                        raise ValueError("Stale bound result")
                    for role in ROLES:
                        note_session(r, role, d)
                    print(stem, "check edition status in dashboard")
                elif args.mode == "run":
                    run(stem, r, q, d)
                else:
                    print(
                        "next:",
                        "audit"
                        if not ready(d)
                        else next(
                            (
                                role
                                for role in ROLES
                                if not (r / role / "response.json").exists()
                            ),
                            "finish",
                        ),
                    )
            except (
                ValueError,
                KeyError,
                TypeError,
                OSError,
                subprocess.CalledProcessError,
            ) as exc:
                print(stem, exc, file=sys.stderr)
                failed = True
                events = sorted(
                    (STATE / TOPICS[stem][0]).glob("*/events/*.json"),
                    key=lambda p: p.stat().st_mtime,
                )
                if events and load(events[-1])["status"] == "usage limit":
                    break
    sys.exit(int(failed))
