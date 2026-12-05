// Node test for the Markov-chain laboratory. Stationary vectors are held
// to a NumPy null-space calculation from labs/reference_stats.py.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import * as markov from "./markov-math.js";
import { mount } from "./markov-chain.js";
import { mulberry32 } from "./stat-math.js";
import { installLabDom, pressKey } from "./test/dom.mjs";

const root = dirname(fileURLToPath(import.meta.url));
const reference = JSON.parse(readFileSync(join(root, "fixtures", "stats-reference.json"), "utf8"));
const { stationaryAbs } = reference.tolerances;

function close(actual, expected, absTol, label) {
  assert.ok(Number.isFinite(actual), `${label} not finite: ${actual}`);
  const gap = Math.abs(actual - expected);
  assert.ok(gap <= absTol, `${label} ${actual} vs ${expected}, gap ${gap}`);
}

function closeVector(actual, expected, label) {
  assert.equal(actual.length, expected.length, label);
  actual.forEach((value, index) => close(value, expected[index], stationaryAbs, `${label}[${index}]`));
  close(actual.reduce((sum, value) => sum + value, 0), 1, 1e-12, `${label} total`);
}

function byName(name) {
  return reference.markov.find((row) => row.name === name);
}

test("preset matrices are the reference chains, and the exercise chain is absent", () => {
  for (const row of reference.markov) {
    if (row.name === "absorbing") continue;
    const preset = markov.PRESETS.find((item) => item.id === row.name);
    assert.ok(preset, row.name);
    preset.matrix.forEach((line, i) => line.forEach((value, j) => close(value, row.matrix[i][j], 0, `${row.name} P[${i}][${j}]`)));
    assert.equal(markov.validateMatrix(preset.matrix), null, row.name);
  }
  const exercise = [
    [0.5, 0.5, 0],
    [0.25, 0.5, 0.25],
    [0, 0.5, 0.5],
  ];
  assert.equal(markov.PRESETS.some((item) => JSON.stringify(item.matrix) === JSON.stringify(exercise)), false);
});

test("classes, periods and stationary distributions match the null-space reference", () => {
  for (const row of reference.markov) {
    const chain = markov.analyse(row.matrix);
    assert.equal(chain.error, undefined, row.name);
    const closed = chain.classes.filter((item) => item.closed).map((item) => item.states);
    assert.deepEqual(closed, row.closedClasses, row.name);
    assert.equal(chain.unique, row.nullity === 1, row.name);
    assert.equal(chain.distributions.length, row.extremal.length, row.name);
    row.extremal.forEach((vector, index) => closeVector(chain.distributions[index].pi, vector, `${row.name} extremal ${index}`));
    if (row.exactPi) closeVector(chain.distributions[0].pi, row.exactPi, `${row.name} exact`);
  }
});

test("the stepping stones and the weather chain match the known powers", () => {
  const checks = reference.markovChecks;
  const stepping = markov.PRESETS.find((item) => item.id === "stepping").matrix;
  const two = markov.distributionPath(0, stepping, 2);
  two.distributions[2].forEach((value, index) => close(value, checks.steppingP2Row0[index], 1e-12, `P2[${index}]`));
  const ten = markov.distributionPath(0, stepping, 10);
  close(ten.distributions[10][0], checks.steppingP10State0, 1e-12, "P10 stone 1");
  assert.deepEqual(
    checks.steppingRounded3dp,
    [0.101, 0.034, 0.168, 0.21, 0.185, 0.303],
  );
  const weather = markov.PRESETS.find((item) => item.id === "weather").matrix;
  const fromWet = markov.distributionPath(1, weather, 2);
  fromWet.distributions[2].forEach((value, index) => close(value, checks.weatherP2FromWet[index], 1e-12, `weather[${index}]`));
  const chain = markov.analyse(weather);
  close(chain.distributions[0].pi[0], 2 / 3, 1e-12, "weather dry");
  close(chain.distributions[0].pi[1], 1 / 3, 1e-12, "weather wet");
  const start = [1, 0];
  let dist = start;
  for (let t = 0; t < 5; t++) {
    const next = [dist[0] * 0.8 + dist[1] * 0.4, dist[0] * 0.2 + dist[1] * 0.6];
    const gap = markov.tv(dist, chain.distributions[0].pi);
    dist = next;
    close(markov.tv(dist, chain.distributions[0].pi), gap * checks.weatherRate, 1e-12, `rate step ${t}`);
  }
});

