"""Verification checks for mauchly-s-sphericity-test.md (STA-125)."""

from fractions import Fraction
import math
from pathlib import Path
import re
import numpy as np
from scipy import stats


ARTICLE_PATH = Path("research/content/mauchly-s-sphericity-test.md")


def check_worked_example() -> None:
    n = 21
    k = 3
    p = k - 1
    d = n - 1

    s_c = np.array([[5.0, 3.0], [3.0, 5.0]])
    eigvals = np.sort(np.linalg.eigvalsh(s_c))[::-1]
    assert np.allclose(eigvals, [8.0, 2.0])

    tr_s = Fraction(10, 1)
    det_s = Fraction(16, 1)
    w = det_s / (tr_s / p) ** p
    assert w == Fraction(16, 25)

    nu = p * (p + 1) // 2 - 1
    assert nu == 2
    f = Fraction(2 * p**2 + p + 2, 6 * p * d)
    assert f == Fraction(1, 20)
    scale = d * (1 - f)
    assert scale == 19

    chi2_m = -float(scale) * math.log(float(w))
    assert round(chi2_m, 4) == 8.4795
    p_val = stats.chi2.sf(chi2_m, df=nu)
    assert math.isclose(p_val, 0.8**19, rel_tol=1e-12)
    assert round(p_val, 4) == 0.0144

    tr_s2 = Fraction(68, 1)
    eps_gg = (tr_s**2) / (p * tr_s2)
    assert eps_gg == Fraction(25, 34)
    assert round(float(eps_gg), 4) == 0.7353

    eps_hf = (n * p * eps_gg - 2) / (p * (n - 1 - p * eps_gg))
    assert eps_hf == Fraction(491, 630)
    assert round(float(eps_hf), 4) == 0.7794

    assert (round(2 * float(eps_gg), 2), round(40 * float(eps_gg), 2)) == (1.47, 29.41)
    assert (round(2 * float(eps_hf), 2), round(40 * float(eps_hf), 2)) == (1.56, 31.17)


def check_exercises() -> None:
    # Exercise 1: Sphericity without compound symmetry
    sigma = np.array([[1.0, 1.0, 2.0], [1.0, 3.0, 3.0], [2.0, 3.0, 5.0]])
    assert np.all(np.linalg.eigvalsh(sigma) > 0)
    for a in range(3):
        for b in range(a + 1, 3):
            diff_var = sigma[a, a] + sigma[b, b] - 2.0 * sigma[a, b]
            assert math.isclose(diff_var, 2.0, abs_tol=1e-12)

    c_mat = np.array(
        [
            [1.0 / math.sqrt(2.0), -1.0 / math.sqrt(2.0), 0.0],
            [1.0 / math.sqrt(6.0), 1.0 / math.sqrt(6.0), -2.0 / math.sqrt(6.0)],
        ]
    )
    assert np.allclose(c_mat @ c_mat.T, np.eye(2))
    assert np.allclose(c_mat @ sigma @ c_mat.T, np.eye(2))

    # Exercise 2: Lower bound for k = 4
    assert round(1.0 / (4 - 1), 4) == 0.3333

    # Exercise 3: k = 4, n = 16, eigenvalues (6, 2, 1)
    p = 3
    d = 15
    lams = [Fraction(6), Fraction(2), Fraction(1)]
    tr_s = sum(lams)
    det_s = lams[0] * lams[1] * lams[2]
    w3 = det_s / (tr_s / p) ** p
    assert w3 == Fraction(4, 9)
    assert round(float(w3), 4) == 0.4444

    f3 = Fraction(2 * p**2 + p + 2, 6 * p * d)
    assert f3 == Fraction(23, 270)
    scale3 = d * (1 - f3)
    assert scale3 == Fraction(247, 18)
    assert round(float(scale3), 4) == 13.7222
    assert p * (p + 1) // 2 - 1 == 5

    chi2_3 = -float(scale3) * math.log(float(w3))
    assert round(chi2_3, 4) == 11.1278

    eps_gg3 = (tr_s**2) / (p * sum(x**2 for x in lams))
    assert eps_gg3 == Fraction(27, 41)
    assert round(float(eps_gg3), 4) == 0.6585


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
    print("OK: mauchly-s-sphericity-test checks passed")


if __name__ == "__main__":
    main()
