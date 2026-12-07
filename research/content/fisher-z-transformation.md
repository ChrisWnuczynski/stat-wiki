## Lead context

In bivariate normal samples, the [sample correlation coefficient](sample-correlation-coefficient.qmd) is bounded between minus one and plus one and becomes sharply skewed whenever the population correlation moves away from zero, while its sampling variance shrinks toward zero near the boundaries.{{cite:fisher1915}} (pp. 507–510, 521){{cite:hotelling1953}} (§1, pp. 193–196) Because both skewness and variance depend strongly on the unknown correlation, ordinary symmetric normal intervals on the raw correlation scale perform poorly and can even spill outside the valid interval.

Ronald Fisher's z transformation applies the inverse hyperbolic tangent to the sample correlation, mapping the open interval from minus one to plus one onto the entire real line.{{cite:fisher1915}} (p. 521){{cite:hotelling1953}} (§2, pp. 196–200) Under bivariate normality, the transformed statistic converges rapidly to a normal distribution whose asymptotic variance depends only on sample size — approximately the reciprocal of sample size minus three — and is independent of the unknown population correlation.

This variance-stabilising property makes Fisher's z transformation the standard tool for constructing asymmetric confidence intervals for a correlation, testing hypotheses about non-zero population correlations, comparing correlations from two independent samples, and pooling correlations across studies in meta-analysis.{{cite:silver_dunlap1987}} (pp. 146–148){{cite:steiger1980}} (pp. 245–246) Its variance formula relies on fourth-order moment structure matching bivariate normality (or specific elliptical families) and breaks down under heavy-tailed non-normal distributions or when comparing overlapping correlations from the same sample.{{cite:hawkins1989}} (pp. 235–237){{cite:steiger1980}} (pp. 246–250)

## Motivating example — Why naive intervals on $r$ break near $\pm 1$

Suppose a calibration study observes a strong Pearson correlation $r = 0.90$ in a bivariate normal sample of size $n = 12$.

- **Naive symmetric Wald interval on $r$:** Using the large-sample delta-method standard error $\widehat{\mathrm{SE}}(r) = (1 - r^2)/\sqrt{n} = 0.19/\sqrt{12} \approx 0.0548$, a symmetric $95\%$ interval is $0.90 \pm 1.96(0.0548) = [0.7925,\, 1.0075]$. The upper endpoint exceeds $+1$, which is mathematically impossible for any correlation coefficient, and the symmetric interval ignores the strong left skewness of $r$ when $\rho$ is near $1$.
- **Fisher's $z$ interval:** Transforming $r = 0.90$ gives $z = \operatorname{arctanh}(0.90) = \frac{1}{2}\ln\frac{1.90}{0.10} = \frac{1}{2}\ln 19 \approx 1.4722$, with standard error $\operatorname{SE}(z) = 1/\sqrt{12 - 3} = \frac{1}{3} \approx 0.3333$. The $95\%$ interval on the $z$-scale is $1.4722 \pm 1.96/3 = [0.8189,\, 2.1256]$. Back-transforming via $\tanh(z)$ produces $[0.6745,\, 0.9719]$: strictly inside $(-1, 1)$ and appropriately asymmetric, with a longer lower tail ($0.2255$) than upper tail ($0.0719$).{{cite:fisher1915}} (p. 521){{cite:hotelling1953}} (§2, pp. 196–198)

| Method ($r = 0.90$, $n = 12$) | Lower $95\%$ limit | Upper $95\%$ limit | Lower arm | Upper arm | Respects $(-1, 1)$? |
|---|---:|---:|---:|---:|---|
| Naive symmetric Wald on $r$ | $0.7925$ | $1.0075$ | $0.1075$ | $0.1075$ | No |
| Fisher's $z$ ($\tanh$ back-transform) | $0.6745$ | $0.9719$ | $0.2255$ | $0.0719$ | Yes |

## Intuition

Under bivariate normality with population correlation $\rho \in (-1, 1)$, the [delta method](delta-method.qmd) yields the asymptotic variance of the sample correlation $r$:

$$\sqrt{n}(r - \rho) \xrightarrow{d} \mathcal{N}\!\left(0,\, (1 - \rho^2)^2\right).$$

The asymptotic standard deviation $(1 - \rho^2)/\sqrt{n}$ depends sharply on the unknown $\rho$. To find a smooth monotone transformation $g(r)$ whose asymptotic variance is constant (independent of $\rho$), the delta method requires $|g'(\rho)|(1 - \rho^2) = 1$, so

