/**
 * The structured summary view model adds citation NUMBERS and nothing else.
 *
 * INVARIANTS UNDER TEST
 *   - numbers match the body's first-appearance order, i.e. the References list
 *   - every source the pipeline derived is kept; a display subset only narrows
 *     what is shown inline, never what is present
 *   - a chapter without the block is left to the markdown fallback: the remark
 *     plugin wraps its markdown summary; with the block it removes it
 *
 * Run with: npm test
 */
import assert from "node:assert/strict";
import test from "node:test";
import remarkParse from "remark-parse";
import { unified } from "unified";

import { citationOrder, cites, keyDoses, summaryView } from "../src/lib/clinical-summary.mjs";
import { remarkCitations, plainText } from "../src/lib/remark-citations.mjs";
import { remarkClinicalStructure } from "../src/lib/remark-structure.mjs";

const BODY = `## 30-Second Field Summary

- **HACE:** ataxia is an emergency. [@wms-2024]

## Management

Descend. [@wms-2024] Dexamethasone. [@wms-2024] [@label-1]

## References

- \`wms-2024\` — *Guideline.*
- \`label-1\` — *Label.*
`;

const BLOCK = {
  schema_version: 1,
  entries: [
    {
      id: "E01",
      label: "HACE",
      kind: "syndrome",
      urgency: "emergency",
      urgency_claim_ids: ["C25"],
      diagnostic_clues: [{ text: "Ataxia or altered mentation.", claim_ids: ["C15"], source_ids: ["wms-2024", "other-src"], display_source_ids: ["wms-2024"] }],
      immediate_actions: [{ text: "Immediate descent.", claim_ids: ["C25"], source_ids: ["wms-2024"], display_source_ids: [] }],
      medications: [
        {
          drug: "dexamethasone",
          role: "first_line",
          role_claim_ids: ["C22"],
          regimens: [
            { numeric_claim_id: "N34", indication: "HACE treatment", dose: "8 mg once, then 4 mg", route: "PO / IV / IM", frequency: "every 6 h", source_ids: ["wms-2024"], display_source_ids: [] },
          ],
        },
      ],
      evacuation_criteria: [],
      treatment_targets: [],
      contraindications: [{ text: "Hypersensitivity.", claim_ids: ["L5"], source_ids: ["label-1"], display_source_ids: [] }],
      warnings: [],
    },
  ],
};

test("citation numbers follow the body's first-appearance order", () => {
  const order = citationOrder(BODY);
  assert.deepEqual([...order.entries()], [["wms-2024", 1], ["label-1", 2]]);
});

test("provenance from the pipeline reaches the view unchanged, numbered", () => {
  const [e] = summaryView(BLOCK, BODY);
  assert.equal(e.urgency, "emergency");
  const clue = e.rows.find((r) => r.field === "diagnostic_clues").items[0];
  // display subset narrows what is shown inline...
  assert.deepEqual(clue.cites, [{ id: "wms-2024", n: 1 }]);
  assert.deepEqual(clue.claimIds, ["C15"]);
  // ...but the full context is still on the item the view was built from.
  assert.deepEqual(cites({ source_ids: ["wms-2024", "other-src"] }, citationOrder(BODY)), [
    { id: "wms-2024", n: 1 },
    { id: "other-src", n: null }, // kept, unnumbered: never dropped
  ]);
  const contra = e.rows.find((r) => r.field === "contraindications").items[0];
  assert.deepEqual(contra.cites, [{ id: "label-1", n: 2 }]);
  const reg = e.medications[0].regimens[0];
  assert.equal(reg.dose, "8 mg once, then 4 mg");
  assert.equal(reg.indication, "HACE treatment");
  assert.deepEqual(reg.cites, [{ id: "wms-2024", n: 1 }]);
  assert.equal(e.medications[0].role, "first line");
});

test("key doses keep drug, dose, frequency and indication together", () => {
  assert.deepEqual(keyDoses(BLOCK), [
    { entry: "HACE", drug: "dexamethasone", dose: "8 mg once, then 4 mg", route: "PO / IV / IM", frequency: "every 6 h", indication: "HACE treatment", population: null },
  ]);
});

function run(markdown, frontmatter) {
  const tree = unified().use(remarkParse).parse(markdown);
  remarkCitations()(tree);
  remarkClinicalStructure({ meta: new Map() })(tree, { data: { astro: { frontmatter } } });
  return tree;
}
const find = (node, pred, out = []) => {
  if (pred(node)) out.push(node);
  for (const c of node.children ?? []) find(c, pred, out);
  return out;
};

test("without the block the markdown summary is wrapped (the fallback)", () => {
  const tree = run(BODY, {});
  assert.equal(find(tree, (n) => n.type === "fieldSummary").length, 1);
  assert.ok(find(tree, (n) => n.type === "heading").some((h) => plainText(h) === "30-Second Field Summary"));
});

test("with the block the markdown summary section is removed, nothing else", () => {
  const tree = run(BODY, { clinical_summary: BLOCK });
  assert.equal(find(tree, (n) => n.type === "fieldSummary").length, 0);
  // References is wrapped for search (still an h2, still the same words) so it
  // is no longer a direct child of the document.
  assert.deepEqual(
    find(tree, (n) => n.type === "heading").map((n) => plainText(n)),
    ["Management", "References"],
  );
  const refs = find(tree, (n) => n.type === "referencesSection")[0];
  assert.equal(refs?.data?.hProperties?.["data-pagefind-ignore"], "index");
  // The rest of the document is untouched: references still enriched, kv rows intact.
  assert.equal(find(tree, (n) => (n.data?.hProperties?.className ?? []).includes("ref-item")).length, 2);
});

test("the evacuation_criteria heading does not assert evacuation", async () => {
  const { ITEM_FIELDS } = await import("../src/lib/clinical-summary.mjs");
  const heading = new Map(ITEM_FIELDS).get("evacuation_criteria");
  assert.equal(heading, "Escalate care");
});
