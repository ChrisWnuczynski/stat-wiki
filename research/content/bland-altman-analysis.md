---
title: "Bland–Altman analysis"
subtitle: "Graphical and parametric assessment of agreement between two quantitative measurement methods"
date: "2026-12-12"
categories: [Statistical inference]
summary: "Definition of the Bland–Altman (mean-difference) plot, fixed bias, 95 percent limits of agreement, confidence intervals for bias and limits, algebraic proof of why plotting differences against averages avoids spurious correlation, proportional bias and log-scale ratio limits, worked clinical blood-pressure example, assumptions/limits, connections, and exercises."
---

## Lead context

Bland–Altman analysis is a graphical and parametric method for evaluating agreement between two quantitative measurement instruments or clinical assays applied to the same subjects. Rather than regressing one method on the other or reporting a Pearson correlation coefficient—which measures linear association rather than numerical equivalence—it plots each pairwise difference between the two methods against the pairwise average of the two measurements.

The plot summarizes agreement with three horizontal reference lines: the sample mean difference, which estimates the systematic fixed bias between methods, and the upper and lower ninety-five percent limits of agreement placed at the mean difference plus or minus one point nine six standard deviations of the differences. If those limits fall within a pre-specified clinical or engineering tolerance band, the two methods may be used interchangeably; if they exceed the tolerance, the methods do not agree closely enough even when their correlation is near one.

Originally introduced by Altman and Bland and popularized in The Lancet, the framework extends naturally to confidence intervals around both the bias and the limits of agreement, logarithmic transformations when discrepancy grows proportionally with magnitude, regression-based limits for proportional bias, and repeated measurements per subject.

## Definition — Mean-difference plot and limits of agreement

Suppose two quantitative methods $A$ and $B$ measure the same underlying continuous quantity on $n$ independent subjects, yielding paired observations $(A_1, B_1), \dots, (A_n, B_n)$ from [paired samples](paired-samples.qmd). For each subject $i = 1, \dots, n$, define the **pairwise difference** and the **pairwise average** {{cite:altman_bland1983}} {{cite:bland_altman1986}}:

$$d_i = A_i - B_i, \qquad m_i = \frac{A_i + B_i}{2}.$$

The **Bland–Altman plot** (also called a **Tukey mean-difference plot**) is a [scatterplot](scatterplot.qmd) of $d_i$ on the vertical axis against $m_i$ on the horizontal axis.

Let the sample mean and sample standard deviation of the differences be

$$\bar{d} = \frac{1}{n} \sum_{i=1}^n d_i, \qquad s_d = \sqrt{\frac{1}{n - 1} \sum_{i=1}^n (d_i - \bar{d})^2}.$$

- **Estimated fixed bias:** $\bar{d}$ estimates the systematic offset $\mu_d = \E[A - B]$ between methods.
- **95% limits of agreement (LoA):** Assuming the differences $d_i$ are approximately [normally distributed](normal-distribution.qmd) with constant variance across the measurement range, 95% of future pairwise differences are expected to lie within {{cite:bland_altman1986}} {{cite:bland_altman1999}}

$$\text{LoA}_{\text{lower}} = \bar{d} - 1.96\, s_d, \qquad \text{LoA}_{\text{upper}} = \bar{d} + 1.96\, s_d.$$

(Some authors replace $1.96$ with $z_{1 - \alpha/2}$ for general $(1 - \alpha)$ limits, or use a two-sided tolerance factor when sample size $n$ is small.)

### Precision of the bias and limits of agreement

Because $\bar{d}$ and $\bar{d} \pm 1.96\, s_d$ are sample estimates, Bland and Altman recommend reporting [confidence intervals](confidence-interval.qmd) around all three horizontal lines {{cite:bland_altman1986}} {{cite:bland_altman1999}}:

$$\operatorname{SE}(\bar{d}) = \frac{s_d}{\sqrt{n}}, \qquad \operatorname{SE}(\bar{d} \pm 1.96\, s_d) \approx \sqrt{\frac{3 s_d^2}{n}} = s_d \sqrt{\frac{3}{n}},$$

where the approximate standard error for each limit combines $\operatorname{Var}(\bar{d}) = \sigma_d^2 / n$ with $\operatorname{Var}(1.96\, s_d) \approx 1.96^2 \sigma_d^2 / (2n) \approx 1.92\,\sigma_d^2 / n$, giving $\operatorname{Var}(\bar{d} \pm 1.96\, s_d) \approx (1 + 1.96^2 / 2)\,\sigma_d^2 / n \approx 2.92\,\sigma_d^2 / n \approx 3\sigma_d^2 / n$. Approximate 95% confidence intervals use the critical value $t_{n-1,\,0.975}$:

$$\bar{d} \pm t_{n-1,\,0.975} \frac{s_d}{\sqrt{n}}, \qquad (\bar{d} \pm 1.96\, s_d) \pm t_{n-1,\,0.975}\, s_d \sqrt{\frac{3}{n}}.$$

## Properties — Why correlation fails and why the average is on the horizontal axis

### Correlation measures linear association, not agreement

The Pearson [correlation](correlation.qmd) coefficient $r(A, B)$ is invariant under any positive affine transformation $B' = a + bB$ ($b > 0$). Consequently, two methods can exhibit $r = 1$ while disagreeing arbitrarily badly in scale or offset—for instance, if Method B consistently reads twice Method A plus a constant shift {{cite:altman_bland1983}} {{cite:bland_altman1986}}. Furthermore, $r$ increases artificially as the between-subject range widens, even when [measurement error](measurement-error.qmd) is unchanged. By working directly with $d_i = A_i - B_i$ in the original physical units, Bland–Altman analysis separates fixed bias ($\bar{d}$) from random disagreement ($s_d$) and compares the resulting interval directly against a domain-defined maximum acceptable difference {{cite:giavarina2015}}.

### Avoiding mathematical coupling on the horizontal axis

A tempting mistake is to plot $d_i = A_i - B_i$ against one of the methods—say $A_i$—instead of the average $m_i = (A_i + B_i)/2$. Even when $A$ and $B$ have equal variance $\sigma^2$ and are completely independent, sharing $A$ in both coordinates forces a positive covariance:

$$\operatorname{Cov}(A - B, A) = \operatorname{Var}(A) - \operatorname{Cov}(B, A) = \sigma^2 \implies \operatorname{Corr}(A - B, A) = \frac{1}{\sqrt{2}} \approx 0.7071.$$

Plotting $d_i$ against $m_i = (A_i + B_i)/2$ eliminates this artifact whenever the two methods have equal variance, because

$$\operatorname{Cov}\!\left(A - B,\; \frac{A + B}{2}\right) = \frac{1}{2}\bigl(\operatorname{Var}(A) - \operatorname{Var}(B)\bigr) = 0 \quad \text{whenever } \operatorname{Var}(A) = \operatorname{Var}(B).$$

(When one method is a noiseless gold standard whose measurement error is negligible relative to the other, plotting $d_i$ against the gold standard is appropriate; otherwise the average $m_i$ is the best available proxy for the unknown true value {{cite:bland_altman1999}}.)

### Proportional bias and logarithmic transformation

If the scatter of $d_i$ widens with $m_i$ (a funnel shape) or drifts linearly with $m_i$, constant additive limits of agreement are misleading. When measurement error is multiplicative—so that standard deviation is proportional to magnitude—taking natural logarithms $u_i = \ln(A_i) - \ln(B_i) = \ln(A_i / B_i)$ often stabilizes the variance {{cite:bland_altman1986}} {{cite:bland_altman1999}}. Back-transforming the log-scale limits $\bar{u} \pm 1.96\, s_u$ via $\exp(\cdot)$ yields **95% ratio limits of agreement** for $A / B$:

$$\exp(\bar{u} - 1.96\, s_u) \quad \text{to} \quad \exp(\bar{u} + 1.96\, s_u).$$

When differences exhibit a linear trend in $m_i$ without multiplicative scaling, Bland and Altman {{cite:bland_altman1999}} regress $d_i$ on $m_i$ (and, if needed, regress the absolute residuals on $m_i$) to construct magnitude-dependent limits of agreement.

## Worked example

A clinic evaluates a new automated oscillometric cuff (Method $A$) against a reference auscultatory cuff (Method $B$) by measuring systolic blood pressure (mmHg) on $n = 10$ independent patients. Clinical protocol sets the maximum acceptable difference for interchangeability at $\pm 5\text{ mmHg}$.

| Subject $i$ | Method $A$ (mmHg) | Method $B$ (mmHg) | Average $m_i$ | Difference $d_i = A_i - B_i$ |
|---:|---:|---:|---:|---:|
| 1 | 114 | 112 | 113.0 | $+2$ |
| 2 | 122 | 118 | 120.0 | $+4$ |
| 3 | 122 | 122 | 122.0 | $0$ |
| 4 | 131 | 126 | 128.5 | $+5$ |
| 5 | 129 | 130 | 129.5 | $-1$ |
| 6 | 137 | 134 | 135.5 | $+3$ |
| 7 | 138 | 138 | 138.0 | $0$ |
| 8 | 146 | 142 | 144.0 | $+4$ |
| 9 | 147 | 146 | 146.5 | $+1$ |
| 10 | 152 | 150 | 151.0 | $+2$ |

