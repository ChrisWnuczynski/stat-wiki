"""Verification script for Cohen's d (STA-258)."""

from fractions import Fraction
import math
from pathlib import Path
import re


def phi(z: float) -> float:
    """Standard normal CDF."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def hedges_j_exact(df: int) -> float:
    """Exact Hedges small-sample bias-correction factor J(df)."""
    return math.exp(
        math.lgamma(df / 2.0)
        - 0.5 * math.log(df / 2.0)
        - math.lgamma((df - 1) / 2.0)
    )


def hedges_j_approx(df: int) -> Fraction:
    """Hedges rational approximation 1 - 3 / (4*df - 1)."""
    return Fraction(1) - Fraction(3, 4 * df - 1)


def verify_worked_example() -> None:
    n1, n2 = 22, 20
    df = n1 + n2 - 2
    assert df == 40

    mean1, mean2 = Fraction(78), Fraction(70)
    s1, s2 = Fraction(9), Fraction(11)
    sp_sq = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df
    assert sp_sq == Fraction(100), f"Expected sp_sq=100, got {sp_sq}"
    sp = Fraction(10)

    d_s = (mean1 - mean2) / sp
    assert d_s == Fraction(4, 5), f"Expected d_s=0.80, got {d_s}"

    # Verify t-statistic identity
    t_stat = float(d_s) / math.sqrt(1.0 / n1 + 1.0 / n2)
    assert abs(t_stat - 2.5894) < 1e-4, f"Unexpected t_stat: {t_stat}"
    assert abs(t_stat * math.sqrt(1.0 / n1 + 1.0 / n2) - 0.80) < 1e-12

    # Hedges' g
    j_exact = hedges_j_exact(df)
    j_approx = hedges_j_approx(df)
    assert j_approx == Fraction(52, 53)
    assert abs(j_exact - 0.98111) < 5e-5, f"Unexpected j_exact: {j_exact}"
    assert abs(float(j_approx) - 0.98113) < 1e-5
    g_exact = j_exact * float(d_s)
    assert abs(g_exact - 0.785) < 5e-4

    # Glass's Delta
    glass_delta = (mean1 - mean2) / s2
    assert glass_delta == Fraction(8, 11)
    assert abs(float(glass_delta) - 0.727) < 5e-4

    # Hedges asymptotic variance and approximate 95% CI
    var_d = Fraction(n1 + n2, n1 * n2) + (d_s * d_s) / (2 * (n1 + n2))
    assert var_d == Fraction(21, 220) + Fraction(4, 525)
    se_d = math.sqrt(float(var_d))
    assert abs(float(var_d) - 0.10307) < 1e-5
    assert abs(se_d - 0.3211) < 1e-4
    ci_lo = float(d_s) - 1.96 * se_d
    ci_hi = float(d_s) + 1.96 * se_d
    assert abs(ci_lo - 0.171) < 1e-3
    assert abs(ci_hi - 1.429) < 1e-3

    # Distributional translations at d = 0.2, 0.5, 0.8
    for d_val, u3_exp, ovl_exp, cles_exp in [
        (0.2, 0.579, 0.920, 0.556),
        (0.5, 0.691, 0.803, 0.638),
        (0.8, 0.788, 0.689, 0.714),
    ]:
        assert abs(phi(d_val) - u3_exp) < 1e-3
        assert abs(2.0 * phi(-d_val / 2.0) - ovl_exp) < 1e-3
        assert abs(phi(d_val / math.sqrt(2.0)) - cles_exp) < 1e-3


def verify_exercises() -> None:
    # Exercise 1: t -> d_s -> Hedges' g
    t1 = Fraction(24, 10)
    n1, n2 = 8, 8
    df1 = n1 + n2 - 2
    assert df1 == 14
    d_s1 = t1 * Fraction(1, 2)
    assert d_s1 == Fraction(6, 5)
    j1_approx = hedges_j_approx(df1)
    assert j1_approx == Fraction(52, 55)
    assert abs(float(j1_approx) - 0.9455) < 1e-4
    j1_exact = hedges_j_exact(df1)
    assert abs(j1_exact - 0.9453) < 1e-4
    assert abs(float(j1_approx * d_s1) - 1.135) < 1e-3
    assert abs(j1_exact * float(d_s1) - 1.134) < 1e-3

    # Exercise 2: paired d_z vs d_av
    s_pre = Fraction(10)
    s_post = Fraction(10)
    r = Fraction(82, 100)
    s_d_sq = s_pre * s_pre + s_post * s_post - 2 * r * s_pre * s_post
    assert s_d_sq == Fraction(36)
    s_d = Fraction(6)
    mean_diff = Fraction(6)
    d_z = mean_diff / s_d
    d_av = mean_diff / ((s_pre + s_post) / 2)
    assert d_z == Fraction(1)
    assert d_av == Fraction(3, 5)
    assert abs(float(d_z) * math.sqrt(2.0 * (1.0 - float(r))) - float(d_av)) < 1e-12

    # Exercise 3: Glass's Delta vs pooled d_s
    diff3 = Fraction(6)
    s1_3, s2_3 = Fraction(12), Fraction(5)
    delta3 = diff3 / s2_3
    assert delta3 == Fraction(6, 5)
    sp3 = math.sqrt((144 + 25) / 2.0)
    assert abs(sp3 - 9.1924) < 1e-4
    d_s3 = float(diff3) / sp3
    assert abs(d_s3 - 0.653) < 1e-3


def verify_article_hygiene() -> None:
    md = Path("research/content/cohen-s-d.md").read_text(encoding="utf-8")
    assert "textbook" not in md.lower(), "Forbidden word 'textbook' found"
    assert "\\mathbb{E}" not in md, "Use \\E[...] macro instead of \\mathbb{E}"

    # Verify Lead context has no math delimiters
    m_lead = re.search(r"## Lead context\n(.*?)\n## ", md, flags=re.S)
    assert m_lead is not None, "Missing Lead context section"
    assert "$" not in m_lead.group(1), "Math delimiter '$' found in Lead context"

    # Verify no {{cite:...}} inside Answer callouts
    for m_ans in re.finditer(
        r'::: \{\.callout-tip collapse="true"\}\n(.*?)\n:::', md, flags=re.S
    ):
        assert "{{cite:" not in m_ans.group(1), "Citation token inside Answer callout"

    # Verify all four expected citation keys appear in prose
    for key in ("cohen1992", "hedges1981", "glass1976", "lakens2013"):
        assert f"{{{{cite:{key}}}}}" in md, f"Missing citation {{{{cite:{key}}}}}"


if __name__ == "__main__":
    verify_worked_example()
    verify_exercises()
    verify_article_hygiene()
    print("OK: cohen-s-d verified")
