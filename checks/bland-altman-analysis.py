"""Verification checks for bland-altman-analysis.md (STA-80)."""

from fractions import Fraction
import math
from pathlib import Path
import re
from scipy import stats


ARTICLE_PATH = Path("research/content/bland-altman-analysis.md")


def check_worked_example() -> None:
    a = [114, 122, 122, 131, 129, 137, 138, 146, 147, 152]
    b = [112, 118, 122, 126, 130, 134, 138, 142, 146, 150]
    n = len(a)
    assert n == 10

    diffs = [ai - bi for ai, bi in zip(a, b)]
    means = [Fraction(ai + bi, 2) for ai, bi in zip(a, b)]
    assert diffs == [2, 4, 0, 5, -1, 3, 0, 4, 1, 2]
    assert [float(m) for m in means] == [113.0, 120.0, 122.0, 128.5, 129.5, 135.5, 138.0, 144.0, 146.5, 151.0]

    d_bar = Fraction(sum(diffs), n)
    assert d_bar == 2

    ss_d = sum((Fraction(d) - d_bar) ** 2 for d in diffs)
    assert ss_d == 36
    s_d_sq = ss_d / (n - 1)
    assert s_d_sq == 4
    s_d = 2.0

    loa_low = float(d_bar) - 1.96 * s_d
    loa_high = float(d_bar) + 1.96 * s_d
    assert math.isclose(loa_low, -1.92, abs_tol=1e-12)
    assert math.isclose(loa_high, 5.92, abs_tol=1e-12)

    t_crit = stats.t.ppf(0.975, df=n - 1)
    assert round(t_crit, 4) == 2.2622

    se_bias = s_d / math.sqrt(n)
    se_loa = s_d * math.sqrt(3.0 / n)
    assert round(se_bias, 4) == 0.6325
    assert round(se_loa, 4) == 1.0954

    ci_bias = (float(d_bar) - t_crit * se_bias, float(d_bar) + t_crit * se_bias)
    ci_low = (loa_low - t_crit * se_loa, loa_low + t_crit * se_loa)
    ci_high = (loa_high - t_crit * se_loa, loa_high + t_crit * se_loa)
    assert (round(ci_bias[0], 2), round(ci_bias[1], 2)) == (0.57, 3.43)
    assert (round(ci_low[0], 2), round(ci_low[1], 2)) == (-4.40, 0.56)
    assert (round(ci_high[0], 2), round(ci_high[1], 2)) == (3.44, 8.40)

    r_val, _ = stats.pearsonr(a, b)
    assert r_val > 0.98


def check_exercises() -> None:
    # Exercise 1: B = 2A + 10
    a = [10, 20, 30, 40, 50]
    b = [2 * x + 10 for x in a]
    r_val, _ = stats.pearsonr(a, b)
    assert math.isclose(r_val, 1.0, abs_tol=1e-12)
    d = [bi - ai for ai, bi in zip(a, b)]
    m = [Fraction(ai + bi, 2) for ai, bi in zip(a, b)]
    assert d == [20, 30, 40, 50, 60]
    assert Fraction(sum(d), len(d)) == 40
    assert m == [20, 35, 50, 65, 80]
    for di, mi in zip(d, m):
        assert Fraction(di) == Fraction(2, 3) * mi + Fraction(20, 3)

    # Exercise 2: Log-scale ratio limits
    lo_log, hi_log = -1.96 * 0.05, 1.96 * 0.05
    assert math.isclose(lo_log, -0.098, abs_tol=1e-12)
    assert math.isclose(hi_log, 0.098, abs_tol=1e-12)
    assert round(math.exp(lo_log), 4) == 0.9066
    assert round(math.exp(hi_log), 4) == 1.1030

    # Exercise 3: Spurious correlation 1/sqrt(2)
    assert round(1.0 / math.sqrt(2.0), 4) == 0.7071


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
    print("OK: bland-altman-analysis checks passed")


if __name__ == "__main__":
    main()
