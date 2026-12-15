import json

import pytest

from wmed.curriculum.loader import Curriculum
from wmed.models.topic import Topic
from wmed.review.local import check_curriculum_identity, digest, encode, finish, store, worksheet
from wmed.safety import EngineeringOfflineViolation, require_external_call_allowed
from wmed.verification.verifier import verifier_schema


@pytest.fixture
def reading(tmp_path):
    packet = {"topic_id": "test", "generated_at": "2026-01-01T00:00:00Z",
              "evidence_through": "2026-01-01", "sources": []}
    files = {"candidate.md": b"## Scope\nA descriptive observation.\n",
             "packet.json": encode(packet), "corpus.txt": b'<source id="study">\nOriginal description.\n</source>\n',
             "instructions.md": b"Review scope.", "input.md": b"Fixture input",
             "response-schema.json": encode(verifier_schema([])),
             "review.json": encode({"writer": "author", "topic": "test", "units": [], "contract": None,
                                    "sections": {"S01": "## Scope"}})}
    request = store(tmp_path / "requests", files)
    answer = worksheet(request)
    answer.update(reviewer="separate reader", fresh_context=True, scope="whole_chapter",
                  verification=dict(topic_id="test", verdict="human_review_required", issues=[],
                                    critical_errors=[], major_errors=[], minor_errors=[],
                                    references_verified=True, numeric_claims_verified=True,
                                    guideline_currency_verified=False, publication_allowed=False))
    answer["challenges"][0].update(candidate_quote="A descriptive observation.", challenge="Is this prescriptive?",
                                    outcome="supported", source_id="study", source_quote="Original description.",
                                    reason="Both statements describe the observation.")
    return request, answer, tmp_path / "answer.json"


def submit(reading):
    request, answer, response = reading
    response.write_bytes(encode(answer))
    return finish(request, response)


def test_complete_reuses_postprocessing_and_binds_exact_inputs(reading):
    result = submit(reading)
    assert submit(reading) == result
    request, _, response = reading
    binding = json.loads((result / "verification.binding.json").read_bytes())
    assert binding["candidate_bytes_sha256"] == digest((request / "candidate.md").read_bytes())
    assert binding["evidence_packet_sha256"] == digest((request / "packet.json").read_bytes())
    assert digest(response.read_bytes()) in binding["evaluation_run"]
    assert not json.loads((result / "verification.json").read_bytes())["publication_allowed"]


def test_clinical_matrix_order_survives_release_serialization(reading, monkeypatch):
    from wmed.models.run import VerificationRecord
    from wmed.publication.identity import verification_digest
    from wmed.review import local

    original = local.postprocess_verifier_response

    def with_matrix(*args, **kwargs):
        result = original(*args, **kwargs)
        result.record.verification_matrix = {"units": [{"unit_id": "N01", "disposition": "checked"}], "complete": True}
        return result

    monkeypatch.setattr(local, "postprocess_verifier_response", with_matrix)
    output = submit(reading)
    binding = json.loads((output / "verification.binding.json").read_bytes())
    recovered = VerificationRecord.model_validate_json((output / "verification.json").read_bytes())
    assert verification_digest(recovered) == binding["verification_sha256"]


def test_partial_reading_has_no_release_artifacts(reading):
    reading[1].update(scope="partial", fresh_context=False)
    result = submit(reading)
    assert (result / "reading.md").is_file()
    assert not (result / "verification.json").exists()
    assert not (result / "verification.binding.json").exists()


@pytest.mark.parametrize("change", ["bytes", "source", "quote", "request", "context", "author", "schema", "coverage", "gap"])
def test_invalid_readings_refuse(reading, change):
    request, answer, _ = reading
    row = answer["challenges"][0]
    if change == "bytes":
        (request / "corpus.txt").write_bytes(b"changed")
    elif change == "source":
        row["source_id"] = "wrong"
    elif change == "quote":
        row["candidate_quote"] = "Absent text"
    elif change == "request":
        answer["request"] = "old request"
    elif change == "context":
        answer["fresh_context"] = False
    elif change == "author":
        answer["reviewer"] = "author"
    elif change == "schema":
        answer["verification"]["references_verified"] = "true"
    elif change == "coverage":
        answer["challenges"] = []
    else:
        row["outcome"] = "unresolved"
        answer["verification"]["publication_allowed"] = True
    with pytest.raises(ValueError):
        submit(reading)


def test_historical_transport_refuses_even_outside_engineering_mode(monkeypatch):
    monkeypatch.delenv("WMED_ENGINEERING_OFFLINE", raising=False)
    with pytest.raises(EngineeringOfflineViolation):
        require_external_call_allowed("model provider")


