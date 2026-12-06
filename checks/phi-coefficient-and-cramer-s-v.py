"""Recompute every numerical claim in research/content/phi-coefficient-and-cramer-s-v.md
from exact rational arithmetic (fractions.Fraction) and verify literal string pins
and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "phi-coefficient-and-cramer-s-v.md"
BUILT_QMD = ROOT / "articles" / "phi-coefficient-and-cramer-s-v.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def table_stats(mat: list[list[int]]) -> dict:
    r = len(mat)
    c = len(mat[0])
    row_sums = [sum(row) for row in mat]
    col_sums = [sum(mat[i][j] for i in range(r)) for j in range(c)]
    n = sum(row_sums)
    assert n == sum(col_sums)
    x2 = F(0)
    for i in range(r):
        for j in range(c):
            eij = F(row_sums[i] * col_sums[j], n)
            x2 += ((F(mat[i][j]) - eij) ** 2) / eij
    phi2 = x2 / n
    v2 = phi2 / min(r - 1, c - 1)
    v = math.sqrt(float(v2))
    t = math.sqrt(float(phi2) / math.sqrt((r - 1) * (c - 1)))
    phi2_tilde = max(F(0), phi2 - F((r - 1) * (c - 1), n - 1))
    r_tilde_m1 = F(r - 1) - F((r - 1) ** 2, n - 1)
    c_tilde_m1 = F(c - 1) - F((c - 1) ** 2, n - 1)
    v_tilde2 = phi2_tilde / min(r_tilde_m1, c_tilde_m1)
    v_tilde = math.sqrt(float(v_tilde2))
    return {
        "n": n, "x2": x2, "phi2": phi2, "v2": v2, "v": v, "t": t,
        "phi2_tilde": phi2_tilde, "r_tilde_m1": r_tilde_m1, "c_tilde_m1": c_tilde_m1,
        "v_tilde2": v_tilde2, "v_tilde": v_tilde,
    }


def phi_2x2(a: int, b: int, c: int, d: int) -> tuple[F, float]:
    num = a * d - b * c
    den_sq = (a + b) * (c + d) * (a + c) * (b + d)
    phi_sq = F(num * num, den_sq)
    phi = math.copysign(math.sqrt(float(phi_sq)), num)
    return phi_sq, phi


# ---------- 1. Motivating example: Tables A, B, C ----------
tA = table_stats([[35, 15], [15, 35]])
assert tA["n"] == 100 and tA["x2"] == 16 and tA["phi2"] == F(4, 25)
pA_sq, pA = phi_2x2(35, 15, 15, 35)
assert pA_sq == F(4, 25) and abs(pA - 0.4) < 1e-15

tB = table_stats([[350, 150], [150, 350]])
assert tB["n"] == 1000 and tB["x2"] == 160 and tB["phi2"] == F(4, 25)

tC = table_stats([[10, 0], [40, 50]])
assert tC["n"] == 100 and tC["x2"] == F(100, 9) and tC["phi2"] == F(1, 9)
pC_sq, pC = phi_2x2(10, 0, 40, 50)
assert pC_sq == F(1, 9) and abs(pC - 1 / 3) < 1e-15
phi_max_C = math.sqrt(float(F(10 * 50, 90 * 50)))
assert abs(phi_max_C - 1 / 3) < 1e-15

# ---------- 2. Worked example: 3x4 table (n=120) ----------
w34 = table_stats([
    [20, 10, 5, 5],
    [5, 15, 15, 5],
    [5, 5, 10, 20],
])
assert w34["n"] == 120 and w34["x2"] == 40
assert w34["phi2"] == F(1, 3) and w34["v2"] == F(1, 6)
assert round(w34["v"], 4) == 0.4082
assert round(w34["t"], 4) == 0.3689
assert w34["phi2_tilde"] == F(101, 357)
assert w34["r_tilde_m1"] == F(234, 119) and w34["c_tilde_m1"] == F(348, 119)
assert w34["v_tilde2"] == F(101, 702)
assert round(w34["v_tilde"], 4) == 0.3793

# ---------- 3. Your turn: 2x2 table (n=50) ----------
yt = table_stats([[15, 5], [5, 25]])
assert yt["n"] == 50 and yt["x2"] == F(1225, 72)
pYT_sq, pYT = phi_2x2(15, 5, 5, 25)
assert pYT_sq == F(49, 144) and abs(pYT - 7 / 12) < 1e-15
assert round(float(yt["x2"]), 4) == 17.0139

# ---------- 4. Misconceptions ----------
# n=10000, phi=0.05 -> X^2 = 25
assert F(10000) * F(1, 20) ** 2 == 25
# 5x5 independence, n=50 -> E[phi^2]=16/49, sqrt(E[V^2])=2/7
assert F(16, 49) / 4 == F(4, 49) and round(2 / 7, 4) == 0.2857
# Case-control row scaling of Table A: (140, 60, 15, 35)
assert F(35 * 35, 15 * 15) == F(140 * 35, 60 * 15) == F(49, 9)
pCC_sq, pCC = phi_2x2(140, 60, 15, 35)
assert pCC_sq == F(64, 589) and round(pCC, 4) == 0.3296

# ---------- 5. Check yourself Q1, Q2, Q3 ----------
assert math.sqrt(18 / 200) == 0.30
# Q2: 4x4, n=60, X^2=15
phi2_q2 = F(15, 60)
assert phi2_q2 == F(1, 4) and round(math.sqrt(1 / 12), 4) == 0.2887
phi2_tilde_q2 = F(1, 4) - F(9, 59)
assert phi2_tilde_q2 == F(23, 236)
r_tilde_m1_q2 = F(3) - F(9, 59)
assert r_tilde_m1_q2 == F(168, 59)
v_tilde2_q2 = phi2_tilde_q2 / r_tilde_m1_q2
assert v_tilde2_q2 == F(23, 672) and round(math.sqrt(float(v_tilde2_q2)), 4) == 0.1850
# Q3: 2x4 Tschuprow T max = 3^(-1/4)
assert round(3 ** (-0.25), 4) == 0.7598

# ---------- 6. Literal pins & editorial hygiene ----------
pins = [
    r"\frac{2}{5} = 0.40",
    r"\frac{1}{3} \approx 0.3333",
    r"\frac{\sqrt{6}}{6} \approx 0.4082",
    r"\frac{1}{\sqrt{3\sqrt{6}}} \approx 0.3689",
    r"\sqrt{\frac{101}{702}} \approx 0.3793",
    r"\frac{7}{12} \approx 0.5833",
    r"\frac{1225}{72} \approx 17.0139",
    r"\frac{2}{7} \approx 0.2857",
    r"\frac{8}{\sqrt{589}} \approx 0.3296",
    r"\sqrt{\frac{23}{672}} \approx 0.1850",
    r"3^{-1/4} \approx 0.7598",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"
assert "textbook" not in src_text.lower(), "Found forbidden word 'textbook'"

for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Phi coefficient" in built_text
    assert "## References {#references}" in built_text

print("PASS: all phi-coefficient-and-cramer-s-v rational calculations, Bergsma bias corrections, and hygiene pins verified.")
