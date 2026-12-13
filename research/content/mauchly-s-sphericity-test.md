---
title: "Mauchly's sphericity test"
subtitle: "Likelihood-ratio test of equal difference variances in repeated-measures ANOVA and epsilon degree-of-freedom corrections"
date: "2026-12-13"
categories: [Statistical inference]
summary: "Definition of the sphericity condition in repeated-measures designs, Mauchly's W likelihood-ratio statistic, Bartlett–Box chi-square approximation, Greenhouse–Geisser and Huynh–Feldt epsilon adjustments, distinction from compound symmetry, worked k = 3 example, assumptions/limits, connections, and exercises."
---

## Lead context

Mauchly's sphericity test is a multivariate likelihood-ratio hypothesis test used in repeated-measures analysis of variance to check whether the variances of all pairwise differences between within-subject conditions are equal. When a study measures the same subjects under three or more conditions, the standard univariate repeated-measures F-test relies on this sphericity condition so that the test statistic follows an exact F-distribution under the null hypothesis of equal condition means.

If sphericity is violated, the conventional univariate F-test becomes anti-conservative, inflating the Type I error rate above the nominal significance level. Mauchly's test evaluates the ratio of the geometric mean to the arithmetic mean of the eigenvalues of the orthonormalized contrast covariance matrix, producing a statistic W between zero and one that equals one under exact sample sphericity and approaches zero as departures grow severe.

Originally introduced by Mauchly for testing whether a multivariate normal covariance matrix is proportional to the identity matrix, the test is commonly paired with degree-of-freedom adjustments developed by Box, Greenhouse and Geisser, and Huynh and Feldt. Because Mauchly's test is sensitive to non-normality and can be underpowered in small samples yet overly sensitive in large samples, modern practice frequently applies the Greenhouse–Geisser or Huynh–Feldt epsilon correction directly rather than gating it on a preliminary significance test.

## Definition — Sphericity, Mauchly's W, and epsilon corrections

Suppose $n$ independent subjects are each measured under $k \ge 3$ within-subject conditions, yielding multivariate observations $\mathbf{Y}_1, \dots, \mathbf{Y}_n \in \mathbb{R}^k$ with population $k \times k$ covariance matrix $\Sigma$ and sample covariance matrix $S$ (computed with $d = n - 1$ error degrees of freedom in a one-way repeated-measures design). (When $k = 2$, there is only one pairwise difference $Y_1 - Y_2$, so sphericity holds automatically.)

### The sphericity condition

Let $C$ be any $(k - 1) \times k$ **orthonormal contrast matrix**, meaning its rows are orthogonal to the constant vector ($C \mathbf{1}_k = \mathbf{0}$) and mutually orthonormal ($C C^\top = I_p$, where $p = k - 1$). The population covariance matrix $\Sigma$ satisfies **sphericity** (also called the **Huynh–Feldt condition**) if and only if {{cite:mauchly1940}} {{cite:box1954_ii}}

$$C \Sigma C^\top = \lambda I_p \quad \text{for some } \lambda > 0.$$

Equivalently, every pairwise difference between conditions has the same variance:

$$\operatorname{Var}(Y_a - Y_b) = \Sigma_{aa} + \Sigma_{bb} - 2\Sigma_{ab} = 2\lambda \quad \text{for all } a \ne b.$$

Note that the value of $W$ and all sphericity indices depend only on the eigenvalues of $S_C = C S C^\top$ and are invariant to the particular choice of orthonormal contrast matrix $C$.

### Mauchly's W statistic and chi-square approximation

Let $S_C = C S C^\top$ be the $p \times p$ sample covariance matrix of the orthonormalized contrasts, with eigenvalues $\hat{\lambda}_1, \dots, \hat{\lambda}_p > 0$. **Mauchly's $W$ statistic** tests $H_0: C\Sigma C^\top = \lambda I_p$ against the general positive-definite alternative $H_1$ and is defined as {{cite:mauchly1940}}

