## Lead context

A **chi-squared goodness-of-fit test** evaluates whether a single sample of independent categorical observations is consistent with a hypothesised probability distribution across mutually exclusive, exhaustive cells.{{cite:pearson1900}} (pp. 157–164){{cite:cochran1952}} (Part I, pp. 315–318) Comparing observed cell counts against expected counts, Karl Pearson's quadratic discrepancy statistic weights each squared deviation inversely by its null variance scale so that, as sample size grows under a fully specified null model, the test statistic converges in distribution to a [chi-squared distribution](chi-squared-distribution.qmd) with degrees of freedom equal to the number of categories minus one.{{cite:pearson1900}} (pp. 164–166){{cite:agresti2002}} (Ch. 1, §1.5.1, pp. 21–22)

When the null hypothesis specifies a parametric family with unknown parameters rather than fixed cell probabilities, estimating those parameters from the grouped cell counts imposes one additional linear constraint per parameter on the asymptotic residuals and reduces the limiting degrees of freedom accordingly — a correction established by Ronald A. Fisher in 1922 after Pearson's original derivation omitted the loss of degrees of freedom from estimation.{{cite:fisher1922}} (pp. 87–91){{cite:cochran1952}} (Part I, pp. 317–320) If instead parameters are estimated from ungrouped raw data before binning, Herman Chernoff and Erich L. Lehmann proved in 1954 that the limiting null law lies strictly between the reduced and unreduced chi-squared laws, making the naive reduced reference distribution anti-conservative.{{cite:chernoff_lehmann1954}} (pp. 579–584)

Because the chi-squared reference law is strictly an asymptotic approximation to the exact [multinomial](multinomial-distribution.qmd) sampling distribution of the test statistic, its accuracy depends on the magnitude of the expected cell counts rather than total sample size alone.{{cite:cochran1952}} (Part II, pp. 328–331){{cite:cochran1954}} (pp. 417–420) This overview synthesises the assumptions, degrees-of-freedom rules, exact-versus-approximate behaviour, and power-divergence alternatives across both the [known-probabilities](chi-squared-test-with-known-cell-probabilities.qmd) and [estimated-parameters](chi-squared-test-with-estimated-parameters.qmd) regimes.

## Motivating example — Testing a Mendelian $9:3:3:1$ ratio

In a dihybrid genetic cross with independent assortment, four phenotype classes are predicted to occur in the ratio $9:3:3:1$, giving the completely specified null probability vector $p_0 = (9/16,\, 3/16,\, 3/16,\, 1/16)$.{{cite:agresti2002}} (Ch. 1, §1.5.1, p. 22) Suppose $n = 160$ offspring are classified independently into the four phenotypes, yielding observed counts $O = (102,\, 24,\, 21,\, 13)$. Under $H_0: p = p_0$, the expected counts are $E = n p_0 = (90,\, 30,\, 30,\, 10)$:

| Phenotype class $j$ | Null probability $p_{0,j}$ | Observed $O_j$ | Expected $E_j$ | Deviation $O_j - E_j$ | Contribution $(O_j - E_j)^2 / E_j$ |
|---|---:|---:|---:|---:|---:|
| $1$ | $9/16 = 0.5625$ | $102$ | $90$ | $+12$ | $144/90 = 1.60$ |
| $2$ | $3/16 = 0.1875$ | $24$ | $30$ | $-6$ | $36/30 = 1.20$ |
| $3$ | $3/16 = 0.1875$ | $21$ | $30$ | $-9$ | $81/30 = 2.70$ |
| $4$ | $1/16 = 0.0625$ | $13$ | $10$ | $+3$ | $9/10 = 0.90$ |
| **Total** | **$1$** | **$160$** | **$160$** | **$0$** | **$X^2 = 32/5 = 6.40$** |

Every expected count satisfies $E_j \ge 10$, so the $\chi^2$ approximation is well within its reliable regime.{{cite:cochran1954}} (pp. 418–420) Because all four cell probabilities are specified in advance ($s = 0$) and the four deviations must sum to $0$, there are $\nu = k - 1 = 3$ degrees of freedom. The $95\%$ quantile of $\chi^2_3$ is $\chi^2_{3;\,0.95} \approx 7.815$; since $X^2 = 6.40 < 7.815$, the data do not provide statistically significant evidence against the $9:3:3:1$ model at the $5\%$ level. Notice that class $4$ contributes $0.90$ from a deviation of only $+3$ because $E_4 = 10$ is small, whereas class $1$ contributes $1.60$ from a deviation four times as large ($+12$) because $E_1 = 90$ is nine times larger.

