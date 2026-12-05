## Lead context
It expresses uncertainty about an unknown parameter through the long-run calibration of a repeatable sampling rule: the stated confidence level is the proportion of repeated samples on which that rule covers the fixed parameter under its assumed model.{{cite:neyman1937}} (pp. 347–350, 378–379) {{cite:nist_mean_limits2002}} (§1.3.5.2)

## Motivating example
Suppose a factory weighs a random sample of tablets to estimate their production mean. A sample mean gives a single point estimate; a confidence interval pairs lower and upper limits that reflect sampling variation. Reporting the numerical limits without the assumed probability model and nominal confidence level leaves the interval uninterpretable, because a pair of numbers by itself carries no coverage guarantee.{{cite:nist_mean_limits2002}} (§1.3.5.2)

## Intuition
Imagine drawing a fresh sample and computing its interval repeatedly from the same population. The random endpoints move from sample to sample while the population mean stays fixed. Under its model assumptions, a $95\%$ procedure includes that fixed parameter in $95\%$ of repetitions. In the forty-sample $\operatorname{N}(10,1)$ simulation, thirty-eight of the forty $95\%$ $t$ intervals cross $\mu=10$ and two miss it; once a single sample is observed, its realized interval either contains the mean or misses it.{{cite:neyman1937}} (pp. 347–350) {{cite:nist_mean_limits2002}} (§1.3.5.2)

## Definition
In the formal coverage equation, $1-\alpha$ with $0<\alpha<1$ is chosen before examining the data, $L$ and $U$ are statistics defining the random lower and upper endpoints, and $\mathbb P_\theta$ denotes probability under parameter value $\theta$. Equality for every $\theta$ defines *exact* coverage. A procedure is *conservative* at nominal level $1-\alpha$ when $\mathbb P_\theta(L<\theta<U)\ge1-\alpha$ for all $\theta$, a distinction required for discrete models whose attainable coverage probabilities jump across $\theta$. Once data are observed, the realized values $l$ and $u$ are fixed numbers.{{cite:neyman1937}} (pp. 347–350, 378–379) {{cite:nist_mean_limits2002}} (§1.3.5.2)

Many exact intervals come from inverting a [pivot](pivot.qmd): a random quantity formed from the data and a candidate parameter whose distribution under $\mathbb P_\theta$ is completely known and free of unknown parameters. Placing the pivot between fixed quantiles of that reference law and solving the inequalities for $\theta$ produces the interval. For a normal mean with unknown variance, replacing $\sigma$ by the sample standard deviation turns the standardized mean into an exact Student $t$ pivot.{{cite:siegrist2022_normals}} (§6.08, “The T Variable”) {{cite:nist_mean_limits2002}} (§1.3.5.2)

## Properties
For $n\ge2$ independent $\operatorname{N}(\mu,\sigma^2)$ observations with $\sigma^2>0$, inverting the [one-sample $t$ pivot](one-sample-t-pivot.qmd) gives the exact $1-\alpha$ interval $\overline X\pm t_{n-1;1-\alpha/2}s/\sqrt n$ for $\mu$, where $\overline X$ is the sample mean, $s^2$ uses divisor $n-1$, and $t_{m;q}$ is the $q$ quantile of Student's $t$ distribution on $m$ degrees of freedom. Exact finite-sample coverage depends on normal sampling, which makes $\overline X$ and $s^2$ independent.{{cite:siegrist2022_normals}} (§6.08, “The T Variable”) {{cite:nist_mean_limits2002}} (§1.3.5.2)

The [two-sample $t$ pivot](two-sample-t-pivot.qmd) compares means of independent normal samples of sizes $n_1,n_2\ge2$ sharing a common variance $\sigma^2>0$, combining residual variation through the [pooled variance](pooled-variance.qmd) on $n_1+n_2-2$ degrees of freedom. The [variance-ratio $F$ pivot](variance-ratio-f-pivot.qmd) compares sample variances from independent normal populations on $(n_1-1,n_2-1)$ degrees of freedom without requiring equal population variances. Each exact distribution holds only under the normal-sampling conditions stated with its formula.{{cite:siegrist2022_normals}} (§6.08, “The Two Sample Model”; “Ratios of Sample Variances”)

