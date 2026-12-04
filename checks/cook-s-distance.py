"""Recompute every numerical claim in research/content/cook-s-distance.md from
exact rational arithmetic (fractions.Fraction) and verify literal string pins
and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "cook-s-distance.md"
BUILT_QMD = ROOT / "articles" / "cook-s-distance.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def slr_diagnostics(xs: list[F | int], ys: list[F | int]) -> dict:
    """Exact rational OLS and deletion diagnostics for simple linear regression (p=2)."""
    n = len(xs)
    assert len(ys) == n and n > 2
    x = [F(v) for v in xs]
    y = [F(v) for v in ys]
    xbar = sum(x) / n
    ybar = sum(y) / n
    sxx = sum((xi - xbar) ** 2 for xi in x)
    sxy = sum((xi - xbar) * (yi - ybar) for xi, yi in zip(x, y))
    syy = sum((yi - ybar) ** 2 for yi in y)
    b1 = sxy / sxx
    b0 = ybar - b1 * xbar
    yhat = [b0 + b1 * xi for xi in x]
    e = [yi - yhi for yi, yhi in zip(y, yhat)]
    rss = sum(ei ** 2 for ei in e)
    assert rss == syy - (sxy ** 2) / sxx
    s2 = rss / (n - 2)
    h = [F(1, n) + ((xi - xbar) ** 2) / sxx for xi in x]
    assert sum(h) == F(2)
    r2 = [(ei ** 2) / (s2 * (1 - hi)) for ei, hi in zip(e, h)]
    r = [math.copysign(math.sqrt(float(r2i)), float(ei)) if ei != 0 else 0.0 for ei, r2i in zip(e, r2)]
    D = [(r2i / 2) * (hi / (1 - hi)) for r2i, hi in zip(r2, h)]

    # Verify each D_i directly by explicit leave-one-out refitting
    loo_betas = []
    for i in range(n):
        xm = [x[j] for j in range(n) if j != i]
        ym = [y[j] for j in range(n) if j != i]
        xbm = sum(xm) / (n - 1)
        ybm = sum(ym) / (n - 1)
        sxxm = sum((v - xbm) ** 2 for v in xm)
        sxym = sum((vx - xbm) * (vy - ybm) for vx, vy in zip(xm, ym))
        b1m = sxym / sxxm
        b0m = ybm - b1m * xbm
        loo_betas.append((b0m, b1m))
        yhat_m = [b0m + b1m * xi for xi in x]
        d_direct = sum((yhat[j] - yhat_m[j]) ** 2 for j in range(n)) / (2 * s2)
        assert d_direct == D[i], f"LOO mismatch at i={i}: {d_direct} != {D[i]}"

    return {
        "n": n, "xbar": xbar, "ybar": ybar, "sxx": sxx, "sxy": sxy, "syy": syy,
        "b0": b0, "b1": b1, "yhat": yhat, "e": e, "rss": rss, "s2": s2,
        "h": h, "r2": r2, "r": r, "D": D, "loo_betas": loo_betas,
    }


# ---------- 1. Motivating Example: Regimes A, B, C ----------
x_mot = [-2, -1, 0, 1, 7]

# Regime A: good leverage point (7, 4)
regA = slr_diagnostics(x_mot, [-1, -2, 1, 0, 4])
assert regA["xbar"] == 1 and regA["sxx"] == 50
assert regA["h"] == [F(19, 50), F(14, 50), F(11, 50), F(10, 50), F(46, 50)]
assert (regA["b0"], regA["b1"]) == (F(-1, 5), F(3, 5))
assert regA["e"][4] == 0 and regA["r2"][4] == 0 and regA["D"][4] == 0

# Regime B: central vertical outlier (1, 4)
regB = slr_diagnostics(x_mot, [-1, -2, 1, 4, 4])
assert (regB["b0"], regB["b1"]) == (F(3, 5), F(3, 5))
assert regB["e"][3] == F(14, 5)
assert regB["h"][3] == F(1, 5)
assert regB["r2"][3] == F(147, 64)
assert abs(regB["r"][3] - 7 * math.sqrt(3) / 8) < 1e-14
assert round(regB["r"][3], 3) == 1.516
assert regB["D"][3] == F(147, 512)
assert round(float(regB["D"][3]), 3) == 0.287

# Regime C: high-leverage outlier (7, 7)
regC = slr_diagnostics(x_mot, [-1, -2, 1, 0, 7])
assert regC["sxx"] == 50 and regC["sxy"] == 48 and regC["syy"] == 50
assert (regC["b0"], regC["b1"]) == (F(1, 25), F(24, 25))
assert regC["rss"] == F(98, 25) and regC["s2"] == F(98, 75)
assert regC["e"] == [F(22, 25), F(-27, 25), F(24, 25), F(-25, 25), F(6, 25)]
assert regC["D"] == [
    F(13794, 47089),
    F(27, 112),
    F(1056, 8281),
    F(375, 3136),
    F(621, 196),
]
assert [round(float(d), 3) for d in regC["D"]] == [0.293, 0.241, 0.128, 0.120, 3.168]
assert [round(rv, 3) for rv in regC["r"]] == [0.978, -1.113, 0.951, -0.978, 0.742]
assert regC["loo_betas"][4] == (F(-1, 5), F(3, 5))
assert round(float(regC["D"][4]), 4) == 3.1684

# Regime C: DFFITS_5 and exact bridge identity
rss_m5 = regC["rss"] - (regC["e"][4] ** 2) / (1 - regC["h"][4])
assert rss_m5 == F(16, 5)
s2_m5 = rss_m5 / 2
assert s2_m5 == F(8, 5)
t5_sq = (regC["e"][4] ** 2) / (s2_m5 * (1 - regC["h"][4]))
assert t5_sq == F(9, 20)
t5 = math.sqrt(float(t5_sq))
assert abs(t5 - 3 * math.sqrt(5) / 10) < 1e-15 and round(t5, 4) == 0.6708
dffits5_sq = t5_sq * (regC["h"][4] / (1 - regC["h"][4]))
assert dffits5_sq == F(207, 40)
dffits5 = math.sqrt(float(dffits5_sq))
assert abs(dffits5 - 3 * math.sqrt(230) / 20) < 1e-14 and round(dffits5, 4) == 2.2749
assert (dffits5_sq / 2) * (s2_m5 / regC["s2"]) == regC["D"][4]

# ---------- 2. Your turn (n=4, p=2) ----------
yt = slr_diagnostics([-1, -1, 1, 5], [0, 2, 4, 6])
assert yt["xbar"] == 1 and yt["ybar"] == 3 and yt["sxx"] == 24 and yt["sxy"] == 20
assert (yt["b0"], yt["b1"]) == (F(13, 6), F(5, 6))
assert yt["rss"] == F(10, 3) and yt["s2"] == F(5, 3)
assert yt["h"][3] == F(11, 12) and yt["e"][3] == F(-1, 3)
assert yt["r2"][3] == F(4, 5) and yt["D"][3] == F(22, 5)
assert yt["loo_betas"][3] == (F(5, 2), F(3, 2))

# ---------- 3. Common Misconceptions: Masking pair ----------
mask = slr_diagnostics([-2, -1, 0, 1, 7, 7], [-1, -2, 1, 0, 7, 7])
assert mask["xbar"] == 2 and mask["sxx"] == 80
assert (mask["b0"], mask["b1"]) == (F(1, 20), F(39, 40))
assert mask["s2"] == F(79, 80)
assert mask["h"][4] == F(23, 48) and mask["h"][5] == F(23, 48)
assert mask["e"][4] == F(1, 8) and mask["e"][5] == F(1, 8)
assert mask["D"][4] == F(138, 9875) and mask["D"][5] == F(138, 9875)
assert round(float(mask["D"][4]), 3) == 0.014
# Subset Cook's distance D_{5,6}
yhat_sub = [F(-1, 5) + F(3, 5) * xi for xi in [-2, -1, 0, 1, 7, 7]]
d_pair = sum((mask["yhat"][j] - yhat_sub[j]) ** 2 for j in range(6)) / (2 * mask["s2"])
assert d_pair == F(690, 79)
assert round(float(d_pair), 3) == 8.734

# ---------- 4. Check yourself Q1 & Q2 ----------
# Q1: n=20, p=3, r_i=-2, h_ii=1/4
d_q1 = (F((-2) ** 2, 3)) * (F(1, 4) / F(3, 4))
assert d_q1 == F(4, 9) and round(float(d_q1), 4) == 0.4444
t_q1 = -2 * math.sqrt(16 / (17 - 4))
assert abs(t_q1 - (-8 * math.sqrt(13) / 13)) < 1e-14 and round(t_q1, 4) == -2.2188
dffits_q1 = t_q1 * math.sqrt(1 / 3)
assert abs(dffits_q1 - (-8 * math.sqrt(39) / 39)) < 1e-14 and round(dffits_q1, 4) == -1.2810

# Q2: n=10, p=2, h_ii=1/2, e_i=0 -> s2_(-i) / s2 = 8/7
assert round(float(F(8, 7) - 1) * 100, 1) == 14.3

# ---------- 5. Literal pin & editorial hygiene checks ----------
pins = [
    "147/512 \\approx 0.287",
    "621/196 \\approx 3.168",
    r"\frac{r_i^2}{p}\cdot\frac{h_{ii}}{1 - h_{ii}}",
    "13{,}794/47{,}089",
    "27/112",
    "1056/8281",
    "375/3136",
    r"\frac{621}{196} \approx 3.1684",
    r"\frac{3\sqrt{230}}{20} \approx 2.2749",
    r"\frac{22}{5} = 4.4",
    r"\frac{138}{9875} \approx 0.014",
    "690/79 \\approx 8.734",
    r"\frac{4}{9} \approx 0.4444",
    r"-\frac{8\sqrt{13}}{13} \approx -2.2188",
    r"-\frac{8\sqrt{39}}{39} \approx -1.2810",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

# No parenthetical (YYYY) years in prose
assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"

# No {{cite:...}} inside Answer callouts
for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Cook's distance" in built_text
    assert "## References {#references}" in built_text

print("PASS: all cook-s-distance rational calculations, LOO verifications, masking counterexample, and hygiene pins verified.")
