---
title: "Mann–Kendall test and Theil–Sen estimator"
subtitle: "Nonparametric detection and robust slope estimation of monotonic trends in time series"
date: "2026-12-13"
categories: [Statistical inference]
summary: "Definition of the Mann–Kendall trend test statistic S, tie-corrected variance, continuity-corrected normal approximation, and the companion Theil–Sen median slope estimator and intercept; breakdown point, asymptotic relative efficiency, seasonal and autocorrelation-adjusted extensions, worked hydrological example, assumptions/limits, connections, and exercises."
---

## Lead context

The Mann–Kendall test and the Theil–Sen estimator form the standard nonparametric pair for detecting and quantifying monotonic trends in ordered data, especially environmental, hydrological, and climatological time series. Rather than fitting a parametric linear regression model and testing its ordinary least squares slope under Gaussian error assumptions, the Mann–Kendall test evaluates whether later observations systematically exceed earlier ones using only the signs of pairwise differences, while the Theil–Sen estimator summarizes the rate of change as the median of all pairwise slopes.

Because both procedures rely on ranks and medians rather than raw magnitudes, they remain invariant under strictly increasing transformations of the response, tolerate missing time points and non-normal skewness, and resist severe outliers that can distort ordinary least squares dramatically. Under independent identically distributed Gaussian errors, the Theil–Sen slope achieves an asymptotic relative efficiency of roughly ninety-five percent compared with ordinary least squares while maintaining a breakdown point near twenty-nine percent.

Originally formulated by Mann as a nonparametric test against trend and paired with the median-slope estimator developed by Theil and Sen, the framework extends naturally to periodic series via the seasonal Mann–Kendall test and to serially correlated series via effective-sample-size variance corrections.

## Definition — Mann–Kendall test and Theil–Sen estimator

Suppose we observe a series of $n$ measurements $y_1, y_2, \dots, y_n$ recorded at strictly increasing times $t_1 < t_2 < \dots < t_n$. We wish to test the null hypothesis $H_0$ that the observations are independent and identically distributed (no monotonic trend) against the alternative $H_1$ that a monotonic upward or downward trend is present.

### Mann–Kendall statistic and variance

The **Mann–Kendall statistic** $S$ sums the signs of all $\binom{n}{2} = n(n-1)/2$ forward pairwise differences {{cite:mann1945}}:

$$S = \sum_{i=1}^{n-1} \sum_{j=i+1}^{n} \operatorname{sgn}(y_j - y_i), \qquad \operatorname{sgn}(x) = \begin{cases} +1 & \text{if } x > 0, \\ 0 & \text{if } x = 0, \\ -1 & \text{if } x < 0. \end{cases}$$

