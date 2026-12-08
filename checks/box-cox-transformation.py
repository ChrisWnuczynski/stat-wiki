"""Recompute every numerical claim in research/content/box-cox-transformation.md
from exact rational arithmetic (fractions.Fraction) and high-precision math/scipy,
and verify literal string pins and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path
import re

from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "box-cox-transformation.md"
BUILT_QMD = ROOT / "articles" / "box-cox-transformation.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def box_cox_exact(y: F, lam: F) -> F:
    assert lam != 0
    if lam == F(1):
        return y - 1
    if lam == F(1, 2):
        r = math.isqrt(y.numerator)
        d = math.isqrt(y.denominator)
        assert r * r == y.numerator and d * d == y.denominator
        return (F(r, d) - 1) / lam
    if lam == F(-1, 2):
        r = math.isqrt(y.numerator)
        d = math.isqrt(y.denominator)
        assert r * r == y.numerator and d * d == y.denominator
        return (F(d, r) - 1) / lam
    if lam == F(-1):
        return (F(1) / y - 1) / lam
    raise ValueError(lam)


def rss_exact(vals: list[F]) -> F:
    mean = sum(vals, F(0)) / len(vals)
    return sum((v - mean) ** 2 for v in vals)


# ---------- 1. Worked example: y = (1, 4, 16, 64), gmean = 8 ----------
ys = [F(1), F(4), F(16), F(64)]
n = len(ys)
gmean = F(8)
assert ys[0] * ys[1] * ys[2] * ys[3] == gmean ** 4

# lambda = 1
y_lam1 = [box_cox_exact(y, F(1)) for y in ys]
assert y_lam1 == [F(0), F(3), F(15), F(63)]
rss_y_1 = rss_exact(y_lam1)
assert rss_y_1 == F(10251, 4) and float(rss_y_1) == 2562.75
rss_z_1 = rss_y_1  # gmean^(2*(1-1)) = 1
lp_1 = -(n / 2.0) * math.log(float(rss_z_1) / n)
assert round(lp_1, 4) == -12.9251

# lambda = 1/2
y_lam_half = [box_cox_exact(y, F(1, 2)) for y in ys]
assert y_lam_half == [F(0), F(2), F(6), F(14)]
rss_y_half = rss_exact(y_lam_half)
assert rss_y_half == F(115)
rss_z_half = rss_y_half * gmean  # divided by gmean^(-1) = 1/8
assert rss_z_half == F(920)
lp_half = -(n / 2.0) * math.log(float(rss_z_half) / n)
assert round(lp_half, 4) == -10.8762

# lambda = 0
ln2 = math.log(2.0)
rss_y_0 = 20.0 * (ln2 ** 2)
rss_z_0 = 64.0 * rss_y_0  # divided by gmean^(-2) = 1/64
assert abs(rss_z_0 - 1280.0 * (ln2 ** 2)) < 1e-12
assert round(rss_y_0, 4) == 9.6091
assert round(rss_z_0, 4) == 614.9799
lp_0 = -(n / 2.0) * math.log(rss_z_0 / n)
assert round(lp_0, 4) == -10.0706

# Symmetry check: RSS_z(-lam) == RSS_z(lam)
for lam_f in [0.25, 0.5, 1.0, 1.5]:
    def rss_z_float(lam_v: float) -> float:
        vals = [(float(y) ** lam_v - 1.0) / lam_v for y in ys]
        m = sum(vals) / n
        rss_y = sum((v - m) ** 2 for v in vals)
        return rss_y / (8.0 ** (2.0 * (lam_v - 1.0)))

    assert abs(rss_z_float(lam_f) - rss_z_float(-lam_f)) < 1e-9
    assert rss_z_float(lam_f) > rss_z_0

# Likelihood ratio tests vs lambda = 0
chi2_95 = stats.chi2.ppf(0.95, df=1)
assert round(chi2_95, 4) == 3.8415
assert round(chi2_95 / 2.0, 4) == 1.9207

lrt_1 = 2.0 * (lp_0 - lp_1)
p_1 = stats.chi2.sf(lrt_1, df=1)
assert round(lrt_1, 4) == 5.7090 and round(p_1, 4) == 0.0169

lrt_half = 2.0 * (lp_0 - lp_half)
p_half = stats.chi2.sf(lrt_half, df=1)
assert round(lrt_half, 4) == 1.6111 and round(p_half, 4) == 0.2043

# ---------- 2. Your turn ----------
# Part 1: y = 16 at lam in {1, 1/2, 0, -1/2, -1}
assert box_cox_exact(F(16), F(1)) == F(15)
assert box_cox_exact(F(16), F(1, 2)) == F(6)
assert round(math.log(16.0), 4) == 2.7726
assert box_cox_exact(F(16), F(-1, 2)) == F(3, 2)
assert box_cox_exact(F(16), F(-1)) == F(15, 16)

# Part 2: y = (1, 9), gmean = 3
yt_ys = [F(1), F(9)]
assert rss_exact([box_cox_exact(y, F(1)) for y in yt_ys]) == F(32)
assert rss_exact([box_cox_exact(y, F(1, 2)) for y in yt_ys]) == F(8)
assert F(8) * 3 == F(24)
yt_rss_y_0 = 2.0 * (math.log(3.0) ** 2)
yt_rss_z_0 = 9.0 * yt_rss_y_0
assert round(yt_rss_y_0, 4) == 2.4139
assert round(yt_rss_z_0, 4) == 21.7251
assert round(32.0 / yt_rss_y_0, 2) == 13.26
assert round(32.0 / yt_rss_z_0, 2) == 1.47
assert abs((32.0 / yt_rss_y_0) / (32.0 / yt_rss_z_0) - 9.0) < 1e-12

# ---------- 3. Check yourself Q2 ----------
assert round(2.0 * (-42.10 - (-43.05)), 2) == 1.90
assert round(2.0 * (-42.10 - (-47.40)), 2) == 10.60

# ---------- 4. Literal pins & editorial hygiene ----------
pins = [
    "2562.75",
    "-12.9251",
    "-10.8762",
    "614.9799",
    "-10.0706",
    "5.7090",
    "0.0169",
    "1.6111",
    "0.2043",
    "3.8415",
    "1.9207",
    "2.7726",
    "2.4139",
    "21.7251",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"
assert "textbook" not in src_text.lower(), "Found forbidden word 'textbook'"

for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Box" in built_text
    assert "## References {#references}" in built_text

print("PASS: all box-cox-transformation rational calculations, profile likelihood ratios, and hygiene pins verified.")
