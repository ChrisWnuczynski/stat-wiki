---
title: "Durbin–Watson test"
subtitle: "Residual-based diagnostic test for first-order serial correlation in linear regression"
date: "2026-12-10"
categories: [Statistical inference]
summary: "Definition, exact lag-1 autocorrelation identity, quadratic-form null distribution, Poincaré interlacing bounds test, Durbin's h-test for lagged dependent variables, worked OLS time-series example, and exercises for the Durbin–Watson test."
---

## Lead context

The Durbin–Watson test is the classical residual diagnostic for detecting first-order serial correlation (autocorrelation) in the error terms of an ordinary least squares regression fitted to ordered or time-series data. Standard linear regression inference relies on independent disturbances across observations; when errors persist positively from one period to the next, ordinary least squares coefficient estimates remain unbiased under strict exogeneity, but their standard errors are severely understated, inflating test statistics and producing spuriously narrow confidence intervals.

The test statistic compares the sum of squared first differences of consecutive regression residuals with the total residual sum of squares. It lies strictly between zero and four and centers near two when errors are serially uncorrelated: values substantially below two signal positive first-order autocorrelation, whereas values substantially above two signal negative first-order autocorrelation.

Because the exact null distribution of the statistic depends on the regression design matrix, Durbin and Watson derived design-free lower and upper critical bounds that partition the statistic into rejection, non-rejection, and inconclusive regions, while modern statistical software evaluates exact tail probabilities directly from the eigenvalues of the projected difference matrix. Crucially, the test assumes an intercept, normally distributed errors, and strictly exogenous regressors; when a lagged dependent variable is included among the predictors, the statistic is biased toward two and alternative procedures such as Durbin's h-test or Lagrange multiplier tests are required.

## Definition — Test statistic and lag-1 autocorrelation identity

Consider the linear regression model for $n$ time-ordered observations,

$$y_t = \mathbf{x}_t^\top \boldsymbol{\beta} + \varepsilon_t, \qquad t = 1, \dots, n,$$

fitted by [ordinary least squares](ordinary-least-squares.qmd) to obtain residuals $e_t = y_t - \mathbf{x}_t^\top \hat{\boldsymbol{\beta}}$ (see [error and residual](error-and-residual.qmd)). To test whether the disturbances follow a stationary first-order autoregressive process

$$\varepsilon_t = \rho \varepsilon_{t-1} + u_t, \qquad u_t \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(0, \sigma_u^2), \qquad |\rho| < 1,$$

against the null hypothesis $H_0: \rho = 0$ (serially uncorrelated [white noise](white-noise.qmd) errors), the **Durbin–Watson statistic** is defined as {{cite:durbin_watson1950}} {{cite:durbin_watson1951}}

$$d = \frac{\sum_{t=2}^n (e_t - e_{t-1})^2}{\sum_{t=1}^n e_t^2}.$$

Expanding the squared differences in the numerator reveals an exact algebraic link to the sample lag-1 [autocorrelation](autocorrelation-function.qmd) $\hat{\rho}_1 = \frac{\sum_{t=2}^n e_t e_{t-1}}{\sum_{t=1}^n e_t^2}$:

$$\sum_{t=2}^n (e_t - e_{t-1})^2 = \sum_{t=2}^n e_t^2 + \sum_{t=1}^{n-1} e_t^2 - 2\sum_{t=2}^n e_t e_{t-1} = 2\sum_{t=1}^n e_t^2 - (e_1^2 + e_n^2) - 2\sum_{t=2}^n e_t e_{t-1}.$$

Dividing through by $\sum_{t=1}^n e_t^2$ yields the **exact identity**

$$d = 2(1 - \hat{\rho}_1) - \frac{e_1^2 + e_n^2}{\sum_{t=1}^n e_t^2}.$$

In large samples the endpoint term $(e_1^2 + e_n^2) / \sum_{t=1}^n e_t^2$ is of order $O(1/n)$, giving the widely used approximation $d \approx 2(1 - \hat{\rho}_1)$. In small samples, however, the endpoint term can be substantial and should not be ignored.

### Range and directional interpretation

Because $0 \le (e_t - e_{t-1})^2 \le 2(e_t^2 + e_{t-1}^2)$ for every $t = 2, \dots, n$, summing over $t$ shows that $d$ always lies in the interval $[0, 4]$:

