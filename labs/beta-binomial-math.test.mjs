// Node test for Beta-Binomial updating. Summaries are held to SciPy.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import * as beta from "./beta-binomial-math.js";
import { mount } from "./beta-binomial.js";
import { betaBinomPmf, betaPdf, binomPmf } from "./stat-math.js";
import { installLabDom, pressKey } from "./test/dom.mjs";

const root = dirname(fileURLToPath(import.meta.url));
const reference = JSON.parse(readFileSync(join(root, "fixtures", "stats-reference.json"), "utf8"));
const { betaAbs, betaRel, quantileAbs, quantileRel } = reference.tolerances;

function close(actual, expected, absTol, relTol, label) {
  assert.ok(Number.isFinite(actual), `${label} not finite: ${actual}`);
  const gap = Math.abs(actual - expected);
  assert.ok(gap <= absTol + relTol * Math.abs(expected), `${label} ${actual} vs ${expected}, gap ${gap}`);
}

test("posterior summaries match SciPy, including the chapter's three priors", () => {
  for (const row of reference.betaLab) {
    const label = `Beta(${row.alpha},${row.beta}) with ${row.x}/${row.n}`;
    const updated = beta.update({ alpha: row.alpha, beta: row.beta, n: row.n, x: row.x, level: row.level });
    assert.equal(updated.error, undefined, label);
    close(updated.posterior.a, row.postA, 0, 0, `${label} a`);
    close(updated.posterior.b, row.postB, 0, 0, `${label} b`);
    close(updated.posterior.mean, row.postMean, 1e-12, 0, `${label} mean`);
    close(updated.posterior.sd, row.postSd, 1e-12, 1e-12, `${label} sd`);
    close(updated.weight, row.weight, 1e-12, 0, `${label} weight`);
    close(updated.blended, row.blended, 1e-12, 0, `${label} blended`);
    close(updated.blended, updated.posterior.mean, 1e-12, 0, `${label} identity`);
    if (row.postMode === null) assert.equal(updated.posterior.mode, null, label);
    else close(updated.posterior.mode, row.postMode, 1e-12, 0, `${label} mode`);
    close(updated.posterior.lower, row.lower, quantileAbs, quantileRel, `${label} lower`);
    close(updated.posterior.upper, row.upper, quantileAbs, quantileRel, `${label} upper`);
    if (row.proportion === null) assert.equal(updated.proportion, null, label);
    else close(updated.proportion, row.proportion, 0, 0, `${label} proportion`);
    const predicted = beta.prediction({ alpha: row.alpha, beta: row.beta, n: row.n, x: row.x }, row.future);
    assert.equal(predicted.error, undefined, label);
    close(predicted.mean, row.predMean, 1e-12, 1e-12, `${label} predictive mean`);
    close(predicted.predictiveVariance, row.predVar, 1e-9, 1e-9, `${label} predictive variance`);
    close(predicted.plugInVariance, row.plugVar, 1e-12, 1e-12, `${label} plug-in variance`);
    const mass = predicted.rows.reduce((sum, item) => sum + item.predictive, 0);
    close(mass, 1, 1e-12, 0, `${label} predictive total`);
  }
});

test("a uniform prior and 3 heads in 10 tosses has posterior mean 1/3", () => {
  const updated = beta.update({ alpha: 1, beta: 1, n: 10, x: 3 });
  assert.equal(updated.posterior.mean, 1 / 3);
  assert.equal(updated.posterior.mode, 0.3);
  const chapter = beta.PRESETS.map((item) => [item.alpha, item.beta]);
  assert.deepEqual(chapter, [[5, 5], [1, 1], [0.6, 0.6]]);
});

const modeCases = [
  [0.6, 0.6, null, "none: the density is unbounded at both ends"],
  [0.5, 0.8, null, "none: the density is unbounded at both ends"],
  [0.8, 0.5, null, "none: the density is unbounded at both ends"],
  [0.5, 1, null, "none: the density is unbounded near 0"],
  [0.5, 2, null, "none: the density is unbounded near 0"],
  [1, 0.5, null, "none: the density is unbounded near 1"],
  [1, 1, null, "every point: the density is flat"],
  [1, 2, null, "none: finite supremum approached at 0, not attained"],
  [2, 0.5, null, "none: the density is unbounded near 1"],
  [2, 1, null, "none: finite supremum approached at 1, not attained"],
  [2, 2, 0.5, ""],
  [2, 3, 1 / 3, ""],
  [3, 2, 2 / 3, ""],
];

