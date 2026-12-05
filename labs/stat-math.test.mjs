// Node test for the shared distribution functions. No browser.
// Reference numbers were computed by labs/reference_stats.py with SciPy.
//
// Tolerances live in labs/fixtures/stats-reference.json:
//   |JS - reference| <= abs + rel * |reference|

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import * as math from "./stat-math.js";

const root = dirname(fileURLToPath(import.meta.url));
const reference = JSON.parse(readFileSync(join(root, "fixtures", "stats-reference.json"), "utf8"));
const tol = reference.tolerances;

function close(actual, expected, absTol, relTol = 0, label = "") {
  assert.ok(Number.isFinite(actual), `${label} not finite: ${actual}`);
  assert.ok(Number.isFinite(expected), `${label} reference not finite: ${expected}`);
  const gap = Math.abs(actual - expected);
  assert.ok(gap <= absTol + relTol * Math.abs(expected), `${label} ${actual} vs ${expected}, gap ${gap}`);
}

test("log-gamma and log-beta match SciPy", () => {
  for (const row of reference.lgamma) close(math.lgamma(row.x), row.value, tol.lgammaAbs, tol.lgammaRel, `lgamma(${row.x})`);
  for (const row of reference.lbeta) close(math.lbeta(row.a, row.b), row.value, tol.lgammaAbs, tol.lgammaRel, `lbeta(${row.a},${row.b})`);
  close(math.lgamma(1), 0, tol.lgammaAbs, 0, "lgamma(1)");
  close(math.lgamma(2), 0, tol.lgammaAbs, 0, "lgamma(2)");
  close(math.lgamma(3), Math.log(2), tol.lgammaAbs, tol.lgammaRel, "lgamma(3)");
  assert.ok(Number.isNaN(math.lgamma(0)));
  assert.ok(Number.isNaN(math.lgamma(-1)));
});

test("beta density, cdf, survival and quantile match SciPy, including shapes below 1 and 500", () => {
  for (const row of reference.betaPdf) {
    const got = math.betaPdf(row.x, row.a, row.b);
    if (row.infinite) {
      assert.equal(got, Infinity, `pdf(${row.x}; ${row.a}, ${row.b})`);
      continue;
    }
    close(got, row.value, tol.betaAbs, tol.betaRel, `pdf(${row.x}; ${row.a}, ${row.b})`);
  }
  for (const row of reference.betaCdf) close(math.betaCdf(row.x, row.a, row.b), row.value, tol.betaAbs, tol.betaRel, `cdf(${row.x}; ${row.a}, ${row.b})`);
  for (const row of reference.betaSf) close(math.betaSurvival(row.x, row.a, row.b), row.value, tol.betaAbs, tol.betaRel, `sf(${row.x}; ${row.a}, ${row.b})`);
  for (const row of reference.betaPpf) {
    const got = math.betaQuantile(row.p, row.a, row.b);
    close(got, row.value, tol.quantileAbs, tol.quantileRel, `ppf(${row.p}; ${row.a}, ${row.b})`);
    const cdf = row.p > 0.5 ? 1 - math.betaSurvival(got, row.a, row.b) : math.betaCdf(got, row.a, row.b);
    close(cdf, row.p, 1e-8, 1e-6, `cdf of ppf(${row.p}; ${row.a}, ${row.b})`);
  }
});

test("normal and t cdf and quantiles match SciPy, including tails to 1e-12", () => {
  for (const row of reference.normalCdf) close(math.normalCdf(row.z), row.value, tol.quantileAbs, tol.quantileRel, `Phi(${row.z})`);
  for (const row of reference.normalPpf) close(math.normalQuantile(row.p), row.value, tol.quantileAbs, tol.quantileRel, `Phi^{-1}(${row.p})`);
  for (const row of reference.tCdf) close(math.tCdf(row.t, row.df), row.value, tol.quantileAbs, tol.quantileRel, `t cdf(${row.t}, ${row.df})`);
  for (const row of reference.tPpf) close(math.tQuantile(row.p, row.df), row.value, tol.quantileAbs, tol.quantileRel, `t ppf(${row.p}, ${row.df})`);
  assert.equal(math.normalCdf(0), 0.5);
  assert.equal(math.normalQuantile(0), -Infinity);
  assert.equal(math.normalQuantile(1), Infinity);
  assert.equal(math.tQuantile(0.5, 5), 0);
});

test("gamma limits at x = Infinity, and normalCdf at overflow arguments (STA-871)", () => {
  assert.equal(math.gammaP(1, Infinity), 1);
  assert.equal(math.gammaQ(1, Infinity), 0);
  assert.equal(math.gammaP(2.5, Infinity), 1);
  assert.equal(math.gammaQ(2.5, Infinity), 0);
  assert.equal(math.normalCdf(-1e200), 0);
  assert.equal(math.normalCdf(1e200), 1);
  // Shape 1 is the exponential: P(1, x) = 1 - e^-x and Q(1, x) = e^-x.
  for (const x of [0.5, 1, 2, 7.25]) {
    close(math.gammaP(1, x), 1 - Math.exp(-x), 1e-14, 1e-12, `P(1, ${x})`);
    close(math.gammaQ(1, x), Math.exp(-x), 1e-14, 1e-12, `Q(1, ${x})`);
  }
  // Invalid shapes stay NaN, including at infinity.
  assert.ok(Number.isNaN(math.gammaP(0, Infinity)));
  assert.ok(Number.isNaN(math.gammaQ(-1, Infinity)));
  assert.ok(Number.isNaN(math.gammaP(1, NaN)));
  assert.ok(Number.isNaN(math.gammaQ(1, NaN)));
});

