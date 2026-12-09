"""Verification checks for point-biserial-correlation.md (STA-65)."""

from fractions import Fraction
import math
from pathlib import Path
import re

from scipy import stats


ARTICLE_PATH = Path("research/content/point-biserial-correlation.md")


def check_worked_example() -> None:
    y1 = [72, 78, 80, 86]
    y0 = [60, 65, 66, 69, 71, 74, 75, 80]
    n1, n0 = len(y1), len(y0)
    n = n1 + n0
    x = [1] * n1 + [0] * n0
    y = y1 + y0

    m1 = Fraction(sum(y1), n1)
    m0 = Fraction(sum(y0), n0)
    my = Fraction(sum(y), n)
    mx = Fraction(n1, n)

    assert m1 == 79
    assert m0 == 70
    assert my == 73
    assert mx == Fraction(1, 3)

    ss1 = sum((Fraction(v) - m1) ** 2 for v in y1)
    ss0 = sum((Fraction(v) - m0) ** 2 for v in y0)
    ss_within = ss1 + ss0
    ss_between = Fraction(n1 * n0, n) * (m1 - m0) ** 2
    ss_y = sum((Fraction(v) - my) ** 2 for v in y)
    ss_x = sum((Fraction(v) - mx) ** 2 for v in x)
    s_xy = sum((Fraction(xi) - mx) * (Fraction(yi) - my) for xi, yi in zip(x, y))

    assert ss1 == 100
    assert ss0 == 284
    assert ss_within == 384
    assert ss_between == 216
    assert ss_y == 600
    assert ss_x == Fraction(8, 3)
    assert s_xy == 24

    r_pb_sq = (s_xy ** 2) / (ss_x * ss_y)
    assert r_pb_sq == Fraction(9, 25)
    r_pb = math.sqrt(float(r_pb_sq))
    assert math.isclose(r_pb, 0.60, rel_tol=1e-12)

    s_y_n = math.sqrt(float(ss_y / n))
    s_y_n1 = math.sqrt(float(ss_y / (n - 1)))
    assert round(s_y_n, 4) == 7.0711
    assert round(s_y_n1, 4) == 7.3855

    # Closed-form formula with population and sample denominators
    r_pop = float(m1 - m0) / s_y_n * math.sqrt(n1 * n0 / (n * n))
    r_samp = float(m1 - m0) / s_y_n1 * math.sqrt(n1 * n0 / (n * (n - 1)))
    assert math.isclose(r_pop, 0.60, rel_tol=1e-12)
    assert math.isclose(r_samp, 0.60, rel_tol=1e-12)

    # Pooled variance, t-statistic, p-value
    s_p2 = ss_within / (n - 2)
    assert s_p2 == Fraction(192, 5)
    s_p = math.sqrt(float(s_p2))
    assert round(s_p, 4) == 6.1968

    t_stat = float(m1 - m0) / (s_p * math.sqrt(1 / n1 + 1 / n0))
    t_from_r = r_pb * math.sqrt((n - 2) / (1 - float(r_pb_sq)))
    assert math.isclose(t_stat, 3 * math.sqrt(10) / 4, rel_tol=1e-12)
    assert math.isclose(t_stat, t_from_r, rel_tol=1e-12)
    assert round(t_stat, 4) == 2.3717

    p_val = 2 * stats.t.sf(abs(t_stat), df=n - 2)
    assert round(p_val, 4) == 0.0392

    # Cohen's d and exact finite-sample conversion
    d_cohen = float(m1 - m0) / s_p
    a_exact = Fraction(n * (n - 2), n1 * n0)
    assert a_exact == Fraction(15, 4)
    assert round(d_cohen, 4) == 1.4524
    r_from_d = d_cohen / math.sqrt(d_cohen ** 2 + float(a_exact))
    assert math.isclose(r_from_d, 0.60, rel_tol=1e-12)

    # Biserial comparison
    p = n1 / n
    q = n0 / n
    z_p = stats.norm.ppf(p)
    phi_zp = stats.norm.pdf(z_p)
    r_b = r_pb * math.sqrt(p * q) / phi_zp
    assert round(z_p, 4) == -0.4307
    assert round(phi_zp, 4) == 0.3636
    assert round(r_b, 4) == 0.7779


