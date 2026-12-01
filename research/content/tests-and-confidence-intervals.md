## Motivating example
Suppose a manufacturer tests whether a process mean equals one specified target $\mu_0$ and then asks which nearby targets remain compatible with the same sample. Collecting every candidate $\mu_0$ that the level-$\alpha$ test does not reject produces a confidence set with coverage at least $1-\alpha$ — an interval such as the [confidence interval](confidence-interval.qmd) in the Student $t$ example, though general acceptance sets can invert to disconnected regions — adding direction and precision to the single binary decision whenever both calculations share the identical model, error level, variance estimator, and tail convention. Coverage equals $1-\alpha$ when the tests have exact size $\alpha$ at every null, as in the continuous Student example.{{cite:nist_handbook2002}} (§1.3.5.2, confidence limits and the one-sample test)

## Definition — Invert the acceptance sets
For each parameter value $\theta_0\in\Theta$, let $A(\theta_0)$ be the acceptance (nonrejection) region of a level-$\alpha$ test of $H_0:\theta=\theta_0$. Define the inverted confidence set on sample $x$ by
$$C(x)=\{\theta_0\in\Theta:x\in A(\theta_0)\}.$$
For any fixed true $\theta\in\Theta$, the set-membership equivalence $\{\theta\in C(X)\}=\{X\in A(\theta)\}$ gives immediately
$$\Pr_\theta\{\theta\in C(X)\}=1-\Pr_\theta\{X\notin A(\theta)\}\ge1-\alpha.$$
That single identity establishes coverage whether $C(X)$ is an interval, a union of disjoint sets, or a multivariate region: exact-size tests ($\Pr_\theta\{X\notin A(\theta)\}=\alpha$) invert to exact $1-\alpha$ confidence sets, and conservative tests invert to conservative sets.{{cite:openintro2019}} (§5.2, confidence level; §5.3, significance level)

Accordingly, $C(x)$ is the set of null hypotheses compatible with data $x$ under the chosen family of tests; it assigns no probability distribution over $\theta$, because in repeated sampling $C(X)$ varies while $\theta$ remains fixed.{{cite:nist_handbook2002}} (§1.3.5.2, confidence coefficient)

## Properties — A direct calculation with a pivot
For $n\ge2$ independent $\operatorname{N}(\mu,\sigma^2)$ observations with $\sigma^2>0$, write $\mathrm{SE}=s/\sqrt n$ and $c=t_{n-1;1-\alpha/2}$. The two-sided level-$\alpha$ Student test of $H_0:\mu=\mu_0$ rejects when $|\bar x-\mu_0|/\mathrm{SE}>c$; its nonrejection condition
$$-c\mathrm{SE}\le\bar x-\mu_0\le c\mathrm{SE}$$
rearranges to $\bar x-c\mathrm{SE}\le\mu_0\le\bar x+c\mathrm{SE}$, recovering the closed [one-sample $t$ interval](one-sample-t-pivot.qmd). Boundary ties carry probability zero under continuous normal sampling, and matching strict rejection ($>$) with closed interval endpoints ($\le$) keeps algebraic agreement exact on every sample.{{cite:nist_handbook2002}} (§1.3.5.2, test statistic and critical region)

Testing $H_0:\mu=\mu_0$ against the one-sided upper alternative $\mu>\mu_0$ rejects when $(\bar x-\mu_0)/\mathrm{SE}>t_{n-1;1-\alpha}$, whose nonrejection condition $\mu_0\ge\bar x-t_{n-1;1-\alpha}\mathrm{SE}$ inverts to the one-sided lower confidence ray $[\bar x-t_{n-1;1-\alpha}\mathrm{SE},\infty)$. A two-sided $95\%$ interval inverts a two-sided $5\%$ test, not a one-sided $5\%$ test, because the two families allocate $\alpha$ differently across tails.{{cite:openintro2019}} (§7.1, “One-sample means with the t-distribution”)

## Worked example — One dataset, several null values
Suppose $n=16$, $\bar x=12$ and $s=4$. Then $\mathrm{SE}=1$ and the $95\%$ Student interval, using $t_{15;0.975}\approx2.13145$, is approximately $[9.86855,14.13145]$. The null $\mu_0=10$ yields $t=2$ and two-sided $p\approx0.06395$, so it is not rejected. The null $\mu_0=9$ yields $t=3$ and $p\approx0.00897$, so it is rejected. The interval and the corresponding tests agree by construction.