## Intuition

A vector of cell counts $(O_1, \dots, O_k)$ from $n$ independent trials follows a $\mathrm{Multinomial}(n; p_1, \dots, p_k)$ distribution, so each marginal count has mean $E_j = n p_j$ and variance $n p_j(1 - p_j)$, while distinct cells are negatively correlated with $\Cov(O_j, O_\ell) = -n p_j p_\ell$ because $\sum_{j=1}^k O_j = n$ is fixed.{{cite:agresti2002}} (Ch. 1, §1.2.2, p. 6) Standardising each deviation by $\sqrt{E_j}$ forms the vector $Z$ with components $Z_j = (O_j - E_j)/\sqrt{E_j}$, whose covariance matrix is $I_k - \sqrt{p}\sqrt{p}^\top$, where $\sqrt{p} = (\sqrt{p_1}, \dots, \sqrt{p_k})^\top$ is a unit vector ($\|\sqrt{p}\|_2^2 = \sum p_j = 1$).

Because $I_k - \sqrt{p}\sqrt{p}^\top$ is an orthogonal projection matrix of rank $k - 1$ onto the $(k - 1)$-dimensional hyperplane orthogonal to $\sqrt{p}$, the multivariate central limit theorem implies that $Z$ converges in distribution to a standard multivariate normal vector projected onto that $(k - 1)$-dimensional subspace. The squared Euclidean norm of a standard normal vector projected onto a $(k - 1)$-dimensional subspace is a sum of $k - 1$ independent squared standard normal variables — hence $X^2 = \|Z\|_2^2 \xrightarrow{d} \chi^2_{k-1}$.{{cite:pearson1900}} (pp. 160–165){{cite:cochran1952}} (Part I, pp. 316–317) When $s$ parameters are estimated efficiently from the cell counts, the fitted probabilities absorb $s$ additional orthogonal directions of variation inside that hyperplane, projecting $Z$ onto a $(k - 1 - s)$-dimensional subspace and reducing the limiting law to $\chi^2_{k-1-s}$.{{cite:fisher1922}} (pp. 87–91){{cite:cochran1952}} (Part I, pp. 317–320)

## Definition

Let $O = (O_1, \dots, O_k) \sim \mathrm{Multinomial}(n; p_1, \dots, p_k)$ denote the observed counts across $k \ge 2$ mutually exclusive, exhaustive categories with $\sum_{j=1}^k O_j = n$.

### Simple null hypothesis (known cell probabilities)

To test $H_0: p = p_0 = (p_{0,1}, \dots, p_{0,k})$ with $p_{0,j} > 0$ and $\sum_{j=1}^k p_{0,j} = 1$ against $H_1: p \neq p_0$, define the expected counts $E_j = n p_{0,j}$ and **Pearson's goodness-of-fit statistic**{{cite:pearson1900}} (eq. iv, p. 164){{cite:agresti2002}} (Ch. 1, §1.5.1, p. 22)

$$X^2 = \sum_{j=1}^k \frac{(O_j - E_j)^2}{E_j} = \sum_{j=1}^k \frac{O_j^2}{E_j} - n.$$

Under $H_0$, as $n \to \infty$ with $k$ and $p_0$ fixed, $X^2 \xrightarrow{d} \chi^2_{k-1}$, and the large-sample upper-tail $p$-value is $\mathbb{P}(\chi^2_{k-1} \ge x_{\text{obs}}^2)$.{{cite:pearson1900}} (pp. 164–166)

### Composite null hypothesis (estimated parameters)

To test $H_0: p = p(\theta)$ for some $\theta \in \Theta \subset \mathbb{R}^s$ ($0 < s < k - 1$), let $\hat{\theta}$ be the grouped-data maximum likelihood estimator (maximising $\sum_{j=1}^k O_j \ln p_j(\theta)$) or an asymptotically equivalent minimum-chi-squared estimator, and set $\hat{E}_j = n p_j(\hat{\theta})$.{{cite:fisher1922}} (pp. 88–91){{cite:cochran1952}} (Part I, pp. 318–320) Under standard regularity conditions (smoothness and full column rank $s$ of the Jacobian $\partial p / \partial \theta$ at the true interior $\theta_0$),

