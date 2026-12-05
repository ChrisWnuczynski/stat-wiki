"""Recompute every numerical claim in the roc-curves-and-auc article's
motivating example, worked example, Your turn exercise, common misconceptions,
assumptions and limits, and Check yourself items from exact fractions and
standard normal integrals, and verify literal strings in the source/built
article. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "roc-curves-and-auc.md"
BUILT_QMD = ROOT / "articles" / "roc-curves-and-auc.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def phi_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def psi(x: int | F, y: int | F) -> F:
    if x > y:
        return F(1)
    if x == y:
        return F(1, 2)
    return F(0)


# ---------- 1. Motivating example (4 cutoffs across pi=0.50 and pi=0.05) ----------
cutoffs = [
    (50, F(1, 50), F(1, 2), F(37, 50), F(239, 250), F(25, 44)),
    (30, F(1, 10), F(4, 5), F(17, 20), F(179, 200), F(8, 27)),
    (20, F(1, 4), F(23, 25), F(167, 200), F(1517, 2000), F(92, 567)),
    (10, F(3, 5), F(49, 50), F(69, 100), F(429, 1000), F(49, 619)),
]
pi_bal = F(1, 2)
pi_rare_mot = F(1, 20)
for c, fpr, tpr, exp_acc_bal, exp_acc_rare, exp_ppv_rare in cutoffs:
    sp = 1 - fpr
    acc_bal = pi_bal * tpr + (1 - pi_bal) * sp
    acc_rare = pi_rare_mot * tpr + (1 - pi_rare_mot) * sp
    ppv_rare = (pi_rare_mot * tpr) / (pi_rare_mot * tpr + (1 - pi_rare_mot) * fpr)
    assert acc_bal == exp_acc_bal, f"Cutoff {c} balanced accuracy mismatch"
    assert acc_rare == exp_acc_rare, f"Cutoff {c} rare accuracy mismatch"
    assert ppv_rare == exp_ppv_rare, f"Cutoff {c} rare PPV mismatch"

assert round(float(F(25, 44)), 4) == 0.5682
assert round(float(F(8, 27)), 4) == 0.2963
assert round(float(F(92, 567)), 4) == 0.1623
assert round(float(F(49, 619)), 4) == 0.0792
# At pi=0.05, c=30 gives 0.8950 < 0.9500 (always-negative baseline), while c=50 gives 0.9560 > 0.9500
assert F(179, 200) < 1 - pi_rare_mot < F(239, 250)

# ---------- 2. Worked example ----------
# Part 1 & 2: X1 = (9, 7, 5, 3), X0 = (6, 5, 4, 2, 1)
x1 = [9, 7, 5, 3]
x0 = [6, 5, 4, 2, 1]
n1, n0 = len(x1), len(x0)
assert n1 == 4 and n0 == 5

distinct_scores = sorted(set(x1 + x0), reverse=True)
assert distinct_scores == [9, 7, 6, 5, 4, 3, 2, 1]

vertices: list[tuple[F, F]] = [(F(0), F(0))]
for c in distinct_scores:
    fp = sum(1 for y in x0 if y >= c)
    tp = sum(1 for x in x1 if x >= c)
    vertices.append((F(fp, n0), F(tp, n1)))

expected_vertices = [
    (F(0), F(0)),
    (F(0), F(1, 4)),
    (F(0), F(2, 4)),
    (F(1, 5), F(2, 4)),
    (F(2, 5), F(3, 4)),
    (F(3, 5), F(3, 4)),
    (F(3, 5), F(1)),
    (F(4, 5), F(1)),
    (F(1), F(1)),
]
assert vertices == expected_vertices

trap_areas = [
    (vertices[k][0] - vertices[k - 1][0]) * (vertices[k][1] + vertices[k - 1][1]) / 2
    for k in range(1, len(vertices))
]
assert trap_areas == [F(0), F(0), F(1, 10), F(1, 8), F(3, 20), F(0), F(1, 5), F(1, 5)]
auc_trap = sum(trap_areas, F(0))
assert auc_trap == F(31, 40) and float(auc_trap) == 0.775
gini = 2 * auc_trap - 1
assert gini == F(11, 20) and float(gini) == 0.55

# Youden's J across vertices
j_vals = [t - u for u, t in vertices]
assert max(j_vals) == F(1, 2) and j_vals[2] == F(1, 2)  # c = 7

# Optimistic vs pessimistic tie sorting at c=5
assert F(16, 20) == F(4, 5) and F(15, 20) == F(3, 4)
assert (F(16, 20) + F(15, 20)) / 2 == auc_trap
assert F(1, 2 * n1 * n0) == F(1, 40) and float(F(1, 40)) == 0.025

# Mann-Whitney U and Wilcoxon midranks
v10 = [sum((psi(x, y) for y in x0), F(0)) / n0 for x in x1]
v01 = [sum((psi(x, y) for x in x1), F(0)) / n1 for y in x0]
assert v10 == [F(1), F(1), F(7, 10), F(2, 5)]
assert v01 == [F(1, 2), F(5, 8), F(3, 4), F(1), F(1)]

u_stat = sum((psi(x, y) for x in x1 for y in x0), F(0))
assert u_stat == F(31, 2) and float(u_stat) == 15.5
assert u_stat / (n0 * n1) == auc_trap
assert sum(v10, F(0)) / n1 == auc_trap and sum(v01, F(0)) / n0 == auc_trap

# Pooled midranks for (1, 2, 3, 4, 5, 5, 6, 7, 9)
midranks_cases = F(3) + F(11, 2) + F(8) + F(9)
assert midranks_cases == F(51, 2) and float(midranks_cases) == 25.5
assert midranks_cases - F(n1 * (n1 + 1), 2) == u_stat

# DeLong structural-components variance
s10 = sum(((v - auc_trap) ** 2 for v in v10), F(0)) / (n1 - 1)
s01 = sum(((v - auc_trap) ** 2 for v in v01), F(0)) / (n0 - 1)
assert s10 == F(33, 400) and float(s10) == 0.0825
assert s01 == F(1, 20) and float(s01) == 0.05
var_delong = s10 / n1 + s01 / n0
assert var_delong == F(49, 1600) and float(var_delong) == 0.030625
se_delong = F(7, 40)
assert se_delong * se_delong == var_delong and float(se_delong) == 0.175

# Part 3: Binormal X0 ~ N(10, 3^2), X1 ~ N(15, 4^2)
mu0, sd0, mu1, sd1 = F(10), F(3), F(15), F(4)
a_bn, b_bn = (mu1 - mu0) / sd1, sd0 / sd1
assert a_bn == F(5, 4) and b_bn == F(3, 4)
z_bn = float(a_bn) / math.sqrt(1.0 + float(b_bn) ** 2)
assert abs(z_bn - 1.0) < 1e-15
assert round(phi_cdf(1.0), 6) == 0.841345
assert round(phi_cdf(-1.0), 6) == 0.158655
assert round(phi_cdf(0.5), 6) == 0.691462

# ---------- 3. Your turn: X1 = (8, 6, 4), X0 = (7, 4, 2, 1) ----------
yt_x1 = [8, 6, 4]
yt_x0 = [7, 4, 2, 1]
yt_n1, yt_n0 = len(yt_x1), len(yt_x0)
yt_scores = sorted(set(yt_x1 + yt_x0), reverse=True)
assert yt_scores == [8, 7, 6, 4, 2, 1]
yt_verts: list[tuple[F, F]] = [(F(0), F(0))]
for c in yt_scores:
    yt_verts.append((
        F(sum(1 for y in yt_x0 if y >= c), yt_n0),
        F(sum(1 for x in yt_x1 if x >= c), yt_n1),
    ))
assert yt_verts == [
    (F(0), F(0)),
    (F(0), F(1, 3)),
    (F(1, 4), F(1, 3)),
    (F(1, 4), F(2, 3)),
    (F(1, 2), F(1)),
    (F(3, 4), F(1)),
    (F(1), F(1)),
]
yt_traps = [
    (yt_verts[k][0] - yt_verts[k - 1][0]) * (yt_verts[k][1] + yt_verts[k - 1][1]) / 2
    for k in range(1, len(yt_verts))
]
assert yt_traps == [F(0), F(1, 12), F(0), F(5, 24), F(1, 4), F(1, 4)]
yt_auc = sum(yt_traps, F(0))
yt_u = sum((psi(x, y) for x in yt_x1 for y in yt_x0), F(0))
assert yt_u == F(19, 2) and yt_auc == F(19, 24) and yt_u / (yt_n0 * yt_n1) == yt_auc
assert round(float(yt_auc), 6) == 0.791667
yt_j = [t - u for u, t in yt_verts]
assert yt_j == [F(0), F(1, 3), F(1, 12), F(5, 12), F(1, 2), F(1, 4), F(0)]
assert max(yt_j) == F(1, 2)

# ---------- 4. Common misconceptions ----------
# 4a. Rare-prevalence PPV with X0 ~ N(0,1), X1 ~ N(2,1) -> AUC = Phi(sqrt(2)) = 0.921350
auc_m1 = phi_cdf(math.sqrt(2.0))
assert round(auc_m1, 6) == 0.921350
pi_m1 = 0.001
tpr_1, fpr_1 = phi_cdf(1.0), phi_cdf(-1.0)
ppv_1 = (pi_m1 * tpr_1) / (pi_m1 * tpr_1 + (1.0 - pi_m1) * fpr_1)
assert round(ppv_1, 6) == 0.005280 and round(ppv_1 * 100, 2) == 0.53

tpr_2, fpr_2 = 0.5, phi_cdf(-2.0)
assert round(phi_cdf(2.0), 6) == 0.977250 and round(fpr_2, 6) == 0.022750
ppv_2 = (pi_m1 * tpr_2) / (pi_m1 * tpr_2 + (1.0 - pi_m1) * fpr_2)
assert round(ppv_2, 6) == 0.021526 and round(ppv_2 * 100, 2) == 2.15

# 4b. Calibration vs discrimination (2 equal-sized strata p(0)=0.10, p(1)=0.90)
p_s0, p_s1 = F(1, 10), F(9, 10)
# P(Z=1 | Y=1) = 0.9, P(Z=0 | Y=0) = 0.9 -> P(Z1 > Z0) = 0.81, P(Z1 = Z0) = 0.18
prob_gt = F(9, 10) * F(9, 10)
prob_eq = F(9, 10) * F(1, 10) + F(1, 10) * F(9, 10)
assert prob_gt == F(81, 100) and prob_eq == F(18, 100)
auc_cal = prob_gt + F(1, 2) * prob_eq
assert auc_cal == F(9, 10)

brier_base = F(1, 2) * (p_s0 * (1 - p_s0) + p_s1 * (1 - p_s1))
assert brier_base == F(9, 100) and float(brier_base) == 0.09

qB0, qB1 = p_s0 ** 3, p_s1 ** 3
assert qB0 == F(1, 1000) and qB1 == F(729, 1000)
brier_B = brier_base + F(1, 2) * ((qB0 - p_s0) ** 2 + (qB1 - p_s1) ** 2)
assert float(brier_B) == 0.109521

qC0, qC1 = F(1, 2) + F(1, 100) * p_s0, F(1, 2) + F(1, 100) * p_s1
assert qC0 == F(501, 1000) and qC1 == F(509, 1000)
brier_C = brier_base + F(1, 2) * ((qC0 - p_s0) ** 2 + (qC1 - p_s1) ** 2)
assert float(brier_C) == 0.246841

# 4c. Crossing ROC curves and partial AUC on [0, 0.10]
# Crossing point: 4u = 4/5 + (2/9)(u - 1/10) => u = 7/34
u_cross = F(7, 34)
assert 4 * u_cross == F(4, 5) + F(2, 9) * (u_cross - F(1, 10))
assert round(float(u_cross), 4) == 0.2059

auc_curveA = F(1, 2) * F(1, 10) * F(4, 5) + F(9, 10) * (F(4, 5) + F(1)) / 2
auc_curveB = F(1, 2) * F(1, 4) * F(1) + F(3, 4) * F(1)
assert auc_curveA == F(17, 20) and float(auc_curveA) == 0.85
assert auc_curveB == F(7, 8) and float(auc_curveB) == 0.875 and auc_curveB > auc_curveA

pauc_A = F(1, 2) * F(1, 10) * F(4, 5)
pauc_B = F(1, 2) * F(1, 10) * F(2, 5)
assert pauc_A == F(1, 25) and pauc_B == F(1, 50) and pauc_A == 2 * pauc_B
min_p, max_p = F(1, 200), F(1, 10)
std_A = F(1, 2) * (1 + (pauc_A - min_p) / (max_p - min_p))
std_B = F(1, 2) * (1 + (pauc_B - min_p) / (max_p - min_p))
assert std_A == F(13, 19) and round(float(std_A), 4) == 0.6842
assert std_B == F(11, 19) and round(float(std_B), 4) == 0.5789

# ---------- 5. Assumptions and limits ----------
# 5a. Alonzo (2014) verification bias table (N=1000, Se=0.80, Sp=0.90, pi=0.10)
assert round(80 / 82, 4) == 0.9756 and round(81 / 171, 4) == 0.4737
# Verify Begg-Greenes MAR correction recovers exact 0.80 and 0.90:
n_pos, n_neg = 170, 830
se_bg = (F(80, 170) * n_pos) / (F(80, 170) * n_pos + F(2, 83) * n_neg)
sp_bg = (F(81, 83) * n_neg) / (F(81, 83) * n_neg + F(90, 170) * n_pos)
assert se_bg == F(4, 5) and sp_bg == F(9, 10)

# 5b. Improper binormal hook: X0 ~ N(0,1), X1 ~ N(1, 2^2) -> a=0.5, b=0.5
auc_imp = phi_cdf(1.0 / math.sqrt(5.0))
u_imp = phi_cdf(2.0)
roc_imp = phi_cdf(1.5)
assert round(auc_imp, 6) == 0.672640
assert round(u_imp, 6) == 0.977250 and round(roc_imp, 6) == 0.933193
assert roc_imp < u_imp

# ---------- 6. Check yourself Q1, Q2, Q3 ----------
# Q1: X0 ~ N(0,1), X1 ~ N(2,1), pi=0.20, C_FP=C_FN=1 -> m* = 4, c* = 1 + ln 2
assert round(phi_cdf(math.sqrt(2.0)), 4) == 0.9214
assert round(2 * phi_cdf(1.0) - 1.0, 4) == 0.6827
m_star = F(4, 5) / F(1, 5)
assert m_star == 4
c_star = 1.0 + math.log(2.0)
assert round(c_star, 4) == 1.6931
assert abs(math.exp(2.0 * c_star - 2.0) - 4.0) < 1e-15
fpr_star = phi_cdf(-c_star)
tpr_star = phi_cdf(2.0 - c_star)
assert round(fpr_star, 4) == 0.0452 and round(tpr_star, 4) == 0.6205
cost_star = 0.80 * fpr_star + 0.20 * (1.0 - tpr_star)
cost_youden = 0.80 * phi_cdf(-1.0) + 0.20 * (1.0 - phi_cdf(1.0))
assert round(cost_star, 4) == 0.1121 and round(cost_youden, 4) == 0.1587
assert cost_star < cost_youden

# Q2: Paired vs unpaired DeLong comparison
diff_q2 = F(82, 100) - F(76, 100)
sig11, sig22, sig12 = F(16, 10000), F(25, 10000), F(16, 10000)
var_paired = sig11 + sig22 - 2 * sig12
assert diff_q2 == F(6, 100) and var_paired == F(9, 10000)
se_paired = F(3, 100)
assert se_paired * se_paired == var_paired
z_paired = diff_q2 / se_paired
assert z_paired == 2
p_paired = 2.0 * (1.0 - phi_cdf(float(z_paired)))
assert round(p_paired, 4) == 0.0455

var_unpaired = sig11 + sig22
assert var_unpaired == F(41, 10000)
se_unpaired = math.sqrt(float(var_unpaired))
z_unpaired = float(diff_q2) / se_unpaired
p_unpaired = 2.0 * (1.0 - phi_cdf(z_unpaired))
assert round(se_unpaired, 4) == 0.0640 and round(z_unpaired, 2) == 0.94 and round(p_unpaired, 3) == 0.349
assert sig12 / (F(4, 100) * F(5, 100)) == F(4, 5)  # corr = 0.80

# Q3: Score reversal & convex hull interpolation
assert 1 - F(24, 100) == F(76, 100)
assert (1 - F(80, 100), 1 - F(20, 100)) == (F(20, 100), F(80, 100))
lam = F(10, 100) / F(20, 100)
assert lam == F(1, 2)
assert (lam * F(20, 100), lam * F(80, 100)) == (F(10, 100), F(40, 100))

# ---------- 7. Pin check against source (and built article if present) ----------
pins = [
    "239/250",
    "179/200",
    r"\frac{31}{40} = 0.775",
    r"\frac{49}{1600} = 0.030625",
    r"\frac{7}{40} = 0.175",
    "0.841345",
    r"\frac{19}{24}",
    "0.005280",
    "0.021526",
    "0.109521",
    "0.246841",
    "13/19",
    "11/19",
    "0.933193 < u",
    "1 + \\ln 2",
    "0.0455",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "ROC curves and AUC" in built_text
    assert "## References {#references}" in built_text

print("PASS: all roc-curves-and-auc calculations and article pins verified.")