$$W = \frac{\det(S_C)}{\bigl(\operatorname{tr}(S_C) / p\bigr)^p} = \frac{\prod_{j=1}^{p} \hat{\lambda}_j}{\left(\frac{1}{p}\sum_{j=1}^{p} \hat{\lambda}_j\right)^p}.$$

By the inequality of arithmetic and geometric means, $0 < W \le 1$, with $W = 1$ if and only if $\hat{\lambda}_1 = \dots = \hat{\lambda}_p$.

Under multivariate [normality](normal-distribution.qmd) and $H_0$, the Bartlett–Box chi-square approximation transforms $W$ into

$$\chi^2_{\mathrm{M}} = -d(1 - f)\ln W, \qquad f = \frac{2p^2 + p + 2}{6 p d},$$

which is referred to a chi-square distribution with

$$\nu = \frac{p(p + 1)}{2} - 1 = \frac{k(k - 1)}{2} - 1$$

degrees of freedom {{cite:mauchly1940}} {{cite:box1954_ii}}. In the special case $k = 3$ ($p = 2$), $f = 1/d$, $\nu = 2$, and $\chi^2_{\mathrm{M}} = -(d - 1)\ln W$ follows an **exact** $\chi^2_2$ distribution under $H_0$, with exact survival function $p\text{-value} = \exp(-\chi^2_{\mathrm{M}}/2) = W^{(d-1)/2}$.

### Greenhouse–Geisser and Huynh–Feldt corrections

When sphericity fails, Box {{cite:box1954_ii}} showed that the repeated-measures $F$-statistic is approximately distributed as $F\bigl(\varepsilon(k - 1),\; \varepsilon(k - 1)(n - 1)\bigr)$, where the population sphericity parameter $\varepsilon \in [1/p, 1]$ measures how close $C\Sigma C^\top$ is to a scalar multiple of $I_p$.

- **Greenhouse–Geisser estimator** {{cite:greenhouse_geisser1959}}: replaces $\Sigma$ with the sample contrast covariance $S_C$:

$$\hat{\varepsilon}_{\mathrm{GG}} = \frac{\bigl(\operatorname{tr}(S_C)\bigr)^2}{p\,\operatorname{tr}(S_C^2)} = \frac{\left(\sum_{j=1}^{p} \hat{\lambda}_j\right)^2}{p \sum_{j=1}^{p} \hat{\lambda}_j^2} \in \left[\frac{1}{k - 1},\; 1\right].$$

- **Huynh–Feldt estimator** {{cite:huynh_feldt1976}}: corrects the downward bias of $\hat{\varepsilon}_{\mathrm{GG}}$ when true $\varepsilon$ is close to $1$ (in a one-way design with $n$ subjects and $p = k - 1$):

$$\tilde{\varepsilon}_{\mathrm{HF}} = \min\!\left(1,\; \frac{n p\,\hat{\varepsilon}_{\mathrm{GG}} - 2}{p\bigl(n - 1 - p\,\hat{\varepsilon}_{\mathrm{GG}}\bigr)}\right).$$

Both corrections multiply the numerator and denominator degrees of freedom of the within-subject $F$-test by $\hat{\varepsilon}$ (leaving the observed $F$-ratio unchanged while raising the critical threshold and $p$-value).

## Properties — Sphericity versus compound symmetry and practical guidance

### Compound symmetry is sufficient but not necessary

A covariance matrix exhibits **compound symmetry** when all diagonal variances are equal ($\Sigma_{aa} = \sigma^2$) and all off-diagonal covariances are equal ($\Sigma_{ab} = \rho\sigma^2$ for $a \ne b$). Every compound-symmetric matrix satisfies sphericity, because $\operatorname{Var}(Y_a - Y_b) = 2\sigma^2(1 - \rho)$ is constant across all pairs. However, sphericity is strictly weaker: a covariance matrix can have unequal variances and unequal covariances yet still yield identical pairwise difference variances, as shown in Exercise 1 below.

