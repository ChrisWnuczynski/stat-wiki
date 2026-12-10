"""Verification checks for runs-test.md (STA-71)."""

from fractions import Fraction
import itertools
import math
from pathlib import Path
import re


ARTICLE_PATH = Path("research/content/runs-test.md")


def exact_runs_pmf(n1: int, n2: int, r: int) -> Fraction:
    total = math.comb(n1 + n2, n1)
    if r < 2:
        return Fraction(0)
    if r % 2 == 0:
        k = r // 2
        num = 2 * math.comb(n1 - 1, k - 1) * math.comb(n2 - 1, k - 1)
    else:
        k = (r - 1) // 2
        num = (
            math.comb(n1 - 1, k) * math.comb(n2 - 1, k - 1)
            + math.comb(n1 - 1, k - 1) * math.comb(n2 - 1, k)
        )
    return Fraction(num, total)


def count_runs(seq: list[str]) -> int:
    return 1 + sum(1 for i in range(len(seq) - 1) if seq[i] != seq[i + 1])


def check_worked_example() -> None:
    seq = ["+", "+", "+", "+", "-", "-", "-", "-", "-", "-", "+", "+"]
    n1 = seq.count("+")
    n2 = seq.count("-")
    n = n1 + n2
    assert (n1, n2, n) == (6, 6, 12)
    assert count_runs(seq) == 3

    # Verify PMF sums to 1 and is symmetric for n1 == n2 == 6
    probs = {r: exact_runs_pmf(6, 6, r) for r in range(2, 13)}
    assert sum(probs.values()) == 1
    for r in range(2, 13):
        assert probs[r] == probs[14 - r]

    assert probs[2] == Fraction(2, 924)
    assert probs[3] == Fraction(10, 924)

    p_lower = probs[2] + probs[3]
    p_two = p_lower + probs[11] + probs[12]
    assert p_lower == Fraction(1, 77)
    assert p_two == Fraction(2, 77)
    assert round(float(p_lower), 4) == 0.0130
    assert round(float(p_two), 4) == 0.0260

    mu = Fraction(1) + Fraction(2 * n1 * n2, n)
    var = Fraction(2 * n1 * n2 * (2 * n1 * n2 - n), n * n * (n - 1))
    assert mu == 7
    assert var == Fraction(30, 11)
    assert round(float(var), 4) == 2.7273

    sd = math.sqrt(float(var))
    assert round(sd, 4) == 1.6514

    z_raw = (3 - float(mu)) / sd
    z_cc = (3 - float(mu) + 0.5) / sd
    assert round(z_raw, 4) == -2.4221
    assert round(z_cc, 4) == -2.1194

    p_raw = math.erfc(abs(z_raw) / math.sqrt(2))
    p_cc = math.erfc(abs(z_cc) / math.sqrt(2))
    assert round(p_raw, 4) == 0.0154
    assert round(p_cc, 4) == 0.0341


def check_runs_up_down_small() -> None:
    # Brute-force verify exact mean and variance of runs up and down for n = 4
    n = 4
    counts = []
    for perm in itertools.permutations(range(n)):
        signs = ["+" if perm[i + 1] > perm[i] else "-" for i in range(n - 1)]
        counts.append(count_runs(signs))
    mean = Fraction(sum(counts), len(counts))
    var = Fraction(sum((c - mean) ** 2 for c in counts), len(counts))
    assert mean == Fraction(2 * n - 1, 3)
    assert var == Fraction(16 * n - 29, 90)


def check_exercises() -> None:
    # Exercise 1: n1 = n2 = 4, R = 8
    seq1 = ["H", "T", "H", "T", "H", "T", "H", "T"]
    assert count_runs(seq1) == 8
    mu1 = Fraction(1) + Fraction(2 * 4 * 4, 8)
    var1 = Fraction(2 * 4 * 4 * (32 - 8), 64 * 7)
    assert mu1 == 5
    assert var1 == Fraction(12, 7)
    assert round(float(var1), 4) == 1.7143
    p8 = exact_runs_pmf(4, 4, 8)
    p2 = exact_runs_pmf(4, 4, 2)
    assert p8 == Fraction(1, 35)
    assert p2 == Fraction(1, 35)
    assert round(float(p8), 4) == 0.0286
    assert round(float(p8 + p2), 4) == 0.0571

    # Exercise 2: n1 = 25, n2 = 25, R = 17
    mu2 = Fraction(1) + Fraction(2 * 25 * 25, 50)
    var2 = Fraction(2 * 625 * (1250 - 50), 2500 * 49)
    assert mu2 == 26
    assert var2 == Fraction(600, 49)
    sd2 = math.sqrt(float(var2))
    assert round(sd2, 4) == 3.4993
    z2 = (17 - float(mu2) + 0.5) / sd2
    assert round(z2, 4) == -2.4291
    assert abs(z2) > 1.96

    # Exercise 3: Runs up and down, n = 19, V = 8
    n3 = 19
    mu3 = Fraction(2 * n3 - 1, 3)
    var3 = Fraction(16 * n3 - 29, 90)
    assert mu3 == Fraction(37, 3)
    assert var3 == Fraction(55, 18)
    assert round(float(mu3), 4) == 12.3333
    assert round(float(var3), 4) == 3.0556
    sd3 = math.sqrt(float(var3))
    assert round(sd3, 4) == 1.7480
    z3 = (8 - float(mu3) + 0.5) / sd3
    assert round(z3, 4) == -2.1930
    assert abs(z3) > 1.96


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
    check_runs_up_down_small()
    check_exercises()
    check_article_hygiene()
    print("OK: runs-test checks passed")


if __name__ == "__main__":
    main()
