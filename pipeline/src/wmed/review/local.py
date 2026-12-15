"""File-based Codex review. Only an explicitly returned reading can produce a result."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from wmed.config import load_config
from wmed.curriculum.coverage import MechanismContract, load_contracts
from wmed.curriculum.loader import Curriculum, load_curriculum
from wmed.curriculum.plans import generate_plan, load_plan, scope_block
from wmed.evidence.corpus_assembly import relevant_corpus
from wmed.models.evidence import EvidencePacket, validate_packet
from wmed.paths import RepoPaths, find_root
from wmed.review import instruction_check
from wmed.review.pdf_index import with_pdf_index
from wmed.publication.identity import packet_digest, split_frontmatter
from wmed.verification.binding import direct_binding
from wmed.verification.context import load_context
from wmed.verification.preflight import load_source_metadata, run_preflight
from wmed.verification.units import VerificationUnit, contract_units, render_unit_checklist
from wmed.verification.verifier import postprocess_verifier_response, render_contract, verifier_schema


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def store(parent, files):
    """Publish a complete directory once. An identical retry reuses it."""
    parent.mkdir(parents=True, exist_ok=True)
    hashes = {name: digest(data) for name, data in files.items()}
    identity = digest(encode(hashes))
    target = parent / identity
    with TemporaryDirectory(dir=parent) as temp:
        staged = Path(temp) / "contents"
        staged.mkdir()
        for name, data in files.items():
            (staged / name).write_bytes(data)
        (staged / "hashes.json").write_bytes(encode(hashes))
        try:
            staged.rename(target)
        except OSError:
            if not target.is_dir():
                raise
            read_bundle(target, set(files))
    return target


def read_bundle(directory, expected, *, expected_identity=None):
    hashes = json.loads((directory / "hashes.json").read_bytes())
    if (expected_identity or directory.name) != digest(encode(hashes)) or set(hashes) != expected:
        raise ValueError("Review directory identity or inventory changed")
    files = {name: (directory / name).read_bytes() for name in expected}
    if any(digest(data) != hashes[name] for name, data in files.items()):
        raise ValueError("Frozen review material changed")
    return files


def sections(text):
    """Preserve every byte of the candidate, including its structured summary."""
    starts = [0, *(m.start() for m in re.finditer(r"(?m)^## (?!#)", text) if m.start())]
    return {f"S{i:02}": text[a:b] for i, (a, b) in
            enumerate(zip(starts, [*starts[1:], len(text)]), 1)}


FILES = {"candidate.md", "packet.json", "corpus.txt", "instructions.md", "input.md",
         "response-schema.json", "review.json"}


# Explicit, one-based references to the assembled corpus can drift on reassembly.
_LINE_RANGE = r"L?\d+(?:\s*[-–—]\s*L?\d+)?\b"
_CORPUS_LINES = re.compile(
    rf"\bcorpus(?:\.txt)?(?:\s+lines?)?[: ]+({_LINE_RANGE}(?:\s*(?:,|\band\b)\s*{_LINE_RANGE})*)", re.I
)


def misplaced_locators(packet: EvidencePacket, corpus: str) -> list[str]:
    """Check source boundaries, leaving interpretation of the passage to both readers."""
    entries = [(c.id, c.evidence_strength, c.source_ids) for c in packet.claims]
    entries.extend((c.claim_id, c.source_location or "", c.source_ids) for c in packet.numeric_claims)
    refs = [(key, item.strip(), sources) for key, text, sources in entries
            for m in _CORPUS_LINES.finditer(text) for item in re.findall(_LINE_RANGE, m[1], re.I)]
    if not refs:
        return []
    spans = []
    source = None
    for number, line in enumerate(corpus.split("\n"), 1):
        if match := re.match(r'^<source id="([^"]+)"', line):
            source, start = match[1], number + 1
        elif line.strip() == "</source>" and source:
            spans.append((source, start, number - 1))
            source = None
    problems = []
    for key, ref, sources in refs:
        numbers = [int(n) for n in re.findall(r"\d+", ref)]
        if not any(s in sources and low <= numbers[0] <= numbers[-1] <= high for s, low, high in spans):
            problems.append(f"{key}: corpus {ref} outside cited source text")
    return problems


def check_packet_corpus(packet, corpus):
    source_ids = set(re.findall(r'^<source id="([^"]+)"', corpus, re.M))
    problems = validate_packet(packet, source_ids)
    problems.extend(misplaced_locators(packet, corpus))
    if problems:
        raise ValueError("Evidence packet: " + " | ".join(problems))


def check_curriculum_identity(curr: Curriculum, topic: str, fm: dict | None) -> None:
    """Reject misfiled chapters before requesting readings or exporting a release."""
    if topic not in curr.topics:
        raise ValueError("Unknown curriculum topic")
    if not fm or fm.get("id") != topic:
        raise ValueError(f"Candidate frontmatter must identify {topic}")
    expected = curr.topics[topic].domain
    if fm.get("domain") != expected:
        raise ValueError(f"{topic}: expected curriculum domain {expected!r}, got {fm.get('domain')!r}")


def prepare(paths, args):
    curr = load_curriculum(paths)
    candidate = args.candidate.read_bytes()
    packet_bytes = args.packet.read_bytes()
    draft = candidate.decode()
    fm, body = split_frontmatter(draft)
    check_curriculum_identity(curr, args.topic, fm)
    packet = EvidencePacket.model_validate_json(packet_bytes)
    if packet.topic_id != args.topic:
        raise ValueError("Candidate frontmatter and packet must identify the requested topic")
    from wmed.writing.writer import accept_clinical_summary, draft_citations
    from wmed.publication.semantics import check_semantic_preservation
    _, card_problems = accept_clinical_summary(fm.get("clinical_summary"), packet, body)
    if card_problems:
        raise ValueError("Clinical field card: " + " | ".join(card_problems))
    conflicts = check_semantic_preservation(packet, body).critical
    if conflicts:
        raise ValueError("Clinical meaning changed: " + " | ".join(
            f"{finding.claim_id}: {finding.detail}" for finding in conflicts))
    cfg = load_config(paths.config)
    contract = load_contracts(paths.curriculum).get(args.topic)
    preflight = run_preflight(args.topic, draft, packet, load_source_metadata(
        paths.evidence, [s.source_id for s in packet.sources]))
    if preflight.blocking:
        raise ValueError("Candidate needs repair: " + " | ".join(preflight.blocking))
    plan = load_plan(paths.curriculum, args.topic) or generate_plan(curr.topics[args.topic], contract=contract)
    scope = scope_block(plan)
    if args.context:
        if not re.fullmatch("[a-f0-9]{64}", args.context):
            raise ValueError("Invalid context digest")
        ctx, corpus = load_context(paths.verification, args.context)
        if ctx.topic_id != args.topic or ctx.packet_sha256 != packet_digest(packet_bytes):
            raise ValueError("Stored context belongs to a different topic or packet")
    else:
        # Use the snapshotted packet even if the writer edits the original during preparation.
        with TemporaryDirectory() as temp:
            frozen = Path(temp) / "evidence.json"
            frozen.write_bytes(packet_bytes)
            assembled, _, _, texts = relevant_corpus(paths, cfg, curr, args.topic, frozen, complete_packet=True)
        if assembled.diagnostics.failures:
            raise ValueError("Evidence assembly: " + " | ".join(assembled.diagnostics.failures))
        corpus = with_pdf_index(assembled.text, paths.evidence, texts)
    check_packet_corpus(packet, corpus)
    if not corpus.strip():
        raise ValueError("Missing source corpus")
    included = set(re.findall(r'^<source id="([^"]+)"', corpus, re.M))
    missing = set(draft_citations(body)) - included
    if missing:
        raise ValueError("Cited originals missing from the frozen evidence: " + ", ".join(sorted(missing)))
    units = [*contract_units(contract), *preflight.attention_units]
    evidence_index = "\n".join(line for line in corpus.splitlines() if line.startswith('<source id="'))
    review_input = "\n\n".join((
        f"# Whole-chapter reading for {args.topic}",
        "Read candidate.md, packet.json and corpus.txt directly. The source inventory below "
        "identifies abbreviated representations. A lead or excerpt can support only what it contains.",
        evidence_index, scope, render_contract(contract), render_unit_checklist(units),
    ))
    primary_protocol = (paths.prompts / "codex-chapter-review.md").read_text().format(topic_id=args.topic)
    discrepancy_review = (paths.prompts / "clinical-discrepancy-review.md").read_text()
    note_protocol = (paths.prompts / "physician-review-note.md").read_text()
    instructions = "\n\n".join((primary_protocol, discrepancy_review, note_protocol))
    meta = {"workflow": "codex-clinical-review-v3",
            "instruction_protocol": (paths.prompts / "independent-instruction-check.md").read_text() + "\n\n" + note_protocol,
            "topic": args.topic, "writer": args.writer.strip(),
            "source_context": args.context, "contract": contract.model_dump(mode="json") if contract else None,
            "units": [u.model_dump(mode="json") for u in units],
            "sections": {k: v.splitlines()[0] for k, v in sections(draft).items()}}
    if not meta["writer"]:
        raise ValueError("Name the authoring session or historical draft provenance")
    files = {"candidate.md": candidate, "packet.json": packet_bytes, "corpus.txt": corpus.encode(),
             "input.md": review_input.encode(), "instructions.md": instructions.encode(),
             "response-schema.json": encode(verifier_schema(units)), "review.json": encode(meta)}
    return store(paths.runs / "local-review" / args.topic / "requests", files)


def check_response_schema(value, schema, name="verification"):
    """The repository verifier schema uses objects, arrays, strings, booleans and enums."""
    kind = schema["type"]
    if not isinstance(value, {"object": dict, "array": list, "string": str, "boolean": bool}[kind]):
        raise ValueError(f"{name}: expected {kind}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{name}: value outside the allowed set")
    if kind == "object":
        if set(schema.get("required", [])) - value.keys() or value.keys() - schema["properties"].keys():
            raise ValueError(f"{name}: unexpected or missing response fields")
        for key, entry in value.items():
            check_response_schema(entry, schema["properties"][key], f"{name}.{key}")
    if kind == "array":
        for i, entry in enumerate(value):
            check_response_schema(entry, schema["items"], f"{name}[{i}]")


def worksheet(directory):
    files = read_bundle(directory, FILES)
    meta = json.loads(files["review.json"])
    return {"request": directory.name, "reviewer": "", "scope": "partial", "fresh_context": False,
            "challenges": [{"section": section, "candidate_quote": "", "challenge": "", "outcome": "",
                            "source_id": "", "source_quote": "", "reason": ""} for section in meta["sections"]],
            "verification": None}


def instruction_request(directory):
    files = read_bundle(directory, FILES)
    meta = json.loads(files["review.json"])
    if "instruction_protocol" not in meta:
        raise ValueError("Prepare a new request to freeze the independent instruction protocol")
    inputs = instruction_check.material(files, meta["instruction_protocol"].encode())
    return store(directory.parent.parent / "instruction-requests",
                 {**inputs, "identity.txt": (instruction_check.identity(inputs) + "\n").encode()})


def validate_primary(files, answer, request_id):
    """Check attribution, section coverage and the response schema without the other reading."""
    meta = json.loads(files["review.json"])
    if answer["request"] != request_id:
        raise ValueError("Response belongs to a different request")
    if not isinstance(answer["reviewer"], str) or not answer["reviewer"].strip():
        raise ValueError("Name the reviewing session")
    draft = files["candidate.md"].decode()
    spans = sections(draft)
    sources = dict(re.findall(r'^<source id="([^"]+)"[^>]*>[^\n]*\n(.*?)\n</source>',
                              files["corpus.txt"].decode(), re.M | re.S))
    seen = set()
    issues = set()
    for row in answer["challenges"]:
        key = row["section"]
        if key not in spans:
            raise ValueError(f"Unknown section {key}")
        seen.add(key)
        if not row["candidate_quote"].strip() or row["candidate_quote"] not in spans[key]:
            raise ValueError(f"{key}: candidate quote is missing or belongs to a different section")
        if not row["challenge"].strip() or not row["reason"].strip():
            raise ValueError(f"{key}: missing counterexample or reasoning")
        instruction_check.validate_physician_note(row, draft)
        disposition = row["outcome"]
        if disposition not in {"supported", "contradicted", "unresolved"}:
            raise ValueError(f"{key}: unknown outcome")
        if disposition != "unresolved" or row.get("source_quote") or row.get("source_id"):
            if (row.get("source_id") not in sources or not row.get("source_quote", "").strip()
                    or row["source_quote"] not in sources[row["source_id"]]):
                raise ValueError(f"{key}: quote missing from attributed source")
        if disposition != "supported":
            issues.add(key)
    if not seen:
        raise ValueError("No adversarial readings supplied")
    partial = answer["scope"] == "partial"
    if not partial:
        if (answer["scope"] != "whole_chapter" or seen != spans.keys()
                or answer.get("fresh_context") is not True
                or answer["reviewer"].strip().casefold() == meta["writer"].casefold()):
            raise ValueError("Whole-chapter verification requires all sections and a distinct fresh reader")
        raw = answer["verification"]
        schema = json.loads(files["response-schema.json"])
        check_response_schema(raw, schema)
        if raw["topic_id"] != meta["topic"]:
            raise ValueError("Verifier response names a different topic")
        if issues and (raw["publication_allowed"] or not raw["issues"]):
            raise ValueError("Open challenges require typed findings and a blocked publication decision")
    return spans, seen, issues


def check_primary(handoff, response_path):
    answer = json.loads(response_path.read_bytes())
    files = read_bundle(handoff, FILES, expected_identity=answer["request"])
    validate_primary(files, answer, answer["request"])


def check_instruction(handoff, response_path):
    """Check the reader's own copy. The final paired check also verifies reviewer independence."""
    answer = json.loads(response_path.read_bytes())
    names = {"candidate.md", "packet.json", "corpus.txt", "instructions.md"}
    files = {name: (handoff / name).read_bytes() for name in names}
    expected = instruction_check.identity(files)
    if (handoff / "identity.txt").read_text().strip() != expected:
        raise ValueError("Frozen instruction material changed")
    hashes = {name: digest(data) for name, data in files.items()}
    hashes["identity.txt"] = digest((handoff / "identity.txt").read_bytes())
    if hashes != json.loads((handoff / "hashes.json").read_bytes()):
        raise ValueError("Frozen instruction inventory changed")
    return instruction_check.validate(files, answer, [])


