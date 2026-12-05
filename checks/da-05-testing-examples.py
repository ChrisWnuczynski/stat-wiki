"""Recompute every printed number in da-05 (testing examples) and its worked answers, in R.

The chapter sources/stat1301/chapters/da-05-testing-examples.qmd runs the
standard tests in R and prints their output; the worked answers live in
da-solutions.qmd (blocks #sol-da-caffeine-cola .. #sol-da-home-ground).
This checker recomputes each value with the same R calls the chapter makes,
checks the recomputation against the value the page prints at the page's
rounding, and checks the printed token is present in the source. The
#ex-da-two-proportions exercise states its p-value and interval as given
data (no sample counts are printed), so there is nothing to recompute there.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
chapter = (ROOT / "sources" / "stat1301" / "chapters" / "da-05-testing-examples.qmd").read_text(encoding="utf-8")
solutions_all = (ROOT / "sources" / "stat1301" / "chapters" / "da-solutions.qmd").read_text(encoding="utf-8")
solutions = solutions_all.split("[]{#sol-da-caffeine-cola}", 1)[1].split("[]{#sol-da-sickle-anova}", 1)[0]

import math
import os
import shutil
import subprocess

import numpy as np

configured_r_home = os.environ.get("STATWIKI_R_HOME")
configured_r = Path(configured_r_home) / "bin" / "exec" / "Rscript" if configured_r_home else None
R = str(configured_r) if configured_r is not None and os.access(configured_r, os.X_OK) else shutil.which("Rscript")
if R is None:
    raise RuntimeError("R is required: configure STATWIKI_R_HOME or install R on PATH")

code = r"""
options(digits=17)
caf   <- c(17, 22, 21, 16, 6, -2, 27, 15, 16, 20)
decaf <- c(4, 10, 7, -9, 5, 4, 5, 7, 6, 12)
lab1 <- c(22, 18, 28, 26, 13, 8, 21, 26, 27, 29, 25, 24, 22, 28, 15)
lab2 <- c(25, 21, 31, 27, 11, 10, 25, 26, 29, 28, 26, 23, 22, 25, 17)
welch <- t.test(caf, decaf, alternative = "greater")
welch2 <- t.test(caf, decaf)
d <- lab1 - lab2
paired <- t.test(lab1, lab2, paired = TRUE)
unpaired <- t.test(lab1, lab2)
viewers <- prop.test(c(40, 50), c(70, 100), alternative = "greater", correct = FALSE)
home <- prop.test(c(20, 55), c(25, 75), correct = FALSE)
cola_t <- (19.57 - 19) / (1.40 / sqrt(40))
brexit_se <- sqrt(0.519 * 0.481 / 500)
brexit_z <- (0.46 - 0.519) / brexit_se
cat("RESULT",
  power.t.test(n = 5,  delta = 1, sd = 2, sig.level = 0.05, type = "one.sample", alternative = "one.sided")$power,
  power.t.test(n = 50, delta = 1, sd = 2, sig.level = 0.05, type = "one.sample", alternative = "one.sided")$power,
  power.t.test(n = 26, delta = 1, sd = 2, sig.level = 0.05, type = "one.sample", alternative = "one.sided")$power,
  power.t.test(n = 27, delta = 1, sd = 2, sig.level = 0.05, type = "one.sample", alternative = "one.sided")$power,
  binom.test(x = 8, n = 10, p = 0.5, alternative = "greater")$p.value,
  (0.8 - 0.5) / sqrt(0.5 * 0.5 / 10),
  prop.test(x = 8, n = 10, p = 0.5, alternative = "greater", correct = FALSE)$p.value,
  welch$statistic, welch$parameter, welch$p.value,
  t.test(caf, decaf, alternative = "greater", var.equal = TRUE)$p.value,
  mean(caf) - mean(decaf), welch2$conf.int[1], welch2$conf.int[2],
  paired$statistic, paired$parameter, paired$p.value, mean(d), sd(d),
  unpaired$statistic, unpaired$p.value,
  viewers$statistic, viewers$p.value,
  cola_t, pt(cola_t, df = 39, lower.tail = FALSE),
  brexit_z, 2 * pnorm(-abs(brexit_z)),
  0.46 - 1.96 * sqrt(0.46 * 0.54 / 500), 0.46 + 1.96 * sqrt(0.46 * 0.54 / 500),
  pnorm(-1), qnorm(0.99), (6.1 - 6) / (0.1 / sqrt(100)),
  pbinom(16, size = 20, prob = 0.5, lower.tail = FALSE),
  home$p.value, (20/25 - 55/75) / sqrt(0.75 * 0.25 * (1/25 + 1/75)),
  "\n")
