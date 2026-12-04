"""Recompute every numerical claim in the leverage article (motivating
example, hat-matrix properties, worked example scenarios A and B, the
Anscombe leverages printed by Leemis, and the Check yourself answers) from
exact fractions, and verify literal strings and hygiene rules in the source
and built article. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "leverage.md"
BUILT_QMD = ROOT / "articles" / "leverage.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def design(xs):
    return [[F(1), F(x)] for x in xs]


def hat_matrix(xs):
    """Exact hat matrix for SLR with intercept, via the 2x2 inverse."""
    X = design(xs)
    n = len(xs)
    a = sum(r[0] * r[0] for r in X)
    b = sum(r[0] * r[1] for r in X)
    c = sum(r[1] * r[1] for r in X)
    det = a * c - b * b
    inv = [[c / det, -b / det], [-b / det, a / det]]
    H = [[sum(X[i][k] * inv[k][l] * X[j][l] for k in range(2) for l in range(2))
          for j in range(n)] for i in range(n)]
    return H


def hat_slr_formula(xs):
    n = len(xs)
    xbar = F(sum(xs), n)
    sxx = sum((F(x) - xbar) ** 2 for x in xs)
    return [F(1, n) + (F(x) - xbar) ** 2 / sxx for x in xs], xbar, sxx


def ols(xs, ys):
    n = len(xs)
    xbar = F(sum(xs), n)
    ybar = F(sum(ys), n)
    sxx = sum((F(x) - xbar) ** 2 for x in xs)
    sxy = sum((F(x) - xbar) * (F(y) - ybar) for x, y in zip(xs, ys))
    b1 = sxy / sxx
    return ybar - b1 * xbar, b1


def cooks(xs, ys):
    n, p = len(xs), 2
    b0, b1 = ols(xs, ys)
    res = [F(y) - (b0 + b1 * F(x)) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in res) / F(n - p)
    h = [row[i] for i, row in enumerate(hat_matrix(xs))]
    if s2 == 0:
        assert all(r == 0 for r in res)
        return (b0, b1), res, s2, h, [F(0)] * n
    D = []
    for i in range(n):
        r2 = res[i] ** 2 / (s2 * (1 - h[i]))  # squared internally studentised residual
        D.append((r2 / p) * (h[i] / (1 - h[i])))
    return (b0, b1), res, s2, h, D


# ---------- 1. Motivating example: n = 4 design, x = (0,1,2,3) ----------
H4 = hat_matrix([0, 1, 2, 3])
tenths = [[F(7, 10), F(4, 10), F(1, 10), F(-2, 10)],
          [F(4, 10), F(3, 10), F(2, 10), F(1, 10)],
          [F(1, 10), F(2, 10), F(3, 10), F(4, 10)],
          [F(-2, 10), F(1, 10), F(4, 10), F(7, 10)]]
assert H4 == tenths
for i in range(4):  # symmetry, row sums 1 (intercept), trace = p = 2
    assert sum(H4[i]) == 1
    for j in range(4):
        assert H4[i][j] == H4[j][i]
assert sum(H4[i][i] for i in range(4)) == 2
H4sq = [[sum(H4[i][k] * H4[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
assert H4sq == H4  # idempotence, exactly
h4_formula, xbar4, sxx4 = hat_slr_formula([0, 1, 2, 3])
assert h4_formula == [H4[i][i] for i in range(4)] == [F(7, 10), F(3, 10), F(3, 10), F(7, 10)]
assert xbar4 == F(3, 2) and sxx4 == 5

# ---------- 2. Worked example design: x = (0,1,2,3,10) ----------
xs5 = [0, 1, 2, 3, 10]
H5 = hat_matrix(xs5)
h5, xbar5, sxx5 = hat_slr_formula(xs5)
assert xbar5 == F(16, 5) and sxx5 == F(314, 5)
assert h5 == [F(57, 157), F(87, 314), F(35, 157), F(63, 314), F(147, 157)]
assert [H5[i][i] for i in range(5)] == h5
assert sum(h5) == 2
assert H5[4] == [F(-23, 157), F(-6, 157), F(11, 157), F(28, 157), F(147, 157)]
assert sum(H5[4]) == 1
assert round(float(h5[4]), 3) == 0.936
assert F(2 * 2, 5) == F(4, 5) and h5[4] > F(4, 5) and all(v < F(4, 5) for v in h5[:4])
assert 1 / (1 - h5[4]) == F(157, 10) == F(157, 10) and float(F(157, 10)) == 15.7
assert 1 - h5[4] == F(10, 157) and round(float(F(10, 157)) * 100) == 6  # ~6% of sigma^2

# Scenario A: y on the line 1 + 2x exactly
yA = [F(1), F(3), F(5), F(7), F(21)]
fitA, resA, s2A, _, DA = cooks(xs5, yA)
assert fitA == (F(1), F(2)) and all(r == 0 for r in resA) and DA == [F(0)] * 5
assert ols(xs5[:4], yA[:4]) == (F(1), F(2))  # deletion changes nothing

# Scenario B: only y5 changes, to 12
yB = [F(1), F(3), F(5), F(7), F(12)]
fitB, resB, s2B, _, DB = cooks(xs5, yB)
assert fitB == (F(364, 157), F(161, 157))
assert round(float(fitB[0]), 3) == 2.318 and round(float(fitB[1]), 3) == 1.025
assert resB == [F(-207, 157), F(-54, 157), F(99, 157), F(252, 157), F(-90, 157)]
assert s2B == F(270, 157)
r5_sq = resB[4] ** 2 / (s2B * (1 - h5[4]))
assert r5_sq == 3  # studentised residual is exactly -sqrt(3)
assert DB[4] == F(441, 20) and float(DB[4]) == 22.05
assert DB[:4] == [F(90459, 200000), F(4698, 257645), F(2541, 59536), F(74088, 315005)]
assert all(d < F(1, 2) for d in DB[:4])
assert ols(xs5[:4], yB[:4]) == (F(1), F(2))  # deleted fit restores the line
yhat5_deleted = F(1) + F(2) * 10
assert yB[4] - yhat5_deleted == -9 == resB[4] / (1 - h5[4])  # deleted-residual identity
yhat5 = sum(H5[4][j] * yB[j] for j in range(5))
assert yhat5 == F(1974, 157) and yB[4] - yhat5 == resB[4]
absres = sorted(abs(r) for r in resB)
assert abs(resB[4]) == absres[1]  # second-smallest absolute residual

# Variance-of-slope inflation if the harmless remote point of scenario A is deleted
_, _, sxx4pts = hat_slr_formula([0, 1, 2, 3])
assert sxx5 / sxx4pts == F(314, 25) and round(float(F(314, 25)), 1) == 12.6

# ---------- 3. Anscombe leverages printed by Leemis (2023), Table 3.3 ----------
xsA = list(range(4, 15))
hA, _, _ = hat_slr_formula(xsA)
printed = [0.32, 0.24, 0.17, 0.13, 0.10, 0.09, 0.10, 0.13, 0.17, 0.24, 0.32]
assert [round(float(v), 2) for v in hA] == printed
assert sum(hA) == 2

# ---------- 4. Check yourself Q1: x = (0,1,2,4) ----------
hQ1, xbarQ1, sxxQ1 = hat_slr_formula([0, 1, 2, 4])
assert xbarQ1 == F(7, 4) and sxxQ1 == F(35, 4)
assert hQ1 == [F(3, 5), F(11, 35), F(9, 35), F(29, 35)]
assert sum(hQ1) == 2
assert [round(float(v), 3) for v in hQ1] == [0.600, 0.314, 0.257, 0.829]
assert F(2 * 2, 4) == 1 and all(v < 1 for v in hQ1)  # 2p/n rule flags nothing
assert F(29, 35) / F(1, 2) == F(58, 35) and F(58, 35) > F(165, 100)  # > 1.65 x average

# ---------- 5. Check yourself Q3: y = (2,3,5,7) on the n = 4 design ----------
yQ3 = [F(2), F(3), F(5), F(7)]
yhat1 = sum(H4[0][j] * yQ3[j] for j in range(4))
assert yhat1 == F(17, 10) and float(yhat1) == 1.7
b0Q3, b1Q3 = ols([0, 1, 2, 3], yQ3)
assert (b0Q3, b1Q3) == (F(17, 10), F(17, 10))
assert yQ3[0] - yhat1 == F(3, 10) and 1 - H4[0][0] == F(3, 10)

# ---------- 6. Pins & hygiene against source (and built article if present) ----------
pins = [
    "\\tfrac{147}{157}",
    "\\frac{441}{20}",
    "22.05",
    "364/157",
    "161/157",
    "-\\sqrt{3}",
    "157/10 = 15.7",
    "(0.363,\\ 0.277,\\ 0.223,\\ 0.201,\\ 0.936)",
    "0.32, 0.24, 0.17, 0.13, 0.10, 0.09, 0.10, 0.13, 0.17, 0.24, 0.32",
    "314/25",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

visible_prose = re.sub(r"(?ms)^::: \{\.callout-tip.*?^:::\s*", "", src_text)
for secret in ("\\frac{11}{35}", "\\frac{29}{35}", "\\frac{3}{5}", "0.829", "\\frac{17}{10}"):
    assert secret not in visible_prose, f"Check yourself answer leaked in visible prose: {secret}"

assert re.search(r"\(\d{4}[a-z]?\)", src_text) is None, "Found prohibited (YYYY) parenthetical year in prose"
for answer_block in re.findall(r"(?ms)^::: \{\.callout-tip.*?^:::", src_text):
    assert "{{cite:" not in answer_block, "Found prohibited citation inside hidden Answer callout"

cites = re.findall(r"\{\{cite:([a-z0-9_]+)\}\}", src_text)
assert len(cites) >= 5 and len(set(cites)) >= 2, "House rule: at least 5 citations from at least 2 sources"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Leverage" in built_text
    assert "## References {#references}" in built_text

print(f"PASS: all leverage calculations, hygiene checks, and article pins verified "
      f"({len(cites)} citation markers, {len(set(cites))} distinct sources).")