- **$d \approx 2$** ($\hat{\rho}_1 \approx 0$): residuals show no linear first-order serial correlation.
- **$d \to 0$** ($\hat{\rho}_1 \to +1$): consecutive residuals have nearly identical sign and magnitude, indicating strong **positive** first-order autocorrelation.
- **$d \to 4$** ($\hat{\rho}_1 \to -1$): consecutive residuals alternate sharply in sign ($e_t \approx -e_{t-1}$), indicating strong **negative** first-order autocorrelation.

## Properties — Quadratic form, exact distribution, and the bounds test

Let $\mathbf{X}$ be the $n \times p$ full-column-rank design matrix (containing an intercept column $\mathbf{1}$ and $k = p - 1$ non-constant regressors) and let $\mathbf{M} = \mathbf{I}_n - \mathbf{X}(\mathbf{X}^\top \mathbf{X})^{-1}\mathbf{X}^\top$ be the symmetric, idempotent residual-maker matrix of rank $n - p$, so that $\mathbf{e} = \mathbf{M}\mathbf{y} = \mathbf{M}\boldsymbol{\varepsilon}$. Defining the $n \times n$ symmetric tridiagonal first-difference matrix

$$\mathbf{A} = \begin{pmatrix} 1 & -1 & 0 & \cdots & 0 \\ -1 & 2 & -1 & \cdots & 0 \\ 0 & -1 & 2 & \cdots & 0 \\ \vdots & \vdots & \vdots & \ddots & -1 \\ 0 & 0 & 0 & -1 & 1 \end{pmatrix},$$

the Durbin–Watson statistic is a ratio of quadratic forms in the unobserved disturbances {{cite:durbin_watson1950}}:

$$d = \frac{\mathbf{e}^\top \mathbf{A} \mathbf{e}}{\mathbf{e}^\top \mathbf{e}} = \frac{\boldsymbol{\varepsilon}^\top \mathbf{M}\mathbf{A}\mathbf{M} \boldsymbol{\varepsilon}}{\boldsymbol{\varepsilon}^\top \mathbf{M} \boldsymbol{\varepsilon}}.$$

Under $H_0: \boldsymbol{\varepsilon} \sim \mathcal{N}(\mathbf{0}, \sigma^2 \mathbf{I}_n)$, the unknown scale $\sigma^2$ cancels completely. Diagonalizing $\mathbf{M}\mathbf{A}\mathbf{M}$ orthogonally on the $(n - p)$-dimensional column space of $\mathbf{M}$ expresses $d$ as a weighted ratio of independent chi-squared variables {{cite:durbin_watson1950}} {{cite:durbin_watson1971}}:

$$d \stackrel{d}{=} \frac{\sum_{i=1}^{n-p} \lambda_i Z_i^2}{\sum_{i=1}^{n-p} Z_i^2}, \qquad Z_i \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(0, 1),$$

where $\lambda_1 \le \lambda_2 \le \dots \le \lambda_{n-p}$ are the $n - p$ non-trivial eigenvalues of $\mathbf{M}\mathbf{A}\mathbf{M}$ (omitting the $p$ identically zero eigenvalues associated with the column space of $\mathbf{X}$).

### Exact null expectation

Because $d$ is invariant to scaling of $\boldsymbol{\varepsilon}$ and under spherical normality the direction $\mathbf{M}\boldsymbol{\varepsilon} / \|\mathbf{M}\boldsymbol{\varepsilon}\|$ is independent of the length $\|\mathbf{M}\boldsymbol{\varepsilon}\|$, the exact expectation of $d$ under $H_0$ is the average of the $n - p$ non-trivial eigenvalues {{cite:durbin_watson1950}}:

$$\E[d] = \frac{1}{n - p}\sum_{i=1}^{n-p} \lambda_i = \frac{\operatorname{tr}(\mathbf{M}\mathbf{A})}{n - p}.$$

Since $\operatorname{tr}(\mathbf{A}) = 2(n - 1)$ and $\mathbf{1}^\top \mathbf{A} \mathbf{1} = 0$, an intercept-only regression ($p = 1$) satisfies $\E[d] = \frac{2(n - 1)}{n - 1} = 2$ exactly. When smooth or trending regressors are added to $\mathbf{X}$, however, $\mathbf{X}^\top \mathbf{A} \mathbf{X}$ is typically small relative to $\mathbf{X}^\top \mathbf{X}$, which reduces the numerator less than the denominator $n - p$ and pushes $\E[d]$ slightly **above** $2$.