test("only interior maxima are numeric on the open support", () => {
  for (const [a, b, mode, modeNote] of modeCases) {
    const summary = beta.betaSummary(a, b);
    assert.equal(summary.mode, mode, `Beta(${a}, ${b}) mode`);
    assert.equal(summary.modeNote, modeNote, `Beta(${a}, ${b}) mode note`);
    const updated = beta.update({ alpha: a, beta: b, n: 0, x: 0 });
    assert.deepEqual(updated.prior, summary);
    assert.deepEqual(updated.posterior, summary);
  }
});

test("posterior shapes determine whether a mode exists after data", () => {
  for (const [alpha, betaShape, x, endpoint] of [[0.6, 1, 0, 0], [1, 0.6, 1, 1]]) {
    const updated = beta.update({ alpha, beta: betaShape, n: 1, x });
    assert.equal(updated.posterior.mode, null);
    assert.equal(updated.posterior.modeNote, `none: the density is unbounded near ${endpoint}`);
    const interior = beta.update({ alpha, beta: betaShape, n: 2, x: 1 });
    assert.ok(interior.posterior.mode > 0 && interior.posterior.mode < 1);
    assert.equal(interior.posterior.modeNote, "");
  }
  for (const x of [0, 1]) {
    const updated = beta.update({ alpha: 1, beta: 1, n: 1, x });
    assert.equal(updated.posterior.mode, null);
    assert.equal(updated.posterior.modeNote, `none: finite supremum approached at ${x}, not attained`);
  }
});

test("the Mode readout names each open-support case through the lab controls", (t) => {
  const { root, cleanup } = installLabDom(t);
  cleanup(mount(root));
  const set = (name, value) => {
    const input = root.querySelector(`input[aria-label="${name} as a number"]`);
    input.value = String(value);
    input.dispatchEvent({ type: "input" });
  };
  set("Tosses n", 0);
  for (const [a, b, mode, modeNote] of modeCases) {
    set("Prior heads α", a);
    set("Prior tails β", b);
    const item = root.querySelectorAll(".readout-label").find((label) => label.textContent === "Mode").parentElement;
    if (mode === null) assert.equal(item.querySelector("b").textContent, modeNote);
    else assert.ok(Math.abs(Number(item.querySelector("b").textContent) - mode) < 0.001);
  }
});

test("endpoint and flat summaries retain analytic means, intervals and predictions", () => {
  // Closed-form quantiles and two-toss probabilities, independent of mode.
  const cases = [
    [1, 2, 1 / 3, 1 / 18, (p) => 1 - Math.sqrt(1 - p), [1 / 2, 1 / 3, 1 / 6]],
    [0.5, 1, 1 / 3, 4 / 45, (p) => p ** 2, [8 / 15, 4 / 15, 1 / 5]],
    [0.5, 0.5, 1 / 2, 1 / 8, (p) => Math.sin(Math.PI * p / 2) ** 2, [3 / 8, 1 / 4, 3 / 8]],
    [1, 1, 1 / 2, 1 / 12, (p) => p, [1 / 3, 1 / 3, 1 / 3]],
  ];
  for (const [a, b, mean, variance, quantile, mass] of cases) {
    for (const reflected of [false, true]) {
      const params = { alpha: reflected ? b : a, beta: reflected ? a : b, n: 0, x: 0 };
      const { posterior, blended } = beta.update(params);
      const expectedMean = reflected ? 1 - mean : mean;
      close(posterior.mean, expectedMean, 1e-12, 0, "mean");
      close(blended, expectedMean, 1e-12, 0, "blended mean");
      close(posterior.variance, variance, 1e-12, 0, "variance");
      close(posterior.lower, reflected ? 1 - quantile(0.975) : quantile(0.025), quantileAbs, quantileRel, "lower");
      close(posterior.upper, reflected ? 1 - quantile(0.025) : quantile(0.975), quantileAbs, quantileRel, "upper");
      const predicted = beta.prediction(params, 2);
      const expectedMass = reflected ? [...mass].reverse() : mass;
      for (const [k, probability] of expectedMass.entries()) {
        close(predicted.rows[k].predictive, probability, 1e-12, 0, `predictive mass at ${k}`);
        close(predicted.rows[k].plugIn, [(1 - expectedMean) ** 2, 2 * expectedMean * (1 - expectedMean), expectedMean ** 2][k], 1e-12, 0, `plug-in mass at ${k}`);
      }
      close(predicted.mean, 2 * expectedMean, 1e-12, 0, "predictive mean");
      close(predicted.predictiveVariance, 2 * expectedMean * (1 - expectedMean) + 2 * variance, 1e-12, 0, "predictive variance");
      close(predicted.plugInVariance, 2 * expectedMean * (1 - expectedMean), 1e-12, 0, "plug-in variance");
    }
  }
});

