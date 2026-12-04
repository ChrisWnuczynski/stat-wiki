"""Recompute every numerical claim in the kendall-s-tau article's motivating
example, properties, worked example, Your turn exercise, common misconceptions,
assumptions/limits, and Check yourself items from exact fractions, radicals,
merge-sort inversion counting, and exhaustive permutation enumeration, and
verify literal strings in the source/built article. Exit 0 only if all pass.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
import itertools
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "kendall-s-tau.md"
BUILT_QMD = ROOT / "articles" / "kendall-s-tau.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def kendall_counts(x: list[F | int], y: list[F | int]) -> tuple[int, int, int, int, int, F]:
    n = len(x)
    assert len(y) == n and n >= 2
    n0 = F(n * (n - 1), 2)
    c = d = n_xy = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[i] - x[j]
            dy = y[i] - y[j]
            if dx * dy > 0:
                c += 1
            elif dx * dy < 0:
                d += 1
            elif dx == 0 and dy == 0:
                n_xy += 1
    tx = [cnt for cnt in Counter(x).values() if cnt > 1]
    uy = [cnt for cnt in Counter(y).values() if cnt > 1]
    n_x = sum(t * (t - 1) // 2 for t in tx)
    n_y = sum(u * (u - 1) // 2 for u in uy)
    assert F(c + d + n_x + n_y - n_xy) == n0
    return c, d, n_x, n_y, n_xy, n0


def knight_merge_sort_discordant(x: list[F | int], y: list[F | int]) -> int:
    """Knight (1966) O(n log n) discordant-pair counter via merge sort."""
    pairs = sorted(zip(x, y), key=lambda kv: (kv[0], kv[1]))
    y_seq = [kv[1] for kv in pairs]

    def sort_count(arr: list[F | int]) -> tuple[list[F | int], int]:
        m = len(arr)
        if m <= 1:
            return arr, 0
        mid = m // 2
        left, inv_l = sort_count(arr[:mid])
        right, inv_r = sort_count(arr[mid:])
        merged: list[F | int] = []
        i = j = inv_m = 0
        while i < len(left) and j < len(right):
            if right[j] < left[i]:
                merged.append(right[j])
                inv_m += len(left) - i
                j += 1
            else:
                merged.append(left[i])
                i += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged, inv_l + inv_r + inv_m

    _, d_swaps = sort_count(y_seq)
    return d_swaps


def tied_null_variance(x: list[F | int], y: list[F | int]) -> F:
    n = len(x)
    tx = [cnt for cnt in Counter(x).values() if cnt > 1]
    uy = [cnt for cnt in Counter(y).values() if cnt > 1]
    v0 = n * (n - 1) * (2 * n + 5)
    vx = sum(t * (t - 1) * (2 * t + 5) for t in tx)
    vy = sum(u * (u - 1) * (2 * u + 5) for u in uy)
    v1x = sum(t * (t - 1) for t in tx)
    v1y = sum(u * (u - 1) for u in uy)
    v2x = sum(t * (t - 1) * (t - 2) for t in tx)
    v2y = sum(u * (u - 1) * (u - 2) for u in uy)
    return (
        F(v0 - vx - vy, 18)
        + F(v1x * v1y, 2 * n * (n - 1))
        + F(v2x * v2y, 9 * n * (n - 1) * (n - 2))
    )


def pearson_r(x: list[F | int], y: list[F | int]) -> float:
    n = len(x)
    mx = F(sum(x), n)
    my = F(sum(y), n)
    sxy = sum((x[i] - mx) * (y[i] - my) for i in range(n))
    sxx = sum((x[i] - mx) ** 2 for i in range(n))
    syy = sum((y[i] - my) ** 2 for i in range(n))
    return float(sxy) / math.sqrt(float(sxx * syy))


# ---------- 1. Motivating example ----------
# Part A: Exponential curve (i, 10^(i-1)) for i=1..5
x_exp = [1, 2, 3, 4, 5]
y_exp = [1, 10, 100, 1000, 10_000]
c_exp, d_exp, nx_exp, ny_exp, _, n0_exp = kendall_counts(x_exp, y_exp)
assert (c_exp, d_exp, nx_exp, ny_exp, n0_exp) == (10, 0, 0, 0, F(10))
assert F(c_exp - d_exp, n0_exp) == 1
mx_e, my_e = F(sum(x_exp), 5), F(sum(y_exp), 5)
assert mx_e == 3 and my_e == F(11111, 5) and float(my_e) == 2222.2
sxy_e = sum((x_exp[i] - mx_e) * (y_exp[i] - my_e) for i in range(5))
sxx_e = sum((x_exp[i] - mx_e) ** 2 for i in range(5))
syy_e = sum((y_exp[i] - my_e) ** 2 for i in range(5))
assert sxy_e == 20_988 and sxx_e == 10 and syy_e == F(381_596_184, 5)
assert sxx_e * syy_e == 763_192_368
assert round(pearson_r(x_exp, y_exp), 3) == 0.760

# Part B: Helsel & Hirsch (2002) n=10 dataset with leverage outlier x_10 = 53,170
x_hh = [2, 24, 99, 197, 377, 544, 632, 3452, 6587, 53_170]
y_hh = [F("1.22"), F("2.20"), F("4.80"), F("1.28"), F("1.97"),
        F("1.46"), F("2.64"), F("2.34"), F("4.84"), F("2.96")]
row_c = [sum(1 for j in range(i + 1, 10) if y_hh[j] > y_hh[i]) for i in range(10)]
row_d = [sum(1 for j in range(i + 1, 10) if y_hh[j] < y_hh[i]) for i in range(10)]
assert row_c == [9, 5, 1, 6, 4, 4, 2, 2, 0, 0] and sum(row_c) == 33
assert row_d == [0, 3, 6, 0, 1, 0, 1, 0, 1, 0] and sum(row_d) == 12
c_hh, d_hh, nx_hh, ny_hh, _, n0_hh = kendall_counts(x_hh, y_hh)
assert (c_hh, d_hh, nx_hh, ny_hh, n0_hh) == (33, 12, 0, 0, F(45))
assert knight_merge_sort_discordant(x_hh, y_hh) == 12
assert F(c_hh, n0_hh) == F(11, 15) and round(float(F(11, 15)), 3) == 0.733
assert F(d_hh, n0_hh) == F(4, 15) and round(float(F(4, 15)), 3) == 0.267
tau_hh = F(c_hh - d_hh, n0_hh)
assert tau_hh == F(7, 15) and round(float(tau_hh), 3) == 0.467

rx_hh = [sorted(x_hh).index(v) + 1 for v in x_hh]
ry_hh = [sorted(y_hh).index(v) + 1 for v in y_hh]
d2_hh = sum((rx_hh[i] - ry_hh[i]) ** 2 for i in range(10))
rho_s_hh = 1 - F(6 * d2_hh, 10 * 99)
assert rho_s_hh == F(97, 165) and round(float(rho_s_hh), 3) == 0.588

mean_x_hh = F(sum(x_hh), 10)
assert float(mean_x_hh) == 6508.4
sx_hh = math.sqrt(float(sum((v - mean_x_hh) ** 2 for v in x_hh) / 9))
assert round(sx_hh, 1) == 16531.6
r_hh = pearson_r(x_hh, y_hh)
assert round(r_hh, 3) == 0.174

x_hh_rescaled = x_hh[:-1] + [7500]
assert kendall_counts(x_hh_rescaled, y_hh)[:2] == (33, 12)
assert round(pearson_r(x_hh_rescaled, y_hh), 3) == 0.476

# ---------- 2. Properties checks ----------
# U-statistic exact untied variance identity: 4(n-2)/(9n(n-1)) + 2/(n(n-1)) == 2(2n+5)/(9n(n-1))
for n_test in range(3, 25):
    u_decomp = F(4 * (n_test - 2), 9 * n_test * (n_test - 1)) + F(2, n_test * (n_test - 1))
    u_closed = F(2 * (2 * n_test + 5), 9 * n_test * (n_test - 1))
    assert u_decomp == u_closed
    n0_test = F(n_test * (n_test - 1), 2)
    assert n0_test ** 2 * u_closed == F(n_test * (n_test - 1) * (2 * n_test + 5), 18)

# Pitman ARE at bivariate normality: ((2/pi)/(2/3))^2 = 9/pi^2 ~ 0.912
are_norm = 9 / (math.pi ** 2)
assert round(are_norm, 3) == 0.912

# ---------- 3. Worked example ----------
# Part 1: n=8 tied dataset
x_w = [1, 2, 2, 2, 3, 4, 5, 6]
y_w = [1, 2, 3, 3, 3, 5, 4, 6]
c_w, d_w, nx_w, ny_w, nxy_w, n0_w = kendall_counts(x_w, y_w)
assert (c_w, d_w, nx_w, ny_w, nxy_w, n0_w) == (22, 1, 3, 3, 1, F(28))
assert knight_merge_sort_discordant(x_w, y_w) == 1
s_w = c_w - d_w
assert s_w == 21

tau_a_w = F(s_w, n0_w)
assert tau_a_w == F(3, 4) and float(tau_a_w) == 0.75
assert (n0_w - nx_w) == 25 and (n0_w - ny_w) == 25
tau_b_w = F(s_w, 25)
assert tau_b_w == F(21, 25) and float(tau_b_w) == 0.84
m_w = min(len(set(x_w)), len(set(y_w)))
assert m_w == 6
tau_c_w = F(2 * m_w * s_w, 8 * 8 * (m_w - 1))
assert tau_c_w == F(63, 80) and float(tau_c_w) == 0.7875

var_untied_tau_w = F(2 * (2 * 8 + 5), 9 * 8 * 7)
var_untied_s_w = F(8 * 7 * (2 * 8 + 5), 18)
assert var_untied_tau_w == F(1, 12) and round(float(var_untied_tau_w), 6) == 0.083333
assert var_untied_s_w == F(196, 3) and round(float(var_untied_s_w), 4) == 65.3333

var_tied_s_w = tied_null_variance(x_w, y_w)
assert F(1176 - 66 - 66, 18) == 58
assert F(36, 112) == F(9, 28)
assert F(36, 3024) == F(1, 84)
assert 58 + F(9, 28) + F(1, 84) == F(175, 3) == var_tied_s_w
assert round(float(var_tied_s_w), 4) == 58.3333

sd_tied_w = math.sqrt(float(var_tied_s_w))
assert abs(sd_tied_w - 5 * math.sqrt(21) / 3) < 1e-14
assert round(sd_tied_w, 4) == 7.6376
z_w = 21 / sd_tied_w
zc_w = 20 / sd_tied_w
assert abs(z_w - 3 * math.sqrt(21) / 5) < 1e-14 and round(z_w, 3) == 2.750
assert abs(zc_w - 4 * math.sqrt(21) / 7) < 1e-14 and round(zc_w, 3) == 2.619
p_norm_w = math.erfc(z_w / math.sqrt(2))
pc_norm_w = math.erfc(zc_w / math.sqrt(2))
assert round(p_norm_w, 4) == 0.0060 and round(pc_norm_w, 4) == 0.0088

# Exhaustive 8! = 40,320 permutation check on Worked Example
perm_scores_w = []
for perm in itertools.permutations(y_w):
    cp = dp = 0
    for i in range(8):
        for j in range(i + 1, 8):
            prod = (x_w[i] - x_w[j]) * (perm[i] - perm[j])
            if prod > 0:
                cp += 1
            elif prod < 0:
                dp += 1
    perm_scores_w.append(cp - dp)
assert len(perm_scores_w) == 40_320
assert sum(perm_scores_w) == 0
assert F(sum(sc * sc for sc in perm_scores_w), len(perm_scores_w)) == var_tied_s_w
p_perm_w = F(sum(1 for sc in perm_scores_w if abs(sc) >= 21), len(perm_scores_w))
assert p_perm_w == F(126, 40_320) == F(1, 320) and float(p_perm_w) == 0.003125

# Part 2: Elliptical correlation calibration
assert abs(math.sin(math.pi / 6) - 0.5) < 1e-15
tau_rho08 = (2 / math.pi) * math.asin(0.80)
rho_s_rho08 = (6 / math.pi) * math.asin(0.40)
assert round(tau_rho08, 4) == 0.5903
assert round(rho_s_rho08, 4) == 0.7859

# ---------- 4. Your turn (2 x 3 table, n=6) ----------
x_yt = [1, 1, 1, 2, 2, 2]
y_yt = [1, 1, 2, 2, 3, 3]
c_yt, d_yt, nx_yt, ny_yt, nxy_yt, n0_yt = kendall_counts(x_yt, y_yt)
assert (c_yt, d_yt, nx_yt, ny_yt, nxy_yt, n0_yt) == (8, 0, 6, 3, 2, F(15))
assert knight_merge_sort_discordant(x_yt, y_yt) == 0
tau_a_yt = F(c_yt - d_yt, n0_yt)
assert tau_a_yt == F(8, 15) and round(float(tau_a_yt), 4) == 0.5333
tau_b_yt = (c_yt - d_yt) / math.sqrt(float((n0_yt - nx_yt) * (n0_yt - ny_yt)))
assert abs(tau_b_yt - 4 * math.sqrt(3) / 9) < 1e-15 and round(tau_b_yt, 4) == 0.7698
tau_c_yt = F(2 * 2 * (c_yt - d_yt), 6 * 6 * (2 - 1))
assert tau_c_yt == F(8, 9) and round(float(tau_c_yt), 4) == 0.8889

var_tied_yt = tied_null_variance(x_yt, y_yt)
assert var_tied_yt == F(96, 5) and float(var_tied_yt) == 19.20
perm_scores_yt = []
for perm in itertools.permutations(y_yt):
    cp = dp = 0
    for i in range(6):
        for j in range(i + 1, 6):
            prod = (x_yt[i] - x_yt[j]) * (perm[i] - perm[j])
            if prod > 0:
                cp += 1
            elif prod < 0:
                dp += 1
    perm_scores_yt.append(cp - dp)
assert F(sum(sc * sc for sc in perm_scores_yt), len(perm_scores_yt)) == var_tied_yt

# ---------- 5. Common misconceptions ----------
# Misconception 2: Bivariate normal benchmarks
assert abs((2 / math.pi) * math.asin(0.5) - 1 / 3) < 1e-15
assert round((6 / math.pi) * math.asin(0.25), 3) == 0.483
assert abs((2 / math.pi) * math.asin(1 / math.sqrt(2)) - 0.5) < 1e-15
assert round((2 / math.pi) * math.asin(0.90), 3) == 0.713

# Misconception 3: Balanced 2x2 diagonal table n=20 & skewed 2x2 table n=60 (Berry et al. 2009 Table 3)
x_diag = [0] * 10 + [1] * 10
y_diag = [0] * 10 + [1] * 10
c_dg, d_dg, nx_dg, ny_dg, _, n0_dg = kendall_counts(x_diag, y_diag)
assert (c_dg, d_dg, n0_dg) == (100, 0, F(190))
assert F(c_dg - d_dg, n0_dg) == F(10, 19) and round(float(F(10, 19)), 3) == 0.526
assert F(c_dg - d_dg, int(n0_dg) - nx_dg) == 1
assert F(2 * 2 * (c_dg - d_dg), 20 * 20 * 1) == 1

x_skew = [0] * 30 + [1] * 30
y_skew = [0] * 5 + [1] * 25 + [1] * 30
c_sk, d_sk, _, _, _, _ = kendall_counts(x_skew, y_skew)
assert (c_sk, d_sk) == (150, 0)
stuart_max_60 = F(60 * 60 * (2 - 1), 2 * 2)
assert stuart_max_60 == 900
tau_c_skew = F(c_sk - d_sk, stuart_max_60)
assert tau_c_skew == F(1, 6) and round(float(tau_c_skew), 3) == 0.167

# ---------- 6. Assumptions & limits (non-transitivity triple) ----------
r_x, r_y, r_z = [1, 2, 3], [1, 3, 2], [2, 3, 1]
for a, b, expected in [(r_x, r_y, F(1, 3)), (r_y, r_z, F(1, 3)), (r_x, r_z, F(-1, 3))]:
    ca, da, _, _, _, n0a = kendall_counts(a, b)
    assert F(ca - da, n0a) == expected

# ---------- 7. Check yourself Q1, Q2, Q3 ----------
# Q1: (1,2,3,4,5,6) vs (2,1,5,3,6,4)
q1_x = [1, 2, 3, 4, 5, 6]
q1_y = [2, 1, 5, 3, 6, 4]
c_q1, d_q1, _, _, _, n0_q1 = kendall_counts(q1_x, q1_y)
assert knight_merge_sort_discordant(q1_x, q1_y) == 4
assert (c_q1, d_q1, n0_q1) == (11, 4, F(15))
assert F(c_q1 - d_q1, n0_q1) == F(7, 15) and round(float(F(7, 15)), 4) == 0.4667
var_q1 = F(2 * (2 * 6 + 5), 9 * 6 * 5)
assert var_q1 == F(17, 135) and round(float(var_q1), 4) == 0.1259
assert round(math.sqrt(float(var_q1)), 4) == 0.3549

# Q2: tau = 1/2 -> elliptical rho = sqrt(2)/2; Daniels-Stuart bounds [1/4, 7/8]
tau_q2 = F(1, 2)
rho_q2 = math.sin(math.pi / 2 * float(tau_q2))
assert abs(rho_q2 - math.sqrt(2) / 2) < 1e-15 and round(rho_q2, 4) == 0.7071
daniels_lb = F(3 * tau_q2 - 1, 2)
ds_ub = F(1 + 2 * tau_q2 - tau_q2 ** 2, 2)
assert daniels_lb == F(1, 4) and float(daniels_lb) == 0.25
assert ds_ub == F(7, 8) and float(ds_ub) == 0.875
assert round((6 / math.pi) * math.asin(math.sqrt(2) / 4), 4) == 0.6902

# Q3: Clayton theta = 2 -> tau = 2/(2+2) = 1/2
theta_q3 = F(2)
assert theta_q3 / (theta_q3 + 2) == F(1, 2)

# ---------- 8. Pin check against source (and built article if present) ----------
pins = [
    "7/15 \\approx 0.467",
    "97/165 \\approx 0.588",
    r"\frac{2(2n + 5)}{9n(n - 1)}",
    r"\frac{21}{25} = 0.84",
    r"\frac{63}{80} = 0.7875",
    r"\frac{175}{3} \approx 58.3333",
    r"\frac{5\sqrt{21}}{3}",
    "1/320 = 0.003125",
    r"\frac{4\sqrt{3}}{9} \approx 0.7698",
    r"\frac{96}{5} = 19.20",
    "150/900 = 1/6 \\approx 0.167",
    r"\frac{17}{135} \approx 0.1259",
    "[0.25,\\, 0.875]",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"
if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Kendall's tau" in built_text
    assert "## References {#references}" in built_text

print("PASS: all kendall-s-tau calculations, Knight O(n log n) swaps, exact permutation variances, and pins verified.")
