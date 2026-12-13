"""Verification script for Holm's step-down procedure (STA-257)."""

from fractions import Fraction
from pathlib import Path
import re


def holm_adjusted(pvals: list[Fraction]) -> list[Fraction]:
    """Return Holm-adjusted p-values in the original order."""
    m = len(pvals)
    indexed = sorted(enumerate(pvals), key=lambda kv: kv[1])
    adj = [Fraction(0)] * m
    running_max = Fraction(0)
    for k, (orig_idx, p) in enumerate(indexed, start=1):
        val = (m - k + 1) * p
        if val > running_max:
            running_max = val
        adj[orig_idx] = min(Fraction(1), running_max)
    return adj


def hochberg_adjusted(pvals: list[Fraction]) -> list[Fraction]:
    """Return Hochberg-adjusted p-values in the original order."""
    m = len(pvals)
    indexed = sorted(enumerate(pvals), key=lambda kv: kv[1])
    adj = [Fraction(0)] * m
    running_min = Fraction(1)
    for k in range(m, 0, -1):
        orig_idx, p = indexed[k - 1]
        val = (m - k + 1) * p
        if val < running_min:
            running_min = val
        adj[orig_idx] = min(Fraction(1), running_min)
    return adj


def bonferroni_adjusted(pvals: list[Fraction]) -> list[Fraction]:
    m = len(pvals)
    return [min(Fraction(1), m * p) for p in pvals]


def weighted_holm_rejections(
    pvals: list[Fraction], weights: list[Fraction], alpha: Fraction
) -> list[bool]:
    """Return boolean rejection indicators for weighted Holm."""
    m = len(pvals)
    indexed = sorted(
        [(i, pvals[i] / weights[i], weights[i]) for i in range(m)],
        key=lambda t: t[1],
    )
    rejected = [False] * m
    for k in range(m):
        orig_idx, q_k, _ = indexed[k]
        w_rem = sum(t[2] for t in indexed[k:])
        if q_k <= alpha / w_rem:
            rejected[orig_idx] = True
        else:
            break
    return rejected


def verify_worked_example() -> None:
    alpha = Fraction(5, 100)
    pvals = [
        Fraction(8, 1000),
        Fraction(12, 1000),
        Fraction(15, 1000),
        Fraction(42, 1000),
        Fraction(180, 1000),
    ]
    holm = holm_adjusted(pvals)
    bonf = bonferroni_adjusted(pvals)
    assert holm == [
        Fraction(40, 1000),
        Fraction(48, 1000),
        Fraction(48, 1000),
        Fraction(84, 1000),
        Fraction(180, 1000),
    ], f"Unexpected Holm adjusted p-values: {holm}"
    assert bonf == [
        Fraction(40, 1000),
        Fraction(60, 1000),
        Fraction(75, 1000),
        Fraction(210, 1000),
        Fraction(900, 1000),
    ], f"Unexpected Bonferroni adjusted p-values: {bonf}"
    assert [p <= alpha for p in holm] == [True, True, True, False, False]
    assert [p <= alpha for p in bonf] == [True, False, False, False, False]


def verify_exercises() -> None:
    alpha = Fraction(5, 100)

    # Exercise 1: Holm vs Hochberg separation
    p1 = [
        Fraction(14, 1000),
        Fraction(16, 1000),
        Fraction(60, 1000),
        Fraction(250, 1000),
    ]
    holm1 = holm_adjusted(p1)
    hoch1 = hochberg_adjusted(p1)
    assert holm1 == [
        Fraction(56, 1000),
        Fraction(56, 1000),
        Fraction(120, 1000),
        Fraction(250, 1000),
    ]
    assert hoch1 == [
        Fraction(48, 1000),
        Fraction(48, 1000),
        Fraction(120, 1000),
        Fraction(250, 1000),
    ]
    assert [p <= alpha for p in holm1] == [False, False, False, False]
    assert [p <= alpha for p in hoch1] == [True, True, False, False]

    # Exercise 2: Weighted Holm vs unweighted Holm
    p2 = [Fraction(28, 1000), Fraction(18, 1000), Fraction(40, 1000)]
    w2 = [Fraction(3), Fraction(1), Fraction(1)]
    assert weighted_holm_rejections(p2, w2, alpha) == [True, True, True]
    assert [p <= alpha for p in holm_adjusted(p2)] == [False, False, False]

    # Exercise 3: Exact FWER sharpness
    fwer_holm = alpha / 2 + alpha / 2
    fwer_bonf = alpha / 3 + alpha / 3
    assert fwer_holm == alpha == Fraction(1, 20)
    assert fwer_bonf == Fraction(1, 30)


def verify_article_hygiene() -> None:
    md = Path("research/content/holm-s-step-down-procedure.md").read_text(encoding="utf-8")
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

    # Verify all four expected citation keys appear in prose
    for key in ("holm1979", "marcus_peritz_gabriel1976", "hochberg1988", "hommel1988"):
        assert f"{{{{cite:{key}}}}}" in md, f"Missing citation {{{{cite:{key}}}}}"


if __name__ == "__main__":
    verify_worked_example()
    verify_exercises()
    verify_article_hygiene()
    print("OK: holm-s-step-down-procedure verified")