$$g'(\rho) = \frac{1}{1 - \rho^2} \implies g(\rho) = \int_0^\rho \frac{dt}{1 - t^2} = \frac{1}{2}\ln\!\left(\frac{1 + \rho}{1 - \rho}\right) = \operatorname{arctanh}(\rho).$$

Stretching the interval $(-1, 1)$ near $\pm 1$ simultaneously removes the $\rho$-dependence of the leading variance term *and* cancels the leading skewness term of $r$, making $g(r)$ closely Gaussian even in moderate samples.{{cite:hotelling1953}} (§2, pp. 196–200){{cite:hawkins1989}} (pp. 235–236)

## Definition

### Forward and inverse transformations

For any sample correlation $r \in (-1, 1)$ and population correlation $\rho \in (-1, 1)$, **Fisher's $z$ transformation** and its exact inverse are defined by{{cite:fisher1915}} (p. 521){{cite:hotelling1953}} (§1, p. 194)

$$z = \operatorname{arctanh}(r) = \frac{1}{2}\ln\!\left(\frac{1 + r}{1 - r}\right), \qquad \zeta = \operatorname{arctanh}(\rho) = \frac{1}{2}\ln\!\left(\frac{1 + \rho}{1 - \rho}\right),$$

$$r = \tanh(z) = \frac{e^{2z} - 1}{e^{2z} + 1}, \qquad \rho = \tanh(\zeta) = \frac{e^{2\zeta} - 1}{e^{2\zeta} + 1}.$$

The map $r \mapsto z$ is strictly increasing, odd ($\operatorname{arctanh}(-r) = -\operatorname{arctanh}(r)$), satisfies $z \approx r$ for small $|r|$ (since $\operatorname{arctanh}(r) = r + \frac{r^3}{3} + \frac{r^5}{5} + \dots$), and diverges to $\pm\infty$ as $r \to \pm 1$.

### Asymptotic distribution and finite-sample moments

For an independent sample of size $n > 3$ drawn from a bivariate [multivariate normal distribution](multivariate-normal-distribution.qmd) with correlation $\rho$, Fisher's transformed correlation satisfies{{cite:hotelling1953}} (§3, pp. 200–204)

$$\E[z] = \zeta + \frac{\rho}{2(n - 1)} + O(n^{-2}), \qquad \mathrm{Var}(z) = \frac{1}{n - 3} + O(n^{-2}),$$

with skewness $O(n^{-3/2})$ and excess kurtosis $\frac{2}{n - 1} + O(n^{-2})$. In routine inference, $z$ is approximated by

$$z \;\dot{\sim}\; \mathcal{N}\!\left(\zeta,\, \frac{1}{n - 3}\right).$$

### Confidence intervals and hypothesis tests

- **Single-sample $(1 - \alpha)$ confidence interval for $\rho$:** Form $z_L = z - z_{1-\alpha/2}/\sqrt{n - 3}$ and $z_U = z + z_{1-\alpha/2}/\sqrt{n - 3}$, then back-transform to $[\tanh(z_L),\, \tanh(z_U)]$.
- **One-sample test of $H_0: \rho = \rho_0$:** Compute $Z = (z - \operatorname{arctanh}(\rho_0))\sqrt{n - 3}$ and refer to $\mathcal{N}(0, 1)$. (For the special case $\rho_0 = 0$, the exact finite-sample $t$-test $t = r\sqrt{(n - 2)/(1 - r^2)} \sim t_{n - 2}$ is exact under bivariate normality and should be preferred over the $z$-approximation.)
- **Two-sample test of $H_0: \rho_1 = \rho_2$ (independent samples):** Given correlations $r_1, r_2$ from independent bivariate normal samples of sizes $n_1, n_2 > 3$,

$$Z = \frac{z_1 - z_2}{\sqrt{\frac{1}{n_1 - 3} + \frac{1}{n_2 - 3}}} \;\dot{\sim}\; \mathcal{N}(0, 1) \quad \text{under } H_0.$$

## Properties — Variance stabilisation, Hotelling's correction, and pooling

### Variance stabilisation and rapid approach to normality

Because the first derivative of $\operatorname{arctanh}$ satisfies $\frac{d}{d\rho}\operatorname{arctanh}(\rho) = (1 - \rho^2)^{-1}$, the leading variance term $(1 - \rho^2)^2 / n$ cancels identically to $1/n$, and replacing $1/n$ by $1/(n - 3)$ absorbs the $O(n^{-2})$ correction term.{{cite:hotelling1953}} (§3, pp. 201–203) Harold Hotelling showed that the residual bias $\frac{\rho}{2(n - 1)}$ and remaining variance error can be reduced further in very small samples by the adjusted transform $z^* = z - \frac{3z + r}{4(n - 1)}$ with variance $\frac{1}{n - 1}$.{{cite:hotelling1953}} (§4, pp. 204–207)