### Bias–power trade-off between epsilon estimators

Because $\hat{\varepsilon}_{\mathrm{GG}}$ is a plug-in estimator, it tends to underestimate $\varepsilon$ when true sphericity is nearly satisfied, making the Greenhouse–Geisser $F$-test slightly conservative. Huynh and Feldt {{cite:huynh_feldt1976}} derived $\tilde{\varepsilon}_{\mathrm{HF}}$ as a ratio of unbiased estimators of the numerator and denominator, reducing conservatism when $\varepsilon > 0.75$ at the cost of occasionally exceeding $1$ (hence the truncation at $1$) and being slightly liberal under severe violations. A common heuristic is to use $\hat{\varepsilon}_{\mathrm{GG}}$ when $\hat{\varepsilon}_{\mathrm{GG}} < 0.75$ and $\tilde{\varepsilon}_{\mathrm{HF}}$ otherwise—or simply report Greenhouse–Geisser unconditionally.

## Worked example

A cognitive psychology experiment tests $n = 21$ independent participants ($d = n - 1 = 20$) across $k = 3$ memory-load conditions ($p = k - 1 = 2$). After applying an orthonormal contrast matrix $C$, the $2 \times 2$ sample contrast covariance matrix is

$$S_C = \begin{pmatrix} 5 & 3 \\ 3 & 5 \end{pmatrix}.$$

### Step 1: Eigenvalues and Mauchly's W

The trace and determinant of $S_C$ are $\operatorname{tr}(S_C) = 5 + 5 = 10$ and $\det(S_C) = 25 - 9 = 16$, giving eigenvalues $\hat{\lambda}_1 = 8$ and $\hat{\lambda}_2 = 2$. Mauchly's statistic is

$$W = \frac{\det(S_C)}{\bigl(\operatorname{tr}(S_C)/2\bigr)^2} = \frac{16}{(10/2)^2} = \frac{16}{25} = 0.64.$$

### Step 2: Bartlett–Box chi-square test

With $p = 2$ and $d = 20$, the degrees of freedom and scaling factor are

$$\nu = \frac{2(3)}{2} - 1 = 2, \qquad f = \frac{2(2^2) + 2 + 2}{6(2)(20)} = \frac{12}{240} = \frac{1}{20} = 0.05,$$

so $d(1 - f) = 20(0.95) = 19$ and

$$\chi^2_{\mathrm{M}} = -19 \ln(0.64) = 38 \ln\!\left(\frac{5}{4}\right) \approx 8.4795.$$

Because $p = 2$, the $\chi^2_2$ null distribution is exact, yielding

$$p\text{-value} = \exp\!\left(-\frac{\chi^2_{\mathrm{M}}}{2}\right) = (0.64)^{19/2} = (0.8)^{19} \approx 0.0144.$$

At $\alpha = 0.05$, we reject $H_0$ and conclude that sphericity is violated.

### Step 3: Greenhouse–Geisser and Huynh–Feldt corrections

Using $\operatorname{tr}(S_C^2) = \hat{\lambda}_1^2 + \hat{\lambda}_2^2 = 8^2 + 2^2 = 68$, the Greenhouse–Geisser estimate is

$$\hat{\varepsilon}_{\mathrm{GG}} = \frac{10^2}{2 \times 68} = \frac{100}{136} = \frac{25}{34} \approx 0.7353.$$

The Huynh–Feldt estimate is

$$\tilde{\varepsilon}_{\mathrm{HF}} = \min\!\left(1,\; \frac{21(2)(25/34) - 2}{2\bigl(20 - 2(25/34)\bigr)}\right) = \frac{491}{630} \approx 0.7794.$$

