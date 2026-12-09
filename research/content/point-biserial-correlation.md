---
title: "Point-biserial correlation"
subtitle: "Pearson correlation between a dichotomous variable and a continuous variable"
date: "2026-12-09"
categories: [Data analysis]
summary: "Exact algebra, sampling distribution, equivalence to the two-sample t-test and Cohen's d, base-rate attenuation, and contrast with biserial correlation for the point-biserial correlation coefficient."
---

## Lead context

The **point-biserial correlation** measures the strength and direction of the linear association between a naturally binary variable (such as treatment versus control, pass versus fail, or presence versus absence of a feature) and a continuous measurement (such as a test score, blood pressure, or response time). Numerically, it is not a separate correlation formula at all: it is the exact ordinary Pearson sample correlation computed after coding the two categories as zero and one.

Because one variable takes only two values, the usual correlation algebra collapses into a transparent expression involving the difference between the two group means, the overall standard deviation of the continuous variable, and the proportions of observations in each group. This simplification links three standard statistical summaries into one exact system: the point-biserial correlation, the pooled two-sample t-statistic, and the standardized mean difference known as Cohen's d are monotone one-to-one functions of each other for any fixed group sizes.

At the same time, the binary coding introduces a critical interpretive subtlety that does not arise with two continuous variables. Even when the standardized separation between the two groups stays fixed, making the group split more imbalanced shrinks the point-biserial correlation toward zero because the binary indicator has smaller variance. Distinguishing this genuine binary-variable measure from the biserial correlation—which assumes the binary variable was created by cutting an unobserved normal variable at a threshold—prevents misinterpreting attenuated correlations or overstating latent associations.

## Formal definition and algebraic equivalence

Let $(X_1, Y_1), \dots, (X_n, Y_n)$ be paired observations in which $X_i \in \{0, 1\}$ is a genuinely dichotomous indicator and $Y_i \in \mathbb{R}$ is a quantitative response. Suppose $n_1 = \sum_{i=1}^n X_i$ observations belong to group $1$ and $n_0 = n - n_1$ observations belong to group $0$, with $n_1 \ge 1$ and $n_0 \ge 1$. Write the group sample proportions as

$$p = \frac{n_1}{n}, \qquad q = 1 - p = \frac{n_0}{n},$$

and denote the group means and overall mean of $Y$ by

$$\bar{Y}_1 = \frac{1}{n_1} \sum_{i : X_i = 1} Y_i, \qquad \bar{Y}_0 = \frac{1}{n_0} \sum_{i : X_i = 0} Y_i, \qquad \bar{Y} = p\bar{Y}_1 + q\bar{Y}_0.$$

The **sample point-biserial correlation coefficient** $r_{\text{pb}}$ is defined as the [sample correlation coefficient](sample-correlation-coefficient.qmd) between $X$ and $Y$:

$$r_{\text{pb}} = \frac{\sum_{i=1}^n (X_i - \bar{X})(Y_i - \bar{Y})}{\sqrt{\sum_{i=1}^n (X_i - \bar{X})^2} \sqrt{\sum_{i=1}^n (Y_i - \bar{Y})^2}}.$$

### Derivation of the closed-form group-mean formula

Because $X_i \in \{0, 1\}$ and $\bar{X} = p$, the centered indicator takes value $1 - p = q$ for the $n_1$ observations in group $1$ and value $-p$ for the $n_0$ observations in group $0$. Evaluating the numerator and the $X$-sum of squares directly gives

$$\sum_{i=1}^n (X_i - \bar{X})(Y_i - \bar{Y}) = \sum_{i : X_i = 1} q(Y_i - \bar{Y}) - \sum_{i : X_i = 0} p(Y_i - \bar{Y}) = n_1 q(\bar{Y}_1 - \bar{Y}) - n_0 p(\bar{Y}_0 - \bar{Y}).$$

Substituting $\bar{Y}_1 - \bar{Y} = q(\bar{Y}_1 - \bar{Y}_0)$ and $\bar{Y}_0 - \bar{Y} = -p(\bar{Y}_1 - \bar{Y}_0)$, together with $n_1 = np$ and $n_0 = nq$, simplifies the cross-product to

