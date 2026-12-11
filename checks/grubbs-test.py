"""Verification checks for grubbs-test.md (STA-72)."""

from fractions import Fraction
import math
from pathlib import Path
import re
from scipy import stats


ARTICLE_PATH = Path("research/content/grubbs-test.md")


def grubbs_crit(alpha: float, n: int, two_sided: bool = True) -> float:
    tail = alpha / (2 * n) if two_sided else alpha / n
    t_val = stats.t.ppf(1.0 - tail, df=n - 2)
    return ((n - 1) / math.sqrt(n)) * math.sqrt((t_val ** 2) / (n - 2 + t_val ** 2))


def check_worked_example() -> None:
    x = [10, 11, 11, 12, 12, 13, 13, 22]
    n = len(x)
    assert n == 8
    assert sum(x) == 104

    xbar = Fraction(sum(x), n)
    assert xbar == 13

    devs = [Fraction(v) - xbar for v in x]
    assert devs == [-3, -2, -2, -1, -1, 0, 0, 9]
    assert sum(devs) == 0

    s_sq_sum = sum(d ** 2 for d in devs)
    assert s_sq_sum == 100

    s_var = s_sq_sum / (n - 1)
    assert s_var == Fraction(100, 7)
    s_sd = math.sqrt(float(s_var))
    assert round(s_sd, 4) == 3.7796

    g_obs = 9.0 / s_sd
    assert math.isclose(g_obs, 9.0 * math.sqrt(7) / 10.0, rel_tol=0.0, abs_tol=1e-12)
    assert round(g_obs, 4) == 2.3812

    # Leave-one-out sum-of-squares ratio
    x_rem = x[:-1]
    xbar_rem = Fraction(sum(x_rem), len(x_rem))
    s_rem = sum((Fraction(v) - xbar_rem) ** 2 for v in x_rem)
    assert s_rem == Fraction(52, 7)
    assert round(float(s_rem), 4) == 7.4286
    ratio = s_rem / s_sq_sum
    assert ratio == Fraction(13, 175)
    assert round(float(ratio), 4) == 0.0743
    assert math.isclose(1.0 - (n / ((n - 1) ** 2)) * (g_obs ** 2), float(ratio), abs_tol=1e-12)

    # Exact t quantiles and Grubbs critical values for n = 8, alpha = 0.05
    t_two = stats.t.ppf(1.0 - 0.05 / 16.0, df=6)
    t_one = stats.t.ppf(1.0 - 0.05 / 8.0, df=6)
    assert round(float(t_two), 4) == 4.1152
    assert round(float(t_one), 4) == 3.5212

    g_crit_two = grubbs_crit(0.05, 8, two_sided=True)
    g_crit_one = grubbs_crit(0.05, 8, two_sided=False)
    assert round(g_crit_two, 4) == 2.1266
    assert round(g_crit_one, 4) == 2.0317
    assert g_obs > g_crit_two

    # Samuelson ceilings cited in prose
    assert round(2.0 / math.sqrt(3), 4) == 1.1547
    assert round(7.0 / math.sqrt(8), 4) == 2.4749


def check_exercises() -> None:
    # Exercise 1: Samuelson bound for n = 5
    x1 = [0, 0, 0, 0, 5]
    n1 = len(x1)
    xbar1 = Fraction(sum(x1), n1)
    assert xbar1 == 1
    s2_1 = sum((Fraction(v) - xbar1) ** 2 for v in x1)
    assert s2_1 == 20
    s_1 = math.sqrt(float(s2_1 / (n1 - 1)))
    assert math.isclose(s_1, math.sqrt(5), abs_tol=1e-12)
    g1 = 4.0 / s_1
    assert math.isclose(g1, (n1 - 1) / math.sqrt(n1), abs_tol=1e-12)
    assert round(g1, 4) == 1.7889

    # Exercise 2: Masking with two outliers at 22
    x2 = [10, 11, 11, 12, 12, 12, 22, 22]
    n2 = len(x2)
    assert sum(x2) == 112
    xbar2 = Fraction(sum(x2), n2)
    assert xbar2 == 14
    s2_2 = sum((Fraction(v) - xbar2) ** 2 for v in x2)
    assert s2_2 == 174
    s_2 = math.sqrt(float(s2_2 / (n2 - 1)))
    assert round(s_2, 4) == 4.9857
    g2 = 8.0 / s_2
    assert round(g2, 4) == 1.6046
    assert g2 < grubbs_crit(0.05, 8, two_sided=True)

    # Exercise 3: Leave-one-out sum-of-squares ratio for n = 10, G = 2.40
    g3 = Fraction(12, 5)
    rem_ratio = Fraction(1) - Fraction(10, 81) * (g3 ** 2)
    assert rem_ratio == Fraction(13, 45)
    assert round(float(rem_ratio), 4) == 0.2889
    assert round(float(1 - rem_ratio) * 100, 2) == 71.11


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
    print("OK: grubbs-test checks passed")


if __name__ == "__main__":
    main()
