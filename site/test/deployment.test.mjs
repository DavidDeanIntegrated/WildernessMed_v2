import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { renderServiceWorker } from "../scripts/write-sw.mjs";

test("only the handbook has public ingress and neither service needs a binding", () => {
  const config = JSON.parse(readFileSync(new URL("../../vercel.json", import.meta.url), "utf8"));
  assert.deepEqual(config.rewrites, [{ source: "/(.*)", destination: { service: "handbook" } }]);
  assert.equal(config.services.handbook.root, "site");
  assert.equal(config.services.verifier.root, "pipeline");
  for (const service of Object.values(config.services)) {
    assert.deepEqual(service.bindings ?? [], []);
  }
});

test("offline navigation uses the same base as the selected static build", async () => {
  const original = process.env.WMED_TARGET;
  try {
    for (const [target, base, output] of [
      ["vercel", "", "dist"],
      ["pages", "/WildernessMed_v2", "../docs"],
    ]) {
      process.env.WMED_TARGET = target;
      const { siteBase, outputDir } = await import(`../base.mjs?test=${target}`);
      assert.equal(siteBase, base);
      assert.equal(outputDir, output);
      const offline = `${base}/offline/`;
      const worker = renderServiceWorker("test", [offline], siteBase);
      assert.ok(worker.includes(`const OFFLINE = "${offline}"`));
    }
  } finally {
    if (original === undefined) delete process.env.WMED_TARGET;
    else process.env.WMED_TARGET = original;
  }
});
