// Focused Chromium/SVG regression; leaves the shared e2e.mjs untouched.
// cd labs && npm ci && node test/distribution-density.mjs
// To check a rebuilt page, set DISTRIBUTION_LAB_URL to its served URL.
// Optional: CHROMIUM_EXECUTABLE_PATH and DISTRIBUTION_SCREENSHOTS directory.
import assert from "node:assert/strict";
import { mkdir, readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { dirname, extname, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
let server;
let url = process.env.DISTRIBUTION_LAB_URL;
if (!url) {
  server = createServer(async (request, response) => {
    const file = resolve(root, `.${new URL(request.url, "http://localhost").pathname}`);
    try {
      assert.ok(file.startsWith(resolve(root, "labs") + sep));
      const body = await readFile(file);
      response.writeHead(200, { "content-type": extname(file) === ".js" ? "text/javascript" : "text/html" });
      response.end(body);
    } catch {
      response.writeHead(404);
      response.end();
    }
  });
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  url = `http://127.0.0.1:${server.address().port}/labs/test/page.html`;
}

const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE_PATH });
const page = await browser.newPage();
const problems = [];
page.on("pageerror", (error) => problems.push(String(error)));
page.on("console", (message) => { if (message.type() === "error") problems.push(message.text()); });
page.on("response", (response) => { if (response.status() >= 400) problems.push(`${response.status()} ${response.url()}`); });
const screenshotDir = process.env.DISTRIBUTION_SCREENSHOTS;
if (screenshotDir) await mkdir(screenshotDir, { recursive: true });
const epsilon = 0.0051; // stroke() serialises SVG points to two decimal places.
const close = (actual, expected, label) => assert.ok(Math.abs(actual - expected) <= epsilon,
  `${label}: ${actual} != ${expected}`);

async function choose(family, params = {}) {
  await page.getByRole("combobox", { name: "Distribution family", exact: true }).selectOption(family);
  for (const [name, value] of Object.entries(params)) {
    const input = page.getByRole("spinbutton", { name: `${name} as a number`, exact: true });
    await input.fill(String(value));
    assert.notEqual(await input.getAttribute("aria-invalid"), "true");
  }
  // ResizeObserver and plot.draw() both schedule frames.
  await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
}

async function chart(name, domain) {
  const data = await page.locator(`svg[aria-label="${name} density"]`).evaluate((svg) => {
    const rect = svg.querySelector("clipPath rect");
    const points = svg.querySelector("polyline").getAttribute("points").trim()
      .split(/\s+/).map((pair) => pair.split(",").map(Number));
    const ticks = [...svg.querySelectorAll('text[text-anchor="end"]')].map((node) => ({
      value: Number(node.textContent.replaceAll("−", "-")), y: Number(node.getAttribute("y")),
    }));
    return { points, ticks, left: +rect.getAttribute("x"), width: +rect.getAttribute("width") };
  });
  const [t0, t1] = data.ticks;
  assert.ok(t0 && t1 && t0.value !== t1.value);
  const y = (value) => t0.y + (value - t0.value) * (t1.y - t0.y) / (t1.value - t0.value);
  const x = (value) => data.left + (value - domain[0]) * data.width / (domain[1] - domain[0]);
  assert.ok(data.points.every((point) => point.every(Number.isFinite)));
  close(data.points[0][0], x(domain[0]), "left window");
  close(data.points.at(-1)[0], x(domain[1]), "right window");
  return { ...data, x, y };
}

function support(chart, lower, upper = Infinity) {
  const { points, x, y } = chart;
  for (let i = 1; i < points.length; i += 1) {
    const [a, b] = [points[i - 1], points[i]];
    assert.ok(b[0] >= a[0]);
    if (b[0] > a[0] && (a[0] < x(lower) - epsilon || b[0] > x(upper) + epsilon)) {
      close(a[1], y(0), "segment outside support starts at zero");
      close(b[1], y(0), "segment outside support ends at zero");
    }
  }
}