Rather than using the unadjusted repeated-measures degrees of freedom $(\mathrm{df}_1, \mathrm{df}_2) = (2, 40)$, the Greenhouse–Geisser correction adjusts them to $(1.47,\; 29.41)$, while the Huynh–Feldt correction adjusts them to $(1.56,\; 31.17)$.

## Assumptions and limits

1. **Multivariate normality.** Mauchly's $W$ is notoriously sensitive to departures from multivariate [normality](normal-distribution.qmd)—especially heavy tails (positive kurtosis), which inflate Type I error rates of the sphericity test even when sphericity holds {{cite:huynh_feldt1976}}.
2. **Sample-size dependence.** Like other preliminary assumption tests, Mauchly's test has low power to detect meaningful sphericity violations when $n$ is small, yet rejects trivial, practically harmless departures when $n$ is large.
3. **Avoid two-stage testing.** Conditionally applying an epsilon correction only when Mauchly's $p < 0.05$ degrades overall Type I error control. Applying Greenhouse–Geisser (or Huynh–Feldt) by default—or using a multivariate approach (MANOVA) or linear mixed-effects model—avoids this pitfall {{cite:greenhouse_geisser1959}} {{cite:huynh_feldt1976}}.
4. **Requires $k \ge 3$ and $d \ge p$.** Sphericity is vacuous for $k = 2$, and $S_C$ is singular (forcing $W = 0$) whenever the error degrees of freedom $d$ are smaller than $p = k - 1$.

## Connections

- **[Paired samples](paired-samples.qmd):** A repeated-measures design with $k = 2$ conditions reduces to a paired $t$-test on the single difference $Y_1 - Y_2$, where sphericity holds automatically.
- **[Normal distribution](normal-distribution.qmd):** Both the exact null distribution of Mauchly's $W$ and the validity of the univariate repeated-measures $F$-test rely on multivariate normality of the within-subject contrasts {{cite:mauchly1940}} {{cite:box1954_ii}}.
- **[Correlation](correlation.qmd) and [intraclass correlation](intraclass-correlation.qmd):** Equal pairwise correlations with equal variances define compound symmetry, a special case of sphericity closely linked to intraclass correlation models.

## Check yourself

### Exercise 1: Sphericity without compound symmetry

Consider the $3 \times 3$ positive-definite covariance matrix

$$\Sigma = \begin{pmatrix} 1 & 1 & 2 \\ 1 & 3 & 3 \\ 2 & 3 & 5 \end{pmatrix}.$$

Explain why $\Sigma$ does not satisfy compound symmetry, yet prove that it satisfies sphericity by computing $\operatorname{Var}(Y_a - Y_b)$ for all three pairs and verifying $C \Sigma C^\top = I_2$ for an orthonormal contrast matrix $C$.

::: {.callout-tip collapse="true"}
### Answer

The diagonal variances are $1, 3, 5$ (not equal) and the off-diagonal covariances are $1, 2, 3$ (not equal), so $\Sigma$ violates compound symmetry.

However, the three pairwise difference variances are

$$\operatorname{Var}(Y_1 - Y_2) = 1 + 3 - 2(1) = 2,$$
$$\operatorname{Var}(Y_1 - Y_3) = 1 + 5 - 2(2) = 2,$$
$$\operatorname{Var}(Y_2 - Y_3) = 3 + 5 - 2(3) = 2.$$

All pairwise differences share the common variance $2$, so sphericity holds with $\lambda = 1$. Using the orthonormal Helmert contrast matrix

$$C = \begin{pmatrix} 1/\sqrt{2} & -1/\sqrt{2} & 0 \\ 1/\sqrt{6} & 1/\sqrt{6} & -2/\sqrt{6} \end{pmatrix},$$

direct matrix multiplication yields $C \Sigma C^\top = I_2$, confirming equal eigenvalues $\lambda_1 = \lambda_2 = 1$, $W = 1$, and $\varepsilon = 1$.
:::