$$S_{XY} = \sum_{i=1}^n (X_i - \bar{X})(Y_i - \bar{Y}) = n p q (q + p)(\bar{Y}_1 - \bar{Y}_0) = n p q (\bar{Y}_1 - \bar{Y}_0) = \frac{n_1 n_0}{n}(\bar{Y}_1 - \bar{Y}_0).$$

Similarly, the sum of squares of $X$ is

$$\mathrm{SS}_X = \sum_{i=1}^n (X_i - \bar{X})^2 = n_1 q^2 + n_0 p^2 = n p q (q + p) = n p q = \frac{n_1 n_0}{n}.$$

Dividing $S_{XY}$ by $\sqrt{\mathrm{SS}_X \, \mathrm{SS}_Y}$ yields the canonical point-biserial formula {{cite:lev1949}} {{cite:kornbrot2005}}:

$$r_{\text{pb}} = \frac{\bar{Y}_1 - \bar{Y}_0}{s_Y} \sqrt{p q} = \frac{\bar{Y}_1 - \bar{Y}_0}{s_Y} \sqrt{\frac{n_1 n_0}{n^2}},$$

where $s_Y = \sqrt{\frac{1}{n}\sum_{i=1}^n (Y_i - \bar{Y})^2}$ is the **population-denominator** (maximum likelihood) standard deviation of $Y$. If one instead uses the Bessel-corrected sample standard deviation $s_{Y, n-1} = \sqrt{\frac{1}{n-1}\sum_{i=1}^n (Y_i - \bar{Y})^2}$, the factor $\sqrt{(n-1)/n}$ must be restored:

$$r_{\text{pb}} = \frac{\bar{Y}_1 - \bar{Y}_0}{s_{Y, n-1}} \sqrt{\frac{n_1 n_0}{n(n-1)}}.$$

::: {.callout-warning}
## Denominator convention trap

Mixing the sample standard deviation $s_{Y, n-1}$ with $\sqrt{n_1 n_0 / n^2}$ understates $|r_{\text{pb}}|$ by the factor $\sqrt{(n-1)/n}$. In small samples this discrepancy is noticeable: at $n = 12$, using $s_{Y, n-1}$ without the $n/(n-1)$ correction shrinks $r_{\text{pb}}$ by about $4.3\%$. Always pair $s_Y$ (denominator $n$) with $\sqrt{n_1 n_0 / n^2}$, or pair $s_{Y, n-1}$ (denominator $n-1$) with $\sqrt{n_1 n_0 / [n(n-1)]}$.
:::

### Coding invariance

Replacing $\{0, 1\}$ with any two distinct real numbers $a < b$ (such as $\{-1, +1\}$ or $\{1, 2\}$) applies a strictly increasing affine transformation $X'_i = a + (b - a)X_i$, leaving $r_{\text{pb}}$ completely unchanged. Reversing the labels ($a > b$) negates the sign of $r_{\text{pb}}$ while preserving $|r_{\text{pb}}|$. Consequently, reporting the sign of a point-biserial correlation is meaningful only when the higher-coded category is explicitly named.

### Population parameter

In a joint distribution $(X, Y)$ where $X \sim \mathrm{Bernoulli}(p)$ with $0 < p < 1$, $\mu_1 = \E[Y \mid X = 1]$, $\mu_0 = \E[Y \mid X = 0]$, and finite marginal variance $\sigma_Y^2 = \mathrm{Var}(Y) > 0$, the population **point-biserial correlation** is the Pearson [correlation](correlation.qmd) $\rho_{\text{pb}} = \mathrm{Corr}(X, Y)$. By the law of total covariance and law of total variance,

$$\mathrm{Cov}(X, Y) = p(1-p)(\mu_1 - \mu_0), \qquad \sigma_Y^2 = \E[\mathrm{Var}(Y \mid X)] + p(1-p)(\mu_1 - \mu_0)^2.$$

Writing $\sigma_{\text{within}}^2 = p\sigma_1^2 + q\sigma_0^2$ for the proportion-weighted average within-group variance (which equals $\sigma^2$ under homoscedasticity $\sigma_1^2 = \sigma_0^2 = \sigma^2$), the population parameter takes the form {{cite:tate1954}}