### Eigenvalue interlacing and the Durbin–Watson bounds test

Because the eigenvalues $\lambda_i$ depend on $\mathbf{X}$, no single table of exact critical values applies to all regressions. Durbin and Watson overcame this obstacle by noting that the $n$ exact eigenvalues of $\mathbf{A}$ are known in closed form {{cite:durbin_watson1950}}:

$$\nu_j = 2\left(1 - \cos\frac{\pi j}{n}\right), \qquad j = 0, 1, \dots, n - 1.$$

The smallest eigenvalue is $\nu_0 = 0$, with eigenvector $\mathbf{1}$. Whenever $\mathbf{X}$ includes an intercept, $\mathbf{1}$ lies in the null space of $\mathbf{M}$, so $\nu_0 = 0$ is eliminated before projection onto the $(n - k - 1)$-dimensional residual subspace. By the Poincaré separation (eigenvalue interlacing) theorem, the remaining $n - 1$ strictly positive eigenvalues $\nu_1 < \nu_2 < \dots < \nu_{n-1}$ bracket the eigenvalues of $\mathbf{M}\mathbf{A}\mathbf{M}$ {{cite:durbin_watson1950}}:

$$\nu_i \le \lambda_i \le \nu_{i + k}, \qquad i = 1, \dots, n - k - 1.$$

Consequently, $d$ is stochastically bounded between two design-free random variables:

$$d_L = \frac{\sum_{i=1}^{n-k-1} \nu_i Z_i^2}{\sum_{i=1}^{n-k-1} Z_i^2} \;\le\; d \;\le\; \frac{\sum_{i=1}^{n-k-1} \nu_{i+k} Z_i^2}{\sum_{i=1}^{n-k-1} Z_i^2} = d_U.$$

For a one-sided test of $H_0: \rho = 0$ against positive autocorrelation $H_1: \rho > 0$ at significance level $\alpha$, let $d_{L,\alpha}$ and $d_{U,\alpha}$ denote the $\alpha$-quantiles of $d_L$ and $d_U$ (tabulated originally for $n = 15$ to $100$ and $k \le 5$ {{cite:durbin_watson1951}} and extended to $n = 6$ to $200$ and $k \le 20$ {{cite:savin_white1977}}):

| Observed statistic | Decision against $H_1: \rho > 0$ | Decision against $H_1: \rho < 0$ (using $4 - d$) |
| --- | --- | --- |
| $d < d_{L,\alpha}$ | Reject $H_0$ (positive autocorrelation) | — |
| $d_{L,\alpha} \le d \le d_{U,\alpha}$ | Inconclusive | — |
| $d_{U,\alpha} < d < 4 - d_{U,\alpha}$ | Fail to reject $H_0$ | Fail to reject $H_0$ |
| $4 - d_{U,\alpha} \le d \le 4 - d_{L,\alpha}$ | — | Inconclusive |
| $d > 4 - d_{L,\alpha}$ | — | Reject $H_0$ (negative autocorrelation) |

For a two-sided test ($H_1: \rho \ne 0$) at level $\alpha$, compare $\min(d, 4 - d)$ against the one-sided $\alpha/2$ bounds $d_{L,\alpha/2}$ and $d_{U,\alpha/2}$ {{cite:durbin_watson1951}}. Whenever $d$ falls in the inconclusive zone, modern software avoids ambiguity by computing the exact tail probability $\mathbb{P}(d \le d_{\text{obs}}) = \mathbb{P}\!\left(\sum_{i=1}^{n-p} (\lambda_i - d_{\text{obs}}) Z_i^2 \le 0\right)$ numerically (via Imhof's characteristic-function inversion or Pan's algorithm) or using Durbin and Watson's $a + b d_U$ beta approximation {{cite:durbin_watson1971}}.

### Lagged dependent variables and Durbin's $h$-test

The bounds test requires all regressors in $\mathbf{X}$ to be strictly exogenous (independent of all past, present, and future disturbances). In dynamic [time series](time-series.qmd) models containing a lagged dependent variable,

