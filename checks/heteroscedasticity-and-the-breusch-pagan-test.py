"""Verification checks for heteroscedasticity-and-the-breusch-pagan-test.md (STA-260)."""

from __future__ import annotations

from fractions import Fraction
import math
from pathlib import Path
import re

from scipy.stats import chi2

ARTICLE = (
    Path(__file__).resolve().parent.parent
    / "research"
    / "content"
    / "heteroscedasticity-and-the-breusch-pagan-test.md"
)


def verify_worked_example() -> None:
    xs = [1, 1, 2, 2, 3, 3, 4, 4]
    ys = [16, 14, 22, 18, 28, 22, 34, 26]
    n = len(xs)
    assert n == 8

    x_bar = Fraction(sum(xs), n)
    y_bar = Fraction(sum(ys), n)
    assert x_bar == Fraction(5, 2)
    assert y_bar == Fraction(45, 2)

    sxx = sum((Fraction(x) - x_bar) ** 2 for x in xs)
    sxy = sum((Fraction(x) - x_bar) * (Fraction(y) - y_bar) for x, y in zip(xs, ys))
    assert sxx == 10
    assert sxy == 50

    b1 = sxy / sxx
    b0 = y_bar - b1 * x_bar
    assert b1 == 5 and b0 == 10

    es = [Fraction(y) - (b0 + b1 * x) for x, y in zip(xs, ys)]
    assert es == [1, -1, 2, -2, 3, -3, 4, -4]
    assert sum(es) == 0
    assert sum((Fraction(x) - x_bar) * e for x, e in zip(xs, es)) == 0

    us = [e * e for e in es]
    rss = sum(us)
    assert rss == 60
    sigma2_mle = rss / n
    s2 = rss / (n - 2)
    assert sigma2_mle == Fraction(15, 2)
    assert s2 == 10

    u_bar = sigma2_mle
    tss_u = sum((u - u_bar) ** 2 for u in us)
    sxu = sum((Fraction(x) - x_bar) * (u - u_bar) for x, u in zip(xs, us))
    assert tss_u == 258
    assert sxu == 50

    g1 = sxu / sxx
    g0 = u_bar - g1 * x_bar
    assert g1 == 5 and g0 == -5

    ess_u = g1 * g1 * sxx
    assert ess_u == 250
    r2_aux = ess_u / tss_u
    assert r2_aux == Fraction(125, 129)

    lm_k = n * r2_aux
    assert lm_k == Fraction(1000, 129)
    assert abs(float(lm_k) - 7.7519) < 1e-4

    p_k = float(chi2.sf(float(lm_k), df=1))
    assert abs(p_k - 0.0054) < 1e-4

    bp_orig = ess_u / (2 * sigma2_mle * sigma2_mle)
    assert bp_orig == Fraction(20, 9)
    assert abs(float(bp_orig) - 2.2222) < 1e-4

    p_orig = float(chi2.sf(float(bp_orig), df=1))
    assert abs(p_orig - 0.1360) < 1e-4

    v_hat = tss_u / n
    assert v_hat == Fraction(129, 4)  # 32.25
    kurt_hat = (sum(u * u for u in us) / n) / (sigma2_mle ** 2)
    assert kurt_hat == Fraction(118, 75)
    assert bp_orig / lm_k == v_hat / (2 * sigma2_mle ** 2) == (kurt_hat - 1) / 2

    # Classical OLS vs HC0 and HC1 for slope
    var_ols = s2 / sxx
    assert var_ols == 1
    hc0_num = sum((Fraction(x) - x_bar) ** 2 * u for x, u in zip(xs, us))
    assert hc0_num == 83
    var_hc0 = hc0_num / (sxx ** 2)
    assert var_hc0 == Fraction(83, 100)
    assert abs(math.sqrt(float(var_hc0)) - 0.911) < 1e-3
    var_hc1 = Fraction(n, n - 2) * var_hc0
    assert var_hc1 == Fraction(83, 75)
    assert abs(math.sqrt(float(var_hc1)) - 1.052) < 1e-3


def verify_exercises() -> None:
    # Exercise 1
    n, rss, tss_u = 60, 120, 600
    r2_aux = Fraction(15, 100)
    sigma2 = Fraction(rss, n)
    assert sigma2 == 2
    lm_k = n * r2_aux
    assert lm_k == 9
    p_k = math.exp(-float(lm_k) / 2)
    assert abs(p_k - float(chi2.sf(9.0, df=2))) < 1e-12
    assert abs(p_k - 0.0111) < 1e-4
    assert abs(2 * math.log(20) - 5.9915) < 1e-4

    ess_u = r2_aux * tss_u
    assert ess_u == 90
    bp_orig = ess_u / (2 * sigma2 ** 2)
    assert bp_orig == Fraction(45, 4)  # 11.25
    p_orig = math.exp(-float(bp_orig) / 2)
    assert abs(p_orig - 0.0036) < 1e-4
    v_hat = Fraction(tss_u, n)
    assert v_hat == 10
    assert bp_orig / lm_k == Fraction(5, 4)

    # Exercise 2
    xs = [1, 1, 3, 3]
    s2 = sum(x ** 2 for x in xs)
    s4 = sum(x ** 4 for x in xs)
    assert s2 == 20 and s4 == 164
    var_ols_coeff = Fraction(s4, s2 ** 2)
    var_wls_coeff = Fraction(1, len(xs))
    assert var_ols_coeff == Fraction(41, 100)
    assert var_wls_coeff == Fraction(1, 4)
    assert var_ols_coeff / var_wls_coeff == Fraction(41, 25)


def verify_article_hygiene() -> None:
    text = ARTICLE.read_text(encoding="utf-8")
    assert "textbook" not in text.lower(), "Forbidden word 'textbook' found"
    assert "\\mathbb{E}" not in text, "Use \\E instead of \\mathbb{E}"
    assert "\\P" not in text, "Use \\mathbb{P} instead of \\P"

    # Lead context must contain no '$' math delimiters
    m = re.search(r"## Lead context\s+(.*?)(?=\n## )", text, re.S)
    assert m, "Missing Lead context section"
    assert "$" not in m.group(1), "Lead context must not contain '$' math delimiters"

    # At least 5 citations from at least 2 distinct sources, none inside Answer callouts
    cites = re.findall(r"\{\{cite:([^}]+)\}\}", text)
    assert len(cites) >= 5, f"Expected >=5 citations, found {len(cites)}"
    assert len(set(cites)) >= 2, f"Expected >=2 distinct sources, found {set(cites)}"

    for ans in re.findall(r'::: \{\.callout-note collapse="true" title="Answer"\}(.*?):::', text, re.S):
        assert "{{cite:" not in ans, "No {{cite:...}} allowed inside collapsed Answer callouts"


if __name__ == "__main__":
    verify_worked_example()
    verify_exercises()
    verify_article_hygiene()
    print("STA-260 checks passed!")