test("the two-cycle oscillates while its occupation settles, and the sticky chain is slow", () => {
  const cycle = markov.PRESETS.find((item) => item.id === "cycle");
  const chain = markov.analyse(cycle.matrix);
  assert.equal(chain.classes[0].period, 2);
  assert.equal(chain.unique, true);
  assert.equal(chain.settles, false);
  const path = markov.distributionPath(0, cycle.matrix, 6);
  for (let t = 0; t <= 6; t++) {
    close(path.distributions[t][t % 2], 1, 1e-12, `cycle mass ${t}`);
    close(markov.tv(path.distributions[t], chain.distributions[0].pi), 0.5, 1e-12, `cycle tv ${t}`);
  }
  const simulated = markov.simulate(1, 0, cycle.matrix, 8);
  assert.deepEqual(simulated.path, [0, 1, 0, 1, 0, 1, 0, 1, 0]);
  const fractions = markov.occupation(simulated.path, 2);
  close(fractions.at(-1)[0], 5 / 9, 1e-12, "cycle occupation");

  const sticky = markov.PRESETS.find((item) => item.id === "sticky");
  const stickyChain = markov.analyse(sticky.matrix);
  stickyChain.distributions[0].pi.forEach((value) => close(value, 1 / 3, 1e-12, "sticky pi"));
  assert.equal(stickyChain.classes[0].period, 1);
  assert.equal(stickyChain.settles, true);
  const early = markov.distributionPath(0, sticky.matrix, 20).distributions[20];
  assert.ok(early[0] > 0.5, `sticky still remembers the start: ${early[0]}`);
});

test("a sticky chain at p = 1e-15 still solves (STA-873)", () => {
  const p = 1e-15;
  const chain = markov.analyse([[1 - p, p], [2 * p, 1 - 2 * p]]);
  assert.equal(chain.error, undefined);
  // Flow balance: pi_0 * p = pi_1 * 2p, so pi = (2/3, 1/3).
  closeVector(chain.distributions[0].pi, [2 / 3, 1 / 3], "sticky p=1e-15 pi");
  assert.ok(chain.distributions[0].pi.every((value) => value >= 0));
  assert.equal(chain.unique, true);
});

test("a reducible chain has one stationary vector per closed class, and absorption mixes them", () => {
  const reducible = markov.PRESETS.find((item) => item.id === "reducible");
  const chain = markov.analyse(reducible.matrix);
  assert.equal(chain.unique, false);
  assert.equal(chain.settles, true);
  assert.equal(chain.classes.find((item) => item.states[0] === 0).period, 0);
  const limit = markov.limitingFrom(reducible.matrix, 0, chain);
  closeVector(limit, [0, 1 / 3, 1 / 6, 0.5], "reducible mixture");
  const inside = markov.limitingFrom(reducible.matrix, 3, chain);
  closeVector(inside, chain.distributions[1].pi, "start inside C");

  const absorbing = byName("absorbing");
  const absorbed = markov.analyse(absorbing.matrix);
  const fromStart = markov.limitingFrom(absorbing.matrix, 0, absorbed);
  closeVector(fromStart, [0, 0, 0.5, 0.5], "two-step absorption");
  const evolved = markov.distributionPath(0, absorbing.matrix, 8).distributions[8];
  closeVector(evolved, fromStart, "absorption by step 8");
});