@pytest.fixture
def independent_reading(reading):
    from wmed.review.local import FILES, instruction_request, read_bundle

    original, primary, path = reading
    files = read_bundle(original, FILES)
    meta = json.loads(files["review.json"])
    files["review.json"] = encode({**meta, "instruction_protocol": "Read the exact instructions."})
    request = store(original.parent, files)
    primary["request"] = request.name
    path.write_bytes(encode(primary))
    handoff = instruction_request(request)
    assert {f.name for f in handoff.iterdir()} == {
        "candidate.md", "packet.json", "corpus.txt", "identity.txt", "instructions.md", "hashes.json"}
    answer = {"request": (handoff / "identity.txt").read_text().strip(), "reviewer": "instruction reader",
              "fresh_context": True, "coverage": "Read the whole candidate.",
              "rows": [{"id": "H1", "candidate_quote": "A descriptive observation.", "outcome": "supported",
                        "sources": [{"source_id": "study", "source_quote": "Original description."}],
                        "reason": "The statement accurately describes the observation."}]}
    return request, path, answer


def test_both_readings_bound_and_conflicts_held(independent_reading):
    request, path, answer = independent_reading
    second = path.with_name("second.json")
    for outcome in ("supported", "contradicted", "unresolved"):
        answer["rows"][0]["outcome"] = outcome
        second.write_bytes(encode(answer))
        result = finish(request, path, second)
        summary = json.loads((result / "summary.json").read_bytes())
        assert summary["instruction_check"] == answer
        if outcome == "supported":
            binding = json.loads((result / "verification.binding.json").read_bytes())
            assert digest(path.read_bytes()) in binding["evaluation_run"]
            assert digest(second.read_bytes()) in binding["evaluation_run"]
        else:
            assert summary["open_instruction_ids"] == ["H1"]
            assert not (result / "verification.json").exists()


@pytest.mark.parametrize("change", ["missing", "reviewer", "writer", "identity", "wording", "attribution", "empty"])
def test_second_reader_must_be_independent_and_source_bound(independent_reading, change):
    request, path, answer = independent_reading
    row = answer["rows"][0]
    if change == "empty":
        answer["rows"] = []
    if change == "reviewer":
        answer["reviewer"] = " SEPARATE reader "
    if change == "writer":
        answer["reviewer"] = "author"
    if change == "identity":
        answer["request"] = "wrong"
    if change == "wording":
        row["candidate_quote"] = "Paraphrased wording."
    if change == "attribution":
        row["sources"][0]["source_id"] = "different study"
    second = path.with_name("second.json")
    second.write_bytes(encode(answer))
    with pytest.raises(ValueError):
        finish(request, path, None if change == "missing" else second)


def test_primary_reader_can_validate_renamed_handoff_before_return(reading, tmp_path):
    import shutil
    from wmed.review.local import check_primary
    request, answer, _ = reading
    handoff = shutil.copytree(request, tmp_path / 'primary')
    response = tmp_path / 'my-response.json'
    response.write_text(json.dumps(answer))
    check_primary(handoff, response)
    assert {p.name for p in handoff.iterdir()} == {p.name for p in request.iterdir()}
    answer['challenges'][0]['source_quote'] = 'invented passage'
    response.write_text(json.dumps(answer))
    with pytest.raises(ValueError, match='attributed source'):
        check_primary(handoff, response)


def test_independent_reader_can_check_renamed_handoff_with_open_findings(independent_reading, tmp_path):
    import shutil
    from wmed.review.local import check_instruction, instruction_request

    request, _, answer = independent_reading
    handoff = shutil.copytree(instruction_request(request), tmp_path / "independent")
    response = tmp_path / "my-instructions.json"
    answer["rows"][0]["outcome"] = "contradicted"
    response.write_bytes(encode(answer))
    assert check_instruction(handoff, response) == ["H1"]
    answer["rows"][0]["sources"][0]["source_quote"] = "invented passage"
    response.write_bytes(encode(answer))
    with pytest.raises(ValueError, match="named original"):
        check_instruction(handoff, response)
    (handoff / "candidate.md").write_text("changed")
    with pytest.raises(ValueError, match="material changed"):
        check_instruction(handoff, response)


def test_packet_claim_collision_stops_the_local_review():
    from wmed.models.evidence import EvidencePacket
    from wmed.review.local import check_packet_corpus
    claim = dict(id="V16", category="diagnosis", claim="An observation.",
                 source_ids=["study"], evidence_strength="descriptive", confidence="moderate")
    packet = EvidencePacket.model_validate(dict(topic_id="eye", generated_at="2026-01-01T00:00:00Z",
        evidence_through="2026-01-01", sources=[dict(source_id="study", type="guideline", evidence_tier=1)],
        claims=[claim, {**claim, "claim": "Another observation."}]))
    with pytest.raises(ValueError, match="duplicate claim id: V16"):
        check_packet_corpus(packet, '<source id="study">\nA source.\n</source>')