$$X^2 = \sum_{j=1}^k \frac{(O_j - \hat{E}_j)^2}{\hat{E}_j} \xrightarrow{d} \chi^2_{k - 1 - s}.$$

### Likelihood-ratio ($G^2$) and Cressie–Read power-divergence family

Pearson's $X^2$ and the multinomial [likelihood-ratio](likelihood-ratio-test.qmd) statistic $G^2 = 2\sum_{j=1}^k O_j \ln(O_j / E_j)$ are members of Noel Cressie and Timothy R. C. Read's one-parameter **power-divergence family** indexed by $\lambda \in \mathbb{R}$:{{cite:cressie_read1984}} (§2, eq. 2.1, pp. 441–442)

$$2n\,I^\lambda(O/n : p_0) = \frac{2}{\lambda(\lambda + 1)}\sum_{j=1}^k O_j \left[\left(\frac{O_j}{E_j}\right)^\lambda - 1\right],$$

with continuous limits at $\lambda = 0$ (the deviance $G^2$) and $\lambda = -1$ (the modified log-likelihood ratio). Setting $\lambda = 1$ recovers Pearson's $X^2$, $\lambda = -1/2$ gives the Freeman–Tukey statistic, and $\lambda = 2/3$ is the Cressie–Read compromise statistic. All members share the same $\chi^2_{k-1}$ (or $\chi^2_{k-1-s}$) limiting null distribution, though their finite-sample convergence speeds differ when expected counts are small.{{cite:cressie_read1984}} (§§2–4, pp. 442–452)

## Properties — Exact finite-sample moments, exact vs. asymptotic tests, and degrees-of-freedom rules

### Exact finite-sample mean and variance under a simple null

Although the $\chi^2_{k-1}$ distribution is only asymptotic, the first two moments of $X^2$ under $H_0: O \sim \mathrm{Multinomial}(n; p_0)$ are known **exactly** for every finite sample size $n \ge 1$.{{cite:cochran1952}} (Part II, p. 329) Because $O_j \sim \mathrm{Binomial}(n, p_{0,j})$ has $\Var(O_j) = n p_{0,j}(1 - p_{0,j})$,

$$\E[X^2] = \sum_{j=1}^k \frac{\E[(O_j - n p_{0,j})^2]}{n p_{0,j}} = \sum_{j=1}^k (1 - p_{0,j}) = k - 1$$

identically for all $n \ge 1$ — matching the $\chi^2_{k-1}$ mean without error. The exact finite-sample variance, however, carries an $O(1/n)$ discrepancy controlled by the smallest expected counts $E_j = n p_{0,j}$:

$$\Var(X^2) = 2(k - 1) + \frac{1}{n}\left(\sum_{j=1}^k \frac{1}{p_{0,j}} - k^2 - 2k + 2\right) = 2(k - 1) + \sum_{j=1}^k \frac{1}{E_j} - \frac{k^2 + 2k - 2}{n}.$$

This exact identity explains *why* small expected counts break the $\chi^2_{k-1}$ approximation: whenever a single cell has tiny $E_j = n p_{0,j} \ll 1$, the term $1/E_j$ inflates $\Var(X^2)$ well above the asymptotic variance $2(k - 1)$ and induces severe right skewness.

### Exact multinomial test versus asymptotic $\chi^2$ approximation

Under a simple null $H_0: p = p_0$, the exact sampling distribution of $X^2$ is discrete, supported on the $\binom{n + k - 1}{k - 1}$ compositions of $n$ into $k$ non-negative integers, with exact upper-tail $p$-value

$$p_{\text{exact}} = \sum_{\substack{o_1 + \dots + o_k = n \\ X^2(o) \ge x_{\text{obs}}^2}} \frac{n!}{o_1! \cdots o_k!}\, p_{0,1}^{o_1} \cdots p_{0,k}^{o_k}.$$

