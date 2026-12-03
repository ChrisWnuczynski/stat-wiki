"""Recompute every numerical claim and algebraic identity in the rao-score-test
article's motivating example, worked example, Your turn exercise, common
misconceptions, and Check yourself items from exact fractions and math, and
verify literal strings and notation hygiene in the source/built article.
Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "rao-score-test.md"
BUILT_QMD = ROOT / "articles" / "rao-score-test.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def chi2_df1_pval(stat: float) -> float:
    return 2.0 * (1.0 - norm_cdf(math.sqrt(stat)))


# ---------- 1. Motivating example (Two-group Poisson regression) ----------
n0, n1 = 50, 50
n_tot = n0 + n1
y0, y1 = 35, 65
y_tot = y0 + y1
assert n_tot == 100 and y_tot == 100

mu_tilde = F(y_tot, n_tot)
assert mu_tilde == F(1, 1)

u_b0 = y_tot - n_tot * mu_tilde
u_b1 = y1 - n1 * mu_tilde
assert u_b0 == 0 and u_b1 == 15

i00, i01, i11 = n_tot * mu_tilde, n1 * mu_tilde, n1 * mu_tilde
assert (i00, i01, i11) == (100, 50, 50)
i11_schur = i11 - F(i01 * i01, i00)
assert i11_schur == 25

s_mot = F(u_b1 * u_b1, i11_schur)
assert s_mot == 9
assert round(chi2_df1_pval(float(s_mot)), 4) == 0.0027

# Exact invariance check on multiplicative rate-ratio scale rho = exp(beta_1), H0: rho = 1
s_mot_rho = F((y1 - n1) ** 2, 50 - F(50**2, 100))
assert s_mot_rho == s_mot == 9

# Unrestricted fit for LRT & Wald
mu0_hat, mu1_hat = F(y0, n0), F(y1, n1)
assert mu0_hat == F(7, 10) and mu1_hat == F(13, 10)
g2_mot = 2.0 * (y0 * math.log(float(mu0_hat / mu_tilde)) + y1 * math.log(float(mu1_hat / mu_tilde)))
assert abs(g2_mot - (70.0 * math.log(0.7) + 130.0 * math.log(1.3))) < 1e-12
assert round(g2_mot, 4) == 9.1401
assert round(chi2_df1_pval(g2_mot), 4) == 0.0025

# Wald on log-rate ratio beta_1 = log(13/7)
b1_hat = math.log(13.0 / 7.0)
assert round(b1_hat, 6) == 0.619039
var_b1_hat = F(1, y0) + F(1, y1)
assert var_b1_hat == F(100, 2275) == F(4, 91)
w_b1 = (b1_hat ** 2) / float(var_b1_hat)
assert abs(w_b1 - (91.0 / 4.0) * (math.log(13.0 / 7.0) ** 2)) < 1e-12
assert round(w_b1, 4) == 8.7180
assert round(chi2_df1_pval(w_b1), 4) == 0.0032

# Wald on rate ratio rho = exp(beta_1) = 13/7, H0: rho = 1
rho_hat = mu1_hat / mu0_hat
assert rho_hat == F(13, 7)
var_rho_hat = (rho_hat ** 2) * var_b1_hat
assert var_rho_hat == F(169, 49) * F(4, 91) == F(676, 4459)
w_rho = ((rho_hat - 1) ** 2) / var_rho_hat
assert w_rho == F(36, 49) / F(676, 4459) == F(63, 13)
assert round(float(w_rho), 4) == 4.8462
assert round(chi2_df1_pval(float(w_rho),), 4) == 0.0277

# Naive diagonal division check in misconceptions
assert F(u_b1 * u_b1, i11) == F(225, 50) == F(9, 2) and float(F(9, 2)) == 4.5


# ---------- 2. Multinomial Pearson chi-squared algebraic identity ----------
n_m = 40
counts_m = [F(18), F(14), F(8)]
pis_m = [F(1, 2), F(3, 10), F(1, 5)]
assert sum(counts_m) == n_m and sum(pis_m) == 1
u_vec = [counts_m[0] / pis_m[0] - counts_m[2] / pis_m[2],
         counts_m[1] / pis_m[1] - counts_m[2] / pis_m[2]]
inv_00 = (pis_m[0] - pis_m[0] ** 2) / n_m
inv_01 = (-pis_m[0] * pis_m[1]) / n_m
inv_11 = (pis_m[1] - pis_m[1] ** 2) / n_m
s_mult = u_vec[0] ** 2 * inv_00 + 2 * u_vec[0] * u_vec[1] * inv_01 + u_vec[1] ** 2 * inv_11
pearson_x2 = sum((c - n_m * p) ** 2 / (n_m * p) for c, p in zip(counts_m, pis_m))
assert s_mult == pearson_x2


# ---------- 3. Worked example ----------
n_we = 25
sum_x_we = F(20, 1)
xbar_we = sum_x_we / n_we
theta_hat_we = 1 / xbar_we
assert xbar_we == F(4, 5) and theta_hat_we == F(5, 4)

u_we_1 = F(n_we, 1) - sum_x_we
i_we_1 = F(n_we, 1)
s_we_1 = (u_we_1 ** 2) / i_we_1
assert u_we_1 == 5 and i_we_1 == 25 and s_we_1 == 1
assert round(chi2_df1_pval(1.0), 4) == 0.3173

# Score 95% CI: |5 - 4*theta_0| <= 1.96
z975 = F(196, 100)
ci_th_low = (F(5) - z975) / 4
ci_th_high = (F(5) + z975) / 4
assert ci_th_low == F(76, 100) and ci_th_high == F(174, 100)
assert float(ci_th_low) == 0.76 and float(ci_th_high) == 1.74

# LRT
g2_we = 2.0 * (25.0 * math.log(1.25) - 25.0 + 20.0)
assert abs(g2_we - (50.0 * math.log(1.25) - 10.0)) < 1e-12
assert round(g2_we, 4) == 1.1572

# Rate-scale Wald
i_th_hat = F(n_we) / (theta_hat_we ** 2)
assert i_th_hat == 16
w_th_we = ((theta_hat_we - 1) ** 2) * i_th_hat
assert w_th_we == 1

# Mean-scale (mu = 1/theta) score vs Wald
mu_hat_we = xbar_we
u_mu_1 = -F(n_we) + sum_x_we
i_mu_1 = F(n_we)
assert u_mu_1 == -5 and (u_mu_1 ** 2) / i_mu_1 == 1
ci_mu_low, ci_mu_high = 1 / ci_th_high, 1 / ci_th_low
assert ci_mu_low == F(50, 87) and ci_mu_high == F(25, 19)
assert round(float(ci_mu_low), 4) == 0.5747 and round(float(ci_mu_high), 4) == 1.3158

i_mu_hat = F(n_we) / (mu_hat_we ** 2)
assert i_mu_hat == F(625, 16)
w_mu_we = ((mu_hat_we - 1) ** 2) * i_mu_hat
assert w_mu_we == F(25, 16) and float(w_mu_we) == 1.5625

# Observed information on mean scale at mu_0 = 1 (used in Common misconceptions)
j_mu_1 = -F(n_we) + 2 * sum_x_we
assert j_mu_1 == 15
s_obs_mu_1 = (u_mu_1 ** 2) / j_mu_1
assert s_obs_mu_1 == F(5, 3) and round(float(s_obs_mu_1), 4) == 1.6667

# Part 2: Linear regression n=40, p_full=4, q=2, RSS0=100, RSS1=80
n_reg, rss0, rss1, q_reg = 40, F(100), F(80), 2
r0_sq = (rss0 - rss1) / rss0
r_ratio = (rss0 - rss1) / rss1
assert r0_sq == F(1, 5) and r_ratio == F(1, 4)
s_reg = n_reg * r0_sq
w_reg = n_reg * r_ratio
g2_reg = n_reg * math.log(float(rss0 / rss1))
assert s_reg == 8 and w_reg == 10
assert round(g2_reg, 4) == 8.9257
assert w_reg > g2_reg > s_reg
assert round(math.exp(-float(s_reg) / 2.0), 4) == 0.0183
assert round(math.exp(-g2_reg / 2.0), 4) == 0.0115
assert abs(math.exp(-g2_reg / 2.0) - (0.8 ** 20)) < 1e-15
assert round(math.exp(-float(w_reg) / 2.0), 4) == 0.0067
f_reg = ((rss0 - rss1) / q_reg) / (rss1 / (n_reg - 4))
assert f_reg == F(9, 2) and float(f_reg) == 4.5


# ---------- 4. Your turn ----------
yt_n, yt_sumx = 16, F(20)
yt_xbar = yt_sumx / yt_n
yt_th_hat = 1 / yt_xbar
assert yt_xbar == F(5, 4) and yt_th_hat == F(4, 5)
yt_u1 = F(yt_n) - yt_sumx
yt_i1 = F(yt_n)
yt_s1 = (yt_u1 ** 2) / yt_i1
assert yt_u1 == -4 and yt_i1 == 16 and yt_s1 == 1

yt_ci_th_low = (F(4) - z975) / 5
yt_ci_th_high = (F(4) + z975) / 5
assert yt_ci_th_low == F(51, 125) and yt_ci_th_high == F(149, 125)
assert float(yt_ci_th_low) == 0.408 and float(yt_ci_th_high) == 1.192

yt_ci_mu_low, yt_ci_mu_high = 1 / yt_ci_th_high, 1 / yt_ci_th_low
assert yt_ci_mu_low == F(125, 149) and yt_ci_mu_high == F(125, 51)
assert round(float(yt_ci_mu_low), 4) == 0.8389 and round(float(yt_ci_mu_high), 4) == 2.4510

yt_wald_mu_hw = z975 * (yt_xbar / 4)
assert yt_wald_mu_hw == F(49, 80) and float(yt_wald_mu_hw) == 0.6125
assert float(yt_xbar - yt_wald_mu_hw) == 0.6375 and float(yt_xbar + yt_wald_mu_hw) == 1.8625

yt_g2 = 2.0 * (16.0 * math.log(0.8) - 16.0 + 20.0)
assert round(yt_g2, 4) == 0.8594
yt_i_mu_hat = F(yt_n) / (yt_xbar ** 2)
assert yt_i_mu_hat == F(256, 25)
yt_w_mu = ((yt_xbar - 1) ** 2) * yt_i_mu_hat
assert yt_w_mu == F(16, 25) and float(yt_w_mu) == 0.64


# ---------- 5. Common misconceptions (Cauchy x1=2 at theta0=0) ----------
x_c = F(2)
u_c0 = 2 * x_c / (1 + x_c ** 2)
j_c0 = 2 * (1 - x_c ** 2) / ((1 + x_c ** 2) ** 2)
i_c0 = F(1, 2)
assert u_c0 == F(4, 5) and float(u_c0) == 0.80
assert j_c0 == F(-6, 25) and float(j_c0) == -0.24
s_obs_c0 = (u_c0 ** 2) / j_c0
s_exp_c0 = (u_c0 ** 2) / i_c0
assert s_obs_c0 == F(-8, 3) and round(float(s_obs_c0), 4) == -2.6667
assert s_exp_c0 == F(32, 25) and float(s_exp_c0) == 1.28


# ---------- 6. Check yourself Q1, Q2, Q3 ----------
q1_n, q1_y, q1_p0 = 20, 16, F(1, 2)
q1_phat = F(q1_y, q1_n)
assert q1_phat == F(4, 5)
q1_s = q1_n * ((q1_phat - q1_p0) ** 2) / (q1_p0 * (1 - q1_p0))
q1_w = q1_n * ((q1_phat - q1_p0) ** 2) / (q1_phat * (1 - q1_phat))
q1_g2 = 2.0 * (16.0 * math.log(0.8 / 0.5) + 4.0 * math.log(0.2 / 0.5))
assert q1_s == F(36, 5) and float(q1_s) == 7.2
assert q1_w == F(45, 4) and float(q1_w) == 11.25
assert round(q1_g2, 4) == 7.7098
assert q1_n * ((F(1) - q1_p0) ** 2) / (q1_p0 * (1 - q1_p0)) == 20

q2_schur = F(50) - F(30 ** 2, 25)
assert q2_schur == 14
q2_s = F(12 ** 2, q2_schur)
q2_naive = F(12 ** 2, 50)
assert q2_s == F(72, 7) and round(float(q2_s), 4) == 10.2857
assert round(chi2_df1_pval(float(q2_s)), 4) == 0.0013
assert q2_naive == F(72, 25) and float(q2_naive) == 2.88
assert round(chi2_df1_pval(float(q2_naive)), 4) == 0.0897

q3_n, q3_lam0, q3_ybar, q3_m2 = 100, F(4), F(46, 10), F(12)
q3_u = q3_n * (q3_ybar - q3_lam0) / q3_lam0
q3_i_pois = q3_n / q3_lam0
q3_s_pois = (q3_u ** 2) / q3_i_pois
q3_nb = q3_n * q3_m2 / (q3_lam0 ** 2)
q3_s_rob = (q3_u ** 2) / q3_nb
assert q3_u == 15 and q3_i_pois == 25 and q3_s_pois == 9
assert q3_nb == 75 and q3_s_rob == 3
assert round(chi2_df1_pval(float(q3_s_rob)), 4) == 0.0833


# ---------- 7. Pin & hygiene checks against source (and built article if present) ----------
pins = [
    r"\frac{63}{13} \approx 4.8462",
    "9.1401",
    "8.7180",
    "[0.76,\\, 1.74]",
    r"\frac{25}{16} = 1.5625",
    "8.9257",
    "[0.408,\\, 1.192]",
    "[0.8389,\\, 2.4510]",
    "-2.6667",
    "10.2857",
    "7.7098",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

visible_prose = re.sub(r"(?ms)^::: \{\.callout-tip.*?^:::\s*", "", src_text)
for secret in ("0.408", "1.192", "0.8389", "2.4510", "0.8594"):
    assert secret not in visible_prose, f"Your turn answer leaked in visible prose: {secret}"

assert re.search(r"\(\d{4}[a-z]?\)", src_text) is None, "Found prohibited (YYYY) parenthetical year in prose"
for answer_block in re.findall(r"(?ms)^::: \{\.callout-tip.*?^:::", src_text):
    assert "{{cite:" not in answer_block, "Found prohibited citation inside hidden Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Rao score test" in built_text
    assert "## References {#references}" in built_text

print("PASS: all rao-score-test calculations, hygiene checks, and article pins verified.")
