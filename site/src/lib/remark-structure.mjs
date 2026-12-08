/**
 * Presentation-only structure for published chapters. Runs AFTER
 * `remarkCitations` (it relies on the `ref-num` paragraph that plugin adds).
 *
 * WHAT THIS DOES — and, deliberately, does not do
 *   Every transform here keys off SYNTAX the writer already emits (a heading
 *   named "30-Second Field Summary", a list item that opens with a bold
 *   `Label:` run-in, a References entry that opens with its source id). None
 *   of it reads the prose to decide what is an action, a dose, an evacuation
 *   criterion, or an emergency. Those semantics belong to structured fields the
 *   pipeline does not emit yet; when it does, the FieldSummary component
 *   renders them from data and this plugin steps aside.
 *
 *   1. Field summary   → <section class="field-summary"> whose list items are
 *                        `.fs-item`s; a bold run-in label becomes `.fs-label`.
 *   2. Lead labels     → list items / paragraphs that open with `**Label:**`
 *                        get `.kv` / `.lead` so Management and Evacuation read
 *                        as key–value rows. Body text is untouched.
 *   3. References      → each entry is enriched from the frozen evidence
 *                        store's metadata.json (journal, year, completeness,
 *                        DOI/URL) and the source id is kept, smaller.
 */
import { evidenceMeta } from "./evidence-meta.mjs";
import { plainText, referenceId } from "./remark-citations.mjs";

const FIELD_SUMMARY_RE = /^30[-\s]second field summary$/i;
const REFERENCES_RE = /^references$/i;

/** @param {{meta?: Map<string, any>}} [options] */
export function remarkClinicalStructure(options = {}) {
  return (tree, file) => {
    const meta = options.meta ?? evidenceMeta();
    const kids = tree.children ?? [];
    // A chapter that carries a STRUCTURED clinical summary in its frontmatter
    // is rendered from that data (components/FieldSummary.astro); its
    // markdown field summary is the pipeline's prose fallback and is removed
    // here so the two never appear together.
    const structured = Boolean(file?.data?.astro?.frontmatter?.clinical_summary);

    // Locate the two special sections by heading text.
    let fsStart = -1;
    let fsEnd = kids.length;
    let refsList = null;
    for (let i = 0; i < kids.length; i++) {
      const n = kids[i];
      if (n.type !== "heading") continue;
      if (fsStart >= 0 && fsEnd === kids.length && n.depth <= 2) fsEnd = i;
      const text = plainText(n).trim();
      if (n.depth === 2 && FIELD_SUMMARY_RE.test(text)) fsStart = i;
      if (n.depth === 2 && REFERENCES_RE.test(text)) {
        const next = kids[i + 1];
        if (next?.type === "list") refsList = next;
      }
    }

    if (fsStart >= 0 && structured) kids.splice(fsStart, fsEnd - fsStart);
    else if (fsStart >= 0) wrapFieldSummary(kids, fsStart, fsEnd);
    if (refsList) enrichReferences(refsList, meta);
    tagLeadLabels(tree, refsList);
    // After enrichment, so the wrapper holds the same list the rest of the
    // plugin already walked. The heading and the entries stay in the page;
    // Pagefind skips them for the index and for snippets.
    excludeReferencesFromSearch(kids);
  };
}

/** A bold run-in label: the first inline of a paragraph is `strong` whose
 *  text ends with a colon. Returns the strong node or null. */
function runInLabel(paragraph) {
  if (!paragraph || paragraph.type !== "paragraph") return null;
  const lead = paragraph.children?.[0];
  if (!lead || lead.type !== "strong") return null;
  const text = plainText(lead).trim();
  return /:$/.test(text) ? lead : null;
}

function addClass(node, ...names) {
  node.data = node.data ?? {};
  const props = (node.data.hProperties = node.data.hProperties ?? {});
  const cls = new Set(Array.isArray(props.className) ? props.className : []);
  for (const n of names) cls.add(n);
  props.className = [...cls];
}

function wrapFieldSummary(kids, start, end) {
  const section = kids.slice(start, end);
  for (const node of section) {
    if (node.type !== "list") continue;
    addClass(node, "fs-list");
    for (const item of node.children ?? []) {
      addClass(item, "fs-item");
      const para = item.children?.[0];
      if (!para || para.type !== "paragraph") continue;
      // The body is a real block (a div survives tight-list unwrapping) so the
      // card can lay out label | body without the citation link becoming a
      // stray grid cell of its own.
      para.data = { ...(para.data ?? {}), hName: "div" };
      addClass(para, "fs-body");
      const label = runInLabel(para);
      if (!label) continue;
      addClass(item, "fs-item--labeled");
      // Promote the run-in to a block label of its own; drop its trailing colon.
      para.children.shift();
      if (para.children[0]?.type === "text") para.children[0].value = para.children[0].value.replace(/^\s+/, "");
      label.data = { ...(label.data ?? {}), hName: "span" };
      addClass(label, "fs-label");
      const last = label.children[label.children.length - 1];
      if (last?.type === "text") last.value = last.value.replace(/:\s*$/, "");
      item.children.unshift(label);
    }
  }
  kids.splice(start, end - start, {
    type: "fieldSummary",
    data: {
      hName: "section",
      hProperties: { className: ["field-summary"], "aria-labelledby": "30-second-field-summary" },
    },
    children: section,
  });
}