$$y_t = \beta_0 + \gamma y_{t-1} + \mathbf{z}_t^\top \boldsymbol{\delta} + \varepsilon_t,$$

ordinary least squares residuals are systematically biased toward zero lag-1 correlation, which pulls $d$ toward $2$ even when true serial correlation is strong and invalidates the Durbin–Watson critical bounds {{cite:durbin1970}}.

To restore valid large-sample inference when $y_{t-1}$ is present, Durbin derived the **Durbin $h$-statistic** {{cite:durbin1970}}:

$$h = \hat{\rho}_1 \sqrt{\frac{n}{1 - n\,\widehat{\mathrm{Var}}(\hat{\gamma})}} = \left(1 - \frac{d}{2}\right)\sqrt{\frac{n}{1 - n\,\widehat{\mathrm{Var}}(\hat{\gamma})}},$$

where $\widehat{\mathrm{Var}}(\hat{\gamma})$ is the ordinary least squares variance estimate of the coefficient on $y_{t-1}$. Under $H_0: \rho = 0$, $h$ converges in distribution to $\mathcal{N}(0, 1)$.

::: {.callout-warning}
### When Durbin's $h$-statistic cannot be computed

If $n\,\widehat{\mathrm{Var}}(\hat{\gamma}) \ge 1$, the denominator inside the square root is zero or negative and $h$ is undefined. In that situation—or whenever testing for higher-order $\mathrm{AR}(q)$ or $\mathrm{MA}(q)$ autocorrelation beyond lag $1$—use Durbin's alternative auxiliary regression test {{cite:durbin1970}} (regressing $e_t$ on $e_{t-1}$ and all original regressors, then testing the coefficient on $e_{t-1}$) or the Breusch–Godfrey Lagrange multiplier test.
:::

## Worked example

Consider $n = 8$ annual observations of a response $y_t$ regressed on a linear time index $t = 1, \dots, 8$ via [simple linear regression](simple-linear-regression.qmd) with an intercept ($p = 2$, $k = 1$):

| Period $t$ | Observed $y_t$ | Fitted $\hat{y}_t = 10 + 2t$ | Residual $e_t$ | $e_t^2$ | First diff. $e_t - e_{t-1}$ | $(e_t - e_{t-1})^2$ |
| --- | --- | --- | --- | --- | --- | --- |
| $1$ | $15$ | $12$ | $+3$ | $9$ | — | — |
| $2$ | $16$ | $14$ | $+2$ | $4$ | $-1$ | $1$ |
| $3$ | $15$ | $16$ | $-1$ | $1$ | $-3$ | $9$ |
| $4$ | $14$ | $18$ | $-4$ | $16$ | $-3$ | $9$ |
| $5$ | $16$ | $20$ | $-4$ | $16$ | $0$ | $0$ |
| $6$ | $21$ | $22$ | $-1$ | $1$ | $+3$ | $9$ |
| $7$ | $26$ | $24$ | $+2$ | $4$ | $+3$ | $9$ |
| $8$ | $29$ | $26$ | $+3$ | $9$ | $+1$ | $1$ |

### Step 1: Verify the ordinary least squares fit

The sample means are $\bar{t} = 4.5$ and $\bar{y} = 152/8 = 19$. With $\sum_{t=1}^8 (t - \bar{t})^2 = 42$ and $\sum_{t=1}^8 (t - \bar{t})(y_t - \bar{y}) = 84$, the ordinary least squares line is $\hat{\beta}_1 = 84/42 = 2$ and $\hat{\beta}_0 = 19 - 2(4.5) = 10$. The residuals satisfy both normal equations exactly: $\sum_{t=1}^8 e_t = 0$ and $\sum_{t=1}^8 (t - 4.5) e_t = 0$.

### Step 2: Compute $d$ and check the lag-1 autocorrelation identity

Summing the squared residuals and squared first differences from the table gives

$$\sum_{t=1}^8 e_t^2 = 60, \qquad \sum_{t=2}^8 (e_t - e_{t-1})^2 = 38,$$

so the exact Durbin–Watson statistic is

$$d = \frac{38}{60} = \frac{19}{30} \approx 0.6333.$$

