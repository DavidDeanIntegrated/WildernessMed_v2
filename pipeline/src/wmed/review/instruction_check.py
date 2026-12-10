"""Validate the evidence and identity of an independent, offline instruction reading."""
import hashlib
import json
import re


def material(files, protocol):
    return {**{name: files[name] for name in ("candidate.md", "packet.json", "corpus.txt")},
            "instructions.md": protocol}


def identity(inputs):
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in inputs.items()}
    encoded = (json.dumps(hashes, sort_keys=True, indent=2) + "\n").encode()
    return hashlib.sha256(encoded).hexdigest()


def source_text(text):
    # PDF ligatures and line wrapping are presentation, whereas inequality signs
    # and superscripts can change clinical meaning and must compare exactly.
    ligatures = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"})
    return " ".join(text.translate(ligatures).split())


def validate_physician_note(row, candidate):
    if "physician_review" not in row:
        return
    note = row["physician_review"]
    fields = {"question", "decision_owner", "interim_action_quote"}
    if (row["outcome"] != "supported" or not isinstance(note, dict) or set(note) != fields
            or any(not isinstance(v, str) or not v.strip() for v in note.values())
            or note["interim_action_quote"] not in candidate):
        raise ValueError("A physician review note needs a supported comparison, owner, question and exact interim action")


def physician_questions(ledger):
    questions = []
    for row in ledger["primary"] + ledger["independent"]:
        note = row.get("physician_review")
        if note and note not in questions:
            questions.append(note)
    return questions


def validate(inputs, answer, other_readers):
    if answer["request"] != identity(inputs):
        raise ValueError("Independent response belongs to different inputs")
    reviewer = answer["reviewer"].strip().casefold()
    if not reviewer or reviewer in {r.strip().casefold() for r in other_readers} or answer["fresh_context"] is not True:
        raise ValueError("Independent check requires a distinct fresh reader")
    if not isinstance(answer["coverage"], str) or not answer["coverage"].strip() or not isinstance(answer["rows"], list) or not answer["rows"]:
        raise ValueError("Independent check needs an inventory and coverage statement")
    candidate = inputs["candidate.md"].decode()
    sources = {sid: source_text(text) for sid, text in re.findall(
        r'^<source id="([^"]+)"[^>]*>[^\n]*\n(.*?)\n</source>', inputs["corpus.txt"].decode(), re.M | re.S)}
    seen = set()
    open_ids = []
    for row in answer["rows"]:
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError("Independent check has a missing or duplicate row ID")
        seen.add(key)
        validate_physician_note(row, candidate)
        if not row["candidate_quote"].strip() or row["candidate_quote"] not in candidate:
            raise ValueError(f"{key}: instruction must match the exact candidate text")
        if row["outcome"] not in {"supported", "contradicted", "unresolved"} or not row["reason"].strip():
            raise ValueError(f"{key}: missing disposition or comparison")
        if not isinstance(row["sources"], list) or (not row["sources"] and row["outcome"] != "unresolved"):
            raise ValueError(f"{key}: missing original source passage")
        for source in row["sources"]:
            quote = source_text(source["source_quote"])
            if not quote or quote not in sources.get(source["source_id"], ""):
                raise ValueError(f"{key}: excerpt missing from the named original source")
        if row["outcome"] != "supported":
            open_ids.append(key)
    return open_ids
