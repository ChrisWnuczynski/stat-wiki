---
title: "Grubbs' test"
subtitle: "Parametric test for detecting a single outlier in a univariate normal sample using the maximum studentized deviation"
date: "2026-12-11"
categories: [Statistical inference]
summary: "Definition of two-sided and one-sided Grubbs statistics, Samuelson algebraic upper bound, exact leave-one-out sum-of-squares ratio identity, exact t-distribution critical value via Bonferroni disjointness, masking and Rosner's Generalized ESD procedure, worked n = 8 example, assumptions/limits, connections, and exercises."
---

## Lead context

Grubbs' test—also known as the maximum normed residual test or the extreme studentized deviate (ESD) test—is a classical parametric hypothesis test for detecting a single outlier in a univariate sample drawn from an approximately normal distribution. It measures how many sample standard deviations the most extreme observation lies from the sample mean and compares that standardized distance against exact critical values derived under normality.

Because the test statistic is constructed from the sample mean and sample standard deviation, both of which are pulled toward an extreme observation, Grubbs' test has a sharp finite-sample algebraic ceiling and is strictly equivalent to testing how much the residual sum of squares shrinks when the suspected point is omitted. Under normality, critical values follow directly from Student's t distribution with n minus two degrees of freedom, and at standard significance levels the Bonferroni bound across all n observations is exact rather than merely conservative.

Grubbs' test is designed to test for one outlier at a time. When two or more outliers lie on the same side of the distribution, they mutually inflate the sample standard deviation and can hide each other from a single-outlier test—a failure mode known as masking. When multiple outliers are suspected, analysts instead use Rosner's Generalized ESD procedure or robust scale estimators.

## Definition — Two-sided and one-sided Grubbs statistics

Let $X_1, X_2, \dots, X_n$ ($n \ge 3$) be independent observations with [sample mean](sample-variance-and-standard-deviation.qmd) $\bar{X} = \frac{1}{n}\sum_{i=1}^n X_i$, unbiased sample standard deviation $s = \sqrt{\frac{1}{n - 1}\sum_{i=1}^n (X_i - \bar{X})^2} > 0$, and order statistics $X_{(1)} \le X_{(2)} \le \dots \le X_{(n)}$.

Under the null hypothesis $H_0$, all $n$ observations come from a single [normal distribution](normal-distribution.qmd) $\mathcal{N}(\mu, \sigma^2)$ with unknown mean $\mu$ and variance $\sigma^2$ (no [outlier](outlier.qmd)). Under the alternative hypothesis $H_1$, exactly one observation is an outlier shifted away from $\mu$. The **two-sided Grubbs statistic** is {{cite:grubbs1950}} {{cite:grubbs1969}}

$$G = \frac{\max_{1 \le i \le n} |X_i - \bar{X}|}{s}.$$

When the direction of a suspected outlier is specified before inspecting the data, the **one-sided Grubbs statistics** test the maximum or minimum observation alone:

$$G_{\max} = \frac{X_{(n)} - \bar{X}}{s}, \qquad G_{\min} = \frac{\bar{X} - X_{(1)}}{s}.$$

Large values of $G$, $G_{\max}$, or $G_{\min}$ provide evidence against $H_0$. Because the same data estimate both $\bar{X}$ and $s$, $G$ is invariant under any positive affine rescaling $a X_i + b$ ($a > 0$), so its null distribution depends only on the sample size $n$.

## Properties — Algebraic bounds, variance ratio, and exact critical values

### Samuelson's algebraic upper bound

For any sample of size $n \ge 2$ with $s > 0$, the standardized deviation of every observation is bounded strictly by

$$G = \frac{\max_{1 \le i \le n} |X_i - \bar{X}|}{s} \le \frac{n - 1}{\sqrt{n}},$$

with equality if and only if $n - 1$ observations are identical and the remaining observation takes a different value. Consequently, even an arbitrarily huge outlier can never produce a Grubbs statistic larger than $(n - 1)/\sqrt{n}$: for $n = 3$, $G \le 2/\sqrt{3} \approx 1.1547$, and for $n = 8$, $G \le 7/\sqrt{8} \approx 2.4749$.

### Equivalence to the leave-one-out sum-of-squares ratio

