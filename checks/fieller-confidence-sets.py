"""Recompute every numerical claim and algebraic identity in the
fieller-confidence-sets article (motivating example, calibration identity,
worked example, Your turn exercise, common misconceptions exact coverage
integrals, and Check yourself items) from exact fractions, math, and scipy,
and verify literal strings in the source and built article. Exit 0 only if all
assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
import re
from pathlib import Path
from scipy import integrate, stats

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "fieller-confidence-sets.md"
BUILT_QMD = ROOT / "articles" / "fieller-confidence-sets.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def fieller_quadratic(mu1: float, mu2: float, s11: float, s12: float, s22: float, crit: float):
    """Return (A, B, C, disc, g, w0_sq, roots_sorted_or_None)."""
    q2 = crit ** 2
    A = mu2 ** 2 - q2 * s22
    B = -(mu1 * mu2 - q2 * s12)
    C = mu1 ** 2 - q2 * s11
    disc = B ** 2 - A * C
    det_sig = s11 * s22 - s12 ** 2
    assert det_sig > 0
    w0_sq = (mu1 ** 2 * s22 - 2 * mu1 * mu2 * s12 + mu2 ** 2 * s11) / det_sig
    assert math.isclose(disc, q2 * det_sig * (w0_sq - q2), rel_tol=1e-12, abs_tol=1e-12)
    g = (q2 * s22) / (mu2 ** 2) if mu2 != 0 else math.inf
    if A != 0 and disc >= 0:
        r1 = (-B - math.sqrt(disc)) / A
        r2 = (-B + math.sqrt(disc)) / A
        roots = (min(r1, r2), max(r1, r2))
        if mu2 != 0:
            rho = mu1 / mu2
            centre = rho + (g / (1 - g)) * (rho - s12 / s22)
            rad = s11 - 2 * rho * s12 + (rho ** 2) * s22 - g * (s11 - (s12 ** 2) / s22)
            hw = (crit / ((1 - g) * abs(mu2))) * math.sqrt(rad)
            g_roots = (min(centre - hw, centre + hw), max(centre - hw, centre + hw))
            assert math.isclose(roots[0], g_roots[0], rel_tol=1e-12, abs_tol=1e-12)
            assert math.isclose(roots[1], g_roots[1], rel_tol=1e-12, abs_tol=1e-12)
    else:
        roots = None
    return A, B, C, disc, g, w0_sq, roots


# ---------- 1. Motivating example (three reference-standard precision regimes) ----------
z = F(49, 25)  # 1.96
mu1_m, s1_m = F(49, 5), F(3, 2)  # 9.8, 1.5
mu2_m = F(49, 10)                # 4.9
assert mu1_m / mu2_m == 2

# Regime 1: sigma2 = 0.5
s2_1 = F(1, 2)
ci2_1 = (mu2_m - z * s2_1, mu2_m + z * s2_1)
assert ci2_1 == (F(98, 25), F(147, 25))  # [3.92, 5.88]
assert float(ci2_1[0]) == 3.92 and float(ci2_1[1]) == 5.88
g_m1 = (z * s2_1 / mu2_m) ** 2
assert g_m1 == F(1, 25) and float(g_m1) == 0.04
_, _, _, _, _, _, r_m1 = fieller_quadratic(float(mu1_m), float(mu2_m), float(s1_m ** 2), 0.0, float(s2_1 ** 2), float(z))
assert r_m1 is not None
assert round(r_m1[0], 2) == 1.34 and round(r_m1[1], 2) == 2.82
se_d_m1 = math.sqrt(float(s1_m ** 2 + 4 * s2_1 ** 2)) / float(mu2_m)
assert round(2 - 1.96 * se_d_m1, 2) == 1.28 and round(2 + 1.96 * se_d_m1, 2) == 2.72

# Regime 2: sigma2 = 2.0 (exact Pythagorean rational roots [1, 91/9]!)
s2_2 = F(2, 1)
ci2_2 = (mu2_m - z * s2_2, mu2_m + z * s2_2)
assert ci2_2 == (F(49, 50), F(441, 50))  # [0.98, 8.82]
assert float(ci2_2[0]) == 0.98 and float(ci2_2[1]) == 8.82
g_m2 = (z * s2_2 / mu2_m) ** 2
assert g_m2 == F(16, 25) and float(g_m2) == 0.64
rad_m2 = (1 - g_m2) * s1_m ** 2 + 4 * s2_2 ** 2
assert rad_m2 == F(1681, 100) == F(41, 10) ** 2
hw_num = (z / mu2_m) * F(41, 10)
assert hw_num == F(41, 25)  # 1.64
r_m2_exact = ((2 - hw_num) / (1 - g_m2), (2 + hw_num) / (1 - g_m2))
assert r_m2_exact == (F(1, 1), F(91, 9))
assert round(float(r_m2_exact[0]), 2) == 1.00 and round(float(r_m2_exact[1]), 2) == 10.11
assert (mu1_m - 1 * mu2_m) / F(5, 2) == z  # Z(1) = 4.9 / 2.5 = 1.96
z_at_half = float(mu1_m - F(1, 2) * mu2_m) / math.sqrt(float(s1_m ** 2 + F(1, 4) * s2_2 ** 2))
z_at_eight = float(mu1_m - 8 * mu2_m) / math.sqrt(float(s1_m ** 2 + 64 * s2_2 ** 2))
assert round(z_at_half, 2) == 4.08 and round(z_at_eight, 2) == -1.83
se_d_m2 = math.sqrt(float(s1_m ** 2 + 4 * s2_2 ** 2)) / float(mu2_m)
assert round(2 - 1.96 * se_d_m2, 2) == 0.29 and round(2 + 1.96 * se_d_m2, 2) == 3.71

# Regime 3: sigma2 = 3.0 (exclusive unbounded rays)
s2_3 = F(3, 1)
ci2_3 = (mu2_m - z * s2_3, mu2_m + z * s2_3)
assert ci2_3 == (F(-49, 50), F(539, 50))  # [-0.98, 10.78]
g_m3 = (z * s2_3 / mu2_m) ** 2
assert g_m3 == F(36, 25) and float(g_m3) == 1.44
A_m3, _, _, disc_m3, _, _, r_m3 = fieller_quadratic(float(mu1_m), float(mu2_m), float(s1_m ** 2), 0.0, float(s2_3 ** 2), float(z))
assert A_m3 < 0 and disc_m3 > 0 and r_m3 is not None
assert round(r_m3[0], 2) == -9.92 and round(r_m3[1], 2) == 0.83
se_d_m3 = math.sqrt(float(s1_m ** 2 + 4 * s2_3 ** 2)) / float(mu2_m)
assert round(2 - 1.96 * se_d_m3, 2) == -0.47 and round(2 + 1.96 * se_d_m3, 2) == 4.47


# ---------- 2. Controlled calibration algebraic identity ----------
for m_cal, n_cal, xb, sxx, x0 in [(1, 12, F(2), F(20), F(7, 2)), (3, 8, F(5, 2), F(35, 2), F(4))]:
    v11_c = F(1, m_cal) + F(1, n_cal) + xb ** 2 / sxx
    v12_c = xb / sxx
    v22_c = F(1, 1) / sxx
    quad_form = v11_c - 2 * x0 * v12_c + (x0 ** 2) * v22_c
    completed_sq = F(1, m_cal) + F(1, n_cal) + (x0 - xb) ** 2 / sxx
    assert quad_form == completed_sq
    assert v11_c - (v12_c ** 2) / v22_c == F(1, m_cal) + F(1, n_cal)


# ---------- 3. Worked example (n=12, nu=10, correlated estimates) ----------
nu = 10
t_star = float(stats.t.ppf(0.975, nu))
assert round(t_star, 6) == 2.228139
assert round(t_star ** 2, 6) == 4.964603

v11_w = F(1, 12) + F(4, 20)
v12_w = F(2, 20)
v22_w = F(1, 20)
assert v11_w == F(17, 60) and v12_w == F(1, 10) and v22_w == F(1, 20)
s2_w = F(6, 5)
sig11_w, sig12_w, sig22_w = s2_w * v11_w, s2_w * v12_w, s2_w * v22_w
assert sig11_w == F(17, 50) and sig12_w == F(3, 25) and sig22_w == F(3, 50)
assert sig11_w * sig22_w - sig12_w ** 2 == F(3, 500)  # 0.006

# Part 1: mu1=3.0, mu2=1.0 -> bounded interval [2.28, 4.57]
A1, B1, C1, disc1, g1, _, r_w1 = fieller_quadratic(3.0, 1.0, float(sig11_w), float(sig12_w), float(sig22_w), t_star)
assert round(g1, 6) == 0.297876
assert round(A1, 6) == 0.702124 and round(B1, 6) == -2.404248 and round(C1, 6) == 7.312035
assert round(disc1, 6) == 0.646453 and round(math.sqrt(disc1), 6) == 0.804023
assert r_w1 is not None
assert round(r_w1[0], 2) == 2.28 and round(r_w1[1], 2) == 4.57
assert round(3.0 + (g1 / (1 - g1)) * (3.0 - 2.0), 3) == 3.424
var_d_w1 = sig11_w - 2 * 3 * sig12_w + 9 * sig22_w
assert var_d_w1 == F(4, 25)  # SE = 0.40 exact!
se_d_w1 = math.sqrt(float(var_d_w1))
assert math.isclose(se_d_w1, 0.40, abs_tol=1e-15)
assert round(3.0 - t_star * se_d_w1, 2) == 2.11 and round(3.0 + t_star * se_d_w1, 2) == 3.89
se_nocov_w1 = math.sqrt(float(sig11_w + 9 * sig22_w))
assert round(se_nocov_w1, 4) == 0.9381
assert round(3.0 - t_star * se_nocov_w1, 2) == 0.91 and round(3.0 + t_star * se_nocov_w1, 2) == 5.09

# Part 2: mu1=1.5, mu2=0.4 -> exclusive unbounded (-inf, -2.05] U [1.99, inf)
A2, B2, C2, disc2, g2, w0_2, r_w2 = fieller_quadratic(1.5, 0.4, float(sig11_w), float(sig12_w), float(sig22_w), t_star)
assert round(g2, 6) == 1.861726 and A2 < 0 and disc2 > 0
w0_2_exact = (F(3, 2) ** 2 * sig22_w - 2 * F(3, 2) * F(2, 5) * sig12_w + F(2, 5) ** 2 * sig11_w) / F(3, 500)
assert w0_2_exact == F(227, 30) and math.isclose(w0_2, float(w0_2_exact), rel_tol=1e-12)
assert round(A2, 6) == -0.137876 and round(B2, 6) == -0.004248 and round(C2, 6) == 0.562035
assert round(disc2, 6) == 0.077509
assert r_w2 is not None
assert round(r_w2[0], 2) == -2.05 and round(r_w2[1], 2) == 1.99

# Part 3: mu1=0.5, mu2=0.2 -> entire real line R
A3, _, _, disc3, _, w0_3, r_w3 = fieller_quadratic(0.5, 0.2, float(sig11_w), float(sig12_w), float(sig22_w), t_star)
w0_3_exact = (F(1, 2) ** 2 * sig22_w - 2 * F(1, 2) * F(1, 5) * sig12_w + F(1, 5) ** 2 * sig11_w) / F(3, 500)
assert w0_3_exact == F(23, 30) and math.isclose(w0_3, float(w0_3_exact), rel_tol=1e-12)
assert round(A3, 6) == -0.257876 and round(disc3, 6) == -0.125047 and r_w3 is None


# ---------- 4. Your turn (ICER & Net Monetary Benefit equivalence) ----------
yt_c, yt_e = F(49, 10), F(49, 50)
yt_s11, yt_s12, yt_s22 = F(9, 4), F(3, 20), F(1, 16)
assert yt_c / yt_e == 5
yt_g = (z ** 2 * yt_s22) / (yt_e ** 2)
assert yt_g == F(1, 4) and float(yt_g) == 0.25
yt_A = yt_e ** 2 - z ** 2 * yt_s22
yt_B = -(yt_c * yt_e - z ** 2 * yt_s12)
yt_C = yt_c ** 2 - z ** 2 * yt_s11
assert float(yt_A) == 0.7203 and round(float(yt_B), 5) == -4.22576 and round(float(yt_C), 4) == 15.3664
_, _, _, yt_disc, _, _, yt_r = fieller_quadratic(float(yt_c), float(yt_e), float(yt_s11), float(yt_s12), float(yt_s22), 1.96)
assert round(yt_disc, 6) == 6.788630 and round(math.sqrt(yt_disc), 6) == 2.605500
assert yt_r is not None
assert round(yt_r[0], 2) == 2.25 and round(yt_r[1], 2) == 9.48
yt_se_d = math.sqrt(float(yt_s11 - 2 * 5 * yt_s12 + 25 * yt_s22)) / float(yt_e)
assert round(yt_se_d, 6) == 1.551725
assert round(5 - 1.96 * yt_se_d, 2) == 1.96 and round(5 + 1.96 * yt_se_d, 2) == 8.04

for lam, exp_nmb, exp_se, exp_lo, exp_hi in [
    (9, 3.92, 2.1477, -0.29, 8.13),
    (10, 4.90, 2.3452, 0.30, 9.50),
]:
    nmb = float(lam * yt_e - yt_c)
    se_nmb = math.sqrt(float(lam ** 2 * yt_s22 - 2 * lam * yt_s12 + yt_s11))
    assert round(nmb, 2) == exp_nmb and round(se_nmb, 4) == exp_se
    assert round(nmb - 1.96 * se_nmb, 2) == exp_lo and round(nmb + 1.96 * se_nmb, 2) == exp_hi


# ---------- 5. Common misconceptions (exact Gaussian coverage integrals) ----------
z_exact = float(stats.norm.ppf(0.975))


def exact_delta_cov(mu1_t: float, mu2_t: float, sig1: float, sig2: float) -> float:
    rho_t = mu1_t / mu2_t

    def cond_prob(x2: float) -> float:
        a = x2 ** 2 - z_exact ** 2 * sig2 ** 2
        b = -2 * rho_t * (x2 ** 3)
        c = (rho_t ** 2) * (x2 ** 4) - z_exact ** 2 * (x2 ** 2) * (sig1 ** 2)
        d = b ** 2 - 4 * a * c
        if a > 0:
            if d <= 0:
                return 0.0
            lo, hi = (-b - math.sqrt(d)) / (2 * a), (-b + math.sqrt(d)) / (2 * a)
            return float(stats.norm.cdf(hi, mu1_t, sig1) - stats.norm.cdf(lo, mu1_t, sig1))
        if a < 0:
            if d <= 0:
                return 1.0
            r1, r2 = (-b - math.sqrt(d)) / (2 * a), (-b + math.sqrt(d)) / (2 * a)
            lo, hi = min(r1, r2), max(r1, r2)
            return float(stats.norm.cdf(lo, mu1_t, sig1) + 1.0 - stats.norm.cdf(hi, mu1_t, sig1))
        return 0.0

    val, _ = integrate.quad(
        lambda x2: cond_prob(x2) * stats.norm.pdf(x2, mu2_t, sig2),
        mu2_t - 12 * sig2,
        mu2_t + 12 * sig2,
        limit=200,
    )
    return val


def exact_cond_fieller_cov(mu1_t: float, mu2_t: float, sig1: float, sig2: float) -> float:
    rho_t = mu1_t / mu2_t
    sd_d = math.sqrt(sig1 ** 2 + rho_t ** 2 * sig2 ** 2)

    def integrand(x2: float) -> float:
        lo, hi = rho_t * x2 - z_exact * sd_d, rho_t * x2 + z_exact * sd_d
        return float((stats.norm.cdf(hi, mu1_t, sig1) - stats.norm.cdf(lo, mu1_t, sig1)) * stats.norm.pdf(x2, mu2_t, sig2))

    p1, _ = integrate.quad(integrand, z_exact * sig2, mu2_t + 14 * sig2, limit=200)
    p2, _ = integrate.quad(integrand, mu2_t - 14 * sig2, -z_exact * sig2, limit=200)
    p_bound = float(stats.norm.cdf(-z_exact - mu2_t / sig2) + 1.0 - stats.norm.cdf(z_exact - mu2_t / sig2))
    return (p1 + p2) / p_bound


for s2_val, expected_dcov in [(0.25, 0.9435), (0.50, 0.8996), (1.00, 0.8193), (2.00, 0.6781)]:
    assert round(exact_delta_cov(2.0, 1.0, 0.5, s2_val), 4) == expected_dcov

for s2_val, expected_ccov in [(1.0, 0.8440), (2.0, 0.5961), (5.0, 0.2602)]:
    assert round(exact_cond_fieller_cov(2.0, 1.0, 0.5, s2_val), 4) == expected_ccov


# ---------- 6. Check yourself Q1, Q2, Q3 ----------
A_q1, B_q1, C_q1, disc_q1, g_q1, _, r_q1 = fieller_quadratic(9.8, 2.45, 6.25, 0.0, 6.25, 1.96)
assert math.isclose(g_q1, 4.0) and round(A_q1, 4) == -18.0075 and round(B_q1, 2) == -24.01 and round(C_q1, 2) == 72.03
assert round(disc_q1, 6) == 1873.560325 and round(math.sqrt(disc_q1), 6) == 43.284643
assert r_q1 is not None and round(r_q1[0], 2) == -3.74 and round(r_q1[1], 2) == 1.07

m1_q2, s1_q2 = F(49, 5), F(3, 2)
m2_q2, s2_q2 = F(98, 25), F(2, 1)
assert (z * s2_q2 / m2_q2) ** 2 == 1
A_q2 = m2_q2 ** 2 - z ** 2 * s2_q2 ** 2
B_q2 = -(m1_q2 * m2_q2)
C_q2 = m1_q2 ** 2 - z ** 2 * s1_q2 ** 2
assert A_q2 == 0 and 2 * B_q2 == F(-9604, 125) and C_q2 == F(218491, 2500)
half_line_bound = -C_q2 / (2 * B_q2)
assert half_line_bound == F(91, 80) and float(half_line_bound) == 1.1375

A_q3, B_q3, C_q3, disc_q3, g_q3, _, r_q3 = fieller_quadratic(8.0, 2.0, 1.0, 0.0, 0.25, 1.96)
assert F(196, 100) ** 2 * F(1, 4) / 4 == F(2401, 10000)
assert round(g_q3, 4) == 0.2401 and round(A_q3, 4) == 3.0396 and B_q3 == -16.0 and round(C_q3, 4) == 60.1584
assert round(disc_q3, 6) == 73.142527 and round(math.sqrt(disc_q3), 6) == 8.552340
assert r_q3 is not None and round(r_q3[0], 2) == 2.45 and round(r_q3[1], 2) == 8.08


# ---------- 7. Pin & hygiene checks against source (and built article if present) ----------
pins = [
    "[1.00,\\, 10.11]",
    "(-\\infty,\\, -9.92] \\cup [0.83,\\, \\infty)",
    "[2.28,\\, 4.57]",
    "(-\\infty,\\, -2.05] \\cup [1.99,\\, \\infty)",
    "[2.25,\\, 9.48]",
    "0.8996",
    "0.6781",
    "0.5961",
    "[1.1375,\\, \\infty)",
    "[2.45,\\, 8.08]",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

visible_prose = re.sub(r"(?ms)^::: \{\.callout-tip.*?^:::\s*", "", src_text)
for secret in ("9.48", "8.04", "-0.29", "8.13", "2.605500"):
    assert secret not in visible_prose, f"Your turn answer leaked in visible prose: {secret}"

assert re.search(r"\(\d{4}[a-z]?\)", src_text) is None, "Found prohibited (YYYY) parenthetical year in prose"
for answer_block in re.findall(r"(?ms)^::: \{\.callout-tip.*?^:::", src_text):
    assert "{{cite:" not in answer_block, "Found prohibited citation inside hidden Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Fieller confidence sets" in built_text
    assert "## References {#references}" in built_text

print("PASS: all fieller-confidence-sets calculations, hygiene checks, and article pins verified.")