test("simulation follows the rows, and a longer path keeps the shorter one", () => {
  const weather = markov.PRESETS.find((item) => item.id === "weather").matrix;
  const draws = mulberry32(2026);
  let state = 0;
  const expected = [0];
  for (let step = 0; step < 12; step++) {
    const u = draws();
    state = u < weather[state][0] ? 0 : 1;
    expected.push(state);
  }
  const short = markov.simulate(2026, 0, weather, 12);
  const long = markov.simulate(2026, 0, weather, 40);
  assert.deepEqual(short.path, expected);
  assert.deepEqual(long.path.slice(0, 13), short.path);
  const fractions = markov.occupation(short.path, 2);
  fractions.forEach((row) => close(row[0] + row[1], 1, 1e-12, "occupation"));
  const chain = markov.analyse(weather);
  const distributions = markov.distributionPath(0, weather, 30).distributions;
  assert.ok(markov.tv(distributions[30], chain.distributions[0].pi) < markov.tv(distributions[1], chain.distributions[0].pi));
});

test("a matrix that is not stochastic is refused and can be rescaled", () => {
  assert.match(markov.validateMatrix([[1]]), /2 to 6/);
  assert.match(markov.validateMatrix([[1, 0], [0, 0]]), /sums to 0/);
  assert.match(markov.validateMatrix([[1, 0], [-0.2, 1.2]]), /negative/);
  assert.match(markov.validateMatrix([[1, Number.NaN], [0, 1]]), /not a finite/);
  assert.match(markov.distributionPath(0, [[0.2, 0.2], [0.4, 0.6]], 3).error, /sums/);
  const scaled = markov.normaliseRows([
    [1, 1, 0],
    [0, 0, 0],
    [1, 1, 1],
  ]);
  assert.match(scaled.error, /sums to 0/);
  const ok = markov.normaliseRows([
    [2, 2],
    [1, 3],
  ]);
  assert.equal(ok.error, undefined);
  close(ok.matrix[0][0], 0.5, 0, "rescaled");
  close(ok.matrix[1][1], 0.75, 0, "rescaled");
  assert.equal(markov.validateMatrix(ok.matrix), null);
  assert.match(markov.simulate(0, 5, markov.PRESETS[1].matrix, 1).error, /starting state/);
  assert.match(markov.distributionPath(0, markov.PRESETS[1].matrix, -1).error, /steps/);
});

test("row normalisation handles overflowing finite weights and preserves input errors", () => {
  for (const large of [1e308, Number.MAX_VALUE]) {
    const input = [[large, large], [1, 0]];
    const before = structuredClone(input);
    const scaled = markov.normaliseRows(input);
    assert.deepEqual(scaled, { matrix: [[0.5, 0.5], [1, 0]] });
    assert.equal(markov.validateMatrix(scaled.matrix), null);
    assert.deepEqual(input, before, "normalising does not overwrite the input");
  }
  assert.deepEqual(markov.normaliseRows([[2, 2], [1, 3]]).matrix, [[0.5, 0.5], [0.25, 0.75]]);
  assert.deepEqual(markov.normaliseRows([[0, 0], [1, 0]]), { error: "Row 1 sums to 0, so it cannot be rescaled." });
  assert.deepEqual(markov.normaliseRows([[1e308, 1e308], [-1, 2]]), { error: "Row 2 has a negative entry." });
  for (const invalid of [NaN, Infinity, -Infinity]) {
    assert.deepEqual(markov.normaliseRows([[invalid, 1], [1, 0]]), { error: "Row 1 has an entry that is not a finite number." });
  }
});

