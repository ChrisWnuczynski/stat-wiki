## Motivating example
Two measurement devices can agree closely in average reading while differing substantially in precision. Comparing their variability calls for a [confidence interval](interval-for-a-ratio-of-variances.qmd) or [hypothesis test](f-test-for-equal-variances.qmd) for the population variance ratio $\rho=\sigma_1^2/\sigma_2^2$. Although the raw sample ratio $S_1^2/S_2^2$ still depends on $\rho$, dividing it by $\rho$ cancels both unknown population scales under independent normal sampling and yields an exact parameter-free [pivot](pivot.qmd), without assuming $\sigma_1^2=\sigma_2^2$.{{cite:siegrist2022_normals}} (§6.08, “Ratios of Sample Variances”) Its reference $F$ law is also called the Fisher distribution.{{cite:dodge2008}} (p. 199, Fisher Distribution)

## Key results — Why both degrees of freedom lose one
Let $X_{1,1},\ldots,X_{1,n_1}\sim\operatorname{N}(\mu_1,\sigma_1^2)$ and $X_{2,1},\ldots,X_{2,n_2}\sim\operatorname{N}(\mu_2,\sigma_2^2)$ be independent normal samples of sizes $n_1,n_2\ge2$ with unknown means $\mu_1,\mu_2\in\mathbb R$ and positive variances $\sigma_1^2,\sigma_2^2>0$. Define the unbiased sample variances $S_i^2=(n_i-1)^{-1}\sum_{j=1}^{n_i}(X_{i,j}-\overline X_i)^2$ for $i\in\{1,2\}$, and put $\rho=\sigma_1^2/\sigma_2^2>0$. Then the variance-ratio pivot satisfies
$$
Q=\frac{S_1^2/S_2^2}{\rho}=\frac{S_1^2/\sigma_1^2}{S_2^2/\sigma_2^2}\sim F_{n_1-1,n_2-1}.
$$
An [$F$ variable](f-distribution.qmd) on $(j,k)$ degrees of freedom is $(U/j)/(V/k)$ for independent chi-squared variables $U\sim\chi^2_j$ and $V\sim\chi^2_k$. If the population means $\mu_1,\mu_2$ were known, centring around $\mu_i$ with divisors $n_1$ and $n_2$ would retain all $n_i$ squared normal coordinates and produce an $F_{n_1,n_2}$ law; estimating each unknown mean by $\overline X_i$ imposes one linear constraint per sample and reduces the degrees of freedom to $(n_1-1,n_2-1)$.{{cite:siegrist2022_normals}} (§6.08, “Ratios of Sample Variances”)

Two misconceptions often surround $Q$. First, $Q$ is a pivot rather than a [statistic](statistic.qmd): $\rho$ sits in its denominator, so $Q$ can be evaluated from data alone only under a specific null value such as $\rho=1$. Second, even though $\E(S_i^2/\sigma_i^2)=1$ in both numerator and denominator, nonlinear division means $Q$ does not have expectation one: for denominator degrees of freedom $k=n_2-1>2$, $\E(Q)=k/(k-2)>1$ (and $\E(Q)=\infty$ for $k\le2$). Exact calibration of a pivot requires a known parameter-free distribution, not expectation one.{{cite:siegrist2022_normals}} (§6.08, “Ratios of Sample Variances”)

## Proof
Standardise one normal sample to independent $Z_j\sim N(0,1)$. Choose an orthogonal coordinate system whose first direction is $\mathbf1/\sqrt n$. Rotational invariance of the joint standard normal density gives independent standard normal coordinates in this basis.{{cite:rasmussen_williams2006}} (§A.2, pp. 200–201) The first coordinate is $\sqrt n\overline Z$; the sum of squares of the other $n-1$ coordinates is $\sum_j(Z_j-\overline Z)^2$. Hence $(n-1)S^2/\sigma^2$ is chi-square with $n-1$ degrees of freedom and independent of the sample mean. Applying this construction separately to the two independent samples gives independent chi-square residual sums. Their scaled ratio is precisely $Q$, proving its $F$ law.{{cite:siegrist2022_normals}} (§6.08, “The Sample Variance”; “Ratios of Sample Variances”)

## Generalizations — Invert the pivot for an interval
Write $r=S_1^2/S_2^2$ and let $q_u$ denote the lower-tail $u$ quantile of $F_{n_1-1,n_2-1}$. Because $r>0$ and $\rho>0$ with probability one under continuous normal sampling, the central event $q_{\alpha/2}\le r/\rho\le q_{1-\alpha/2}$ inverts to the exact $1-\alpha$ [interval for a ratio of variances](interval-for-a-ratio-of-variances.qmd):
$$
\frac{r}{q_{1-\alpha/2}}\le\rho\le\frac{r}{q_{\alpha/2}}.
$$
Dividing $q_{\alpha/2}\le r/\rho\le q_{1-\alpha/2}$ by $r>0$ preserves order on $1/\rho$, and taking reciprocals on $(0,\infty)$ reverses the inequality direction, placing the upper quantile $q_{1-\alpha/2}$ in the lower endpoint and $q_{\alpha/2}$ in the upper endpoint; because $1/Q\sim F_{n_2-1,n_1-1}$, swapping the two populations replaces $r$ by $1/r$ and swaps $(n_1-1,n_2-1)$ to $(n_2-1,n_1-1)$ so the inverted endpoints reciprocate cleanly. Unlike mean pivots protected asymptotically by the central limit theorem, the asymptotic variance of $S_i^2$ depends on the fourth central moment of the observations, so nonnormal observation kurtosis can distort nominal $F_{n_1-1,n_2-1}$ coverage even in large samples. Such distortion is not inevitable: the two populations' contributions to the asymptotic variance of the log variance ratio can offset each other. Exact finite-sample $F$ calibration still relies on the independent normal model.{{cite:siegrist2022_normals}} (§6.08, “The One Sample Model”; “Ratios of Sample Variances”)

## Worked example
With nine observations per device and observed variance ratio four, the pivot has eight degrees of freedom in both positions. Its $0.025$ and $0.975$ quantiles are $0.225568$ and $4.433260$. A $95\%$ interval for the population variance ratio is therefore $(0.902271,17.733040)$. The point estimate four is compatible with equality at this level, and the wide interval shows the limited precision of small samples.

For equal numerator and denominator degrees of freedom, the reciprocal $1/Q$ has the same $F_{8,8}$ distribution as $Q$. Continuity therefore places the median of $Q$ exactly at one, even though its arithmetic mean at eight denominator degrees of freedom is $8/6=4/3$: right-skewness of the reciprocal chi-squared denominator pulls the mean above one while leaving multiplicative symmetry about one intact.{{cite:siegrist2022_normals}} (§6.08, “Ratios of Sample Variances”)

**Your turn.** Reverse the devices in the example. What happens to the interval and degrees of freedom?

::: {.callout-tip collapse="true" title="Answer"}
The sample ratio becomes $1/4$ and the interval becomes $(1/17.733040,1/0.902271)$, approximately $(0.056392,1.108315)$. The degrees of freedom remain $(8,8)$; with unequal sample sizes their order would swap.
:::