The lag-1 cross-product is $\sum_{t=2}^8 e_t e_{t-1} = (3)(2) + (2)(-1) + (-1)(-4) + (-4)(-4) + (-4)(-1) + (-1)(2) + (2)(3) = 32$, giving $\hat{\rho}_1 = 32/60 = 8/15 \approx 0.5333$. The large-sample approximation $2(1 - \hat{\rho}_1) = 14/15 \approx 0.9333$ overstates $d$ by the exact endpoint correction

$$\frac{e_1^2 + e_8^2}{\sum_{t=1}^8 e_t^2} = \frac{9 + 9}{60} = \frac{3}{10} = 0.3000,$$

confirming $d = \frac{14}{15} - \frac{3}{10} = \frac{19}{30} \approx 0.6333$.

### Step 3: Compare against the exact null mean and bounds

For $\mathbf{X} = [\mathbf{1}, \mathbf{t}]$ with $n = 8$, the centered trend vector $\mathbf{t}_c = \mathbf{t} - 4.5\,\mathbf{1}$ has unit consecutive differences, so $\mathbf{t}_c^\top \mathbf{A} \mathbf{t}_c = 7$ and $\mathbf{t}_c^\top \mathbf{t}_c = 42$. Hence

$$\operatorname{tr}(\mathbf{M}\mathbf{A}) = \operatorname{tr}(\mathbf{A}) - \frac{\mathbf{t}_c^\top \mathbf{A} \mathbf{t}_c}{\mathbf{t}_c^\top \mathbf{t}_c} = 14 - \frac{7}{42} = \frac{83}{6}, \qquad \E[d] = \frac{83/6}{8 - 2} = \frac{83}{36} \approx 2.3056.$$

The observed value $d = 0.6333$ lies far below both the exact null expectation $2.3056$ and the $5\%$ lower bound for $n = 8, k = 1$ {{cite:savin_white1977}}, confirming strong positive first-order autocorrelation in the residuals (visually evident in the smooth wave $+, +, -, -, -, -, +, +$).

## Assumptions and limits

1. **Intercept required for standard bounds.** The standard $d_L$ and $d_U$ tables assume $\mathbf{1}$ lies in the column space of $\mathbf{X}$ so that $\nu_0 = 0$ is projected out. Regressions forced through the origin require separate no-intercept bounds {{cite:durbin_watson1950}} {{cite:savin_white1977}}.
2. **Strictly exogenous regressors.** Including lagged dependent variables ($y_{t-1}, y_{t-2}, \dots$) biases $d$ toward $2$ and invalidates the test; use Durbin's $h$-test or the Breusch–Godfrey test instead {{cite:durbin1970}}.
3. **First-order ($\mathrm{AR}(1)$) sensitivity only.** Because $d$ inspects only consecutive residual differences $e_t - e_{t-1}$, it can have near-zero power against seasonal autocorrelation (such as lag $4$ in quarterly data or lag $12$ in monthly data) when lag-1 correlation is near zero.
4. **Normality and homoscedasticity under $H_0$.** The exact ratio-of-quadratic-forms distribution assumes $\boldsymbol{\varepsilon} \sim \mathcal{N}(\mathbf{0}, \sigma^2 \mathbf{I}_n)$. Heavy-tailed or heteroscedastic disturbances distort finite-sample critical values.
5. **Misspecification mimics autocorrelation.** Omitting a relevant trending or nonlinear predictor induces systematic runs of positive and negative residuals, producing a very small $d$ even when the true disturbance process is independent. Always check functional form before concluding that errors are autoregressive.

## Connections

- **[Ordinary least squares](ordinary-least-squares.qmd) and [multiple linear regression](multiple-linear-regression.qmd):** Under positive autocorrelation detected by a small $d$, OLS remains unbiased under strict exogeneity but loses Gauss–Markov efficiency and requires heteroscedasticity- and autocorrelation-consistent (Newey–West) standard errors or generalized least squares.
- **[Autocorrelation function](autocorrelation-function.qmd) and [autoregression and moving averages](autoregression-and-moving-averages.qmd):** The statistic $d \approx 2(1 - \hat{\rho}_1)$ targets lag-1 $\mathrm{AR}(1)$ correlation, whereas portmanteau tests (Box–Pierce, Ljung–Box) and Breusch–Godfrey tests jointly assess multiple lags.
- **[Econometrics](econometrics.qmd):** Historically developed in applied economics to diagnose serial dependence in aggregate time-series regressions {{cite:durbin_watson1950}} {{cite:durbin_watson1951}}.