### Strict concavity of $\tanh$ on $(0, \infty)$ and interval asymmetry

For $z > 0$, $\tanh'(z) = \operatorname{sech}^2(z) > 0$ and $\tanh''(z) = -2\tanh(z)\operatorname{sech}^2(z) < 0$. Because $\tanh$ is strictly concave on $(0, \infty)$, any symmetric interval $[z - \delta,\, z + \delta]$ with $z > 0$ maps onto an asymmetric interval $[\tanh(z - \delta),\, \tanh(z + \delta)]$ whose upper arm $\tanh(z + \delta) - \tanh(z)$ is strictly shorter than its lower arm $\tanh(z) - \tanh(z - \delta)$. By odd symmetry, the reverse holds when $r < 0$.

### Pooling correlations across independent studies

When combining $k$ independent correlations $r_1, \dots, r_k$ from samples of sizes $n_1, \dots, n_k > 3$, inverse-variance weighting on the $z$-scale gives

$$\bar{z} = \frac{\sum_{j=1}^k (n_j - 3)\, z_j}{\sum_{j=1}^k (n_j - 3)}, \qquad \bar{r}_z = \tanh(\bar{z}).$$

Clayton Silver and William Dunlap demonstrated via simulation that back-transformed $\tanh(\bar{z})$ is systematically less biased than the simple arithmetic mean $\bar{r} = \frac{1}{k}\sum r_j$ across moderate-to-large correlations, because raw $r$ carries negative bias $-\frac{\rho(1 - \rho^2)}{2n}$ whereas $z$ carries a smaller positive bias $+\frac{\rho}{2(n - 1)}$.{{cite:silver_dunlap1987}} (pp. 146–148)

## Worked example — Confidence interval and independent-sample comparison

### 1. Single-sample $95\%$ confidence interval ($r = 0.80$, $n = 28$)

With $r = 0.80 = \frac{4}{5}$, the odds-like ratio is $\frac{1 + 0.80}{1 - 0.80} = \frac{1.80}{0.20} = 9$, so

$$z = \frac{1}{2}\ln 9 = \ln 3 \approx 1.0986.$$

Since $n - 3 = 25$, the standard error is $\operatorname{SE}(z) = 1/\sqrt{25} = \frac{1}{5} = 0.20$. Using $z_{0.975} = 1.96$, the half-width on the $z$-scale is $1.96 \times 0.20 = 0.3920$, giving

$$[z_L,\, z_U] = [\ln 3 - 0.3920,\, \ln 3 + 0.3920] \approx [0.7066,\, 1.4906].$$

Back-transforming via $\tanh(z)$ yields the $95\%$ confidence interval for $\rho$:

$$[\tanh(0.7066),\, \tanh(1.4906)] \approx [0.6085,\, 0.9034].$$

### 2. Comparing two independent correlations ($r_1 = 0.80$ vs. $r_2 = 0.50$, $n_1 = n_2 = 28$)

Suppose a second independent cohort of size $n_2 = 28$ yields $r_2 = 0.50 = \frac{1}{2}$. Then $\frac{1 + 0.50}{1 - 0.50} = 3$, so

$$z_2 = \frac{1}{2}\ln 3 \approx 0.5493, \qquad z_1 - z_2 = \ln 3 - \frac{1}{2}\ln 3 = \frac{1}{2}\ln 3 \approx 0.5493.$$

The standard error of the difference is $\sqrt{\frac{1}{25} + \frac{1}{25}} = \frac{\sqrt{2}}{5} \approx 0.2828$, giving the two-sample test statistic

$$Z = \frac{\frac{1}{2}\ln 3}{\sqrt{2}/5} = \frac{5\ln 3}{2\sqrt{2}} \approx 1.9421.$$

The two-sided $p$-value is $2(1 - \Phi(1.9421)) \approx 0.0521$, which falls just short of significance at $\alpha = 0.05$ despite a $0.30$ raw difference between $r_1 = 0.80$ and $r_2 = 0.50$.

### Your turn

A bivariate normal sample of size $n = 67$ yields $r = 0.60$.

1. Compute $z = \operatorname{arctanh}(0.60)$ in exact logarithmic form and to four decimal places.
2. Compute the asymptotic standard error $\operatorname{SE}(z) = 1/\sqrt{n - 3}$ and the $95\%$ confidence interval on the $z$-scale (using $z_{0.975} = 1.96$).
3. Back-transform the endpoints via $\tanh$ to obtain the $95\%$ confidence interval for $\rho$.

