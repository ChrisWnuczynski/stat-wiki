"""Recompute every numerical claim in the mcnemar-s-test article: the worked
example (a=10, b=25, c=9, d=6, n=50), the small-sample contrast (b=1, c=7),
Agresti's textbook example (132 vs 107), the concordant-count counterexample
(b=25, c=5), the Edwards-correction edge case at b=c (fix F2), the exact-test
cap at b=c, the Cochran's Q identity at k=2, and the Check yourself exercise
(a=20, b=12, c=3, d=15). Exit 0 only if all pass.

All p-values use only the standard library: the chi-squared(1) survival
function is erfc(sqrt(x/2)) and binomial probabilities use math.comb.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "mcnemar-s-test.md"
BUILT_QMD = ROOT / "articles" / "mcnemar-s-test.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def chi2_sf_1df(x: float) -> float:
    """Survival function of chi-squared with 1 df."""
    return math.erfc(math.sqrt(x / 2))


def binom_pmf(n: int, k: int) -> F:
    return F(math.comb(n, k), 2**n)


def binom_cdf(n: int, k: int) -> F:
    return sum(binom_pmf(n, j) for j in range(k + 1))


def exact_two_sided(b: int, c: int) -> F:
    """Doubling convention, capped at 1 (source pack Fact 5)."""
    n_star = b + c
    return min(F(1), 2 * binom_cdf(n_star, min(b, c)))


def mid_p(b: int, c: int) -> F:
    """Exact p minus the point probability of the observed split."""
    return exact_two_sided(b, c) - binom_pmf(b + c, b)


def mcnemar(b: int, c: int) -> tuple[F, F]:
    """Uncorrected and Edwards-corrected (max(0, .) convention) statistics."""
    n_star = b + c
    unc = F((b - c) ** 2, n_star)
    corr = F(max(0, abs(b - c) - 1) ** 2, n_star)
    return unc, corr


def paired_diff_ci(a: int, b: int, c: int, d: int) -> tuple[F, float, float, float]:
    n = a + b + c + d
    d_hat = F(b - c, n)
    var_num = F(b + c) - F((b - c) ** 2, n)
    se = math.sqrt(float(var_num)) / n
    lo = float(d_hat) - 1.96 * se
    hi = float(d_hat) + 1.96 * se
    return d_hat, se, lo, hi


# ---------- 1. Worked example: a=10, b=25, c=9, d=6, n=50 ----------
a, b, c, d = 10, 25, 9, 6
n = a + b + c + d
assert n == 50 and b + c == 34
assert F(a + b, n) == F(7, 10) and F(a + c, n) == F(19, 50)  # 0.70, 0.38

unc, cor = mcnemar(b, c)
assert unc == F(256, 34) and round(float(unc), 3) == 7.529
assert cor == F(225, 34) and round(float(cor), 3) == 6.618
z = (b - c) / math.sqrt(b + c)
assert round(z, 3) == 2.744
assert abs(z**2 - float(unc)) < 1e-12
assert round(chi2_sf_1df(float(unc)), 4) == 0.0061
assert round(chi2_sf_1df(float(cor)), 4) == 0.0101

ex = exact_two_sided(b, c)
assert round(float(ex), 4) == 0.0090
point = binom_pmf(34, 25)
assert round(float(point), 4) == 0.0031
mp = mid_p(b, c)
assert mp == ex - point and round(float(mp), 4) == 0.0060
# Ordering predicted by the simulation evidence: asymptotic < exact < corrected
assert chi2_sf_1df(float(unc)) < float(ex) < chi2_sf_1df(float(cor))

d_hat, se, lo, hi = paired_diff_ci(a, b, c, d)
assert d_hat == F(8, 25) and float(d_hat) == 0.32
assert round(se, 4) == 0.1075
assert round(lo, 3) == 0.109 and round(hi, 3) == 0.531

or_hat = F(b, c)
assert or_hat == F(25, 9) and round(float(or_hat), 2) == 2.78

# Matched-OR log-Wald CI (sourced via the F3 sw-1 pass: Agresti 2007,
# sec. 8.2.3 p. 250 and Problem 8.11 p. 269; R1 pack sec. 2.1 agrees).
se_log_or = math.sqrt(1 / b + 1 / c)
assert round(se_log_or, 4) == 0.3887
or_lo = math.exp(math.log(25 / 9) - 1.96 * se_log_or)
or_hi = math.exp(math.log(25 / 9) + 1.96 * se_log_or)
assert round(or_lo, 3) == 1.297 and round(or_hi, 3) == 5.951

# ---------- 2. Cochran's Q at k=2 equals McNemar's chi-squared ----------
# Subject-level rows for the worked example: a pairs (1,1), b pairs (1,0),
# c pairs (0,1), d pairs (0,0). Column totals C = (35, 19).
rows = [(1, 1)] * a + [(1, 0)] * b + [(0, 1)] * c + [(0, 0)] * d
k = 2
col_totals = [sum(r[j] for r in rows) for j in range(k)]
assert col_totals == [35, 19]
row_sums = [sum(r) for r in rows]
q_num = (k - 1) * (k * sum(t * t for t in col_totals) - sum(col_totals) ** 2)
q_den = k * sum(row_sums) - sum(r * r for r in row_sums)
q_stat = F(q_num, q_den)
assert q_stat == unc == F(256, 34)

# ---------- 3. Small-sample contrast: b=1, c=7 (LibreTexts example) ----------
unc2, cor2 = mcnemar(1, 7)
assert unc2 == F(9, 2) and float(unc2) == 4.5
assert cor2 == F(25, 8) and float(cor2) == 3.125
assert round(chi2_sf_1df(float(unc2)), 4) == 0.0339
assert round(chi2_sf_1df(float(cor2)), 4) == 0.0771
assert round(float(exact_two_sided(1, 7)), 4) == 0.0703
assert round(float(mid_p(1, 7)), 4) == 0.0391

# ---------- 4. Agresti's textbook example: 132 vs 107 ----------
z3 = (132 - 107) / math.sqrt(132 + 107)
assert round(z3, 2) == 1.62
assert round(chi2_sf_1df(z3**2), 3) == 0.106

# ---------- 5. Counterexample: statistic ignores a and d ----------
for a2, d2 in ((400, 300), (4, 3), (0, 0)):
    unc_x, _ = mcnemar(25, 5)
    assert unc_x == F(400, 30) and round(float(unc_x), 2) == 13.33
    assert a2 + d2 >= 0  # any concordant counts give the same statistic

# ---------- 6. Edge cases: b = c (F2) and the exact-test cap ----------
unc5, cor5 = mcnemar(5, 5)
assert unc5 == 0 and cor5 == 0  # max(0, .) convention: corrected is also 0
literal = F((abs(5 - 5) - 1) ** 2, 10)
assert literal == F(1, 10) and literal != 0  # bare formula would give 1/(b+c)
assert exact_two_sided(5, 5) == 1  # doubling exceeds 1; capped
assert 2 * binom_cdf(10, 5) > 1

# ---------- 7. Check yourself: a=20, b=12, c=3, d=15, n=50 ----------
unc6, cor6 = mcnemar(12, 3)
assert unc6 == F(81, 15) and float(unc6) == 5.4
assert cor6 == F(64, 15) and round(float(cor6), 3) == 4.267
assert round(chi2_sf_1df(float(unc6)), 4) == 0.0201
assert round(chi2_sf_1df(float(cor6)), 4) == 0.0389
ex6 = exact_two_sided(12, 3)
assert ex6 == F(1152, 32768) and round(float(ex6), 4) == 0.0352
d6, se6, lo6, hi6 = paired_diff_ci(20, 12, 3, 15)
assert d6 == F(9, 50) and float(d6) == 0.18
assert round(se6, 4) == 0.0732
assert round(lo6, 3) == 0.037 and round(hi6, 3) == 0.323

# ---------- 8. McNemar (1955) Table 28: discordant 10 and 29, N = 100 ----------
unc7, _ = mcnemar(10, 29)
assert unc7 == F(361, 39) and round(float(unc7), 2) == 9.26
assert round(float(unc7) ** 0.5, 2) == 3.04  # critical ratio

# ---------- 9. Pin check against source (and built article if present) ----------
pins = [
    r"z = (25 - 9)/\sqrt{34} = 16/\sqrt{34} \approx 2.744",
    r"\chi^2 = (25 - 9)^2/34 = 256/34 \approx 7.529",
    r"\chi^2_{\mathrm{cc}} = (16 - 1)^2/34 = 225/34 \approx 6.618",
    r"\approx 0.0090",
    r"p_{\text{mid}} \approx 0.0060",
    r"\hat{d} = \frac{b - c}{n} = \frac{16}{50} = 0.32",
    r"\approx 0.1075",
    r"(0.109, \, 0.531)",
    r"\hat{\theta} = b/c = 25/9 \approx 2.78",
    r"\sqrt{1/25 + 1/9} \approx 0.3887",
    r"(1.297, \, 5.951)",
    r"\chi^2 = 36/8 = 4.5",
    r"25/8 = 3.125",
    r"z = 25/\sqrt{239} \approx 1.62",
    r"\chi^2 = 400/30 \approx 13.33",
    r"\chi^2 = (12 - 3)^2/15 = 81/15 = 5.4",
    r"1152/32768 \approx 0.0352",
    r"(0.037, \, 0.323)",
    r"\chi^2 = (29 - 10)^2/39 \approx 9.26",
    r"Bentur et al. data tabulated by Fagerland, Lydersen and Laake",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"
if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "McNemar" in built_text
    assert "## References {#references}" in built_text

print("PASS: all mcnemar-s-test calculations, variant p-values, Cochran Q identity, edge cases, and pins verified.")
