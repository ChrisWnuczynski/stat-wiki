"""Recompute every numerical claim in research/content/fisher-z-transformation.md
and verify literal string pins and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "fisher-z-transformation.md"
BUILT_QMD = ROOT / "articles" / "fisher-z-transformation.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def norm_sf(x: float) -> float:
    return 0.5 * math.erfc(x / math.sqrt(2.0))


# ---------- 1. Motivating example: r = 0.90, n = 12 ----------
r_m, n_m = 0.90, 12
se_wald = (1.0 - r_m ** 2) / math.sqrt(n_m)
assert round(se_wald, 4) == 0.0548
w_lo, w_hi = r_m - 1.96 * se_wald, r_m + 1.96 * se_wald
assert round(w_lo, 4) == 0.7925 and round(w_hi, 4) == 1.0075
assert round(r_m - w_lo, 4) == 0.1075

z_m = math.atanh(r_m)
assert abs(z_m - 0.5 * math.log(19.0)) < 1e-15
assert round(z_m, 4) == 1.4722
se_z_m = 1.0 / math.sqrt(n_m - 3)
assert abs(se_z_m - 1.0 / 3.0) < 1e-15
z_m_lo, z_m_hi = z_m - 1.96 * se_z_m, z_m + 1.96 * se_z_m
assert round(z_m_lo, 4) == 0.8189 and round(z_m_hi, 4) == 2.1256
r_m_lo, r_m_hi = math.tanh(z_m_lo), math.tanh(z_m_hi)
assert round(r_m_lo, 4) == 0.6745 and round(r_m_hi, 4) == 0.9720
assert round(r_m - r_m_lo, 4) == 0.2255 and round(r_m_hi - r_m, 4) == 0.0720

# ---------- 2. Worked example Part 1: r = 0.80, n = 28 ----------
r1, n1 = 0.80, 28
z1 = math.atanh(r1)
assert abs(z1 - math.log(3.0)) < 1e-15
assert round(z1, 4) == 1.0986
se1 = 1.0 / math.sqrt(n1 - 3)
assert abs(se1 - 0.20) < 1e-15
hw1 = 1.96 * se1
assert abs(hw1 - 0.3920) < 1e-15
z1_lo, z1_hi = z1 - hw1, z1 + hw1
assert round(z1_lo, 4) == 0.7066 and round(z1_hi, 4) == 1.4906
r1_lo, r1_hi = math.tanh(z1_lo), math.tanh(z1_hi)
assert round(r1_lo, 4) == 0.6085 and round(r1_hi, 4) == 0.9034

# ---------- 3. Worked example Part 2: r1 = 0.80 vs r2 = 0.50, n1 = n2 = 28 ----------
r2, n2 = 0.50, 28
z2 = math.atanh(r2)
assert abs(z2 - 0.5 * math.log(3.0)) < 1e-15
assert round(z2, 4) == 0.5493
diff_z = z1 - z2
assert abs(diff_z - 0.5 * math.log(3.0)) < 1e-15
se_diff = math.sqrt(1.0 / (n1 - 3) + 1.0 / (n2 - 3))
assert abs(se_diff - math.sqrt(2.0) / 5.0) < 1e-15
assert round(se_diff, 4) == 0.2828
z_stat = diff_z / se_diff
assert abs(z_stat - 5.0 * math.log(3.0) / (2.0 * math.sqrt(2.0))) < 1e-14
assert round(z_stat, 4) == 1.9421
p_val = 2.0 * norm_sf(z_stat)
assert round(p_val, 4) == 0.0521

# ---------- 4. Your turn: r = 0.60, n = 67 ----------
r_yt, n_yt = 0.60, 67
z_yt = math.atanh(r_yt)
assert abs(z_yt - math.log(2.0)) < 1e-15
assert round(z_yt, 4) == 0.6931
se_yt = 1.0 / math.sqrt(n_yt - 3)
assert abs(se_yt - 0.125) < 1e-15
hw_yt = 1.96 * se_yt
assert abs(hw_yt - 0.2450) < 1e-15
z_yt_lo, z_yt_hi = z_yt - hw_yt, z_yt + hw_yt
assert round(z_yt_lo, 4) == 0.4481 and round(z_yt_hi, 4) == 0.9381
assert round(math.tanh(z_yt_lo), 4) == 0.4204 and round(math.tanh(z_yt_hi), 4) == 0.7344

# ---------- 5. Misconception: averaging r = 0.20 and r = 0.80 ----------
za, zb = math.atanh(0.20), math.atanh(0.80)
assert abs(za - 0.5 * math.log(1.5)) < 1e-15 and round(za, 4) == 0.2027
zbar = 0.5 * (za + zb)
assert abs(zbar - 0.25 * math.log(13.5)) < 1e-15 and round(zbar, 4) == 0.6507
assert round(math.tanh(zbar), 4) == 0.5721

# ---------- 6. Check yourself Q1 ----------
assert round(math.atanh(0.50), 4) == 0.5493
assert abs(1.0 / math.sqrt(103 - 3) - 0.10) < 1e-15

# ---------- 7. Literal pins & editorial hygiene ----------
pins = [
    "[0.7925,\\, 1.0075]",
    "[0.6745,\\, 0.9720]",
    "[0.6085,\\, 0.9034]",
    "\\frac{5\\ln 3}{2\\sqrt{2}} \\approx 1.9421",
    "0.0521",
    "[0.4204,\\, 0.7344]",
    "0.5721",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"
assert "textbook" not in src_text.lower(), "Found forbidden word 'textbook'"

for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Fisher" in built_text
    assert "## References {#references}" in built_text

print("PASS: all fisher-z-transformation calculations, intervals, two-sample Z-test, pooling, and hygiene pins verified.")
