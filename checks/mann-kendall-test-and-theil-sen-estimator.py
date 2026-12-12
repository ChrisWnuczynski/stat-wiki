"""Verification checks for mann-kendall-test-and-theil-sen-estimator.md (STA-124)."""

from fractions import Fraction
import itertools
import math
from pathlib import Path
import re
from scipy import stats


ARTICLE_PATH = Path("research/content/mann-kendall-test-and-theil-sen-estimator.md")


def mk_statistic(y: list[int | float]) -> int:
    n = len(y)
    s = 0
    for i in range(n - 1):
        for j in range(i + 1, n):
            if y[j] > y[i]:
                s += 1
            elif y[j] < y[i]:
                s -= 1
    return s


def mk_variance(y: list[int | float]) -> Fraction:
    n = len(y)
    counts: dict[int | float, int] = {}
    for val in y:
        counts[val] = counts.get(val, 0) + 1
    tie_term = sum(t * (t - 1) * (2 * t + 5) for t in counts.values() if t > 1)
    return Fraction(n * (n - 1) * (2 * n + 5) - tie_term, 18)


def median_fraction(vals: list[Fraction]) -> Fraction:
    s = sorted(vals)
    m = len(s)
    if m % 2 == 1:
        return s[m // 2]
    return (s[m // 2 - 1] + s[m // 2]) / 2


def check_worked_example() -> None:
    t = [1, 2, 3, 4, 5, 6]
    y = [10, 12, 11, 14, 15, 18]
    n = len(y)
    assert n == 6

    s_val = mk_statistic(y)
    assert s_val == 13
    tau = Fraction(s_val, math.comb(n, 2))
    assert tau == Fraction(13, 15)
    assert round(float(tau), 4) == 0.8667

    var_s = mk_variance(y)
    assert var_s == Fraction(85, 3)
    sd_s = math.sqrt(float(var_s))
    assert round(sd_s, 4) == 5.3229

    z_mk = (s_val - 1) / sd_s
    assert round(z_mk, 4) == 2.2544
    p_asymp = 2.0 * (1.0 - stats.norm.cdf(abs(z_mk)))
    assert round(p_asymp, 4) == 0.0242

    # Exact permutation two-sided p-value for n = 6
    extreme = sum(1 for perm in itertools.permutations(y) if abs(mk_statistic(list(perm))) >= abs(s_val))
    assert extreme == 12
    p_exact = Fraction(extreme, math.factorial(n))
    assert p_exact == Fraction(1, 60)
    assert round(float(p_exact), 4) == 0.0167

    # Theil-Sen slope and intercept
    slopes = [Fraction(y[j] - y[i], t[j] - t[i]) for i in range(n - 1) for j in range(i + 1, n)]
    assert len(slopes) == 15
    beta_ts = median_fraction(slopes)
    assert beta_ts == Fraction(3, 2)

    intercepts = [Fraction(y[i]) - beta_ts * t[i] for i in range(n)]
    alpha_ts = median_fraction(intercepts)
    assert alpha_ts == Fraction(33, 4)  # 8.25


def check_exercises() -> None:
    # Exercise 1: Tie-corrected MK
    y1 = [4, 6, 6, 8, 10]
    s1 = mk_statistic(y1)
    assert s1 == 9
    var1 = mk_variance(y1)
    assert var1 == Fraction(47, 3)
    z1 = (s1 - 1) / math.sqrt(float(var1))
    assert round(z1, 4) == 2.0212

    # Exercise 2: Outlier resistance (Theil-Sen vs OLS)
    t2 = [1, 2, 3, 4, 5]
    y2 = [2, 4, 6, 8, 50]
    slopes2 = [Fraction(y2[j] - y2[i], t2[j] - t2[i]) for i in range(4) for j in range(i + 1, 5)]
    assert median_fraction(slopes2) == Fraction(2, 1)

    t_bar = Fraction(sum(t2), 5)
    y_bar = Fraction(sum(y2), 5)
    beta_ols = sum((Fraction(ti) - t_bar) * (Fraction(yi) - y_bar) for ti, yi in zip(t2, y2)) / sum(
        (Fraction(ti) - t_bar) ** 2 for ti in t2
    )
    assert beta_ols == Fraction(10, 1)

    # Exercise 3: Asymptotic breakdown point and Gaussian ARE
    bp = 1.0 - 1.0 / math.sqrt(2.0)
    assert round(bp, 4) == 0.2929
    are = 3.0 / math.pi
    assert round(are, 3) == 0.955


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
    print("OK: mann-kendall-test-and-theil-sen-estimator checks passed")


if __name__ == "__main__":
    main()