When $k = 2$, this reduces to the exact two-sided [binomial test](binomial-test.qmd). For small $n$ or sparse cells, $p_{\text{exact}}$ and the asymptotic $\chi^2_{k-1}$ $p$-value can diverge markedly. For example, take $k = 3$, $n = 10$, and $p_0 = (0.8,\, 0.1,\, 0.1)$, giving expected counts $E = (8,\, 1,\, 1)$ (two cells below $5$). Observing $O = (6,\, 4,\, 0)$ yields $X^2 = \frac{(6 - 8)^2}{8} + \frac{(4 - 1)^2}{1} + \frac{(0 - 1)^2}{1} = 0.5 + 9 + 1 = 10.5$. The asymptotic $\chi^2_2$ survival probability is $e^{-10.5/2} = e^{-5.25} \approx 0.00525$, whereas the exact finite-sample variance is $\Var(X^2) = 4 + \frac{1}{10}(1.25 + 10 + 10 - 9 - 6 + 2) = 4.825 > 4$, reflecting heavier finite-sample tails than $\chi^2_2$; evaluating $p_{\text{exact}}$ directly (or by Monte Carlo resampling from $\mathrm{Multinomial}(n; p_0)$) avoids relying on the asymptotic tail.{{cite:cochran1952}} (Part II, pp. 328–331){{cite:cressie_read1984}} (§4, pp. 449–452)

### Expected-count guidelines (Cochran's rules)

William G. Cochran systematically studied the accuracy of the $\chi^2$ approximation in 1952 and 1954 and cautioned against treating "$E_j \ge 5$ in every cell" as an absolute threshold:{{cite:cochran1952}} (Part II, pp. 328–331){{cite:cochran1954}} (pp. 418–420)

- **Conservative standard rule:** every cell satisfies $E_j \ge 5$ (reliable for virtually all smooth null vectors, though stricter than necessary when $k$ is moderate or large).
- **Cochran's practical rule:** at least $80\%$ of cells satisfy $E_j \ge 5$ and no cell has $E_j < 1$ (for unimodal distributions or tables with $\nu \ge 2$, Cochran showed that a single tail cell with $E_j \approx 1$ rarely distorts the $5\%$ critical value appreciably, whereas cells with $E_j < 1$ should be pooled with adjacent categories *before* inspecting observed outcomes, or replaced by an exact/Monte Carlo multinomial test).{{cite:cochran1954}} (pp. 418–420)

### Degrees of freedom under grouped versus ungrouped estimation

Three distinct degrees-of-freedom regimes must be separated:

1. **Known probabilities ($s = 0$):** $\nu = k - 1$.{{cite:pearson1900}} (p. 165)
2. **Parameters estimated from the grouped cell counts ($s$ free parameters):** $\nu = k - 1 - s$, provided $k - 1 - s \ge 1$ and estimation is asymptotically efficient for the grouped multinomial likelihood (maximum likelihood or minimum chi-squared).{{cite:fisher1922}} (pp. 88–91){{cite:cochran1952}} (Part I, pp. 318–320)
3. **Parameters estimated from ungrouped raw data before binning (Chernoff–Lehmann regime):** if $\tilde{\theta}$ is the ungrouped MLE (for example, computing the sample mean $\bar{y}$ and sample variance $s_y^2$ from raw continuous data before grouping into $k$ histogram bins), then $X^2(\tilde{\theta})$ does **not** converge to $\chi^2_{k-1-s}$; instead, Chernoff and Lehmann proved that{{cite:chernoff_lehmann1954}} (Theorem 1, pp. 580–584)

$$X^2(\tilde{\theta}) \xrightarrow{d} \chi^2_{k - 1 - s} + \sum_{m=1}^s \lambda_m Z_m^2,$$

where $Z_1, \dots, Z_s$ are independent $\mathcal{N}(0, 1)$ variables independent of $\chi^2_{k-1-s}$ and $0 \le \lambda_m < 1$ are eigenvalues measuring the information lost by grouping. Consequently, the true asymptotic $p$-value lies strictly between the $\chi^2_{k-1-s}$ and $\chi^2_{k-1}$ tail probabilities: using $\chi^2_{k-1-s}$ rejects too often (inflated Type I error), whereas using $\chi^2_{k-1}$ is conservative.

## Worked example — Testing Hardy–Weinberg equilibrium with an estimated allele frequency