In fixed-design simple linear regression with $n\ge3$, at least two distinct predictor values, and independent $\operatorname{N}(0,\sigma^2)$ errors ($\sigma^2>0$), the [slope $t$ pivot](slope-t-pivot.qmd) standardizes $\widehat\beta_1-\beta_1$ by the residual-based slope standard error on $n-2$ degrees of freedom. Inverting it yields an exact $1-\alpha$ interval for $\beta_1$, and a two-sided level-$\alpha$ $t$ test rejects a null slope exactly when that value lies outside the interval, just as for the one-sample normal mean.{{cite:fox2016_regression}} (Ch. 6, §6.1.3, pp. 111–112) {{cite:nist_mean_limits2002}} (§1.3.5.2)

::: {.callout-note collapse="true" title="Proof"}
::: {.proof}
**Coverage and one sample.** Under independent $\operatorname{N}(\mu,\sigma^2)$ sampling, $Z=(\overline X-\mu)/(\sigma/\sqrt n)\sim\operatorname{N}(0,1)$ and $V=(n-1)s^2/\sigma^2\sim\chi^2_{n-1}$ are independent, so $T=Z/\sqrt{V/(n-1)}=(\overline X-\mu)/(s/\sqrt n)\sim t_{n-1}$. Because $-t_{n-1;1-\alpha/2}\le T\le t_{n-1;1-\alpha/2}$ rearranges to $\overline X-t_{n-1;1-\alpha/2}s/\sqrt n\le\mu\le\overline X+t_{n-1;1-\alpha/2}s/\sqrt n$, the interval covers $\mu$ with exact probability $1-\alpha$.{{cite:siegrist2022_normals}} (§6.08, “The T Variable”) {{cite:nist_mean_limits2002}} (§1.3.5.2)

**Two samples and variance ratio.** Under the common-variance two-sample normal model, the standardized difference of sample means is standard normal and independent of the two scaled residual sums of squares, which follow independent $\chi^2_{n_1-1}$ and $\chi^2_{n_2-1}$ laws. Their sum is $\chi^2_{n_1+n_2-2}$, giving the pooled $t_{n_1+n_2-2}$ pivot. Without assuming equal variances, dividing each sample's scaled chi-squared residual sum by its degrees of freedom and taking the ratio yields the exact $F_{n_1-1,n_2-1}$ pivot.{{cite:siegrist2022_normals}} (§6.08, “The Two Sample Model”; “Ratios of Sample Variances”)

**Regression slope.** Let $S_{xx}=\sum_i(x_i-\overline x)^2>0$ for fixed predictors $x_i$. Then $\widehat\beta_1-\beta_1=\sum_i(x_i-\overline x)\varepsilon_i/S_{xx}$, so $Z=(\widehat\beta_1-\beta_1)/(\sigma/\sqrt{S_{xx}})\sim\operatorname{N}(0,1)$. Orthogonal projection of the Gaussian error vector onto the span of the intercept and centred predictor leaves an independent residual vector with $V=\mathrm{RSS}/\sigma^2\sim\chi^2_{n-2}$. With $S^2=\mathrm{RSS}/(n-2)$ and $S_1=S/\sqrt{S_{xx}}$, the ratio $Z/\sqrt{V/(n-2)}$ follows $t_{n-2}$; inverting its central event yields both the slope interval and the two-sided test equivalence.{{cite:fox2016_regression}} (Ch. 6, §6.1.3, pp. 111–112)
:::
:::

## Statistical use
Specify the estimand and sampling design before choosing an interval formula, and verify whether the data-generating process justifies exact or only approximate calibration. Raising $1-\alpha$ increases the critical quantile and widens the interval on the same sample; larger $n$ typically shrinks the standard error, whereas larger observed $s$ widens a Student $t$ interval. Always report the target parameter, measurement units, nominal level, and method together.{{cite:nist_mean_limits2002}} (§1.3.5.2)