For a one-sided upper test against $\mu>10$, the same $t=2$ has $p\approx0.03197$. The $95\%$ lower confidence bound is $12-t_{15;0.95}\approx10.24695$, which lies above $10$. Rejecting that one-sided null while the two-sided interval contains $10$ is consistent: these are different tail allocations.{{cite:nist_handbook2002}} (§1.3.5.2, one- and two-sided alternatives)

**Your turn.** A two-sided $95\%$ interval obtained by inverting a test is $[2.1,4.7]$. State the decisions for null values $2$, $3$ and $5$. Does this interval alone give a posterior probability that the parameter exceeds $3$?

::: {.callout-tip collapse="true" title="Answer"}
The matching two-sided tests reject $2$ and $5$ and do not reject $3$. The confidence interval gives no posterior probability for the event that the parameter exceeds $3$. Such a probability needs a probability model for the unknown parameter, as in Bayesian inference.
:::

## Assumptions and limits — Matching procedures matters
Duality holds only between a confidence set and the exact test family it inverts. For a binomial proportion, a plug-in [Wald interval](wald-interval.qmd) inverts the [Wald test](wald-test.qmd), whereas a score test using the null standard error $\sqrt{p_0(1-p_0)/n}$ inverts to the Wilson score [interval for a proportion](interval-for-a-proportion.qmd), and equal-tail exact binomial tests invert to the Clopper–Pearson interval; pairing a Wald interval with a score test at nominal levels $0.95$ and $0.05$ can produce contradictory boundary decisions because their standard errors differ.

Likewise, nonrejection of $\theta_0$ never proves $\theta=\theta_0$: a wide interval can contain both zero and substantively large effects, while a huge sample can yield a narrow interval excluding zero that contains only practically negligible effects. Compare the full interval against a domain-specific tolerance rather than reading off sign or inclusion alone.{{cite:openintro2019}} (§5.3, practical versus statistical significance)

## Connections
When acceptance regions come from a [pivot](pivot.qmd) $T(X,\theta_0)$, test evaluation fixes $\theta_0$ and checks where $T(x,\theta_0)$ falls in the reference distribution, whereas interval construction fixes $x$ and solves for all $\theta_0$ keeping $T(x,\theta_0)$ inside the acceptance cutoffs. The same inversion links regression [$t$ pivots](studentised-coefficient-pivot.qmd) to coefficient intervals and [$F$ variance-ratio tests](f-test-for-equal-variances.qmd) to [variance-ratio intervals](interval-for-a-ratio-of-variances.qmd), while [Bayesian credible intervals](bayesian-credible-interval.qmd) summarize posterior probability rather than inverted frequentist acceptance sets.{{cite:nist_handbook2002}} (§1.3.5.2, one- and two-sided alternatives){{cite:openintro2019}} (§5.2, confidence level; §5.3, significance level)

## Common misconceptions
Two intervals can yield the identical binary decision at $\theta_0$ while carrying opposite scientific implications: one narrow interval just missing $\theta_0$ indicates a precisely estimated tiny departure, whereas a wide interval missing $\theta_0$ leaves moderate and large departures unsettled. Reporting $[l,u]$ preserves the distance from every candidate value rather than collapsing data to a single threshold check.{{cite:openintro2019}} (§5.3, practical versus statistical significance)

Nor does a confidence set by itself determine a posterior distribution over $\theta$: inversion summarizes which $\theta_0$ values pass the chosen frequentist tests on $x$, whereas computing a posterior probability $\Pr(\theta>c\mid X=x)$ additionally requires specifying a prior distribution and full probability model for $\theta$.{{cite:nist_handbook2002}} (§1.3.5.2, confidence coefficient)

## History
Acceptance-set inversion expresses Neyman's confidence construction as the exact set-theoretic dual of Neyman–Pearson hypothesis testing: once a family of level-$\alpha$ acceptance sets $\{A(\theta_0):\theta_0\in\Theta\}$ is fixed, $\{X\in A(\theta)\}$ and $\{\theta\in C(X)\}$ are two notations for one random event. Changing the tail allocation, test statistic, or nuisance-variance estimator changes $\{A(\theta_0)\}$ and therefore changes $C(X)$; the Student $t$ interval for a normal mean is the canonical parametric instance of that correspondence.{{cite:nist_handbook2002}} (§1.3.5.2, one- and two-sided alternatives){{cite:openintro2019}} (§5.3, practical versus statistical significance)