In population genetics, a biallelic locus with allele $A$ frequency $\theta \in (0, 1)$ is in Hardy–Weinberg equilibrium when the three genotypes $(AA,\, Aa,\, aa)$ have probabilities $p(\theta) = (\theta^2,\, 2\theta(1 - \theta),\, (1 - \theta)^2)$. Suppose $n = 100$ individuals are genotyped independently with observed counts $O = (45,\, 30,\, 25)$.

### 1. Grouped-data maximum likelihood estimation

Because the allele frequency $\theta$ is unknown ($s = 1$), we maximise the multinomial log-likelihood

$$\ell(\theta) = 45 \ln(\theta^2) + 30 \ln(2\theta(1 - \theta)) + 25 \ln((1 - \theta)^2) = (2O_1 + O_2)\ln\theta + (O_2 + 2O_3)\ln(1 - \theta) + \text{const.}$$

Setting $\ell'(\theta) = 0$ yields the exact closed-form grouped MLE

$$\hat{\theta} = \frac{2O_1 + O_2}{2n} = \frac{2(45) + 30}{200} = \frac{120}{200} = \frac{3}{5} = 0.60.$$

### 2. Fitted expected counts and Pearson's $X^2$

Substituting $\hat{\theta} = 3/5$ gives fitted probabilities $\hat{p} = (9/25,\, 12/25,\, 4/25) = (0.36,\, 0.48,\, 0.16)$ and fitted expected counts $\hat{E} = n\hat{p} = (36,\, 48,\, 16)$:

| Genotype | Formula $p_j(\theta)$ | Observed $O_j$ | Fitted $\hat{E}_j$ | Deviation $O_j - \hat{E}_j$ | Contribution $(O_j - \hat{E}_j)^2 / \hat{E}_j$ |
|---|---|---:|---:|---:|---:|
| $AA$ | $\theta^2$ | $45$ | $36$ | $+9$ | $81/36 = 9/4 = 2.2500$ |
| $Aa$ | $2\theta(1 - \theta)$ | $30$ | $48$ | $-18$ | $324/48 = 27/4 = 6.7500$ |
| $aa$ | $(1 - \theta)^2$ | $25$ | $16$ | $+9$ | $81/16 = 5.0625$ |
| **Total** | **$1$** | **$100$** | **$100$** | **$0$** | **$X^2 = 225/16 = 14.0625$** |

Every fitted expected count satisfies $\hat{E}_j \ge 16$, well above Cochran's threshold. Because $k = 3$ categories are constrained by both the total sample size ($1$) and the grouped MLE $\hat{\theta}$ ($s = 1$), the degrees of freedom are $\nu = k - 1 - s = 3 - 1 - 1 = 1$. Comparing $X^2 = 14.0625$ against $\chi^2_{1;\,0.95} \approx 3.841$ (and $\chi^2_{1;\,0.999} \approx 10.828$) provides strong evidence against Hardy–Weinberg equilibrium, driven by a marked deficit of heterozygotes ($30$ observed vs. $48$ expected) and a corresponding excess of both homozygotes. Note that if one erroneously used $\nu = k - 1 = 2$, the critical value would be inflated from $3.841$ to $\chi^2_{2;\,0.95} \approx 5.991$, making the test overly conservative.

### Your turn

In a second sample of $n = 100$ individuals at a biallelic locus, the observed genotype counts for $(AA,\, Aa,\, aa)$ are $O = (20,\, 40,\, 40)$.

1. Compute the grouped-data maximum likelihood estimate $\hat{\theta}$ of the $A$ allele frequency.
2. Calculate the fitted expected counts $\hat{E} = (\hat{E}_1, \hat{E}_2, \hat{E}_3)$ under Hardy–Weinberg equilibrium.
3. Compute Pearson's $X^2$ statistic, state the degrees of freedom $\nu$, and determine whether Hardy–Weinberg equilibrium is rejected at the $\alpha = 0.05$ significance level ($\chi^2_{1;\,0.95} \approx 3.841$).

::: {.callout-tip collapse="true" title="Answer"}

