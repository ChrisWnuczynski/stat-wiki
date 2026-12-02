## Motivating example
A tablet producer must control batch-to-batch consistency as well as average weight. A sample standard deviation of 1.3 mg estimates population spread $\sigma$, while a confidence interval quantifies sampling uncertainty around that estimate. Because squared normal residuals follow a right-skewed [chi-squared distribution](chi-squared-distribution.qmd), symmetric additive bars of the form $s^2\pm c$ misrepresent variance uncertainty.{{cite:dodge2008}} (pp. 77–78, normal-variance chi-squared statistic)

## Definition
Let $X_1,\ldots,X_n$ be independent $\operatorname{N}(\mu,\sigma^2)$ observations with unknown mean $\mu$, positive variance $\sigma^2>0$, and $n\ge2$. Put $\nu=n-1$ and $A=\nu S^2=\sum_{i=1}^n(X_i-\overline X)^2$. Orthogonal rotation of the standardized sample vector separates the sample-mean coordinate from $\nu$ independent $\operatorname{N}(0,1)$ residual coordinates, establishing the exact normal-sample [pivot](pivot.qmd) $A/\sigma^2\sim\chi^2_\nu$, free of both $\mu$ and $\sigma^2$.{{cite:dodge2008}} (pp. 77–78)

## Properties — Inverting decreasing dependence
For positive quantiles $q_l<q_u$,
$$q_l\le A/\sigma^2\le q_u\quad\Longleftrightarrow\quad A/q_u\le\sigma^2\le A/q_l.$$
Endpoint roles reverse because $A/\sigma^2$ is strictly decreasing in $\sigma^2>0$: the upper chi-squared quantile $q_u$ forms the lower confidence limit $A/q_u$, and the lower quantile $q_l$ forms the upper limit $A/q_l$. Setting $q_l=\chi^2_{\nu,\alpha/2}$ and $q_u=\chi^2_{\nu,1-\alpha/2}$ gives exact equal-tail coverage $1-\alpha$, and applying the strictly increasing square root maps $(A/q_u,A/q_l)$ onto an exact $1-\alpha$ interval for $\sigma$. Both intervals are strictly positive and right-skewed.{{cite:nist_handbook2002}} (§1.3.5.8, confidence-interval formula)

Any nonnegative tail split summing to $\alpha$ preserves exact $1-\alpha$ coverage; equal tails are conventional rather than minimum-length, and minimum length on the $\sigma^2$ scale differs from minimum length on the $\sigma$ scale. Retaining only $A/\sigma^2\ge\chi^2_{\nu,\alpha}$ yields the exact $1-\alpha$ upper confidence bound $A/\chi^2_{\nu,\alpha}$.{{cite:dodge2008}} (pp. 106–107, pivot construction and error allocation)

## Worked example — Reading squared units
For the tablet data ($n=25$, $\nu=24$, $s=1.3$ mg), $A=24(1.3^2)=40.56$ mg squared. Unrounded chi-squared quantiles give the 95% variance interval $(1.0304,3.2707)$ mg squared and the standard-deviation interval $(1.0151,1.8085)$ mg, which rounds to $(1.02,1.81)$ mg at two decimals. Because $1.0$ mg ($1.0$ mg squared) lies outside $(1.0151,1.8085)$, the matching equal-tail 5% [chi-squared test](chi-squared-test-for-a-variance.qmd) rejects $\sigma=1.0$ mg under the normal model.{{cite:nist_handbook2002}} (§1.3.5.8, interval and test relationship)

**Your turn.** For $n=10$ and $s=2$, express the 95% variance interval using chi-squared quantiles and calculate its endpoints.

::: {.callout-tip collapse="true" title="Answer"}
There are nine degrees of freedom and $A=9(4)=36$. The interval is $(36/\chi^2_{9,0.975},36/\chi^2_{9,0.025})$, approximately $(1.8925,13.3314)$. Square roots give approximately $(1.3757,3.6512)$ for the standard deviation.
:::

