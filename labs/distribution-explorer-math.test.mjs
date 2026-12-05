import assert from "node:assert/strict";
import test from "node:test";
import { FAMILIES, curve, familyById } from "./distribution-explorer-math.js";

function assertSupport(drawn, lo, hi = Infinity) {
  const { densityXs: xs, density: ys } = drawn;
  assert.equal(xs.length, ys.length);
  for (let i = 1; i < xs.length; i += 1) {
    assert.ok(xs[i] >= xs[i - 1]);
    // Any nonvertical segment that reaches outside support must be zero
    // throughout, not merely at the sampled endpoint outside support.
    if (xs[i] > xs[i - 1] && (xs[i - 1] < lo || xs[i] > hi)) {
      assert.equal(ys[i - 1], 0);
      assert.equal(ys[i], 0);
    }
  }
}

function assertJump(drawn, edge, left, right) {
  const atEdge = drawn.densityXs.flatMap((x, i) => x === edge ? [drawn.density[i]] : []);
  assert.deepEqual(atEdge, [left, right]);
}

test("bernoulli masses sum to one", () => {
  const family = familyById("bernoulli");
  const drawn = curve(family, { p: 0.3 });
  assert.equal(drawn.density[0], 0.7);
  assert.equal(drawn.density[1], 0.3);
  assert.ok(Math.abs(drawn.density.reduce((s, y) => s + y, 0) - 1) < 1e-12);
});

test("normal density at the mean", () => {
  const family = familyById("normal");
  const atMean = family.pmf(0, { mu: 0, sigma: 1 });
  assert.ok(Math.abs(atMean - 1 / Math.sqrt(2 * Math.PI)) < 1e-12);
  assert.ok(Math.abs(family.cdf(0, { mu: 0, sigma: 1 }) - 0.5) < 1e-12);
});

test("student t cdf keeps precision near the median (STA-886)", () => {
  const family = familyById("t");
  assert.ok(Math.abs(family.cdf(1e-8, { df: 1 }) - 0.5000000031830989) < 1e-15);
  assert.ok(Math.abs(family.cdf(-1e-8, { df: 1 }) - 0.4999999968169011) < 1e-15);
  assert.equal(family.cdf(0, { df: 5 }), 0.5);
});

test("exponential distribution function at the mean", () => {
  const family = familyById("exponential");
  const atMean = family.cdf(1, { lambda: 1 });
  assert.ok(Math.abs(atMean - (1 - Math.exp(-1))) < 1e-12);
});

test("poisson mean mass", () => {
  const family = familyById("poisson");
  const p0 = family.pmf(0, { lambda: 2 });
  assert.ok(Math.abs(p0 - Math.exp(-2)) < 1e-12);
  const drawn = curve(family, { lambda: 2 });
  const total = drawn.density.reduce((s, y) => s + y, 0);
  assert.ok(total > 0.99 && total <= 1);
});

test("the other families match their closed forms", () => {
  const at = (id, params, x, density, cdf) => {
    const family = familyById(id);
    assert.ok(Math.abs(family.pmf(x, params) - density) < 1e-12, `${id} density at ${x}`);
    assert.ok(Math.abs(family.cdf(x, params) - cdf) < 1e-12, `${id} cdf at ${x}`);
  };
  const binP = 120 * 0.3 ** 3 * 0.7 ** 7;
  at("binomial", { n: 10, p: 0.3 }, 3, binP, binP + 0.7 ** 10 + 10 * 0.3 * 0.7 ** 9 + 45 * 0.3 ** 2 * 0.7 ** 8);
  at("geometric", { p: 0.3 }, 2, 0.3 * 0.7, 1 - 0.7 ** 2);
  at("uniform", { a: 0, width: 1 }, 0.25, 1, 0.25);
  at("uniform", { a: 0.6, width: 0.9 }, 1, 1 / 0.9, (1 - 0.6) / 0.9);
  at("gamma", { shape: 2, rate: 1 }, 1, Math.exp(-1), 1 - 2 * Math.exp(-1));
  at("beta", { alpha: 2, beta: 2 }, 0.5, 1.5, 0.5);
  at("chi2", { df: 2 }, 2, 0.5 * Math.exp(-1), 1 - Math.exp(-1));
  at("t", { df: 1 }, 0, 1 / Math.PI, 0.5);
  at("cauchy", { x0: 0, gamma: 1 }, 1, 1 / (Math.PI * 2), 0.75);
  at("lognormal", { mu: 0, sigma: 1 }, 1, 1 / Math.sqrt(2 * Math.PI), 0.5);
  at("pareto", { xm: 1, alpha: 2 }, 2, 2 / 8, 0.75);
  at("weibull", { k: 1, lambda: 1 }, 1, Math.exp(-1), 1 - Math.exp(-1));
  at("f", { d1: 2, d2: 2 }, 1, 0.25, 0.5);
});