### Step 1: Compute bias and standard deviation of differences

The sum of the $n = 10$ differences is $\sum_{i=1}^{10} d_i = 20$, giving fixed bias

$$\bar{d} = \frac{20}{10} = 2.0\text{ mmHg}.$$

The deviations $d_i - \bar{d}$ are $0, 2, -2, 3, -3, 1, -2, 2, -1, 0$, whose squares sum to $\sum_{i=1}^{10} (d_i - 2)^2 = 36$. Thus

$$s_d^2 = \frac{36}{10 - 1} = 4, \qquad s_d = 2.0\text{ mmHg}.$$

### Step 2: Compute the 95% limits of agreement

$$\text{LoA}_{\text{lower}} = 2.0 - 1.96(2.0) = -1.92\text{ mmHg}, \qquad \text{LoA}_{\text{upper}} = 2.0 + 1.96(2.0) = +5.92\text{ mmHg}.$$

### Step 3: Compute 95% confidence intervals and decide on clinical agreement

With $df = n - 1 = 9$, the two-sided $t$-quantile is $t_{9,\,0.975} \approx 2.2622$. The standard errors are

$$\operatorname{SE}(\bar{d}) = \frac{2.0}{\sqrt{10}} \approx 0.6325\text{ mmHg}, \qquad \operatorname{SE}(\text{LoA}) = 2.0\sqrt{\frac{3}{10}} \approx 1.0954\text{ mmHg}.$$

Multiplying by $t_{9,\,0.975} \approx 2.2622$ yields:

- **95% CI for bias $\bar{d}$:** $2.0 \pm 1.43 = [0.57,\; 3.43]\text{ mmHg}$ (excludes $0$, confirming a systematic positive bias of roughly $+2\text{ mmHg}$).
- **95% CI for Lower LoA:** $-1.92 \pm 2.48 = [-4.40,\; 0.56]\text{ mmHg}$.
- **95% CI for Upper LoA:** $5.92 \pm 2.48 = [3.44,\; 8.40]\text{ mmHg}$.

Because the upper limit of agreement ($+5.92\text{ mmHg}$, with its 95% confidence interval extending to $+8.40\text{ mmHg}$) exceeds the pre-specified clinical tolerance of $\pm 5\text{ mmHg}$, the new cuff cannot replace the reference cuff interchangeably without recalibration—even though the Pearson correlation between $A$ and $B$ exceeds $0.98$.

## Assumptions and limits

1. **Normality of differences.** The factor $1.96$ relies on $d_i$ following an approximately [normal distribution](normal-distribution.qmd). Always inspect a histogram or normal quantile plot of $d_i$; if differences are skewed or heavy-tailed, apply a transformation or report nonparametric empirical quantiles (such as the 2.5th and 97.5th percentiles) {{cite:bland_altman1999}}.
2. **Constant bias and variance across the range.** Standard horizontal limits assume neither the mean nor the spread of $d_i$ depends on $m_i$. A visible slope or funnel on the Bland–Altman plot indicates proportional bias or heteroscedasticity and calls for log transformation or regression-based limits {{cite:bland_altman1999}} {{cite:giavarina2015}}.
3. **Independence of pairs (repeated measurements).** If each subject is measured multiple times by each method, treating all pairs as independent underestimates $s_d$ and produces artificially narrow limits of agreement. Use Bland and Altman's variance-components correction for repeated measurements {{cite:bland_altman1999}}.
4. **Statistical limits are not clinical thresholds.** Bland–Altman analysis quantifies how far apart two methods can be; it never decides whether that disagreement is acceptable. Acceptable limits must be established *a priori* from clinical, biological, or engineering criteria {{cite:giavarina2015}}.
5. **Small-sample uncertainty.** With small $n$, the confidence intervals around $\bar{d} \pm 1.96\,s_d$ are wide (scaling as $\sqrt{3/n}$), so sample-size planning should target the desired precision of the limits of agreement rather than power for a paired $t$-test of zero bias.

## Connections

- **[Correlation](correlation.qmd) and [scatterplot](scatterplot.qmd):** Bland–Altman analysis replaces raw $A$-versus-$B$ scatterplots and Pearson's $r$ with a $45^\circ$-rotated mean-difference plot that isolates fixed and proportional disagreement {{cite:altman_bland1983}} {{cite:bland_altman1986}}.
- **[Intraclass correlation](intraclass-correlation.qmd) and Lin's concordance correlation coefficient:** Lin's concordance correlation coefficient {{cite:lin1989}} and agreement-type intraclass correlations compress precision and accuracy into a single dimensionless index in $[-1, 1]$, complementing the physical-unit limits of agreement produced by Bland–Altman analysis.
- **[Paired samples](paired-samples.qmd), [normal distribution](normal-distribution.qmd), and [confidence interval](confidence-interval.qmd):** The bias estimate $\bar{d}$ and its confidence interval match the paired $t$-interval, while the limits of agreement form a 95% reference interval for individual paired differences.
- **[Measurement error](measurement-error.qmd):** Within-method repeatability (from replicate measurements on the same subjects) sets an upper bound on how closely two methods can ever agree {{cite:bland_altman1999}}.