def paired_review_holds(summary):
    """Explain why a paired review cannot advance, independently of the model verdict."""
    holds = []
    if summary.get("status") != "pass":
        holds.append("reading status " + str(summary.get("status", "missing")))
    for field, title in (("open_challenges", "open chapter challenges"),
                         ("open_instruction_ids", "open instruction checks"),
                         ("unreviewed_sections", "unreviewed sections")):
        values = summary.get(field)
        if not isinstance(values, list):
            holds.append("missing or malformed " + field)
        elif values:
            holds.append(title + " " + ", ".join(map(str, values)))
    return holds


def finish(directory, response_path, instruction_response=None):
    files = read_bundle(directory, FILES)
    meta = json.loads(files["review.json"])
    response_bytes = response_path.read_bytes()
    answer = json.loads(response_bytes)
    spans, seen, issues = validate_primary(files, answer, directory.name)
    draft = files["candidate.md"].decode()
    partial = answer["scope"] == "partial"
    output = {"request": directory.name, "reviewer": answer["reviewer"], "sections_examined": sorted(seen),
              "unreviewed_sections": sorted(spans.keys() - seen), "open_challenges": sorted(issues),
              "method": "Codex file-based reading", "project_api_calls": 0}
    artifacts = {"response.json": response_bytes}
    independent_identity = None
    independent_open = []
    if instruction_response is not None and (partial or "instruction_protocol" not in meta):
        raise ValueError("Attach independent readings to a new whole-chapter request")
    if not partial and "instruction_protocol" in meta:
        if instruction_response is None:
            raise ValueError("Whole-chapter review also needs --instruction-response from a separate fresh reader")
        independent_bytes = instruction_response.read_bytes()
        independent = json.loads(independent_bytes)
        inputs = instruction_check.material(files, meta["instruction_protocol"].encode())
        independent_open = instruction_check.validate(inputs, independent, [meta["writer"], answer["reviewer"]])
        independent_identity = digest(independent_bytes)
        output["instruction_check"] = independent
        output["instruction_response_sha256"] = independent_identity
        output["open_instruction_ids"] = independent_open
    if partial:
        output["status"] = "partial review"
    else:
        raw = answer["verification"]
        if independent_open:
            output["status"] = "independent findings require reconciliation"
        else:
            packet = EvidencePacket.model_validate_json(files["packet.json"])
            contract = MechanismContract.model_validate(meta["contract"]) if meta["contract"] else None
            result = postprocess_verifier_response(raw, topic_id=meta["topic"], draft_markdown=draft,
                packet=packet, contract=contract, units=[VerificationUnit.model_validate(u) for u in meta["units"]])
            record = result.record
            identity = digest(response_bytes)
            evaluation = f"codex-local/{directory.name}/{identity}"
            if independent_identity:
                evaluation += "/" + independent_identity
            binding = direct_binding(meta["topic"], candidate_text=draft, packet_text=files["packet.json"].decode(),
                record=record, evaluation_run=evaluation,
                evaluation_input_sha256=digest(files["input.md"]))
            payload = {**record.model_dump(mode="json"), "provider": "codex-session",
                "model": "session reviewer", "request": directory.name, "response_sha256": identity,
                "reviewer": answer["reviewer"], "cost_usd": 0, "deterministic_overrides": result.deterministic_overrides}
            # The original record digest preserves insertion order inside clinical matrices.
            # Sorting those keys for storage would invalidate the binding on re-read.
            if record.verification_matrix is None and record.criteria_evaluation is None:
                artifacts["verification.json"] = encode(payload)
            else:
                artifacts["verification.json"] = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode()
            artifacts["verification.binding.json"] = encode(binding.model_dump(mode="json"))
            output["status"] = record.verdict.value
    report = [f"# {meta['topic']} review", "", f"Result: {output['status']}.",
              f"Reader: {answer['reviewer']}.", f"Sections examined: {len(seen)} of {len(spans)}.", ""]
    for row in answer["challenges"]:
        report.extend([f"## {meta['sections'][row['section']].strip('# ')}", "", row["challenge"], "",
                       f"Candidate: {row['candidate_quote']}", "",
                       f"Source ({row.get('source_id') or 'unlocated'}): {row.get('source_quote') or 'Unlocated'}",
                       "", f"{row['outcome'].capitalize()}. {row['reason']}", ""])
    if independent_identity:
        report.extend(["## Independent instruction check", "", independent["coverage"], ""])
        for row in independent["rows"]:
            if row["outcome"] != "supported":
                report.extend([f"### {row['id']} · {row['outcome']}", "", row["candidate_quote"], "",
                               row["reason"], ""])
                for source in row["sources"]:
                    report.extend([source["source_id"], "", source["source_quote"], ""])
    artifacts["reading.md"] = "\n".join(report).encode()
    artifacts["summary.json"] = encode(output)
    return store(directory.parent.parent / "readings" / directory.name, artifacts)


