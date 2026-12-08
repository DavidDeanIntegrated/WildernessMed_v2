/**
 * What the status banner may say about a chapter's verification, and why.
 *
 * INVARIANT
 *   A published page must never put a verdict in the verifier's mouth that the
 *   verifier did not give. Two different objects exist:
 *
 *     RAW VERIFIER   the adversarial verifier's own output
 *     BOUND          the verification record whose digest authorized publication
 *
 *   After post-verification routing those differ — hypothermia's verifier said
 *   `research_required` and the record publication was bound to says
 *   `pass_with_revisions`. Showing the second under the label "Automated
 *   verification" was ambiguous in the one direction that matters.
 *
 * Pure over frontmatter so it can be tested without a build. Whether routing
 * happened is decided by DIGESTS, not verdict strings: two records can share a
 * verdict and still be different records.
 */

/**
 * @param {{verdict: string, sha256?: string, raw_verdict?: string, raw_sha256?: string}} verification
 * @param {{publication_basis?: string} | undefined} acceptance
 */
export function verificationProvenance(verification, acceptance) {
  const bound = verification.verdict;
  // Chapters published before lineage was recorded carry no `raw_verdict`.
  // For those the only verdict on record is the bound one, and claiming a
  // routing step we cannot see would be worse than showing one line.
  const raw = verification.raw_verdict ?? bound;
  const routed = Boolean(
    verification.raw_sha256 &&
      verification.sha256 &&
      verification.raw_sha256 !== verification.sha256,
  );
  return {
    /** The verdict the adversarial verifier itself returned. */
    verifierVerdict: raw,
    /** The derived state publication was bound to — null when none exists. */
    routedVerdict: routed ? bound : null,
    routed,
    /** True only when the verifier's own result authorized publication. */
    verifierAuthorized: !acceptance,
    basis: acceptance?.publication_basis ?? "verifier_direct",
  };
}

/**
 * The plain-language publication state shown at the TOP of a chapter, before
 * any pipeline vocabulary. Progressive disclosure, not reduced transparency:
 * everything `verificationProvenance` exposes still renders, inside the
 * expandable "How this chapter was verified" block.
 *
 * INVARIANT
 *   The headline must be true on its own. A chapter published on an
 *   adjudicated final acceptance is described by HOW IT WAS PUBLISHED
 *   ("after physician adjudication"), never by a verifier pass it did not get;
 *   a verifier-direct chapter is described by the pass it did get.
 *
 * @param {{
 *   verification: {verdict: string, sha256?: string, raw_verdict?: string, raw_sha256?: string, verified_on: string, human_reviewed: boolean},
 *   acceptance?: {status?: string, physician_reviewed?: boolean, publication_basis?: string},
 * }} fm
 */
export function publicationSummary(fm) {
  const p = verificationProvenance(fm.verification, fm.acceptance);
  const physicianReviewed = Boolean(fm.verification.human_reviewed);
  const adjudicated = Boolean(fm.acceptance);
  return {
    physicianReviewed,
    /** Top line beside the check mark. */
    review: physicianReviewed ? "Physician reviewed" : "Physician review pending",
    /** The one-sentence publication basis. */
    basis: adjudicated
      ? "Published after physician adjudication"
      : "Published on a passing automated verification",
    /** Longer form for the details block. */
    basisDetail: adjudicated
      ? "Every finding raised by the automated verifier was terminally adjudicated by a physician before publication."
      : "The adversarial verifier's own verdict authorized publication; no adjudication was required.",
    /** Full provenance for the disclosure block; verbatim pipeline vocabulary. */
    verifier: {
      verdict: p.verifierVerdict,
      verifiedOn: fm.verification.verified_on,
      /** Whether that verdict alone would have published the chapter. */
      publishable: p.verifierAuthorized,
      routedVerdict: p.routedVerdict,
      routed: p.routed,
    },
    publicationBasis: p.basis,
    acceptanceStatus: fm.acceptance?.status ?? null,
  };
}
