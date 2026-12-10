"""Verification checks for durbin-watson-test.md (STA-69)."""

from fractions import Fraction
import math
from pathlib import Path
import re


ARTICLE_PATH = Path("research/content/durbin-watson-test.md")


def check_worked_example() -> None:
    t_vals = [1, 2, 3, 4, 5, 6, 7, 8]
    y_vals = [15, 16, 15, 14, 16, 21, 26, 29]
    n = len(t_vals)
    assert n == 8

    t_bar = Fraction(sum(t_vals), n)
    y_bar = Fraction(sum(y_vals), n)
    assert t_bar == Fraction(9, 2)
    assert y_bar == 19

    s_tt = sum((Fraction(t) - t_bar) ** 2 for t in t_vals)
    s_ty = sum((Fraction(t) - t_bar) * (Fraction(y) - y_bar) for t, y in zip(t_vals, y_vals))
    assert s_tt == 42
    assert s_ty == 84

    beta1 = s_ty / s_tt
    beta0 = y_bar - beta1 * t_bar
    assert beta1 == 2 and beta0 == 10

    resid = [Fraction(y) - (beta0 + beta1 * t) for t, y in zip(t_vals, y_vals)]
    assert resid == [3, 2, -1, -4, -4, -1, 2, 3]
    assert sum(resid) == 0
    assert sum((Fraction(t) - t_bar) * e for t, e in zip(t_vals, resid)) == 0

    rss = sum(e ** 2 for e in resid)
    assert rss == 60

    diff_ss = sum((resid[i] - resid[i - 1]) ** 2 for i in range(1, n))
    assert diff_ss == 38

    d = diff_ss / rss
    assert d == Fraction(19, 30)
    assert round(float(d), 4) == 0.6333

    cross = sum(resid[i] * resid[i - 1] for i in range(1, n))
    assert cross == 32
    rho1 = cross / rss
    assert rho1 == Fraction(8, 15)
    assert round(float(rho1), 4) == 0.5333

    approx = 2 * (1 - rho1)
    endpoint = (resid[0] ** 2 + resid[-1] ** 2) / rss
    assert approx == Fraction(14, 15)
    assert endpoint == Fraction(3, 10)
    assert approx - endpoint == d

    # Exact null mean E[d] = tr(MA) / (n - 2) for X = [1, t]
    tr_a = 2 * (n - 1)
    assert tr_a == 14
    t_c = [Fraction(t) - t_bar for t in t_vals]
    tc_a_tc = sum((t_c[i] - t_c[i - 1]) ** 2 for i in range(1, n))
    assert tc_a_tc == 7
    tr_ma = tr_a - tc_a_tc / s_tt
    assert tr_ma == Fraction(83, 6)
    e_d = tr_ma / (n - 2)
    assert e_d == Fraction(83, 36)
    assert round(float(e_d), 4) == 2.3056


def check_exercises() -> None:
    # Exercise 1
    e1 = [Fraction(-2), Fraction(-1), Fraction(0), Fraction(1), Fraction(2)]
    assert sum(e1) == 0
    rss1 = sum(x ** 2 for x in e1)
    diff1 = sum((e1[i] - e1[i - 1]) ** 2 for i in range(1, len(e1)))
    cross1 = sum(e1[i] * e1[i - 1] for i in range(1, len(e1)))
    assert rss1 == 10 and diff1 == 4 and cross1 == 4
    d1 = diff1 / rss1
    rho1 = cross1 / rss1
    end1 = (e1[0] ** 2 + e1[-1] ** 2) / rss1
    assert d1 == Fraction(2, 5)
    assert rho1 == Fraction(2, 5)
    assert 2 * (1 - rho1) == Fraction(6, 5)
    assert end1 == Fraction(4, 5)
    assert 2 * (1 - rho1) - end1 == d1

    # Exercise 2
    d_l, d_u = Fraction(128, 100), Fraction(157, 100)
    assert Fraction(112, 100) < d_l
    assert d_l <= Fraction(144, 100) <= d_u
    assert 4 - Fraction(295, 100) == Fraction(105, 100) < d_l

    # Exercise 3 (Durbin's h-test)
    n3 = 100
    var_g = Fraction(36, 10000)
    assert n3 * var_g == Fraction(36, 100) < 1
    d3 = Fraction(168, 100)
    h3 = float(1 - d3 / 2) * math.sqrt(n3 / float(1 - n3 * var_g))
    assert math.isclose(h3, 2.0, rel_tol=0.0, abs_tol=1e-12)
    assert abs(h3) > 1.96


def check_article_hygiene() -> None:
    text = ARTICLE_PATH.read_text(encoding="utf-8")
    assert "textbook" not in text.lower(), "Banned word 'textbook' found"

    m = re.search(r"## Lead context\n(.*?)\n## ", text, re.S)
    assert m is not None, "Missing Lead context section"
    assert "$" not in m.group(1), "Math '$' found in Lead context"

    body = text.split("---", 2)[2]
    assert not re.search(r"\((?:19|20)\d{2}\)", body), "Parenthetical year found in prose"

    for block in re.findall(r'::: \{\.callout-tip collapse="true"\}(.*?):::', body, re.S):
        assert "{{cite:" not in block, "Citation found inside Answer callout"


def main() -> None:
    check_worked_example()
    check_exercises()
    check_article_hygiene()
    print("OK: durbin-watson-test checks passed")


if __name__ == "__main__":
    main()