## Check yourself

### Exercise 1: Exact statistic versus large-sample approximation

An ordinary least squares regression on $n = 5$ time-ordered observations produces residuals $e = (-2, -1, 0, 1, 2)$. Compute the exact Durbin–Watson statistic $d$, the sample lag-1 autocorrelation $\hat{\rho}_1$, the approximation $2(1 - \hat{\rho}_1)$, and the endpoint correction term, and verify the exact identity.

::: {.callout-tip collapse="true"}
### Answer

The residual sum of squares is $\sum_{t=1}^5 e_t^2 = 4 + 1 + 0 + 1 + 4 = 10$. Every consecutive difference is $e_t - e_{t-1} = 1$ for $t = 2, 3, 4, 5$, so $\sum_{t=2}^5 (e_t - e_{t-1})^2 = 4$, giving

$$d = \frac{4}{10} = 0.4.$$

The lag-1 cross-product is $(-2)(-1) + (-1)(0) + (0)(1) + (1)(2) = 4$, so $\hat{\rho}_1 = 4/10 = 0.4$ and $2(1 - \hat{\rho}_1) = 1.2$. The endpoint correction is $(e_1^2 + e_5^2)/10 = (4 + 4)/10 = 0.8$. Thus

$$2(1 - \hat{\rho}_1) - \frac{e_1^2 + e_5^2}{\sum_{t=1}^5 e_t^2} = 1.2 - 0.8 = 0.4 = d,$$

illustrating how large the endpoint correction can be when $n$ is very small.
:::

### Exercise 2: Applying the bounds test to positive and negative alternatives

An ordinary least squares regression with an intercept and $k = 2$ regressors on $n = 30$ observations has $5\%$ one-sided Durbin–Watson bounds $d_L = 1.28$ and $d_U = 1.57$. Classify each of the following observed statistics at the $5\%$ one-sided level: (a) $d_A = 1.12$ against $H_1: \rho > 0$; (b) $d_B = 1.44$ against $H_1: \rho > 0$; and (c) $d_C = 2.95$ against $H_1: \rho < 0$.

::: {.callout-tip collapse="true"}
### Answer

- **(a) $d_A = 1.12$:** Since $1.12 < d_L = 1.28$, reject $H_0$ in favor of positive first-order autocorrelation.
- **(b) $d_B = 1.44$:** Since $d_L = 1.28 \le 1.44 \le 1.57 = d_U$, the bounds test is **inconclusive**; compute an exact $p$-value using the design matrix $\mathbf{X}$.
- **(c) $d_C = 2.95$:** For $H_1: \rho < 0$, evaluate $4 - d_C = 4 - 2.95 = 1.05$. Because $1.05 < d_L = 1.28$ (equivalently $d_C > 4 - d_L = 2.72$), reject $H_0$ in favor of negative first-order autocorrelation.
:::

### Exercise 3: Durbin's $h$-test with a lagged dependent variable

A dynamic regression $y_t = \beta_0 + \gamma y_{t-1} + \delta z_t + \varepsilon_t$ fitted to $n = 100$ observations yields $\widehat{\mathrm{Var}}(\hat{\gamma}) = 0.0036$ and Durbin–Watson statistic $d = 1.68$. Compute Durbin's $h$-statistic and test $H_0: \rho = 0$ against $H_1: \rho \ne 0$ at the $5\%$ significance level.

::: {.callout-tip collapse="true"}
### Answer

First check that $n\,\widehat{\mathrm{Var}}(\hat{\gamma}) = 100(0.0036) = 0.36 < 1$, so Durbin's $h$-statistic is well-defined. With $1 - d/2 = 1 - 0.84 = 0.16$:

$$h = 0.16 \sqrt{\frac{100}{1 - 0.36}} = 0.16 \sqrt{\frac{100}{0.64}} = 0.16 \times \frac{10}{0.8} = 0.16 \times 12.5 = 2.00.$$

Because $|h| = 2.00 > 1.96$ (the two-sided $5\%$ standard normal critical value), reject $H_0: \rho = 0$ and conclude there is statistically significant evidence of first-order serial correlation.
:::
