// @ts-check
import { defineConfig } from "astro/config";
import { remarkDemoteChangelogTitle } from "./src/lib/remark-changelog.mjs";
import { remarkCitations } from "./src/lib/remark-citations.mjs";
import { remarkClinicalStructure } from "./src/lib/remark-structure.mjs";

import { onVercel, outputDir, siteBase } from "./base.mjs";

export default defineConfig({
  base: siteBase || "/",
  outDir: outputDir,
  build: { assets: "assets" },
  site: onVercel
    ? (process.env.VERCEL_URL ? `https://${process.env.VERCEL_URL}` : undefined)
    : "https://daviddeanintegrated.github.io",
  markdown: {
    // Order matters: structure relies on the reference numbering citations adds.
    // The changelog demotion only matches that file's title heading.
    remarkPlugins: [remarkDemoteChangelogTitle, remarkCitations, remarkClinicalStructure],
  },
});
