// @ts-check
import { defineConfig } from "astro/config";
import { remarkDemoteChangelogTitle } from "./src/lib/remark-changelog.mjs";
import { remarkCitations } from "./src/lib/remark-citations.mjs";
import { remarkClinicalStructure } from "./src/lib/remark-structure.mjs";

import { siteBase } from "./base.mjs";

export default defineConfig({
  base: siteBase,
  outDir: "../docs",
  build: { assets: "assets" },
  site: "https://daviddeanintegrated.github.io",
  markdown: {
    // Order matters: structure relies on the reference numbering citations adds.
    // The changelog demotion only matches that file's title heading.
    remarkPlugins: [remarkDemoteChangelogTitle, remarkCitations, remarkClinicalStructure],
  },
});