### Exercise 2: Bounds on the Greenhouse–Geisser parameter

Using the Cauchy–Schwarz inequality and non-negativity of eigenvalues $\lambda_1, \dots, \lambda_p \ge 0$ (not all zero), prove that for $k$ repeated-measures conditions ($p = k - 1$),

$$\frac{1}{k - 1} \le \varepsilon_{\mathrm{GG}} = \frac{\left(\sum_{j=1}^p \lambda_j\right)^2}{p \sum_{j=1}^p \lambda_j^2} \le 1,$$

and compute the lower bound for $k = 4$.

::: {.callout-tip collapse="true"}
### Answer

For the upper bound, apply the Cauchy–Schwarz inequality to the vectors $(\lambda_1, \dots, \lambda_p)$ and $(1, \dots, 1)$:

$$\left(\sum_{j=1}^p \lambda_j \cdot 1\right)^2 \le \left(\sum_{j=1}^p \lambda_j^2\right)\left(\sum_{j=1}^p 1^2\right) = p \sum_{j=1}^p \lambda_j^2 \implies \varepsilon_{\mathrm{GG}} \le 1,$$

with equality if and only if $\lambda_1 = \dots = \lambda_p$ (sphericity).

For the lower bound, since $\lambda_j \ge 0$, expanding the square of the sum yields

$$\left(\sum_{j=1}^p \lambda_j\right)^2 = \sum_{j=1}^p \lambda_j^2 + 2 \sum_{i < j} \lambda_i \lambda_j \ge \sum_{j=1}^p \lambda_j^2 \implies \varepsilon_{\mathrm{GG}} \ge \frac{1}{p} = \frac{1}{k - 1},$$

attained when a single eigenvalue is positive and all remaining $p - 1$ eigenvalues are zero. For $k = 4$ ($p = 3$), the lower bound is $1/3 \approx 0.3333$.
:::

### Exercise 3: Mauchly's W and Greenhouse–Geisser epsilon for four conditions

In a repeated-measures study with $n = 16$ subjects ($d = 15$) and $k = 4$ conditions ($p = 3$), the $3 \times 3$ orthonormalized contrast covariance matrix $S_C$ has eigenvalues $\hat{\lambda}_1 = 6$, $\hat{\lambda}_2 = 2$, and $\hat{\lambda}_3 = 1$. Compute Mauchly's $W$, the Bartlett–Box $\chi^2_{\mathrm{M}}$ statistic, its degrees of freedom $\nu$, and $\hat{\varepsilon}_{\mathrm{GG}}$.

::: {.callout-tip collapse="true"}
### Answer

The trace and determinant are $\operatorname{tr}(S_C) = 6 + 2 + 1 = 9$ (average eigenvalue $9/3 = 3$) and $\det(S_C) = 6 \times 2 \times 1 = 12$. Thus

$$W = \frac{12}{3^3} = \frac{12}{27} = \frac{4}{9} \approx 0.4444.$$

The Bartlett–Box scaling factor and degrees of freedom are

$$f = \frac{2(3^2) + 3 + 2}{6(3)(15)} = \frac{23}{270}, \qquad d(1 - f) = 15 - \frac{23}{18} = \frac{247}{18} \approx 13.7222, \qquad \nu = \frac{3(4)}{2} - 1 = 5.$$

Therefore

$$\chi^2_{\mathrm{M}} = -\frac{247}{18} \ln\!\left(\frac{4}{9}\right) = \frac{247}{9} \ln\!\left(\frac{3}{2}\right) \approx 11.1278.$$

Finally, $\operatorname{tr}(S_C^2) = 6^2 + 2^2 + 1^2 = 41$, giving the Greenhouse–Geisser estimate

$$\hat{\varepsilon}_{\mathrm{GG}} = \frac{9^2}{3 \times 41} = \frac{81}{123} = \frac{27}{41} \approx 0.6585.$$
:::
