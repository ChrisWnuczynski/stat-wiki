"""Recompute every numerical claim in research/content/dunnett-s-test.md
from exact rational arithmetic (fractions.Fraction) and exact numerical
integration of the equicorrelated multivariate t distribution, and verify
literal string pins and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path
import re

from scipy import integrate, optimize, stats

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "dunnett-s-test.md"
BUILT_QMD = ROOT / "articles" / "dunnett-s-test.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


# ---------- 1. Exact two-sided equicorrelated multivariate t CDF ----------
def dunnett_two_sided_cdf(c: float, m: int, df: int, rho: float) -> float:
    """Exact P(max_{1<=i<=m} |T_i| <= c) for equicorrelated multivariate t(df, rho)."""
    s_rho = math.sqrt(rho)
    s_1mrho = math.sqrt(1.0 - rho)
    norm_cdf = stats.norm.cdf
    norm_pdf = stats.norm.pdf
    chi_pdf = stats.chi.pdf

    def inner(z: float, u: float) -> float:
        a = (c * u / math.sqrt(df) + s_rho * z) / s_1mrho
        b = (-c * u / math.sqrt(df) + s_rho * z) / s_1mrho
        return ((norm_cdf(a) - norm_cdf(b)) ** m) * norm_pdf(z)

    def outer(u: float) -> float:
        val, _ = integrate.quad(inner, -8.5, 8.5, args=(u,), epsabs=1e-10, epsrel=1e-9)
        return val * chi_pdf(u, df)

    total, _ = integrate.quad(outer, 0.0, 14.0, epsabs=1e-9, epsrel=1e-8)
    return total


d_crit = optimize.brentq(lambda c: dunnett_two_sided_cdf(c, 3, 20, 0.5) - 0.95, 2.0, 3.0)
assert round(d_crit, 2) == 2.54, f"Unexpected Dunnett critical value: {d_crit}"

# Compare with unadjusted t, Bonferroni (m=3), and Tukey HSD (k=4, df=20)
t_unadj = stats.t.ppf(0.975, df=20)
t_bonf = stats.t.ppf(1.0 - 0.05 / 6.0, df=20)
q_tukey_t = stats.studentized_range.ppf(0.95, 4, 20) / math.sqrt(2.0)

assert round(t_unadj, 2) == 2.09
assert round(t_bonf, 2) == 2.61
assert round(q_tukey_t, 2) == 2.80
assert t_unadj < d_crit < t_bonf < q_tukey_t

# ---------- 2. Worked example (m=3, n_i=n_0=6, N=24, df=20, SSE=240) ----------
n0, n1, m_ex = 6, 6, 3
N_ex = n0 + m_ex * n1
df_ex = N_ex - (m_ex + 1)
assert N_ex == 24 and df_ex == 20

mse = F(240, 20)
assert mse == 12
se_sq = mse * (F(1, n1) + F(1, n0))
assert se_sq == 4
se = F(2)
rho_ex = F(n1, n1 + n0)
assert rho_ex == F(1, 2)

y0 = F(10)
means = [F(13), F(76, 5), F(18)]  # 13.0, 15.2, 18.0
diffs = [y - y0 for y in means]
assert diffs == [F(3), F(26, 5), F(8)]
t_stats = [d / se for d in diffs]
assert t_stats == [F(3, 2), F(13, 5), F(4)]

# Dose 2 (t_2 = 2.60) sits strictly between Dunnett (2.54) and Bonferroni (2.61)
assert float(t_stats[0]) < d_crit
assert d_crit < float(t_stats[1]) < t_bonf < q_tukey_t
assert float(t_stats[2]) > q_tukey_t

# 95% Dunnett simultaneous CIs using d = 2.54 -> half-width = 5.08
hw = F(254, 100) * se
assert hw == F(127, 25) and float(hw) == 5.08
cis = [(d - hw, d + hw) for d in diffs]
assert cis[0] == (F(-52, 25), F(202, 25))  # [-2.08, 8.08]
assert cis[1] == (F(3, 25), F(257, 25))    # [0.12, 10.28]
assert cis[2] == (F(73, 25), F(327, 25))   # [2.92, 13.08]

# ---------- 3. Your turn: square-root allocation (m=4, N=60) ----------
m_yt, N_yt = 4, 60
eq_n = N_yt // (m_yt + 1)
assert eq_n == 12
vf_eq = F(1, eq_n) + F(1, eq_n)
rho_eq = F(eq_n, eq_n + eq_n)
assert vf_eq == F(1, 6) and rho_eq == F(1, 2)

# Optimal n0 / n = sqrt(4) = 2 -> n0 + 4n = 6n = 60 -> n = 10, n0 = 20
opt_n = 10
opt_n0 = 20
assert opt_n0 + m_yt * opt_n == N_yt and opt_n0 == 2 * opt_n
vf_opt = F(1, opt_n) + F(1, opt_n0)
rho_opt = F(opt_n, opt_n + opt_n0)
assert vf_opt == F(3, 20) and rho_opt == F(1, 3)
assert vf_opt / vf_eq == F(9, 10)  # exact 10% reduction

# ---------- 4. Check yourself Q1 (m=5, n_i=n_0=8) ----------
assert 6 * 8 == 48 and 48 - 6 == 42 and F(8, 16) == F(1, 2)

# ---------- 5. Literal pins & editorial hygiene ----------
pins = [
    "2.54",
    "2.61",
    "2.80",
    "5.08",
    "[-2.08,\\; 8.08]",
    "[0.12,\\; 10.28]",
    "[2.92,\\; 13.08]",
    "\\frac{3}{20} = 0.15",
    "10\\%",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"
assert "textbook" not in src_text.lower(), "Found forbidden word 'textbook'"

for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Dunnett" in built_text
    assert "## References {#references}" in built_text

print(
    f"PASS: all dunnett-s-test calculations, exact multivariate-t critical value "
    f"(d={d_crit:.4f}, bonf={t_bonf:.4f}, tukey={q_tukey_t:.4f}), and hygiene pins verified."
)
