import assert from "node:assert/strict";
import test from "node:test";

import { renderServiceWorker } from "../scripts/write-sw.mjs";

test("the service worker is network-first for HTML and does not revalidate scripts", () => {
  const source = renderServiceWorker("wmos-test", ["/offline/", "/pagefind/pagefind.js"]);
  assert.match(source, /const OFFLINE = "\/offline\/"/);
  assert.match(source, /ignoreVary: true/);
  assert.match(source, /headers\.delete\("vary"\)/);
  assert.match(source, /headers\.delete\("cache-control"\)/);
  const htmlBranch = source.slice(source.indexOf("if (isHtml(request))"), source.indexOf("event.respondWith((async () => {\n    const cache = await caches.open(CACHE);\n    const cached"));
  const fetchAt = htmlBranch.indexOf("await fetch(request)");
  const matchAt = htmlBranch.indexOf("matchCached");
  assert.ok(fetchAt !== -1 && matchAt !== -1 && fetchAt < matchAt);
});