$$\rho_{\text{pb}} = \frac{(\mu_1 - \mu_0)\sqrt{pq}}{\sigma_Y} = \frac{\delta \sqrt{pq}}{\sqrt{1 + \delta^2 pq}}, \qquad \delta = \frac{\mu_1 - \mu_0}{\sigma_{\text{within}}}.$$

## Exact equivalence to the two-sample t-test and regression

Because [simple linear regression](simple-linear-regression.qmd) of $Y$ on a binary indicator $X \in \{0, 1\}$ is just [dummy variable coding](dummy-variable-coding.qmd) for a two-group comparison, the fitted line passes through $(0, \bar{Y}_0)$ and $(1, \bar{Y}_1)$ with slope $\hat{\beta}_1 = \bar{Y}_1 - \bar{Y}_0$ and intercept $\hat{\beta}_0 = \bar{Y}_0$.

The total sum of squares of $Y$ decomposes orthogonally into between-group and within-group components:

$$\mathrm{SS}_Y = \underbrace{\frac{n_1 n_0}{n}(\bar{Y}_1 - \bar{Y}_0)^2}_{\mathrm{SS}_{\text{between}}} + \underbrace{\sum_{i : X_i = 1} (Y_i - \bar{Y}_1)^2 + \sum_{i : X_i = 0} (Y_i - \bar{Y}_0)^2}_{\mathrm{SS}_{\text{within}}}.$$

Hence the squared point-biserial correlation equals the [coefficient of determination](coefficient-of-determination.qmd) $R^2$ of regressing $Y$ on $X$:

$$r_{\text{pb}}^2 = \frac{\mathrm{SS}_{\text{between}}}{\mathrm{SS}_Y}, \qquad 1 - r_{\text{pb}}^2 = \frac{\mathrm{SS}_{\text{within}}}{\mathrm{SS}_Y}.$$

Now let $s_p^2 = \mathrm{SS}_{\text{within}} / (n - 2)$ be the [pooled variance](pooled-variance.qmd) estimator. The pooled [two-sample t-test](two-sample-t-test.qmd) statistic is

$$t = \frac{\bar{Y}_1 - \bar{Y}_0}{s_p \sqrt{\frac{1}{n_1} + \frac{1}{n_0}}} = \frac{\bar{Y}_1 - \bar{Y}_0}{\sqrt{\frac{\mathrm{SS}_{\text{within}}}{n-2} \cdot \frac{n}{n_1 n_0}}}.$$

Squaring $t$ and comparing with $r_{\text{pb}}^2 / (1 - r_{\text{pb}}^2) = \mathrm{SS}_{\text{between}} / \mathrm{SS}_{\text{within}}$ gives the exact algebraic identity

$$t^2 = (n - 2)\frac{r_{\text{pb}}^2}{1 - r_{\text{pb}}^2}, \qquad t = r_{\text{pb}} \sqrt{\frac{n - 2}{1 - r_{\text{pb}}^2}}, \qquad r_{\text{pb}} = \frac{t}{\sqrt{t^2 + n - 2}}.$$

### Exact null distribution and noncentral t distribution

Suppose conditional on $X$, the observations are independent normal with common variance:

$$Y_i \mid (X_i = 1) \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(\mu_1, \sigma^2), \qquad Y_i \mid (X_i = 0) \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(\mu_0, \sigma^2).$$