::: {.callout-tip collapse="true" title="Answer"}

1. Here $\frac{1 + 0.60}{1 - 0.60} = \frac{1.60}{0.40} = 4$, so $z = \frac{1}{2}\ln 4 = \ln 2 \approx 0.6931$.
2. With $n - 3 = 64$, $\operatorname{SE}(z) = 1/\sqrt{64} = \frac{1}{8} = 0.125$, so the half-width is $1.96 \times 0.125 = 0.2450$. The $95\%$ interval on the $z$-scale is $[\ln 2 - 0.2450,\, \ln 2 + 0.2450] \approx [0.4481,\, 0.9381]$.
3. Back-transforming gives $[\tanh(0.4481),\, \tanh(0.9381)] \approx [0.4204,\, 0.7344]$.

:::

## Common misconceptions

### Averaging raw correlation coefficients instead of Fisher-$z$ values

Because $r$ is bounded and non-linearly compressed near $\pm 1$, averaging raw correlations distorts pooled estimates. For two equal-size studies with $r_1 = 0.20$ ($z_1 = \frac{1}{2}\ln\frac{3}{2} \approx 0.2027$) and $r_2 = 0.80$ ($z_2 = \ln 3 \approx 1.0986$), the arithmetic mean is $\bar{r} = 0.5000$, whereas the Fisher-$z$ average is $\bar{z} = \frac{1}{4}\ln\frac{27}{2} \approx 0.6507$, which back-transforms to $\tanh(\bar{z}) \approx 0.5721$.{{cite:silver_dunlap1987}} (pp. 146–148)

### Assuming $\mathrm{Var}(z) \approx 1/(n - 3)$ holds for non-normal data

Donald Hawkins used $U$-statistic theory to show that the asymptotic variance of $\sqrt{n}(z - \zeta)$ equals $1$ only when the joint distribution satisfies a specific fourth-moment condition (which holds for bivariate normal distributions but fails for many skewed or heavy-tailed distributions).{{cite:hawkins1989}} (pp. 235–237) Under heavy tails or outliers, $1/(n - 3)$ can severely underestimate the true variance of $z$, yielding anticonservative confidence intervals.

### Using the independent two-sample $Z$-test for correlations from the same sample

When two correlations share a common sample — either overlapping ($r_{12}$ vs. $r_{13}$) or non-overlapping ($r_{12}$ vs. $r_{34}$) — their Fisher-$z$ transforms are correlated. Applying the independent-sample denominator $\sqrt{\frac{1}{n_1 - 3} + \frac{1}{n_2 - 3}}$ ignores this covariance and produces invalid $p$-values; James Steiger's dependent-correlation tests must be used instead.{{cite:steiger1980}} (pp. 245–251)

### Replacing the exact $t$-test for $H_0: \rho = 0$ with the Fisher-$z$ approximation

For testing $H_0: \rho = 0$ under bivariate normality, $t = r\sqrt{(n - 2)/(1 - r^2)}$ follows Student's $t_{n - 2}$ distribution *exactly* for every $n \ge 3$, whereas Fisher's $z$-test is an asymptotic approximation requiring $n > 3$. Fisher's $z$ is needed for non-zero nulls ($H_0: \rho = \rho_0 \neq 0$), confidence intervals, and two-sample comparisons.

## Assumptions and limits

