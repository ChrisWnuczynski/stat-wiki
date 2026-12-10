---
title: "Runs test"
subtitle: "Nonparametric test of randomness in a binary or ordered sequence based on consecutive identical symbols"
date: "2026-12-11"
categories: [Statistical inference]
summary: "Definition, exact combinatorial null distribution, exact mean and variance, large-sample normal approximation with continuity correction, two-sample Wald–Wolfowitz test, runs up and down, worked n = 12 example, assumptions/limits, connections, and exercises for the runs test."
---

## Lead context

The runs test—often called the Wald–Wolfowitz runs test—is a distribution-free hypothesis test for whether the elements of an ordered binary sequence appear in random order. A run is a maximal contiguous block of identical symbols; too few runs indicate positive persistence, clustering, or trend, whereas too many runs indicate negative serial dependence or systematic alternation.

Because the test conditions on the observed counts of the two symbol types, its exact null distribution follows purely from combinatorics and requires no parametric assumptions about the underlying data-generating distribution. Practitioners apply it directly to binary outcomes such as pass-fail inspections and coin tosses, to continuous series dichotomized around the sample median or regression residuals dichotomized by sign, and to two-sample comparison problems after pooling and sorting the two groups.

For small samples, exact tail probabilities are computed from binomial coefficients or read from standard critical tables; for moderate and large samples, a continuity-corrected normal approximation provides accurate inference. When a continuous series is tested without dichotomization, the related runs-up-and-down test counts consecutive increases and decreases instead.

## Definition — Runs in a binary sequence and the null hypothesis

Consider an ordered sequence $S_1, S_2, \dots, S_n$ of $n = n_1 + n_2$ binary observations consisting of $n_1 \ge 1$ symbols of type $A$ (for example, $+$ or above-median values) and $n_2 \ge 1$ symbols of type $B$ (for example, $-$ or below-median values). A **run** is a maximal contiguous subsequence of identical symbols. Let $R$ denote the total number of runs in the sequence, which can be written as a sum of transition indicators:

$$R = 1 + \sum_{i=1}^{n-1} I_i, \qquad I_i = \mathbb{I}(S_i \ne S_{i+1}).$$

Because at least one symbol of each type is present, $R$ satisfies

$$2 \le R \le 2\min(n_1, n_2) + \mathbb{I}(n_1 \ne n_2).$$

Under the null hypothesis $H_0$ of **randomness** (exchangeability across positions, as holds for [independent](independent-random-variables.qmd) and identically distributed observations), all $\binom{n_1 + n_2}{n_1}$ distinct arrangements of $n_1$ symbols of type $A$ and $n_2$ symbols of type $B$ are equally likely {{cite:wald_wolfowitz1940}} {{cite:mood1940}}.

- **Too few runs ($R$ small):** identical symbols cluster together, indicating positive serial dependence, regime shifts, or a monotone trend.
- **Too many runs ($R$ large):** symbols switch back and forth more frequently than chance predicts, indicating negative serial dependence or systematic alternation.

## Properties — Exact distribution, moments, and extensions

### Exact combinatorial null distribution

Conditioned on $(n_1, n_2)$, the exact probability mass function of $R$ under $H_0$ is obtained by counting compositions of $n_1$ and $n_2$ into positive integer run lengths {{cite:mood1940}} {{cite:swed_eisenhart1943}}.

- For an **even** number of runs $r = 2k$ ($k \ge 1$), the sequence consists of $k$ runs of $A$ and $k$ runs of $B$, starting with either $A$ or $B$ (two choices):

  $$\mathbb{P}(R = 2k) = \frac{2\binom{n_1 - 1}{k - 1}\binom{n_2 - 1}{k - 1}}{\binom{n_1 + n_2}{n_1}}.$$

- For an **odd** number of runs $r = 2k + 1$ ($k \ge 1$), the sequence has either $k + 1$ runs of $A$ and $k$ runs of $B$ (starting and ending with $A$) or $k$ runs of $A$ and $k + 1$ runs of $B$ (starting and ending with $B$):

  $$\mathbb{P}(R = 2k + 1) = \frac{\binom{n_1 - 1}{k}\binom{n_2 - 1}{k - 1} + \binom{n_1 - 1}{k - 1}\binom{n_2 - 1}{k}}{\binom{n_1 + n_2}{n_1}}.$$

Here $\binom{a}{b} = 0$ whenever $b < 0$ or $b > a$. Exact critical values were tabulated for $n_1, n_2 \le 20$ {{cite:swed_eisenhart1943}}, and modern software evaluates exact one-sided and two-sided [$p$-values](p-value.qmd) directly by summing the probability mass function. When $n_1 = n_2$, the distribution of $R$ is strictly symmetric about $\mu_R = n_1 + 1$; when $n_1 \ne n_2$, the distribution is slightly skewed and two-sided $p$-values are computed either by summing probabilities of outcomes with $\mathbb{P}(R = r) \le \mathbb{P}(R = r_{\text{obs}})$ or by doubling the smaller one-sided tail.

