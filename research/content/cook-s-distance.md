## Lead context

In [ordinary least squares](ordinary-least-squares.qmd) regression, a single observation can distort the entire fitted hyperplane without leaving a large raw [residual](error-and-residual.qmd), because an extreme predictor vector pulls the regression surface toward itself.{{cite:cook1977}} (pp. 15–16){{cite:weisberg2014}} (Ch. 9, §9.5, pp. 218–220) Cook's distance summarises the combined influence of observation $i$ on all $n$ fitted values — and equivalently on the entire $p$-dimensional estimated coefficient vector $\hat{\beta}$ — as a single non-negative quadratic form measuring how far the leave-one-out estimate $\hat{\beta}_{(-i)}$ moves from the full-sample estimate $\hat{\beta}$ in the metric of the estimated sampling covariance matrix $s^2(X^\top X)^{-1}$.{{cite:cook1977}} (pp. 15–16){{cite:weisberg2014}} (Ch. 9, §9.5.1, p. 220)

Although defined through leave-one-out refitting, a rank-one matrix update reduces $D_i$ to a closed-form product of two diagnostics from a single full-sample fit: the squared internally studentised residual $r_i^2$, which gauges vertical discrepancy from the regression plane, and the [leverage](leverage.qmd) odds factor $h_{ii}/(1 - h_{ii})$, which gauges how far observation $i$'s predictor coordinates sit from the centre of the design matrix.{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.3, p. 221){{cite:dodge2008}} (pp. 241, 307) Influence therefore requires both leverage and discrepancy: neither a remote predictor value lying on the trend nor a large vertical [outlier](outlier.qmd) near the predictor centroid suffices on its own to produce a large Cook's distance.{{cite:cook1979}} (pp. 169–171){{cite:weisberg2014}} (Ch. 9, §9.5.1, pp. 220–221)