1. The grouped MLE is $\hat{\theta} = \frac{2O_1 + O_2}{2n} = \frac{2(20) + 40}{200} = \frac{80}{200} = \frac{2}{5} = 0.40$.
2. The fitted probabilities are $\hat{p} = (0.4^2,\, 2(0.4)(0.6),\, 0.6^2) = (0.16,\, 0.48,\, 0.36)$, giving expected counts $\hat{E} = (16,\, 48,\, 36)$ (all $\ge 16$).
3. The deviations are $O - \hat{E} = (+4,\, -8,\, +4)$, so $X^2 = \frac{4^2}{16} + \frac{(-8)^2}{48} + \frac{4^2}{36} = 1 + \frac{4}{3} + \frac{4}{9} = \frac{25}{9} \approx 2.7778$. With $k = 3$ categories and $s = 1$ estimated parameter, $\nu = 3 - 1 - 1 = 1$. Since $X^2 \approx 2.7778 < 3.841$, we do not reject Hardy–Weinberg equilibrium at the $5\%$ level.

:::

## Common misconceptions

### Applying the $X^2$ formula to proportions or percentages instead of raw counts

Pearson's $X^2$ scales linearly with the total sample size $n$: multiplying all observed and expected counts by a constant $c > 0$ multiplies $X^2$ by $c$ without changing the underlying relative frequencies. Converting the motivating Mendelian counts $O = (102, 24, 21, 13)$ ($n = 160$, $X^2 = 6.40$) into percentages $(63.75, 15.00, 13.125, 8.125)$ against expected percentages $(56.25, 18.75, 18.75, 6.25)$ scales the statistic by $100/160 = 5/8$ to $X^2_{\%} = 4.00$ — artificially shrinking $X^2$ when $n > 100$ and inflating it when $n < 100$. Always enter raw integer counts $O_j$ and $E_j = n p_j$.{{cite:agresti2002}} (Ch. 1, §1.5.1, p. 22)

### Treating "$E_j \ge 5$ in every cell" as an exact threshold

The rule "$E_j \ge 5$ for all $j$" is a conservative rule of thumb, not a sharp mathematical boundary.{{cite:cochran1952}} (Part II, pp. 328–331){{cite:cochran1954}} (pp. 418–420) Conversely, even when $n$ is large, a single rare category with $E_j = 0.1$ can dominate $X^2$ if just one observation lands there, contributing $(1 - 0.1)^2 / 0.1 = 8.1$ from a single case and driving $\Var(X^2)$ far above $2(k - 1)$ through the $1/E_j$ term. When expected counts are very small, combine cells on pre-specified substantive grounds or use an exact multinomial test rather than blindly applying the asymptotic $\chi^2$ table.

### Subtracting $s$ degrees of freedom after ungrouped estimation

Subtracting $s$ from $k - 1$ requires parameters to be estimated from the *grouped* cell counts. Plugging ungrouped MLEs into a binned Pearson statistic produces the Chernoff–Lehmann mixture $\chi^2_{k-1-s} + \sum_{m=1}^s \lambda_m Z_m^2$, which is stochastically larger than $\chi^2_{k-1-s}$ and inflates Type I error.{{cite:chernoff_lehmann1954}} (pp. 579–584) For testing continuous distributions directly without arbitrary binning or the Chernoff–Lehmann penalty, empirical distribution function tests such as the [Kolmogorov–Smirnov test](kolmogorov-smirnov-test.qmd) (or Anderson–Darling / Lilliefors variants when parameters are estimated) are generally preferred.{{cite:cochran1952}} (Part IV, pp. 335–338)

### Treating a non-significant or tiny $X^2$ as proof of the null model

Pearson's $X^2$ is an omnibus test that treats all category permutations identically: it discards any natural ordering among bins and therefore has lower power than directional or smooth tests against systematic shifts or trends.{{cite:cochran1952}} (Part III–IV, pp. 333–339){{cite:cochran1954}} (pp. 420–425) Failing to reject $H_0$ in a small sample merely reflects insufficient power to detect modest departures. At the opposite extreme, because $\E[X^2] = k - 1$, an implausibly small $X^2$ far in the left tail of $\chi^2_{k-1}$ signals underdispersion, positive dependence, or data smoothing rather than "superior fit" — the basis of Fisher's famous scrutiny of Mendel's experimental counts.

## Assumptions and limits

