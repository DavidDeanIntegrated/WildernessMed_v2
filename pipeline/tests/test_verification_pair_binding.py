"""A verification licenses only the artifacts it actually evaluated.

INVARIANT UNDER TEST
    Acceptance and publication require an immutable, content-addressed binding
    proving which candidate BYTES and which packet BYTES a verification read.
    Path, filename, run directory and acceptance-time association prove nothing.

THE DEFECT THIS CLOSES
    `VerificationRecord` carries no candidate or packet identity, and its run
    artifact stores only a `draft_file` PATHNAME. `FinalAcceptanceRecord` does
    carry all three digests, but it is assembled at acceptance time from
    whatever the operator supplies, so it restates a triple rather than proving
    one; publication then checked the acceptance record against the artifacts in
    hand, which catches a mismatched record and not a mis-attributed
    verification. Demonstrated generically: a stubbed PASS produced against one
    pair accepted AND cleared publication for a different pair whose chapter had
    gained "Drug A may be given to any patient regardless of contraindications"
    — no number, no citation problem, nothing deterministic to catch, and no
    verifier had ever read it.

WHY TWO CLEAN PASSES SHARE A DIGEST
    `verification_digest` covers the verifier's CONCLUSIONS. Two evaluations
    that conclude the same thing are the same record, and that is correct. The
    binding is what distinguishes what they read, so tests below pin that V1 and
    V2 may share a digest while B1 and B2 must not.

Generic throughout: toxin X, Drug A, Drug B. No model calls, no network.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from wmed.models.run import VerificationRecord
from wmed.publication.identity import candidate_digest, packet_digest, verification_digest
from wmed.verification.binding import (
    BINDING_SUFFIX,
    BindingError,
    BindingKind,
    binding_digest,
    binding_path,
    derived_binding,
    direct_binding,
    parse_binding,
    resolve_binding,
    write_binding,
)

TOPIC = "toxin-x-exposure"


def chapter(extra: str = "") -> str:
    return (
        "---\nid: toxin-x-exposure\ntitle: Toxin X Exposure\nstatus: draft\n"
        "sources:\n- src-a\n---\n\n"
        f"## Management\n\nDrug A treats toxin X. [@src-a]{extra}\n\n"
        "## References\n\n- **src-a.** *A study of Drug A.*\n"
    )


C1 = chapter()
#: The sentence no verifier read. Deterministically invisible on purpose.
C2 = chapter(" Drug A may be given to any patient regardless of contraindications.")


def packet(sources: list[str]) -> str:
    return json.dumps(
        {
            "topic_id": TOPIC, "generated_at": datetime.now(UTC).isoformat(),
            "evidence_through": "2026-01-01",
            "sources": [
                {"source_id": s, "type": "clinical practice guideline", "evidence_tier": 1}
                for s in sources
            ],
            "claims": [], "numeric_claims": [], "mechanistic_claims": [],
            "controversies": [], "knowledge_gaps": [],
        },
        indent=2,
    )


P1, P2 = packet(["src-a", "src-b"]), packet(["src-a", "src-b", "src-c"])


def record(**kw) -> VerificationRecord:
    d = {
        "topic_id": TOPIC, "verdict": "pass",
        "critical_errors": [], "major_errors": [], "minor_errors": [],
        "numeric_claims_verified": True, "references_verified": True,
        "guideline_currency_verified": True, "publication_allowed": True, "issues": [],
    }
    d.update(kw)
    return VerificationRecord.model_validate(d)


V1 = record()
#: A DIFFERENT evaluation that reached the same conclusions.
V2 = record()


@pytest.fixture
def repo(tmp_path):
    from wmed.paths import RepoPaths

    p = RepoPaths(tmp_path)
    for d in (p.verification, p.runs / f"2026-01-01T000000-{TOPIC}", p.knowledge / "published"):
        d.mkdir(parents=True, exist_ok=True)
    return p


def place(paths, b, name="verification-x.json"):
    run = paths.runs / f"2026-01-01T000000-{TOPIC}"
    return write_binding(binding_path(run / name), b)


# ---------------------------------------------------------------------------
# 1-3. The exploit, the correct pair, and why the digests differ
# ---------------------------------------------------------------------------


def test_1_a_binding_for_one_pair_does_not_license_another(repo):
    place(repo, direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1))
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=C2, packet_text=P2, record=V1)
    assert e.value.kind == "candidate_mismatch"


def test_2_the_pair_it_was_made_for_resolves(repo):
    b = direct_binding(TOPIC, candidate_text=C2, packet_text=P2, record=V2)
    place(repo, b)
    got = resolve_binding(repo, TOPIC, candidate_text=C2, packet_text=P2, record=V2)
    assert binding_digest(got) == binding_digest(b)
    assert got.binding_kind is BindingKind.DIRECT_EVALUATION


def test_3_identical_verdicts_share_a_verification_digest_but_not_a_binding():
    """Intentional. Do not "fix" this by forcing verification digests apart:
    two evaluations that concluded the same thing ARE the same record."""
    assert verification_digest(V1) == verification_digest(V2)
    b1 = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    b2 = direct_binding(TOPIC, candidate_text=C2, packet_text=P2, record=V2)
    assert binding_digest(b1) != binding_digest(b2)
    assert b1.candidate_bytes_sha256 != b2.candidate_bytes_sha256
    assert b1.evidence_packet_sha256 != b2.evidence_packet_sha256


# ---------------------------------------------------------------------------
# 4-8. Every way the pair can be wrong
# ---------------------------------------------------------------------------


def test_4_a_changed_candidate_is_refused(repo):
    place(repo, direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1))
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=C2, packet_text=P1, record=V1)
    assert e.value.kind == "candidate_mismatch"


def test_5_a_changed_packet_is_refused(repo):
    place(repo, direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1))
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P2, record=V1)
    assert e.value.kind == "packet_mismatch"


def test_6_a_binding_for_another_verification_is_refused(repo):
    other = record(verdict="pass_with_revisions", publication_allowed=False)
    b = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=other)
    p = place(repo, b)
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1, explicit=p)
    assert e.value.kind == "verification_mismatch"


def test_7_no_binding_at_all_fails_closed(repo):
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    assert e.value.kind == "missing"
    # And nothing rescues it from a pathname or a run directory.
    assert "draft_file" not in e.value.detail


def test_8_a_tampered_binding_is_refused(repo):
    b = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    p = place(repo, b)
    d = json.loads(p.read_text())
    d["candidate_bytes_sha256"] = hashlib.sha256(C2.encode()).hexdigest()
    p.write_text(json.dumps(d, indent=2))
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    assert e.value.kind == "candidate_mismatch"

    p.write_text("{not json")
    with pytest.raises(BindingError) as e2:
        resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    assert e2.value.kind == "malformed"


def test_8b_bindings_for_other_pairs_are_filtered_by_content_not_guessed(repo):
    """Two bindings name one verification digest but describe different pairs.
    Discovery keeps only the one whose candidate AND packet bytes are the ones
    in hand — content, not a guess — and a pair neither evaluated is refused."""
    a = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    place(repo, a, "a.json")
    place(repo, direct_binding(TOPIC, candidate_text=C2, packet_text=P2, record=V1), "b.json")
    got = resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    assert binding_digest(got) == binding_digest(a)
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=C2, packet_text=P1, record=V1)
    assert e.value.kind == "packet_mismatch"
    with pytest.raises(BindingError) as e2:
        resolve_binding(repo, TOPIC, candidate_text=C1 + "x", packet_text=P1, record=V1)
    assert e2.value.kind == "candidate_mismatch"


# ---------------------------------------------------------------------------
# 9. Paths are navigation, not identity
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["verification-x.json", "v-routed.json", "copy.bin.json",
                                  "anything-at-all.json"])
def test_9_the_binding_means_the_same_under_any_filename(repo, name):
    b = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    p = place(repo, b, name)
    got = resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1, explicit=p)
    assert binding_digest(got) == binding_digest(b)


def test_9b_a_byte_identical_copy_elsewhere_resolves_identically(repo, tmp_path):
    b = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    p = place(repo, b)
    other = tmp_path / "somewhere" / "else.json"
    other.parent.mkdir(parents=True, exist_ok=True)
    other.write_text(p.read_text())
    a = resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1, explicit=p)
    c = resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1, explicit=other)
    assert binding_digest(a) == binding_digest(c)


# ---------------------------------------------------------------------------
# 10. The snapshot rule
# ---------------------------------------------------------------------------


def test_10_the_binding_describes_the_bytes_that_were_evaluated(repo, tmp_path):
    """`direct_binding` takes the TEXT that was passed to the verifier, never a
    path, so a file changing afterwards cannot retro-fit the binding. This is
    the whole reason `verify` snapshots both inputs before the model call."""
    draft = tmp_path / "draft.md"
    draft.write_text(C1)
    evaluated = draft.read_text()          # the snapshot the verifier would get
    draft.write_text(C2)                   # the file changes underneath
    b = direct_binding(TOPIC, candidate_text=evaluated, packet_text=P1, record=V1)
    assert b.candidate_bytes_sha256 == hashlib.sha256(C1.encode()).hexdigest()
    with pytest.raises(BindingError) as e:
        resolve_binding(repo, TOPIC, candidate_text=draft.read_text(), packet_text=P1,
                        record=V1, explicit=write_binding(tmp_path / f"b{BINDING_SUFFIX}", b))
    assert e.value.kind == "candidate_mismatch"


# ---------------------------------------------------------------------------
# 11-12. Routing inherits or fails closed
# ---------------------------------------------------------------------------


def test_11_a_derived_record_inherits_the_pair_it_never_read(repo):
    raw = record(verdict="research_required", publication_allowed=False)
    braw = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=raw)
    bound = record(verdict="pass_with_revisions", publication_allowed=False)
    bd = derived_binding(braw, bound)
    assert bd.binding_kind is BindingKind.DERIVED_VERIFICATION
    assert bd.candidate_bytes_sha256 == braw.candidate_bytes_sha256
    assert bd.evidence_packet_sha256 == braw.evidence_packet_sha256
    assert bd.verification_sha256 == verification_digest(bound)
    assert bd.source_verification_sha256 == verification_digest(raw)
    assert bd.source_binding_sha256 == binding_digest(braw)
    place(repo, bd, "v-routed.json")
    got = resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=bound)
    assert binding_digest(got) == binding_digest(bd)


def test_12_a_derived_binding_must_name_its_source(repo):
    """A derived record with no source is a pair asserted from nowhere."""
    bd = derived_binding(
        direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1), V2
    )
    p = place(repo, bd, "v-routed.json")
    d = json.loads(p.read_text())
    d["source_binding_sha256"] = None
    p.write_text(json.dumps(d, indent=2))
    with pytest.raises(BindingError) as e:
        parse_binding(p)
    assert e.value.kind == "malformed"


# ---------------------------------------------------------------------------
# 13-14. Revision, and state independence
# ---------------------------------------------------------------------------


def test_13_reverification_after_a_revision_binds_the_new_pair(repo):
    """Revise C1 to C2, re-verify against P2, and BOTH evaluations conclude
    PASS — so both bindings name the same verification digest while describing
    different pairs. Discovery selects by the pair in hand as well as the
    digest, so the revised pair resolves to its own evaluation with no
    explicit file (the GI #12/#14 defect of 2026-09-17), and the pre-revision
    binding still refuses it when named."""
    b1 = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    b2 = direct_binding(TOPIC, candidate_text=C2, packet_text=P2, record=V2)
    place(repo, b1, "v1.json")
    p2 = place(repo, b2, "v2.json")
    assert verification_digest(V1) == verification_digest(V2)

    auto = resolve_binding(repo, TOPIC, candidate_text=C2, packet_text=P2, record=V2)
    assert binding_digest(auto) == binding_digest(b2)
    assert binding_digest(
        resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    ) == binding_digest(b1)

    got = resolve_binding(repo, TOPIC, candidate_text=C2, packet_text=P2, record=V2, explicit=p2)
    assert got.candidate_bytes_sha256 == hashlib.sha256(C2.encode()).hexdigest()
    assert got.evidence_packet_sha256 == packet_digest(P2)
    # And the pre-revision binding still refuses the revised pair.
    p1 = repo.runs / f"2026-01-01T000000-{TOPIC}" / f"v1{BINDING_SUFFIX}"
    with pytest.raises(BindingError) as e2:
        resolve_binding(repo, TOPIC, candidate_text=C2, packet_text=P2, record=V2, explicit=p1)
    assert e2.value.kind == "candidate_mismatch"


def test_14_nothing_about_the_binding_depends_on_topic_state(repo):
    b = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    place(repo, b)
    for status in ("researched", "drafted", "failed", "quarantined", "verified", "published"):
        (repo.state / "topics-state.yaml").parent.mkdir(parents=True, exist_ok=True)
        (repo.state / "topics-state.yaml").write_text(
            f"{TOPIC}:\n  status: {status}\n  last_researched: '2026-01-01'\n"
            f"  evidence_through: '2026-01-01'\n  human_reviewed: false\n"
        )
        got = resolve_binding(repo, TOPIC, candidate_text=C1, packet_text=P1, record=V1)
        assert binding_digest(got) == binding_digest(b), status


# ---------------------------------------------------------------------------
# 15-16. The gates
# ---------------------------------------------------------------------------


def gate(candidate, pair_error):
    from wmed.models.run import ReportMeta
    from wmed.publication.gate import can_publish

    meta = ReportMeta(clinical_summary_ok=True, 
        topic_id=TOPIC, schema_valid=True, has_frontmatter=True, evidence_packet_valid=True,
        tier_policy_ok=True, mechanism_ok=True, semantics_ok=True,
    )
    return can_publish(meta, V1, candidate_text=candidate, pair_binding_error=pair_error)


def test_15_acceptance_blocks_on_every_binding_failure():
    from wmed.verification.acceptance import evaluate

    for kind, criterion in (
        ("missing", "verification_pair_binding_missing"),
        ("candidate_mismatch", "verification_candidate_mismatch"),
        ("packet_mismatch", "verification_packet_mismatch"),
        ("verification_mismatch", "verification_binding_mismatch"),
        ("malformed", "verification_binding_malformed"),
        ("ambiguous", "verification_binding_ambiguous"),
    ):
        res = evaluate(V1, candidate_markdown=C1, unlinked_citation_ids=[],
                       pair_binding_error=(kind, "detail"))
        assert criterion in {b.criterion for b in res.blockers}, kind


def test_16_publication_refuses_an_unproven_pair_whatever_the_basis():
    assert not gate(C1, ("missing", "no binding names this verification")).allowed
    reasons = gate(C1, ("candidate_mismatch", "bytes differ")).reasons
    assert any("VERIFICATION_PAIR_BINDING (candidate_mismatch)" in r for r in reasons)
    # With the pair proven, this condition contributes nothing.
    assert not any("VERIFICATION_PAIR_BINDING" in r for r in gate(C1, None).reasons)


def test_17_an_unsupplied_binding_is_recorded_as_unevaluated_not_passed():
    """"We did not check" and "we checked and it was fine" must never look the
    same — the acceptance module's own rule."""
    from wmed.verification.acceptance import evaluate

    res = evaluate(V1, candidate_markdown=C1, unlinked_citation_ids=[])
    assert any("verification pair binding" in n for n in res.not_evaluated)


# ---------------------------------------------------------------------------
# 18-24. The acceptance record names the binding, not just the triple
# ---------------------------------------------------------------------------


def acceptance(**kw):
    """A final acceptance for C1/P1/V1, with whatever binding is named."""
    from datetime import date

    from wmed.models.acceptance import (
        AcceptanceResult,
        CoverageSummary,
        EditorialIntegrity,
        EditorialIntegrityStatus,
        FinalAcceptanceRecord,
        PhysicianApproval,
    )

    d = {
        "topic_id": TOPIC,
        "candidate_sha256": candidate_digest(C1),
        "verification_sha256": verification_digest(V1),
        "evidence_packet_sha256": packet_digest(P1),
        "verification_verdict": V1.verdict,
        "verification_run": "run",
        "medical_acceptance": AcceptanceResult(topic_id=TOPIC, accepted=True),
        "coverage": CoverageSummary(
            contract_domain="clinical_management", requirements_total=1,
            requirements_covered=1, groups_total=1, groups_covered=1,
        ),
        "editorial": EditorialIntegrity(
            status=EditorialIntegrityStatus.PASSED, comparison="clean"
        ),
        "physician": PhysicianApproval(
            approved=True, reviewer="physician", decided_on=date(2026, 9, 3),
            candidate_sha256=candidate_digest(C1),
        ),
    }
    d.update(kw)
    return FinalAcceptanceRecord.model_validate(d)


def publish_gate(acc, resolved_binding_digest, candidate=C1):
    from wmed.models.run import ReportMeta
    from wmed.publication.gate import can_publish

    meta = ReportMeta(clinical_summary_ok=True, 
        topic_id=TOPIC, schema_valid=True, has_frontmatter=True, evidence_packet_valid=True,
        tier_policy_ok=True, mechanism_ok=True, semantics_ok=True,
    )
    return can_publish(
        meta, V1, final_acceptance=acc, candidate_text=candidate,
        packet_text=P1, pair_binding_sha256=resolved_binding_digest,
    )


def test_18_publication_requires_the_acceptance_to_name_the_resolved_binding():
    b = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    good = acceptance(verification_pair_binding_sha256=binding_digest(b))
    assert not any(
        "ACCEPTANCE_VERIFICATION_BINDING" in r
        for r in publish_gate(good, binding_digest(b)).reasons
    )


def test_19_an_acceptance_naming_no_binding_is_refused():
    b = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    reasons = publish_gate(acceptance(), binding_digest(b)).reasons
    assert any("ACCEPTANCE_VERIFICATION_BINDING_MISSING" in r for r in reasons)


def test_20_a_swapped_binding_is_refused_though_every_digest_agrees():
    """The reason this field exists. B1 and B2 describe evaluations of
    DIFFERENT artifacts, yet their verification records conclude the same thing
    and therefore share a digest. Candidate, packet and verification all agree
    with the acceptance; only the binding disagrees."""
    b1 = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    b2 = direct_binding(TOPIC, candidate_text=C2, packet_text=P2, record=V2)
    assert verification_digest(V1) == verification_digest(V2)
    assert binding_digest(b1) != binding_digest(b2)

    accepted_on_b2 = acceptance(verification_pair_binding_sha256=binding_digest(b2))
    reasons = publish_gate(accepted_on_b2, binding_digest(b1)).reasons
    assert any("ACCEPTANCE_VERIFICATION_BINDING_MISMATCH" in r for r in reasons)


def test_21_the_acceptance_digest_moves_with_the_binding():
    """Same candidate, packet and verification; a different binding is a
    different acceptance. Intentional."""
    import hashlib

    b1 = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=V1)
    b2 = direct_binding(TOPIC, candidate_text=C2, packet_text=P2, record=V2)
    a1 = acceptance(verification_pair_binding_sha256=binding_digest(b1))
    a2 = acceptance(verification_pair_binding_sha256=binding_digest(b2))
    assert a1.candidate_sha256 == a2.candidate_sha256
    assert a1.verification_sha256 == a2.verification_sha256
    assert a1.evidence_packet_sha256 == a2.evidence_packet_sha256
    h = lambda a: hashlib.sha256(a.model_dump_json().encode()).hexdigest()
    assert h(a1) != h(a2)