Write $S^2 = \sum_{i=1}^n (X_i - \bar{X})^2 = (n - 1)s^2$ for the total sum of squared deviations, and $S_{-i}^2 = \sum_{j \ne i} (X_j - \bar{X}_{-i})^2$ for the sum of squared deviations after omitting $X_i$. Using the parallel-axis identity $\bar{X} - \bar{X}_{-i} = (X_i - \bar{X})/(n - 1)$ gives {{cite:grubbs1950}}

$$S_{-i}^2 = S^2 - \frac{n}{n - 1}(X_i - \bar{X})^2,$$

and dividing through by $S^2 = (n - 1)s^2$ links $G_i = |X_i - \bar{X}|/s$ directly to the fractional drop in sum of squares:

$$\frac{S_{-i}^2}{S^2} = 1 - \frac{n}{(n - 1)^2} G_i^2.$$

Testing for an unusually large value of $G$ is therefore algebraically identical to testing for an unusually small ratio $S_{-i}^2 / S^2$ (Grubbs' original $S_n^2 / S^2$ criterion {{cite:grubbs1950}}).

### Exact $t$-distribution critical values

Under $H_0: X_1, \dots, X_n \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(\mu, \sigma^2)$, the single-observation statistic $G_i = (X_i - \bar{X})/s$ transforms monotonically into a [Student's $t$](student-t-distribution.qmd) random variable with $n - 2$ [degrees of freedom](degrees-of-freedom.qmd):

$$T_i = \frac{X_i - \bar{X}}{s}\sqrt{\frac{n(n - 2)}{(n - 1)^2 - n G_i^2}} \sim t_{n - 2}.$$

Applying a [Bonferroni correction](bonferroni-correction.qmd) across the $n$ observations at two-sided significance level $\alpha$ (using the upper $\alpha/(2n)$ quantile $t_{\alpha/(2n),\, n - 2}$) yields the **two-sided Grubbs critical value** {{cite:grubbs1969}} {{cite:stefansky1972}}:

$$G_{\text{crit}}(\alpha, n) = \frac{n - 1}{\sqrt{n}} \sqrt{\frac{t_{\alpha/(2n),\, n - 2}^2}{n - 2 + t_{\alpha/(2n),\, n - 2}^2}}.$$

For a one-sided test ($G_{\max}$ or $G_{\min}$) at level $\alpha$, replace $\alpha/(2n)$ with $\alpha/n$. Remarkably, because two observations in the same sample cannot simultaneously satisfy $|X_i - \bar{X}|/s > \sqrt{(n - 1)/2}$, the tail events $\{|G_i| > c\}$ are mutually exclusive whenever $c > \sqrt{(n - 1)/2}$ {{cite:stefansky1972}}. At standard significance levels ($\alpha \le 0.05$, $n \ge 3$), the critical threshold exceeds this disjointness boundary, so the Bonferroni formula above gives the **exact** null critical value rather than an upper bound.

### Masking, swamping, and Rosner's Generalized ESD test

Grubbs' test is calibrated for a **single** outlier. When a sample contains multiple outliers, two failure modes arise {{cite:grubbs1969}} {{cite:rosner1983}}:

- **Masking:** two or more outliers on the same tail inflate $s$ and pull $\bar{X}$ toward them, driving $G$ below the critical value so that none of the outliers are detected.
- **Swamping:** an extreme outlier distorts $\bar{X}$ and $s$ in a way that causes a clean observation to be flagged once sequential deletion begins.

To detect up to a pre-specified maximum of $r$ outliers without suffering from masking, **Rosner's Generalized ESD (GESD) procedure** {{cite:rosner1983}} iteratively computes $R_j = \max_i |X_i - \bar{X}|/s$ on the remaining $n - j + 1$ observations, removes the maximizing point at each step $j = 1, \dots, r$, and compares each $R_j$ against its stage-specific critical value $\lambda_j = G_{\text{crit}}(\alpha, n - j + 1)$. The number of detected outliers is the **largest** index $j \in \{1, \dots, r\}$ satisfying $R_j > \lambda_j$, which flags all $j$ removed observations even when earlier steps were masked.

## Worked example

Consider $n = 8$ replicate laboratory measurements of a chemical concentration (in mg/L):

$$10, \; 11, \; 11, \; 12, \; 12, \; 13, \; 13, \; 22.$$

We test $H_0$: the sample contains no outlier (drawn from a single normal distribution) against the two-sided alternative $H_1$ at $\alpha = 0.05$.

### Step 1: Compute the sample mean, standard deviation, and $G$

The sample sum is $\sum_{i=1}^8 x_i = 104$, so $\bar{x} = 104 / 8 = 13$. The deviations $x_i - 13$ are $-3, -2, -2, -1, -1, 0, 0, +9$, giving total sum of squares

$$S^2 = \sum_{i=1}^8 (x_i - 13)^2 = 9 + 4 + 4 + 1 + 1 + 0 + 0 + 81 = 100.$$

Hence $s^2 = 100 / 7$, $s = 10 / \sqrt{7} \approx 3.7796$, and the largest absolute deviation occurs at $x_{(8)} = 22$ with $|22 - 13| = 9$:

$$G = \frac{9}{10 / \sqrt{7}} = \frac{9\sqrt{7}}{10} \approx 2.3812.$$

### Step 2: Check the leave-one-out sum-of-squares ratio

Omitting $x_{(8)} = 22$ leaves $S_{-8}^2 = S^2 - \frac{8}{7}(9)^2 = 100 - \frac{648}{7} = \frac{52}{7} \approx 7.4286$, so

$$\frac{S_{-8}^2}{S^2} = \frac{52}{700} = \frac{13}{175} \approx 0.0743.$$

Over $92.5\%$ of the total sample sum of squares is attributable to that single observation.

### Step 3: Compare with the exact critical value

For $n = 8$ and two-sided $\alpha = 0.05$, we need the upper $\alpha / (2n) = 0.05 / 16 = 0.003125$ quantile of $t_6$, which is $t_{0.003125,\, 6} \approx 4.1152$. Substituting into the critical value formula gives

$$G_{\text{crit}}(0.05, 8) = \frac{7}{\sqrt{8}}\sqrt{\frac{4.1152^2}{6 + 4.1152^2}} \approx 2.1266.$$

(For a pre-specified one-sided upper test at $\alpha = 0.05$, $t_{0.00625,\, 6} \approx 3.5212$ yields $G_{\text{crit, one-sided}}(0.05, 8) \approx 2.0317$.) Because $G = 2.3812 > 2.1266$ (and well below the Samuelson ceiling $7/\sqrt{8} \approx 2.4749$), we reject $H_0$ at $\alpha = 0.05$ and flag $22$ as a statistically significant outlier.

## Assumptions and limits

1. **Normality of the non-outlying bulk.** Grubbs' test assumes that under $H_0$ all observations are drawn from a normal distribution. Heavy-tailed or skewed distributions (such as lognormal or exponential data) routinely trigger false outlier rejections; inspect a [normal quantile plot](normal-quantile-plot.qmd) before testing.
2. **Single-outlier calibration and masking.** Applying Grubbs' test when two or more outliers lie on the same side can fail completely due to masking {{cite:grubbs1969}}. Use Rosner's Generalized ESD test {{cite:rosner1983}} or Grubbs' two-outlier variance-ratio test when multiple anomalies are plausible.
3. **Minimum sample size.** Although defined for $n \ge 3$, power is extremely limited for $n \le 6$ because the Samuelson ceiling $(n - 1)/\sqrt{n}$ lies close to the critical value; Dixon's $Q$ ratio tests {{cite:dixon1950}} were historically used for very small samples ($3 \le n \le 10$), though Grubbs' test is generally more powerful under normality.
4. **Do not delete outliers automatically.** A significant Grubbs statistic flags an observation as incompatible with a single normal sample, not necessarily as a recording error. Always investigate the physical or data-collection cause before deciding whether to correct, retain, or model the point with a heavy-tailed distribution.
5. **Univariate i.i.d. data only.** Grubbs' test does not account for covariates or serial dependence; in regression models, evaluate externally studentized residuals and influence diagnostics instead.

## Connections

- **[Outlier](outlier.qmd) and [five-number summary and boxplot](five-number-summary-and-boxplot.qmd):** Exploratory rules such as the $1.5 \times \mathrm{IQR}$ fence provide robust visual screening without normality assumptions, whereas Grubbs' test supplies a formal parametric significance test under normality.
- **[Student's $t$-distribution](student-t-distribution.qmd) and [Bonferroni correction](bonferroni-correction.qmd):** Grubbs' exact critical value arises from transforming each studentized deviation to a $t_{n-2}$ variable and applying a Bonferroni union bound that becomes exact in the disjoint extreme tail {{cite:stefansky1972}}.
- **[Normal quantile plot](normal-quantile-plot.qmd):** Essential diagnostic companion to check whether the bulk of the sample is plausibly normal before interpreting a Grubbs rejection as an isolated outlier rather than skewness or heavy tails.

## Check yourself

### Exercise 1: Samuelson's algebraic upper bound

For a sample of size $n = 5$, compute the Samuelson algebraic upper bound $(n - 1)/\sqrt{n}$ on Grubbs' statistic. Verify directly that the sample $(0, 0, 0, 0, 5)$ achieves this bound with equality.

::: {.callout-tip collapse="true"}
### Answer

For $n = 5$, the upper bound is

$$\frac{n - 1}{\sqrt{n}} = \frac{4}{\sqrt{5}} \approx 1.7889.$$

For the sample $(0, 0, 0, 0, 5)$, the mean is $\bar{x} = 5/5 = 1$, the deviations are $(-1, -1, -1, -1, +4)$, and the sum of squared deviations is $S^2 = 4(1) + 16 = 20$. The unbiased sample variance is $s^2 = 20/4 = 5$, so $s = \sqrt{5}$. Thus

$$G = \frac{|5 - 1|}{\sqrt{5}} = \frac{4}{\sqrt{5}} \approx 1.7889,$$

achieving the algebraic ceiling with equality.
:::

### Exercise 2: Demonstrating masking with two outliers

Suppose a second extreme reading replaces one normal reading in an $n = 8$ sample, producing $(10, 11, 11, 12, 12, 12, 22, 22)$. Compute $\bar{x}$, $s$, and Grubbs' two-sided statistic $G$, and compare $G$ against the $5\%$ two-sided critical value $G_{\text{crit}}(0.05, 8) \approx 2.1266$. Explain the result.

::: {.callout-tip collapse="true"}
### Answer

The sum of the eight observations is $112$, so $\bar{x} = 112/8 = 14$. The deviations from $14$ are $(-4, -3, -3, -2, -2, -2, +8, +8)$, giving

$$S^2 = 16 + 9 + 9 + 4 + 4 + 4 + 64 + 64 = 174, \qquad s = \sqrt{\frac{174}{7}} \approx 4.9857.$$

The maximum absolute deviation is $|22 - 14| = 8$, yielding

$$G = \frac{8}{\sqrt{174/7}} = 8\sqrt{\frac{7}{174}} \approx 1.6046.$$

Because $1.6046 < 2.1266$, Grubbs' test fails to reject $H_0$ at $\alpha = 0.05$. Even though both $22$s are just as extreme as the single outlier in the worked example, their combined presence raises $\bar{x}$ from $13$ to $14$ and inflates $s$ from $3.7796$ to $4.9857$, masking both outliers from a single-outlier test.
:::

### Exercise 3: Leave-one-out sum-of-squares ratio

In a sample of $n = 10$ observations, the most extreme point produces Grubbs' statistic $G = 2.40$. Using the exact variance-ratio identity, find the exact fraction of the total sum of squares $S^2$ that remains after removing that observation, and the percentage of $S^2$ explained by the single point.

::: {.callout-tip collapse="true"}
### Answer

Substituting $n = 10$ and $G = 2.40 = 12/5$ into the exact identity:

$$\frac{S_{-i}^2}{S^2} = 1 - \frac{n}{(n - 1)^2} G^2 = 1 - \frac{10}{81}\left(\frac{12}{5}\right)^2 = 1 - \frac{10}{81}\cdot\frac{144}{25} = 1 - \frac{32}{45} = \frac{13}{45} \approx 0.2889.$$

Thus exactly $13/45$ ($\approx 28.89\%$) of the total sum of squares remains after removing the suspect point, meaning that the single observation accounts for $32/45 \approx 71.11\%$ of $S^2$.
:::
