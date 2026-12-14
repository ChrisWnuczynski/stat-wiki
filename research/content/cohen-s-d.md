---
title: "Cohen's d"
subtitle: "Standardized mean difference for quantifying two-group and paired effect sizes, small-sample bias correction via Hedges' g, and noncentral t inference"
date: "2026-12-14"
categories: [Statistical inference]
summary: "Population standardized mean difference and sample estimators (independent pooled Cohen's d_s, one-sample d, paired d_z and d_av, Glass's Delta, and unbiased Hedges' g), noncentral t sampling distribution and confidence intervals, overlap and probability-of-superiority interpretations, worked example, assumptions and limits, connections, and exercises."
---

## Lead context

Cohen's d is a dimensionless effect size that expresses the difference between two means in units of a standard deviation. Unlike a two-sample t-statistic or a p-value—both of which grow arbitrarily large or small as the sample size increases for any non-zero difference—Cohen's d targets a fixed population quantity that separates the magnitude of an effect from the precision with which it is estimated.

Because it removes the original measurement units, Cohen's d allows researchers to compare effects across instruments, plan sample sizes in statistical power analysis, and synthesize studies on different scales in meta-analysis. Depending on the study design and variance structure, several closely related estimators are used in practice: the pooled-variance estimator for independent groups, Hedges' g with a small-sample bias correction, Glass's delta standardized by the control standard deviation, and distinct within-subjects variants for paired designs.

## Definition — Population parameter, sample estimators, and bias correction

### Population standardized mean difference