A large positive $S$ indicates an upward monotonic trend, whereas a large negative $S$ indicates a downward trend. Dividing $S$ by the total number of pairs yields [Kendall's tau](kendall-s-tau.qmd) between the series $y$ and the time index $t$:

$$\tau = \frac{S}{\binom{n}{2}} = \frac{2S}{n(n-1)} \in [-1, 1].$$

Under $H_0$, every ordering of the observations is equally likely, so $\E[S] = 0$. When there are no tied values, the exact null variance is

$$\operatorname{Var}(S) = \frac{n(n-1)(2n+5)}{18}.$$

When the series contains $g$ distinct tied groups, with the $p$-th tied group having $t_p \ge 2$ equal observations, the tie-corrected variance is {{cite:mann1945}} {{cite:sen1968}}:

$$\operatorname{Var}(S) = \frac{1}{18}\left[n(n-1)(2n+5) - \sum_{p=1}^{g} t_p(t_p - 1)(2t_p + 5)\right].$$

For small samples ($n \le 10$), exact $p$-values are obtained from the permutation distribution of $S$. For larger samples, $S$ is approximately [normally distributed](normal-distribution.qmd), and the continuity-corrected test statistic is

$$Z_{\mathrm{MK}} = \begin{cases} \dfrac{S - 1}{\sqrt{\operatorname{Var}(S)}} & \text{if } S > 0, \\[8pt] 0 & \text{if } S = 0, \\[8pt] \dfrac{S + 1}{\sqrt{\operatorname{Var}(S)}} & \text{if } S < 0. \end{cases}$$

At significance level $\alpha$, a two-sided test rejects $H_0$ when $|Z_{\mathrm{MK}}| > z_{1 - \alpha/2}$.

### Theil–Sen slope estimator and intercept

The Mann–Kendall test determines whether a monotonic trend is statistically distinguishable from noise, but it does not estimate the magnitude of change per unit time. The companion **Theil–Sen estimator** (also called **Sen's slope**) defines the trend slope as the median of all $N = \binom{n}{2}$ pairwise slopes {{cite:sen1968}}:

$$\hat{\beta}_{\mathrm{TS}} = \operatorname{median}_{1 \le i < j \le n} \left(\frac{y_j - y_i}{t_j - t_i}\right).$$

Once $\hat{\beta}_{\mathrm{TS}}$ is computed, a robust intercept is given by the median of the implied intercepts across all observations:

$$\hat{\alpha}_{\mathrm{TS}} = \operatorname{median}_{1 \le i \le n} \left(y_i - \hat{\beta}_{\mathrm{TS}} t_i\right).$$

Sen {{cite:sen1968}} also derived an exact distribution-free $(1-\alpha)$ [confidence interval](confidence-interval.qmd) for the true linear slope $\beta$. Let $Q_{(1)} \le Q_{(2)} \le \dots \le Q_{(N)}$ denote the $N = \binom{n}{2}$ pairwise slopes sorted in ascending order, and define

$$C_\alpha = z_{1 - \alpha/2}\sqrt{\operatorname{Var}(S)}, \qquad M_1 = \frac{N - C_\alpha}{2}, \qquad M_2 = \frac{N + C_\alpha}{2} + 1.$$

The lower and upper confidence limits are $Q_{(M_1)}$ and $Q_{(M_2)}$ (interpolating or rounding conservatively to integer ranks when $M_1$ or $M_2$ is non-integer).

## Properties — Robustness, efficiency, and extensions

### Equivalence of the test and estimator

Because $t_j - t_i > 0$ for every pair $i < j$, the sign of each pairwise slope $Q_{ij} = (y_j - y_i)/(t_j - t_i)$ equals $\operatorname{sgn}(y_j - y_i)$. Consequently, the Mann–Kendall statistic $S$ counts how many pairwise slopes are positive minus how many are negative. Testing $H_0: \beta = 0$ via the Mann–Kendall test is therefore directly dual to checking whether Sen's confidence interval for $\hat{\beta}_{\mathrm{TS}}$ excludes zero {{cite:sen1968}}.

### Breakdown point and asymptotic efficiency

Ordinary least squares regression has a breakdown point of $0\%$: a single arbitrarily corrupted observation can drive the estimated slope to $\pm \infty$. In contrast, the Theil–Sen slope estimator has an asymptotic breakdown point of

$$\varepsilon^* = 1 - \frac{1}{\sqrt{2}} \approx 0.2929 \quad (29.3\%),$$

meaning that nearly $30\%$ of observations can be arbitrarily corrupted without driving $\hat{\beta}_{\mathrm{TS}}$ to infinity. Despite this high resistance, under independent identically distributed normal errors and equally spaced time points, $\hat{\beta}_{\mathrm{TS}}$ achieves an asymptotic relative efficiency (ARE) of $3/\pi \approx 0.955$ relative to ordinary least squares—losing less than $5\%$ efficiency in the Gaussian ideal while strongly outperforming ordinary least squares under heavy-tailed or skewed errors {{cite:sen1968}}.

### Seasonal Mann–Kendall test

Many environmental and economic series exhibit strong periodic cycles (such as monthly river discharge or quarterly sales) that would obscure or mimic a long-term trend if all months were compared directly. Hirsch, Slack, and Smith {{cite:hirsch_slack_smith1982}} resolved this by computing the Mann–Kendall statistic $S_m$ and variance $\operatorname{Var}(S_m)$ separately within each of the $M$ seasons ($m = 1, \dots, M$, comparing January only with January, February only with February, and so on) and summing across seasons:

$$S_{\mathrm{seas}} = \sum_{m=1}^{M} S_m, \qquad \operatorname{Var}(S_{\mathrm{seas}}) = \sum_{m=1}^{M} \operatorname{Var}(S_m).$$

The companion **seasonal Theil–Sen slope** is the median of all pairwise slopes computed strictly within matching seasons {{cite:hirsch_slack_smith1982}}.

### Serial autocorrelation adjustment

Standard Mann–Kendall variance formulas assume serially independent observations. Positive lag-1 autocorrelation—ubiquitous in daily, monthly, and annual geophysical series—inflates the true variance of $S$, causing the unadjusted test to reject $H_0$ far too often when no real trend exists. Hamed and Rao {{cite:hamed_rao1998}} proposed a modified Mann–Kendall test that replaces $\operatorname{Var}(S)$ with a variance-inflated estimate

$$\operatorname{Var}^*(S) = \operatorname{Var}(S) \cdot \frac{n}{n^*}, \qquad \frac{n}{n^*} = 1 + \frac{2}{n(n-1)(n-2)} \sum_{k=1}^{n-1} (n - k)(n - k - 1)(n - k - 2)\, \rho_S(k),$$

where $\rho_S(k)$ is the autocorrelation of the detrended ranks at lag $k$ (typically retaining only statistically significant lags) {{cite:hamed_rao1998}}.

## Worked example

An environmental monitoring station records annual peak stream discharge $y_t$ (in $\mathrm{m}^3/\mathrm{s}$) over $n = 6$ consecutive years $t = 1, 2, 3, 4, 5, 6$:

| Year $t_i$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|---:|
| Discharge $y_i$ | 10 | 12 | 11 | 14 | 15 | 18 |

### Step 1: Compute all pairwise signs and slopes

There are $N = \binom{6}{2} = 15$ forward pairs $(i, j)$ with $1 \le i < j \le 6$:

| Pair $(i, j)$ | $y_j - y_i$ | $\operatorname{sgn}(y_j - y_i)$ | $t_j - t_i$ | Slope $(y_j - y_i)/(t_j - t_i)$ |
|---|---:|---:|---:|---:|
| $(1, 2)$ | $+2$ | $+1$ | 1 | $2.000$ |
| $(1, 3)$ | $+1$ | $+1$ | 2 | $0.500$ |
| $(1, 4)$ | $+4$ | $+1$ | 3 | $4/3 \approx 1.333$ |
| $(1, 5)$ | $+5$ | $+1$ | 4 | $1.250$ |
| $(1, 6)$ | $+8$ | $+1$ | 5 | $1.600$ |
| $(2, 3)$ | $-1$ | $-1$ | 1 | $-1.000$ |
| $(2, 4)$ | $+2$ | $+1$ | 2 | $1.000$ |
| $(2, 5)$ | $+3$ | $+1$ | 3 | $1.000$ |
| $(2, 6)$ | $+6$ | $+1$ | 4 | $1.500$ |
| $(3, 4)$ | $+3$ | $+1$ | 1 | $3.000$ |
| $(3, 5)$ | $+4$ | $+1$ | 2 | $2.000$ |
| $(3, 6)$ | $+7$ | $+1$ | 3 | $7/3 \approx 2.333$ |
| $(4, 5)$ | $+1$ | $+1$ | 1 | $1.000$ |
| $(4, 6)$ | $+4$ | $+1$ | 2 | $2.000$ |
| $(5, 6)$ | $+3$ | $+1$ | 1 | $3.000$ |

### Step 2: Mann–Kendall statistic, variance, and $p$-value

Fourteen pairs have positive differences and one pair—$(2, 3)$—has a negative difference, giving

$$S = 14 - 1 = 13, \qquad \tau = \frac{13}{15} \approx 0.8667.$$

Since there are no tied values,

$$\operatorname{Var}(S) = \frac{6 \times 5 \times 17}{18} = \frac{85}{3} \approx 28.3333, \qquad \sqrt{\operatorname{Var}(S)} \approx 5.3229.$$

The continuity-corrected normal statistic is

$$Z_{\mathrm{MK}} = \frac{13 - 1}{\sqrt{85/3}} = \frac{12\sqrt{3}}{\sqrt{85}} \approx 2.2544,$$

yielding an approximate two-sided $p$-value of $2\bigl(1 - \Phi(2.2544)\bigr) \approx 0.0242$. Because $n = 6$ is small, we can also check the exact permutation distribution over all $6! = 720$ orderings: $1$ permutation gives $S = 15$ and $5$ adjacent-swap permutations give $S = 13$, so by symmetry $12$ of $720$ permutations satisfy $|S| \ge 13$, giving an exact two-sided $p$-value of $12/720 = 1/60 \approx 0.0167$. Both exact and asymptotic tests reject $H_0$ at $\alpha = 0.05$, supporting an upward trend.

### Step 3: Theil–Sen slope and intercept

Sorting all $15$ pairwise slopes in ascending order gives

$$-1,\; 0.5,\; 1,\; 1,\; 1,\; 1.25,\; \frac{4}{3},\; \mathbf{1.5},\; 1.6,\; 2,\; 2,\; 2,\; \frac{7}{3},\; 3,\; 3.$$

The median is the $8$-th ordered slope:

$$\hat{\beta}_{\mathrm{TS}} = 1.5\text{ m}^3/\mathrm{s}\text{ per year}.$$

Computing $y_i - 1.5 t_i$ for $i = 1, \dots, 6$ yields $8.5, 9.0, 6.5, 8.0, 7.5, 9.0$. Sorting these six values gives $6.5, 7.5, 8.0, 8.5, 9.0, 9.0$, so the robust intercept is

$$\hat{\alpha}_{\mathrm{TS}} = \frac{8.0 + 8.5}{2} = 8.25\text{ m}^3/\mathrm{s}.$$

The fitted Theil–Sen trend line is $\hat{y}(t) = 8.25 + 1.5 t$.

## Assumptions and limits

1. **Serial independence.** The unadjusted Mann–Kendall test assumes observations are independent in time. Positive autocorrelation inflates $\operatorname{Var}(S)$ and produces spurious trend detections unless corrected via effective sample size {{cite:hamed_rao1998}} or block-resampling methods.
2. **Monotonicity only.** Because $S$ sums signs across all forward pairs, non-monotonic patterns—such as a steep rise followed by a symmetric decline—can cancel to $S \approx 0$ even when strong nonlinear change is present. Always plot the series before relying on $S$ alone.
3. **Seasonality.** Applying the ordinary Mann–Kendall test to unaggregated sub-annual data conflates seasonal cycles with long-term drift. Use the seasonal Mann–Kendall test {{cite:hirsch_slack_smith1982}} when periodic structure is present.
4. **Small-sample normal approximation.** For $n < 10$, the discrete distribution of $S$ deviates noticeably from normality; use exact permutation tables or enumeration rather than $Z_{\mathrm{MK}}$ alone.
5. **Ties and censored observations.** Tied values (including left-censored non-detects set to a common detection limit) reduce $\operatorname{Var}(S)$ and require the tie-corrected variance formula; heavy censoring can bias $\hat{\beta}_{\mathrm{TS}}$ toward zero.

## Connections

- **[Kendall's tau](kendall-s-tau.qmd) and [correlation](correlation.qmd):** The Mann–Kendall test is mathematically identical to testing Kendall's rank correlation $\tau$ between the response $y$ and the time index $t$ {{cite:mann1945}}.
- **[Durbin–Watson test](durbin-watson-test.qmd) and [runs test](runs-test.qmd):** Diagnostic checks for serial correlation and randomness in residuals help determine whether the independence assumption of the unadjusted Mann–Kendall test holds or whether a variance-inflated modification {{cite:hamed_rao1998}} is required.
- **[Normal distribution](normal-distribution.qmd) and [confidence interval](confidence-interval.qmd):** Large-sample inference for $Z_{\mathrm{MK}}$ and Sen's rank-based confidence interval for $\beta$ both rely on the asymptotic normality of $S$ {{cite:sen1968}}.

## Check yourself

### Exercise 1: Tie-corrected Mann–Kendall statistic and variance

A short series of $n = 5$ annual measurements at $t = (1, 2, 3, 4, 5)$ is $y = (4, 6, 6, 8, 10)$. Compute the Mann–Kendall statistic $S$, the tie-corrected variance $\operatorname{Var}(S)$, and the continuity-corrected $Z_{\mathrm{MK}}$.

::: {.callout-tip collapse="true"}
### Answer

Among the $\binom{5}{2} = 10$ forward pairs, only $(2, 3)$ is tied ($6 - 6 = 0$), and all remaining $9$ pairs have strictly positive differences. Therefore

$$S = 9.$$

There is $g = 1$ tied group of size $t_1 = 2$ (the repeated value $6$). The untied variance is $5 \times 4 \times 15 / 18 = 50/3$, and the tie correction subtracts $2 \times 1 \times 9 / 18 = 1$, giving

$$\operatorname{Var}(S) = \frac{50}{3} - 1 = \frac{47}{3} \approx 15.6667.$$

The continuity-corrected normal statistic is

$$Z_{\mathrm{MK}} = \frac{9 - 1}{\sqrt{47/3}} = \frac{8\sqrt{3}}{\sqrt{47}} \approx 2.0212.$$
:::

### Exercise 2: Outlier resistance of Theil–Sen versus ordinary least squares

Consider five observations at $t = (1, 2, 3, 4, 5)$ that lie on the exact line $y = 2t$, except that the final measurement is corrupted by a recording error to $y_5 = 50$, yielding $y' = (2, 4, 6, 8, 50)$. Compute both the Theil–Sen slope $\hat{\beta}_{\mathrm{TS}}$ and the ordinary least squares slope $\hat{\beta}_{\mathrm{OLS}}$ on $y'$.

::: {.callout-tip collapse="true"}
### Answer

For the Theil–Sen estimator, there are $\binom{5}{2} = 10$ pairwise slopes:

- The $\binom{4}{2} = 6$ pairs among the first four points all have slope $(2t_j - 2t_i)/(t_j - t_i) = 2$.
- The $4$ pairs involving $y'_5 = 50$ have slopes $(50-2)/4 = 12$, $(50-4)/3 = 46/3 \approx 15.33$, $(50-6)/2 = 22$, and $(50-8)/1 = 42$.

Sorting all $10$ slopes gives $2, 2, 2, 2, 2, 2, 12, 46/3, 22, 42$. The $5$-th and $6$-th values are both $2$, so $\hat{\beta}_{\mathrm{TS}} = 2$—completely unaffected by the outlier.

For ordinary least squares, $\bar{t} = 3$, $\sum (t_i - \bar{t})^2 = 10$, $\bar{y}' = 70/5 = 14$, and

$$\sum_{i=1}^5 (t_i - 3)(y'_i - 14) = (-2)(-12) + (-1)(-10) + 0(-8) + 1(-6) + 2(36) = 100.$$

Thus $\hat{\beta}_{\mathrm{OLS}} = 100 / 10 = 10$, a fivefold distortion caused by a single corrupted point.
:::

### Exercise 3: Deriving the asymptotic breakdown point of the Theil–Sen slope

Suppose a fraction $\varepsilon \in (0, 1)$ of the $n$ observations (with distinct $t_i$) are replaced by arbitrary corrupted values. By counting how many pairwise slopes remain uncorrupted, derive the asymptotic breakdown point $\varepsilon^* = 1 - 1/\sqrt{2} \approx 29.3\%$ of the Theil–Sen slope estimator as $n \to \infty$.

::: {.callout-tip collapse="true"}
### Answer

If $k = \lfloor \varepsilon n \rfloor$ observations are corrupted, then $n - k \approx (1 - \varepsilon)n$ observations remain clean. A pairwise slope $(y_j - y_i)/(t_j - t_i)$ is guaranteed to be bounded (uncorrupted) whenever both endpoints $i$ and $j$ belong to the clean subset. The number of clean pairs is

$$\binom{n - k}{2} = \frac{(n - k)(n - k - 1)}{2} \sim \frac{1}{2}(1 - \varepsilon)^2 n^2,$$

out of $\binom{n}{2} \sim \frac{1}{2} n^2$ total pairs. Thus the fraction of clean pairwise slopes converges to $(1 - \varepsilon)^2$.

The median of all pairwise slopes cannot be driven to $\pm\infty$ as long as strictly more than half of all pairwise slopes are clean:

$$(1 - \varepsilon)^2 > \frac{1}{2} \iff 1 - \varepsilon > \frac{1}{\sqrt{2}} \iff \varepsilon < 1 - \frac{1}{\sqrt{2}} \approx 0.2929.$$

Hence the asymptotic breakdown point of the Theil–Sen slope estimator is $\varepsilon^* = 1 - 1/\sqrt{2} \approx 29.3\%$.
:::