1. **Independent multinomial (or conditioned Poisson) sampling.** Observations must be independent draws from the same categorical distribution with fixed total $n$ (or independent [Poisson](poisson-distribution.qmd) counts conditioned on their sum $n$). Clustering, repeated measurements on the same subject, or overdispersed counts violate $\Var(O_j) = n p_j(1 - p_j)$ and inflate $X^2$ under the null.{{cite:agresti2002}} (Ch. 1, §1.5.1, pp. 21–22)
2. **Mutually exclusive and exhaustive categories.** Every observation must fall into exactly one of the $k$ categories so that $\sum_{j=1}^k O_j = n$ and $\sum_{j=1}^k p_j = 1$. Categories must be defined prior to inspecting the data; post-hoc pooling of cells with small observed counts invalidates the null distribution.
3. **Asymptotic validity requires adequate expected counts.** The $\chi^2_\nu$ law is an asymptotic limit as $n \to \infty$ with fixed $k$ and $p_j > 0$. Under sparse regimes ($E_j < 1$ or many cells below $5$), exact multinomial enumeration or Monte Carlo simulation should replace the $\chi^2$ approximation.{{cite:cochran1954}} (pp. 418–420){{cite:cressie_read1984}} (§4, pp. 449–452)
4. **Sensitivity to bin boundaries for continuous data.** Applying a chi-squared goodness-of-fit test to a continuous distribution requires partitioning the support into $k$ intervals. Different bin counts or cutpoints can alter $X^2$ and its $p$-value substantially while discarding within-bin information.{{cite:cochran1952}} (Part II, pp. 331–333)

## Connections

- [Chi-squared test with known cell probabilities](chi-squared-test-with-known-cell-probabilities.qmd) — the detailed simple-null ($s = 0$, $\nu = k - 1$) case, including the quadratic-form derivation from the multinomial central limit theorem.
- [Chi-squared test with estimated parameters](chi-squared-test-with-estimated-parameters.qmd) — the composite-null ($s > 0$, $\nu = k - 1 - s$) theory for grouped maximum likelihood estimation.
- [Chi-squared test of independence](chi-squared-test-of-independence.qmd) — the two-way contingency-table analogue testing $p_{ij} = p_{i+} p_{+j}$ with $(r - 1)(c - 1)$ degrees of freedom.
- [Pearson statistic](pearson-statistic.qmd) and [Pearson chi-squared approximation](pearson-chi-squared-approximation.qmd) — the algebraic structure of $X^2$ and its asymptotic convergence to $\chi^2_\nu$.
- [Observed and expected counts](observed-and-expected-counts.qmd) — how cell expectations $E_j = n p_j$ and Pearson residuals $(O_j - E_j)/\sqrt{E_j}$ localise which categories drive a large $X^2$.
- [Multinomial distribution](multinomial-distribution.qmd) and [chi-squared distribution](chi-squared-distribution.qmd) — the exact finite-sample sampling law of the count vector $O$ versus the asymptotic reference law of $X^2$.
- [Likelihood-ratio test](likelihood-ratio-test.qmd) — the $G^2 = 2\sum O_j \ln(O_j / E_j)$ alternative ($\lambda = 0$ in the Cressie–Read power-divergence family), which is asymptotically equivalent to $X^2$ under $H_0$.
- [Binomial test](binomial-test.qmd) and [Kolmogorov–Smirnov test](kolmogorov-smirnov-test.qmd) — exact two-category discrete testing ($k = 2$) and bin-free continuous goodness-of-fit testing, respectively.

## Check yourself

1. A six-sided die is rolled $n = 120$ times, yielding observed counts $O = (14,\, 22,\, 18,\, 26,\, 20,\, 20)$ for faces $1$ through $6$. Compute Pearson's $X^2$ statistic for testing fairness ($p_j = 1/6$ for all $j$), state the degrees of freedom $\nu$, and explain why no formal table lookup is even needed to see that the data do not reject fairness at $\alpha = 0.05$.

::: {.callout-tip collapse="true" title="Answer"}

Under fairness, $E_j = 120/6 = 20$ for every face, giving deviations $O - E = (-6,\, +2,\, -2,\, +6,\, 0,\, 0)$. Thus $X^2 = \frac{36 + 4 + 4 + 36 + 0 + 0}{20} = \frac{80}{20} = 4$. With $k = 6$ faces and $s = 0$ estimated parameters, $\nu = 6 - 1 = 5$. Because the exact null expectation is $\E[X^2] = \nu = 5$, an observed value $X^2 = 4$ is actually *below* the null mean (and well below $\chi^2_{5;\,0.95} \approx 11.07$), so there is no evidence against fairness.

