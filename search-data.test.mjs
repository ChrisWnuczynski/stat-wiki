import assert from "node:assert/strict";
import test from "node:test";
import { createSearchLoader } from "./search-data.js";

const root = new URL("https://example.test/statwiki/");
const doc = (slug, title) => ({ href: `articles/${slug}.html`, title });
const common = Array.from({ length: 5 }, (_, i) => doc(`urn-${i}`, `Urn ${i}`));
const needle = doc("binomial", "Binomial distribution");
const shard = "search-bodies/00-0123456789abcdef.json";

function fixture(extra = {}) {
  const paths = [];
  const payloads = new Map([
    ["search-primary.json", [...common, needle]],
    ["search-aliases.json", {}],
    ["search-shards.json", [shard]],
    [shard, [[needle.href, "copper kettle"]]],
    ...Object.entries(extra),
  ]);
  const loader = createSearchLoader(root, async (url) => {
    const path = url.href.slice(root.href.length);
    paths.push(path);
    return { ok: payloads.has(path), json: async () => payloads.get(path) };
  });
  return { loader, paths };
}

test("five primary hits do not fetch a full-text manifest or shard", async () => {
  const { loader, paths } = fixture();
  assert.equal((await loader.search("urn")).hits.length, 5);
  assert.deepEqual(paths, ["search-primary.json", "search-aliases.json"]);
});

test("a body-only query loads the shards once and reranks through the ordinary ranker", async () => {
  const { loader, paths } = fixture();
  assert.equal((await loader.search("copper kettle")).hits[0].href, needle.href);
  await loader.search("copper kettle");
  assert.deepEqual(paths, ["search-primary.json", "search-aliases.json", "search-shards.json", shard]);
});

test("unavailable deferred assets preserve useful header matches", async () => {
  const { loader, paths } = fixture({ "search-shards.json": ["../unrelated.json"] });
  assert.equal((await loader.search("binomial")).hits[0].href, needle.href);
  assert.equal(paths.includes("../unrelated.json"), false);
});
