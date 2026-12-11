---
title: "Mood's median test"
subtitle: "Distribution-free k-sample test of equal medians via dichotomization at the pooled sample median"
date: "2026-12-12"
categories: [Statistical inference]
summary: "Definition of two-sample and k-sample Mood's median test via a 2 by k contingency table at the grand median, exact hypergeometric and multivariate hypergeometric null distributions, asymptotic chi-squared statistic, Pitman asymptotic relative efficiency under normal, Laplace, and Cauchy laws, worked k = 3 example, assumptions/limits, connections, and exercises."
---

## Lead context

Mood's median test is a distribution-free hypothesis test for comparing the medians of two or more independent samples. It pools all observations to find the grand sample median, counts how many observations in each group fall strictly above versus at or below that threshold, and tests whether those proportions are homogeneous across groups using a two-by-k contingency table.

Because the test reduces every numerical observation to a single binary indicator—above or not above the grand median—it requires no parametric distributional assumptions, remains invariant under any strictly increasing transformation, and resists arbitrarily extreme outliers. In two samples its exact conditional null distribution is hypergeometric (making it identical to Fisher's exact test on the dichotomized counts), and in general k-sample designs its large-sample statistic follows a chi-squared distribution with k minus one degrees of freedom.

That extreme simplicity carries a steep efficiency cost on light- and moderate-tailed data: under normality, Mood's median test has Pitman asymptotic relative efficiency of only two over pi (about sixty-four percent) relative to the t-test or one-way ANOVA F-test, well below the Wilcoxon rank-sum and Kruskal–Wallis rank tests. Conversely, on sharply peaked or very heavy-tailed distributions such as the Laplace or Cauchy families, the median test overtakes both parametric and rank-sum competitors.

## Definition — Two-sample and $k$-sample Mood's median test

Suppose we observe $k \ge 2$ independent samples $X_{i1}, X_{i2}, \dots, X_{i n_i}$ ($i = 1, \dots, k$) with total sample size $N = \sum_{i=1}^k n_i$. Let $\tilde{M}$ denote the **grand (pooled) sample median** of all $N$ observations combined.

Dichotomize every observation relative to $\tilde{M}$ to form a $2 \times k$ [contingency table](contingency-tables.qmd):

- $A_i = \#\{j : X_{ij} > \tilde{M}\}$, the number of observations in group $i$ strictly above $\tilde{M}$, with row total $A = \sum_{i=1}^k A_i$;
- $B_i = n_i - A_i = \#\{j : X_{ij} \le \tilde{M}\}$, the number of observations in group $i$ at or below $\tilde{M}$, with row total $B = N - A$.

(Placing observations tied at $\tilde{M}$ into the $\le \tilde{M}$ row is the standard convention; alternative implementations assign ties to the upper row or omit tied values before tabulating.)

Under the null hypothesis $H_0$ that all $k$ populations share a common continuous distribution (and in particular share a common median $m$), all $N$ observations are exchangeable. Conditioning on the column totals $(n_1, \dots, n_k)$ and the row totals $(A, B)$, the vector of upper counts $(A_1, \dots, A_k)$ follows a **multivariate hypergeometric distribution**:

$$\mathbb{P}(A_1 = a_1, \dots, A_k = a_k \mid A, B, n_1, \dots, n_k) = \frac{\prod_{i=1}^k \binom{n_i}{a_i}}{\binom{N}{A}}.$$

For $k = 2$, $A_1$ follows the exact [hypergeometric distribution](hypergeometric-distribution.qmd) with population size $N$, $A$ successes, and $n_1$ draws, so the exact two-sample Mood's median test coincides with Fisher's exact test on the $2 \times 2$ table.

For general $k \ge 2$ and moderate-to-large samples, Pearson's chi-squared statistic on the $2 \times k$ table is {{cite:mood1954}} {{cite:andrews1954}}

$$\chi^2_M = \sum_{i=1}^k \left[\frac{(A_i - E_{A,i})^2}{E_{A,i}} + \frac{(B_i - E_{B,i})^2}{E_{B,i}}\right] = \frac{N^2}{A(N - A)} \sum_{i=1}^k \frac{\left(A_i - n_i \frac{A}{N}\right)^2}{n_i},$$

where $E_{A,i} = n_i A / N$ and $E_{B,i} = n_i B / N$. When $N$ is even and no observation equals $\tilde{M}$, we have $A = B = N/2$ and the formula simplifies to

$$\chi^2_M = 4 \sum_{i=1}^k \frac{(A_i - n_i / 2)^2}{n_i}.$$

Under $H_0$, as $\min_i n_i \to \infty$ with $n_i / N \to \lambda_i > 0$, $\chi^2_M$ converges in distribution to a [chi-squared distribution](chi-squared-distribution.qmd) with $k - 1$ degrees of freedom, $\chi^2_{k-1}$ {{cite:andrews1954}}.

## Properties — Exact null law, Pitman efficiency, and robustness

### Exact small-sample moments and invariance

Because $(A_1, \dots, A_k)$ is multivariate hypergeometric under $H_0$, each group count satisfies

$$\E[A_i \mid A] = n_i \frac{A}{N}, \qquad \operatorname{Var}(A_i \mid A) = n_i \frac{A(N - A)}{N^2} \frac{N - n_i}{N - 1}.$$

The statistic depends only on whether each observation exceeds $\tilde{M}$, so Mood's median test is strictly invariant under any strictly increasing transformation $g(x)$ (such as logarithms or power transforms) and remains well-defined even when extreme observations are right- or left-censored, provided censoring occurs away from $\tilde{M}$.

### Pitman asymptotic relative efficiency

Consider a location-shift model $F_i(x) = F(x - \theta_i)$ with common density $f$ that is positive and continuous at its median $m$ and has finite variance $\sigma^2$. Against local shift alternatives, both Mood {{cite:mood1954}} (for $k = 2$) and Andrews {{cite:andrews1954}} (for general $k \ge 2$) proved that the **Pitman asymptotic relative efficiency (ARE)** of Mood's median test relative to the classical two-sample $t$-test or one-way ANOVA $F$-test is

$$\mathrm{ARE}(\text{Mood}, F) = 4 \sigma^2 f(m)^2.$$

Evaluating this formula across canonical families explains why the test's reputation is so sharply polarized:

- **Normal distribution** $\mathcal{N}(0, \sigma^2)$: $f(0) = 1/(\sqrt{2\pi}\,\sigma)$, giving $\mathrm{ARE}(\text{Mood}, F) = 2/\pi \approx 0.6366$ {{cite:mood1954}} {{cite:andrews1954}}. By contrast, the [Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) and Kruskal–Wallis test {{cite:kruskal_wallis1952}} achieve $\mathrm{ARE} = 3/\pi \approx 0.9549$ under normality and never fall below $0.864$ for any continuous distribution {{cite:hodges_lehmann1956}}.
- **Laplace (double exponential) distribution** $f(x) = \frac{1}{2b} e^{-|x|/b}$: $\sigma^2 = 2b^2$ and $f(0) = 1/(2b)$, giving $\mathrm{ARE}(\text{Mood}, F) = 4(2b^2)(1/(4b^2)) = 2$—twice the asymptotic efficiency of the $t$- or $F$-test, and $4/3 \approx 1.3333$ relative to Wilcoxon/Kruskal–Wallis (whose ARE relative to $F$ is $3/2$).
- **Cauchy distribution** $f(x) = \frac{1}{\pi(1 + x^2)}$: $\sigma^2 = \infty$, so the $t$- and $F$-tests break down ($\mathrm{ARE} = \infty$), while relative to Wilcoxon/Kruskal–Wallis (whose efficacy scales with $12(\int f^2)^2 = 3/\pi^2$, compared to Mood's $4 f(0)^2 = 4/\pi^2$), Mood's median test again attains $\mathrm{ARE}(\text{Mood}, \text{Wilcoxon}) = 4/3 \approx 1.3333$.

Because real-world datasets are rarely as peaked as a Laplace distribution and rank-sum tests retain high efficiency across broad symmetric families, Freidlin and Gastwirth {{cite:freidlin_gastwirth2000}} argued that Mood's median test should be retired from routine general-purpose use in favour of rank tests, while acknowledging its niche utility for severely heavy-tailed or heavily contaminated data.

## Worked example

Suppose $k = 3$ independent laboratory groups each measure $n_i = 8$ reaction times ($N = 24$ total):

- Group 1: $2, 4, 5, 6, 7, 8, 9, 15$
- Group 2: $3, 6, 8, 10, 11, 13, 14, 18$
- Group 3: $9, 12, 14, 16, 17, 19, 21, 25$

We test $H_0$: the three populations have the same distribution (and common median) at significance level $\alpha = 0.05$.

### Step 1: Find the grand median and build the $2 \times 3$ table

Pooling and sorting all $N = 24$ values yields $12$ observations at or below $10$ (seven in Group 1, four in Group 2, one in Group 3) and $12$ observations at or above $11$ (one in Group 1, four in Group 2, seven in Group 3). The 12th and 13th order statistics are $10$ and $11$, so the grand median is

$$\tilde{M} = \frac{10 + 11}{2} = 10.5,$$

with no ties at $\tilde{M}$ and row totals $A = 12$ and $B = 12$:

| Category | Group 1 | Group 2 | Group 3 | Row total |
|---|---:|---:|---:|---:|
| Strictly above $\tilde{M}$ ($> 10.5$) | $1$ | $4$ | $7$ | $12$ |
| At or below $\tilde{M}$ ($\le 10.5$) | $7$ | $4$ | $1$ | $12$ |
| **Column total ($n_i$)** | **$8$** | **$8$** | **$8$** | **$24$** |

### Step 2: Compute expected counts and $\chi^2_M$

Every cell has expected count $E_{A,i} = E_{B,i} = 8 \times 12 / 24 = 4$. Since $A = B = N/2$,

$$\chi^2_M = 4 \sum_{i=1}^3 \frac{(A_i - 4)^2}{8} = \frac{1}{2}\left[(1 - 4)^2 + (4 - 4)^2 + (7 - 4)^2\right] = \frac{1}{2}(9 + 0 + 9) = 9.$$

### Step 3: Evaluate the asymptotic $\chi^2_2$ $p$-value

With $k - 1 = 2$ degrees of freedom, the $\chi^2_2$ survival function has the closed form $\mathbb{P}(\chi^2_2 \ge x) = e^{-x/2}$. Thus

$$p = e^{-9/2} = e^{-4.5} \approx 0.0111.$$

Since $\chi^2_M = 9 > \chi^2_{2, 0.95} = 2\ln(20) \approx 5.9915$ (equivalently $p \approx 0.0111 < 0.05$), we reject $H_0$ and conclude that the group medians are not all equal.

## Assumptions and limits

1. **Independence within and across groups.** All $N$ observations must be mutually independent; paired or clustered designs require signed-rank or mixed-effects methods instead.
2. **Identical distributions versus equal medians alone.** The exact hypergeometric and asymptotic $\chi^2_{k-1}$ null distributions are derived under identical population distributions $F_1 = \dots = F_k$. When groups share a common median but differ strongly in spread or skewness and sample sizes are unbalanced, finite-sample Type I error rates can deviate from the nominal level $\alpha$.
3. **Low power on light- and moderate-tailed data.** Discarding all rank magnitudes beyond the single cut at $\tilde{M}$ sacrifices roughly $36\%$ of the effective sample size relative to the $t$- or $F$-test under normality {{cite:mood1954}} {{cite:freidlin_gastwirth2000}}. Prefer the [Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) or Kruskal–Wallis test {{cite:kruskal_wallis1952}} unless severe outliers, heavy tails, or censoring dominate.
4. **Small-sample discreteness and ties.** When expected cell counts $E_{A,i}$ or $E_{B,i}$ fall below $5$, the $\chi^2_{k-1}$ approximation can be inaccurate; use the exact hypergeometric (Fisher's exact) test for $k = 2$ or an exact permutation / multivariate hypergeometric test for $k > 2$. Heavy ties at $\tilde{M}$ can make $A$ and $B$ strongly imbalanced and alter the test statistic depending on the tie-assignment convention.

## Connections

- **[Contingency tables](contingency-tables.qmd) and [chi-squared distribution](chi-squared-distribution.qmd):** Mood's median test converts a $k$-sample location problem into a $2 \times k$ homogeneity test whose asymptotic null law is $\chi^2_{k-1}$.
- **[Hypergeometric distribution](hypergeometric-distribution.qmd):** Governs the exact conditional null distribution of $A_1$ in the two-sample test, making exact two-sample Mood's test identical to Fisher's exact test.
- **[Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) and [normal distribution](normal-distribution.qmd):** Benchmark competitors whose Pitman ARE under normality is $3/\pi \approx 0.9549$ (versus $2/\pi \approx 0.6366$ for Mood's test), reversing to $4/3$ in Mood's favour under Laplace and Cauchy tails {{cite:mood1954}} {{cite:hodges_lehmann1956}}.

## Check yourself

### Exercise 1: Exact two-sample hypergeometric $p$-value

Two independent groups of sizes $n_1 = 5$ and $n_2 = 5$ ($N = 10$, no ties at $\tilde{M}$, so $A = B = 5$) yield $A_1 = 5$ observations strictly above the grand median in Group 1 and $A_2 = 0$ in Group 2. Compute the exact two-sided $p$-value under the hypergeometric null distribution, and compute the uncorrected asymptotic Pearson statistic $\chi^2_M$.

::: {.callout-tip collapse="true"}
### Answer

Under $H_0$, $A_1 \sim \operatorname{Hypergeometric}(N = 10, A = 5, n_1 = 5)$, with $\binom{10}{5} = 252$. The probability of observing $A_1 = 5$ is

$$\mathbb{P}(A_1 = 5) = \frac{\binom{5}{5}\binom{5}{0}}{\binom{10}{5}} = \frac{1}{252}.$$

By symmetry, $\mathbb{P}(A_1 = 0) = 1/252$ as well, so the exact two-sided $p$-value is

$$p_{\text{exact}} = \frac{2}{252} = \frac{1}{126} \approx 0.0079.$$

With $E_{A,1} = E_{A,2} = 5/2 = 2.5$ and $A = B = N/2$, the uncorrected Pearson statistic is

$$\chi^2_M = 4\left[\frac{(5 - 2.5)^2}{5} + \frac{(0 - 2.5)^2}{5}\right] = 4\left(\frac{6.25}{5} + \frac{6.25}{5}\right) = 4(2.5) = 10.$$
:::

### Exercise 2: Pitman ARE under the Laplace distribution

For the zero-median Laplace distribution $f(x) = \frac{1}{2b} e^{-|x|/b}$ ($b > 0$), whose variance is $\sigma^2 = 2b^2$, evaluate the Pitman asymptotic relative efficiency $\mathrm{ARE}(\text{Mood}, t) = 4\sigma^2 f(0)^2$. Compare this value with the normal-theory efficiency $2/\pi \approx 0.6366$ and explain why the ordering reverses.

::: {.callout-tip collapse="true"}
### Answer

At the median $m = 0$, the Laplace density is $f(0) = 1/(2b)$. Substituting $\sigma^2 = 2b^2$ and $f(0) = 1/(2b)$ into the Pitman ARE formula gives

$$\mathrm{ARE}(\text{Mood}, t) = 4\sigma^2 f(0)^2 = 4(2b^2)\left(\frac{1}{2b}\right)^2 = 8b^2 \cdot \frac{1}{4b^2} = 2.$$

Thus Mood's median test is twice as asymptotically efficient as the $t$-test under a Laplace distribution, reversing its $2/\pi \approx 0.6366$ deficit under normality. The Laplace density has a sharp cusp at the median and heavier exponential tails than the normal distribution: extreme tail observations inflate the variance of the sample mean, whereas the median test concentrates information at the dense central peak.
:::

### Exercise 3: Effect of ties at the grand median

Suppose $k = 2$ groups of sizes $n_1 = 10$ and $n_2 = 10$ ($N = 20$) contain observations tied at $\tilde{M}$ that are placed in the $\le \tilde{M}$ row, producing $A = 8$ observations strictly above $\tilde{M}$ and $B = 12$ at or below $\tilde{M}$, with $A_1 = 6$ and $A_2 = 2$. Compute the expected cell counts and the exact Pearson statistic $\chi^2_M$.

::: {.callout-tip collapse="true"}
### Answer

The expected counts are $E_{A,1} = E_{A,2} = 10 \times 8 / 20 = 4$ and $E_{B,1} = E_{B,2} = 10 \times 12 / 20 = 6$. Substituting into the general $2 \times k$ formula with $A_1 - E_{A,1} = +2$ and $A_2 - E_{A,2} = -2$:

$$\chi^2_M = \frac{N^2}{A(N - A)}\left[\frac{(A_1 - E_{A,1})^2}{n_1} + \frac{(A_2 - E_{A,2})^2}{n_2}\right] = \frac{400}{8 \times 12}\left(\frac{4}{10} + \frac{4}{10}\right) = \frac{25}{6}\cdot\frac{4}{5} = \frac{10}{3} \approx 3.3333.$$

Equivalently, summing $(O - E)^2 / E$ over all four cells gives $(6-4)^2/4 + (2-4)^2/4 + (4-6)^2/6 + (8-6)^2/6 = 1 + 1 + 2/3 + 2/3 = 10/3$.
:::
