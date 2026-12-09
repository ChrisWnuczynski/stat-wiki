---
title: "Cronbach's alpha"
subtitle: "Internal-consistency reliability coefficient for multi-item composite scores"
date: "2026-12-10"
categories: [Data analysis]
summary: "Definition, classical test theory derivation, tau-equivalence lower bound, Kuder–Richardson special case, scale-length inflation, comparison with McDonald's omega, worked example, and exercises for Cronbach's alpha."
---

## Lead context

Cronbach's alpha is the most widely used index of internal-consistency reliability for multi-item measurements such as psychological scales, educational tests, and survey composites. Given responses from a sample of individuals across several items that are summed into a total score, the coefficient compares the sum of the individual item variances with the variance of the composite total. When items move together positively across respondents, their covariances inflate the total-score variance relative to the sum of item variances, pushing alpha toward one.

Within classical test theory, alpha is not merely a descriptive summary of inter-item covariance: under uncorrelated measurement errors, population alpha is a mathematical lower bound on the true-score reliability of the composite, and it equals true reliability exactly when all items share identical true-score loadings—a condition known as essential tau-equivalence. When all items are binary (zero or one), the formula reduces identically to the Kuder–Richardson Formula 20.

Despite its ubiquity, Cronbach's alpha is frequently misinterpreted. High alpha does not prove that a scale measures a single underlying construct, because adding more items increases alpha mechanically even when average inter-item correlation is modest or when items span distinct orthogonal factors. Conversely, when items differ sharply in how strongly they load on a single factor, alpha underestimates true reliability and modern model-based indices such as McDonald's omega provide a more accurate assessment.

## Definition — Formula and classical test theory foundation

Suppose a measurement instrument consists of $k \ge 2$ items $Y_1, Y_2, \dots, Y_k$ combined into the unweighted composite total score

$$X = \sum_{j=1}^k Y_j.$$

Let $\sigma_j^2 = \mathrm{Var}(Y_j)$ denote the [variance](variance.qmd) of item $j$, $\sigma_{j\ell} = \mathrm{Cov}(Y_j, Y_\ell)$ denote the [covariance](covariance.qmd) between items $j$ and $\ell$, and $\sigma_X^2 = \mathrm{Var}(X) > 0$ denote the variance of the total score. The **population Cronbach's alpha** is defined as {{cite:cronbach1951}}

$$\alpha = \frac{k}{k - 1}\left(1 - \frac{\sum_{j=1}^k \sigma_j^2}{\sigma_X^2}\right).$$

Expanding the variance of the sum,

$$\sigma_X^2 = \sum_{j=1}^k \sigma_j^2 + \sum_{j \ne \ell} \sigma_{j\ell},$$

shows that the numerator inside the parentheses is simply the sum of all $k(k - 1)$ off-diagonal item covariances. Defining the average item variance $\bar{v} = \frac{1}{k}\sum_{j=1}^k \sigma_j^2$ and the average inter-item covariance $\bar{c} = \frac{1}{k(k - 1)}\sum_{j \ne \ell}\sigma_{j\ell}$ yields the equivalent covariance form

$$\alpha = \frac{k \bar{c}}{\bar{v} + (k - 1)\bar{c}}.$$

### Sample estimator and standardized alpha

Given $n \ge 2$ respondents with observed item scores $Y_{ij}$ ($i = 1, \dots, n$; $j = 1, \dots, k$) and respondent totals $X_i = \sum_{j=1}^k Y_{ij}$, replacing population variances by sample variances $s_j^2$ and $s_X^2$ gives the **sample Cronbach's alpha**

$$\hat{\alpha} = \frac{k}{k - 1}\left(1 - \frac{\sum_{j=1}^k s_j^2}{s_X^2}\right).$$

Because the common denominator ($n - 1$ for sample variances or $n$ for maximum-likelihood variances) cancels in the ratio $\sum_{j=1}^k s_j^2 / s_X^2$, $\hat{\alpha}$ takes the exact same numerical value under either variance convention.