test("accepted row-sum tolerance cannot compound into gained or lost probability", () => {
  for (const offset of [5e-10, -5e-10]) {
    const matrix = [[1 + offset, 0], [0, 1]];
    const before = structuredClone(matrix);
    assert.equal(markov.validateMatrix(matrix), null);
    for (const row of markov.distributionPath(0, matrix, 5000).distributions) {
      assert.deepEqual(row, [1, 0], "unit mass and exact zero at every step");
    }
    assert.deepEqual(markov.simulate(2026, 0, matrix, 5000).path, Array(5001).fill(0));
    assert.deepEqual(matrix, before, "calculations preserve the editable input");
  }
  for (const offset of [2e-9, -2e-9]) {
    const matrix = [[1 + offset, 0], [0, 1]];
    const error = markov.validateMatrix(matrix);
    assert.match(error, /sums to .*not 1/);
    assert.deepEqual(markov.analyse(matrix), { error });
    assert.deepEqual(markov.distributionPath(0, matrix, 5000), { error });
    assert.deepEqual(markov.simulate(2026, 0, matrix, 5000), { error });
  }
});

test("analysis, absorption, exact paths and sampling use the same accepted probabilities", () => {
  const matrix = [
    [0.5 + 5e-10, 0.25, 0.25, 0],
    [0.25, 0.25 - 5e-10, 0, 0.5],
    [0, 0, 1, 0],
    [0, 0, 0, 1],
  ];
  const scaled = markov.normaliseRows(matrix).matrix;
  const chain = markov.analyse(matrix);
  const normalChain = markov.analyse(scaled);
  assert.deepEqual(chain, normalChain);
  const target = markov.limitingFrom(matrix, 0, chain);
  const normalTarget = markov.limitingFrom(scaled, 0, normalChain);
  target.forEach((value, state) => close(value, normalTarget[state], 1e-14, `absorption ${state}`));
  const exact = markov.distributionPath(0, matrix, 5000);
  for (const row of exact.distributions) close(row.reduce((sum, value) => sum + value, 0), 1, 1e-12, "total mass");
  closeVector(exact.distributions.at(-1), target, "limit of exact path");

  const weather = [[0.8 + 5e-10, 0.2], [0.4, 0.6 - 5e-10]];
  const normalWeather = markov.normaliseRows(weather).matrix;
  assert.deepEqual(markov.analyse(weather), markov.analyse(normalWeather));

  // Put a seeded draw between the raw and normalised first-cell thresholds.
  // Ordinary seeds almost never expose this difference at a 1e-9 tolerance.
  const draw = mulberry32(2026)();
  const delta = 5e-10;
  const sampling = [[draw * (1 - delta / 2), (1 - draw) * (1 - delta / 2) - delta / 2], [0, 1]];
  assert.ok(sampling[0][0] < draw);
  assert.equal(markov.validateMatrix(sampling), null);
  const probability = markov.distributionPath(0, sampling, 1).distributions[1][0];
  assert.ok(probability > draw);
  assert.deepEqual(markov.simulate(2026, 0, sampling, 1).path, [0, 0]);
});

test("Normalise button keeps overflowing weights usable and leaves invalid rows editable", (t) => {
  const { root, cleanup } = installLabDom(t);
  cleanup(mount(root));
  const button = (text) => root.querySelectorAll("button").find((node) => node.textContent === text);
  button("Two-cycle").click();
  const inputs = () => root.querySelector(".matrix-grid").querySelectorAll("input");
  function edit(values) {
    inputs().forEach((input, i) => {
      input.value = String(values[i]);
      input.dispatchEvent({ type: "input" });
    });
  }
  const values = () => inputs().map((input) => input.value);
  const note = root.querySelector(".control-note");
  edit([1e308, 1e308, 1, 0]);
  assert.match(note.textContent, /sums/);
  button("Normalise rows").click();
  assert.deepEqual(values(), ["0.5", "0.5", "1", "0"]);
  assert.equal(note.textContent, "");
  assert.doesNotMatch(root.querySelector("svg").textContent, /Not drawn/);
  for (const [row, error] of [
    [[0, 0, 1, 0], "Row 1 sums to 0, so it cannot be rescaled."],
    [[-1, 2, 1, 0], "Row 1 has a negative entry."],
  ]) {
    edit(row);
    button("Normalise rows").click();
    assert.deepEqual(values(), row.map(String));
    assert.equal(note.textContent, error);
  }
  edit([1 + 5e-10, 0, 0, 1]);
  assert.equal(note.textContent, "");
  assert.equal(values()[0], String(1 + 5e-10), "accepted input is not silently rewritten");
  edit([1 + 2e-9, 0, 0, 1]);
  assert.match(note.textContent, /sums to .*not 1/);
  assert.match(root.querySelector("svg").textContent, /Not drawn/);
});

