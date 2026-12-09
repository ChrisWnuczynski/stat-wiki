"""Verification checks for cronbach-s-alpha.md (STA-68)."""

from fractions import Fraction
import math
from pathlib import Path
import re


ARTICLE_PATH = Path("research/content/cronbach-s-alpha.md")


def _ss(vals: list[int]) -> Fraction:
    m = Fraction(sum(vals), len(vals))
    return sum((Fraction(v) - m) ** 2 for v in vals)


def check_worked_example() -> None:
    items = [
        [1, 2, 3, 4, 5],
        [2, 2, 3, 4, 4],
        [1, 2, 4, 4, 4],
        [2, 2, 2, 4, 5],
    ]
    k = len(items)
    n = len(items[0])
    assert k == 4 and n == 5

    ss_items = [_ss(row) for row in items]
    assert ss_items == [10, 4, 8, 8]
    assert [s / (n - 1) for s in ss_items] == [
        Fraction(5, 2),
        Fraction(1, 1),
        Fraction(2, 1),
        Fraction(2, 1),
    ]
    assert sum(ss_items) == 30

    totals = [sum(items[j][i] for j in range(k)) for i in range(n)]
    assert totals == [6, 8, 12, 16, 18]
    ss_tot = _ss(totals)
    assert ss_tot == 104
    s2_tot = ss_tot / (n - 1)
    assert s2_tot == 26

    alpha = Fraction(k, k - 1) * (1 - sum(ss_items) / ss_tot)
    assert alpha == Fraction(37, 39)
    assert round(float(alpha), 4) == 0.9487

    # Covariance form check
    v_bar = (sum(ss_items) / (n - 1)) / k
    c_bar = (s2_tot - sum(ss_items) / (n - 1)) / (k * (k - 1))
    assert v_bar == Fraction(15, 8)
    assert c_bar == Fraction(37, 24)
    alpha_cov = (k * c_bar) / (v_bar + (k - 1) * c_bar)
    assert alpha_cov == Fraction(37, 39)

    # Alpha if item deleted
    expected_del = [
        (20, 50, Fraction(9, 10), 0.9000),
        (26, 68, Fraction(63, 68), 0.9265),
        (22, 60, Fraction(19, 20), 0.9500),
        (22, 60, Fraction(19, 20), 0.9500),
    ]
    for drop, (exp_rem_ss, exp_tot_ss, exp_frac, exp_round) in enumerate(expected_del):
        sub_tot = [sum(items[j][i] for j in range(k) if j != drop) for i in range(n)]
        rem_ss = sum(ss_items[j] for j in range(k) if j != drop)
        tot_ss = _ss(sub_tot)
        a_del = Fraction(k - 1, k - 2) * (1 - rem_ss / tot_ss)
        assert rem_ss == exp_rem_ss
        assert tot_ss == exp_tot_ss
        assert a_del == exp_frac
        assert round(float(a_del), 4) == exp_round


def check_congeneric_example() -> None:
    lambdas = [Fraction(3, 10), Fraction(3, 10), Fraction(9, 10), Fraction(9, 10)]
    thetas = [Fraction(1, 4)] * 4
    k = len(lambdas)

    sum_lam = sum(lambdas)
    sum_theta = sum(thetas)
    var_tot = sum_lam ** 2 + sum_theta
    assert var_tot == Fraction(676, 100)

    omega_t = (sum_lam ** 2) / var_tot
    assert omega_t == Fraction(144, 169)
    assert round(float(omega_t), 4) == 0.8521

    sum_item_var = sum(l ** 2 + t for l, t in zip(lambdas, thetas))
    assert sum_item_var == Fraction(280, 100)

    alpha = Fraction(k, k - 1) * (1 - sum_item_var / var_tot)
    assert alpha == Fraction(132, 169)
    assert round(float(alpha), 4) == 0.7811

    lam_bar = sum_lam / k
    gap_formula = Fraction(k, k - 1) * sum((l - lam_bar) ** 2 for l in lambdas) / var_tot
    assert omega_t - alpha == gap_formula == Fraction(12, 169)
    assert round(float(gap_formula), 4) == 0.0710


def check_length_table() -> None:
    expected = [
        (3, 0.4286, 0.6667),
        (6, 0.6000, 0.8000),
        (12, 0.7500, 0.8889),
        (20, 0.8333, 0.9302),
        (40, 0.9091, 0.9639),
    ]
    for k, exp_02, exp_04 in expected:
        a02 = (k * Fraction(1, 5)) / (1 + (k - 1) * Fraction(1, 5))
        a04 = (k * Fraction(2, 5)) / (1 + (k - 1) * Fraction(2, 5))
        assert round(float(a02), 4) == exp_02
        assert round(float(a04), 4) == exp_04


def check_exercises() -> None:
    # Exercise 1
    s2_items = [Fraction(12, 10), Fraction(15, 10), Fraction(13, 10), Fraction(16, 10), Fraction(14, 10)]
    assert sum(s2_items) == 7
    a1 = Fraction(5, 4) * (1 - Fraction(7, 20))
    assert a1 == Fraction(13, 16)
    assert float(a1) == 0.8125
    c_bar1 = Fraction(13, 20)
    assert float(c_bar1) == 0.65

    # Exercise 2 (KR-20)
    ps = [Fraction(1, 2), Fraction(3, 5), Fraction(7, 10), Fraction(4, 5)]
    sum_pq = sum(p * (1 - p) for p in ps)
    assert sum_pq == Fraction(86, 100)
    kr20 = Fraction(4, 3) * (1 - sum_pq / Fraction(160, 100))
    assert kr20 == Fraction(37, 60)
    assert round(float(kr20), 4) == 0.6167

    # Exercise 3 (2 orthogonal 10-item subscales)
    r_bar = Fraction(180, 380) * Fraction(1, 2)
    assert r_bar == Fraction(9, 38)
    assert round(float(r_bar), 4) == 0.2368
    a3 = (20 * r_bar) / (1 + 19 * r_bar)
    assert a3 == Fraction(180, 209)
    assert round(float(a3), 4) == 0.8612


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
    check_congeneric_example()
    check_length_table()
    check_exercises()
    check_article_hygiene()
    print("OK: cronbach-s-alpha checks passed")


if __name__ == "__main__":
    main()
