## Motivating example
Two production methods can achieve nearly identical mean output while differing markedly in consistency. A sample variance ratio $s_1^2/s_2^2$ estimates relative spread, yet small samples leave the population ratio $\sigma_1^2/\sigma_2^2$ uncertain across a wide multiplicative range; an interval reports that range directly instead of reducing comparison to a binary equal-variance test, using the exact normal-theory [$F$ pivot](variance-ratio-f-pivot.qmd).{{cite:dodge2008}} (pp. 199–200, “Fisher Distribution”)

## Definition
For independent normal samples of sizes $n_1,n_2\ge2$ with positive variances $\sigma_1^2,\sigma_2^2>0$, write $r=S_1^2/S_2^2$ (with unbiased divisors $n_1-1$ and $n_2-1$) and $\rho=\sigma_1^2/\sigma_2^2$. Because $(n_j-1)S_j^2/\sigma_j^2$ are independent $\chi^2_{n_j-1}$ variables, the scaled ratio $r/\rho$ follows the exact $F_{n_1-1,n_2-1}$ distribution; its ordered degrees of freedom belong to the numerator and denominator populations respectively and swap whenever the ratio is inverted.

## Properties — Reciprocals and coverage
If $W\sim F_{a,b}$, then $1/W\sim F_{b,a}$, so lower and upper quantiles satisfy $q_{a,b}(\alpha)=1/q_{b,a}(1-\alpha)$. Placing $r/\rho$ between $q_{n_1-1,n_2-1}(\alpha/2)$ and $q_{n_1-1,n_2-1}(1-\alpha/2)$ and solving for $\rho>0$ yields the exact $1-\alpha$ interval $(r/q_{n_1-1,n_2-1}(1-\alpha/2),\ r\,q_{n_2-1,n_1-1}(1-\alpha/2))$ by an exact equivalence of events. Both unknown variances cancel from the pivot law while the two sample sizes govern its skewness.{{cite:dodge2008}} (p. 200, ratio of chi-squared variables)

By [test–interval duality](tests-and-confidence-intervals.qmd), $\rho=1$ lies inside this equal-tail $1-\alpha$ interval if and only if the matching equal-tail level-$\alpha$ [$F$ test for equal variances](f-test-for-equal-variances.qmd) fails to reject $\sigma_1^2=\sigma_2^2$. Containing $1$ does not justify pooling variances automatically: a wide small-sample interval can include $1$ alongside large departures from equality.

## Worked example — Reading the ratio direction
Take $n_1=13$, $n_2=9$, $s_1^2=9$ and $s_2^2=4$. The estimated ratio is $2.25$. Using $(12,8)$ degrees of freedom, the 95% interval is
$$\left(\frac{2.25}{F_{12,8;0.975}},\frac{2.25}{F_{12,8;0.025}}\right)\approx(0.5358,7.9015).$$
It includes equality and ratios indicating materially greater variability in population 1. The interval for the reversed population ratio is obtained by reciprocating the endpoints in reverse order. Using the same critical values without swapping their roles would give an inconsistent comparison.{{cite:dodge2008}} (p. 200, Fisher distribution and reciprocal relationship)

**Your turn.** An interval for $\sigma_1^2/\sigma_2^2$ is $(0.5,8)$. Find the corresponding intervals for $\sigma_2^2/\sigma_1^2$ and $\sigma_1/\sigma_2$.

::: {.callout-tip collapse="true" title="Answer"}
The reversed variance ratio has interval $(1/8,1/0.5)=(0.125,2)$. The standard-deviation ratio has interval $(\sqrt{0.5},\sqrt8)\approx(0.7071,2.8284)$.
:::

### Transforming the target changes its interpretation
When both groups share measurement units, $\rho=\sigma_1^2/\sigma_2^2$ is dimensionless: rescaling all observations by $a\ne0$ multiplies both variances by $a^2$ and leaves $r$ and its interval invariant. Applying logarithms or square roots transforms the interval monotonically onto $\log\rho$ or $\sigma_1/\sigma_2$, preserving exact $1-\alpha$ coverage without preserving additive symmetry. When $n_1=n_2$, $q_{m,m}(\alpha/2)\,q_{m,m}(1-\alpha/2)=1$ makes the unrounded endpoints multiplicatively symmetric about $r$ — their product equals $r^2$ — rather than additively symmetric around $r$.{{cite:dodge2008}} (p. 200, Fisher ratio construction)

