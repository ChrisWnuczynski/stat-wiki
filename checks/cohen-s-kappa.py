"""Recompute every numerical claim in research/content/cohen-s-kappa.md
from exact rational arithmetic (fractions.Fraction) and verify literal string pins
and editorial hygiene. Exit 0 only if all assertions pass.
"""
from __future__ import annotations

from fractions import Fraction as F
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SRC_MD = ROOT / "research" / "content" / "cohen-s-kappa.md"
BUILT_QMD = ROOT / "articles" / "cohen-s-kappa.qmd"

assert SRC_MD.is_file(), f"Missing {SRC_MD}"
src_text = SRC_MD.read_text(encoding="utf-8")


def kappa_exact(mat: list[list[int]], weights: list[list[F]] | None = None) -> dict:
    k = len(mat)
    n = sum(sum(row) for row in mat)
    p = [[F(mat[i][j], n) for j in range(k)] for i in range(k)]
    r_m = [sum(p[i]) for i in range(k)]
    c_m = [sum(p[i][j] for i in range(k)) for j in range(k)]
    if weights is None:
        w = [[F(1) if i == j else F(0) for j in range(k)] for i in range(k)]
    else:
        w = weights
    po = sum(w[i][j] * p[i][j] for i in range(k) for j in range(k))
    pe = sum(w[i][j] * r_m[i] * c_m[j] for i in range(k) for j in range(k))
    kap = (po - pe) / (1 - pe)
    po_max = sum(min(r_m[i], c_m[i]) for i in range(k))
    k_max = (po_max - pe) / (1 - pe)
    return {"n": n, "po": po, "pe": pe, "kap": kap, "po_max": po_max, "k_max": k_max}


# ---------- 1. Motivating example: Tables A, B, C ----------
tA = kappa_exact([[45, 5], [5, 45]])
assert tA["po"] == F(9, 10) and tA["pe"] == F(1, 2) and tA["kap"] == F(4, 5)

tB = kappa_exact([[5, 5], [5, 85]])
assert tB["po"] == F(9, 10) and tB["pe"] == F(41, 50) and tB["kap"] == F(4, 9)
assert round(float(tB["kap"]), 4) == 0.4444

tC = kappa_exact([[1, 9], [9, 81]])
assert tC["po"] == F(41, 50) and tC["pe"] == F(41, 50) and tC["kap"] == F(0)

# ---------- 2. Worked example: 3x3 ordinal severity table (n=100) ----------
m3 = [
    [30, 10, 0],
    [5, 25, 5],
    [0, 5, 20],
]
w_lin = [[F(1) - F(abs(i - j), 2) for j in range(3)] for i in range(3)]
w_quad = [[F(1) - F((i - j) ** 2, 4) for j in range(3)] for i in range(3)]

u3 = kappa_exact(m3)
assert u3["po"] == F(3, 4) and u3["pe"] == F(137, 400)
assert u3["kap"] == F(163, 263) and round(float(u3["kap"]), 4) == 0.6198
assert u3["po_max"] == F(19, 20) and u3["k_max"] == F(243, 263)
assert round(float(u3["k_max"]), 4) == 0.9240

l3 = kappa_exact(m3, w_lin)
assert l3["po"] == F(7, 8) and l3["pe"] == F(231, 400)
assert l3["kap"] == F(119, 169) and round(float(l3["kap"]), 4) == 0.7041

q3 = kappa_exact(m3, w_quad)
assert q3["po"] == F(15, 16) and q3["pe"] == F(139, 200)
assert q3["kap"] == F(97, 122) and round(float(q3["kap"]), 4) == 0.7951

# ---------- 3. Your turn: 2x2 table (n=80) ----------
yt = kappa_exact([[32, 8], [4, 36]])
assert yt["n"] == 80 and yt["po"] == F(17, 20) and yt["pe"] == F(1, 2)
assert yt["kap"] == F(7, 10) and yt["po_max"] == F(19, 20) and yt["k_max"] == F(9, 10)

# ---------- 4. Feinstein-Cicchetti Paradoxes ----------
p1 = kappa_exact([[90, 4], [5, 1]])
assert p1["po"] == F(91, 100) and p1["pe"] == F(112, 125)
assert p1["kap"] == F(7, 52) and round(float(p1["kap"]), 4) == 0.1346

p2_sym = kappa_exact([[45, 15], [15, 25]])
assert p2_sym["po"] == F(7, 10) and p2_sym["pe"] == F(13, 25) and p2_sym["kap"] == F(3, 8)

p2_asym = kappa_exact([[45, 30], [0, 25]])
assert p2_asym["po"] == F(7, 10) and p2_asym["pe"] == F(19, 40)
assert p2_asym["kap"] == F(3, 7) and round(float(p2_asym["kap"]), 4) == 0.4286
assert p2_asym["kap"] > p2_sym["kap"]

# ---------- 5. Check yourself Q1, Q2 ----------
assert (F(85, 100) - F(1, 2)) / (1 - F(1, 2)) == F(7, 10)
r_q2 = [F(4, 10), F(6, 10)]
c_q2 = [F(7, 10), F(3, 10)]
po_max_q2 = sum(min(r_q2[i], c_q2[i]) for i in range(2))
pe_q2 = sum(r_q2[i] * c_q2[i] for i in range(2))
k_max_q2 = (po_max_q2 - pe_q2) / (1 - pe_q2)
assert po_max_q2 == F(7, 10) and pe_q2 == F(23, 50) and k_max_q2 == F(4, 9)

# ---------- 6. Literal pins & editorial hygiene ----------
pins = [
    r"\frac{4}{5} = 0.80",
    r"\frac{4}{9} \approx 0.4444",
    r"\frac{163}{263} \approx 0.6198",
    r"\frac{243}{263} \approx 0.9240",
    r"\frac{119}{169} \approx 0.7041",
    r"\frac{97}{122} \approx 0.7951",
    r"\frac{7}{10} = 0.70",
    r"\frac{9}{10} = 0.90",
    r"\frac{7}{52} \approx 0.1346",
    r"\frac{3}{8} = 0.3750",
    r"\frac{3}{7} \approx 0.4286",
]
for pin in pins:
    assert pin in src_text, f"Missing pin in source markdown: {pin}"

assert not re.search(r"\((19|20)\d{2}\)", src_text), "Found parenthetical (YYYY) year in prose"
assert "textbook" not in src_text.lower(), "Found forbidden word 'textbook'"

for block in re.findall(r'::: \{\.callout-tip collapse="true" title="Answer"\}(.*?):::', src_text, flags=re.S):
    assert "{{cite:" not in block, "Found citation inside Answer callout"

if BUILT_QMD.is_file():
    built_text = BUILT_QMD.read_text(encoding="utf-8")
    assert "Cohen's kappa" in built_text
    assert "## References {#references}" in built_text

print("PASS: all cohen-s-kappa rational calculations, weighted kappas, paradoxes, and hygiene pins verified.")
