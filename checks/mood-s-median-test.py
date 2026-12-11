"""Verification checks for mood-s-median-test.md (STA-79)."""

from fractions import Fraction
import math
from pathlib import Path
import re
from scipy import stats


ARTICLE_PATH = Path("research/content/mood-s-median-test.md")


def check_worked_example() -> None:
    g1 = [2, 4, 5, 6, 7, 8, 9, 15]
    g2 = [3, 6, 8, 10, 11, 13, 14, 18]
    g3 = [9, 12, 14, 16, 17, 19, 21, 25]
    pooled = sorted(g1 + g2 + g3)
    assert len(pooled) == 24
    grand_med = Fraction(pooled[11] + pooled[12], 2)
    assert grand_med == Fraction(21, 2)

    a_counts = [sum(1 for v in g if v > grand_med) for g in (g1, g2, g3)]
    b_counts = [len(g) - a for g, a in zip((g1, g2, g3), a_counts)]
    assert a_counts == [1, 4, 7]
    assert b_counts == [7, 4, 1]
    assert sum(a_counts) == 12
    assert sum(b_counts) == 12

    # Exact chi-squared statistic
    chi2_exact = 4 * sum(Fraction((a - 4) ** 2, 8) for a in a_counts)
    assert chi2_exact == 9

    # Cross-check with scipy.stats.median_test
    stat, p_val, med, table = stats.median_test(g1, g2, g3, lambda_="pearson", correction=False)
    assert math.isclose(stat, 9.0, abs_tol=1e-12)
    assert math.isclose(med, 10.5, abs_tol=1e-12)
    assert table.tolist() == [[1, 4, 7], [7, 4, 1]]

    # Exact closed-form chi2_2 survival function
    p_exact = math.exp(-9.0 / 2.0)
    assert math.isclose(p_val, p_exact, abs_tol=1e-12)
    assert round(p_exact, 4) == 0.0111

    crit_05 = stats.chi2.ppf(0.95, df=2)
    assert math.isclose(crit_05, 2.0 * math.log(20.0), abs_tol=1e-12)
    assert round(crit_05, 4) == 5.9915
    assert stat > crit_05


def check_pitman_are() -> None:
    assert round(2.0 / math.pi, 4) == 0.6366
    assert round(3.0 / math.pi, 4) == 0.9549
    # Laplace: sigma^2 = 2 b^2, f(0) = 1/(2b) -> 4 sigma^2 f(0)^2 = 2
    assert Fraction(4) * Fraction(2) * Fraction(1, 4) == 2
    # Cauchy: Mood efficacy 4/pi^2 vs Wilcoxon efficacy 3/pi^2 -> 4/3
    assert round(4.0 / 3.0, 4) == 1.3333


def check_exercises() -> None:
    # Exercise 1: Exact two-sample hypergeometric p-value (N=10, A=5, n1=5, A1=5)
    assert math.comb(10, 5) == 252
    p_one = Fraction(math.comb(5, 5) * math.comb(5, 0), math.comb(10, 5))
    assert p_one == Fraction(1, 252)
    p_two = 2 * p_one
    assert p_two == Fraction(1, 126)
    assert round(float(p_two), 4) == 0.0079
    assert math.isclose(stats.hypergeom.pmf(5, 10, 5, 5), float(p_one), abs_tol=1e-12)

    chi2_ex1 = 4 * (Fraction((5 - Fraction(5, 2)) ** 2, 5) + Fraction((0 - Fraction(5, 2)) ** 2, 5))
    assert chi2_ex1 == 10

    # Exercise 3: Ties at grand median (N=20, A=8, B=12, n1=n2=10, A1=6, A2=2)
    n_tot, a_tot, b_tot = 20, 8, 12
    e_a = Fraction(10 * a_tot, n_tot)
    e_b = Fraction(10 * b_tot, n_tot)
    assert e_a == 4 and e_b == 6
    chi2_ex3 = Fraction(n_tot ** 2, a_tot * b_tot) * (
        Fraction((6 - e_a) ** 2, 10) + Fraction((2 - e_a) ** 2, 10)
    )
    assert chi2_ex3 == Fraction(10, 3)
    assert round(float(chi2_ex3), 4) == 3.3333
    direct_sum = (
        Fraction((6 - 4) ** 2, 4)
        + Fraction((2 - 4) ** 2, 4)
        + Fraction((4 - 6) ** 2, 6)
        + Fraction((8 - 6) ** 2, 6)
    )
    assert direct_sum == chi2_ex3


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
    check_pitman_are()
    check_exercises()
    check_article_hygiene()
    print("OK: mood-s-median-test checks passed")


if __name__ == "__main__":
    main()