Because the quadratic form matches the shape of the normal-theory joint confidence ellipsoid for $\beta$, R. Dennis Cook calibrated $D_i$ against quantiles of the [F-distribution](f-distribution.qmd) $F_{p,\,n-p}$ — while stressing that $D_i$ itself does not follow an $F$ distribution and serves as a descriptive diagnostic rather than a formal hypothesis test.{{cite:cook1977}} (pp. 15–16){{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221) Alongside closely related deletion diagnostics such as `DFFITS` and `DFBETAS`, it remains a standard first-line check in [multiple linear regression](multiple-linear-regression.qmd), subject to the caveat that clusters of two or more nearby influential observations can mask each other under single-case deletion.{{cite:belsley_kuh_welsch1980}} (Ch. 2, pp. 13–17){{cite:weisberg2014}} (Ch. 9, §9.5.4, p. 224)

## Motivating example — Three regimes of leverage and discrepancy

Inspecting raw residuals $e_i = y_i - \hat{y}_i$ or hat-matrix leverages $h_{ii}$ in isolation misses how the two quantities interact to move a fitted line.{{cite:cook1979}} (pp. 169–171){{cite:weisberg2014}} (Ch. 9, §9.5, pp. 218–220) Consider a [simple linear regression](simple-linear-regression.qmd) ($p = 2$) on $n = 5$ observations with fixed predictor values $x = (-2, -1, 0, 1, 7)$, which have mean $\bar{x} = 1$, centred deviations $x_i - \bar{x} = (-3, -2, -1, 0, 6)$, and sum of squares $S_{xx} = \sum_{i=1}^5 (x_i - \bar{x})^2 = 50$. Because leverage $h_{ii} = \frac{1}{n} + \frac{(x_i - \bar{x})^2}{S_{xx}}$ depends solely on $X$, every dataset with these predictors shares the exact same leverages: $h_{44} = 1/5 = 0.20$ (the minimum possible value $1/n$, at $x_4 = \bar{x} = 1$) and $h_{55} = 1/5 + 36/50 = 23/25 = 0.92$ (close to the upper bound $1$, giving leverage odds $h_{55}/(1 - h_{55}) = 23/2 = 11.5$).{{cite:dodge2008}} (pp. 241, 307)

Fit the first four observations $(-2, -1), (-1, -2), (0, 1), (1, 0)$ alone: their OLS line is $\hat{y} = -0.20 + 0.60x$, which predicts $4$ at $x_5 = 7$. Now compare three choices of the five-point response vector $y$:

- **Regime A (high-leverage point on the trend):** $y^{(A)} = (-1, -2, 1, 0, 4)$, so observation $5$ sits at $(7, 4)$, exactly on the four-point line. Adding observation $5$ leaves $\hat{\beta} = (-0.20, 0.60)$ completely unchanged; $e_5 = 0$, $r_5 = 0$, and $D_5 = 0$ despite $h_{55} = 0.92$.
- **Regime B (central vertical outlier):** $y^{(B)} = (-1, -2, 1, 4, 4)$, perturbing observation $4$ upward by $+4$ units at $x_4 = \bar{x} = 1$. Because $x_4 - \bar{x} = 0$, the perturbation does not alter $S_{xy} = 30$: the fitted slope remains $\hat{\beta}_1 = 0.60$, while the intercept shifts by $+4/5 = +0.80$ to $\hat{\beta}_0 = 0.60$. Observation $4$ displays a large raw residual $e_4 = 14/5 = 2.80$ and studentised residual $r_4 = 7\sqrt{3}/8 \approx 1.516$, yet its low leverage ($h_{44}/(1 - h_{44}) = 1/4$) keeps Cook's distance modest at $D_4 = 147/512 \approx 0.287$.
- **Regime C (high-leverage outlier):** $y^{(C)} = (-1, -2, 1, 0, 7)$, perturbing observation $5$ upward by only $+3$ units at $x_5 = 7$. The extreme predictor pulls the fitted line sharply upward to $\hat{y} = 0.04 + 0.96x$ — inflating the slope by $60\%$ from $0.60$ to $0.96$ — and in doing so shrinks its own raw residual to $e_5 = 6/25 = 0.24$, smaller in magnitude than all four other residuals ($|e_1| = 0.88$, $|e_2| = 1.08$, $|e_3| = 0.96$, $|e_4| = 1.00$). Even its studentised residual $r_5 = 3\sqrt{3}/7 \approx 0.742$ looks benign, yet the leverage multiplier $h_{55}/(1 - h_{55}) = 11.5$ drives Cook's distance to $D_5 = 621/196 \approx 3.168$ — more than eleven times larger than Regime B.

| Regime | Perturbed point | Fitted line $\hat{\beta}_0 + \hat{\beta}_1 x$ | Leverage $h_{ii}$ | Raw residual $e_i$ | Studentised $r_i$ | Cook's $D_i$ |
|---|---|---|---:|---:|---:|---:|
| A: Good leverage | $i = 5$: $(7, 4)$ | $-0.20 + 0.60x$ | $0.92$ | $0.00$ | $0.000$ | $0.000$ |
| B: Vertical outlier at $\bar{x}$ | $i = 4$: $(1, 4)$ | $0.60 + 0.60x$ | $0.20$ | $2.80$ | $1.516$ | $0.287$ |
| C: High-leverage outlier | $i = 5$: $(7, 7)$ | $0.04 + 0.96x$ | $0.92$ | $0.24$ | $0.742$ | $3.168$ |

Regime C illustrates why raw residual plots fail on high-leverage points: a point with $h_{ii}$ near $1$ bends the fitted hyperplane onto itself, hiding its own discrepancy in $e_i$ while distorting every coefficient. Cook's distance reverses that self-masking by weighting $r_i^2$ by $h_{ii}/(1 - h_{ii})$.{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.1, pp. 220–221)

## Intuition

Consider the classical linear model $y = X\beta + \varepsilon$ with $n \times p$ full-column-rank design matrix $X$, $\E[\varepsilon] = 0$, and $\Cov(\varepsilon) = \sigma^2 I_n$, fitted by OLS as $\hat{\beta} = (X^\top X)^{-1} X^\top y$ with fitted-value vector $\hat{y} = X\hat{\beta} = Hy$, where $H = X(X^\top X)^{-1} X^\top$ is the symmetric idempotent **hat matrix** ($H^\top = H$, $H^2 = H$).{{cite:dodge2008}} (p. 241){{cite:weisberg2014}} (Ch. 9, §9.1.2, p. 206)

To ask how strongly observation $i$ drives the fitted model, delete row $i$ from $(X, y)$, refit OLS to obtain $\hat{\beta}_{(-i)}$, and compare the resulting predictions $\hat{y}_{(-i)} = X\hat{\beta}_{(-i)}$ across all $n$ design points against the original predictions $\hat{y} = X\hat{\beta}$. Measuring that shift by its squared Euclidean norm gives $\|\hat{y} - \hat{y}_{(-i)}\|_2^2 = (\hat{\beta} - \hat{\beta}_{(-i)})^\top X^\top X (\hat{\beta} - \hat{\beta}_{(-i)})$. Dividing by $p s^2$ — where $s^2 = \frac{1}{n - p}\sum_{j=1}^n e_j^2$ is the full-sample residual mean square — makes the quantity dimensionless, invariant to invertible linear reparameterisations of the columns of $X$, and directly comparable to the quadratic form defining the joint $(1 - \alpha)$ confidence ellipsoid for $\beta$:{{cite:cook1977}} (pp. 15–16){{cite:weisberg2014}} (Ch. 9, §9.5.1, p. 220)

$$\left\{\beta \in \mathbb{R}^p : \frac{(\hat{\beta} - \beta)^\top X^\top X (\hat{\beta} - \beta)}{p s^2} \le F_{p,\,n-p;\,1-\alpha}\right\}.$$

Geometrically, $D_i$ asks: *if we drop observation $i$, which full-sample confidence contour around $\hat{\beta}$ does the new estimate $\hat{\beta}_{(-i)}$ land on?* If $D_i$ is tiny (say below the $10\%$ quantile of $F_{p,\,n-p}$), deleting observation $i$ barely nudges $\hat{\beta}$ inside its own sampling uncertainty; if $D_i$ approaches or exceeds the median $F_{p,\,n-p;\,0.50} \approx 1$, removing a single data point shifts the entire estimate outside the $50\%$ confidence ellipsoid computed from the full dataset, signalling that substantive conclusions depend heavily on that single case.{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221)

## Definition

Let $y = X\beta + \varepsilon$ be a linear regression model with $n > p$ observations, full-column-rank $n \times p$ design matrix $X$ (with rows $x_1^\top, \dots, x_n^\top$), OLS estimator $\hat{\beta} = (X^\top X)^{-1} X^\top y$, residuals $e = y - X\hat{\beta} = (I_n - H)y$, residual mean square $s^2 = \frac{e^\top e}{n - p}$, and hat-matrix diagonal entries (leverages) $h_{ii} = x_i^\top (X^\top X)^{-1} x_i \in [0, 1]$ satisfying $\sum_{i=1}^n h_{ii} = \operatorname{tr}(H) = p$.{{cite:dodge2008}} (p. 241){{cite:weisberg2014}} (Ch. 9, §9.1.2, p. 206)

For any observation $i$ with $h_{ii} < 1$, let $\hat{\beta}_{(-i)} = (X_{(-i)}^\top X_{(-i)})^{-1} X_{(-i)}^\top y_{(-i)}$ denote the OLS estimate obtained after deleting the $i$-th row of $(X, y)$, and let $\hat{y}_{(-i)} = X\hat{\beta}_{(-i)}$ be the vector of fitted values at all $n$ original design points evaluated at $\hat{\beta}_{(-i)}$. **Cook's distance** for observation $i$ is defined by the two algebraically identical expressions:{{cite:cook1977}} (eqs. 2–3, pp. 15–16){{cite:weisberg2014}} (Ch. 9, §9.5.1, eq. 9.15, p. 220)

$$D_i = \frac{(\hat{\beta}_{(-i)} - \hat{\beta})^\top X^\top X (\hat{\beta}_{(-i)} - \hat{\beta})}{p s^2} = \frac{\|\hat{y}_{(-i)} - \hat{y}\|_2^2}{p s^2} = \frac{\sum_{j=1}^n (\hat{y}_{j,(-i)} - \hat{y}_j)^2}{p s^2}.$$

Using the **internally studentised residual** $r_i = \frac{e_i}{s\sqrt{1 - h_{ii}}}$ (which normalises $e_i$ by its estimated standard deviation under $\Var(e_i) = \sigma^2(1 - h_{ii})$), Cook's distance admits the exact one-pass computational form:{{cite:cook1977}} (eq. 5, p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.3, eq. 9.16, p. 221)

$$D_i = \frac{r_i^2}{p}\cdot\frac{h_{ii}}{1 - h_{ii}} = \frac{e_i^2}{p s^2}\cdot\frac{h_{ii}}{(1 - h_{ii})^2}.$$

When $h_{ii} = 1$, deleting row $i$ drops the rank of $X_{(-i)}$ below $p$, so $\hat{\beta}_{(-i)}$ is not uniquely defined and $D_i$ is undefined (equivalently, $e_i = 0$ identically because the model interpolates observation $i$ with zero degrees of freedom).{{cite:cook1979}} (p. 170){{cite:weisberg2014}} (Ch. 9, §9.1.2, p. 206)

### Generalisation to subset deletion

For any index subset $I \subset \{1, \dots, n\}$ of size $m = |I|$ such that $X_{(-I)}$ retains full column rank $p$, Cook's subset distance measures the joint influence of deleting all $m$ observations in $I$ simultaneously:{{cite:cook1979}} (p. 170){{cite:weisberg2014}} (Ch. 9, §9.5.4, p. 224)

$$D_I = \frac{(\hat{\beta}_{(-I)} - \hat{\beta})^\top X^\top X (\hat{\beta}_{(-I)} - \hat{\beta})}{p s^2} = \frac{e_I^\top (I_m - H_{II})^{-1} H_{II} (I_m - H_{II})^{-1} e_I}{p s^2},$$

where $e_I$ is the $m \times 1$ subvector of residuals and $H_{II}$ is the $m \times m$ principal submatrix of $H$ indexed by $I$. Setting $I = \{i\}$ ($m = 1$) recovers the single-case formula immediately.

## Properties — Sherman–Morrison deletion proof, exact vs. heuristic calibration and links to DFFITS

### Proof of the one-pass identity via Sherman–Morrison

Because $X_{(-i)}^\top X_{(-i)} = X^\top X - x_i x_i^\top$ is a rank-one downdate of $X^\top X$ and $h_{ii} = x_i^\top (X^\top X)^{-1} x_i < 1$, the Sherman–Morrison matrix inversion formula gives{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.3, p. 221)

$$(X_{(-i)}^\top X_{(-i)})^{-1} = (X^\top X - x_i x_i^\top)^{-1} = (X^\top X)^{-1} + \frac{(X^\top X)^{-1} x_i x_i^\top (X^\top X)^{-1}}{1 - h_{ii}}.$$

Multiplying on the right by $X_{(-i)}^\top y_{(-i)} = X^\top y - x_i y_i$ and using $\hat{\beta} = (X^\top X)^{-1} X^\top y$, $x_i^\top \hat{\beta} = \hat{y}_i$, and $e_i = y_i - \hat{y}_i$ yields the exact leave-one-out parameter shift:

$$\begin{aligned}
\hat{\beta}_{(-i)} &= \left[(X^\top X)^{-1} + \frac{(X^\top X)^{-1} x_i x_i^\top (X^\top X)^{-1}}{1 - h_{ii}}\right](X^\top y - x_i y_i) \\
&= \hat{\beta} - (X^\top X)^{-1} x_i y_i + \frac{(X^\top X)^{-1} x_i \hat{y}_i}{1 - h_{ii}} - \frac{(X^\top X)^{-1} x_i h_{ii} y_i}{1 - h_{ii}} \\
&= \hat{\beta} - \frac{(X^\top X)^{-1} x_i (y_i - \hat{y}_i)}{1 - h_{ii}} = \hat{\beta} - \frac{(X^\top X)^{-1} x_i e_i}{1 - h_{ii}}.
\end{aligned}$$

Substituting $\hat{\beta} - \hat{\beta}_{(-i)} = \frac{(X^\top X)^{-1} x_i e_i}{1 - h_{ii}}$ into the quadratic form $(\hat{\beta} - \hat{\beta}_{(-i)})^\top X^\top X (\hat{\beta} - \hat{\beta}_{(-i)})$ cancels one factor of $X^\top X$:

$$(\hat{\beta} - \hat{\beta}_{(-i)})^\top X^\top X (\hat{\beta} - \hat{\beta}_{(-i)}) = \frac{e_i^2}{(1 - h_{ii})^2}\,x_i^\top (X^\top X)^{-1} x_i = \frac{e_i^2 h_{ii}}{(1 - h_{ii})^2}.$$

Dividing by $p s^2$ and writing $r_i^2 = \frac{e_i^2}{s^2(1 - h_{ii})}$ gives $D_i = \frac{r_i^2}{p}\frac{h_{ii}}{1 - h_{ii}}$ identically, requiring $O(n)$ extra arithmetic once the full-sample QR decomposition and leverages are computed rather than $n$ separate $O(n p^2)$ refits.{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.3, p. 221)

### Structural invariance and leverage–discrepancy decomposition

- **Reparameterisation invariance.** Replacing $X$ by $XA$ for any invertible $p \times p$ matrix $A$ (such as centring, rescaling units, or switching dummy-variable coding) leaves the column space of $X$, the projection matrix $H$, the fitted values $\hat{y}$ and $\hat{y}_{(-i)}$, the residuals $e$, and hence every $D_i$ completely unchanged.{{cite:cook1977}} (p. 16)
- **Non-negativity and zero condition.** Because $X^\top X$ is positive definite and $h_{ii} \ge 0$, $D_i \ge 0$ for all $i$. In a model with an intercept, $h_{ii} \ge 1/n > 0$, so $D_i = 0$ if and only if $e_i = 0$ (observation $i$ lies exactly on the fitted hyperplane).{{cite:cook1979}} (p. 170)
- **Ratio of variances interpretation.** Under $\Cov(\varepsilon) = \sigma^2 I_n$, $\Var(\hat{y}_i) = \sigma^2 h_{ii}$ and $\Var(e_i) = \sigma^2(1 - h_{ii})$, so the leverage multiplier $\frac{h_{ii}}{1 - h_{ii}} = \frac{\Var(\hat{y}_i)}{\Var(e_i)}$ is literally the ratio of the variance of the $i$-th fitted value to the variance of the $i$-th residual.{{cite:cook1977}} (p. 16)

### Exact distribution versus confidence-ellipsoid and heuristic thresholds

It is essential to separate exact algebraic identities from heuristic flagging rules:

- **Exact finite-sample law of $r_i^2$ (not $F_{p,\,n-p}$).** Under the normal linear model $\varepsilon \sim \mathcal{N}(0, \sigma^2 I_n)$, the numerator of $D_i$ has rank $1$ (not rank $p$) and depends on $e_i$, which also appears inside $s^2$. Hence $D_i$ does **not** follow an $F_{p,\,n-p}$ distribution.{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221) Instead, the squared internally studentised residual satisfies $0 \le r_i^2 \le n - p$ with $\frac{r_i^2}{n - p} \sim \mathrm{Beta}\!\left(\frac{1}{2}, \frac{n - p - 1}{2}\right)$, so $\E[r_i^2] = 1$ and $\E[D_i] = \frac{1}{p}\frac{h_{ii}}{1 - h_{ii}}$ (an exact finite-sample expectation that depends on the design point $h_{ii}$).
- **Confidence-ellipsoid calibration (heuristic).** Comparing $D_i$ to $F_{p,\,n-p;\,0.50} \approx 1$ checks whether deleting case $i$ moves $\hat{\beta}_{(-i)}$ outside the full-sample $50\%$ confidence ellipsoid; values around $D_i \approx 0.5$ or $F_{p,\,n-p;\,0.10}$ are often noted for review, and $D_i > 1$ is a common large-influence benchmark.{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221)
- **Size-adjusted screening rules (heuristic).** Because average leverage is $\bar{h} = p/n$, the typical scale of $D_i$ shrinks as $O(1/n)$ in large samples; practical screening cutoffs such as $D_i > 4/n$ or $D_i > 4/(n - p)$ flag cases whose influence stands out relative to sample size, and index plots of $D_i$ (looking for isolated spikes well above the bulk) are more informative than any rigid threshold.{{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221)

### Exact algebraic relationship to DFFITS and DFBETAS

David A. Belsley, Edwin Kuh and Roy E. Welsch introduced two complementary deletion diagnostics using the leave-one-out variance estimate $s_{(-i)}^2 = \frac{1}{n - p - 1}\left(\text{RSS} - \frac{e_i^2}{1 - h_{ii}}\right)$ and the **externally studentised residual** $t_i = \frac{e_i}{s_{(-i)}\sqrt{1 - h_{ii}}} = r_i\sqrt{\frac{n - p - 1}{n - p - r_i^2}}$:{{cite:belsley_kuh_welsch1980}} (Ch. 2, pp. 13–17){{cite:weisberg2014}} (Ch. 9, §9.5.4, p. 224)

$$\text{DFFITS}_i = \frac{\hat{y}_i - \hat{y}_{i,(-i)}}{s_{(-i)}\sqrt{h_{ii}}} = t_i\sqrt{\frac{h_{ii}}{1 - h_{ii}}}, \qquad \text{DFBETAS}_{j,i} = \frac{\hat{\beta}_j - \hat{\beta}_{j,(-i)}}{s_{(-i)}\sqrt{[(X^\top X)^{-1}]_{jj}}}.$$

Comparing $\text{DFFITS}_i^2$ with $D_i$ reveals an exact link differing only by the dimension factor $p$ and the variance-scale ratio $s_{(-i)}^2 / s^2$:{{cite:weisberg2014}} (Ch. 9, §9.5.4, p. 224)

$$D_i = \frac{\text{DFFITS}_i^2}{p}\cdot\frac{s_{(-i)}^2}{s^2}, \qquad \frac{s_{(-i)}^2}{s^2} = \frac{n - p - r_i^2}{n - p - 1}.$$

Thus $D_i$ and $|\text{DFFITS}_i|$ rank observations nearly identically except when an extreme vertical outlier inflates $s^2$ sharply relative to $s_{(-i)}^2$, in which case $\text{DFFITS}_i$ magnifies the outlier more strongly than $D_i$. Whereas $D_i$ aggregates influence across all $p$ coefficients into one scalar, $\text{DFBETAS}_{j,i}$ decomposes that shift coordinate by coordinate to show *which* regression coefficient observation $i$ moves.{{cite:belsley_kuh_welsch1980}} (Ch. 2, pp. 13–15)

## Worked example — Complete deletion diagnostics and three-way verification

Return to Regime C from the motivating example ($n = 5$, $p = 2$), with $x = (-2, -1, 0, 1, 7)$ and $y = (-1, -2, 1, 0, 7)$.

### 1. Full-sample OLS fit and leverage matrix

Here $\sum x_i = 5$, $\sum x_i^2 = 55$, $\bar{x} = 1$, $\bar{y} = 1$, $S_{xx} = 50$, $S_{xy} = 48$, and $S_{yy} = 50$. The normal-equation matrix and its inverse are

$$X^\top X = \begin{pmatrix} 5 & 5 \\ 5 & 55 \end{pmatrix}, \qquad (X^\top X)^{-1} = \frac{1}{250}\begin{pmatrix} 55 & -5 \\ -5 & 5 \end{pmatrix} = \frac{1}{50}\begin{pmatrix} 11 & -1 \\ -1 & 1 \end{pmatrix}.$$

The full-sample OLS estimates are $\hat{\beta}_1 = 48/50 = 24/25 = 0.96$ and $\hat{\beta}_0 = 1 - 24/25 = 1/25 = 0.04$, with residual sum of squares $\text{RSS} = S_{yy} - S_{xy}^2/S_{xx} = 50 - 2304/50 = 98/25 = 3.92$ and residual mean square $s^2 = \text{RSS}/(5 - 2) = 98/75 \approx 1.3067$. Every observation's leverage $h_{ii} = \frac{10 + (x_i - 1)^2}{50}$, residual, studentised residual, and Cook's distance are:

| $i$ | $x_i$ | $y_i$ | $\hat{y}_i$ | $e_i$ | $h_{ii}$ | $r_i$ | $D_i$ (exact) | $D_i$ (decimal) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $1$ | $-2$ | $-1$ | $-1.88$ | $0.88$ | $0.38$ | $0.978$ | $13{,}794/47{,}089$ | $0.293$ |
| $2$ | $-1$ | $-2$ | $-0.92$ | $-1.08$ | $0.28$ | $-1.113$ | $27/112$ | $0.241$ |
| $3$ | $0$ | $1$ | $0.04$ | $0.96$ | $0.22$ | $0.951$ | $1056/8281$ | $0.128$ |
| $4$ | $1$ | $0$ | $1.00$ | $-1.00$ | $0.20$ | $-0.978$ | $375/3136$ | $0.120$ |
| $5$ | $7$ | $7$ | $6.76$ | $0.24$ | $0.92$ | $0.742$ | $621/196$ | $3.168$ |

### 2. Three-way verification of $D_5$ and link to $\text{DFFITS}_5$

1. **Sherman–Morrison parameter shift.** For $x_5 = (1, 7)^\top$, $(X^\top X)^{-1} x_5 = \frac{1}{50}(11 - 7,\, -1 + 7)^\top = (2/25,\, 3/25)^\top$, and $\frac{e_5}{1 - h_{55}} = \frac{6/25}{2/25} = 3$. Hence

$$\hat{\beta} - \hat{\beta}_{(-5)} = 3\begin{pmatrix} 2/25 \\ 3/25 \end{pmatrix} = \begin{pmatrix} 6/25 \\ 9/25 \end{pmatrix} = \begin{pmatrix} 0.24 \\ 0.36 \end{pmatrix},$$

giving $\hat{\beta}_{(-5)} = (0.04 - 0.24,\, 0.96 - 0.36)^\top = (-0.20,\, 0.60)^\top$, matching direct OLS on the first four observations identically. Evaluating the quadratic form gives $(\hat{\beta} - \hat{\beta}_{(-5)})^\top X^\top X (\hat{\beta} - \hat{\beta}_{(-5)}) = (6/25)(3) + (9/25)(21) = 207/25 = 8.28$, so

$$D_5 = \frac{207/25}{2 \times (98/75)} = \frac{621}{196} \approx 3.1684.$$

2. **Fitted-value change norm.** At the five design points, $\hat{y}_j - \hat{y}_{j,(-5)} = 0.24 + 0.36x_j$ takes values $(-0.48, -0.12, 0.24, 0.60, 2.76)$, whose sum of squares is $0.2304 + 0.0144 + 0.0576 + 0.3600 + 7.6176 = 8.28 = 207/25$, again giving $D_5 = 621/196 \approx 3.1684$.

3. **One-pass studentised-residual formula.** With $r_5^2 = \frac{(6/25)^2}{(98/75)(2/25)} = \frac{27}{49}$ and $\frac{h_{55}}{1 - h_{55}} = \frac{23/25}{2/25} = \frac{23}{2}$,

$$D_5 = \frac{27/49}{2}\cdot\frac{23}{2} = \frac{621}{196} \approx 3.1684.$$

4. **Comparison with $\text{DFFITS}_5$.** Deleting case $5$ lowers the residual sum of squares to $\text{RSS}_{(-5)} = \frac{98}{25} - \frac{(6/25)^2}{2/25} = \frac{98 - 18}{25} = \frac{16}{5} = 3.20$ on $n - p - 1 = 2$ degrees of freedom, so $s_{(-5)}^2 = 8/5 = 1.60$ and $t_5 = \frac{6/25}{\sqrt{8/5}\sqrt{2/25}} = \frac{3\sqrt{5}}{10} \approx 0.6708$. Therefore $\text{DFFITS}_5 = t_5\sqrt{23/2} = \frac{3\sqrt{230}}{20} \approx 2.2749$, and checking the exact bridge identity confirms $\frac{\text{DFFITS}_5^2}{p}\frac{s_{(-5)}^2}{s^2} = \frac{207/40}{2}\cdot\frac{8/5}{98/75} = \frac{621}{196} = D_5$.

### Your turn

A simple linear regression ($p = 2$) is fitted to $n = 4$ observations: $(-1, 0)$, $(-1, 2)$, $(1, 4)$, and $(5, 6)$.

1. Compute $\bar{x}$, $\bar{y}$, $S_{xx}$, $S_{xy}$, the full-sample OLS fit $(\hat{\beta}_0, \hat{\beta}_1)$, and the residual mean square $s^2$.
2. Find the leverage $h_{44}$, raw residual $e_4$, squared internally studentised residual $r_4^2$, and Cook's distance $D_4$ for the fourth observation $(5, 6)$.
3. Refit OLS on the first three observations to obtain $\hat{\beta}_{(-4)}$, and comment on how observation $4$ changes the fitted slope.

::: {.callout-tip collapse="true" title="Answer"}

1. Here $\bar{x} = (-1 - 1 + 1 + 5)/4 = 1$ and $\bar{y} = (0 + 2 + 4 + 6)/4 = 3$, with $x_i - \bar{x} = (-2, -2, 0, 4)$ and $y_i - \bar{y} = (-3, -1, 1, 3)$. Thus $S_{xx} = 4 + 4 + 0 + 16 = 24$ and $S_{xy} = 6 + 2 + 0 + 12 = 20$, giving $\hat{\beta}_1 = 20/24 = 5/6$ and $\hat{\beta}_0 = 3 - 5/6 = 13/6$. Fitted values are $(4/3,\, 4/3,\, 3,\, 19/3)$, residuals are $(-4/3,\, 2/3,\, 1,\, -1/3)$, $\text{RSS} = (16 + 4 + 9 + 1)/9 = 10/3$, and $s^2 = \text{RSS}/(4 - 2) = 5/3$.
2. For observation $4$, $h_{44} = \frac{1}{4} + \frac{4^2}{24} = \frac{11}{12}$, so $1 - h_{44} = \frac{1}{12}$ and $\frac{h_{44}}{1 - h_{44}} = 11$. With $e_4 = -1/3$, $r_4^2 = \frac{(-1/3)^2}{(5/3)(1/12)} = \frac{1/9}{5/36} = \frac{4}{5} = 0.80$, yielding $D_4 = \frac{4/5}{2}\times 11 = \frac{22}{5} = 4.4$.
3. Deleting observation $4$ leaves $(-1, 0), (-1, 2), (1, 4)$, whose mean response is $1$ at $x = -1$ and $4$ at $x = 1$. The leave-one-out OLS line passes directly through $(-1, 1)$ and $(1, 4)$, giving $\hat{\beta}_{1,(-4)} = \frac{4 - 1}{1 - (-1)} = \frac{3}{2} = 1.5$ and $\hat{\beta}_{0,(-4)} = \frac{5}{2} = 2.5$. Including $(5, 6)$ pulls the slope down from $1.5$ to $5/6 \approx 0.833$ despite leaving a tiny raw residual $e_4 = -1/3$.

:::

## Common misconceptions

### Treating a large Cook's distance as an instruction to delete the observation

A large $D_i$ identifies a data point whose inclusion materially alters the fitted model; it does **not** prove that the observation is erroneous or should be discarded.{{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221){{cite:cook1979}} (pp. 169, 173) High influence can reflect a data-entry error, a genuine extreme regime where a linear specification breaks down (calling for a transformation or nonlinear term), or the single most informative measurement in an experiment (for example, the highest-dose arm of a toxicology study). Automatic deletion hides model misspecification and artificially narrows standard errors; the proper response is to inspect the record, report sensitivity with and without the point, or fit a model that accommodates the mechanism (such as a nonlinear mean function or a robust estimator like [least absolute deviations](least-absolute-deviations.qmd) or M-estimation).

### Assuming small single-case $D_i$ for every observation rules out influential data (masking)

Single-case Cook's distance deletes one observation at a time, so two or more nearby high-leverage outliers can **mask** one another: deleting either point leaves the other behind to hold the regression line in place, collapsing both $h_{ii}$ and $e_i$.{{cite:cook1979}} (p. 170){{cite:weisberg2014}} (Ch. 9, §9.5.4, p. 224) Duplicate observation $5$ in Regime C to form the $n = 6$ sample $(-2,-1), (-1,-2), (0,1), (1,0), (7,7), (7,7)$. Now $\bar{x} = 2$, $S_{xx} = 80$, and the fitted line tilts even further from the core four-point slope $0.60$ to $\hat{y} = 0.05 + 0.975x$ ($s^2 = 79/80 = 0.9875$). Yet sharing the extreme predictor cuts each duplicate's leverage nearly in half to $h_{55} = h_{66} = 23/48 \approx 0.479$ and shrinks their residuals to $e_5 = e_6 = 1/8 = 0.125$, collapsing single-case Cook's distance by more than $225$-fold from $3.168$ down to

$$D_5 = D_6 = \frac{138}{9875} \approx 0.014,$$

far below $4/n = 4/6 \approx 0.667$ and $1$. By contrast, deleting the pair $I = \{5, 6\}$ jointly restores $\hat{\beta}_{(-5,-6)} = (-0.20, 0.60)^\top$ and yields a massive subset Cook's distance of $D_{\{5,6\}} = 690/79 \approx 8.734$. Checking scatterplots, added-variable plots, and subset deletion or high-breakdown robust fits is therefore necessary whenever clustered outliers are plausible.

### Reading $D_i$ as an $F_{p,\,n-p}$ hypothesis test with a $p$-value

Even though Cook scaled $D_i$ to match the $F_{p,\,n-p}$ confidence ellipsoid for $\beta$, $D_i$ is **not** $F_{p,\,n-p}$-distributed and comparing $D_i$ to $F_{p,\,n-p;\,0.95}$ does not yield a level-$0.05$ test of "no influence".{{cite:cook1977}} (p. 16){{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221) The numerator $(\hat{\beta} - \hat{\beta}_{(-i)})^\top X^\top X (\hat{\beta} - \hat{\beta}_{(-i)})$ has rank $1$ rather than $p$ and is correlated with the denominator $s^2$; formal single-case outlier testing instead uses the externally studentised residual $t_i$, which follows an exact $t_{n-p-1}$ distribution under the normal linear model (with Bonferroni multiplicity adjustment across $n$ cases).{{cite:weisberg2014}} (Ch. 9, §9.4.3, p. 217)

## Assumptions and limits

1. **Full column rank after deletion ($h_{ii} < 1$).** Cook's distance requires $X_{(-i)}$ to remain full column rank, which fails whenever $h_{ii} = 1$ (for example, a singleton level of a categorical factor in an ANOVA or dummy-variable model). In such cases $1 - h_{ii} = 0$, $e_i = 0$ identically, and $D_i$ is undefined.{{cite:cook1979}} (p. 170)
2. **Focus on the conditional mean $\hat{\beta}$, not variance or precision.** Because $D_i$ measures only the displacement $\hat{\beta} - \hat{\beta}_{(-i)}$, a high-leverage point lying directly on the fitted line ($e_i = 0$, as in Regime A) has $D_i = 0$ even though deleting it can dramatically inflate standard errors by shrinking $X^\top X$ and lowering residual degrees of freedom from $n - p$ to $n - p - 1$. Diagnostics such as `COVRATIO` (the determinant ratio of the leave-one-out and full-sample parameter covariance matrices) are needed to detect points that strongly affect precision without moving $\hat{\beta}$.{{cite:belsley_kuh_welsch1980}} (Ch. 2, pp. 22–24)
3. **Linear OLS geometry and GLM approximations.** The exact one-pass formula relies on linear least squares with homoscedastic errors $\Cov(\varepsilon) = \sigma^2 I_n$. In weighted least squares, the same identity holds on the whitened system $W^{1/2} y = W^{1/2} X\beta + W^{1/2}\varepsilon$. In generalised linear models (such as logistic or Poisson regression), exact leave-one-out refitting is nonlinear, so software typically reports a one-step Newton–Raphson approximation using the iteratively reweighted least-squares hat matrix and Pearson residuals.{{cite:weisberg2014}} (Ch. 9, §9.1.3, p. 208)
4. **No single universal cutoff.** Because $\E[D_i] = \frac{1}{p}\frac{h_{ii}}{1 - h_{ii}}$ scales like $1/n$ on balanced designs, fixed thresholds such as $D_i > 1$ can miss influential cases in large samples, whereas size-adjusted cutoffs such as $4/n$ routinely flag benign observations in large clean datasets. Visual inspection of Cook's distance index plots (and residual-versus-leverage plots overlaid with constant-$D$ contours) should guide follow-up rather than mechanical thresholding.{{cite:weisberg2014}} (Ch. 9, §9.5.2, p. 221)

## Connections

- [Ordinary least squares](ordinary-least-squares.qmd) and [multiple linear regression](multiple-linear-regression.qmd) — the estimation framework in which the hat matrix $H = X(X^\top X)^{-1} X^\top$ and Sherman–Morrison rank-one deletion identity yield the exact one-pass Cook's distance formula.
- [Simple linear regression](simple-linear-regression.qmd) — the $p = 2$ setting where leverage simplifies to $h_{ii} = \frac{1}{n} + \frac{(x_i - \bar{x})^2}{S_{xx}}$, making the separation between central vertical outliers and high-leverage points directly visible.
- [Leverage](leverage.qmd) — the hat-matrix diagonal $h_{ii} = x_i^\top (X^\top X)^{-1} x_i$ measuring how far observation $i$'s predictor vector lies from the design centre; Cook's distance weights $r_i^2$ by the leverage odds $h_{ii}/(1 - h_{ii})$.
- [Error and residual](error-and-residual.qmd) — raw residuals $e_i$ have unequal variance $\sigma^2(1 - h_{ii})$ across design points; internal studentisation $r_i = e_i/(s\sqrt{1 - h_{ii}})$ enters $D_i$ directly, while external studentisation $t_i$ enters `DFFITS`.
- [Outlier](outlier.qmd) — an extreme response discrepancy (large $|r_i|$) is distinct from high leverage (large $h_{ii}$) and from high influence (large $D_i$), which combines both.
- [F-distribution](f-distribution.qmd) and [confidence interval](confidence-interval.qmd) — the normal-theory joint confidence ellipsoid for $\beta$ has the exact same quadratic form as $D_i$, providing Cook's geometric calibration scale without making $D_i$ an $F$ test statistic.
- [Least absolute deviations](least-absolute-deviations.qmd) — an $L_1$ regression alternative resistant to vertical outliers (though still sensitive to extreme predictor leverage unless bounded-influence M- or MM-estimators are used).

## Check yourself

1. In an OLS regression with $n = 20$ observations and $p = 3$ parameters, observation $i$ has internally studentised residual $r_i = -2$ and leverage $h_{ii} = 1/4$. Compute Cook's distance $D_i$, compare it with the rules of thumb $4/n$ and $1$, and find the externally studentised residual $t_i$ and $\text{DFFITS}_i$.

::: {.callout-tip collapse="true" title="Answer"}

With $r_i = -2$, $p = 3$, and $h_{ii} = 1/4$, the leverage odds are $\frac{h_{ii}}{1 - h_{ii}} = \frac{1/4}{3/4} = \frac{1}{3}$, so $D_i = \frac{(-2)^2}{3}\cdot\frac{1}{3} = \frac{4}{9} \approx 0.4444$. Since $4/n = 4/20 = 0.20$, $D_i = 0.4444$ exceeds the size-adjusted screening rule $4/n$ but remains below the large-influence benchmark $1$. With $n - p = 17$ and $n - p - 1 = 16$, the externally studentised residual is $t_i = -2\sqrt{\frac{16}{17 - 4}} = -\frac{8}{\sqrt{13}} = -\frac{8\sqrt{13}}{13} \approx -2.2188$, and $\text{DFFITS}_i = t_i\sqrt{\frac{1/4}{3/4}} = -\frac{8}{\sqrt{39}} = -\frac{8\sqrt{39}}{39} \approx -1.2810$.

:::

2. In an OLS regression with $n = 10$ observations and $p = 2$ parameters, observation $i$ has leverage $h_{ii} = 1/2$ and raw residual $e_i = 0$. Find $D_i$, and describe what happens to the coefficient estimate $\hat{\beta}$ and the residual variance estimate $s^2$ if observation $i$ is deleted.

::: {.callout-tip collapse="true" title="Answer"}

Because $e_i = 0$, $r_i = 0$ and $D_i = 0$. By the Sherman–Morrison deletion identity $\hat{\beta} - \hat{\beta}_{(-i)} = \frac{(X^\top X)^{-1} x_i e_i}{1 - h_{ii}} = 0$, deleting observation $i$ leaves $\hat{\beta}_{(-i)} = \hat{\beta}$ completely unchanged. However, $\text{RSS}_{(-i)} = \text{RSS} - \frac{e_i^2}{1 - h_{ii}} = \text{RSS}$ while residual degrees of freedom fall from $n - p = 8$ to $n - p - 1 = 7$, so the residual variance estimate increases to $s_{(-i)}^2 = \frac{8}{7} s^2$ (a $14.3\%$ increase) and removing the high-leverage point also reduces $X^\top X$, widening parameter standard errors.

:::

3. Explain why Cook's distance $D_i$ cannot be used to compute a valid $p$-value from the $F_{p,\,n-p}$ distribution even though $D_i$ is calibrated against $F_{p,\,n-p}$ quantiles.

::: {.callout-tip collapse="true" title="Answer"}

An $F_{p,\,n-p}$ statistic requires a rank-$p$ chi-squared numerator that is statistically independent of the denominator residual mean square $s^2$. In $D_i = \frac{e_i^2 h_{ii}}{p s^2 (1 - h_{ii})^2}$, the numerator is driven by the single scalar $e_i^2$ (rank $1$, not $p$) and is directly dependent on $s^2$ because $e_i^2$ is part of $\text{RSS} = (n - p) s^2$. Even under exact Gaussian errors, $r_i^2/(n - p)$ follows a $\mathrm{Beta}(1/2, (n - p - 1)/2)$ law rather than an $F_{p,\,n-p}$ law; the $F_{p,\,n-p}$ percentiles merely report which full-sample confidence ellipsoid contour around $\hat{\beta}$ passes through $\hat{\beta}_{(-i)}$.

:::

## History

Diagnostic attention to individual observations in least squares accelerated during the 1970s as interactive statistical computing made hat-matrix diagonals and leave-one-out quantities inexpensive to evaluate. John W. Tukey coined the term *hat matrix* in 1972 and David C. Hoaglin and Roy E. Welsch popularised its diagonal leverage entries $h_{ii}$ in *The American Statistician* in 1978.{{cite:dodge2008}} (p. 241) R. Dennis Cook introduced Cook's distance in *Technometrics* in 1977, framing case influence through the normal-theory confidence ellipsoid for $\beta$, deriving the exact one-pass expression $D_i = \frac{r_i^2}{p}\frac{h_{ii}}{1 - h_{ii}}$, and illustrating its behaviour on Daniel and Wood's stack-loss and Longley's macroeconomic regressions.{{cite:cook1977}} (pp. 15–18)

In *Journal of the American Statistical Association* in 1979, Cook expanded the analysis to examine how deleting observations reshapes residual variances, residual correlations, partial $F$-tests, and the convex hull of the design space, while formulating the subset-deletion generalisation $D_I$.{{cite:cook1979}} (pp. 169–174) The following year, David A. Belsley, Edwin Kuh and Roy E. Welsch published *Regression Diagnostics*, systematising complementary deletion statistics including `DFFITS`, `DFBETAS`, and `COVRATIO`.{{cite:belsley_kuh_welsch1980}} (Ch. 2, pp. 13–24) Cook and Sanford Weisberg unified deletion and residual diagnostics in their 1982 monograph *Residuals and Influence in Regression*, and Cook later introduced *local influence* in *Journal of the Royal Statistical Society, Series B* in 1986 to study smooth perturbations of case weights beyond binary deletion, a framework documented across modern regression texts including Weisberg's *Applied Linear Regression*.{{cite:weisberg2014}} (Ch. 9, §9.5, pp. 218–224)