test("no tosses leaves the prior as the posterior", () => {
  const updated = beta.update({ alpha: 5, beta: 5, n: 0, x: 0 });
  assert.equal(updated.proportion, null);
  assert.equal(updated.weight, 1);
  assert.equal(updated.posterior.mean, updated.prior.mean);
  assert.equal(updated.posterior.lower, updated.prior.lower);
});

test("the curves are the beta densities, and a bad input is refused", () => {
  const curves = beta.densityCurves({ alpha: 5, beta: 5, n: 10, x: 3 }, 40);
  assert.ok(curves.length > 10);
  assert.ok(curves[0].theta > 0 && curves.at(-1).theta < 1);
  for (const row of curves) {
    close(row.prior, betaPdf(row.theta, 5, 5), betaAbs, betaRel, "prior curve");
    close(row.likelihood, betaPdf(row.theta, 4, 8), betaAbs, betaRel, "likelihood curve");
    close(row.posterior, betaPdf(row.theta, 8, 12), betaAbs, betaRel, "posterior curve");
  }
  assert.match(beta.update({ alpha: 0, beta: 1, n: 10, x: 1 }).error, /α/);
  assert.match(beta.update({ alpha: 1, beta: 1, n: 10, x: 11 }).error, /heads/);
  assert.match(beta.update({ alpha: 1, beta: 1, n: -1, x: 0 }).error, /tosses/);
  assert.match(beta.prediction({ alpha: 1, beta: 1, n: 0, x: 0 }, 0).error, /Future/);
  assert.equal(beta.validate({ alpha: 2, beta: 2, n: 3, x: 1 }), null);
});

test("seeded tosses are prefix-stable and use the true probability", () => {
  const first = beta.tosses(2026, 0.3, 0, 10);
  const second = beta.tosses(2026, 0.3, 0, 25);
  const rest = beta.tosses(2026, 0.3, 10, 15);
  assert.equal(first.heads + rest.heads, second.heads);
  assert.equal(first.heads + first.tails, 10);
  assert.equal(beta.tosses(2026, 0, 0, 20).heads, 0);
  assert.equal(beta.tosses(2026, 1, 0, 8).heads, 8);
  assert.match(beta.tosses(2026, 1.2, 0, 1).error, /true probability/);
  const fair = beta.tosses(7, 1, 0, 1);
  assert.equal(fair.heads, 1);
});

test("one predictive probability matches the beta-binomial mass", () => {
  const predicted = beta.prediction({ alpha: 2, beta: 2, n: 10, x: 8 }, 5);
  assert.equal(predicted.rows[4].predictive, betaBinomPmf(4, 5, 10, 4));
  assert.ok(predicted.predictiveVariance > predicted.plugInVariance);
});