### Estimating spread is not estimating the mean
Increasing $n$ narrows the [mean interval](one-sample-t-pivot.qmd) at rate $\sigma/\sqrt n$ even when individual observations vary widely, whereas the variance interval estimates the unit-to-unit spread $\sigma^2$ itself through $A=(n-1)s^2$ and $\chi^2_{n-1}$ quantiles. Only when $\mu$ is known externally does $\sum_{i=1}^n(X_i-\mu)^2/\sigma^2$ follow $\chi^2_n$; substituting $\overline X$ spends one dimension and fixes the exact degrees of freedom at $n-1$.{{cite:dodge2008}} (pp. 77–78, unknown-mean normal sample)

## Statistical use — A bound, a test, and the scale that was asked for
Quality specifications that cap variability from above call for a one-sided bound rather than an equal-tail interval. On the tablet sample ($A=40.56$, $\nu=24$), $\chi^2_{24,0.05}\approx13.8484$ gives a $95\%$ upper variance bound of $40.56/13.8484\approx2.9289$ mg squared, or $1.7114$ mg for $\sigma$ — tighter on the upper side than $(1.0304,3.2707)$ because all $5\%$ error allowance sits in one tail. Two-sided tolerances bounding spread both above and below require two-tailed cutoffs.{{cite:nist_handbook2002}} (§1.3.5.8, confidence-interval formula){{cite:dodge2008}} (pp. 106–107, pivot construction and error allocation)

Keep variance and standard-deviation units aligned when checking specifications: $s^2=1.69$ mg squared corresponds to $s=1.3$ mg, and $(1.0304,3.2707)$ mg squared maps bijectively onto $(1.0151,1.8085)$ mg under square roots. Compare a standard-deviation tolerance directly with $(\sqrt{A/q_u},\sqrt{A/q_l})$, or square the tolerance before comparing with $(A/q_u,A/q_l)$; both describe the identical probability event.{{cite:nist_handbook2002}} (§1.3.5.8, interval and test relationship)

## Common misconceptions
Unbiasedness of $S^2$ holds for any independent sample with finite variance $\sigma^2$, whereas the exact $\chi^2_{n-1}$ law of $(n-1)S^2/\sigma^2$ requires normal observations. Plugging a heavy-tailed sample variance or a robust scale estimate into $\chi^2_{n-1}$ cutoffs forfeits that coverage proof. Conversely, $n=2$ genuinely yields $\chi^2_1$ under exact normality, yet one residual degree of freedom leaves $(A/q_u,A/q_l)$ extremely wide — exact finite-sample calibration does not imply high precision.{{cite:dodge2008}} (pp. 77–78, normal-variance chi-squared statistic)

Equal tail probabilities $\alpha/2$ in $\chi^2_\nu$ do not produce equal arm lengths around $s^2$ or $s$. Around $s^2=1.69$ mg squared, the tablet interval $(1.0304,3.2707)$ extends much farther upward than downward because $\chi^2_{24}$ is skewed and sits in the denominator of $A/\chi^2_{24}$.{{cite:dodge2008}} (pp. 106–107, pivot construction and error allocation)

## History
Separating the sample mean from the normal sum of squares leaves $(n-1)S^2/\sigma^2$ distributed as $\chi^2_{n-1}$ on the remaining $\nu=n-1$ residual dimensions, supplying a parameter-free reference table distinct from normal-mean inference. Neyman's repeated-sampling framework then interprets $(A/q_u,A/q_l)$ as a random procedure that covers the fixed $\sigma^2$ with probability $1-\alpha$ before sampling and realizes fixed numerical bounds once observed.{{cite:dodge2008}} (pp. 77–78, normal-variance chi-squared statistic){{cite:dodge2008}} (pp. 106–107, confidence-interval construction and interpretation)

## Assumptions and limits
Unlike sample means governed asymptotically by the central limit theorem, the sampling variance of $S^2$ depends on population kurtosis even as $n\to\infty$, making chi-squared variance intervals sensitive to heavy tails and outliers; nonnormal large-sample intervals must estimate fourth-moment spread explicitly. Serial dependence, mean-dependent variance, and coarse measurement rounding also violate the independent normal model — in particular, tied rounded readings can yield $s^2=0$, collapsing $(A/q_u,A/q_l)$ to zero and requiring an explicit rounding or censored-measurement likelihood.{{cite:dodge2008}} (p. 107, domains and limitations of confidence intervals)