### Exact mean, variance, and normal approximation

By linearity of expectation on $R = 1 + \sum_{i=1}^{n-1} I_i$, every adjacent pair $(S_i, S_{i+1})$ differs with probability $\mathbb{P}(S_i \ne S_{i+1}) = \frac{2 n_1 n_2}{n(n - 1)}$, giving the **exact null mean** {{cite:wald_wolfowitz1940}} {{cite:mood1940}}:

$$\mu_R = \E[R] = 1 + (n - 1)\frac{2 n_1 n_2}{n(n - 1)} = 1 + \frac{2 n_1 n_2}{n}.$$

Evaluating the pairwise covariances of the transition indicators $I_i$ yields the **exact null variance** {{cite:wald_wolfowitz1940}} {{cite:mood1940}}:

$$\sigma_R^2 = \mathrm{Var}(R) = \frac{2 n_1 n_2 (2 n_1 n_2 - n)}{n^2 (n - 1)}.$$

As $n_1, n_2 \to \infty$ with $n_1 / n \to \pi \in (0, 1)$, the standardized run count converges in distribution to a standard [normal distribution](normal-distribution.qmd) {{cite:wald_wolfowitz1940}}:

$$Z = \frac{R - \mu_R}{\sigma_R} \xrightarrow{d} \mathcal{N}(0, 1).$$

Because $R$ is integer-valued, applying a **continuity correction** of $0.5$ toward $\mu_R$ substantially improves small- and moderate-sample accuracy (typically recommended whenever $\min(n_1, n_2) \ge 10$ or $n \ge 20$):

$$Z_{\text{cc}} = \begin{cases} \dfrac{R - \mu_R + 0.5}{\sigma_R}, & R < \mu_R, \\[6pt] \dfrac{R - \mu_R - 0.5}{\sigma_R}, & R > \mu_R. \end{cases}$$

### Two-sample Wald–Wolfowitz test

The original formulation of the runs test tests whether two independent continuous samples $X_1, \dots, X_{n_1} \sim F$ and $Y_1, \dots, Y_{n_2} \sim G$ come from the same distribution ($H_0: F = G$) against a general alternative ($H_1: F \ne G$) {{cite:wald_wolfowitz1940}}. Pool and sort all $n = n_1 + n_2$ observations in ascending order, replace each value by its sample label ($X$ or $Y$), and count the total runs $R$. Under $H_0$, the two samples interleave randomly; if $F$ and $G$ differ in location, scale, or shape, observations from each sample cluster along the real line, producing **too few runs**. Consequently, the two-sample Wald–Wolfowitz test is strictly **lower-tailed** (rejecting $H_0$ only for small $R$). It is omnibus and consistent against any continuous alternative $F \ne G$, though it has lower power than the [Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) against pure location shifts.

### Runs up and down for continuous series

When testing a continuous [time series](time-series.qmd) $X_1, \dots, X_n$ for randomness, dichotomizing around the [median](median.qmd) discards relative ordering within each half. The **runs-up-and-down test** instead records the $n - 1$ signs of consecutive differences $D_t = \operatorname{sgn}(X_{t+1} - X_t) \in \{+, -\}$ and counts the total runs $V$ of consecutive increases (runs up) and decreases (runs down). Because successive differences share observations ($X_{t+1}$ appears in both $D_t$ and $D_{t+1}$), the binary runs formulas do not apply directly. Under $H_0$ (all $n!$ orderings of distinct values equally likely), Wolfowitz established asymptotic normality with exact moments {{cite:wolfowitz1944}}:

$$\E[V] = \frac{2n - 1}{3} \quad (n \ge 2), \qquad \mathrm{Var}(V) = \frac{16n - 29}{90} \quad (n \ge 4).$$

## Worked example

Suppose $n = 12$ consecutive regression residuals (see [error and residual](error-and-residual.qmd)) are classified by sign as positive ($+$) or negative ($-$), yielding $n_1 = 6$ positive and $n_2 = 6$ negative residuals in time order:

$$+, +, +, +, -, -, -, -, -, -, +, +$$

We test $H_0$: residual signs occur in random order against both the one-sided positive-clustering alternative (too few runs) and the two-sided non-randomness alternative at $\alpha = 0.05$.

### Step 1: Count symbols and runs

Partitioning the sequence into maximal contiguous blocks of identical signs gives

$$(\underbrace{+, +, +, +}_{\text{run } 1}), \quad (\underbrace{-, -, -, -, -, -}_{\text{run } 2}), \quad (\underbrace{+, +}_{\text{run } 3}),$$