/** `.kv` on list items and `.lead` on paragraphs that open with `**Label:**`,
 *  everywhere except the field summary (handled above) and the References. */
function tagLeadLabels(tree, refsList) {
  const visit = (node, parent, inFieldSummary) => {
    if (node === refsList) return;
    if (node.type === "fieldSummary") inFieldSummary = true;
    if (!inFieldSummary) {
      if (node.type === "listItem" && runInLabel(node.children?.[0])) {
        addClass(node, "kv");
        addClass(node.children[0].children[0], "kv-key");
      } else if (node.type === "paragraph" && parent?.type !== "listItem" && runInLabel(node)) {
        addClass(node, "lead");
        addClass(node.children[0], "kv-key");
      }
      // A list whose every item is a labeled row reads as a key–value table.
      if (node.type === "list" && node.children?.length && node.children.every((li) => runInLabel(li.children?.[0]))) {
        addClass(node, "kv-list");
      }
    }
    for (const c of node.children ?? []) visit(c, node, inFieldSummary);
  };
  visit(tree, null, false);
}

function enrichReferences(list, meta) {
  addClass(list, "ref-list");
  for (const item of list.children ?? []) {
    const id = referenceId(item) ?? referenceIdAfterNumber(item);
    if (!id) continue;
    addClass(item, "ref-item");
    const para = item.children.find(
      (c) => c.type === "paragraph" && !c.data?.hProperties?.className?.includes("ref-num"),
    );
    if (!para) continue;
    const m = meta.get(id);
    // Strip the leading `id` + separator; what remains is the writer's title.
    const rest = para.children.slice(1);
    if (rest[0]?.type === "text") {
      rest[0].value = rest[0].value.replace(/^\.?\s*[—–-]?\s*/, "");
      if (!rest[0].value) rest.shift();
    }
    const titleChildren = rest.length ? rest : [{ type: "text", value: m?.title ?? id }];
    const title = {
      type: "refTitle",
      data: { hName: "span", hProperties: { className: ["ref-title"] } },
      children: m?.url
        ? [{ type: "link", url: m.url, data: { hProperties: { rel: "noopener" } }, children: titleChildren }]
        : titleChildren,
    };
    const bits = [m?.journal, m?.year, m?.completeness].filter(Boolean);
    const metaLine = {
      type: "refMeta",
      data: { hName: "span", hProperties: { className: ["ref-meta"] } },
      children: [
        ...(bits.length ? [{ type: "text", value: bits.join(" · ") }] : []),
        ...(m?.pmid
          ? [
              { type: "text", value: bits.length ? " · " : "" },
              {
                type: "link",
                url: `https://pubmed.ncbi.nlm.nih.gov/${m.pmid}/`,
                data: { hProperties: { rel: "noopener" } },
                children: [{ type: "text", value: `PMID ${m.pmid}` }],
              },
            ]
          : []),
        { type: "text", value: bits.length || m?.pmid ? " · " : "" },
        { type: "inlineCode", value: id, data: { hProperties: { className: ["ref-id"] } } },
      ],
    };
    para.children = [title, metaLine];
    // Rendered as a div so a tight list cannot unwrap it (see ref-num).
    para.data = { ...(para.data ?? {}), hName: "div" };
    addClass(para, "ref-body");
  }
}

/** Wrap the References heading and its list so Pagefind does not index them.
 *  The words, order, and anchors are unchanged. `index` (not `all`) still lets
 *  a metadata attribute inside be read, and excludes the text from snippets. */
function excludeReferencesFromSearch(kids) {
  for (let i = 0; i < kids.length; i++) {
    const node = kids[i];
    if (node.type !== "heading" || node.depth !== 2) continue;
    if (!REFERENCES_RE.test(plainText(node).trim())) continue;
    const list = kids[i + 1];
    if (!list || list.type !== "list") continue;
    kids.splice(i, 2, {
      type: "referencesSection",
      data: {
        hName: "section",
        hProperties: {
          className: ["references"],
          "data-pagefind-ignore": "index",
        },
      },
      children: [node, list],
    });
    return;
  }
}

/** `referenceId` looks at the first paragraph; after `remarkCitations` that is
 *  the injected number, so look at the second one too. */
function referenceIdAfterNumber(item) {
  const [first, second] = item.children ?? [];
  if (!first?.data?.hProperties?.className?.includes("ref-num")) return null;
  return referenceId({ children: [second] });
}
