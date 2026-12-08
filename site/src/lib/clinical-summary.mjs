/**
 * View model for the structured clinical summary.
 *
 * The block arrives in the chapter's frontmatter exactly as the pipeline
 * published it (claim ids, derived source ids, optional display subset). This
 * module adds only what rendering needs: citation NUMBERS, which must match
 * the body's References list. `remark-citations` numbers sources by first
 * appearance of `[@id]` in the markdown; the same order is computed here from
 * the raw body so `[1]` means the same source in both places.
 *
 * Nothing here reads prose, infers urgency, or invents a dose.
 */

const CITE_RE = /\[@([a-z0-9][a-z0-9-]*)\]/g;

/** Map of source id -> citation number, in first-appearance order. */
export function citationOrder(body) {
  const order = new Map();
  for (const m of body.matchAll(CITE_RE)) {
    if (!order.has(m[1])) order.set(m[1], order.size + 1);
  }
  return order;
}

/** The sources an item cites inline: the display subset when the pipeline
 *  recorded one, else the full derived context. Unknown numbers (a source the
 *  body never cites) are kept, unnumbered, so provenance is never dropped. */
export function cites(item, order) {
  const ids = item.display_source_ids?.length ? item.display_source_ids : item.source_ids;
  return ids.map((id) => ({ id, n: order.get(id) ?? null }));
}

export const ITEM_FIELDS = [
  ["diagnostic_clues", "Recognize"],
  ["immediate_actions", "Action"],
  // "Escalate care", not "Evacuate": the field carries transfer and evacuation
  // criteria in some chapters and source-defined care-seeking indications in
  // others (travelers' diarrhea says no source defines evacuation criteria).
  ["evacuation_criteria", "Escalate care"],
  ["treatment_targets", "Target"],
  ["contraindications", "Contraindicated"],
  ["warnings", "Caution"],
];

const ROLE_LABEL = {
  first_line: "first line",
  alternative: "alternative",
  adjunct: "adjunct",
  prophylaxis: "prophylaxis",
};

/** Entries in display order with everything the component needs. */
export function summaryView(block, body) {
  const order = citationOrder(body);
  return block.entries.map((e) => ({
    id: e.id,
    label: e.label,
    kind: e.kind,
    urgency: e.urgency ?? null,
    rows: ITEM_FIELDS.filter(([f]) => (e[f] ?? []).length > 0).map(([f, heading]) => ({
      field: f,
      heading,
      items: e[f].map((it) => ({
        text: it.text,
        qualifier: it.qualifier ?? null,
        cites: cites(it, order),
        claimIds: it.claim_ids,
      })),
    })),
    medications: (e.medications ?? []).map((m) => ({
      drug: m.drug,
      role: m.role ? ROLE_LABEL[m.role] ?? m.role : null,
      regimens: m.regimens.map((r) => ({
        dose: r.dose,
        route: r.route ?? null,
        frequency: r.frequency ?? null,
        indication: r.indication,
        population: r.population ?? null,
        qualifier: r.qualifier ?? null,
        cites: cites(r, order),
        claimId: r.numeric_claim_id,
      })),
    })),
  }));
}

/** Flat dose rows for the utility rail, entry label first. */
export function keyDoses(block) {
  const out = [];
  for (const e of block.entries) {
    for (const m of e.medications ?? []) {
      for (const r of m.regimens) {
        out.push({ entry: e.label, drug: m.drug, dose: r.dose, route: r.route ?? null, frequency: r.frequency ?? null, indication: r.indication, population: r.population ?? null });
      }
    }
  }
  return out;
}