so $n_1 = 6$, $n_2 = 6$, $n = 12$, and $R_{\text{obs}} = 3$.

### Step 2: Evaluate exact probabilities

The total number of equally likely arrangements of $6$ pluses and $6$ minuses is $\binom{12}{6} = 924$. Using the exact combinatorial formulas for $r \le 3$:

| Run count $r$ | Formula | Arrangements | Exact probability |
| --- | --- | --- | --- |
| $r = 2$ ($k = 1$) | $2\binom{5}{0}\binom{5}{0}$ | $2$ | $2/924 \approx 0.0022$ |
| $r = 3$ ($k = 1$) | $\binom{5}{1}\binom{5}{0} + \binom{5}{0}\binom{5}{1}$ | $10$ | $10/924 \approx 0.0108$ |

The exact one-sided lower-tail $p$-value is

$$p_{\text{lower}} = \mathbb{P}(R \le 3) = \frac{2 + 10}{924} = \frac{12}{924} = \frac{1}{77} \approx 0.0130.$$

Because $n_1 = n_2 = 6$, the null distribution is symmetric around $\mu_R = 7$, so $\mathbb{P}(R \ge 11) = \mathbb{P}(R \le 3) = 12/924$. The exact two-sided $p$-value is therefore

$$p_{\text{two-sided}} = \frac{24}{924} = \frac{2}{77} \approx 0.0260.$$

At $\alpha = 0.05$, we reject $H_0$ under both the one-sided and two-sided tests: the residuals show statistically significant positive clustering.

### Step 3: Compare with the normal approximation

The exact null mean and variance are

$$\mu_R = 1 + \frac{2(6)(6)}{12} = 7, \qquad \sigma_R^2 = \frac{2(6)(6)(72 - 12)}{12^2 \cdot 11} = \frac{72 \cdot 60}{144 \cdot 11} = \frac{30}{11} \approx 2.7273,$$

giving $\sigma_R = \sqrt{30/11} \approx 1.6514$. Without continuity correction, $z = (3 - 7)/\sigma_R \approx -2.4221$ (two-sided $p \approx 0.0154$, somewhat anticonservative for $n = 12$). With the continuity correction,

$$z_{\text{cc}} = \frac{3 - 7 + 0.5}{\sqrt{30/11}} = \frac{-3.5}{1.6514} \approx -2.1194,$$

yielding a two-sided normal $p$-value of $2\Phi(-2.1194) \approx 0.0341$, which closely tracks the exact value $0.0260$ and reaches the same rejection decision.

## Assumptions and limits

1. **Binary coding and dichotomization loss.** Applying the standard runs test to continuous data requires a cutoff (usually the sample median). Values equal to the cutoff must be dropped or assigned by a pre-specified rule, and collapsing magnitudes to binary signs discards information about jump sizes.
2. **Ties in the two-sample version.** If values from the $X$ and $Y$ samples tie, the sorted label sequence—and therefore $R$—is no longer uniquely determined. Heavy ties require randomization over tied blocks or an alternative rank test.
3. **Low power against specific parametric alternatives.** Because the runs test uses only sign transitions, it has lower power than the [Durbin–Watson test](durbin-watson-test.qmd) or rank-based serial correlation tests {{cite:wald_wolfowitz1943}} when detecting Gaussian $\mathrm{AR}(1)$ autocorrelation, and lower power than the [Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) against pure location shifts.
4. **Conditioning on $(n_1, n_2)$ vs. unconditional Bernoulli trials.** The Wald–Wolfowitz distribution conditions on the observed counts $(n_1, n_2)$. In a sequence of $n$ i.i.d. $\mathrm{Bernoulli}(p)$ trials, the unconditional distribution of $R$ differs slightly because $(n_1, n_2)$ is random, though conditioning makes the test exact and free of the nuisance parameter $p$.
5. **Non-stationarity mimics clustering.** A slow deterministic drift or mean shift causes long runs of the same sign even when disturbances around the trend are [white noise](white-noise.qmd). Detrending or inspecting a run chart helps separate trend from serial correlation.

## Connections

- **[Durbin–Watson test](durbin-watson-test.qmd) and [autocorrelation function](autocorrelation-function.qmd):** Parametric diagnostics for lag-1 serial correlation in regression residuals; the runs test on residual signs offers a distribution-free complement that resists heavy-tailed outliers.
- **[Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) and [sign test](sign-test.qmd):** Companion nonparametric tests; the two-sample runs test is omnibus for any distributional difference $F \ne G$, whereas the rank-sum test concentrates power on stochastic dominance and location shifts.
- **[A permutation test](a-permutation-test.qmd):** The exact runs test is a classical conditional permutation test over all $\binom{n_1 + n_2}{n_1}$ equally likely binary arrangements {{cite:wald_wolfowitz1940}} {{cite:wald_wolfowitz1943}}.

