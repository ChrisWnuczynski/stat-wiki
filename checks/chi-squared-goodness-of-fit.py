"""Recompute every numerical claim in research/content/chi-squared-goodness-of-fit.md
from exact rational arithmetic (fractions.Fraction) and verify literal string pins
and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "chi-squared-goodness-of-fit.md"
BUILT_QMD = ROOT / "articles" / "chi-squared-goodness-of-fit.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def pearson_x2(obs: list[int | F], exp: list[int | F]) -> F:
    assert len(obs) == len(exp)
    assert sum(F(o) for o in obs) == sum(F(e) for e in exp)
    return sum(((F(o) - F(e)) ** 2) / F(e) for o, e in zip(obs, exp))


def exact_x2_moments(n: int, probs: list[F]) -> tuple[F, F]:
    """Exact finite-sample mean and variance of Pearson's X^2 under Multinomial(n; probs)."""
    k = len(probs)
    assert sum(probs) == 1
    mean = F(k - 1)
    inv_sum = sum(F(1) / p for p in probs)
    var = F(2 * (k - 1)) + (inv_sum - F(k * k + 2 * k - 2)) / F(n)
    return mean, var


# ---------- 1. Motivating example: Mendelian 9:3:3:1 (n=160, k=4) ----------
p_mendel = [F(9, 16), F(3, 16), F(3, 16), F(1, 16)]
e_mendel = [160 * p for p in p_mendel]
assert e_mendel == [90, 30, 30, 10]
o_mendel = [102, 24, 21, 13]
assert sum(o_mendel) == 160
contribs = [((F(o) - e) ** 2) / e for o, e in zip(o_mendel, e_mendel)]
assert contribs == [F(8, 5), F(6, 5), F(27, 10), F(9, 10)]
x2_mendel = pearson_x2(o_mendel, e_mendel)
assert x2_mendel == F(32, 5) and float(x2_mendel) == 6.40

# ---------- 2. Small-cell exact vs. asymptotic example (n=10, k=3) ----------
p_small = [F(4, 5), F(1, 10), F(1, 10)]
e_small = [10 * p for p in p_small]
assert e_small == [8, 1, 1]
o_small = [6, 4, 0]
x2_small = pearson_x2(o_small, e_small)
assert x2_small == F(21, 2) and float(x2_small) == 10.5
p_asymp_small = math.exp(-float(x2_small) / 2.0)
assert round(p_asymp_small, 5) == 0.00525
mean_s, var_s = exact_x2_moments(10, p_small)
assert mean_s == 2 and var_s == F(193, 40) and float(var_s) == 4.825

# Verify exact_x2_moments by exhaustive enumeration over all (10+3-1 choose 2)=66 outcomes!
tot_prob = F(0)
ex1 = F(0)
ex2 = F(0)
for o1 in range(11):
    for o2 in range(11 - o1):
        o3 = 10 - o1 - o2
        coeff = math.factorial(10) // (math.factorial(o1) * math.factorial(o2) * math.factorial(o3))
        pr = F(coeff) * (p_small[0] ** o1) * (p_small[1] ** o2) * (p_small[2] ** o3)
        val = pearson_x2([o1, o2, o3], e_small)
        tot_prob += pr
        ex1 += pr * val
        ex2 += pr * val * val
assert tot_prob == 1
assert ex1 == mean_s
assert ex2 - ex1 * ex1 == var_s

# ---------- 3. Worked example: Hardy-Weinberg (n=100, k=3, s=1) ----------
o_hw = [45, 30, 25]
theta_hat = F(2 * o_hw[0] + o_hw[1], 2 * sum(o_hw))
assert theta_hat == F(3, 5)
p_hw = [theta_hat ** 2, 2 * theta_hat * (1 - theta_hat), (1 - theta_hat) ** 2]
e_hw = [100 * p for p in p_hw]
assert e_hw == [36, 48, 16]
x2_hw = pearson_x2(o_hw, e_hw)
assert x2_hw == F(225, 16) and float(x2_hw) == 14.0625

# ---------- 4. Your turn: Hardy-Weinberg (n=100, k=3, s=1) ----------
o_yt = [20, 40, 40]
theta_yt = F(2 * o_yt[0] + o_yt[1], 2 * sum(o_yt))
assert theta_yt == F(2, 5)
p_yt = [theta_yt ** 2, 2 * theta_yt * (1 - theta_yt), (1 - theta_yt) ** 2]
e_yt = [100 * p for p in p_yt]
assert e_yt == [16, 48, 36]
x2_yt = pearson_x2(o_yt, e_yt)
assert x2_yt == F(25, 9) and round(float(x2_yt), 4) == 2.7778

# ---------- 5. Misconceptions ----------
# Percentage scaling: n=160 -> 100 scales X^2 by 5/8
o_pct = [F(o * 100, 160) for o in o_mendel]
e_pct = [F(e * 100, 160) for e in e_mendel]
x2_pct = pearson_x2(o_pct, e_pct)
assert x2_pct == F(4) and x2_pct == F(5, 8) * x2_mendel

# Single rare cell E_j = 0.1, O_j = 1 -> contribution 8.1
assert ((F(1) - F(1, 10)) ** 2) / F(1, 10) == F(81, 10)

# ---------- 6. Check yourself Q1 & Q2 ----------
o_die = [14, 22, 18, 26, 20, 20]
e_die = [20] * 6
assert pearson_x2(o_die, e_die) == F(4)

mean_q2, var_q2 = exact_x2_moments(20, [F(1, 2), F(1, 4), F(1, 4)])
assert mean_q2 == 2 and var_q2 == F(77, 20) and float(var_q2) == 3.85

# ---------- 7. Literal pins & editorial hygiene ----------
pins = [
    "$X^2 = 32/5 = 6.40$",
    "e^{-5.25} \\approx 0.00525",
    "4.825 > 4",
    "$X^2 = 225/16 = 14.0625$",
    r"\frac{25}{9} \approx 2.7778",
    "X^2_{\\%} = 4.00",
    "8.1",
    r"\frac{80}{20} = 4",
    r"\frac{77}{20} = 3.85",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"

for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Chi-squared goodness of fit" in built_text
    assert "## References {#references}" in built_text

print("PASS: all chi-squared-goodness-of-fit rational calculations, exhaustive multinomial moments, and hygiene pins verified.")
