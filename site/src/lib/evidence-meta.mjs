/**
 * Bibliographic metadata for preserved evidence sources, read from the frozen
 * store's `metadata.json` files. Plain Node so both the Astro pages and the
 * remark plugins (which run outside Astro's module graph) can share one reader.
 *
 * Only fields the store actually records are exposed. Evidence hierarchy /
 * study design is NOT represented in the store today, so nothing here invents
 * one; `completeness` (full text vs abstract) is the one quality signal we have.
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const repoRoot = fileURLToPath(new URL("../../..", import.meta.url));

/** @typedef {{
 *   source_id: string,
 *   title: string,
 *   url: string | null,
 *   doi: string | null,
 *   pmid: string | null,
 *   journal: string | null,
 *   year: string | null,
 *   completeness: "full text" | "abstract" | "partial text" | null,
 * }} SourceMeta */

const COMPLETENESS = { full_text: "full text", abstract: "abstract", partial_text: "partial text" };

/** @param {Record<string, any>} meta */
export function normalizeSourceMeta(dirName, meta) {
  const doi = meta.doi ?? meta.crossref?.doi ?? null;
  // Crossref titles/containers arrive entity-encoded ("Wilderness &amp; …").
  const decode = (s) =>
    typeof s === "string"
      ? s.replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'")
      : s;
  return {
    source_id: meta.source_id ?? dirName,
    title: decode(meta.title) ?? dirName,
    url: doi ? `https://doi.org/${doi}` : (meta.url ?? null),
    doi,
    pmid: meta.pmid ?? null,
    journal: decode(meta.crossref?.container) ?? null,
    // Only Crossref's publication year is trusted. The store's `published`
    // field can carry a database-entry date rather than the paper's year
    // (a 1940s physiology paper shows 2025), so it is not shown.
    year: meta.crossref?.year ? String(meta.crossref.year) : null,
    completeness: COMPLETENESS[meta.artifact?.completeness] ?? null,
  };
}

let cache = null;

/** @returns {Map<string, SourceMeta>} keyed by source id (= directory name). */
export function evidenceMeta() {
  if (cache) return cache;
  const records = JSON.parse(readFileSync(repoRoot + "audit/bibliography.json", "utf8"));
  cache = new Map(Object.entries(records).map(([id, record]) => [id, normalizeSourceMeta(id, record)]));
  return cache;
}
