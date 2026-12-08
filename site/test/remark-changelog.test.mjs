import assert from "node:assert/strict";
import test from "node:test";
import remarkParse from "remark-parse";
import { unified } from "unified";

import { plainText } from "../src/lib/remark-citations.mjs";
import { remarkDemoteChangelogTitle } from "../src/lib/remark-changelog.mjs";

function headings(md) {
  const tree = unified().use(remarkParse).parse(md);
  remarkDemoteChangelogTitle()(tree);
  return (tree.children ?? [])
    .filter((n) => n.type === "heading")
    .map((n) => ({ depth: n.depth, text: plainText(n) }));
}

test("the publication changelog title becomes an h2 and keeps its words", () => {
  assert.deepEqual(headings("# Publication changelog\n\n- 2026-01-01 — note\n"), [
    { depth: 2, text: "Publication changelog" },
  ]);
});

test("other h1 headings are left alone", () => {
  assert.deepEqual(headings("# Accidental Hypothermia\n"), [
    { depth: 1, text: "Accidental Hypothermia" },
  ]);
});
