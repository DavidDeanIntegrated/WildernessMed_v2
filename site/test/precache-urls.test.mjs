import assert from "node:assert/strict";
import test from "node:test";

import { precacheUrls } from "../scripts/precache-urls.mjs";

test("directory pages are cached at the trailing-slash URL navigation uses", () => {
  assert.deepEqual(
    precacheUrls([
      "index.html",
      "offline/index.html",
      "topics/cold-hypothermia/index.html",
      "pagefind/pagefind.js",
      "sw.js",
    ]),
    [
      "/",
      "/index.html",
      "/offline/",
      "/offline/index.html",
      "/pagefind/pagefind.js",
      "/topics/cold-hypothermia/",
      "/topics/cold-hypothermia/index.html",
    ],
  );
});
