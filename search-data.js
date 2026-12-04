import { documentsFromIndex, rankDocuments } from "./search-rank.js";

export const PRIMARY_MIN_HITS = 5;

// One loader per page. The navbar and homepage can share it when they use
// the same site root. Rejected fetches are not permanently cached.
export function createSearchLoader(base, fetchFile = globalThis.fetch) {
  const pending = new Map();

  function json(path) {
    if (pending.has(path)) return pending.get(path);
    const result = Promise.resolve().then(() => fetchFile(new URL(path, base))).then((response) => {
      if (!response.ok) throw new Error(`Search asset unavailable: ${path}`);
      return response.json();
    }).catch((error) => {
      pending.delete(path);
      throw error;
    });
    pending.set(path, result);
    return result;
  }

  const metadata = () => json("search-aliases.json").catch(() => null);

  async function primary() {
    const [index, meta] = await Promise.all([
      json("search-primary.json"),
      metadata(),
    ]);
    return { docs: documentsFromIndex(index), meta };
  }

  async function full(docs) {
    const manifest = await json("search-shards.json");
    if (!Array.isArray(manifest) || manifest.some((path) =>
      typeof path !== "string" || !/^search-bodies\/[0-9]{2}-[0-9a-f]{16}\.json$/.test(path))) {
      throw new Error("Invalid search shard manifest");
    }
    const bodies = new Map((await Promise.all(manifest.map(json))).flat());
    return docs.map((doc) => {
      const text = bodies.get(doc.objectID || doc.href);
      return text === undefined ? doc : { ...doc, text };
    });
  }

  async function search(query, knownPrimary = null, onPrimary = null) {
    if (!String(query ?? "").trim()) return { hits: [], docs: [], meta: null };
    const { docs, meta } = knownPrimary ?? await primary();
    const hits = rankDocuments(docs, query, meta);
    if (hits.length >= PRIMARY_MIN_HITS) return { hits, docs, meta };
    onPrimary?.(hits);
    try {
      const expanded = await full(docs);
      return { hits: rankDocuments(expanded, query, meta), docs: expanded, meta };
    } catch {
      // A deployment or a connection can fail between reading the primary
      // index and a shard request. The header matches remain useful.
      return { hits, docs, meta };
    }
  }

  return { metadata, primary, search };
}

const loaders = new Map();
export function searchLoader(base) {
  const key = String(base);
  if (!loaders.has(key)) loaders.set(key, createSearchLoader(base));
  return loaders.get(key);
}