When items are measured on different scales (for example, mixing a $5$-point rating with a $100$-point score), researchers often first standardize every item to unit variance ($\tilde{Y}_j = (Y_j - \bar{Y}_j)/s_j$). Every item variance then equals $1$, every off-diagonal covariance becomes a [sample correlation coefficient](sample-correlation-coefficient.qmd) $r_{j\ell}$, and the formula reduces to **standardized Cronbach's alpha**:

$$\alpha_{\text{std}} = \frac{k \bar{r}}{1 + (k - 1)\bar{r}}, \qquad \bar{r} = \frac{1}{k(k - 1)} \sum_{j \ne \ell} r_{j\ell}.$$

This expression has the same algebraic form as the Spearman–Brown prophecy formula for a test of $k$ parallel items with common [correlation](correlation.qmd) $\bar{r}$.

### Special case: Kuder–Richardson Formula 20 (KR-20)

When every item is dichotomous ($Y_j \in \{0, 1\}$, such as correct versus incorrect on a quiz) with item pass proportion $p_j = \bar{Y}_j$ and failure proportion $q_j = 1 - p_j$, the population-denominator item variance is $p_j q_j$. Substituting $\sum_{j=1}^k p_j q_j$ into Cronbach's formula recovers the **Kuder–Richardson Formula 20** {{cite:kuder_richardson1937}} {{cite:cronbach1951}}:

$$\mathrm{KR}\text{-}20 = \frac{k}{k - 1}\left(1 - \frac{\sum_{j=1}^k p_j(1 - p_j)}{\sigma_X^2}\right),$$

where $\sigma_X^2 = \frac{1}{n}\sum_{i=1}^n (X_i - \bar{X})^2$ uses the matching denominator $n$. (If $s_X^2$ with denominator $n - 1$ is used, each item variance must likewise be scaled by $n/(n - 1)$.) Thus Cronbach's alpha is the exact continuous-item generalization of $\mathrm{KR}\text{-}20$.

## Properties — Classical test theory, lower bound, and McDonald's omega

In classical test theory, each item decomposes into an unobserved true score $T_j$ and a random measurement error $E_j$:

$$Y_j = T_j + E_j, \qquad \E[E_j] = 0, \qquad \mathrm{Cov}(T_j, E_\ell) = 0, \qquad \mathrm{Cov}(E_j, E_\ell) = 0 \text{ for } j \ne \ell.$$

The composite true score is $T = \sum_{j=1}^k T_j$ and the composite error is $E = \sum_{j=1}^k E_j$, so $\sigma_X^2 = \mathrm{Var}(T) + \mathrm{Var}(E)$. The **true reliability** of the composite score $X$ is the proportion of observed variance attributable to true-score variance:

$$\rho_{XX'} = \frac{\mathrm{Var}(T)}{\sigma_X^2} = 1 - \frac{\sum_{j=1}^k \mathrm{Var}(E_j)}{\sigma_X^2}.$$

### Exact reliability under essential tau-equivalence and general lower bound

Items are **essentially tau-equivalent** if their true scores differ only by item-specific additive constants $a_j$:

$$T_j = a_j + \tau, \qquad \mathrm{Var}(T_j) = \sigma_\tau^2 \text{ for all } j = 1, \dots, k,$$

while allowing distinct error variances $\theta_j = \mathrm{Var}(E_j)$. Under essential tau-equivalence, every off-diagonal item covariance equals $\sigma_\tau^2$, so $\sum_{j \ne \ell} \sigma_{j\ell} = k(k - 1)\sigma_\tau^2$ and $\mathrm{Var}(T) = \mathrm{Var}(k\tau) = k^2 \sigma_\tau^2$. Substituting into the definition of $\alpha$ gives

$$\alpha = \frac{k}{k - 1} \cdot \frac{k(k - 1)\sigma_\tau^2}{\sigma_X^2} = \frac{k^2 \sigma_\tau^2}{\sigma_X^2} = \frac{\mathrm{Var}(T)}{\sigma_X^2} = \rho_{XX'}.$$

More generally, suppose items follow a unidimensional **congeneric** [factor analysis](factor-analysis.qmd) model with unequal factor loadings $\lambda_1, \dots, \lambda_k$ on a single unit-variance latent factor $F$ ($\mathrm{Var}(F) = 1$) and uncorrelated errors ($\mathrm{Var}(E_j) = \theta_j$):

$$Y_j = \mu_j + \lambda_j F + E_j.$$

Then the true reliability equals **McDonald's omega total** {{cite:mcdonald1999}}:

$$\omega_t = \frac{\left(\sum_{j=1}^k \lambda_j\right)^2}{\left(\sum_{j=1}^k \lambda_j\right)^2 + \sum_{j=1}^k \theta_j} = \frac{\left(\sum_{j=1}^k \lambda_j\right)^2}{\sigma_X^2}.$$

Meanwhile, the sum of off-diagonal covariances is $\left(\sum_{j=1}^k \lambda_j\right)^2 - \sum_{j=1}^k \lambda_j^2$, so population $\alpha$ satisfies

$$\omega_t - \alpha = \frac{k}{k - 1} \cdot \frac{\sum_{j=1}^k (\lambda_j - \bar{\lambda})^2}{\sigma_X^2} \ge 0, \qquad \bar{\lambda} = \frac{1}{k}\sum_{j=1}^k \lambda_j.$$

By the Cauchy–Schwarz inequality, $\alpha \le \omega_t = \rho_{XX'}$ whenever measurement errors are uncorrelated, with strict inequality $\alpha < \omega_t$ unless all loadings $\lambda_j$ are equal {{cite:mcdonald1999}} {{cite:sijtsma2009}}. For example, in a $4$-item congeneric scale with loadings $\lambda = (0.3, 0.3, 0.9, 0.9)$ and equal error variances $\theta_j = 0.25$, the total variance is $\sigma_X^2 = 2.4^2 + 1.00 = 6.76$, giving true reliability $\omega_t = 5.76 / 6.76 = 144/169 \approx 0.8521$, whereas $\alpha = \frac{4}{3}(1 - 2.80/6.76) = 132/169 \approx 0.7811$—understating reliability by $12/169 \approx 0.0710$.

::: {.callout-warning}
### Correlated errors break the lower-bound guarantee

The theorem $\alpha \le \rho_{XX'}$ relies strictly on uncorrelated measurement errors ($\mathrm{Cov}(E_j, E_\ell) = 0$ for $j \ne \ell$). When errors are positively correlated—for instance due to shared item wording, common-method bias, or clustered passage comprehension items—the positive error covariances inflate $\sigma_X^2$ and can push $\alpha$ strictly **above** true reliability $\rho_{XX'}$ {{cite:sijtsma2009}}.
:::

### Mean of all split-half reliabilities and range of alpha

Cronbach {{cite:cronbach1951}} showed that for an even number of items $k$, $\alpha$ equals the average of all $\frac{1}{2}\binom{k}{k/2}$ Guttman–Flanagan split-half reliability coefficients formed by partitioning the $k$ items into two equal halves.

Unlike a squared correlation, $\alpha$ is **not** bounded below by $0$. Its exact range is $(-\infty, 1]$:

- $\alpha = 1$ if and only if all items are perfectly linearly related with equal scale (zero error variance and identical true-score loadings).
- $\alpha = 0$ when the average inter-item covariance is zero ($\sum_{j \ne \ell} \sigma_{j\ell} = 0$).
- $\alpha < 0$ whenever the sum of item covariances is negative ($\sum_{j=1}^k \sigma_j^2 > \sigma_X^2$), which most commonly signals a **reverse-coded item** that was not recoded before computing the composite score.

### Scale-length inflation

Because $\alpha_{\text{std}} = k\bar{r} / [1 + (k - 1)\bar{r}]$ is strictly increasing in $k$ for any $\bar{r} > 0$, lengthening a scale raises $\alpha$ mechanically even when item quality is unchanged {{cite:cortina1993}}:

| Number of items $k$ | $\alpha_{\text{std}}$ at $\bar{r} = 0.20$ | $\alpha_{\text{std}}$ at $\bar{r} = 0.40$ |
| --- | --- | --- |
| $3$ | $0.4286$ | $0.6667$ |
| $6$ | $0.6000$ | $0.8000$ |
| $12$ | $0.7500$ | $0.8889$ |
| $20$ | $0.8333$ | $0.9302$ |
| $40$ | $0.9091$ | $0.9639$ |

A $40$-item instrument with a weak average inter-item correlation of only $\bar{r} = 0.20$ achieves $\alpha_{\text{std}} = 0.9091$, whereas a tight $3$-item scale with $\bar{r} = 0.40$ reaches only $0.6667$. Evaluating $\alpha$ without considering $k$ and $\bar{r}$ therefore conflates scale length with item coherence {{cite:cortina1993}}.

## Common misconceptions — High alpha does not prove unidimensionality

Two persistent myths surround Cronbach's alpha in applied research {{cite:cortina1993}} {{cite:sijtsma2009}}:

1. **"Alpha above $0.70$ or $0.80$ proves the scale is unidimensional."** False. Alpha depends only on the average off-diagonal covariance and the number of items $k$, not on the factor structure of the covariance matrix. A $20$-item scale formed by concatenating two completely independent $10$-item subscales (zero correlation between subscales, $r = 0.50$ within each subscale) still produces $\alpha_{\text{std}} = 180/209 \approx 0.8612$. Dimensionality must be verified directly with [factor analysis](factor-analysis.qmd) or structural equation modeling before interpreting a total score.
2. **"Higher alpha is always better."** False. Very high values (for example $\alpha > 0.95$) on short or moderate scales often indicate **item redundancy**—repeating nearly identical questions with trivial rewording—which narrows content validity while artificially inflating internal consistency.

## Worked example

Consider $n = 5$ respondents completing a $k = 4$-item survey scale scored from $1$ to $5$:

| Respondent $i$ | Item $Y_1$ | Item $Y_2$ | Item $Y_3$ | Item $Y_4$ | Total $X_i$ |
| --- | --- | --- | --- | --- | --- |
| $1$ | $1$ | $2$ | $1$ | $2$ | $6$ |
| $2$ | $2$ | $2$ | $2$ | $2$ | $8$ |
| $3$ | $3$ | $3$ | $4$ | $2$ | $12$ |
| $4$ | $4$ | $4$ | $4$ | $4$ | $16$ |
| $5$ | $5$ | $4$ | $4$ | $5$ | $18$ |

### Step 1: Item means, sums of squares, and sample variances

Every item has sample mean $\bar{Y}_j = 15/5 = 3$, and the total score has sample mean $\bar{X} = 60/5 = 12$. Computing the centered sums of squares and sample variances (denominator $n - 1 = 4$):

- **Item 1:** deviations $(-2, -1, 0, 1, 2)$, $\mathrm{SS}_1 = 10$, $s_1^2 = 10/4 = 2.50$.
- **Item 2:** deviations $(-1, -1, 0, 1, 1)$, $\mathrm{SS}_2 = 4$, $s_2^2 = 4/4 = 1.00$.
- **Item 3:** deviations $(-2, -1, 1, 1, 1)$, $\mathrm{SS}_3 = 8$, $s_3^2 = 8/4 = 2.00$.
- **Item 4:** deviations $(-1, -1, -1, 1, 2)$, $\mathrm{SS}_4 = 8$, $s_4^2 = 8/4 = 2.00$.

The sum of item variances is $\sum_{j=1}^4 s_j^2 = 2.50 + 1.00 + 2.00 + 2.00 = 7.50$ (sum of item $\mathrm{SS} = 30$). For the total score $X$, the deviations are $(-6, -4, 0, 4, 6)$, giving

$$\mathrm{SS}_X = 36 + 16 + 0 + 16 + 36 = 104, \qquad s_X^2 = \frac{104}{4} = 26.00.$$

### Step 2: Cronbach's alpha via variance and covariance forms

Substituting directly into the variance formula:

$$\hat{\alpha} = \frac{4}{4 - 1}\left(1 - \frac{7.50}{26.00}\right) = \frac{4}{3}\left(1 - \frac{30}{104}\right) = \frac{4}{3} \cdot \frac{74}{104} = \frac{37}{39} \approx 0.9487.$$

Checking with the covariance form: the sum of the $k(k - 1) = 12$ off-diagonal item covariances is $s_X^2 - \sum_{j=1}^4 s_j^2 = 26.00 - 7.50 = 18.50$, so $\bar{c} = 18.50/12 = 37/24 \approx 1.5417$ and $\bar{v} = 7.50/4 = 15/8 = 1.8750$. Hence

$$\hat{\alpha} = \frac{4(37/24)}{15/8 + 3(37/24)} = \frac{37/6}{39/6} = \frac{37}{39} \approx 0.9487.$$

### Step 3: Alpha-if-item-deleted diagnostic

To check whether any single item degrades internal consistency, recompute $\hat{\alpha}$ on each $3$-item subset formed by dropping one item at a time:

| Dropped item | Remaining item $\mathrm{SS}$ | Remaining total $\mathrm{SS}$ | $\hat{\alpha}$ if item deleted |
| --- | --- | --- | --- |
| Item 1 | $20$ | $50$ | $9/10 = 0.9000$ |
| Item 2 | $26$ | $68$ | $63/68 \approx 0.9265$ |
| Item 3 | $22$ | $60$ | $19/20 = 0.9500$ |
| Item 4 | $22$ | $60$ | $19/20 = 0.9500$ |

Dropping Item 1 causes the largest drop in $\hat{\alpha}$ (from $0.9487$ to $0.9000$), showing that Item 1 contributes strongly to total-score coherence, while dropping Item 3 or Item 4 leaves $\hat{\alpha}$ essentially unchanged ($0.9500$).

## Assumptions and limits

1. **Essential tau-equivalence for exact reliability.** Cronbach's alpha equals true reliability $\rho_{XX'}$ only when all items have identical true-score loadings and uncorrelated errors. When loadings vary noticeably across items, report McDonald's $\omega_t$ alongside (or instead of) $\alpha$ {{cite:mcdonald1999}} {{cite:sijtsma2009}}.
2. **Uncorrelated measurement errors.** Shared wording, method effects, or repeated-measures carryover create positive error covariances that bias $\alpha$ upward, invalidating the lower-bound interpretation.
3. **Continuous or approximately interval item scores.** Ordinal Likert items with few categories (such as $2$–$4$ levels) or strong floor/ceiling skewness can attenuate Pearson covariances and sample $\hat{\alpha}$; polychoric-based ordinal reliability or item response theory models are preferable in such cases.
4. **Reverse-coded items must be recoded first.** Failing to reverse-score negatively keyed items introduces negative inter-item covariances and can produce severely understated or even negative $\hat{\alpha}$.
5. **Sample-size sensitivity and confidence intervals.** In small samples, $\hat{\alpha}$ has substantial sampling variability and should be reported with a confidence interval (such as Feldt's $F$-based interval under normality or a nonparametric bootstrap interval).

## Connections

- **Classical test theory and [variance](variance.qmd) decomposition:** $\alpha$ translates the identity $\mathrm{Var}(\sum Y_j) = \sum \mathrm{Var}(Y_j) + \sum_{j \ne \ell}\mathrm{Cov}(Y_j, Y_\ell)$ directly into a reliability bound.
- **Two-way ANOVA and intraclass correlation:** In a two-way random-effects (or mixed-effects) subjects-by-items design without interaction, $\hat{\alpha}$ equals the consistency intraclass correlation coefficient $\mathrm{ICC}(C, k) = (\mathrm{MS}_{\text{subjects}} - \mathrm{MS}_{\text{error}}) / \mathrm{MS}_{\text{subjects}}$.
- **Kuder–Richardson Formula 20:** The exact binary-item specialization of $\alpha$ when $Y_j \in \{0, 1\}$ {{cite:kuder_richardson1937}}.
- **McDonald's $\omega_t$ and [factor analysis](factor-analysis.qmd):** Generalizes reliability from essentially tau-equivalent items to congeneric single-factor and bifactor scales without assuming equal loadings {{cite:mcdonald1999}} {{cite:sijtsma2009}}.

## Check yourself

### Exercise 1: Computing Cronbach's alpha from summary variances

A $5$-item attitude scale yields individual item sample variances $s_1^2 = 1.2$, $s_2^2 = 1.5$, $s_3^2 = 1.3$, $s_4^2 = 1.6$, and $s_5^2 = 1.4$, and a total-score sample variance of $s_X^2 = 20.0$. Compute $\hat{\alpha}$ and the average inter-item covariance $\bar{c}$.

::: {.callout-tip collapse="true"}
### Answer

The sum of item variances is $\sum_{j=1}^5 s_j^2 = 1.2 + 1.5 + 1.3 + 1.6 + 1.4 = 7.0$. With $k = 5$ and $s_X^2 = 20.0$:

$$\hat{\alpha} = \frac{5}{5 - 1}\left(1 - \frac{7.0}{20.0}\right) = \frac{5}{4} \cdot \frac{13}{20} = \frac{13}{16} = 0.8125.$$

The sum of the $k(k - 1) = 20$ off-diagonal covariances is $20.0 - 7.0 = 13.0$, so the average inter-item covariance is

$$\bar{c} = \frac{13.0}{20} = 0.65.$$
:::

### Exercise 2: Kuder–Richardson Formula 20 for a binary quiz

A $4$-item pass/fail quiz has item pass rates $p_1 = 0.50$, $p_2 = 0.60$, $p_3 = 0.70$, and $p_4 = 0.80$, and a population-denominator total-score variance of $\sigma_X^2 = 1.60$. Compute $\mathrm{KR}\text{-}20$.

::: {.callout-tip collapse="true"}
### Answer

The individual binary item variances are $p_j(1 - p_j)$:

$$0.50(0.50) + 0.60(0.40) + 0.70(0.30) + 0.80(0.20) = 0.25 + 0.24 + 0.21 + 0.16 = 0.86.$$

Applying $\mathrm{KR}\text{-}20$ with $k = 4$ and $\sigma_X^2 = 1.60$:

$$\mathrm{KR}\text{-}20 = \frac{4}{3}\left(1 - \frac{0.86}{1.60}\right) = \frac{4}{3} \cdot \frac{0.74}{1.60} = \frac{37}{60} \approx 0.6167.$$
:::

### Exercise 3: High alpha on a strictly two-dimensional scale

Two completely independent $10$-item subscales (zero correlation between any item in subscale A and any item in subscale B) each have uniform within-subscale inter-item correlation $r = 0.50$. If all $20$ standardized items are summed into a single composite score, compute $\alpha_{\text{std}}$ and explain why the result cautions against equating high alpha with unidimensionality.

::: {.callout-tip collapse="true"}
### Answer

Across $k = 20$ items there are $20 \times 19 = 380$ ordered off-diagonal pairs. Each $10$-item subscale contributes $10 \times 9 = 90$ within-subscale pairs with correlation $0.50$ ($180$ pairs in total), while the remaining $200$ between-subscale pairs have correlation $0$. Thus the average inter-item correlation is

$$\bar{r} = \frac{180 \times 0.50}{380} = \frac{90}{380} = \frac{9}{38} \approx 0.2368.$$

Substituting into standardized alpha:

$$\alpha_{\text{std}} = \frac{20(9/38)}{1 + 19(9/38)} = \frac{90/19}{11/2} = \frac{180}{209} \approx 0.8612.$$

Even though the scale comprises two completely orthogonal constructs, $\alpha_{\text{std}} \approx 0.8612$ exceeds common $0.80$ benchmarks—demonstrating that high Cronbach's alpha cannot verify unidimensionality.
:::