def test_supported_uncertainty_is_distinct_from_an_open_instruction():
    from wmed.review.instruction_check import validate_physician_note
    candidate = 'Arrange immediate transfer and consult the receiving service.'
    row = dict(outcome='supported', physician_review=dict(question='Who selects the destination?',
               decision_owner='Receiving service', interim_action_quote=candidate))
    validate_physician_note(row, candidate)
    for outcome in ('unresolved', 'contradicted'):
        with pytest.raises(ValueError):
            validate_physician_note(dict(row, outcome=outcome), candidate)
    with pytest.raises(ValueError):
        validate_physician_note(row, 'Wait here.')


def test_local_packet_includes_uncited_late_pages_and_preserves_background_limits():
    from types import SimpleNamespace as NS
    from wmed.evidence.corpus_policy import CorpusPolicyConfig, Tier, plan_corpus

    packet = NS(sources=[NS(source_id=s) for s in ("guide", "manual")],
                claims=[], numeric_claims=[], mechanistic_claims=[])
    artifact = NS(excerpts=[], mappings=[])
    texts = {"guide": "a" * 500 + " Late table", "manual": "b" * 400 + " Regional annex",
             "background": "c" * 400 + " Outside packet"}
    tiers = {"guide": Tier.TIER1, "manual": Tier.TIER3, "background": Tier.TIER3}
    cfg = CorpusPolicyConfig(per_source_cap=80, tier1_cap=100, total_cap=800, tier3_lead_chars=40)
    args = (packet, artifact, texts, {}, tiers, cfg)
    archived = plan_corpus(*args)
    assert "Regional annex" not in archived.text
    full = plan_corpus(*args, complete_packet=True, derived={"manual": "Table header index"})
    assert not full.diagnostics.failures
    assert texts["guide"] in full.text and texts["manual"] in full.text
    assert "Table header index" in full.text and "Outside packet" not in full.text
    assert tiers["manual"] is Tier.TIER3 and cfg.total_cap == 800
    assert plan_corpus(*args).text == archived.text
    stale = dict(source_id="manual", start=0, end=4, text="xxxx")
    assert plan_corpus(*args, complete_packet=True, pinned=[stale]).diagnostics.failures
    texts["manual"] = None
    assert plan_corpus(*args, complete_packet=True).diagnostics.failures


def test_release_requires_complete_empty_lists_even_if_verdict_passes():
    from wmed.review.local import paired_review_holds

    clear = dict(status="pass", open_challenges=[], open_instruction_ids=[], unreviewed_sections=[])
    assert paired_review_holds(clear) == []
    assert paired_review_holds(dict(clear, status="partial review"))
    for field in ("open_challenges", "open_instruction_ids", "unreviewed_sections"):
        assert paired_review_holds({k: v for k, v in clear.items() if k != field})
        assert paired_review_holds(dict(clear, **{field: None}))
    assert paired_review_holds(dict(clear, open_challenges=["S03"], open_instruction_ids=["H09"])) == [
        "open chapter challenges S03", "open instruction checks H09"
    ]


def test_curriculum_identity_requires_current_domain():
    topic = Topic(id="tox-plants", domain="plants", title="Toxic Plants")
    curr = Curriculum(topics={topic.id: topic})
    valid = {"id": topic.id, "domain": "plants"}
    check_curriculum_identity(curr, topic.id, valid)
    for fm in (None, {"id": topic.id}, dict(valid, id="other"), dict(valid, domain="envenomation")):
        with pytest.raises(ValueError):
            check_curriculum_identity(curr, topic.id, fm)
    with pytest.raises(ValueError, match="Unknown curriculum topic"):
        check_curriculum_identity(curr, "other", valid)


def test_explicit_corpus_lines_must_be_within_a_cited_source():
    from wmed.models.evidence import EvidencePacket
    from wmed.review.local import check_packet_corpus

    packet = EvidencePacket.model_validate(dict(
        topic_id="test", generated_at="2026-01-01T00:00:00Z", evidence_through="2026-01-01",
        sources=[dict(source_id="a", type="guideline", evidence_tier=1)],
        claims=[dict(id="A", category="diagnosis", claim="Observation", source_ids=["a"],
                     evidence_strength="Table 12, corpus 2–3, 1C.", confidence="high")],
        numeric_claims=[dict(claim_id="N", type="other", statement="Count", source_ids=["a"],
                             source_location="Corpus.txt lines L2-L3")]))
    corpus = '<source id="a">\nFirst\nSecond\n</source>\n<source id="b">\nOther\n</source>'
    check_packet_corpus(packet, corpus)
    packet.numeric_claims[0].source_location = "corpus 2, 3 and 6"
    with pytest.raises(ValueError, match="N: corpus 6 outside"):
        check_packet_corpus(packet, corpus)
    packet.numeric_claims[0].source_location = "Chapter 11, pages 6–10"
    for invalid in ("3–6", "6", "0", "3–2", "9", "1"):
        packet.claims[0].evidence_strength = f"corpus {invalid}"
        with pytest.raises(ValueError, match="A: corpus .* outside"):
            check_packet_corpus(packet, corpus)
