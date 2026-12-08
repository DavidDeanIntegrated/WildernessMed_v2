/**
 * Regression tests for the citation renderer.
 *
 * INVARIANT UNDER TEST
 *   `referenceId()` must recognise the reference identifier in every
 *   writer-supported References-entry shape. When it does not, the failure is
 *   silent: superscripts render, References render, and only the anchors are
 *   missing — so every citation link is dead and every hover title falls back
 *   to "source <id>". That is what shipped for the chapter published on
 *   2026-08-28, whose References use inline code while the plugin recognised
 *   only bold.
 *
 * Run with: npm test  (node --test, no network, no build)
 */

import assert from "node:assert/strict";
import test from "node:test";

import remarkParse from "remark-parse";
import { unified } from "unified";

import { remarkCitations } from "../src/lib/remark-citations.mjs";

function render(markdown) {
  const tree = unified().use(remarkParse).parse(markdown);
  remarkCitations()(tree);
  return tree;
}

/** Every list item's generated anchor id, in document order. */
function anchorIds(tree) {
  const out = [];
  walk(tree, (n) => {
    if (n.type === "listItem" && n.data?.hProperties?.id) out.push(n.data.hProperties.id);
  });
  return out;
}

/** Every inline citation link: {url, title, label}. */
function citations(tree) {
  const out = [];
  walk(tree, (n) => {
    if (n.type === "link" && n.data?.hProperties?.className?.includes("cite")) {
      out.push({
        url: n.url,
        title: n.data.hProperties.title,
        label: n.children?.[0]?.value,
      });
    }
  });
  return out;
}

function walk(node, visit) {
  visit(node);
  for (const child of node.children ?? []) walk(child, visit);
}

const TITLE = "Wilderness Medical Society Clinical Practice Guidelines: 2024 Update.";

const LEGACY = `## Chapter

Descend immediately [@wms-altitude-2024].

## References

- **wms-altitude-2024.** *${TITLE}*
`;

const CURRENT = `## Chapter

Descend immediately [@wms-altitude-2024].

## References

- \`wms-altitude-2024\` — *${TITLE}*
`;

test("legacy bold reference entries generate an anchor", () => {
  const tree = render(LEGACY);
  assert.deepEqual(anchorIds(tree), ["ref-wms-altitude-2024"]);
});

test("current inline-code reference entries generate an anchor", () => {
  const tree = render(CURRENT);
  assert.deepEqual(anchorIds(tree), ["ref-wms-altitude-2024"]);
});

test("every inline citation points at an anchor that exists", () => {
  for (const markdown of [LEGACY, CURRENT]) {
    const tree = render(markdown);
    const ids = new Set(anchorIds(tree));
    const cites = citations(tree);
    assert.equal(cites.length, 1);
    for (const c of cites) {
      assert.equal(c.url, "#ref-wms-altitude-2024");
      assert.ok(ids.has(c.url.slice(1)), `dead citation target ${c.url}`);
    }
  }
});

test("hover titles resolve to the reference text, not the fallback", () => {
  for (const markdown of [LEGACY, CURRENT]) {
    const [cite] = citations(render(markdown));
    assert.equal(cite.title, TITLE);
    assert.ok(!cite.title.startsWith("source "), "fell back to the bare source id");
  }
});

test("citations are numbered by first appearance and the list is reordered", () => {
  const tree = render(`Text [@second-source] then [@first-in-list] again [@second-source].

## References

- \`first-in-list\` — *A title.*
- \`second-source\` — *Another title.*
`);
  const cites = citations(tree);
  assert.deepEqual(
    cites.map((c) => c.label),
    ["[1]", "[2]", "[1]"],
  );
  // Cited entries are re-ordered to citation order.
  assert.deepEqual(anchorIds(tree), ["ref-second-source", "ref-first-in-list"]);
});

test("an uncited reference still gets an anchor and no number", () => {
  const tree = render(`Text [@cited-source].

## References

- \`cited-source\` — *A title.*
- \`never-cited\` — *Another title.*
`);
  assert.deepEqual(anchorIds(tree).sort(), ["ref-cited-source", "ref-never-cited"]);
});

test("a citation with no reference entry keeps the fallback title and no anchor", () => {
  const tree = render(`Text [@missing-source].

## References

- \`present-source\` — *A title.*
`);
  const [cite] = citations(tree);
  assert.equal(cite.title, "source missing-source");
  assert.ok(!anchorIds(tree).includes("ref-missing-source"));
});

test("ordinary lists and malformed entries are left alone", () => {
  const tree = render(`## Field Mistakes

- Not a reference entry at all.
- \`Not A Valid Id\` — *upper case is not a source id.*
- \`\` — *empty.*
`);
  assert.deepEqual(anchorIds(tree), []);
});

test("no duplicate anchor ids when a source is cited many times", () => {
  const tree = render(`A [@s-one]. B [@s-one]. C [@s-one].

## References

- \`s-one\` — *A title.*
`);
  const ids = anchorIds(tree);
  assert.deepEqual(ids, ["ref-s-one"]);
  assert.equal(new Set(ids).size, ids.length);
  assert.equal(citations(tree).length, 3);
});

test("a document with no References section renders citations without crashing", () => {
  const tree = render("Descend immediately [@wms-altitude-2024].\n");
  const [cite] = citations(tree);
  assert.equal(cite.url, "#ref-wms-altitude-2024");
  assert.equal(cite.title, "source wms-altitude-2024");
  assert.deepEqual(anchorIds(tree), []);
});