test("Uniform defaults to U(0, 1) and has a strictly positive width control", () => {
  const family = familyById("uniform");
  assert.deepEqual(family.params.map(({ key }) => key), ["a", "width"]);
  const [lower, width] = family.params;
  assert.deepEqual([lower.min, lower.max, lower.step], [-2, 2, 0.1]);
  assert.deepEqual([width.min, width.max, width.step], [0.1, 5, 0.1]);
  assert.ok(width.min > 0);
  const params = Object.fromEntries(family.params.map(({ key, value }) => [key, value]));
  assert.deepEqual(params, { a: 0, width: 1 });
  assert.deepEqual(family.domain(params), [-0.5, 1.5]);
  assert.equal(family.pmf(0.5, params), 1);
  assert.equal(family.cdf(0.5, params), 0.5);
});

test("every reachable Uniform pair has positive support and the correct density and CDF", () => {
  const family = familyById("uniform");
  const values = ({ min, max, step }) => Array.from(
    { length: Math.round((max - min) / step) + 1 },
    (_, i) => Number((min + i * step).toFixed(1)),
  );
  const [lower, width] = family.params;
  const lowers = values(lower);
  const widths = values(width);
  assert.equal(lowers[0], lower.min);
  assert.equal(lowers.at(-1), lower.max);
  assert.equal(widths[0], width.min);
  assert.equal(widths.at(-1), width.max);
  assert.equal(lowers.length * widths.length, 2050);
  for (const a of lowers) {
    for (const width of widths) {
      const params = { a, width };
      const b = a + width;
      const label = JSON.stringify(params);
      assert.ok(width > 0 && b > a, label);
      assert.ok(Math.abs((b - a) - width) < 1e-12, label);
      assert.deepEqual(family.domain(params), [a - 0.5, b + 0.5]);
      for (const fraction of [0, 0.25, 0.5, 0.75, 1]) {
        const x = a + fraction * width;
        assert.equal(family.pmf(x, params), 1 / width, label);
        assert.ok(Math.abs(family.cdf(x, params) - fraction) < 1e-12, label);
      }
      assert.equal(family.pmf(a - 0.01, params), 0, label);
      assert.equal(family.pmf(b + 0.01, params), 0, label);
      assert.equal(family.cdf(a - 0.01, params), 0, label);
      assert.equal(family.cdf(a, params), 0, label);
      assert.equal(family.cdf(b, params), 1, label);
      assert.equal(family.cdf(b + 0.01, params), 1, label);
      const drawn = curve(family, params);
      assertSupport(drawn, a, b);
      assertJump(drawn, a, 0, 1 / width);
      assertJump(drawn, b, 1 / width, 0);
      assert.ok(drawn.density.every((y) => Number.isFinite(y) && y >= 0), label);
      assert.ok(drawn.cdf.every((y, i) => Number.isFinite(y) && y >= 0 && y <= 1
        && (i === 0 || y >= drawn.cdf[i - 1])), label);
      assert.equal(drawn.cdf[0], 0, label);
      assert.equal(drawn.cdf.at(-1), 1, label);
    }
  }
});

