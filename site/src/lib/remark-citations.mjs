/**
 * Turns pipeline citation markers `[@source-id]` into numbered superscript
 * links, numbers assigned by first appearance. The chapter's References list
 * items (which begin with the bold source id) get matching anchors and are
 * re-ordered to citation order, cited entries first. Each inline citation
 * carries the reference's text as a `title` attribute so hovering shows the
 * study without jumping to the References list.
 */

const CITE_RE = /\[@([a-z0-9][a-z0-9-]*)\]/g;
const TITLE_MAX = 240;

/** @returns {import('unist').Plugin} */
export function remarkCitations() {
  return (tree) => {
    /** @type {Map<string, number>} */
    const order = new Map();
    const numberFor = (id) => {
      if (!order.has(id)) order.set(id, order.size + 1);
      return order.get(id);
    };
    const titles = referenceTexts(tree);

    walk(tree, (node, index, parent) => {
      if (node.type !== "text" || !parent || index === null) return;
      CITE_RE.lastIndex = 0;
      if (!CITE_RE.test(node.value)) return;
      CITE_RE.lastIndex = 0;
      const parts = [];
      let last = 0;
      for (const m of node.value.matchAll(CITE_RE)) {
        if (m.index > last) parts.push({ type: "text", value: node.value.slice(last, m.index) });
        const id = m[1];
        const n = numberFor(id);
        const ref = titles.get(id);
        parts.push({
          type: "link",
          url: `#ref-${id}`,
          data: {
            hProperties: {
              className: ["cite"],
              title: ref ?? `source ${id}`,
              "aria-label": ref ?? `source ${id}`,
            },
          },
          children: [{ type: "text", value: `[${n}]` }],
        });
        last = m.index + m[0].length;
      }
      if (last < node.value.length) parts.push({ type: "text", value: node.value.slice(last) });
      parent.children.splice(index, 1, ...parts);
      return index + parts.length; // continue after the inserted nodes
    });

    annotateReferences(tree, order);
  };
}

/** Map of source id -> the reference item's human-readable text. */
function referenceTexts(tree) {
  const out = new Map();
  for (const node of tree.children ?? []) {
    if (node.type !== "list") continue;
    for (const item of node.children ?? []) {
      const id = referenceId(item);
      if (!id) continue;
      // Both shapes leave the id at the front of the plain text; the
      // inline-code shape also leaves the dash that separates id from title.
      const text = plainText(item.children?.[0])
        .replace(new RegExp(`^${id}\\.?\\s*`), "")
        .replace(/^[—–-]\s*/, "")
        .trim();
      if (text) out.set(id, text.length > TITLE_MAX ? `${text.slice(0, TITLE_MAX - 1)}…` : text);
    }
  }
  return out;
}

export function plainText(node) {
  if (!node) return "";
  if (typeof node.value === "string") return node.value;
  return (node.children ?? []).map(plainText).join("");
}

/** Depth-first walk; visitor may return the next sibling index to resume at. */
function walk(node, visit, parent = null, index = null) {
  const next = visit(node, index, parent);
  if (typeof next === "number") return next;
  if (node.children) {
    for (let i = 0; i < node.children.length; i++) {
      const jump = walk(node.children[i], visit, node, i);
      if (typeof jump === "number") i = jump - 1;
    }
  }
}

function annotateReferences(tree, order) {
  for (const node of tree.children ?? []) {
    if (node.type !== "list") continue;
    let touched = false;
    for (const item of node.children ?? []) {
      const id = referenceId(item);
      if (!id) continue;
      touched = true;
      item.data = item.data ?? {};
      item.data.hProperties = { ...(item.data.hProperties ?? {}), id: `ref-${id}` };
      item._citeOrder = order.get(id) ?? Number.MAX_SAFE_INTEGER;
      const n = order.get(id);
      if (n) {
        item.children.unshift({
          type: "paragraph",
          // A span, not a paragraph: tight lists unwrap paragraphs, which
          // would drop the class and leave a bare "1." in the item.
          data: { hName: "span", hProperties: { className: ["ref-num"] } },
          children: [{ type: "text", value: `${n}.` }],
        });
      }
    }
    if (touched) {
      node.children.sort(
        (a, b) => (a._citeOrder ?? Number.MAX_SAFE_INTEGER) - (b._citeOrder ?? Number.MAX_SAFE_INTEGER)
      );
    }
  }
}

/** A reference item starts with the source id, as inline code or as bold.
 *
 *  INVARIANT: this must recognise the identifier in EVERY writer-supported
 *  References-entry shape. The writer emits `` `source-id` `` (inlineCode);
 *  reports written before that emit **source-id** (strong). Recognising only
 *  one shape silently produced a chapter whose citation superscripts all
 *  pointed at anchors that were never generated — the links rendered, so
 *  nothing looked broken until you clicked one.
 */
export function referenceId(item) {
  const para = item.children?.[0];
  if (!para || para.type !== "paragraph") return null;
  const lead = para.children?.[0];
  if (!lead) return null;
  const text =
    lead.type === "inlineCode"
      ? (lead.value ?? "")
      : lead.type === "strong"
        ? (lead.children?.map((c) => c.value ?? "").join("") ?? "")
        : "";
  const m = text.match(/^([a-z0-9][a-z0-9-]*)\.?$/);
  return m ? m[1] : null;
}
