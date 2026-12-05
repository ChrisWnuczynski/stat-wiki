"""Recompute every numerical claim in the number-needed-to-treat article's
motivating example, worked example, Your turn exercise, common misconceptions,
and Check yourself items from exact fractions and radicals, and verify literal
strings in the source/built article. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "number-needed-to-treat.md"
BUILT_QMD = ROOT / "articles" / "number-needed-to-treat.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")

# ---------- 1. Motivating example (Cook & Sackett 1995 hypertension strata) ----------
p0_mod, p1_mod = F(1, 5), F(3, 25)        # 0.20, 0.12
p0_mild, p1_mild = F(3, 200), F(9, 1000)  # 0.015, 0.009
assert float(p0_mod) == 0.20 and float(p1_mod) == 0.12
assert float(p0_mild) == 0.015 and float(p1_mild) == 0.009

rrr_mod = (p0_mod - p1_mod) / p0_mod
rrr_mild = (p0_mild - p1_mild) / p0_mild
assert rrr_mod == rrr_mild == F(2, 5)  # 0.40
assert p1_mod / p0_mod == p1_mild / p0_mild == F(3, 5)  # RR = 0.60

arr_mod = p0_mod - p1_mod
arr_mild = p0_mild - p1_mild
assert arr_mod == F(2, 25) and float(arr_mod) == 0.08
assert arr_mild == F(3, 500) and float(arr_mild) == 0.006

nnt_mod = 1 / arr_mod
nnt_mild = 1 / arr_mild
assert nnt_mod == F(25, 2) and float(nnt_mod) == 12.5 and math.ceil(nnt_mod) == 13
assert nnt_mild == F(500, 3) and round(float(nnt_mild), 1) == 166.7 and math.ceil(nnt_mild) == 167

# Patient at half moderate baseline risk: p0* = 0.10, f = 0.5 -> NNT = 25
f_half = F(1, 10) / p0_mod
assert f_half == F(1, 2)
assert nnt_mod / f_half == F(25, 1)

# ---------- 2. Interpretation counterfactual response-type check ----------
for th10, th01, th11 in [(F(1, 10), F(0), F(2, 10)), (F(1, 4), F(3, 20), F(1, 20))]:
    th00 = 1 - th10 - th01 - th11
    assert th00 >= 0
    p0_cf = th10 + th11
    p1_cf = th01 + th11
    assert p0_cf == F(3, 10) and p1_cf == F(2, 10)
    assert p0_cf - p1_cf == th10 - th01 == F(1, 10)
    assert 1 / (p0_cf - p1_cf) == 10

# ---------- 3. Altman (1998) benchmark intervals ----------
arr_alt = F(1, 10)
assert 1 / arr_alt == 10
# Significant case [0.05, 0.15] -> [1/0.15, 1/0.05] = [20/3, 20] ~ [6.7, 20]
l_sig, u_sig = F(1, 20), F(3, 20)
assert round(float(1 / u_sig), 1) == 6.7 and 1 / l_sig == 20
# Non-significant case [-0.05, 0.25] -> NNTH 20 to inf to NNTB 4
l_ns, u_ns = F(-1, 20), F(1, 4)
assert 1 / u_ns == 4 and -1 / l_ns == 20

# ---------- 4. Odds-ratio to NNT algebraic identity ----------
for p0_test, or_test in [(F(1, 5), F(1, 2)), (F(3, 10), F(2, 5))]:
    p1_test = (p0_test * or_test) / (1 - p0_test + p0_test * or_test)
    nnt_direct = 1 / (p0_test - p1_test)
    nnt_formula = (1 - p0_test * (1 - or_test)) / (p0_test * (1 - p0_test) * (1 - or_test))
    assert nnt_direct == nnt_formula

# ---------- 5. Worked example ----------
# Part 1: n0=200, R0=50; n1=200, R1=30
n0, r0, n1, r1 = 200, 50, 200, 30
p0_hat, p1_hat = F(r0, n0), F(r1, n1)
assert p0_hat == F(1, 4) and p1_hat == F(3, 20)
rrr_hat = (p0_hat - p1_hat) / p0_hat
arr_hat = p0_hat - p1_hat
nnt_hat = 1 / arr_hat
assert rrr_hat == F(2, 5) and arr_hat == F(1, 10) and nnt_hat == 10

var_term0 = p0_hat * (1 - p0_hat) / n0
var_term1 = p1_hat * (1 - p1_hat) / n1
assert var_term0 == F(3, 3200) and var_term1 == F(51, 80000)
var_arr = var_term0 + var_term1
assert var_arr == F(126, 80000) == F(63, 40000)
se_arr = math.sqrt(float(var_arr))
assert abs(se_arr - 3 * math.sqrt(7) / 200) < 1e-15
assert round(se_arr, 6) == 0.039686

z = 1.96
half_w = z * se_arr
assert round(half_w, 6) == 0.077785
l_w, u_w = float(arr_hat) - half_w, float(arr_hat) + half_w
assert round(l_w, 6) == 0.022215 and round(u_w, 6) == 0.177785
nnt_low, nnt_high = 1 / u_w, 1 / l_w
assert round(nnt_low, 2) == 5.62 and round(nnt_high, 2) == 45.01

se_nnt_delta = float(nnt_hat) ** 2 * se_arr
assert abs(se_nnt_delta - 3 * math.sqrt(7) / 2) < 1e-13
assert round(se_nnt_delta, 3) == 3.969
assert round(10 - z * se_nnt_delta, 2) == 2.22 and round(10 + z * se_nnt_delta, 2) == 17.78

# Part 2: Pilot study n0=40, R0=10; n1=40, R1=6
n0_p, r0_p, n1_p, r1_p = 40, 10, 40, 6
assert F(r0_p, n0_p) == p0_hat and F(r1_p, n1_p) == p1_hat
var_pilot = p0_hat * (1 - p0_hat) / n0_p + p1_hat * (1 - p1_hat) / n1_p
assert var_pilot == F(63, 8000)
se_pilot = math.sqrt(float(var_pilot))
assert abs(se_pilot - 3 * math.sqrt(35) / 200) < 1e-15
assert round(se_pilot, 6) == 0.088741
l_p, u_p = float(arr_hat) - z * se_pilot, float(arr_hat) + z * se_pilot
assert round(l_p, 6) == -0.073933 and round(u_p, 6) == 0.273933
assert round(1 / u_p, 2) == 3.65 and round(-1 / l_p, 2) == 13.53

# Part 3: Stratum heterogeneity & Jensen's inequality
d_s0 = F(1, 10) - F(6, 100)   # 0.04 = 1/25
d_s1 = F(4, 10) - F(24, 100)  # 0.16 = 4/25
assert d_s0 == F(1, 25) and d_s1 == F(4, 25)
nnt_s0, nnt_s1 = 1 / d_s0, 1 / d_s1
assert nnt_s0 == 25 and nnt_s1 == F(25, 4) and float(nnt_s1) == 6.25
d_marg = F(1, 2) * d_s0 + F(1, 2) * d_s1
assert d_marg == F(1, 10)
nnt_harm = 1 / d_marg
nnt_arith = F(1, 2) * nnt_s0 + F(1, 2) * nnt_s1
assert nnt_harm == 10 and nnt_arith == F(125, 8) and float(nnt_arith) == 15.625
assert nnt_arith > nnt_harm

# ---------- 6. Your turn ----------
yt_n0, yt_r0, yt_n1, yt_r1 = 100, 40, 100, 20
yt_p0, yt_p1 = F(yt_r0, yt_n0), F(yt_r1, yt_n1)
assert yt_p0 == F(2, 5) and yt_p1 == F(1, 5)
yt_rrr = (yt_p0 - yt_p1) / yt_p0
yt_arr = yt_p0 - yt_p1
yt_nnt = 1 / yt_arr
assert yt_rrr == F(1, 2) and yt_arr == F(1, 5) and yt_nnt == 5

yt_var = yt_p0 * (1 - yt_p0) / yt_n0 + yt_p1 * (1 - yt_p1) / yt_n1
assert yt_var == F(10, 2500) == F(1, 250)
yt_se = math.sqrt(float(yt_var))
assert abs(yt_se - math.sqrt(10) / 50) < 1e-15
assert round(yt_se, 6) == 0.063246
yt_hw = z * yt_se
assert round(yt_hw, 6) == 0.123961
yt_l, yt_u = float(yt_arr) - yt_hw, float(yt_arr) + yt_hw
assert round(yt_l, 6) == 0.076039 and round(yt_u, 6) == 0.323961
assert round(1 / yt_u, 2) == 3.09 and round(1 / yt_l, 2) == 13.15

yt_f = F(1, 10) / yt_p0
assert yt_f == F(1, 4)
yt_arr_adj = F(1, 10) * yt_rrr
assert yt_arr_adj == F(1, 20) and 1 / yt_arr_adj == yt_nnt / yt_f == 20

# ---------- 7. Common misconceptions (Simpson's paradox 2-trial example) ----------
t1_c, t1_a = F(40, 400), F(8, 200)
t2_c, t2_a = F(60, 200), F(96, 400)
assert t1_c - t1_a == F(3, 50) and t2_c - t2_a == F(3, 50)  # both ARR = 0.06, NNTB = 50/3 ~ 16.7
assert round(float(F(50, 3)), 1) == 16.7
crude_c = F(40 + 60, 400 + 200)
crude_a = F(8 + 96, 200 + 400)
assert crude_c == F(1, 6) and crude_a == F(13, 75)
crude_arr = crude_c - crude_a
assert crude_arr == F(-1, 150) and -1 / crude_arr == 150

# ---------- 8. Check yourself Q1, Q2, Q3 ----------
# Q1: ARR=0.04, CI [-0.02, 0.10] -> NNTB 25 (NNTH 50 to inf to NNTB 10)
assert 1 / F(4, 100) == 25 and 1 / F(10, 100) == 10 and -1 / F(-2, 100) == 50
# Q2: Cox h=0.50, S0(3)=0.64 -> S1(3)=0.80, ARR(3)=0.16=4/25, NNT(3)=6.25; S0(3)=0.81 -> S1(3)=0.90, NNT(3)=100/9~11.11
s0_q2 = F(16, 25)  # 0.64
s1_q2 = F(4, 5)    # sqrt(16/25) = 4/5 = 0.80
assert abs(float(s0_q2) ** 0.5 - float(s1_q2)) < 1e-15
assert s1_q2 - s0_q2 == F(4, 25) and 1 / (s1_q2 - s0_q2) == F(25, 4)
assert float(F(25, 4)) == 6.25
s0_alt, s1_alt = F(81, 100), F(9, 10)
assert abs(float(s0_alt) ** 0.5 - float(s1_alt)) < 1e-15
assert 1 / (s1_alt - s0_alt) == F(100, 9) and round(float(F(100, 9)), 2) == 11.11
# Q3: p0=0.12, p1=0.04 -> ARR=0.08, NNT=12.5, 25*p0=3, 25*p1=1
assert F(12, 100) - F(4, 100) == F(2, 25) and 1 / F(2, 25) == F(25, 2)
assert 25 * F(12, 100) == 3 and 25 * F(4, 100) == 1

# ---------- 9. Pin check against source (and built article if present) ----------
pins = [
    r"\frac{3\sqrt{7}}{200}",
    "[5.62,\\, 45.01]",
    "NNTH } 13.53 \\text{ to } \\infty \\text{ to NNTB } 3.65",
    "15.625 > 10",
    r"\frac{\sqrt{10}}{50}",
    "[3.09,\\, 13.15]",
    "6.25",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"
if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Number needed to treat" in built_text
    assert "## References {#references}" in built_text

print("PASS: all number-needed-to-treat calculations and article pins verified.")