test("Shift-arrows accelerate every Beta-Binomial slider and keep numeric twins in step", (t) => {
  const { root, cleanup } = installLabDom(t);
  cleanup(mount(root));

  const hint = root.querySelector(".control-hint");
  assert.ok(hint?.id);
  assert.match(hint.textContent, /Arrow keys move a focused slider\. Shift changes α and β by 1, n, x and m by 10, and the true probability by 0\.1\./);

  const labels = ["Prior heads α", "Prior tails β", "Tosses n", "Heads x", "True probability", "Future tosses m"];
  for (const label of labels) {
    const slider = root.querySelector(`input[aria-label="${label}"]`);
    assert.equal(slider.getAttribute("aria-describedby"), hint.id, label);
  }

  const alphaSlider = root.querySelector('input[aria-label="Prior heads α"]');
  const alphaNumber = root.querySelector('input[aria-label="Prior heads α as a number"]');
  assert.equal(pressKey(alphaSlider, "ArrowRight", { shiftKey: true }).defaultPrevented, true);
  assert.equal(alphaSlider.value, "6");
  assert.equal(alphaNumber.value, "6");
  for (let i = 0; i < 10; i += 1) pressKey(alphaSlider, "ArrowLeft", { shiftKey: true });
  assert.equal(alphaSlider.value, "0.1");
  assert.equal(alphaNumber.value, "0.1");

  const nSlider = root.querySelector('input[aria-label="Tosses n"]');
  const nNumber = root.querySelector('input[aria-label="Tosses n as a number"]');
  const xSlider = root.querySelector('input[aria-label="Heads x"]');
  const xNumber = root.querySelector('input[aria-label="Heads x as a number"]');
  pressKey(nSlider, "ArrowRight", { shiftKey: true });
  assert.equal(nSlider.value, "20");
  assert.equal(nNumber.value, "20");
  pressKey(xSlider, "ArrowRight", { shiftKey: true });
  assert.equal(xSlider.value, "13");
  assert.equal(xNumber.value, "13");
  // Stepping n down clamps x to the new toss count.
  pressKey(nSlider, "ArrowLeft", { shiftKey: true });
  assert.equal(nSlider.value, "10");
  assert.equal(xSlider.value, "10");
  assert.equal(xNumber.value, "10");

  const truthSlider = root.querySelector('input[aria-label="True probability"]');
  const truthNumber = root.querySelector('input[aria-label="True probability as a number"]');
  pressKey(truthSlider, "ArrowLeft", { shiftKey: true });
  assert.equal(truthSlider.value, "0.2");
  assert.equal(truthNumber.value, "0.2");

  const futureSlider = root.querySelector('input[aria-label="Future tosses m"]');
  const futureNumber = root.querySelector('input[aria-label="Future tosses m as a number"]');
  pressKey(futureSlider, "ArrowUp", { shiftKey: true });
  assert.equal(futureSlider.value, "15");
  assert.equal(futureNumber.value, "15");
  pressKey(futureSlider, "ArrowDown", { shiftKey: true });
  pressKey(futureSlider, "ArrowDown", { shiftKey: true });
  assert.equal(futureSlider.value, "1");
  assert.equal(futureNumber.value, "1");
});


test("endpoint warnings distinguish slow divergence, bounded curves and sampled clipping", (t) => {
  const { root, cleanup } = installLabDom(t);
  cleanup(mount(root));
  const set = (name, value) => {
    const input = root.querySelector(`input[aria-label="${name} as a number"]`);
    input.value = String(value);
    input.dispatchEvent({ type: "input" });
  };
  const cases = [
    { alpha: 0.99, beta: 1, n: 0, x: 0, prior: "0", posterior: "0", clipped: false },
    { alpha: 1, beta: 0.99, n: 0, x: 0, prior: "1", posterior: "1", clipped: false },
    { alpha: 1, beta: 1, n: 0, x: 0, prior: null, posterior: null, clipped: false },
    { alpha: 5, beta: 5, n: 10, x: 3, prior: null, posterior: null, clipped: false },
    { alpha: 0.6, beta: 0.6, n: 0, x: 0, prior: "0 and θ = 1", posterior: "0 and θ = 1", clipped: true },
    // Data remove one divergent endpoint, then both; the prior still diverges.
    { alpha: 0.6, beta: 0.6, n: 1, x: 1, prior: "0 and θ = 1", posterior: "1", clipped: true },
    { alpha: 0.6, beta: 0.6, n: 1, x: 0, prior: "0 and θ = 1", posterior: "0", clipped: true },
    { alpha: 0.6, beta: 0.6, n: 2, x: 1, prior: "0 and θ = 1", posterior: null, clipped: true },
    // Finite endpoint peaks can exceed the axis too, without divergence.
    { alpha: 1, beta: 100, n: 0, x: 0, prior: null, posterior: null, clipped: true },
    { alpha: 100, beta: 1, n: 0, x: 0, prior: null, posterior: null, clipped: true },
  ];
  for (const row of cases) {
    set("Tosses n", row.n);
    set("Heads x", row.x);
    set("Prior heads α", row.alpha);
    set("Prior tails β", row.beta);
    const note = root.querySelector(".graph-note").textContent;
    if (row.prior !== null || row.posterior !== null) {
      for (const [label, ends] of [["Prior", row.prior], ["Posterior", row.posterior]]) {
        const description = ends === null ? "bounded at both endpoints" : `unbounded at θ = ${ends}`;
        assert.ok(note.includes(`${label} density is ${description}.`), note);
      }
    } else {
      assert.doesNotMatch(note, /unbounded/);
    }
    if (row.clipped) assert.match(note, /Some sampled density heights are clipped to the axis\./);
    else if (row.prior !== null) assert.match(note, /No sampled density heights are clipped to the axis\./);
    else assert.doesNotMatch(note, /clipped/);

    // Check the real sampling grid: the slow witnesses must fit entirely
    // below the existing ceiling, while the clipping witnesses must exceed it.
    const curves = beta.densityCurves(row);
    const interior = curves.filter(({ theta }) => theta > 0.02 && theta < 0.98);
    const heights = (rows) => rows.flatMap(({ prior, likelihood, posterior }) => [prior, likelihood, posterior]);
    const ceiling = Math.max(1, ...heights(interior).filter(Number.isFinite)) * 1.15;
    assert.ok(heights(curves).every(Number.isFinite));
    assert.equal(Math.max(...heights(curves)) > ceiling, row.clipped);
  }
  // Invalid shapes must clear the old warning, not classify a density.
  set("Prior heads α", 0);
  assert.equal(root.querySelector(".graph-note").textContent, "");
  assert.match(root.querySelector(".control-note").textContent, /α must be/);
});

