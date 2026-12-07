"""Recompute every numerical claim in research/content/hosmer-lemeshow-test.md
from exact rational arithmetic (fractions.Fraction) and verify literal string pins
and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "hosmer-lemeshow-test.md"
BUILT_QMD = ROOT / "articles" / "hosmer-lemeshow-test.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def hl_stat(groups: list[tuple[int, F, int]]) -> tuple[F, list[F]]:
    """groups: list of (n_k, pi_bar_k, O_1k). Verify two-cell and one-sum equivalence."""
    terms = []
    tot_o = 0
    tot_e = F(0)
    for n_k, p_k, o1 in groups:
        e1 = n_k * p_k
        o0 = n_k - o1
        e0 = n_k - e1
        tot_o += o1
        tot_e += e1
        two_cell = ((F(o1) - e1) ** 2) / e1 + ((F(o0) - e0) ** 2) / e0
        one_sum = ((F(o1) - e1) ** 2) / (n_k * p_k * (1 - p_k))
        assert two_cell == one_sum
        terms.append(one_sum)
    assert F(tot_o) == tot_e, f"Score balance mismatch: {tot_o} != {tot_e}"
    return sum(terms, F(0)), terms


# ---------- 1. Worked example: Model 1 (well-calibrated) & Model 2 (misspecified) ----------
m1_groups = [
    (40, F(1, 10), 5),
    (40, F(1, 4), 9),
    (40, F(1, 2), 20),
    (40, F(3, 4), 31),
    (40, F(9, 10), 35),
]
c1, t1 = hl_stat(m1_groups)
assert t1 == [F(5, 18), F(2, 15), F(0), F(2, 15), F(5, 18)]
assert c1 == F(37, 45) and round(float(c1), 4) == 0.8222

m2_groups = [
    (40, F(1, 10), 10),
    (40, F(1, 4), 7),
    (40, F(1, 2), 14),
    (40, F(3, 4), 29),
    (40, F(9, 10), 40),
]
c2, t2 = hl_stat(m2_groups)
assert t2 == [F(10), F(6, 5), F(18, 5), F(2, 15), F(40, 9)]
assert c2 == F(872, 45) and round(float(c2), 4) == 19.3778

# Chi-squared df=3 survival check via exact formula S_3(x) = erfc(sqrt(x/2)) + sqrt(2x/pi)*exp(-x/2)
def chi2_df3_sf(x: float) -> float:
    return math.erfc(math.sqrt(x / 2.0)) + math.sqrt(2.0 * x / math.pi) * math.exp(-x / 2.0)

assert round(chi2_df3_sf(float(c1)), 4) == 0.8441
assert round(chi2_df3_sf(float(c2)), 4) == 0.0002

# ---------- 2. Your turn: g=4 quartiles, n=200 ----------
yt_groups = [
    (50, F(1, 5), 14),
    (50, F(2, 5), 14),
    (50, F(3, 5), 28),
    (50, F(4, 5), 44),
]
c_yt, t_yt = hl_stat(yt_groups)
assert t_yt == [F(2), F(3), F(1, 3), F(2)]
assert c_yt == F(22, 3) and round(float(c_yt), 4) == 7.3333
p_yt = math.exp(-float(c_yt) / 2.0)
assert round(p_yt, 4) == 0.0256

# ---------- 3. Misconception: within-bin cancellation ----------
assert 20 * F(4, 5) + 20 * F(1, 5) == 20
assert ((20 - 20) ** 2) / F(10) == 0

# ---------- 4. Literal pins & editorial hygiene ----------
pins = [
    r"\frac{37}{45} \approx 0.8222",
    r"\frac{872}{45} \approx 19.3778",
    r"\frac{22}{3} \approx 7.3333",
    "0.0256",
    "0.8441",
    "0.0002",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"
assert "textbook" not in src_text.lower(), "Found forbidden word 'textbook'"

for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Hosmer" in built_text
    assert "## References {#references}" in built_text

print("PASS: all hosmer-lemeshow-test rational calculations, chi-squared p-values, and hygiene pins verified.")