test("Pareto draws a vertical support jump, including grid-aligned edges", () => {
  const family = familyById("pareto");
  for (const params of [{ xm: 1, alpha: 2 }, { xm: 0.5, alpha: 0.5 }, { xm: 3, alpha: 5 }]) {
    for (const points of [6, 160, 161]) {
      const drawn = curve(family, params, points);
      assertSupport(drawn, params.xm);
      assertJump(drawn, params.xm, 0, family.pmf(params.xm, params));
      assert.ok(Math.abs(Math.max(...drawn.density) - params.alpha / params.xm) < 1e-12);
    }
  }
  // The old default segment implied density 0.946 at x = 0.99 < xm.
  const drawn = curve(family, { xm: 1, alpha: 2 });
  const index = drawn.densityXs.findIndex((x) => x >= 0.99);
  assert.equal(drawn.density[index - 1], 0);
  assert.equal(drawn.density[index], 0);
});

test("Uniform support jumps stay ordered when endpoints lie on the grid", () => {
  const drawn = curve(familyById("uniform"), { a: 0, width: 1 }, 5);
  assertSupport(drawn, 0, 1);
  assertJump(drawn, 0, 0, 1);
  assertJump(drawn, 1, 1, 0);
});

test("Lognormal includes its analytic peak and both shoulders inside the unchanged window", () => {
  const family = familyById("lognormal");
  for (const mu of [-1, 0, 1]) {
    for (const sigma of [0.2, 0.5, 1.5]) {
      const drawn = curve(family, { mu, sigma });
      const mode = Math.exp(mu - sigma ** 2);
      const peak = Math.exp(-mu + sigma ** 2 / 2) / (sigma * Math.sqrt(2 * Math.PI));
      const index = drawn.densityXs.indexOf(mode);
      assert.ok(index > 0 && index < drawn.densityXs.length - 1);
      assert.ok(Math.abs(drawn.density[index] - peak) < 1e-12);
      assert.equal(Math.max(...drawn.density), drawn.density[index]);
      for (const neighbor of [index - 1, index + 1]) {
        assert.ok(Math.abs(Math.log(drawn.densityXs[neighbor] / mode)) <= sigma / 4 + 1e-12);
        assert.ok(drawn.density[neighbor] < peak);
        assert.ok(drawn.density[neighbor] > 0.96 * peak);
      }
      assert.equal(drawn.densityXs[0], 0);
      assert.equal(drawn.densityXs.at(-1), drawn.xs.at(-1));
      assert.ok(drawn.density.every(Number.isFinite));
      assert.ok(drawn.densityXs.every((x, i, xs) => i === 0 || x > xs[i - 1]));
    }
  }
  const witness = curve(family, { mu: 0, sigma: 1.5 });
  assert.ok(Math.abs(Math.exp(-2.25) - 0.10539922456186433) < 1e-14);
  assert.ok(Math.abs(Math.max(...witness.density) - 0.8192191558921832) < 1e-12);
  assert.ok(Math.abs(witness.xs[1] - 0.5661454798774956) < 1e-12);
  assert.ok(Math.abs(family.pmf(witness.xs[1], { mu: 0, sigma: 1.5 }) - 0.4371748262472887) < 1e-12);
  const defaults = curve(family, { mu: 0, sigma: 0.5 });
  assert.ok(Math.abs(Math.max(...defaults.density) - 0.904121655799671) < 1e-12);
});