test("truth changes retain counts and only affect subsequent simulated tosses", (t) => {
  const { root, cleanup } = installLabDom(t);
  cleanup(mount(root));
  const number = (name) => root.querySelector(`input[aria-label="${name} as a number"]`);
  const set = (name, value) => {
    const input = number(name);
    input.value = String(value);
    input.dispatchEvent({ type: "input" });
  };
  const click = (text) => root.querySelectorAll("button").find((button) => button.textContent === text).dispatchEvent({ type: "click" });
  const posterior = () => root.querySelectorAll(".readout-label").find((label) => label.textContent === "Posterior").parentElement.querySelector("b").textContent;
  set("Tosses n", 0);
  assert.equal(number("Heads x").value, "0");
  set("True probability", 0);
  click("Toss 10");
  assert.equal(number("Tosses n").value, "10");
  assert.equal(number("Heads x").value, "0");
  assert.equal(posterior(), "Beta(5, 15)");
  set("True probability", 1);
  assert.equal(number("Tosses n").value, "10");
  assert.equal(number("Heads x").value, "0");
  assert.equal(posterior(), "Beta(5, 15)");
  click("Toss 10");
  assert.equal(number("Tosses n").value, "20");
  assert.equal(number("Heads x").value, "10");
  assert.equal(posterior(), "Beta(15, 15)");
  click("Reset");
  assert.equal(number("Tosses n").value, "10");
  assert.equal(number("Heads x").value, "3");
});

test("predictive variance equals the plug-in variance at m=1 and has the stated gap", () => {
  for (const params of [beta.DEFAULTS, { alpha: 0.99, beta: 1, n: 0, x: 0 }]) {
    const { posterior } = beta.update(params);
    for (const m of [1, 5, 60]) {
      const predicted = beta.prediction(params, m);
      close(predicted.predictiveVariance - predicted.plugInVariance, m * (m - 1) * posterior.variance, 1e-12, 1e-12, "variance gap");
      if (m === 1) {
        for (const row of predicted.rows) close(row.predictive, row.plugIn, 1e-12, 0, "one-toss mass");
      }
    }
  }
  close(beta.prediction(beta.DEFAULTS, 1).predictiveVariance, 0.24, 1e-12, 0, "default one-toss variance");
  close(beta.prediction(beta.DEFAULTS, 5).predictiveVariance, 10 / 7, 1e-12, 0, "default five-toss variance");
});

test("a first head on toss three and a fixed three-toss count share the Beta update", () => {
  // Stopping at the first head gives theta*(1-theta)^2; fixing n=3 adds
  // only the constant binomial coefficient 3. Neither changes the kernel.
  for (const theta of [0.1, 0.3, 0.5, 0.9]) {
    const stoppedLikelihood = theta * (1 - theta) ** 2;
    close(binomPmf(1, 3, theta), 3 * stoppedLikelihood, 1e-12, 0, "likelihood ratio");
    close(betaPdf(theta, 2, 3), 12 * stoppedLikelihood, 1e-12, 0, "normalised posterior");
  }
  const { posterior } = beta.update({ alpha: 1, beta: 1, n: 3, x: 1 });
  assert.equal(posterior.a, 2);
  assert.equal(posterior.b, 3);
});