test("the convergence note depends on the closed classes the start can reach", () => {
  // State 1 is absorbing; states 2 and 3 form a two-cycle that state 1 cannot reach.
  const matrix = [
    [1, 0, 0],
    [0, 0, 1],
    [0, 1, 0],
  ];
  const chain = markov.analyse(matrix);
  assert.equal(chain.settles, false, "the matrix as a whole has a periodic closed class");

  // From state 1 the distribution never moves, so total variation is exactly 0.
  const fromOne = markov.convergenceNote(matrix, 0, chain);
  assert.deepEqual(markov.closedClassesFrom(matrix, 0, chain).map((item) => item.states), [[0]]);
  assert.equal(fromOne.several, false);
  assert.doesNotMatch(fromOne.text, /period|alternat|cycle|fail to settle|does not settle/);
  const targetOne = markov.limitingFrom(matrix, 0, chain);
  const pathOne = markov.distributionPath(0, matrix, 7);
  for (let t = 0; t <= 7; t++) assert.equal(markov.tv(pathOne.distributions[t], targetOne), 0, `start 1, step ${t}`);

  // From state 2 the distribution alternates between 2 and 3, total variation 0.5.
  const fromTwo = markov.convergenceNote(matrix, 1, chain);
  assert.deepEqual(markov.closedClassesFrom(matrix, 1, chain).map((item) => item.states), [[1, 2]]);
  assert.match(fromTwo.text, /period 2/);
  assert.match(fromTwo.text, /does not settle/);
  const targetTwo = markov.limitingFrom(matrix, 1, chain);
  const pathTwo = markov.distributionPath(1, matrix, 7);
  for (let t = 0; t <= 7; t++) close(markov.tv(pathTwo.distributions[t], targetTwo), 0.5, 1e-12, `start 2, step ${t}`);
});

test("a periodic class reachable from a transient start can, but need not, stop convergence", () => {
  // From state 1, half the mass enters each state of a two-cycle at step 1.
  const split = [
    [0, 0.5, 0.5],
    [0, 0, 1],
    [0, 1, 0],
  ];
  const chain = markov.analyse(split);
  const note = markov.convergenceNote(split, 0, chain);
  assert.match(note.text, /can fail to settle/);
  assert.doesNotMatch(note.text, /does not settle/);
  const target = markov.limitingFrom(split, 0, chain);
  const path = markov.distributionPath(0, split, 6);
  for (let t = 1; t <= 6; t++) close(markov.tv(path.distributions[t], target), 0, 1e-12, `split entry settles at step ${t}`);

  // From state 1, all the mass enters state 2 at step 1, so it alternates.
  const single = [
    [0, 1, 0],
    [0, 0, 1],
    [0, 1, 0],
  ];
  const singleChain = markov.analyse(single);
  assert.match(markov.convergenceNote(single, 0, singleChain).text, /can fail to settle/);
  const singleTarget = markov.limitingFrom(single, 0, singleChain);
  const singlePath = markov.distributionPath(0, single, 6);
  for (let t = 1; t <= 6; t++) close(markov.tv(singlePath.distributions[t], singleTarget), 0.5, 1e-12, `single entry step ${t}`);
});

