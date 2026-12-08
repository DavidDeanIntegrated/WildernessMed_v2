/**
 * The presentation plugin must add structure only where the writer's SYNTAX
 * supports it, and must never touch the words of the chapter.
 *
 * Run with: npm test  (node --test, no network, no build)
 */
import assert from "node:assert/strict";
import test from "node:test";
import remarkParse from "remark-parse";
import { unified } from "unified";

import { remarkCitations, plainText } from "../src/lib/remark-citations.mjs";
import { remarkClinicalStructure } from "../src/lib/remark-structure.mjs";

const META = new Map([
  [
    "wms-2024",
    {
      source_id: "wms-2024",
      title: "WMS CPG",
      url: "https://doi.org/10.1/x",
      journal: "Wilderness & Environmental Medicine",
      year: "2024",
      completeness: "full text",
      pmid: "123",
    },
  ],
]);

const DOC = `## 30-Second Field Summary

- **AMS:** headache after ascent. Stop ascent. [@wms-2024]
- Target oxygen to **SpO₂ >90%**. [@wms-2024]

## Management

**Descent:** effective for any degree of AMS. [@wms-2024]

- Adult AMS: **250 mg orally every 12 hours**. [@wms-2024]
- **Dexamethasone:** 8 mg once. [@wms-2024]

## References

- \`wms-2024\` — *WMS guideline title.*
- \`orphan-id\` — *An entry with no metadata.*
`;

function render(md, meta = META) {
  const tree = unified().use(remarkParse).parse(md);
  remarkCitations()(tree);
  remarkClinicalStructure({ meta })(tree);
  return tree;
}
const cls = (n) => n?.data?.hProperties?.className ?? [];
function find(node, pred, out = []) {
  if (pred(node)) out.push(node);
  for (const c of node.children ?? []) find(c, pred, out);
  return out;
}

test("the field summary is wrapped and labeled items get a block label", () => {
  const tree = render(DOC);
  const section = tree.children[0];
  assert.equal(section.data.hName, "section");
  assert.deepEqual(cls(section), ["field-summary"]);
  const items = find(section, (n) => n.type === "listItem");
  assert.equal(items.length, 2);
  assert.ok(cls(items[0]).includes("fs-item--labeled"));
  assert.ok(!cls(items[1]).includes("fs-item--labeled"));
  const label = find(section, (n) => cls(n).includes("fs-label"))[0];
  assert.equal(label.data.hName, "span");
  assert.equal(plainText(label), "AMS");
  // Body prose and its citation survive untouched, inside one body block.
  const body = find(items[0], (n) => cls(n).includes("fs-body"))[0];
  assert.equal(body.data.hName, "div");
  assert.equal(plainText(body), "headache after ascent. Stop ascent. [1]");
  assert.equal(find(body, (n) => n.type === "link").length, 1);
  // The label is not inside the body, and the body does not repeat it.
  assert.equal(find(body, (n) => cls(n).includes("fs-label")).length, 0);
});

test("a chapter without a field summary heading is left alone", () => {
  const tree = render("## Management\n\n- **Descent:** go down.\n");
  assert.equal(find(tree, (n) => n.type === "fieldSummary").length, 0);
});

test("bold run-in labels become key–value rows outside the summary only", () => {
  const tree = render(DOC);
  const kv = find(tree, (n) => cls(n).includes("kv"));
  assert.equal(kv.length, 1);
  assert.equal(plainText(kv[0].children[0].children[0]), "Dexamethasone:");
  const lead = find(tree, (n) => cls(n).includes("lead"));
  assert.equal(lead.length, 1);
  // The unlabeled dose row is NOT promoted — no inference from prose.
  const plainRows = find(tree, (n) => n.type === "listItem" && plainText(n).startsWith("Adult AMS"));
  assert.ok(!cls(plainRows[0]).includes("kv"));
  // Field-summary items never double as kv rows.
  assert.equal(find(tree, (n) => cls(n).includes("fs-item") && cls(n).includes("kv")).length, 0);
});

test("references stay word-for-word but are left out of the search index", () => {
  const tree = render(DOC);
  const section = find(tree, (n) => n.type === "referencesSection")[0];
  assert.ok(section, "references section wrapper");
  assert.equal(section.data.hName, "section");
  assert.equal(section.data.hProperties["data-pagefind-ignore"], "index");
  assert.equal(section.children[0].type, "heading");
  assert.equal(plainText(section.children[0]), "References");
  const title = find(section, (n) => cls(n).includes("ref-title"))[0];
  assert.equal(plainText(title), "WMS guideline title.");
  assert.equal(find(section, (n) => cls(n).includes("ref-item")).length, 2);
});

test("references are enriched from store metadata and keep their id and anchor", () => {
  const tree = render(DOC);
  const items = find(tree, (n) => cls(n).includes("ref-item"));
  assert.equal(items.length, 2);
  assert.equal(items[0].data.hProperties.id, "ref-wms-2024");
  const title = find(items[0], (n) => cls(n).includes("ref-title"))[0];
  assert.equal(plainText(title), "WMS guideline title.");
  assert.equal(find(title, (n) => n.type === "link")[0].url, "https://doi.org/10.1/x");
  const meta = find(items[0], (n) => cls(n).includes("ref-meta"))[0];
  assert.match(plainText(meta), /Wilderness & Environmental Medicine · 2024 · full text · PMID 123 · wms-2024/);
  // No metadata → title stays, no invented journal, id still shown.
  const orphanMeta = find(items[1], (n) => cls(n).includes("ref-meta"))[0];
  assert.equal(plainText(orphanMeta), "orphan-id");
  assert.equal(find(items[1], (n) => n.type === "link").length, 0);
});
