## Motivating example
Observing $X=40$ successes in $n=100$ independent Bernoulli trials gives sample proportion $\widehat p=0.40$. Pairing $\widehat p$ with a plug-in standard error and a normal quantile produces a rapid large-sample interval whose nominal $95\%$ calibration is an asymptotic property of the procedure rather than an exact finite-sample guarantee.{{cite:durrett2019}} (Thm. 3.1.3, p. 115)

## Intuition — A normal cutoff, with the standard error filled in
For fixed $p\in(0,1)$, the [central limit theorem](central-limit-theorem.qmd) (with the De Moivre–Laplace theorem as its $p=1/2$ case) makes $(\widehat p-p)/\sqrt{p(1-p)/n}$ converge in distribution to $\operatorname{N}(0,1)$ as $n\to\infty$. Because the true standard error $\sqrt{p(1-p)/n}$ depends on the unknown $p$, the Wald construction plugs in $\widehat p$ to form $(\widehat p-p)/\sqrt{\widehat p(1-\widehat p)/n}$, an *asymptotic* [pivot](pivot.qmd) whose normal reference holds in the large-$n$ limit for $0<p<1$, with coverage evaluated across repeated samples before data arrive.{{cite:durrett2019}} (Thm. 3.1.3, p. 115){{cite:siegrist2022_normal_distribution}} (§5.6, standard normal density)

## Definition — Plug-in standard error
For $X\sim\operatorname{Bin}(n,p)$ and $\widehat p=X/n$, the nominal $95\%$ Wald interval for $p$ is
$$
\widehat p\pm 1.96\sqrt{\frac{\widehat p(1-\widehat p)}{n}},
$$
where $1.96$ is the $0.975$ quantile of $\operatorname{N}(0,1)$ to two decimal places (more generally $z_{1-\alpha/2}$ at level $1-\alpha$). At $p=1/2$, the true standard error is $1/(2\sqrt n)$ and $(\widehat p-1/2)/(1/(2\sqrt n))$ is the exact De Moivre–Laplace standardization; replacing $p(1-p)$ by $\widehat p(1-\widehat p)$ is an additional plug-in approximation justified asymptotically when $n\to\infty$ at fixed $p\in(0,1)$, not a finite-sample identity.{{cite:durrett2019}} (Thm. 3.1.3, p. 115){{cite:siegrist2022_normal_distribution}} (§5.6, standard normal density)

At boundary outcomes $\widehat p=0$ or $\widehat p=1$, the plug-in standard error $\sqrt{\widehat p(1-\widehat p)/n}$ equals $0$, collapsing the interval to the degenerate point $0$ or $1$ despite finite-sample uncertainty.

## Worked example — Forty successes in a hundred
Take $X=40$ and $n=100$, so $\widehat p=0.40$. The estimated variance is $0.40\times 0.60/100=0.0024$, and the standard error is $\sqrt{0.0024}=0.0490$ to four decimal places. The half-width is $1.96\times 0.0490$, which equals $0.096$ to three decimal places. The interval is $(0.304,\ 0.496)$.

For comparison, a fair coin with $n=100$ and $\widehat p=0.50$ has plugged-in standard error $0.05$ and half-width $1.96\times 0.05=0.098$, so the interval is $(0.402,\ 0.598)$. Here the plug-in standard error equals the true standard error at $p=1/2$.{{cite:durrett2019}} (Thm. 3.1.3, p. 115)

**Your turn.** With $n=100$ and $X=0$, compute the Wald interval. Then compute it for $X=10$.

::: {.callout-tip collapse="true" title="Answer"}
At $X=0$, $\widehat p=0$ and the standard error is $0$, so the interval is the point $0$. At $X=10$, $\widehat p=0.10$ and the variance estimate is $0.10\times 0.90/100=0.0009$, so the standard error is $0.03$. The half-width is $1.96\times 0.03=0.0588$, and the interval is $(0.0412,\ 0.1588)$.
:::

## Connections — Approximate intervals and their neighbours
The binomial Wald formula is a prototype of [large-sample intervals](large-sample-intervals.qmd) built by pairing an asymptotically [normal](normal-distribution.qmd) estimator with a plug-in standard error, and it inverts the plug-in [Wald test](wald-test.qmd) via [test–interval duality](tests-and-confidence-intervals.qmd). Because plug-in calibration degrades when $n$ is small or $p$ approaches $0$ or $1$, see [interval for a proportion](interval-for-a-proportion.qmd) for the Wilson score alternative that retains $p$ inside $\sqrt{p(1-p)/n}$ before inverting.{{cite:durrett2019}} (Thm. 3.1.3, p. 115){{cite:siegrist2022_normal_distribution}} (§5.6, standard normal density)