test("t cdf and quantile keep precision near the median (STA-886)", () => {
  // df = 1 is the standard Cauchy: F(x) = 1/2 + arctan(x)/pi, and the
  // quantile is tan(pi (p - 1/2)).
  close(math.tCdf(1e-8, 1), 0.5000000031830989, 1e-15, 0, "tCdf(1e-8, 1)");
  close(math.tCdf(-1e-8, 1), 0.4999999968169011, 1e-15, 0, "tCdf(-1e-8, 1)");
  close(math.tCdf(0.25, 1), 0.5 + Math.atan(0.25) / Math.PI, 1e-14, 0, "tCdf(0.25, 1)");
  close(math.tQuantile(0.500000001, 1), 3.141592653589793e-9, 1e-15, 1e-6, "tQuantile(0.500000001, 1)");
  close(math.tQuantile(0.6, 1), Math.tan(Math.PI * 0.1), 1e-12, 0, "tQuantile(0.6, 1)");
  close(math.tQuantile(0.4, 1), -Math.tan(Math.PI * 0.1), 1e-12, 0, "tQuantile(0.4, 1)");
  // Centre-region values from SciPy for df > 1.
  close(math.tCdf(0.5, 5), 0.6808505641795355, 1e-12, 0, "tCdf(0.5, 5)");
  close(math.tCdf(1e-6, 5), 0.5000003796066899, 1e-12, 0, "tCdf(1e-6, 5)");
  close(math.tQuantile(0.6, 5), 0.2671808657041451, 1e-12, 0, "tQuantile(0.6, 5)");
  close(math.tQuantile(0.55, 2), 0.1421338109037404, 1e-12, 0, "tQuantile(0.55, 2)");
  // The exact median is unchanged.
  assert.equal(math.tCdf(0, 5), 0.5);
  assert.equal(math.tQuantile(0.5, 5), 0);
});

test("beta survival and quantile keep small-x precision (STA-891)", () => {
  // For Beta(a, 1) the cdf is x^a, so the survival is 1 - x^a exactly.
  close(math.betaSurvival(1e-20, 0.1, 1), 0.99, 1e-12, 0, "betaSurvival(1e-20, 0.1, 1)");
  close(math.betaSurvival(1e-30, 0.5, 1), 1 - 1e-15, 1e-12, 0, "betaSurvival(1e-30, 0.5, 1)");
  close(math.betaQuantile(0.65, 0.01, 1), 1.9558505399828614e-19, 0, 1e-6, "betaQuantile(0.65, 0.01, 1)");
  // The exact endpoints are unchanged.
  assert.equal(math.betaSurvival(0, 0.1, 1), 1);
  assert.equal(math.betaSurvival(1, 0.1, 1), 0);
  // A nonzero upper tail near 1: for Beta(1, b) the survival is (1 - x)^b.
  close(math.betaSurvival(1 - 1e-8, 1, 2), 1e-16, 0, 1e-6, "betaSurvival(1 - 1e-8, 1, 2)");
  // Survival and cdf still complement at ordinary arguments.
  for (const [x, a, b] of [[0.3, 2, 5], [0.7, 0.5, 0.5], [0.05, 1, 3]]) {
    close(math.betaSurvival(x, a, b) + math.betaCdf(x, a, b), 1, 1e-12, 0, `sf + cdf (${x}; ${a}, ${b})`);
  }
});

test("binomial and beta-binomial probabilities match SciPy", () => {
  for (const row of reference.binomPmf) close(math.binomPmf(row.k, row.n, row.p), row.value, tol.pmfAbs, tol.pmfRel, `binom(${row.k}; ${row.n}, ${row.p})`);
  for (const row of reference.betaBinomPmf) {
    close(math.betaBinomPmf(row.k, row.m, row.a, row.b), row.value, tol.pmfAbs, tol.pmfRel, `betabinom(${row.k}; ${row.m}, ${row.a}, ${row.b})`);
  }
  assert.equal(math.binomPmf(-1, 10, 0.3), 0);
  assert.equal(math.binomPmf(11, 10, 0.3), 0);
  assert.equal(math.binomPmf(0, 5, 0), 1);
  assert.equal(math.binomPmf(5, 5, 1), 1);
  assert.ok(Number.isNaN(math.binomPmf(1.5, 5, 0.2)));
  assert.equal(math.betaBinomPmf(3, 2, 1, 1), 0);
});

test("the seeded normal draws match the reference generator", () => {
  const uniform = math.mulberry32(reference.seededNormal.seed);
  const normal = math.normalStream(uniform);
  reference.seededNormal.values.forEach((expected, index) => {
    close(reference.seededNormal.truth + reference.seededNormal.sd * normal(), expected, tol.sampleAbs, 0, `normal draw ${index}`);
  });
  const exp = math.mulberry32(reference.seededExponential.seed);
  reference.seededExponential.values.forEach((expected, index) => {
    close(-reference.seededExponential.truth * Math.log(exp()), expected, tol.sampleAbs, 0, `exponential draw ${index}`);
  });
});

test("a bad argument is not a probability", () => {
  assert.ok(Number.isNaN(math.betaCdf(0.2, 0, 1)));
  assert.ok(Number.isNaN(math.betaQuantile(1.1, 2, 2)));
  assert.ok(Number.isNaN(math.normalQuantile(-0.1)));
  assert.ok(Number.isNaN(math.tCdf(0, 0)));
  assert.ok(Number.isNaN(math.betaBinomPmf(0, 3, -1, 1)));
  assert.equal(math.formatNumber(0), "0");
  assert.equal(math.formatNumber(1 / 3).includes("0.3333"), true);
  assert.equal(math.formatNumber(Number.NaN), "not finite");
});
