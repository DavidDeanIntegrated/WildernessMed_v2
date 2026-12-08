/**
 * What the status banner is allowed to say about verification.
 *
 * INVARIANT UNDER TEST
 *   The page must never attribute to the adversarial verifier a verdict the
 *   verifier did not give. A chapter that went through post-verification
 *   routing carries two different records — the verifier's own, and the derived
 *   one whose digest authorized publication — and the banner has to show which
 *   is which.
 *
 * Accidental hypothermia is the live case: its verifier said `research_required`
 * and it was published bound to a routed `pass_with_revisions`. The banner used
 * to print the second under the label "Automated verification".
 *
 * Run with: npm test  (node --test, no network, no build)
 */

import assert from "node:assert/strict";
import test from "node:test";

import { verificationProvenance } from "../src/lib/provenance.mjs";

const ROUTED = {
  automated: true,
  verdict: "pass_with_revisions",
  sha256: "47852235ae560dae3caf332bea6419f4cbf453da4cd30a1d37c5bdcca991dc04",
  raw_verdict: "research_required",
  raw_sha256: "e7beb7a0edede34ace98e98a3af09d73987507292ce93b46d992eaab1e34229a",
  verified_on: "2026-09-01",
  human_reviewed: true,
};

const ADJUDICATED = { publication_basis: "adjudicated_final_acceptance" };

test("a routed publication shows the verifier's verdict, not the routed one", () => {
  const p = verificationProvenance(ROUTED, ADJUDICATED);
  assert.equal(p.verifierVerdict, "research_required");
  assert.equal(p.routedVerdict, "pass_with_revisions");
  assert.equal(p.routed, true);
  assert.equal(p.basis, "adjudicated_final_acceptance");
  assert.equal(p.verifierAuthorized, false);
  // The two labels carry different values — the whole point.
  assert.notEqual(p.verifierVerdict, p.routedVerdict);
});

test("raw == bound shows one verdict and invents no routing line", () => {
  const same = "47e97eebe763497d103d0e1b27a3ee09c31326ee8ccb1fc148edbe8c0830e5e1";
  const p = verificationProvenance(
    {
      automated: true,
      verdict: "research_required",
      sha256: same,
      raw_verdict: "research_required",
      raw_sha256: same,
      verified_on: "2026-08-30",
      human_reviewed: true,
    },
    ADJUDICATED,
  );
  assert.equal(p.verifierVerdict, "research_required");
  assert.equal(p.routed, false);
  assert.equal(p.routedVerdict, null);
});

test("a direct verifier PASS shows one verdict and the direct basis", () => {
  const same = "a".repeat(64);
  const p = verificationProvenance(
    {
      automated: true,
      verdict: "pass",
      sha256: same,
      raw_verdict: "pass",
      raw_sha256: same,
      verified_on: "2026-08-27",
      human_reviewed: false,
    },
    undefined,
  );
  assert.equal(p.verifierVerdict, "pass");
  assert.equal(p.routed, false);
  assert.equal(p.routedVerdict, null);
  assert.equal(p.verifierAuthorized, true);
  assert.equal(p.basis, "verifier_direct");
});

test("a legacy report without lineage keys still renders one honest line", () => {
  const p = verificationProvenance(
    { automated: true, verdict: "research_required", verified_on: "2026-08-30", human_reviewed: true },
    ADJUDICATED,
  );
  assert.equal(p.verifierVerdict, "research_required");
  assert.equal(p.routed, false);
  assert.equal(p.routedVerdict, null);
});

test("routing is decided by digests, not by verdict strings", () => {
  // Two DIFFERENT records that happen to share a verdict: routing did occur,
  // and a string comparison would have missed it.
  const p = verificationProvenance(
    {
      automated: true,
      verdict: "research_required",
      sha256: "b".repeat(64),
      raw_verdict: "research_required",
      raw_sha256: "c".repeat(64),
      verified_on: "2026-09-01",
      human_reviewed: true,
    },
    ADJUDICATED,
  );
  assert.equal(p.routed, true);
  assert.equal(p.routedVerdict, "research_required");
});

// ---------------------------------------------------------------------------
// publicationSummary: the headline a reader sees BEFORE any pipeline vocabulary.

import { publicationSummary } from "../src/lib/provenance.mjs";

const SAME = "47e97eebe763497d103d0e1b27a3ee09c31326ee8ccb1fc148edbe8c0830e5e1";

test("an adjudicated chapter leads with how it was published, not the verifier's miss", () => {
  const s = publicationSummary({
    verification: {
      automated: true,
      verdict: "research_required",
      sha256: SAME,
      raw_verdict: "research_required",
      raw_sha256: SAME,
      verified_on: "2026-08-30",
      human_reviewed: true,
    },
    acceptance: {
      status: "accepted",
      physician_reviewed: true,
      publication_basis: "adjudicated_final_acceptance",
    },
  });
  assert.equal(s.physicianReviewed, true);
  assert.equal(s.review, "Physician reviewed");
  assert.equal(s.basis, "Published after physician adjudication");
  // The verifier's own verdict is still exposed, verbatim, for the details block.
  assert.equal(s.verifier.verdict, "research_required");
  assert.equal(s.verifier.publishable, false);
  assert.equal(s.verifier.routed, false);
  assert.equal(s.publicationBasis, "adjudicated_final_acceptance");
});

test("a verifier-direct chapter is described by the pass it actually got", () => {
  const s = publicationSummary({
    verification: {
      automated: true,
      verdict: "pass",
      sha256: SAME,
      raw_verdict: "pass",
      raw_sha256: SAME,
      verified_on: "2026-09-03",
      human_reviewed: true,
    },
  });
  assert.equal(s.basis, "Published on a passing automated verification");
  assert.equal(s.verifier.verdict, "pass");
  assert.equal(s.verifier.publishable, true);
  assert.equal(s.publicationBasis, "verifier_direct");
  assert.equal(s.acceptanceStatus, null);
});

test("physician review pending is never softened", () => {
  const s = publicationSummary({
    verification: { automated: true, verdict: "pass", verified_on: "2026-09-03", human_reviewed: false },
  });
  assert.equal(s.physicianReviewed, false);
  assert.equal(s.review, "Physician review pending");
});

test("a routed publication keeps both verdicts in the details block", () => {
  const s = publicationSummary({ verification: ROUTED, acceptance: ADJUDICATED });
  assert.equal(s.verifier.verdict, "research_required");
  assert.equal(s.verifier.routedVerdict, "pass_with_revisions");
  assert.equal(s.verifier.routed, true);
});