Under the null hypothesis $H_0 : \rho_{\text{pb}} = 0$ (equivalently $\mu_1 = \mu_0$), the [two-sample t-pivot](two-sample-t-pivot.qmd) $t$ follows a central [Student's t-distribution](student-t-distribution.qmd) with $n - 2$ degrees of freedom. Consequently, testing $H_0 : \rho_{\text{pb}} = 0$ via $t = r_{\text{pb}}\sqrt{(n-2)/(1-r_{\text{pb}}^2)}$ yields the **exact same test statistic, degrees of freedom, and $p$-value** as the pooled two-sample $t$-test {{cite:lev1949}} {{cite:tate1954}}.

Under a general alternative $\mu_1 \ne \mu_0$ (with $n_1, n_0$ fixed or conditioned upon), $t$ follows a noncentral $t$-distribution with $\nu = n - 2$ degrees of freedom and noncentrality parameter

$$\lambda = \frac{\mu_1 - \mu_0}{\sigma} \sqrt{\frac{n_1 n_0}{n}} = \delta \sqrt{n p q}.$$

Because $r_{\text{pb}} = t / \sqrt{t^2 + n - 2}$ is strictly increasing in $t$, exact finite-sample confidence intervals for $\delta$ (and, conditionally on $p$, for $\rho_{\text{pb}}$) can be constructed by inverting the noncentral $t$ cumulative distribution function rather than relying on normal approximations.

## Exact conversion with Cohen's d and base-rate attenuation

In applied research and meta-analysis, the same two-group difference is frequently reported either as a standardized mean difference ([effect size](effect-size.qmd)) $d = (\bar{Y}_1 - \bar{Y}_0)/s_p$ or as a point-biserial correlation $r_{\text{pb}}$ {{cite:mcgrath_meyer2006}}. Using $t = d\sqrt{n_1 n_0 / n}$ inside $r_{\text{pb}} = t / \sqrt{t^2 + n - 2}$ produces the **exact finite-sample conversion**:

$$r_{\text{pb}} = \frac{d}{\sqrt{d^2 + a}}, \qquad d = \frac{r_{\text{pb}}\sqrt{a}}{\sqrt{1 - r_{\text{pb}}^2}}, \qquad a = \frac{n(n - 2)}{n_1 n_0} = \frac{n - 2}{n p q}.$$

For balanced groups ($n_1 = n_0 = n/2$), $a = 4(n - 2)/n$, which approaches $4$ as $n \to \infty$ and recovers the familiar large-sample rule $r_{\text{pb}} \approx d / \sqrt{d^2 + 4}$. For general proportions $p$, the large-sample coefficient is $a_\infty = 1/(pq)$, matching the population formula $\rho_{\text{pb}} = \delta / \sqrt{\delta^2 + (pq)^{-1}}$.

### Why base-rate imbalance attenuates the point-biserial correlation

A crucial practical consequence of the factor $\sqrt{pq}$ is **base-rate sensitivity** {{cite:mcgrath_meyer2006}}. Hold the standardized group separation fixed at $\delta = (\mu_1 - \mu_0)/\sigma = 1.0$ (a full within-group standard deviation between the two means) and vary the proportion $p$ in group $1$:

| Group-1 proportion $p$ | Variance of $X$, $pq$ | Population $\rho_{\text{pb}}$ at $\delta = 1.0$ | Explained variance $\rho_{\text{pb}}^2$ | Normal-cut ceiling $\phi(z_p)/\sqrt{pq}$ |
| --- | --- | --- | --- | --- |
| $0.50$ | $0.2500$ | $0.4472$ | $0.2000$ | $0.7979$ |
| $0.30$ | $0.2100$ | $0.4166$ | $0.1736$ | $0.7587$ |
| $0.20$ | $0.1600$ | $0.3714$ | $0.1379$ | $0.6999$ |
| $0.10$ | $0.0900$ | $0.2873$ | $0.0826$ | $0.5850$ |
| $0.05$ | $0.0475$ | $0.2129$ | $0.0453$ | $0.4732$ |

When $p$ drops from $0.50$ to $0.05$, the underlying group separation $\delta = 1.0$ has not changed at all, yet $\rho_{\text{pb}}$ falls by more than half (from $0.4472$ to $0.2129$) and $\rho_{\text{pb}}^2$ drops by more than a factor of four (from $20.0\%$ to $4.5\%$). This reflects a substantive distinction rather than a mathematical bug: $\delta$ measures separation *conditional on group membership*, whereas $\rho_{\text{pb}}^2$ measures the fraction of *overall population variance* in $Y$ accounted for by a rare or common binary predictor. Comparing $r_{\text{pb}}$ across studies with different base rates $p$ without accounting for $pq$ conflates effect magnitude with sample composition {{cite:mcgrath_meyer2006}}.

The final column of the table illustrates a second ceiling phenomenon: if $Y$ is marginally standard normal and $X = \mathbf{1}\{Y > z_{1-p}\}$ is formed by cutting $Y$ at its upper $p$-quantile (the strongest possible monotone association between a binary cut and a normal marginal), the resulting point-biserial correlation cannot exceed $\phi(z_p)/\sqrt{pq}$, which is at most $\sqrt{2/\pi} \approx 0.7979$ even at $p = 0.50$. Under a genuine two-component normal mixture $Y \mid X=x \sim \mathcal{N}(\mu_x, \sigma^2)$, however, $Y$ is bimodal when $\delta$ is large and $\rho_{\text{pb}} \to 1$ as $\delta \to \infty$ for any fixed $p \in (0, 1)$.

## Large-sample variance and limits of the Fisher z approximation

When $(X_i, Y_i)$ are i.i.d. draws from the random-$X$ homoscedastic normal-mixture model ($X \sim \mathrm{Bernoulli}(p)$, $Y \mid X = x \sim \mathcal{N}(\mu_x, \sigma^2)$), Tate {{cite:tate1954}} proved that $\sqrt{n}(r_{\text{pb}} - \rho_{\text{pb}})$ is asymptotically normal with mean $0$ and asymptotic variance

$$V_{\text{Tate}}(\rho_{\text{pb}}, p) = (1 - \rho_{\text{pb}}^2)^2 \left(1 - \frac{3}{2}\rho_{\text{pb}}^2 + \frac{\rho_{\text{pb}}^2}{4pq}\right) = \frac{(1 - \rho_{\text{pb}}^2)^2 \bigl[4pq - \rho_{\text{pb}}^2(6pq - 1)\bigr]}{4pq}.$$

Comparing $V_{\text{Tate}}(\rho_{\text{pb}}, p)$ against the classic bivariate-normal Pearson correlation asymptotic variance $(1 - \rho^2)^2$ reveals why applying the [Fisher z-transformation](fisher-z-transformation.qmd) uncritically to $r_{\text{pb}}$ can be miscalibrated whenever $\rho_{\text{pb}} \ne 0$:

- **At $\rho_{\text{pb}} = 0$**, $V_{\text{Tate}}(0, p) = 1$ for every $p \in (0, 1)$, so the null standard error matches $1/\sqrt{n}$ asymptotically.
- **For balanced or moderately balanced groups** ($pq > 1/6$, equivalently $0.2113 < p < 0.7887$), $6pq - 1 > 0$, so $V_{\text{Tate}}(\rho_{\text{pb}}, p) < (1 - \rho_{\text{pb}}^2)^2$. At $p = 0.50$, the variance simplifies to $(1 - \rho_{\text{pb}}^2)^2 (1 - \rho_{\text{pb}}^2/2)$, making Fisher's $z$-interval conservative (wider than nominal).
- **For imbalanced groups** ($pq < 1/6$, equivalently $p < 0.2113$ or $p > 0.7887$), $6pq - 1 < 0$, so $V_{\text{Tate}}(\rho_{\text{pb}}, p) > (1 - \rho_{\text{pb}}^2)^2$, making Fisher's $z$-interval anti-conservative (too narrow).

Accordingly, for confidence intervals on $\rho_{\text{pb}}$ in practice, use either Tate's asymptotic variance (or the corresponding variance-stabilizing delta-method interval) in large samples {{cite:tate1954}} {{cite:tate1955}}, or noncentral-$t$ inversion when $n_1$ and $n_0$ are fixed by design.

## Point-biserial versus biserial correlation

The point-biserial correlation $r_{\text{pb}}$ is frequently confused with Karl Pearson's **biserial correlation** $r_b$, yet the two target different data-generating mechanisms {{cite:tate1955}} {{cite:kornbrot2005}}:

| Property | Point-biserial correlation $r_{\text{pb}}$ | Biserial correlation $r_b$ |
| --- | --- | --- |
| Nature of $X$ | Naturally dichotomous (true two-state indicator) | Artificially dichotomized latent continuous normal variable $X^*$ |
| Population target | Pearson $\mathrm{Corr}(X, Y)$ | Latent bivariate normal correlation $\mathrm{Corr}(X^*, Y)$ |
| Relation between estimators | $r_{\text{pb}} = \frac{\bar{Y}_1 - \bar{Y}_0}{s_Y}\sqrt{pq}$ | $r_b = r_{\text{pb}} \frac{\sqrt{pq}}{\phi(z_p)}$ |
| Guaranteed range | Always in $[-1, 1]$ | Can exceed $[-1, 1]$ if normality fails |
| Normality assumption on $X$ | None (exact Pearson correlation) | Strictly requires bivariate normality of $(X^*, Y)$ |

Here $z_p = \Phi^{-1}(p)$ is the $p$-quantile of the standard normal distribution and $\phi(z) = (2\pi)^{-1/2} e^{-z^2/2}$ is the standard normal density. Because $\sqrt{pq} / \phi(z_p) \ge \sqrt{\pi/2} \approx 1.2533$ for every $p \in (0, 1)$ (attaining its minimum at $p = 0.50$ and diverging as $p \to 0$ or $p \to 1$), we always have $|r_b| > |r_{\text{pb}}|$ whenever $r_{\text{pb}} \ne 0$.

::: {.callout-note}
## When biserial correlation exceeds one

Because $r_b$ scales $r_{\text{pb}}$ up by $\sqrt{pq}/\phi(z_p)$, applying the biserial formula to data that do not come from a dichotomized bivariate normal distribution—for instance, a sharply separated two-group normal mixture—can easily produce $|r_b| > 1$. That out-of-bounds value signals a violation of the latent-normality assumption rather than an arithmetic error. Use $r_{\text{pb}}$ whenever the binary variable is genuinely discrete, and reserve $r_b$ for explicitly modeled latent-threshold settings {{cite:tate1955}}.
:::

## Connections to other correlation measures

The point-biserial correlation sits inside a unified family of Pearson correlation special cases depending on the measurement scales of $X$ and $Y$:

- **Both variables continuous:** ordinary Pearson [sample correlation coefficient](sample-correlation-coefficient.qmd).
- **One binary, one continuous:** point-biserial correlation $r_{\text{pb}}$.
- **Both variables binary:** the [phi coefficient](phi-coefficient-and-cramer-s-v.qmd) $\phi$, which shares the same base-rate ceiling phenomenon when marginal proportions are unequal.
- **One binary, one ranked continuous variable:** replacing $Y$ with its midranks turns $r_{\text{pb}}$ into the rank-biserial correlation (up to scaling), which connects directly to the Mann–Whitney $U$ statistic when $Y$ is heavily skewed or contains outliers.

## Worked example

Consider $n = 12$ students taking a quantitative exam ($Y$), of whom $n_1 = 4$ attended an optional problem-solving workshop ($X = 1$) and $n_0 = 8$ did not ($X = 0$):

- **Workshop group ($X = 1$, $n_1 = 4$):** $72, 78, 80, 86$
- **No-workshop group ($X = 0$, $n_0 = 8$):** $60, 65, 66, 69, 71, 74, 75, 80$

### Step 1: Group summaries and sums of squares

The group proportions are $p = 4/12 = 1/3$ and $q = 8/12 = 2/3$, with $pq = 2/9$. The means are

$$\bar{Y}_1 = \frac{72 + 78 + 80 + 86}{4} = 79, \qquad \bar{Y}_0 = \frac{560}{8} = 70, \qquad \bar{Y} = \frac{1}{3}(79) + \frac{2}{3}(70) = 73.$$

Computing the within-group and between-group sums of squares gives

$$\mathrm{SS}_1 = (-7)^2 + (-1)^2 + 1^2 + 7^2 = 100,$$
$$\mathrm{SS}_0 = (-10)^2 + (-5)^2 + (-4)^2 + (-1)^2 + 1^2 + 4^2 + 5^2 + 10^2 = 284,$$
$$\mathrm{SS}_{\text{within}} = 100 + 284 = 384, \qquad \mathrm{SS}_{\text{between}} = \frac{4 \times 8}{12}(79 - 70)^2 = \frac{8}{3}(81) = 216.$$

Thus the total sum of squares of $Y$ is $\mathrm{SS}_Y = 384 + 216 = 600$, yielding $s_Y = \sqrt{600/12} = \sqrt{50} = 5\sqrt{2} \approx 7.0711$ (population denominator $n$) and $s_{Y, n-1} = \sqrt{600/11} \approx 7.3855$ (sample denominator $n - 1$).

### Step 2: Point-biserial correlation via both formulas

Using the closed-form group-mean formula with $s_Y = 5\sqrt{2}$:

$$r_{\text{pb}} = \frac{79 - 70}{5\sqrt{2}} \sqrt{\frac{1}{3} \cdot \frac{2}{3}} = \frac{9}{5\sqrt{2}} \cdot \frac{\sqrt{2}}{3} = \frac{3}{5} = 0.60.$$

Checking directly via the Pearson formula: $\mathrm{SS}_X = npq = 12(2/9) = 8/3$ and $S_{XY} = npq(\bar{Y}_1 - \bar{Y}_0) = (8/3)(9) = 24$, so

$$r_{\text{pb}} = \frac{24}{\sqrt{(8/3)(600)}} = \frac{24}{\sqrt{1600}} = \frac{24}{40} = 0.60, \qquad r_{\text{pb}}^2 = \frac{216}{600} = \frac{9}{25} = 0.36.$$

Workshop attendance accounts for $36\%$ of the sample variance in exam scores.

### Step 3: Exact t-test, Cohen's d, and biserial comparison

The pooled variance is $s_p^2 = \mathrm{SS}_{\text{within}} / (n - 2) = 384 / 10 = 38.4$, so $s_p = \sqrt{38.4} \approx 6.1968$. The pooled two-sample $t$-statistic is

$$t = \frac{79 - 70}{\sqrt{38.4\left(\frac{1}{4} + \frac{1}{8}\right)}} = \frac{9}{\sqrt{14.4}} = \frac{3\sqrt{10}}{4} \approx 2.3717.$$

Equivalently, from $r_{\text{pb}} = 0.60$ directly:

$$t = 0.60 \sqrt{\frac{12 - 2}{1 - 0.36}} = 0.60 \sqrt{\frac{10}{0.64}} = \frac{3\sqrt{10}}{4} \approx 2.3717.$$

On $10$ degrees of freedom, the two-sided $p$-value is $p = 2\mathbb{P}(T_{10} \ge 2.3717) \approx 0.0392$, rejecting $H_0 : \rho_{\text{pb}} = 0$ at the $5\%$ level.

For the standardized mean difference, $d = (79 - 70)/\sqrt{38.4} \approx 1.4524$ and the exact conversion constant is $a = n(n-2)/(n_1 n_0) = 120/32 = 15/4 = 3.75$. Substituting into the exact conversion confirms

$$\frac{d}{\sqrt{d^2 + a}} = \frac{9/\sqrt{38.4}}{\sqrt{81/38.4 + 15/4}} = \frac{9}{\sqrt{81 + 144}} = \frac{9}{15} = 0.60 = r_{\text{pb}}.$$

Finally, if one had mistakenly treated workshop attendance as a dichotomized latent normal variable at $p = 1/3$ ($z_{1/3} \approx -0.4307$, $\phi(z_{1/3}) \approx 0.3636$), the biserial formula would inflate the estimate to

$$r_b = 0.60 \times \frac{\sqrt{2/9}}{0.3636} \approx 0.7779.$$

Because workshop attendance is a true binary indicator rather than a thresholded normal latent variable, $r_{\text{pb}} = 0.60$ (together with $\bar{Y}_1 - \bar{Y}_0 = 9$ and $d \approx 1.45$) is the appropriate summary.

## Assumptions, diagnostics, and limitations

1. **Inference relies on conditional normality and homoscedasticity.** Computing $r_{\text{pb}}$ requires only finite variance and non-degenerate groups, but the exact $t_{n-2}$ null test and Tate's variance formula assume independent observations with $Y \mid X = x \sim \mathcal{N}(\mu_x, \sigma^2)$. Under severe heteroscedasticity ($\sigma_1^2 \ne \sigma_0^2$) combined with unequal group sizes ($n_1 \ne n_0$), the pooled $t$-test (and hence the $r_{\text{pb}}$ $t$-test) can have distorted Type I error; Welch's $t$-test or a permutation test is then preferable.
2. **Sensitivity to outliers.** Like Pearson's $r$, $r_{\text{pb}}$ is sensitive to extreme values in $Y$, especially in the smaller group where a single outlier moves $\bar{Y}_1$ strongly. Inspect group boxplots or dot plots alongside $r_{\text{pb}}$.
3. **Do not compare raw $r_{\text{pb}}$ across different base rates.** Whenever two studies have different proportions $p$, convert to $d$ (or standardize $r_{\text{pb}}$ to a common base rate such as $p = 0.50$) before comparing effect magnitudes {{cite:mcgrath_meyer2006}}.
4. **Do not dichotomize a continuous predictor.** Artificially splitting a continuous variable $X^*$ at the median or another cutoff discards information, attenuates the correlation by at least $\sqrt{2/\pi} \approx 0.7979$ under bivariate normality, and reduces statistical power compared with keeping $X^*$ continuous.

## Exercises

### Exercise 1: Recovering t and Cohen's d from a reported point-biserial correlation

A clinical study reports $r_{\text{pb}} = 0.40$ between a binary biomarker ($n_1 = 10$ positive, $n_0 = 15$ negative) and a continuous recovery score. Compute the exact pooled two-sample $t$-statistic, its two-sided $p$-value, and Cohen's $d$.

::: {.callout-tip collapse="true"}
## Answer

Here $n = 25$, $n - 2 = 23$, and $r_{\text{pb}}^2 = 0.16$. The pooled two-sample $t$-statistic is

$$t = r_{\text{pb}} \sqrt{\frac{n - 2}{1 - r_{\text{pb}}^2}} = 0.40 \sqrt{\frac{23}{0.84}} \approx 2.0931.$$

On $23$ degrees of freedom, the two-sided $p$-value is $p = 2\mathbb{P}(T_{23} \ge 2.0931) \approx 0.0476$.

For Cohen's $d$, the exact finite-sample conversion constant is

$$a = \frac{n(n - 2)}{n_1 n_0} = \frac{25 \times 23}{10 \times 15} = \frac{23}{6} \approx 3.8333,$$

giving

$$d = \frac{r_{\text{pb}} \sqrt{a}}{\sqrt{1 - r_{\text{pb}}^2}} = \frac{0.40 \sqrt{23/6}}{\sqrt{0.84}} \approx 0.8545.$$
:::

### Exercise 2: Base-rate attenuation at fixed separation

Suppose a screening intervention increases a continuous outcome by $\delta = 0.80$ within-group standard deviations. Compare the population point-biserial correlation $\rho_{\text{pb}}$ and explained variance $\rho_{\text{pb}}^2$ in a balanced trial ($p = 0.50$) versus an observational cohort where only $p = 0.10$ of participants receive the intervention.

::: {.callout-tip collapse="true"}
## Answer

Using $\rho_{\text{pb}} = \delta / \sqrt{\delta^2 + (pq)^{-1}}$ with $\delta = 0.80$ ($\delta^2 = 0.64$):

- **At $p = 0.50$:** $pq = 0.25$, $(pq)^{-1} = 4$, so
  $$\rho_{\text{pb}} = \frac{0.80}{\sqrt{0.64 + 4}} = \frac{0.80}{\sqrt{4.64}} \approx 0.3714, \qquad \rho_{\text{pb}}^2 \approx 0.1379.$$
- **At $p = 0.10$:** $pq = 0.09$, $(pq)^{-1} = 100/9 \approx 11.1111$, so
  $$\rho_{\text{pb}} = \frac{0.80}{\sqrt{0.64 + 100/9}} \approx 0.2334, \qquad \rho_{\text{pb}}^2 \approx 0.0545.$$

Although the standardized group difference $\delta = 0.80$ is identical in both settings, the rare-exposure cohort exhibits a $37\%$ smaller point-biserial correlation and less than half the explained variance.
:::

### Exercise 3: Comparing point-biserial and biserial correlation

An admissions committee observes $r_{\text{pb}} = 0.50$ between an admission indicator ($p = 0.25$ admitted) and first-year GPA. If admission were modeled as a sharp threshold on a latent standard normal score jointly normal with GPA, what would the implied biserial correlation $r_b$ be?

::: {.callout-tip collapse="true"}
## Answer

For $p = 0.25$, $q = 0.75$, $\sqrt{pq} = \sqrt{3}/4 \approx 0.4330$, $z_{0.25} = \Phi^{-1}(0.25) \approx -0.6745$, and $\phi(z_{0.25}) \approx 0.3178$. Thus the inflation factor is

$$\frac{\sqrt{pq}}{\phi(z_{0.25})} \approx \frac{0.4330}{0.3178} \approx 1.3626,$$

and the biserial correlation is

$$r_b = 0.50 \times 1.3626 \approx 0.6813.$$
:::

## References

- {{cite:lev1949}}
- {{cite:tate1954}}
- {{cite:tate1955}}
- {{cite:mcgrath_meyer2006}}
- {{cite:kornbrot2005}}