## Check yourself

### Exercise 1: Exact small-sample probability and one- vs. two-sided decision

A coin tossed $n = 8$ times produces $n_1 = 4$ heads ($H$) and $n_2 = 4$ tails ($T$) in the strictly alternating sequence $H, T, H, T, H, T, H, T$. Compute the observed run count $R$, the exact null mean $\mu_R$ and variance $\sigma_R^2$, the exact upper-tail probability $\mathbb{P}(R \ge 8)$, and the exact two-sided $p$-value. Does the sequence reject randomness at $\alpha = 0.05$?

::: {.callout-tip collapse="true"}
### Answer

Every toss changes symbol, so there are $R = 8$ runs of length $1$. With $n_1 = n_2 = 4$ and $n = 8$:

$$\mu_R = 1 + \frac{2(4)(4)}{8} = 5, \qquad \sigma_R^2 = \frac{2(4)(4)(32 - 8)}{64 \cdot 7} = \frac{32 \cdot 24}{64 \cdot 7} = \frac{12}{7} \approx 1.7143.$$

There are $\binom{8}{4} = 70$ equally likely arrangements, and only two achieve $R = 8$ ($HTHTHTHT$ and $THTHTHTH$):

$$\mathbb{P}(R = 8) = \frac{2\binom{3}{3}\binom{3}{3}}{70} = \frac{2}{70} = \frac{1}{35} \approx 0.0286.$$

Against a one-sided alternative of excessive alternation ($H_1$: negative serial dependence), $p_{\text{upper}} = 1/35 \approx 0.0286 < 0.05$, so we reject $H_0$. By symmetry ($n_1 = n_2 = 4$), $\mathbb{P}(R = 2) = 2/70$, giving an exact two-sided $p$-value of $4/70 = 2/35 \approx 0.0571 > 0.05$, which narrowly fails to reject a two-sided test at $\alpha = 0.05$.
:::

### Exercise 2: Continuity-corrected normal approximation

A quality-control sequence of $n = 50$ binary pass-fail measurements contains $n_1 = 25$ passes, $n_2 = 25$ failures, and $R = 17$ runs. Compute $\mu_R$, $\sigma_R$, and the continuity-corrected test statistic $Z_{\text{cc}}$, and test $H_0$ against a two-sided alternative at $\alpha = 0.05$.

::: {.callout-tip collapse="true"}
### Answer

With $n_1 = 25$, $n_2 = 25$, and $n = 50$:

$$\mu_R = 1 + \frac{2(25)(25)}{50} = 26, \qquad \sigma_R^2 = \frac{2(625)(1250 - 50)}{2500 \cdot 49} = \frac{1250 \cdot 1200}{2500 \cdot 49} = \frac{600}{49},$$

so $\sigma_R = \frac{10\sqrt{6}}{7} \approx 3.4993$. Because $R = 17 < 26$, the continuity-corrected $z$-statistic adds $0.5$ to the numerator:

$$Z_{\text{cc}} = \frac{17 - 26 + 0.5}{10\sqrt{6}/7} = \frac{-8.5}{3.4993} \approx -2.4291.$$

Since $|Z_{\text{cc}}| = 2.4291 > 1.96$, reject $H_0$ at the two-sided $5\%$ level and conclude that passes and failures cluster more strongly than expected under random ordering.
:::

### Exercise 3: Runs up and down on a continuous sequence

A continuous series of $n = 19$ distinct hourly measurements exhibits $V = 8$ runs up and down. Compute the exact null mean $\E[V]$ and variance $\mathrm{Var}(V)$, evaluate the continuity-corrected normal statistic $Z_{\text{cc}}$, and test for non-randomness at the two-sided $5\%$ level.

::: {.callout-tip collapse="true"}
### Answer

Using the exact moments for runs up and down with $n = 19$:

$$\E[V] = \frac{2(19) - 1}{3} = \frac{37}{3} \approx 12.3333, \qquad \mathrm{Var}(V) = \frac{16(19) - 29}{90} = \frac{275}{90} = \frac{55}{18} \approx 3.0556,$$

so $\mathrm{SD}(V) = \sqrt{55/18} \approx 1.7480$. Since $V = 8 < 37/3$, apply the $+0.5$ continuity correction:

$$Z_{\text{cc}} = \frac{8 - 37/3 + 0.5}{\sqrt{55/18}} = \frac{-23/6}{\sqrt{55/18}} \approx -2.1930.$$

Because $|Z_{\text{cc}}| = 2.1930 > 1.96$, reject $H_0$ at the two-sided $5\%$ level: the series has significantly fewer turning points than expected under i.i.d. randomness, indicating persistence or trend.
:::