function jump(chart, edge, left, right) {
  const { points, x, y } = chart;
  assert.ok(points.some((p, i) => i > 0 && p[0] === points[i - 1][0]
    && Math.abs(p[0] - x(edge)) <= epsilon
    && Math.abs(points[i - 1][1] - y(left)) <= epsilon
    && Math.abs(p[1] - y(right)) <= epsilon), `vertical jump at ${edge}`);
}

async function screenshot(label, width) {
  if (screenshotDir) await page.locator('svg[aria-label$=" density"]').screenshot({ path: resolve(screenshotDir, `${label}-${width}.png`) });
}

try {
  for (const width of [1280, 390]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto(url);
    for (const [xm, alpha] of [[1, 2], [0.5, 0.5], [3, 5]]) {
      await choose("pareto", { "xₘ": xm, "α": alpha });
      const drawn = await chart("Pareto", [0, xm * (1 + 8 / alpha)]);
      support(drawn, xm);
      jump(drawn, xm, 0, alpha / xm);
      if (xm === 1) {
        const i = drawn.points.findIndex(([x]) => x >= drawn.x(0.99));
        close(drawn.points[i - 1][1], drawn.y(0), "density at 0.99 left sample");
        close(drawn.points[i][1], drawn.y(0), "density at 0.99 right sample");
        await screenshot("pareto", width);
      }
    }
    for (const [a, w] of [[0, 1], [-2, 0.1], [2, 0.1], [-2, 5], [2, 5]]) {
      await choose("uniform", { "Lower endpoint a": a, "Width": w });
      const drawn = await chart("Uniform", [a - 0.5, a + w + 0.5]);
      support(drawn, a, a + w);
      jump(drawn, a, 0, 1 / w);
      jump(drawn, a + w, 1 / w, 0);
      if (a === 0) await screenshot("uniform", width);
    }
    for (const [mu, sigma] of [[0, 1.5], [0, 0.5], [-1, 0.2], [1, 1.5]]) {
      await choose("lognormal", { "μ": mu, "σ": sigma });
      const drawn = await chart("Lognormal", [0, Math.exp(mu + 3 * sigma)]);
      const mode = Math.exp(mu - sigma ** 2);
      const peak = Math.exp(-mu + sigma ** 2 / 2) / (sigma * Math.sqrt(2 * Math.PI));
      close(Math.min(...drawn.points.map(([, y]) => y)), drawn.y(peak), "analytic peak height");
      for (const z of [-0.25, 0, 0.25]) {
        assert.ok(drawn.points.some(([x, y]) => Math.abs(x - drawn.x(mode * Math.exp(z * sigma))) <= epsilon
          && Math.abs(y - drawn.y(peak * Math.exp(-z * z / 2))) <= epsilon), `mode/shoulder z=${z}`);
      }
      // The lower panel still has the 160-point linear grid.
      const cdf = await page.locator('svg[aria-label="Lognormal distribution function"] polyline')
        .getAttribute("points");
      assert.equal(cdf.trim().split(/\s+/).length, 160);
      if (mu === 0) await screenshot(`lognormal-${sigma}`, width);
      console.log(JSON.stringify({ width, mu, sigma, mode, peak, points: drawn.points.length }));
    }
    // Preserve the distinct zero-limit behavior, including clipped infinity.
    for (const shape of [0.5, 1, 2]) {
      await choose("gamma", { shape, rate: 1 });
      const drawn = await chart("Gamma", [0, shape + 4 * Math.sqrt(shape)]);
      if (shape === 0.5) assert.ok(drawn.points[0][1] < drawn.points[1][1]);
      else close(drawn.points[0][1], drawn.y(shape === 1 ? 1 : 0), "Gamma zero limit");
    }
    assert.equal(await page.locator(".katex-error").count(), 0);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    console.log(`Density SVG checks passed at ${width}px: support jumps, Lognormal peaks, Gamma limits.`);
  }
  assert.deepEqual(problems, []);
} finally {
  await browser.close();
  if (server) await new Promise((done) => server.close(done));
}
