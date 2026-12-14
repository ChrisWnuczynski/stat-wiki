"""Verification script for Relative risk and risk difference (STA-259)."""

from fractions import Fraction
import math
from pathlib import Path
import re


def verify_worked_example() -> None:
    x1, n1 = 20, 250
    x2, n2 = 40, 250
    p1 = Fraction(x1, n1)
    p2 = Fraction(x2, n2)
    assert p1 == Fraction(2, 25)
    assert p2 == Fraction(4, 25)

    rd = p1 - p2
    arr = p2 - p1
    nnt = Fraction(1) / arr
    rr = p1 / p2
    rrr = Fraction(1) - rr
    assert rd == Fraction(-2, 25)
    assert arr == Fraction(2, 25)
    assert nnt == Fraction(25, 2)
    assert rr == Fraction(1, 2)
    assert rrr == Fraction(1, 2)

    # Odds ratio and exact Zhang-Yu conversion
    odds1 = p1 / (1 - p1)
    odds2 = p2 / (1 - p2)
    or_val = odds1 / odds2
    assert or_val == Fraction(21, 46)
    assert abs(float(or_val) - 0.4565) < 1e-4
    rr_from_or = or_val / ((1 - p2) + p2 * or_val)
    assert rr_from_or == rr

    # Wald 95% CI for RD (z = 1.96)
    var_rd = p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2
    assert var_rd == Fraction(832, 1_000_000)
    se_rd = math.sqrt(float(var_rd))
    assert abs(se_rd - 0.02884) < 1e-5
    ci_rd_lo = float(rd) - 1.96 * se_rd
    ci_rd_hi = float(rd) + 1.96 * se_rd
    assert abs(ci_rd_lo - (-0.1365)) < 1e-4
    assert abs(ci_rd_hi - (-0.0235)) < 1e-4

    # NNT 95% CI from ARR limits
    nnt_lo = 1.0 / (-ci_rd_lo)
    nnt_hi = 1.0 / (-ci_rd_hi)
    assert abs(nnt_lo - 7.3) < 0.05
    assert abs(nnt_hi - 42.6) < 0.1

    # Katz log-scale 95% CI for RR
    log_rr = math.log(float(rr))
    assert abs(log_rr - (-0.6931)) < 1e-4
    var_log_rr = (1 - p1) / x1 + (1 - p2) / x2
    assert var_log_rr == Fraction(67, 1000)
    se_log_rr = math.sqrt(float(var_log_rr))
    assert abs(se_log_rr - 0.25884) < 1e-5
    log_lo = log_rr - 1.96 * se_log_rr
    log_hi = log_rr + 1.96 * se_log_rr
    assert abs(log_lo - (-1.2005)) < 1e-4
    assert abs(log_hi - (-0.1858)) < 1e-4
    rr_lo = math.exp(log_lo)
    rr_hi = math.exp(log_hi)
    assert abs(rr_lo - 0.301) < 1e-3
    assert abs(rr_hi - 0.830) < 1e-3
    assert abs(math.sqrt(rr_lo * rr_hi) - float(rr)) < 1e-12


def verify_exercises() -> None:
    # Exercise 1: baseline risk contrast
    p1_a, p2_a = Fraction(1, 1000), Fraction(2, 1000)
    p1_b, p2_b = Fraction(20, 100), Fraction(40, 100)
    assert p1_a / p2_a == Fraction(1, 2)
    assert p1_b / p2_b == Fraction(1, 2)
    assert Fraction(1) / (p2_a - p1_a) == Fraction(1000)
    assert Fraction(1) / (p2_b - p1_b) == Fraction(5)

    # Exercise 2: OR divergence & Zhang-Yu identity
    p1_2, p2_2 = Fraction(6, 10), Fraction(3, 10)
    rr_2 = p1_2 / p2_2
    or_2 = (p1_2 / (1 - p1_2)) / (p2_2 / (1 - p2_2))
    assert rr_2 == Fraction(2)
    assert or_2 == Fraction(7, 2)
    assert or_2 / ((1 - p2_2) + p2_2 * or_2) == rr_2

    # Exercise 3: Agresti-Caffo interval
    p1_ac = Fraction(1 + 1, 10 + 2)
    p2_ac = Fraction(0 + 1, 10 + 2)
    assert p1_ac == Fraction(1, 6)
    assert p2_ac == Fraction(1, 12)
    rd_ac = p1_ac - p2_ac
    assert rd_ac == Fraction(1, 12)
    var_ac = p1_ac * (1 - p1_ac) / 12 + p2_ac * (1 - p2_ac) / 12
    assert var_ac == Fraction(31, 1728)
    se_ac = math.sqrt(float(var_ac))
    assert abs(se_ac - 0.13394) < 1e-5
    ci_ac_lo = float(rd_ac) - 1.96 * se_ac
    ci_ac_hi = float(rd_ac) + 1.96 * se_ac
    assert abs(ci_ac_lo - (-0.179)) < 1e-3
    assert abs(ci_ac_hi - 0.346) < 1e-3


def verify_article_hygiene() -> None:
    md = Path("research/content/relative-risk-and-risk-difference.md").read_text(
        encoding="utf-8"
    )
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

    # Verify all five expected citation keys appear in prose
    for key in (
        "katz1978",
        "koopman1984",
        "newcombe1998",
        "zhang_yu1998",
        "agresti_caffo2000",
    ):
        assert f"{{{{cite:{key}}}}}" in md, f"Missing citation {{{{cite:{key}}}}}"


if __name__ == "__main__":
    verify_worked_example()
    verify_exercises()
    verify_article_hygiene()
    print("OK: relative-risk-and-risk-difference verified")