"""
out = subprocess.run([R, "--vanilla", "--slave", "-e", code], capture_output=True, text=True, check=True)
line = next(x for x in out.stdout.splitlines() if x.startswith("RESULT"))
v = np.array(list(map(float, line.split()[1:])))
assert len(v) == 35, len(v)
(pow5, pow50, pow26, pow27, sweet_exact, sweet_z, sweet_norm_p,
 welch_t, welch_df, welch_p, pooled_p, mean_diff, ci_lo, ci_hi,
 paired_t, paired_df, paired_p, d_mean, d_sd, unpaired_t, unpaired_p,
 viewers_x2, viewers_p, cola_t, cola_p, brexit_z, brexit_p,
 brexit_lo, brexit_hi, phi_m1, z99, steel_t, shuffle_p, home_p, home_z) = v

checks = 0


def near(a, b, tol=1e-9):
    global checks
    assert math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol), (a, b)
    checks += 1


def fmt(value, decimals, token, text):
    """The value, rounded the way the page prints it, equals the printed token, and the token is in the source."""
    global checks
    assert f"{value:.{decimals}f}" == token, (value, token)
    assert token in text, ("printed token missing", token)
    checks += 1


def present(token, text):
    global checks
    assert token in text, ("printed token missing", token)
    checks += 1


# Power by simulation: analytic power at n = 5 and n = 50, and the 0.8 crossing.
fmt(pow5, 3, "0.239", chapter)
assert round(pow5, 2) == 0.24 and "about 0.24" in chapter
checks += 1
fmt(pow50, 3, "0.967", chapter)
assert pow26 < 0.8 <= pow27, (pow26, pow27)  # caption: passes 0.8 at about n = 27
checks += 1

# A new sweetener: exact binomial test and the normal approximation.
fmt(sweet_exact, 4, "0.0547", chapter)
fmt(sweet_exact, 5, "0.05469", chapter)
fmt(sweet_z, 3, "1.897", chapter)
fmt(sweet_norm_p, 4, "0.0289", chapter)
fmt(sweet_norm_p, 5, "0.02889", chapter)

# Alice's caffeine test: Welch and pooled two-sample t tests.
fmt(welch_t, 4, "3.3752", chapter)
fmt(welch_df, 2, "15.74", chapter)
fmt(welch_df, 1, "15.7", chapter)
fmt(welch_p, 6, "0.001966", chapter)
fmt(welch_p, 3, "0.002", chapter)
fmt(pooled_p, 6, "0.001686", chapter)
fmt(pooled_p, 4, "0.0017", chapter)
fmt(mean_diff, 1, "10.7", chapter)
fmt(ci_lo, 1, "4.0", chapter)
fmt(ci_hi, 1, "17.4", chapter)

# Two labs on the same patients: paired test, and the unpaired comparison.
fmt(paired_t, 4, "-1.7618", chapter)
near(paired_df, 14)
fmt(paired_p, 4, "0.0999", chapter)
fmt(d_mean, 2, "-0.93", chapter)
fmt(d_sd, 2, "2.05", chapter)
fmt(d_mean / (d_sd / math.sqrt(15)), 2, "-1.76", chapter)
fmt(paired_p, 2, "0.10", chapter)
fmt(unpaired_t, 2, "-0.42", chapter)
fmt(unpaired_p, 2, "0.68", chapter)

# Two proportions worked example: uncorrected pooled z test via prop.test.
fmt(viewers_x2, 4, "0.8433", chapter)
fmt(viewers_p, 4, "0.1792", chapter)
fmt(math.sqrt(viewers_x2), 3, "0.918", chapter)

# Exercise: caffeine in a cola (solution in da-solutions.qmd).
fmt(cola_t, 2, "2.57", chapter)
fmt(cola_t, 2, "2.57", solutions)
fmt(cola_p, 3, "0.007", solutions)

# Exercise: a later poll on leaving. The exercise states the two-sided tail
# beyond 2.64 as "about 0.0082", the z-table value (table tail 0.0041,
# doubled); the exact tail is 0.00828, within the stated "about".
fmt(brexit_z, 2, "-2.64", chapter)
fmt(brexit_z, 2, "-2.64", solutions)
assert abs(brexit_p - 0.0082) < 2e-4, brexit_p
checks += 1
present("0.0082", solutions)
fmt(brexit_lo, 2, "0.42", solutions)
fmt(brexit_hi, 2, "0.50", solutions)

# Exercise: steel rod diameters.
fmt(phi_m1, 4, "0.1587", solutions)
fmt(6 + 2.326 * 0.1, 2, "6.23", solutions)
fmt(z99, 3, "2.326", chapter)
fmt(steel_t, 0, "10", solutions)

# Exercise: a shuffling machine. Exact one-sided binomial tail
# (1351 / 2^20 = 0.001288414); the page previously printed 0.00174.
near(shuffle_p, 1351 / 2**20, tol=1e-12)
fmt(shuffle_p, 5, "0.00129", chapter)
fmt(shuffle_p, 5, "0.00129", solutions)

# Exercise: home-ground wins. The alternative is two-sided ("they differ"),
# so the printed p-value is the two-sided one; the page previously printed
# the one-sided upper tail 0.2526 (z = 2/3, one-sided 0.252493).
near(home_z, 2 / 3, tol=1e-12)
fmt(home_p, 3, "0.505", chapter)
fmt(home_p, 3, "0.505", solutions)

# The two corrected values must not survive anywhere in either file.
assert "0.00174" not in chapter and "0.00174" not in solutions_all
assert "0.2526" not in chapter and "0.2526" not in solutions_all
checks += 2

print("da-05-testing-examples:", checks, "numerical and rendered-value checks passed")
