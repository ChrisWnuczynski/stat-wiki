// Exercise the CLI in subprocesses with real argument parsing and report writes.
// Empty chapter fixtures isolate selection from R evaluation. Stand-ins record
// every WebR load/start, mirror start and fetch without needing dependencies.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";

const intro = "sources/stat1301/chapters/da-03-using-r.qmd";
const first = "sources/using-r/chapters/ur-01-first.qmd";
const second = "sources/using-r/chapters/ur-02-second.qmd";

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), "webr-check-blocks-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const write = (path, body) => {
    mkdirSync(dirname(join(root, path)), { recursive: true });
    writeFileSync(join(root, path), body);
  };
  write("webr/package.json", '{"type":"module"}');
  for (const file of ["check-blocks.mjs", "blocks.js", "engine.js", "packages.js", "session.js", "version.js"]) {
    copyFileSync(new URL(`../${file}`, import.meta.url), join(root, "webr", file));
  }
  // Create out of order and include a non-chapter file to check discovery too.
  for (const file of [second, first, intro, "sources/using-r/chapters/ignore.txt"]) write(file, "# Fixture\n");
  write("webr/node_modules/webr/package.json", '{"type":"module","exports":"./index.js"}');
  write("webr/node_modules/webr/index.js", `
    globalThis.record("WebR import");
    export class WebR {
      constructor() { globalThis.record("WebR constructor"); }
      async init() { globalThis.record("WebR init"); }
      async evalRString() { return "4.6"; }
      close() {}
    }
  `);
  write("preload.mjs", `
    import { appendFileSync } from "node:fs";
    import http from "node:http";
    import { syncBuiltinESMExports } from "node:module";
    globalThis.record = (event) => appendFileSync("activity.log", event + "\\n");
    http.createServer = () => {
      record("mirror");
      return { listen: (_port, _host, ready) => ready(), address: () => ({ port: 12345 }), close() {} };
    };
    syncBuiltinESMExports();
    globalThis.fetch = async () => {
      record("fetch");
      return { ok: true, text: async () => Array.from({ length: 1000 }, (_, i) => "Package: fake" + i).join("\\n\\n") };
    };
  `);
  return {
    root, write,
    run: (args) => {
      const result = spawnSync(process.execPath, ["--import", "./preload.mjs", "webr/check-blocks.mjs", ...args], {
        cwd: root, encoding: "utf8", timeout: 10_000,
      });
      assert.ifError(result.error);
      assert.equal(result.signal, null, result.stderr);
      return result;
    },
  };
}

for (const filters of [["no-such-chapter"], ["no-such-chapter", "another-missing-chapter"]]) {
  for (const output of ["default", "custom", "existing"]) {
    test(`empty chapter selection (${filters.join(", ")}, ${output} output) fails before any startup or write`, (t) => {
      const { root, write, run } = fixture(t);
      if (output === "existing") write("reports/result.json", "existing report\n");
      const args = output === "default" ? filters : ["--out", "reports/result.json", ...filters];
      const result = run(args);
      assert.equal(result.status, 1, result.stdout + result.stderr);
      assert.match(result.stderr, /no chapters match/i);
      for (const filter of filters) assert.ok(result.stderr.includes(JSON.stringify(filter)), result.stderr);
      assert.equal(result.stdout, "");
      assert.equal(existsSync(join(root, "activity.log")), false, "WebR, mirror and fetch must remain untouched");
      assert.equal(existsSync(join(root, "webr/runs")), false);
      if (output === "existing") assert.equal(readFileSync(join(root, "reports/result.json"), "utf8"), "existing report\n");
      else assert.equal(existsSync(join(root, "reports")), false);
    });
  }
}

for (const [label, filters, expected] of [
  ["valid substring", ["01-first"], [first]],
  ["intro chapter", ["da-03"], [intro]],
  ["path substring", ["using-r/chapters"], [first, second]],
  ["OR with overlap and an unmatched filter", ["ur-02", "no-such-chapter", "ur-01", "01-first"], [first, second]],
  ["no filters", [], [intro, first, second]],
]) {
  test(`chapter selection preserves ${label}`, (t) => {
    const { root, run } = fixture(t);
    const result = run([...filters, "--out", "reports/result.json"]);
    assert.equal(result.status, 0, result.stdout + result.stderr);
    assert.equal(result.stderr, "");
    const report = JSON.parse(readFileSync(join(root, "reports/result.json"), "utf8"));
    assert.deepEqual(report.pages.map((page) => page.file), expected);
    assert.deepEqual(readFileSync(join(root, "activity.log"), "utf8").trim().split("\n"), [
      "WebR import", "WebR constructor", "WebR init", "mirror", "fetch",
    ]);
  });
}