def test_22_a_legacy_acceptance_parses_and_is_never_given_a_value():
    """Records written before pair binding stay readable, keep their bytes, and
    are not handed a fabricated binding."""
    import json

    from wmed.models.acceptance import FinalAcceptanceRecord

    legacy = json.loads(acceptance().model_dump_json(exclude_none=True))
    assert "verification_pair_binding_sha256" not in legacy
    back = FinalAcceptanceRecord.model_validate(legacy)
    assert back.verification_pair_binding_sha256 is None


PRIVATE_PUBLICATIONS = Path(__file__).resolve().parents[2] / "runs/inherited-releases/knowledge/published"


@pytest.mark.skipif(
    not (PRIVATE_PUBLICATIONS / "cold-hypothermia/final-acceptance.json").is_file(),
    reason="private original release archive not installed",
)
def test_23_the_live_acceptance_records_are_byte_stable():
    """Durable acceptance bytes must not move, and parsing must not inject a
    value that changes what they say. cold-hypothermia predates pair binding
    and names none; altitude-ams was republished on 2026-09-05 from a bound
    evaluation and names exactly that binding."""
    import hashlib
    import json

    from wmed.models.acceptance import FinalAcceptanceRecord

    for topic, want in (
        ("altitude-ams", "bf3cf3dbb8dc5961e581f85f84507d49286d95d1b0e2f5d17547eeb98b99ce1b"),
        ("cold-hypothermia", None),
    ):
        p = PRIVATE_PUBLICATIONS / topic / "final-acceptance.json"
        before = hashlib.sha256(p.read_bytes()).hexdigest()
        acc = FinalAcceptanceRecord.model_validate_json(p.read_text())
        assert acc.verification_pair_binding_sha256 == want
        assert ("verification_pair_binding_sha256" in json.loads(p.read_text())) == (want is not None)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == before
    altitude = PRIVATE_PUBLICATIONS / "altitude-ams/final-acceptance.json"
    assert hashlib.sha256(altitude.read_bytes()).hexdigest() == "8813814c1d0e9a6f7084f0a14dab4470fb101dd0e0a1414530d473fbb6fa60a6"


def test_24_a_routed_acceptance_names_the_bound_binding_not_the_raw_one():
    raw = record(verdict="research_required", publication_allowed=False)
    braw = direct_binding(TOPIC, candidate_text=C1, packet_text=P1, record=raw)
    bound = record(verdict="pass_with_revisions", publication_allowed=False)
    bbound = derived_binding(braw, bound)
    acc = acceptance(
        verification_sha256=verification_digest(bound),
        verification_pair_binding_sha256=binding_digest(bbound),
    )
    assert acc.verification_pair_binding_sha256 == binding_digest(bbound)
    assert acc.verification_pair_binding_sha256 != binding_digest(braw)
    # The raw evaluation stays reachable, through the derived binding itself.
    assert bbound.source_binding_sha256 == binding_digest(braw)