def preview(paths, directory, reading):
    from wmed.review.package import Inputs, build, manifest, write
    from wmed.review.render import preview_html, report_markdown

    files = read_bundle(directory, FILES)
    topic = json.loads(files["review.json"])["topic"]
    with TemporaryDirectory() as temp:
        work = Path(temp)
        for name in ("candidate.md", "packet.json"):
            (work / name).write_bytes(files[name])
        inputs = Inputs(topic, work / "candidate.md", work / "packet.json", paths.evidence,
                        link_files=list((paths.evidence / topic).glob("passage-links*.json")),
                        data_root=paths.root, behavior_root=paths.behavior_root)
        if reading:
            records = read_bundle(reading, {"response.json", "summary.json", "reading.md",
                                            "verification.json", "verification.binding.json"})
            if json.loads(records["summary.json"])["request"] != directory.name:
                raise ValueError("Verification belongs to a different review request")
            for name in ("verification.json", "verification.binding.json"):
                (work / name).write_bytes(records[name])
            inputs.verification_file = work / "verification.json"
            inputs.binding_file = work / "verification.binding.json"
        result = build(inputs)
        man = manifest(inputs, result, ["wmed-local", "preview", str(directory)])
        # Record the durable source paths instead of transient snapshot locations.
        for key, name in (("candidate", "candidate.md"), ("packet", "packet.json")):
            man["inputs"][key]["path"] = str(directory / name)
        man["local_request"] = str(directory)
        man["local_reading"] = str(reading) if reading else None
        package = work / "package"
        write(package, result, man, report_markdown(result, man), preview_html(result, man))
        published = store(directory.parent.parent / "previews" / directory.name,
                          {p.name: p.read_bytes() for p in package.iterdir()})
    return published / "preview.html"