def check_base_rate_table() -> None:
    expected = [
        (0.50, 0.2500, 0.4472, 0.2000, 0.7979),
        (0.30, 0.2100, 0.4166, 0.1736, 0.7587),
        (0.20, 0.1600, 0.3714, 0.1379, 0.6999),
        (0.10, 0.0900, 0.2873, 0.0826, 0.5850),
        (0.05, 0.0475, 0.2129, 0.0453, 0.4732),
    ]
    delta = 1.0
    for p, exp_pq, exp_rho, exp_r2, exp_ceil in expected:
        q = 1.0 - p
        pq = p * q
        rho = delta * math.sqrt(pq) / math.sqrt(1.0 + delta ** 2 * pq)
        ceil = stats.norm.pdf(stats.norm.ppf(p)) / math.sqrt(pq)
        assert round(pq, 4) == exp_pq
        assert round(rho, 4) == exp_rho
        assert round(rho ** 2, 4) == exp_r2
        assert round(ceil, 4) == exp_ceil


def check_tate_variance_identities() -> None:
    for rho in [0.0, 0.3, 0.6]:
        # Balanced p = 0.5 => (1 - rho^2)^2 * (1 - rho^2 / 2)
        p = 0.5
        pq = p * (1 - p)
        v_tate = (1 - rho ** 2) ** 2 * (1 - 1.5 * rho ** 2 + rho ** 2 / (4 * pq))
        v_bal = (1 - rho ** 2) ** 2 * (1 - 0.5 * rho ** 2)
        assert math.isclose(v_tate, v_bal, rel_tol=1e-12)

    # Crossover at p*(1-p) = 1/6 => p = (3 - sqrt(3)) / 6
    p_cross = (3 - math.sqrt(3)) / 6
    assert round(p_cross, 4) == 0.2113
    assert round(1 - p_cross, 4) == 0.7887


def check_exercises() -> None:
    # Exercise 1
    r1 = 0.40
    n1, n0 = 10, 15
    n = 25
    t1 = r1 * math.sqrt((n - 2) / (1 - r1 ** 2))
    p1 = 2 * stats.t.sf(abs(t1), df=n - 2)
    a1 = Fraction(n * (n - 2), n1 * n0)
    assert a1 == Fraction(23, 6)
    d1 = r1 * math.sqrt(float(a1) / (1 - r1 ** 2))
    assert round(t1, 4) == 2.0931
    assert round(p1, 4) == 0.0476
    assert round(float(a1), 4) == 3.8333
    assert round(d1, 4) == 0.8545

    # Exercise 2
    delta = 0.80
    rho_bal = delta / math.sqrt(delta ** 2 + 1 / (0.50 * 0.50))
    rho_imb = delta / math.sqrt(delta ** 2 + 1 / (0.10 * 0.90))
    assert round(rho_bal, 4) == 0.3714
    assert round(rho_bal ** 2, 4) == 0.1379
    assert round(rho_imb, 4) == 0.2334
    assert round(rho_imb ** 2, 4) == 0.0545

    # Exercise 3
    p3 = 0.25
    z3 = stats.norm.ppf(p3)
    phi3 = stats.norm.pdf(z3)
    factor3 = math.sqrt(p3 * (1 - p3)) / phi3
    r_b3 = 0.50 * factor3
    assert round(z3, 4) == -0.6745
    assert round(phi3, 4) == 0.3178
    assert round(factor3, 4) == 1.3626
    assert round(r_b3, 4) == 0.6813


def check_article_hygiene() -> None:
    text = ARTICLE_PATH.read_text(encoding="utf-8")
    assert "textbook" not in text.lower(), "Banned word 'textbook' found"

    # Lead context must have zero '$'
    m = re.search(r"## Lead context\n(.*?)\n## ", text, re.S)
    assert m is not None, "Missing Lead context section"
    assert "$" not in m.group(1), "Math '$' found in Lead context"

    # Zero parenthetical (YYYY) years in prose
    body = text.split("---", 2)[2]
    assert not re.search(r"\((?:19|20)\d{2}\)", body), "Parenthetical year found in prose"

    # Zero {{cite:...}} inside hidden Answer callouts
    for block in re.findall(r'::: \{\.callout-tip collapse="true"\}(.*?):::', body, re.S):
        assert "{{cite:" not in block, "Citation found inside Answer callout"


def main() -> None:
    check_worked_example()
    check_base_rate_table()
    check_tate_variance_identities()
    check_exercises()
    check_article_hygiene()
    print("OK: point-biserial-correlation checks passed")


if __name__ == "__main__":
    main()