:::

2. For $k = 3$ categories with known null probabilities $p_0 = (1/2,\, 1/4,\, 1/4)$ and sample size $n = 20$, compute the exact finite-sample mean $\E[X^2]$ and variance $\Var(X^2)$ of Pearson's $X^2$, and compare them with the asymptotic $\chi^2_2$ mean and variance.

::: {.callout-tip collapse="true" title="Answer"}

Here $k = 3$ and $E = (10,\, 5,\, 5)$, so the exact finite-sample mean is $\E[X^2] = k - 1 = 2$, matching the $\chi^2_2$ mean identically. Since $\sum_{j=1}^3 p_{0,j}^{-1} = 2 + 4 + 4 = 10$ and $k^2 + 2k - 2 = 9 + 6 - 2 = 13$, the exact finite-sample variance is $\Var(X^2) = 2(3 - 1) + \frac{10 - 13}{20} = 4 - \frac{3}{20} = \frac{77}{20} = 3.85$, which is very close to (and slightly below) the asymptotic $\chi^2_2$ variance of $2(2) = 4$.

:::

3. Explain why plugging ungrouped maximum likelihood estimates (such as $\bar{y}$ and $s_y^2$ from raw normal data) into a binned chi-squared goodness-of-fit statistic and evaluating it against $\chi^2_{k - 1 - s}$ inflates the Type I error rate.

::: {.callout-tip collapse="true" title="Answer"}

The $\chi^2_{k - 1 - s}$ limit holds only when the $s$ parameters are estimated efficiently from the *grouped* cell counts (minimising $X^2$ or maximising the multinomial likelihood), which removes exactly $s$ full degrees of freedom from the asymptotic quadratic form. An ungrouped MLE uses within-bin information that is not optimised for the binned cells, leaving a residual positive quadratic term $\sum_{m=1}^s \lambda_m Z_m^2$ ($0 \le \lambda_m < 1$) on top of $\chi^2_{k - 1 - s}$. Because the true limiting law is stochastically larger than $\chi^2_{k - 1 - s}$, comparing the statistic to $\chi^2_{k - 1 - s}$ critical values yields too-small $p$-values and rejects true null models more often than the nominal level $\alpha$.

:::

## History

Karl Pearson introduced the $\chi^2$ goodness-of-fit test in *Philosophical Magazine* in 1900, deriving the quadratic form $X^2$ from the multivariate normal approximation to multinomial deviations and tabulating its upper-tail probabilities — a landmark paper widely regarded as the beginning of modern hypothesis testing.{{cite:pearson1900}} (pp. 157–175) Pearson initially held that estimating parameters from the sample did not alter the degrees of freedom, prompting a celebrated controversy with Ronald A. Fisher. In *Journal of the Royal Statistical Society* in 1922, Fisher resolved the question by demonstrating geometrically that each linear constraint or efficiently estimated parameter removes one degree of freedom, establishing the $\nu = k - 1 - s$ rule and the $(r - 1)(c - 1)$ rule for contingency tables.{{cite:fisher1922}} (pp. 87–94)

In two influential expository papers in *The Annals of Mathematical Statistics* in 1952 and *Biometrics* in 1954, William G. Cochran synthesised the distribution theory, relaxed overly rigid minimum expected-count cutoffs, and catalogued directional alternatives and orthogonal partitions of $X^2$.{{cite:cochran1952}} (pp. 315–345){{cite:cochran1954}} (pp. 417–451) In 1954, Herman Chernoff and Erich L. Lehmann proved that using ungrouped maximum likelihood estimates in a binned $\chi^2$ test yields a weighted mixture strictly between $\chi^2_{k-1-s}$ and $\chi^2_{k-1}$.{{cite:chernoff_lehmann1954}} (pp. 579–586) Three decades later, Noel Cressie and Timothy R. C. Read unified Pearson's $X^2$, the likelihood-ratio deviance $G^2$, and the Freeman–Tukey statistic within the continuous power-divergence family in *Journal of the Royal Statistical Society, Series B* in 1984.{{cite:cressie_read1984}} (pp. 440–464)