test("every preset gets the note that fits its default start", () => {
  const expectations = {
    stepping: { several: false, text: /^Solid lines are the exact distribution\. Dashed lines are the long-run probability/ },
    weather: { several: false, text: /^Solid lines are the exact distribution\. Dashed lines are the long-run probability/ },
    cycle: { several: false, text: /period 2, so the distribution cycles and does not settle/ },
    sticky: { several: false, text: /^Solid lines are the exact distribution\. Dashed lines are the long-run probability/ },
    reducible: { several: true, text: /expected long-run occupation from this start, averaged over paths/ },
  };
  for (const preset of markov.PRESETS) {
    const chain = markov.analyse(preset.matrix);
    const note = markov.convergenceNote(preset.matrix, preset.start, chain);
    const expected = expectations[preset.id];
    assert.ok(expected, `no expectation for preset ${preset.id}`);
    assert.equal(note.several, expected.several, `${preset.id} several`);
    assert.match(note.text, expected.text, `${preset.id} note`);
  }
  // Inside one of the two closed classes there is only one class to reach.
  const reducible = markov.PRESETS.find((item) => item.id === "reducible");
  const chain = markov.analyse(reducible.matrix);
  assert.equal(markov.convergenceNote(reducible.matrix, 3, chain).several, false);
});

test("Steps slider has a synced numeric twin, Shift-arrow acceleration, and range validation", (t) => {
  const { root, cleanup } = installLabDom(t);
  cleanup(mount(root));

  assert.equal(root.querySelector("output"), null);
  const hint = root.querySelector(".control-hint");
  assert.ok(hint?.id);
  assert.match(hint.textContent, /Arrow keys move a focused slider\. Shift changes Steps by 10\./);

  const stepsSlider = root.querySelector('input[aria-label="Steps"]');
  const stepsNumber = root.querySelector('input[aria-label="Steps as a number"]');
  assert.ok(stepsSlider && stepsNumber);
  assert.equal(stepsSlider.type, "range");
  assert.equal(stepsNumber.type, "number");
  assert.equal(stepsSlider.min, "0");
  assert.equal(stepsSlider.max, "400");
  assert.equal(stepsNumber.min, "0");
  assert.equal(stepsNumber.max, "400");
  assert.equal(stepsSlider.value, "60");
  assert.equal(stepsNumber.value, "60");
  assert.equal(stepsSlider.getAttribute("aria-describedby"), hint.id);

  assert.equal(pressKey(stepsSlider, "ArrowRight").defaultPrevented, false);
  assert.equal(pressKey(stepsSlider, "ArrowRight", { shiftKey: true }).defaultPrevented, true);
  assert.equal(stepsSlider.value, "70");
  assert.equal(stepsNumber.value, "70");

  stepsNumber.value = "0";
  stepsNumber.dispatchEvent({ type: "input" });
  assert.equal(stepsSlider.value, "0");
  assert.match(root.querySelector(".graph-note").textContent, /No steps yet/);

  for (const invalid of ["", "-1", "2.5", "401"]) {
    stepsNumber.value = invalid;
    stepsNumber.dispatchEvent({ type: "input" });
    assert.equal(stepsSlider.value, "0");
    assert.match(root.querySelector(".control-note").textContent, /whole number from 0 to 400/);
    assert.match(root.querySelector("svg").textContent, /Not drawn/);
  }

  // Shift-arrow on the slider recovers from an invalid numeric edit and clamps at 400.
  pressKey(stepsSlider, "ArrowRight", { shiftKey: true });
  assert.equal(stepsSlider.value, "10");
  assert.equal(stepsNumber.value, "10");
  assert.equal(root.querySelector(".control-note").textContent, "");

  stepsNumber.value = "395";
  stepsNumber.dispatchEvent({ type: "input" });
  pressKey(stepsSlider, "ArrowRight", { shiftKey: true });
  assert.equal(stepsSlider.value, "400");
  assert.equal(stepsNumber.value, "400");

  const reset = root.querySelectorAll("button").find((btn) => btn.textContent === "Reset");
  reset.click();
  assert.equal(stepsSlider.value, "60");
  assert.equal(stepsNumber.value, "60");
});