Different targets require distinct pivots: an [interval for a normal variance](interval-for-a-normal-variance.qmd) inverts skewed chi-squared quantiles, whereas an [interval for a difference of means](interval-for-a-difference-of-means.qmd) uses the pooled $t$ law when equal variance is credible and the approximate [Welch interval](welch-interval.qmd) otherwise. The [interval-coverage laboratory](../labs/ci-coverage.qmd) simulates repeated samples directly so long-run coverage can be inspected across designs.{{cite:siegrist2022_normals}} (§6.08, “The Two Sample Model”) {{cite:nist_mean_limits2002}} (§1.3.5.2)

## Worked example
Suppose twenty independent repetitions each produce a 95% confidence interval by a correctly calibrated procedure. If $C_j$ is one when repetition $j$ covers the true parameter and zero otherwise, then $\E\sum_{j=1}^{20}C_j=20(0.95)=19$. The realized count need not equal 19: under independence, the probability that *all* twenty intervals cover is $0.95^{20}\approx0.3585$, so observing two misses in one twenty-sample run does not contradict 95% calibration.{{cite:neyman1937}} (pp. 347–350, 378–379) {{cite:nist_mean_limits2002}} (§1.3.5.2)

**Your turn.** If the same independent 95% procedure is repeated ten times, what is the expected number of intervals that cover, and what is the probability that all ten cover?

::: {.callout-tip collapse="true" title="Answer"}
The expected count is $10(0.95)=9.5$. Under independence, the probability that all ten cover is $0.95^{10}\approx0.5987$. An expected count need not be an integer.
:::

## Common misconceptions
Once $(l,u)$ is computed from a sample, a frequentist $95\%$ confidence claim does not assign probability $0.95$ to the fixed parameter lying inside $(l,u)$; probability attaches to the random endpoints $(L,U)$ prior to sampling. Nor does a $95\%$ interval for $\mu$ contain $95\%$ of future individual observations, which is the role of a [prediction interval](prediction-interval.qmd). Finally, a narrow interval is informative only if its [coverage](coverage.qmd) remains calibrated under the data-generating model.{{cite:neyman1937}} (pp. 347–350, 378–379) {{cite:nist_mean_limits2002}} (§1.3.5.2)

## Assumptions and limits
Exact finite-sample coverage for the $t$, chi-squared, and $F$ intervals rests on independent normal observations together with any variance restrictions assumed by the pivot. Serial dependence, pronounced skewness in small samples, or heteroscedasticity in a pooled two-sample $t$ interval can push true coverage away from $1-\alpha$. Asymptotic plug-in rules such as the [Wald interval](wald-interval.qmd) and other [large-sample intervals](large-sample-intervals.qmd), as well as [bootstrap](bootstrap.qmd) intervals, achieve $1-\alpha$ only approximately and require separate finite-sample checks.{{cite:siegrist2022_normals}} (§6.08, “The One Sample Model”; “The Two Sample Model”) {{cite:nist_mean_limits2002}} (§1.3.5.2)

## Connections
A [standard error](standard-error.qmd) estimates the sampling spread of an estimator and sets the scale of symmetric mean and regression intervals. An exact or asymptotic [pivot](pivot.qmd) supplies the reference quantiles, while [inverting acceptance regions](tests-and-confidence-intervals.qmd) links confidence sets directly to hypothesis tests. A [Bayesian credible interval](bayesian-credible-interval.qmd) instead conditions on the observed data under an explicit prior and likelihood to assign posterior probability to parameter subsets.{{cite:neyman1937}} (pp. 347–350, 378–379) {{cite:nist_mean_limits2002}} (§1.3.5.2)

## History
Jerzy Neyman's 1937 memoir formulated interval estimation from repeated-sampling probability, contrasting a single point estimate with random lower and upper functions of the sample calibrated to cover an unknown constant parameter at a prescribed long-run rate $1-\alpha$.{{cite:neyman1937}} (pp. 333–334, 346–350)

Neyman also analysed one-sided bounds and optimality criteria comparing interval length among procedures sharing the same coverage level, emphasising throughout that randomness resides in the sample-dependent limits rather than in the fixed parameter. Applying that coverage criterion to Student's 1908 small-sample ratio yields the modern normal-mean $t$ interval.{{cite:neyman1937}} (pp. 370–379) {{cite:nist_mean_limits2002}} (§1.3.5.2)
