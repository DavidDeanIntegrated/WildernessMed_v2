import {defineConfig} from 'astro/config';
import {remarkCitations} from './src/lib/remark-citations.mjs';
export default defineConfig({
  site: 'https://daviddeanintegrated.github.io',
  base: '/WildernessMed_v2',
  outDir: '../docs',
  build: {assets: 'assets'},
  markdown: {remarkPlugins: [remarkCitations]},
});