## Check yourself

### Exercise 1: Why perfect correlation does not imply agreement

Suppose Method $B$ always records $B_i = 2A_i + 10$ on five subjects with $A = (10, 20, 30, 40, 50)$. Compute the Pearson correlation $r(A, B)$, the pairwise differences $d_i = B_i - A_i$, the mean bias $\bar{d}$, and the slope of $d_i$ against the pairwise average $m_i = (A_i + B_i)/2$.

::: {.callout-tip collapse="true"}
### Answer

The Method $B$ readings are $B = (30, 50, 70, 90, 110)$. Because $B_i$ is an exact positive linear function of $A_i$, the Pearson correlation is $r(A, B) = 1$.

The pairwise differences are $d_i = B_i - A_i = A_i + 10 = (20, 30, 40, 50, 60)$, with mean bias $\bar{d} = 40$. The pairwise averages are $m_i = (A_i + B_i)/2 = 1.5 A_i + 5 = (20, 35, 50, 65, 80)$. Expressing $d_i$ in terms of $m_i$ gives

$$d_i = \frac{2}{3} m_i + \frac{20}{3}.$$

Thus $d_i$ increases linearly with $m_i$ at slope $2/3$: the Bland–Altman plot immediately exposes both a large systematic offset and severe proportional bias that $r = 1$ completely conceals.
:::

### Exercise 2: Multiplicative (log-transformed) limits of agreement

In a biomarker assay comparison with funnel-shaped differences, an analyst computes $u_i = \ln(A_i) - \ln(B_i) = \ln(A_i / B_i)$ for $n = 25$ subjects and obtains $\bar{u} = 0$ and $s_u = 0.05$. Compute the 95% limits of agreement on the log scale and back-transform them to obtain the 95% ratio limits of agreement for $A / B$.

::: {.callout-tip collapse="true"}
### Answer

On the natural log scale, the 95% limits of agreement are

$$\bar{u} \pm 1.96\, s_u = 0 \pm 1.96(0.05) = \pm 0.098.$$

Back-transforming via $\exp(\cdot)$ gives the 95% ratio limits for $A / B$:

$$\exp(-0.098) \approx 0.9066, \qquad \exp(+0.098) \approx 1.1030.$$

Approximately 95% of Method $A$ readings are therefore expected to lie between $90.7\%$ and $110.3\%$ of Method $B$ readings (roughly $-9.3\%$ to $+10.3\%$).
:::

### Exercise 3: Spurious correlation when plotting $A - B$ against $A$

Let $A$ and $B$ be independent, identically distributed random variables with common finite variance $\sigma^2 > 0$. Compute $\operatorname{Cov}(A - B, A)$ and $\operatorname{Corr}(A - B, A)$, and show that $\operatorname{Cov}\!\bigl(A - B, (A + B)/2\bigr) = 0$.

::: {.callout-tip collapse="true"}
### Answer

By bilinearity of covariance and independence of $A$ and $B$:

$$\operatorname{Cov}(A - B, A) = \operatorname{Var}(A) - \operatorname{Cov}(B, A) = \sigma^2 - 0 = \sigma^2.$$

Since $\operatorname{Var}(A - B) = \operatorname{Var}(A) + \operatorname{Var}(B) = 2\sigma^2$,

$$\operatorname{Corr}(A - B, A) = \frac{\sigma^2}{\sqrt{2\sigma^2 \cdot \sigma^2}} = \frac{1}{\sqrt{2}} \approx 0.7071.$$

Thus plotting $A - B$ against $A$ induces a strong positive correlation of $1/\sqrt{2}$ even for pure independent noise. By contrast, plotting against the pairwise average $(A + B)/2$ gives

$$\operatorname{Cov}\!\left(A - B,\; \frac{A + B}{2}\right) = \frac{1}{2}\bigl(\operatorname{Var}(A) + \operatorname{Cov}(A, B) - \operatorname{Cov}(B, A) - \operatorname{Var}(B)\bigr) = \frac{1}{2}(\sigma^2 - \sigma^2) = 0,$$

removing the mathematical coupling whenever the two methods have equal variance.
:::