With $n_1=n_2=9$ ($8$ degrees of freedom each) and observed ratio $r=4$, $F_{8,8;0.975}$ rounds to $4.43$, and the unrounded equal-tail $95\%$ endpoints multiply to $16=4^2$, rounding to $(0.902,17.73)$ for $\sigma_1^2/\sigma_2^2$ and $(\sqrt{0.902},\sqrt{17.73})\approx(0.95,4.21)$ for $\sigma_1/\sigma_2$. Both $1$ and ratios above $17$ remain compatible with the data; when $n_1\ne n_2$, $F_{a,b;0.975}$ and $F_{b,a;0.975}$ differ, so $(0.5358,7.9015)$ on $(12,8)$ degrees of freedom no longer multiplies to $r^2$.{{cite:dodge2008}} (p. 200, Fisher distribution and reciprocal relationship)

## Statistical use — When the ratio is the scientific target
When relative precision itself is the engineering question, $(0.5358,7.9015)$ shows that population 1 could have roughly half or nearly eight times the variance of population 2 under the normal model. To check a standard-deviation tolerance such as $\sigma_1/\sigma_2\le1.5$, square the threshold to $\rho\le2.25$ and compare directly with $(0.5358,7.9015)$: because $2.25$ lies inside the interval, the equal-tail $95\%$ procedure does not rule out $\sigma_1/\sigma_2=1.5$.{{cite:nist_handbook2002}} (§1.3.5.8, interval and test relationship){{cite:dodge2008}} (pp. 106–107, confidence-interval construction and interpretation)

Choosing between the pooled [interval for a difference of means](interval-for-a-difference-of-means.qmd) and the unpooled [Welch interval](welch-interval.qmd) is a separate modelling step: pooling requires substantive confidence that $\rho$ lies near $1$, whereas a wide interval containing $1$ leaves large variance disparities plausible.

## Common misconceptions
Keep target scale and ordering explicit: $(0.5,8)$ for $\sigma_1^2/\sigma_2^2$ corresponds to $(0.125,2)$ for $\sigma_2^2/\sigma_1^2$ and $(0.7071,2.8284)$ for $\sigma_1/\sigma_2$, so misreading $(0.5,8)$ on the standard-deviation scale exaggerates relative spread, and reversing group labels without swapping $(n_1-1,n_2-1)$ applies the wrong $F$ quantiles.{{cite:dodge2008}} (p. 200, ratio of chi-squared variables)

Conversely, a small-sample interval spanning $1$ reflects low precision rather than demonstrated equality, whereas huge normal samples can exclude $1$ for variance differences too small to matter operationally; statistical precision and practical equivalence remain distinct judgments.{{cite:dodge2008}} (pp. 106–107, confidence-interval construction and interpretation)

## Assumptions and limits
Exact finite-sample coverage of the $F$ interval relies critically on normality as well as independence within and between samples: the asymptotic variance of $S_j^2$ is governed by the fourth central moment of the observations (standardized fourth central moment $3$ under normality), whereas skewness alone need not inflate observation kurtosis — for example, asymmetric $\operatorname{Bernoulli}(0.4)$ has standardized fourth central moment $7/6<3$ — so departures in observation fourth moments above or below $3$ alter the variance of $S_j^2$ and can distort nominal coverage even at large $n$. This distortion is not inevitable. For equal sample sizes $n$ and finite fourth moments, write $\kappa_j=\E[(X_j-\mu_j)^4]/\sigma_j^4$ for population $j$'s kurtosis; the leading asymptotic variance of $\log(S_1^2/S_2^2)$ is $(\kappa_1+\kappa_2-2)/n$. Thus $\kappa_1=2$ and $\kappa_2=4$ give $4/n$, the same as two normal populations, without establishing an exact finite-sample $F$ law. Under a continuous normal model with $\sigma_j^2>0$, $\Pr(S_j^2=0)=0$; an observed zero variance signals discrete measurement, coarse rounding, or censoring that requires a non-Gaussian model.{{cite:dodge2008}} (pp. 106–107, confidence-interval construction and interpretation)
