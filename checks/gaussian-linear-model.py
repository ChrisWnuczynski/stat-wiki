"""Check the five-point Gaussian linear fit, the t comparison, and the protected four-point exercise."""

import math
from pathlib import Path
import numpy as np
from numpy.linalg import inv
from scipy.stats import t

root = Path(__file__).resolve().parents[1]
page = (root / "articles/gaussian-linear-model.qmd").read_text()
body = page.split("## See also", 1)[0]
visible = body.split("## Check yourself", 1)[0]
check_yourself = body.split("## Check yourself", 1)[1].split("## History", 1)[0]

# Visible five-point fit: x=(0,1,2,3,4), y=(0,0,1,3,2).
x = np.array([0.0, 1, 2, 3, 4])
n = len(x)
X = np.column_stack([np.ones(n), x])
xtx = X.T @ X
assert np.allclose(xtx, [[5, 10], [10, 30]])
assert int(round(np.linalg.det(xtx))) == 50
xtx_inv = inv(xtx)
assert np.allclose(xtx_inv, [[0.6, -0.2], [-0.2, 0.1]])

y = np.array([0.0, 0, 1, 3, 2])
beta = xtx_inv @ (X.T @ y)
assert np.allclose(beta, [-0.2, 0.7])
fitted = X @ beta
assert np.allclose(fitted, [-0.2, 0.5, 1.2, 1.9, 2.6])
resid = y - fitted
assert np.allclose(resid, [0.2, -0.5, -0.2, 1.1, -0.6])
sse = float(resid @ resid)
assert abs(sse - 1.9) < 1e-12
df = n - 2
assert df == 3
s2 = sse / df
assert abs(s2 - 19 / 30) < 1e-12
assert round(s2, 4) == 0.6333
se = math.sqrt(s2 * xtx_inv[1, 1])
assert abs(se - math.sqrt(19 / 300)) < 1e-12
assert round(se, 5) == 0.25166
ratio = beta[1] / se
assert round(ratio, 5) == 2.78152
assert ratio > 1.96
tc = t.ppf(0.975, df)
assert round(tc, 5) == 3.18245
assert ratio < tc
margin = tc * se
assert round(margin, 4) == 0.8009
assert round(beta[1] - margin, 4) == -0.1009
assert round(beta[1] + margin, 4) == 1.5009
assert beta[1] - margin < 0 < beta[1] + margin
assert round(2 * se, 4) == 0.5033

# Independent cross-check of the fit with a least-squares solver.
lstsq_beta = np.linalg.lstsq(X, y, rcond=None)[0]
assert np.allclose(lstsq_beta, beta)

# Duplicated-predictor illustration in Assumptions and limits: rows (1, x, x).
Xdup = np.column_stack([np.ones(n), x, x])
assert np.linalg.matrix_rank(Xdup) == 2
assert abs(np.linalg.det(Xdup.T @ Xdup)) < 1e-9
bdup = np.linalg.pinv(Xdup) @ y
assert abs(bdup[0] - -0.2) < 1e-10
assert abs(bdup[1] + bdup[2] - 0.7) < 1e-10
assert abs(float((y - Xdup @ bdup) @ (y - Xdup @ bdup)) - 1.9) < 1e-10

# "Your turn": y=(2,1,2,4,3) at the same x.
y2 = np.array([2.0, 1, 2, 4, 3])
beta2 = xtx_inv @ (X.T @ y2)
assert abs(beta2[1] - 0.5) < 1e-10
sse2 = float((y2 - X @ beta2) @ (y2 - X @ beta2))
assert abs(sse2 - 2.7) < 1e-10
assert abs(sse2 / df - 0.9) < 1e-12
assert abs(math.sqrt(0.9 * xtx_inv[1, 1]) - 0.3) < 1e-12

# Protected Check-yourself exercise (ex-inf-normal-equations): four observations,
# slope 0.6, SE 0.1414, t on 2 df. The answer stays byte-identical, so verify it too.
x4 = np.array([0.0, 1, 2, 3])
X4 = np.column_stack([np.ones(4), x4])
xtx4_inv = inv(X4.T @ X4)
assert int(round(np.linalg.det(X4.T @ X4))) == 20
assert abs(xtx4_inv[1, 1] - 0.2) < 1e-12
y4 = np.array([0.0, 1, 1, 2])
beta4 = xtx4_inv @ (X4.T @ y4)
assert np.allclose(beta4, [0.1, 0.6])
sse4 = float((y4 - X4 @ beta4) @ (y4 - X4 @ beta4))
assert abs(sse4 - 0.2) < 1e-12
assert abs(sse4 / 2 - 0.1) < 1e-12
se4 = math.sqrt(0.1 * 0.2)
assert abs(se4 - math.sqrt(1 / 50)) < 1e-12
assert round(se4, 4) == 0.1414
ratio4 = 0.6 / se4
assert abs(ratio4 - 3 * math.sqrt(2)) < 1e-12
assert round(ratio4, 3) == 4.243
tc4 = t.ppf(0.975, 2)
assert round(tc4, 4) == 4.3027
assert ratio4 < tc4

# Printed values on the visible page.
for printed in (
    "0.7", "0.6", "0.1", "50", "19/300", "19/30", "0.6333", "0.25166",
    "2.78152", "3.18245", "0.8009", "-0.1009", "1.5009", "0.5033",
    "0.9", "0.3", "2.7", "1.9", "five-point",
):
    assert printed in visible, printed
# The four-point exercise numbers appear only in Check yourself, never in the visible example.
for printed in ("0.1414", "4.243", "4.3027"):
    assert printed in check_yourself, printed
    assert printed not in visible, printed
# Old four-point literals removed from the page.
for old in ("0.6085", "1.2085", "0.2828", "0.4243", "four-point"):
    assert old not in body, old

assert body.count('title="Proof"') == 1
assert "**Your turn.**" in body and "## Check yourself" in body
assert body.count('title="Answer"') >= 3
for qid in ("ex-inf-normal-equations", "ex-reg-nichisq"):
    assert f"../questions/{qid}.qmd" in page
assert 'data-cite-key="hastie_esl2009"' in body
print("gaussian linear model checks passed")
