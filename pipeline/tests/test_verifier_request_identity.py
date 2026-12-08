"""D-13 (cycle 010): the canonical verifier request identity names every semantic input; equivalent stages
produce equivalent identities; a store-driven corpus change or a scope-rendering change is a SEMANTIC difference;
run ids, paths and usage are incidental. Nothing here sends a request."""

from __future__ import annotations

import json

from wmed.models.evidence import EvidencePacket
from wmed.verification.request_identity import (
    IncidentalIdentity,
    build_identity,
    compare,
    corpus_composition,
    render_comparison,
    semantically_equivalent,
)
from wmed.verification.verifier import build_verifier_request

PACKET = {"topic_id": "t", "generated_at": "2026-09-17T00:00:00Z", "evidence_through": "2026-09-17", "sources": [{"source_id": "s1", "type": "guideline", "evidence_tier": 1}],
          "claims": [{"id": "c1", "category": "evacuation", "claim": "Descend.", "source_ids": ["s1"], "evidence_strength": "x", "confidence": "high"}],
          "numeric_claims": [], "evidence_gaps": []}
DRAFT = "---\nid: t\n---\n## Management\n\nDescend early.[@s1]\n"
CORPUS_A = ('<source id="s1" tier="2" representation="full">\nTitle: G\n---\nDescend early.\n</source>\n\n'
            '<source id="s9" tier="3" representation="lead">\nTitle: Background\n---\nlead text\n</source>')
CORPUS_B = CORPUS_A + '\n\n<source id="s10" tier="3" representation="lead">\nTitle: Added by an investigation\n---\nmore lead text\n</source>'


def _identity(corpus: str, scope: str = "scope v1", prompt: str = "{topic_id}: verify", draft: str = DRAFT, **inc):
    packet = EvidencePacket.model_validate(PACKET)
    req = build_verifier_request("t", draft, packet, corpus, prompt, contract=None, use_matrix=False, scope_text=scope)
    return build_identity(topic_id="t", draft_markdown=draft, packet_text=json.dumps(PACKET), packet=packet, corpus_text=corpus,
                          corpus_policy_version="corpus-policy-v3", prompt_template=prompt, prompt_template_name="verifier.md",
                          request=req, scope_text=scope, contract=None, engine="legacy", use_matrix=False, provider="openai",
                          model="gpt-5.6-sol", max_output_tokens=12000, behavior_identity={"combined": "x", "code": "c1", "prompts": "p1"},
                          incidental=IncidentalIdentity(**inc))


def test_equivalent_stages_produce_equal_semantic_identities_and_only_incidental_differences():
    a = _identity(CORPUS_A, run_id="run-1", candidate_path="/x/a.md", usage={"input_tokens": 10})
    b = _identity(CORPUS_A, run_id="run-2", candidate_path="/y/a.md", usage={"input_tokens": 11})
    assert a.semantic_digest == b.semantic_digest
    assert a.semantic.input_sha256 == b.semantic.input_sha256
    diffs = compare(a, b)
    assert diffs and all(d.classification == "incidental" for d in diffs)
    assert {d.field for d in diffs} == {"incidental.run_id", "incidental.candidate_path", "incidental.usage"}
    assert semantically_equivalent(a, b)


def test_a_tier3_source_added_to_the_store_between_calls_is_a_semantic_difference_named_by_source():
    a, b = _identity(CORPUS_A), _identity(CORPUS_B)
    assert not semantically_equivalent(a, b)
    diffs = {d.field: d for d in compare(a, b)}
    assert diffs["corpus_composition[s10]"].classification == "semantic" and diffs["corpus_composition[s10]"].a is None
    assert diffs["corpus_composition[s10]"].b["representation"] == "lead"
    assert diffs["corpus_sha256"].classification == "semantic" and diffs["input_sha256"].classification == "semantic"
    assert "corpus_composition[s1]" not in diffs and "corpus_composition[s9]" not in diffs, "unchanged sources are not reported"
    comp = corpus_composition(CORPUS_B)
    assert [(c.source_id, c.tier, c.representation) for c in comp] == [("s1", "2", "full"), ("s10", "3", "lead"), ("s9", "3", "lead")]
    assert all(c.block_sha256 and c.chars > 0 for c in comp)


def test_a_changed_scope_rendering_or_prompt_or_model_setting_is_semantic():
    a = _identity(CORPUS_A, scope="scope v1")
    b = _identity(CORPUS_A, scope="scope v1\nSections this chapter owes: A; B")
    fields = {d.field: d.classification for d in compare(a, b)}
    assert fields["scope_text_sha256"] == "semantic" and fields["scope_text_chars"] == "semantic" and fields["input_sha256"] == "semantic"
    c = _identity(CORPUS_A, prompt="{topic_id}: verify strictly")
    fields = {d.field: d.classification for d in compare(a, c)}
    assert fields["prompt_template_sha256"] == "semantic" and fields["instructions_sha256"] == "semantic"
    d = _identity(CORPUS_A)
    d.semantic.max_output_tokens = 30000
    assert {x.field for x in compare(a, d)} == {"max_output_tokens"}


def test_the_candidate_is_semantic_and_the_code_hash_alone_is_incidental():
    a = _identity(CORPUS_A)
    b = _identity(CORPUS_A, draft=DRAFT.replace("early", "immediately"))
    fields = {d.field: d.classification for d in compare(a, b)}
    assert fields["candidate_sha256"] == "semantic" and fields["input_sha256"] == "semantic"
    c = _identity(CORPUS_A)
    c.semantic.behavior_identity = {"combined": "y", "code": "c2", "prompts": "p1"}
    diffs = {d.field: d.classification for d in compare(a, c)}
    assert diffs == {"behavior_identity.combined": "incidental", "behavior_identity.code": "incidental"}
    c.semantic.behavior_identity["prompts"] = "p2"
    assert {d.field: d.classification for d in compare(a, c)}["behavior_identity.prompts"] == "semantic"
    table = render_comparison("v1", "v2", compare(a, b))
    assert "`candidate_sha256`" in table and "**semantic**" in table


def test_the_identity_digest_is_stable_across_serialisation():
    a = _identity(CORPUS_A)
    round_trip = type(a).model_validate_json(a.model_dump_json())
    assert round_trip.semantic_digest == a.semantic_digest
    assert round_trip.semantic.corpus_composition == a.semantic.corpus_composition