Consider two populations with means $\mu_1, \mu_2$ and a common standard deviation $\sigma > 0$. The population **standardized mean difference** (population Cohen's $\delta$) is
$$
\delta = \frac{\mu_1 - \mu_2}{\sigma}.
$$
Equivalently, $\delta$ is the shift in location between the two distributions measured in standard-deviation units. For a one-sample comparison against a fixed benchmark $\mu_0$, the parameter is $\delta = (\mu - \mu_0) / \sigma$.

### Independent two-sample estimator ($d_s$)

Given independent samples of sizes $n_1$ and $n_2$ with sample means $\bar{x}_1, \bar{x}_2$ and unbiased sample variances $s_1^2, s_2^2$, the standard independent-groups estimator **Cohen's $d_s$** {{cite:cohen1992}} {{cite:lakens2013}} standardizes the mean difference by the [pooled standard deviation](pooled-variance.qmd) $s_p$:
$$
s_p = \sqrt{\frac{(n_1 - 1)s_1^2 + (n_2 - 1)s_2^2}{n_1 + n_2 - 2}}, \qquad d_s = \frac{\bar{x}_1 - \bar{x}_2}{s_p}.
$$
Because the equal-variance [two-sample $t$-statistic](two-sample-t-pivot.qmd) is
$$
t = \frac{\bar{x}_1 - \bar{x}_2}{s_p \sqrt{\frac{1}{n_1} + \frac{1}{n_2}}},
$$
Cohen's $d_s$ is linked to $t$ by the exact algebraic identity
$$
d_s = t \sqrt{\frac{1}{n_1} + \frac{1}{n_2}} = t \sqrt{\frac{n_1 + n_2}{n_1 n_2}},
$$
which simplifies to $d_s = 2t / \sqrt{N}$ when the groups are balanced ($n_1 = n_2 = N/2$). This identity makes clear why $t$ confounds effect size with sample size while $d_s$ isolates the standardized difference {{cite:lakens2013}}.

### One-sample and paired-design variants

- **One-sample Cohen's $d$:** For a single sample of size $n$ tested against $\mu_0$,
  $$
  d = \frac{\bar{x} - \mu_0}{s} = \frac{t}{\sqrt{n}}.
  $$
- **Paired-samples $d_z$:** For $n$ paired observations $(x_{1i}, x_{2i})$ with differences $D_i = x_{1i} - x_{2i}$, mean difference $\bar{x}_D$, and difference standard deviation $s_D = \sqrt{s_1^2 + s_2^2 - 2 r s_1 s_2}$ (where $r$ is the sample correlation between the two measurements),
  $$
  d_z = \frac{\bar{x}_D}{s_D} = \frac{t}{\sqrt{n}}.
  $$
  Because $d_z$ divides by $s_D$ rather than the marginal spread, it governs the statistical power of the paired $t$-test, but its magnitude increases with the within-subject correlation $r$ even when $\mu_1 - \mu_2$ and $\sigma$ remain fixed {{cite:lakens2013}}.
- **Average-standard-deviation $d_{\text{av}}$ and repeated-measures $d_{\text{rm}}$:** To place a paired-design effect on the same marginal scale as an independent-groups $d_s$, Lakens {{cite:lakens2013}} highlights
  $$
  d_{\text{av}} = \frac{\bar{x}_1 - \bar{x}_2}{(s_1 + s_2) / 2}, \qquad d_{\text{rm}} = d_z \sqrt{2(1 - r)}.
  $$
  When $s_1 = s_2 = s$, $s_D = s\sqrt{2(1 - r)}$, so $d_{\text{av}}$ and $d_{\text{rm}}$ coincide identically with $(\bar{x}_1 - \bar{x}_2) / s$.

### Glass's $\Delta$ under unequal variances

When an intervention alters not only the mean but also the dispersion of the treated group, pooling $s_1^2$ and $s_2^2$ distorts the reference scale. Glass {{cite:glass1976}} proposed standardizing solely by the control-group standard deviation $s_2$:
$$
\Delta = \frac{\bar{x}_1 - \bar{x}_2}{s_2}.
$$
Glass's $\Delta$ preserves an invariant baseline ruler across multiple treatment arms compared against the same control group, at the cost of higher sampling variance because $s_2$ uses only $n_2 - 1$ degrees of freedom instead of $n_1 + n_2 - 2$ {{cite:hedges1981}}.

### Small-sample bias and Hedges' $g$

Under independent normal samples $X_{1i} \sim \mathcal{N}(\mu_1, \sigma^2)$ and $X_{2j} \sim \mathcal{N}(\mu_2, \sigma^2)$, the numerator $\bar{X}_1 - \bar{X}_2$ and denominator $S_p$ are independent, with $\nu S_p^2 / \sigma^2 \sim \chi^2_\nu$ for $\nu = n_1 + n_2 - 2$. By Jensen's inequality applied to the strictly convex function $u \mapsto u^{-1/2}$ on $(0, \infty)$,
$$
\E\!\left[\frac{\sigma}{S_p}\right] > \left(\E\!\left[\frac{S_p^2}{\sigma^2}\right]\right)^{-1/2} = 1,
$$
so $d_s$ systematically overestimates $|\delta|$ in finite samples. Hedges {{cite:hedges1981}} derived the exact expectation:
$$
\E[d_s] = \frac{\delta}{J(\nu)}, \qquad J(\nu) = \frac{\Gamma(\nu / 2)}{\sqrt{\nu / 2}\,\Gamma((\nu - 1) / 2)}, \qquad \nu \ge 2.
$$
Multiplying $d_s$ by $J(\nu)$ yields **Hedges' $g$**,
$$
g = J(\nu)\, d_s,
$$
which is the uniformly minimum-variance unbiased estimator (UMVUE) of $\delta$ under normality and equal variances {{cite:hedges1981}}. A widely used rational approximation accurate to within $0.0005$ for $\nu \ge 5$ is
$$
J(\nu) \approx 1 - \frac{3}{4\nu - 1}.
$$
For $\nu = 10$, $J(10) \approx 0.923$ (meaning $d_s$ is biased upward by about $8.4\%$); by $\nu = 40$, $J(40) \approx 0.981$ (less than $2\%$ bias); and as $\nu \to \infty$, $J(\nu) \to 1$.

## Properties — Sampling distribution, confidence intervals, and overlap interpretations

### Exact noncentral $t$ distribution and confidence intervals

Let $\tilde{n} = \frac{n_1 n_2}{n_1 + n_2}$ denote the effective per-group harmonic sample size (equal to $n/2$ when $n_1 = n_2 = n$). Under equal-variance normality,
$$
T = \sqrt{\tilde{n}}\, d_s = \frac{(\bar{X}_1 - \bar{X}_2) / (\sigma / \sqrt{\tilde{n}})}{S_p / \sigma} \sim t_\nu(\lambda),
$$
a **noncentral $t$-distribution** with $\nu = n_1 + n_2 - 2$ degrees of freedom and noncentrality parameter $\lambda = \sqrt{\tilde{n}}\,\delta$ {{cite:hedges1981}}.

This exact distribution enables two forms of interval estimation:

1. **Exact noncentral $t$ confidence interval:** Find the lower and upper noncentrality parameters $\lambda_L$ and $\lambda_U$ satisfying
   $$
   \mathbb{P}\!\left(t_\nu(\lambda_L) \ge T_{\text{obs}}\right) = \frac{\alpha}{2}, \qquad \mathbb{P}\!\left(t_\nu(\lambda_U) \le T_{\text{obs}}\right) = \frac{\alpha}{2},
   $$
   and divide by $\sqrt{\tilde{n}}$ to obtain $[\lambda_L / \sqrt{\tilde{n}},\; \lambda_U / \sqrt{\tilde{n}}]$. Because the noncentral $t$ distribution is skewed when $\delta \ne 0$, this interval is asymmetric around $d_s$ and maintains exact nominal coverage $1 - \alpha$ at any sample size.
2. **Large-sample normal approximation:** Hedges {{cite:hedges1981}} showed that as $n_1, n_2 \to \infty$, $\sqrt{N}(d_s - \delta)$ is asymptotically normal with estimated variance
   $$
   \widehat{\operatorname{Var}}(d_s) = \frac{n_1 + n_2}{n_1 n_2} + \frac{d_s^2}{2(n_1 + n_2)}, \qquad \widehat{\operatorname{Var}}(g) = J(\nu)^2 \widehat{\operatorname{Var}}(d_s).
   $$
   The first term reflects uncertainty in the sample means, while the second reflects uncertainty in estimating the denominator $s_p$ (and grows with $d_s^2$). An approximate $(1 - \alpha)$ confidence interval is $d_s \pm z_{1-\alpha/2} \sqrt{\widehat{\operatorname{Var}}(d_s)}$.

### Distributional overlap and probabilistic interpretations

When both groups are normal with equal variance, $X_1 \sim \mathcal{N}(\mu_1, \sigma^2)$ and $X_2 \sim \mathcal{N}(\mu_2, \sigma^2)$ with $\delta = (\mu_1 - \mu_2) / \sigma \ge 0$, Cohen's $\delta$ translates directly into intuitive probability metrics expressed through the standard [normal distribution](normal-distribution.qmd) CDF $\Phi$:

| Metric | Formula | Interpretation | $\delta = 0.2$ | $\delta = 0.5$ | $\delta = 0.8$ |
|---|---|---|---|---|---|
| Cohen's $U_3$ | $\Phi(\delta)$ | Proportion of group 2 below the mean of group 1 | $57.9\%$ | $69.1\%$ | $78.8\%$ |
| Overlap coefficient (OVL) | $2\Phi(-\delta / 2)$ | Shared area under both probability density curves | $92.0\%$ | $80.3\%$ | $68.9\%$ |
| Probability of superiority (CLES) | $\Phi(\delta / \sqrt{2})$ | $\mathbb{P}(X_1 > X_2)$ for a random pair $(X_1, X_2)$ | $55.6\%$ | $63.8\%$ | $71.4\%$ |

The probability of superiority follows immediately from $X_1 - X_2 \sim \mathcal{N}(\mu_1 - \mu_2,\; 2\sigma^2)$, giving
$$
\mathbb{P}(X_1 > X_2) = \mathbb{P}\!\left(\frac{(X_1 - X_2) - (\mu_1 - \mu_2)}{\sqrt{2}\,\sigma} > -\frac{\delta}{\sqrt{2}}\right) = \Phi\!\left(\frac{\delta}{\sqrt{2}}\right).
$$

### Conversion to point-biserial correlation

Treating group membership as a binary indicator links $d_s$ directly to the [sample correlation coefficient](sample-correlation-coefficient.qmd) $r_{\text{pb}}$ between group indicator and outcome {{cite:lakens2013}}:
$$
r_{\text{pb}} = \frac{d_s}{\sqrt{d_s^2 + \frac{N^2 - 2N}{n_1 n_2}}}, \qquad N = n_1 + n_2.
$$
For large balanced groups ($n_1 = n_2 = N/2$), $(N^2 - 2N)/(n_1 n_2) \to 4$, yielding the familiar approximation $r_{\text{pb}} \approx d_s / \sqrt{d_s^2 + 4}$ (and its inverse $d_s \approx 2 r_{\text{pb}} / \sqrt{1 - r_{\text{pb}}^2}$).

### Conventional benchmarks and power planning

Cohen {{cite:cohen1992}} offered operational conventions of $d = 0.20$ ("small"), $d = 0.50$ ("medium"), and $d = 0.80$ ("large") for behavioral sciences. For a two-sided independent $t$-test at $\alpha = 0.05$ with $80\%$ power and equal group sizes, these correspond roughly to $n \approx 393$, $n \approx 64$, and $n \approx 26$ per group, respectively {{cite:cohen1992}}. Cohen explicitly emphasized that these labels are fallbacks when domain-specific knowledge is unavailable: an effect of $d = 0.15$ can be transformative in public health or low-cost education interventions, while $d = 0.80$ may be unacceptably small in a diagnostic calibration assay.

## Worked example

A randomized educational trial compares a structured reading intervention ($n_1 = 22$) against standard instruction ($n_2 = 20$) on a comprehension test, yielding:

- **Treatment:** $n_1 = 22$, $\bar{x}_1 = 78.0$, $s_1 = 9.0$ ($s_1^2 = 81$)
- **Control:** $n_2 = 20$, $\bar{x}_2 = 70.0$, $s_2 = 11.0$ ($s_2^2 = 121$)

1. **Pooled standard deviation and Cohen's $d_s$:** With $\nu = 22 + 20 - 2 = 40$ degrees of freedom,
   $$
   s_p = \sqrt{\frac{21(81) + 19(121)}{40}} = \sqrt{\frac{1701 + 2299}{40}} = \sqrt{\frac{4000}{40}} = 10.0,
   $$
   so the independent-groups standardized mean difference is exactly
   $$
   d_s = \frac{78.0 - 70.0}{10.0} = 0.80.
   $$
   Equivalently, the two-sample $t$-statistic is $t = 8.0 / (10.0 \sqrt{1/22 + 1/20}) \approx 2.5894$, and $t \sqrt{1/22 + 1/20} = 0.80$.

2. **Small-sample bias correction (Hedges' $g$):** At $\nu = 40$, the exact correction factor is $J(40) = \Gamma(20) / (\sqrt{20}\,\Gamma(19.5)) \approx 0.98111$ (the rational approximation gives $1 - 3 / 159 = 52 / 53 \approx 0.98113$). Hence
   $$
   g = J(40) \times 0.80 \approx 0.785.
   $$

3. **Glass's $\Delta$:** Standardizing solely by the control standard deviation $s_2 = 11.0$ gives
   $$
   \Delta = \frac{78.0 - 70.0}{11.0} = \frac{8}{11} \approx 0.727.
   $$

4. **Large-sample standard error and 95% confidence interval:** Using Hedges' asymptotic variance formula,
   $$
   \widehat{\operatorname{Var}}(d_s) = \frac{22 + 20}{22 \times 20} + \frac{0.80^2}{2(42)} = \frac{21}{220} + \frac{4}{525} \approx 0.09545 + 0.00762 = 0.10307,
   $$
   giving $\widehat{\operatorname{SE}}(d_s) \approx 0.3211$ and an approximate 95% confidence interval of
   $$
   0.80 \pm 1.96 \times 0.3211 = [0.171,\; 1.429].
   $$
   Despite the statistically significant $t$-statistic ($p \approx 0.013$), the wide interval reminds us that the population effect size could plausibly range from small ($0.17$) to very large ($1.43$).

5. **Distributional interpretation:** Under approximate normality with equal variances, $d_s = 0.80$ corresponds to Cohen's $U_3 = \Phi(0.80) \approx 78.8\%$, an overlap of $2\Phi(-0.40) \approx 68.9\%$, and a probability of superiority of $\Phi(0.80 / \sqrt{2}) \approx 71.4\%$ that a randomly chosen treated student outscores a randomly chosen control student.

## Assumptions and limits

1. **Sensitivity to outliers and non-normality:** Both the sample mean and the sample standard deviation have zero breakdown point. A single extreme observation can inflate $s_p$ dramatically and mask a genuine shift in location, or shift $\bar{x}_1 - \bar{x}_2$ spuriously. Under heavy tails or pronounced skewness, distributional translations such as $\Phi(\delta / \sqrt{2})$ also break down, and robust or nonparametric effect sizes (such as the Mann–Whitney probability of superiority) are more reliable.
2. **Heteroscedasticity and choice of denominator:** Pooling $s_1^2$ and $s_2^2$ assumes $\sigma_1 = \sigma_2$. When variances differ substantially, $d_s$ depends on the sample-size ratio $n_1 / n_2$ because the larger group dominates $s_p$; in such cases, Glass's $\Delta$ (if one group is a natural baseline) or an unweighted average variance $\sqrt{(s_1^2 + s_2^2)/2}$ is more interpretable {{cite:glass1976}} {{cite:lakens2013}}.
3. **Range restriction and measurement error:** Because $d_s$ divides by the observed standard deviation, restricting the sample to a narrow subpopulation shrinks $s_p$ and artificially inflates $d_s$ even if the raw mean difference is unchanged. Conversely, random measurement error (unreliability) inflates the observed variance $\sigma_{\text{obs}}^2 = \sigma_{\text{true}}^2 + \sigma_e^2$ and attenuates $\delta$ toward zero {{cite:hedges1981}}.
4. **Incomparability of $d_z$ and $d_s$:** Reporting a paired $d_z$ without labeling the subscript can mislead readers and corrupt meta-analyses, because strong positive within-subject correlation $r$ can make $d_z$ several times larger than $d_s$ for the same raw mean shift {{cite:lakens2013}}.
5. **Misuse of small/medium/large labels:** Treating $0.2 / 0.5 / 0.8$ as universal thresholds ignores cost, clinical or practical importance, and measurement reliability {{cite:cohen1992}}. Always report the raw mean difference and a confidence interval alongside $d_s$ or $g$.

## Connections

- **[Pooled variance](pooled-variance.qmd) and [two-sample $t$-pivot](two-sample-t-pivot.qmd):** Cohen's $d_s$ uses the exact same pooled standard deviation $s_p$ as the equal-variance two-sample $t$-test and satisfies $d_s = t \sqrt{1/n_1 + 1/n_2}$.
- **[Paired samples](paired-samples.qmd):** Within-subjects designs require distinguishing between $d_z$ (standardized by $s_D$, relevant for power) and $d_{\text{av}}$ or $d_{\text{rm}}$ (standardized on the marginal scale for comparison with between-subjects studies).
- **[Confidence interval](confidence-interval.qmd) and [standard error](standard-error.qmd):** Point estimates of $d_s$ are highly noisy in small samples; pairing $g$ or $d_s$ with a noncentral-$t$ or asymptotic confidence interval communicates estimation precision directly.
- **[Sample correlation coefficient](sample-correlation-coefficient.qmd):** For two-group comparisons, $d_s$ transforms monotonically into the point-biserial correlation $r_{\text{pb}}$, bridging standardized mean differences and variance-explained metrics.
- **[Holm's step-down procedure](holm-s-step-down-procedure.qmd):** When reporting standardized mean differences across multiple endpoints or pairwise contrasts, pairing effect sizes with strong family-wise error control keeps both statistical error rates and practical magnitudes transparent.

## Check yourself

### Exercise 1: Converting $t$ to $d_s$ and Hedges' $g$ in small samples

A small pilot study compares two independent groups of $n_1 = 8$ and $n_2 = 8$ participants and reports an equal-variance two-sample $t$-statistic of $t = 2.40$.

1. Compute Cohen's $d_s$ directly from $t$, $n_1$, and $n_2$.
2. Compute Hedges' bias-correction factor $J(\nu)$ using the rational approximation $1 - 3 / (4\nu - 1)$ and obtain Hedges' $g$.
3. Explain why $g < d_s$ here and what happens to the ratio $g / d_s$ as the sample size grows.

::: {.callout-tip collapse="true"}
### Answer

1. **Cohen's $d_s$:** Using $d_s = t \sqrt{1/n_1 + 1/n_2}$ with $n_1 = n_2 = 8$,
   $$
   d_s = 2.40 \sqrt{\frac{1}{8} + \frac{1}{8}} = 2.40 \sqrt{\frac{1}{4}} = 2.40 \times 0.5 = 1.20.
   $$
2. **Hedges' $g$:** The degrees of freedom are $\nu = 8 + 8 - 2 = 14$, so
   $$
   J(14) \approx 1 - \frac{3}{4(14) - 1} = 1 - \frac{3}{55} = \frac{52}{55} \approx 0.9455
   $$
   (the exact Gamma-function value is $J(14) \approx 0.9453$). Multiplying gives
   $$
   g \approx \frac{52}{55} \times 1.20 \approx 1.135 \quad (\text{exact: } 1.134).
   $$
3. **Reason for downward adjustment:** Because $1 / S_p$ is a convex function of $S_p^2$, $\E[\sigma / S_p] > 1$, so $d_s$ is biased upward in magnitude by about $5.8\%$ at $\nu = 14$. As $\nu \to \infty$, $S_p \to \sigma$ in probability, $J(\nu) \to 1$, and $g / d_s \to 1$.
:::

### Exercise 2: Paired $d_z$ versus marginal $d_{\text{av}}$

A pre–post intervention study of $n = 25$ participants yields $\bar{x}_{\text{pre}} = 50.0$, $\bar{x}_{\text{post}} = 56.0$, $s_{\text{pre}} = 10.0$, $s_{\text{post}} = 10.0$, and pre–post correlation $r = 0.82$.

1. Compute the standard deviation of the paired differences $s_D$ and the paired-samples effect size $d_z$.
2. Compute $d_{\text{av}}$ and verify that $d_{\text{av}} = d_z \sqrt{2(1 - r)}$.
3. State which metric should be entered into a paired-$t$ power calculation and which is better suited for comparing against an independent-groups study.

::: {.callout-tip collapse="true"}
### Answer

1. **Difference standard deviation and $d_z$:**
   $$
   s_D = \sqrt{s_{\text{pre}}^2 + s_{\text{post}}^2 - 2 r s_{\text{pre}} s_{\text{post}}} = \sqrt{100 + 100 - 2(0.82)(100)} = \sqrt{36} = 6.0.
   $$
   With $\bar{x}_D = 56.0 - 50.0 = 6.0$,
   $$
   d_z = \frac{\bar{x}_D}{s_D} = \frac{6.0}{6.0} = 1.00.
   $$
2. **Marginal scale ($d_{\text{av}}$):**
   $$
   d_{\text{av}} = \frac{56.0 - 50.0}{(10.0 + 10.0) / 2} = \frac{6.0}{10.0} = 0.60.
   $$
   Checking the conversion identity: $d_z \sqrt{2(1 - r)} = 1.00 \times \sqrt{2(0.18)} = \sqrt{0.36} = 0.60 = d_{\text{av}}$.
3. **Usage:** Use $d_z = 1.00$ for paired-$t$ power and sample-size calculations (since $t = d_z \sqrt{n} = 5.00$), and use $d_{\text{av}} = 0.60$ when comparing the magnitude of the mean shift against an independent-groups study whose denominator is the between-subject standard deviation.
:::

### Exercise 3: Glass's $\Delta$ under heteroscedasticity

A clinical trial compares a new drug ($n_1 = 20$, $\bar{x}_1 = 26.0$, $s_1 = 12.0$) against a placebo control ($n_2 = 20$, $\bar{x}_2 = 20.0$, $s_2 = 5.0$).

1. Compute Glass's $\Delta$ using the control standard deviation.
2. Compute the pooled standard deviation $s_p$ and pooled Cohen's $d_s$.
3. Explain why the two estimates diverge so sharply and why reporting both group standard deviations is essential.

::: {.callout-tip collapse="true"}
### Answer

1. **Glass's $\Delta$:**
   $$
   \Delta = \frac{26.0 - 20.0}{5.0} = 1.20.
   $$
2. **Pooled $s_p$ and Cohen's $d_s$:** Because $n_1 = n_2 = 20$,
   $$
   s_p = \sqrt{\frac{12.0^2 + 5.0^2}{2}} = \sqrt{\frac{144 + 25}{2}} = \sqrt{84.5} \approx 9.1924,
   $$
   so
   $$
   d_s = \frac{26.0 - 20.0}{9.1924} \approx 0.653.
   $$
3. **Why they diverge:** The drug more than doubled the outcome standard deviation ($12.0$ vs. $5.0$), inflating $s_p$ and cutting the standardized effect size nearly in half compared with $\Delta$. Glass's $\Delta = 1.20$ expresses the mean shift in units of the natural baseline (control) variation, whereas $d_s = 0.653$ blends two distinct scales. Reporting both $s_1$ and $s_2$ alerts readers that the treatment changed dispersion as well as location.
:::