test("CDF grids and all unrelated families retain their original samples", () => {
  for (const family of FAMILIES) {
    const params = Object.fromEntries(family.params.map(({ key, value }) => [key, value]));
    const [lo, hi] = family.domain(params);
    const xs = family.discrete
      ? Array.from({ length: Math.floor(hi) - Math.ceil(lo) + 1 }, (_, i) => Math.ceil(lo) + i)
      : Array.from({ length: 160 }, (_, i) => lo + i * ((hi - lo) / 159));
    const drawn = curve(family, params);
    assert.deepEqual(drawn.xs, xs, family.id);
    assert.deepEqual(drawn.cdf, xs.map((x) => family.cdf(x, params)), family.id);
    if (!["uniform", "pareto", "lognormal"].includes(family.id)) {
      assert.deepEqual(drawn.densityXs, xs, family.id);
      assert.deepEqual(drawn.density, xs.map((x) => family.pmf(x, params)), family.id);
    }
  }
});

test("gamma, chi-squared and F densities take their right-hand limit at zero", () => {
  const close = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b));
  const cases = [
    // Divergent: shape below one, so the density blows up as x falls to zero.
    { id: "gamma", params: { shape: 0.5, rate: 1 }, limit: Infinity },
    { id: "chi2", params: { df: 1 }, limit: Infinity },
    { id: "f", params: { d1: 1, d2: 10 }, limit: Infinity },
    // Finite: shape exactly one, so the density approaches a positive constant.
    { id: "gamma", params: { shape: 1, rate: 2 }, limit: 2 },
    { id: "chi2", params: { df: 2 }, limit: 0.5 },
    { id: "f", params: { d1: 2, d2: 10 }, limit: 1 },
    // Vanishing: shape above one, so the density falls to zero.
    { id: "gamma", params: { shape: 2, rate: 1 }, limit: 0 },
    { id: "chi2", params: { df: 4 }, limit: 0 },
    { id: "f", params: { d1: 5, d2: 10 }, limit: 0 },
  ];
  for (const { id, params, limit } of cases) {
    const family = familyById(id);
    const label = `${id} ${JSON.stringify(params)}`;
    const atZero = family.pmf(0, params);
    if (limit === Infinity) {
      assert.equal(atZero, Infinity, `${label} diverges at zero`);
      // Strictly decreasing just to the right of zero: no false dip.
      const near = [1e-8, 1e-6, 1e-4, 1e-2].map((x) => family.pmf(x, params));
      for (let i = 1; i < near.length; i += 1) assert.ok(near[i] < near[i - 1], `${label} falls away from zero`);
    } else {
      assert.ok(close(atZero, limit), `${label} limit ${atZero} should be ${limit}`);
      assert.ok(Math.abs(family.pmf(1e-9, params) - limit) < 1e-6, `${label} is continuous at zero`);
    }
    // The first plotted point is the left edge, x = 0.
    const drawn = curve(family, params);
    assert.equal(drawn.xs[0], 0);
    assert.equal(drawn.density[0], atZero);
    // The distribution function is unchanged: zero at and below zero.
    assert.equal(family.cdf(0, params), 0, `${label} cdf at zero`);
    assert.equal(drawn.cdf[0], 0);
    assert.equal(family.pmf(-0.5, params), 0, `${label} density left of zero`);
    assert.equal(family.cdf(-0.5, params), 0, `${label} cdf left of zero`);
  }
});

test("finite zero limits match the closed forms", () => {
  // Gamma(1, rate) is Exponential(rate); chi-squared(2) is Exponential(1/2).
  assert.ok(Math.abs(familyById("gamma").pmf(0, { shape: 1, rate: 2 }) - familyById("exponential").pmf(0, { lambda: 2 })) < 1e-12);
  assert.ok(Math.abs(familyById("chi2").pmf(0, { df: 2 }) - familyById("exponential").pmf(0, { lambda: 0.5 })) < 1e-12);
  // F(2, d2) has density (1 + 2x/d2)^(-(1 + d2/2)), which is 1 at zero for every d2.
  for (const d2 of [1, 2, 10, 40]) {
    assert.ok(Math.abs(familyById("f").pmf(0, { d1: 2, d2 }) - 1) < 1e-12, `F(2, ${d2})`);
  }
});