1. **Bivariate normality (or matching fourth moments).** Both the variance formula $\mathrm{Var}(z) \approx 1/(n - 3)$ and the small-sample bias expansion assume independent pairs drawn from a bivariate normal distribution; under strong non-normality, nonparametric bootstrap intervals or rank-based measures such as [Kendall's tau](kendall-s-tau.qmd) are safer.{{cite:hawkins1989}} (pp. 235–237)
2. **Sample size $n > 3$.** The variance expression $1/(n - 3)$ is undefined for $n \le 3$, and the normal approximation degrades when $n < 10$ unless Hotelling's small-sample correction is applied.{{cite:hotelling1953}} (§4, pp. 204–207)
3. **Sample correlations strictly inside $(-1, 1)$.** When $|r| = 1$, $\operatorname{arctanh}(r) = \pm\infty$ is undefined.
4. **Independence across samples for two-sample tests and pooling.** The two-sample $Z$-test and inverse-variance meta-analytic pooling assume that correlations come from independent samples; dependent correlations from the same cohort require Steiger's covariance-adjusted formulas.{{cite:steiger1980}} (pp. 245–251)

## Connections

- [Sample correlation coefficient](sample-correlation-coefficient.qmd) — the raw statistic $r$ whose skewness and $\rho$-dependent variance motivate the $\operatorname{arctanh}$ transformation.
- [Multivariate normal distribution](multivariate-normal-distribution.qmd) — the bivariate Gaussian sampling model under which Fisher derived the exact density of $r$ and the variance-stabilising property of $z$.
- [Delta method](delta-method.qmd) — the general asymptotic technique that yields the differential equation $g'(\rho) = (1 - \rho^2)^{-1}$ and therefore $g(\rho) = \operatorname{arctanh}(\rho)$.
- [Student's t-distribution](student-t-distribution.qmd) — provides the exact finite-sample test of $H_0: \rho = 0$ ($t_{n - 2}$), complementing Fisher's $z$ for non-zero nulls and confidence intervals.
- [Kendall's tau](kendall-s-tau.qmd) — a rank-based alternative when bivariate normality fails and Fisher's $1/(n - 3)$ variance formula no longer holds.

## Check yourself

1. Compute Fisher's $z$ for $r = 0.50$ in exact logarithmic form and to four decimal places, and state the asymptotic standard error $\operatorname{SE}(z)$ for a bivariate normal sample of size $n = 103$.

::: {.callout-tip collapse="true" title="Answer"}

Since $\frac{1 + 0.50}{1 - 0.50} = 3$, Fisher's $z$ is $z = \frac{1}{2}\ln 3 \approx 0.5493$. For $n = 103$, $n - 3 = 100$, so $\operatorname{SE}(z) = 1/\sqrt{100} = \frac{1}{10} = 0.10$.

:::

2. Explain mathematically why a Fisher-$z$ confidence interval for a positive sample correlation $r > 0$ always has a shorter upper arm than lower arm on the $r$-scale.

::: {.callout-tip collapse="true" title="Answer"}

On $(0, \infty)$, the inverse transformation $\tanh(z)$ has second derivative $\tanh''(z) = -2\tanh(z)\operatorname{sech}^2(z) < 0$, so $\tanh$ is strictly concave. Mapping a symmetric interval $[z - \delta,\, z + \delta]$ through a strictly concave increasing function compresses the upper step $[z,\, z + \delta]$ more than the lower step $[z - \delta,\, z]$, guaranteeing $\tanh(z + \delta) - \tanh(z) < \tanh(z) - \tanh(z - \delta)$.

:::

3. Under bivariate normality, $\E[z] \approx \zeta + \frac{\rho}{2(n - 1)}$. What sign does this finite-sample bias have when $\rho > 0$, and how does it compare with the bias of raw $r$ when averaging correlations across small studies?

::: {.callout-tip collapse="true" title="Answer"}

When $\rho > 0$, the leading finite-sample bias $+\frac{\rho}{2(n - 1)}$ of $z$ is slightly positive, whereas the leading bias $-\frac{\rho(1 - \rho^2)}{2n}$ of raw $r$ is negative. Consequently, back-transforming the mean of Fisher-$z$ values tends to overestimate $\rho$ slightly in small samples, whereas averaging raw $r$ values tends to underestimate $\rho$ — with the Fisher-$z$ average generally having smaller absolute bias for moderate-to-large correlations.

:::

## History

Ronald A. Fisher derived the exact finite-sample density of the sample correlation coefficient under bivariate normality by $n$-dimensional geometric arguments in *Biometrika* in 1915, introducing the hyperbolic-tangent substitution $r = \tanh z$ at the close of the paper to simplify the distribution's shape.{{cite:fisher1915}} (pp. 507–521) Fisher expanded on the transformation's rapid approach to normality and approximate variance $1/(n - 3)$ in *Metron* in 1921, establishing it as a cornerstone of small-sample correlation inference.

In 1953, Harold Hotelling published a comprehensive analytical investigation of the moments and cumulants of $r$ and $z$ in *Journal of the Royal Statistical Society: Series B*, deriving refined small-sample bias and variance corrections.{{cite:hotelling1953}} (pp. 193–232) James H. Steiger extended Fisher-$z$ testing to dependent elements of a correlation matrix in *Psychological Bulletin* in 1980,{{cite:steiger1980}} (pp. 245–251) N. Clayton Silver and William P. Dunlap evaluated Fisher-$z$ averaging against raw correlation averaging in *Journal of Applied Psychology* in 1987,{{cite:silver_dunlap1987}} (pp. 146–148) and Donald L. Hawkins clarified the exact fourth-moment conditions under which the variance-stabilising property holds beyond bivariate normality in *The American Statistician* in 1989.{{cite:hawkins1989}} (pp. 235–237)