def main():
    def deny_network(event, args):
        if event.startswith("socket.") and event != "socket.__new__":
            raise PermissionError("Network disabled in local review")
    sys.addaudithook(deny_network)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="Freeze an unpublished working copy for review")
    p.add_argument("topic")
    p.add_argument("--candidate", required=True, type=Path)
    p.add_argument("--packet", required=True, type=Path)
    p.add_argument("--writer", required=True)
    p.add_argument("--context", help="Optional exact archived corpus context ID")
    v = sub.add_parser("preview", help="Build the offline physician review package")
    v.add_argument("request", type=Path)
    v.add_argument("--reading", type=Path, help="Optional completed whole-chapter reading")
    w = sub.add_parser("worksheet", help="Print an empty response worksheet for this exact request")
    w.add_argument("request", type=Path)
    independent = sub.add_parser("instruction-request", help="Freeze a blind handoff for the separate instruction reader")
    independent.add_argument("request", type=Path)
    check = sub.add_parser("check-primary", help="Validate a primary reader's own sealed handoff and response")
    check.add_argument("handoff", type=Path)
    check.add_argument("response", type=Path)
    exact = sub.add_parser("check-instruction", help="Validate a sealed instruction reading and its source quotations")
    exact.add_argument("handoff", type=Path)
    exact.add_argument("response", type=Path)
    f = sub.add_parser("finish", help="Validate and record a Codex reading")
    f.add_argument("request", type=Path)
    f.add_argument("response", type=Path)
    f.add_argument("--instruction-response", type=Path, help="Response from the separate high-risk reader")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            path = prepare(RepoPaths(find_root()), args)
        elif args.command == "check-primary":
            check_primary(args.handoff, args.response)
            print("Primary response format, section coverage and source quotations validated.")
            return
        elif args.command == "check-instruction":
            open_ids = check_instruction(args.handoff, args.response)
            print(f"Instruction response and quotations validated. Open findings: {len(open_ids)}.")
            return
        elif args.command == "instruction-request":
            path = instruction_request(args.request.resolve())
        elif args.command == "preview":
            path = preview(RepoPaths(find_root()), args.request.resolve(), args.reading)
        elif args.command == "worksheet":
            print(encode(worksheet(args.request.resolve())).decode(), end="")
            return
        else:
            path = finish(args.request.resolve(), args.response, args.instruction_response)
        print(path)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Review refused: {exc}\n")


if __name__ == "__main__":
    main()
