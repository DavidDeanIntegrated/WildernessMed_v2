import { defineCollection, z } from "astro:content";
import editions from "../../audit/editions.json";
import { glob } from "astro/loaders";

/** Published, verified chapters — the ONLY content source for topic pages.
 *  The pipeline's publication gate is what puts files here; the site never
 *  renders drafts or quarantined material. */
/** Structured clinical summary (pipeline: wmed/models/clinical.py). Every
 *  item is bound to packet claim ids; `source_ids` are derived by the pipeline
 *  and are the complete evidence context; `display_source_ids` is a subset the
 *  page may cite inline. The site renders this block when present and NEVER
 *  infers any of it from prose. */
const structuredClaim = z.object({
  text: z.string(),
  claim_ids: z.array(z.string()).min(1),
  source_ids: z.array(z.string()).min(1),
  display_source_ids: z.array(z.string()).default([]),
  qualifier: z.string().nullable().optional(),
});
const doseRegimen = z.object({
  numeric_claim_id: z.string(),
  // Further numeric claims completing a coherent regimen (dose / interval /
  // count stated as separate packet facts). Provenance already folded into
  // source_ids by the pipeline; the page never re-derives it.
  supporting_claim_ids: z.array(z.string()).default([]),
  indication: z.string(),
  population: z.string().nullable().optional(),
  dose: z.string(),
  route: z.string().nullable().optional(),
  frequency: z.string().nullable().optional(),
  qualifier: z.string().nullable().optional(),
  source_ids: z.array(z.string()).min(1),
  display_source_ids: z.array(z.string()).default([]),
});
const clinicalSummary = z.object({
  schema_version: z.literal(1),
  entries: z
    .array(
      z.object({
        id: z.string(),
        label: z.string(),
        kind: z.enum(["syndrome", "situation", "principle"]),
        urgency: z.enum(["emergency", "urgent", "routine"]).nullable().optional(),
        urgency_claim_ids: z.array(z.string()).default([]),
        diagnostic_clues: z.array(structuredClaim).default([]),
        immediate_actions: z.array(structuredClaim).default([]),
        medications: z
          .array(
            z.object({
              drug: z.string(),
              role: z.enum(["first_line", "alternative", "adjunct", "prophylaxis"]).nullable().optional(),
              role_claim_ids: z.array(z.string()).default([]),
              regimens: z.array(doseRegimen).min(1),
            }),
          )
          .default([]),
        evacuation_criteria: z.array(structuredClaim).default([]),
        treatment_targets: z.array(structuredClaim).default([]),
        contraindications: z.array(structuredClaim).default([]),
        warnings: z.array(structuredClaim).default([]),
      }),
    )
    .min(1),
});

const reports = defineCollection({
  // WMED_REPORTS_DIR lets a preview build read a scratch copy of the reports
  // (never used by the production build, which has no such variable).
  loader: glob({ base: "../knowledge/reports", pattern: "*.md" }),
  schema: z.object({
    id: z.string(),
    title: z.string(),
    domain: z.string(),
    created: z.string(),
    last_updated: z.string(),
    evidence_through: z.string(),
    status: z.enum(["published", "draft"]),
    published: z.string().optional(),
    sources: z.array(z.string()),
    related: z.array(z.string()).default([]),
    verification: z.object({
      automated: z.boolean(),
      /** The PUBLICATION-BOUND verification: the record whose digest authorized
       *  publication. For a chapter that went through post-verification routing
       *  this is NOT the verifier's own verdict — `raw_verdict` is. */
      verdict: z.string(),
      /** Lineage. Optional because chapters published before durable raw
       *  provenance existed carry neither, and must still parse and render. */
      sha256: z.string().optional(),
      raw_verdict: z.string().optional(),
      raw_sha256: z.string().optional(),
      verified_on: z.string(),
      human_reviewed: z.boolean(),
    }).optional(),
    /** Present only when publication rested on an adjudicated final acceptance
     *  rather than a publishable verifier verdict. Optional: chapters published
     *  on the verifier-direct path have no such block, and must still parse. */
    acceptance: z
      .object({
        status: z.string(),
        physician_reviewed: z.boolean(),
        publication_basis: z.string(),
        candidate_sha256: z.string(),
      })
      .optional(),
    /** Optional: chapters published before the block existed have none and
     *  render their markdown field summary instead. */
    clinical_summary: clinicalSummary.optional(),
  }).superRefine((fm, ctx) => {
    const edition = editions[fm.id as keyof typeof editions];
    const valid = fm.status === "published"
      ? edition?.status === "original_publication" && fm.published && fm.verification
      : edition?.status === "needs_physician_review";
    if (!valid) ctx.addIssue({ code: "custom", message: "Chapter lacks its registered edition provenance" });
  }),
});

const updates = defineCollection({
  loader: glob({ base: "../knowledge/changelog", pattern: "CHANGELOG.md" }),
  schema: z.object({}).passthrough(),
});

/** Structured teaching cases (spec §24). Mirrors the pipeline's pydantic
 *  model — `wmed validate` is the authority; this schema is the site's own
 *  guard so malformed YAML fails the build rather than rendering. */
const cases = defineCollection({
  loader: glob({ base: "../knowledge/cases", pattern: "*.yaml" }),
  schema: z.object({
    id: z.string(),
    topic: z.string(),
    difficulty: z.enum(["foundational", "intermediate", "advanced"]).default("intermediate"),
    scenario: z.string(),
    questions: z
      .array(
        z.object({
          question: z.string(),
          answer: z.string(),
          teaching_point: z.string().optional(),
        }),
      )
      .min(1),
    teaching_points: z.array(z.string()).default([]),
    source_ids: z.array(z.string()).min(1),
    derived_from: z.string().optional(),
    human_reviewed: z.boolean().default(false),
  }),
});

/** Decision algorithms as DATA (spec §25): one definition renders as an
 *  interactive tree, a text algorithm, and a print card. Bare `yes:`/`no:`
 *  keys are booleans in YAML 1.1, so both forms are accepted here too. */
const algorithmNode = z
  .object({
    id: z.string(),
    question: z.string().optional(),
    yes: z.string().optional(),
    no: z.string().optional(),
    outcome: z.string().optional(),
    detail: z.string().optional(),
    urgent: z.boolean().default(false),
  })
  .passthrough()
  .transform((n: Record<string, unknown>) => ({
    ...n,
    yes: (n.yes ?? n["true"]) as string | undefined,
    no: (n.no ?? n["false"]) as string | undefined,
  }));

const algorithms = defineCollection({
  loader: glob({ base: "../knowledge/algorithms", pattern: "*.yaml" }),
  schema: z.object({
    id: z.string(),
    title: z.string(),
    topic: z.string(),
    start: z.string(),
    nodes: z.array(algorithmNode).min(1),
    source_ids: z.array(z.string()).min(1),
    derived_from: z.string().optional(),
    human_reviewed: z.boolean().default(false),
  }),
});

export const collections = { reports, updates, cases, algorithms };
