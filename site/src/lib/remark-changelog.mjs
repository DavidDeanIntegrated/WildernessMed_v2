/**
 * The updates page already has an h1 ("Updates"). The changelog file's title
 * is the same kind of heading, so it becomes an h2. The words are unchanged.
 * No other heading is touched.
 */
import { plainText } from "./remark-citations.mjs";

const CHANGELOG_TITLE = "Publication changelog";

export function remarkDemoteChangelogTitle() {
  return (tree) => {
    for (const node of tree.children ?? []) {
      if (node.type !== "heading" || node.depth !== 1) continue;
      if (plainText(node).trim() !== CHANGELOG_TITLE) continue;
      node.depth = 2;
    }
  };
}
