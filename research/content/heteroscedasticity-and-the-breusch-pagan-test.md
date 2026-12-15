---
title: "Heteroscedasticity and the Breusch–Pagan test"
subtitle: "Non-constant error variance in linear regression, effects on OLS efficiency and standard errors, and the Breusch–Pagan, Koenker, Cook–Weisberg, and White tests"
date: "2026-12-15"
categories: [Statistical inference]
summary: "Definitions of homoscedasticity and heteroscedasticity in linear regression; consequences for OLS unbiasedness, Gauss–Markov efficiency, and covariance estimation; derivation of the Breusch–Pagan Lagrange multiplier test and Koenker's studentized nR^2 modification; comparison with Cook–Weisberg and White's tests and HC standard errors; worked numerical example; assumptions and limits; connections; and exercises."
---

## Lead context

Heteroscedasticity (also spelled heteroskedasticity) refers to a violation of the constant-variance assumption in linear regression, occurring when the conditional variance of the error term varies across observations or levels of the predictors. Its counterpart, homoscedasticity, requires the error variance to be identical for every observation.

While ordinary least squares coefficient estimates remain unbiased and consistent under heteroscedasticity when the conditional mean is correctly specified, the classical ordinary least squares variance estimator becomes biased and inconsistent, invalidating standard errors, confidence intervals, and hypothesis tests; furthermore, ordinary least squares is no longer the minimum-variance linear unbiased estimator. The Breusch–Pagan test—together with Koenker's studentized modification, the Cook–Weisberg score test, and White's general test—provides a formal Lagrange multiplier diagnostic for detecting non-constant error variance from regression residuals.

## Intuition

In a regression of household expenditure on income, low-income households face tight budget constraints and therefore exhibit small spending deviations around the regression line, whereas high-income households have wide discretionary leeway and display much larger dispersion. Plotting the residuals against income or fitted values produces a characteristic fan or funnel shape rather than a horizontal band of uniform width.

This non-uniform spread does not tilt the regression line systematically upward or downward, because positive and negative errors still average to zero at every income level. What it does distort is the reliability of each observation as a source of information about the slope. Observations with huge error variance carry far less precision than observations with tight variance, yet [ordinary least squares](ordinary-least-squares.qmd) gives every observation equal weight. Even more importantly, the usual variance formula pools all squared residuals into a single scalar estimate of error variance, ignoring whether the largest errors occur at high-leverage covariate values or near the center of the data. Detecting whether squared residuals vary systematically with the predictors—the core idea of the Breusch–Pagan test—tells the analyst whether the equal-variance assumption is tenable.

## Definition — Heteroscedasticity, Breusch–Pagan, and Koenker statistics

### Homoscedasticity and heteroscedasticity

Consider the linear regression model for $n$ observations,
$$
Y_i = \mathbf{x}_i^\top \boldsymbol{\beta} + \varepsilon_i, \qquad i = 1, \dots, n,
$$
written in matrix form as $\mathbf{Y} = \mathbf{X}\boldsymbol{\beta} + \boldsymbol{\varepsilon}$, where $\mathbf{X}$ is an $n \times p$ design matrix of full column rank $p$ (typically including an intercept column of ones), $\boldsymbol{\beta} \in \mathbb{R}^p$ is the parameter vector, and $\boldsymbol{\varepsilon} = (\varepsilon_1, \dots, \varepsilon_n)^\top$ is the vector of unobserved errors with $\E[\boldsymbol{\varepsilon} \mid \mathbf{X}] = \mathbf{0}$ and mutually uncorrelated components ($\mathrm{Cov}(\varepsilon_i, \varepsilon_j \mid \mathbf{X}) = 0$ for $i \neq j$).

Let $\sigma_i^2 = \mathrm{Var}(\varepsilon_i \mid \mathbf{X}) = \E[\varepsilon_i^2 \mid \mathbf{X}]$ denote the conditional error variance of observation $i$, so that the conditional covariance matrix is diagonal:
$$
\boldsymbol{\Omega} = \mathrm{Cov}(\boldsymbol{\varepsilon} \mid \mathbf{X}) = \mathrm{diag}(\sigma_1^2, \sigma_2^2, \dots, \sigma_n^2).
$$

- **Homoscedasticity** holds when $\sigma_i^2 = \sigma^2$ for all $i = 1, \dots, n$, so $\boldsymbol{\Omega} = \sigma^2 \mathbf{I}_n$, as assumed in the classical [normal linear model](normal-linear-model.qmd).
- **Heteroscedasticity** holds when $\sigma_i^2$ is not constant across $i$, i.e. there exist indices $i, j$ such that $\sigma_i^2 \neq \sigma_j^2$.

### Consequences for OLS estimation and inference

Let $\hat{\boldsymbol{\beta}} = (\mathbf{X}^\top \mathbf{X})^{-1}\mathbf{X}^\top \mathbf{Y}$ be the [ordinary least squares](ordinary-least-squares.qmd) estimator and $\mathbf{e} = \mathbf{Y} - \mathbf{X}\hat{\boldsymbol{\beta}} = (\mathbf{I}_n - \mathbf{H})\boldsymbol{\varepsilon}$ the vector of [residuals](error-and-residual.qmd), where $\mathbf{H} = \mathbf{X}(\mathbf{X}^\top \mathbf{X})^{-1}\mathbf{X}^\top$ is the hat matrix.

1. **Unbiasedness and consistency are preserved.** Because $\hat{\boldsymbol{\beta}} - \boldsymbol{\beta} = (\mathbf{X}^\top \mathbf{X})^{-1}\mathbf{X}^\top \boldsymbol{\varepsilon}$ and $\E[\boldsymbol{\varepsilon} \mid \mathbf{X}] = \mathbf{0}$, it follows immediately that $\E[\hat{\boldsymbol{\beta}} \mid \mathbf{X}] = \boldsymbol{\beta}$ regardless of $\boldsymbol{\Omega}$ (see [least squares estimators are unbiased](least-squares-estimators-are-unbiased.qmd)). Under standard regularity conditions ensuring $n^{-1}\mathbf{X}^\top \mathbf{X} \to \mathbf{Q}$ (positive definite) and $n^{-1}\mathbf{X}^\top \boldsymbol{\Omega} \mathbf{X} \to \mathbf{V}$, $\hat{\boldsymbol{\beta}}$ remains consistent and asymptotically normal.
2. **Loss of efficiency.** The Gauss–Markov theorem requires $\boldsymbol{\Omega} = \sigma^2 \mathbf{I}_n$. Under heteroscedasticity, the minimum-variance linear unbiased estimator is weighted least squares (WLS),
   $$
   \hat{\boldsymbol{\beta}}_{\text{WLS}} = (\mathbf{X}^\top \boldsymbol{\Omega}^{-1} \mathbf{X})^{-1}\mathbf{X}^\top \boldsymbol{\Omega}^{-1}\mathbf{Y},
   $$
   which weights each observation inversely by its error variance $\sigma_i^2$. The difference $\mathrm{Cov}(\hat{\boldsymbol{\beta}} \mid \mathbf{X}) - \mathrm{Cov}(\hat{\boldsymbol{\beta}}_{\text{WLS}} \mid \mathbf{X})$ is positive semidefinite, so OLS is generally inefficient.
3. **Invalid classical covariance and inference.** The true conditional covariance matrix of $\hat{\boldsymbol{\beta}}$ is the sandwich form
   $$
   \mathrm{Cov}(\hat{\boldsymbol{\beta}} \mid \mathbf{X}) = (\mathbf{X}^\top \mathbf{X})^{-1}\mathbf{X}^\top \boldsymbol{\Omega} \mathbf{X}(\mathbf{X}^\top \mathbf{X})^{-1},
   $$
   whereas the classical OLS covariance estimator is $\widehat{\mathrm{Cov}}_{\text{OLS}}(\hat{\boldsymbol{\beta}}) = s^2 (\mathbf{X}^\top \mathbf{X})^{-1}$ with $s^2 = \mathbf{e}^\top \mathbf{e}/(n-p)$ (see [sampling distribution of the OLS estimator](sampling-distribution-of-the-ols-estimator.qmd)). When $\sigma_i^2$ correlates positively with leverage (larger variances at extreme predictor values), $s^2(\mathbf{X}^\top \mathbf{X})^{-1}$ typically underestimates true [standard errors](standard-error.qmd), producing overly narrow [confidence intervals](confidence-interval.qmd) and inflated Type I error rates for $t$-tests and [Wald tests](wald-test.qmd). When $\sigma_i^2$ is largest near the center of the covariates, classical standard errors can be overly conservative instead.

### The Breusch–Pagan test

Breusch and Pagan modeled heteroscedasticity through a parametric variance function {{cite:breusch_pagan1979}} (pp. 1287–1290):
$$
\sigma_i^2 = h(\mathbf{z}_i^\top \boldsymbol{\alpha}), \qquad \mathbf{z}_i = (1, z_{i1}, \dots, z_{iq})^\top,
$$
where $h(\cdot)$ is a twice continuously differentiable positive function independent of $i$, $\boldsymbol{\alpha} = (\alpha_0, \alpha_1, \dots, \alpha_q)^\top \in \mathbb{R}^{q+1}$, and $\mathbf{z}_i$ is a vector of $q$ variance-determining covariates (often the non-constant predictors in $\mathbf{x}_i$, or functions of the fitted values). The null hypothesis of homoscedasticity is
$$
H_0 : \alpha_1 = \alpha_2 = \dots = \alpha_q = 0,
$$
under which $\sigma_i^2 = h(\alpha_0) = \sigma^2$ is constant. Because the Lagrange multiplier (score) test is evaluated solely at $H_0$, the test statistic does not depend on the functional form of $h(\cdot)$, provided $h'(\alpha_0) \neq 0$ {{cite:breusch_pagan1979}} (p. 1289).

Under the additional assumption that $\varepsilon_i \sim \mathcal{N}(0, \sigma_i^2)$ independently, let $e_i$ be the OLS residuals from the main regression and define the maximum likelihood variance estimator under $H_0$,
$$
\hat{\sigma}^2 = \frac{1}{n}\sum_{i=1}^n e_i^2, \qquad g_i = \frac{e_i^2}{\hat{\sigma}^2}.
$$
Regress $g_i$ by OLS on $\mathbf{z}_i = (1, z_{i1}, \dots, z_{iq})^\top$ and let $\mathrm{ESS}_g = \sum_{i=1}^n (\hat{g}_i - \bar{g})^2$ denote the explained sum of squares of this auxiliary regression (noting $\bar{g} = 1$). The **original Breusch–Pagan statistic** is {{cite:breusch_pagan1979}} (p. 1289):
$$
\mathrm{BP}_{\text{orig}} = \frac{1}{2}\,\mathrm{ESS}_g = \frac{\mathrm{ESS}_u}{2\hat{\sigma}^4},
$$
where $\mathrm{ESS}_u$ is the explained sum of squares from regressing $u_i = e_i^2$ directly on $\mathbf{z}_i$. Under $H_0$, normality of $\varepsilon_i$, and standard regularity conditions,
$$
\mathrm{BP}_{\text{orig}} \xrightarrow{d} \chi^2_q \qquad \text{as } n \to \infty.
$$
Cook and Weisberg independently derived the same Gaussian score test specifically for $\sigma_i^2 = \sigma^2 \exp(\mathbf{z}_i^\top \boldsymbol{\alpha})$ and showed how the score statistic decomposes into additive variance-diagnostic components {{cite:cook_weisberg1983}} (pp. 1–4).

### Koenker's studentized modification

Koenker demonstrated that the asymptotic null distribution of $\mathrm{BP}_{\text{orig}}$ is highly sensitive to the normality assumption {{cite:koenker1981}} (pp. 107–111). Specifically, under $H_0$ for any i.i.d. error distribution with finite fourth moment $\mu_4 = \E[\varepsilon_i^4]$ and kurtosis $\kappa = \mu_4 / \sigma^4$, the variance of $\varepsilon_i^2$ is
$$
\mathrm{Var}(\varepsilon_i^2) = \mu_4 - \sigma^4 = (\kappa - 1)\sigma^4,
$$
which equals $2\sigma^4$ if and only if $\kappa = 3$ (the Gaussian value). Consequently, $\mathrm{BP}_{\text{orig}}$ actually converges in distribution to $\frac{\kappa - 1}{2}\chi^2_q$ under $H_0$ {{cite:koenker1981}} (p. 109). When errors are heavy-tailed ($\kappa > 3$), the factor $(\kappa - 1)/2 > 1$ causes $\mathrm{BP}_{\text{orig}}$ to over-reject $H_0$ severely; when errors are light-tailed ($\kappa < 3$), it under-rejects.

Replacing the Gaussian variance $2\hat{\sigma}^4$ in the denominator with the consistent empirical variance estimator $\hat{V} = \frac{1}{n}\sum_{i=1}^n (e_i^2 - \hat{\sigma}^2)^2 = \frac{1}{n}\mathrm{TSS}_u$ yields **Koenker's studentized Breusch–Pagan statistic** {{cite:koenker1981}} (p. 111):
$$
\mathrm{LM}_K = \frac{\mathrm{ESS}_u}{\hat{V}} = n \frac{\mathrm{ESS}_u}{\mathrm{TSS}_u} = n R_{\text{aux}}^2,
$$
where $R_{\text{aux}}^2$ is the unadjusted coefficient of determination from the auxiliary OLS regression of $e_i^2$ on $\mathbf{z}_i = (1, z_{i1}, \dots, z_{iq})^\top$. Under $H_0$ and finite fourth moments—without requiring normality—
$$
\mathrm{LM}_K = n R_{\text{aux}}^2 \xrightarrow{d} \chi^2_q \qquad \text{as } n \to \infty.
$$
Because $\mathrm{LM}_K$ is asymptotically distribution-free across error kurtoses and has the same local asymptotic power as $\mathrm{BP}_{\text{orig}}$ under normality, modern statistical software (such as `lmtest::bptest()` in R) defaults to Koenker's studentized version.

## Properties — Score derivation, White's test, and HC standard errors

### Derivation of the Lagrange multiplier score statistic

Under $\varepsilon_i \sim \mathcal{N}(0, h(\mathbf{z}_i^\top \boldsymbol{\alpha}))$, the log-likelihood is
$$
\ell(\boldsymbol{\beta}, \boldsymbol{\alpha}) = -\frac{n}{2}\ln(2\pi) - \frac{1}{2}\sum_{i=1}^n \ln h(\mathbf{z}_i^\top \boldsymbol{\alpha}) - \frac{1}{2}\sum_{i=1}^n \frac{(Y_i - \mathbf{x}_i^\top \boldsymbol{\beta})^2}{h(\mathbf{z}_i^\top \boldsymbol{\alpha})}.
$$
Differentiating with respect to $\boldsymbol{\alpha}$ and evaluating at the restricted MLE $(\hat{\boldsymbol{\beta}}, \hat{\alpha}_0, \mathbf{0})$—where $h(\hat{\alpha}_0) = \hat{\sigma}^2$ and $Y_i - \mathbf{x}_i^\top \hat{\boldsymbol{\beta}} = e_i$—gives the score vector {{cite:breusch_pagan1979}} (p. 1289):
$$
\mathbf{s}_{\boldsymbol{\alpha}} = \left.\frac{\partial \ell}{\partial \boldsymbol{\alpha}}\right|_{H_0} = \frac{h'(\hat{\alpha}_0)}{2\hat{\sigma}^2}\sum_{i=1}^n \mathbf{z}_i \left(\frac{e_i^2}{\hat{\sigma}^2} - 1\right) = \frac{h'(\hat{\alpha}_0)}{2\hat{\sigma}^2}\mathbf{Z}^\top (\mathbf{g} - \mathbf{1}_n),
$$
where $\mathbf{Z}$ is the $n \times (q+1)$ matrix with rows $\mathbf{z}_i^\top$ and $\mathbf{g} = (g_1, \dots, g_n)^\top$.

Because the cross-information block $\E[-\partial^2 \ell / (\partial \boldsymbol{\beta} \partial \boldsymbol{\alpha}^\top)]_{H_0} = \mathbf{0}$ (the errors are symmetric around zero, so $\E[\varepsilon_i] = 0$), the Fisher information matrix is block diagonal between $\boldsymbol{\beta}$ and $\boldsymbol{\alpha}$ {{cite:breusch_pagan1979}} (p. 1289). The $\boldsymbol{\alpha}$-block at $H_0$ is
$$
\mathcal{I}_{\boldsymbol{\alpha}\boldsymbol{\alpha}} = \frac{[h'(\alpha_0)]^2}{2\sigma^4}\,\mathbf{Z}^\top \mathbf{Z}.
$$
Forming the quadratic Lagrange multiplier statistic $\mathbf{s}_{\boldsymbol{\alpha}}^\top \mathcal{I}_{\boldsymbol{\alpha}\boldsymbol{\alpha}}^{-1}\mathbf{s}_{\boldsymbol{\alpha}}$ cancels $h'(\alpha_0)$ identically:
$$
\mathrm{BP}_{\text{orig}} = \frac{1}{2}(\mathbf{g} - \mathbf{1}_n)^\top \mathbf{Z}(\mathbf{Z}^\top \mathbf{Z})^{-1}\mathbf{Z}^\top (\mathbf{g} - \mathbf{1}_n) = \frac{1}{2}\mathrm{ESS}_g.
$$
The block diagonality explains why replacing unknown $\boldsymbol{\beta}$ by its OLS estimate $\hat{\boldsymbol{\beta}}$ does not alter the asymptotic $\chi^2_q$ distribution of the score statistic under $H_0$: the estimation error $\hat{\boldsymbol{\beta}} - \boldsymbol{\beta} = O_p(n^{-1/2})$ affects $\sum \mathbf{z}_i e_i^2$ only at $O_p(1)$ relative to the $O_p(n^{1/2})$ scale of the score, and vanishes asymptotically after normalization.

### Relationship to White's test and HC standard errors

White proposed both a heteroscedasticity-consistent covariance matrix estimator (HC0) and a direct omnibus test for heteroscedasticity {{cite:white1980}} (pp. 817–825):

- **White's test** is a special case of Koenker's $n R_{\text{aux}}^2$ test in which the auxiliary regressors $\mathbf{z}_i$ comprise all non-redundant terms among the original predictors, their squares, and their pairwise cross-products (i.e., the unique non-constant entries of $\mathbf{x}_i \mathbf{x}_i^\top$). It requires no prior specification of the variance covariates and detects non-monotonic patterns such as $\sigma_i^2 = \sigma_0^2 + \alpha x_i^2$ that a linear Breusch–Pagan test misses, at the cost of rapidly growing degrees of freedom ($q \le p(p+1)/2 - 1$) and reduced power in small samples {{cite:white1980}} (pp. 823–825).
- **Heteroscedasticity-consistent (HC) standard errors** use the [sandwich estimator](sandwich-estimator.qmd) to construct asymptotically valid inference without knowing the functional form of $\sigma_i^2$ {{cite:white1980}} (p. 820):
  $$
  \widehat{\mathrm{Cov}}_{\text{HC0}}(\hat{\boldsymbol{\beta}}) = (\mathbf{X}^\top \mathbf{X})^{-1}\left(\sum_{i=1}^n e_i^2 \mathbf{x}_i \mathbf{x}_i^\top\right)(\mathbf{X}^\top \mathbf{X})^{-1}.
  $$
  Common finite-sample refinements scale $e_i^2$ by $n/(n-p)$ (HC1), by $(1 - h_{ii})^{-1}$ (HC2), or by $(1 - h_{ii})^{-2}$ (HC3), where $h_{ii}$ is the $i$-th diagonal leverage of $\mathbf{H}$.

### Exact ratio between original and studentized statistics

For any dataset, the two Breusch–Pagan statistics satisfy the exact algebraic identity
$$
\frac{\mathrm{BP}_{\text{orig}}}{\mathrm{LM}_K} = \frac{\hat{V}}{2\hat{\sigma}^4} = \frac{\hat{\kappa} - 1}{2}, \qquad \text{where } \hat{\kappa} = \frac{\frac{1}{n}\sum_{i=1}^n e_i^4}{\hat{\sigma}^4}
$$
is the empirical kurtosis of the OLS residuals. Whenever $\hat{\kappa} > 3$, $\mathrm{BP}_{\text{orig}} > \mathrm{LM}_K$; whenever $\hat{\kappa} < 3$, $\mathrm{BP}_{\text{orig}} < \mathrm{LM}_K$.

### Comparison of heteroscedasticity tests

| Test | Auxiliary regressors $\mathbf{z}_i$ | Normality required? | Primary strength | Main limitation |
|---|---|---|---|---|
| Original Breusch–Pagan {{cite:breusch_pagan1979}} | User-chosen $q$ covariates (typically $\mathbf{x}_i$) | Yes ($\kappa = 3$) | Locally most powerful score test under Gaussian errors | Severe size distortion under non-normal kurtosis |
| Studentized Breusch–Pagan (Koenker) {{cite:koenker1981}} | User-chosen $q$ covariates (typically $\mathbf{x}_i$) | No (finite 4th moment) | Asymptotically valid under non-normality; simple $n R_{\text{aux}}^2$ | Misses non-linear variance patterns orthogonal to $\mathbf{z}_i$ |
| Cook–Weisberg score test {{cite:cook_weisberg1983}} | Fitted values $\hat{y}_i$ or specified $\mathbf{z}_i$ | Yes (score form) | 1-df focused test along fitted values; visual link to residual plots | Same kurtosis sensitivity as original BP unless studentized |
| White's test {{cite:white1980}} | Predictors, squares, and cross-products | No (finite 4th moment) | Omnibus detection of non-linear variance forms | Loses power rapidly as $p$ grows; can trigger on mean misspecification |

## Worked example

Consider $n = 8$ observations from a simple linear regression $Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$ with paired predictor values and observed responses:

| $i$ | $x_i$ | $y_i$ | $\hat{y}_i$ | $e_i$ | $e_i^2$ |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 16 | 15 | $+1$ | 1 |
| 2 | 1 | 14 | 15 | $-1$ | 1 |
| 3 | 2 | 22 | 20 | $+2$ | 4 |
| 4 | 2 | 18 | 20 | $-2$ | 4 |
| 5 | 3 | 28 | 25 | $+3$ | 9 |
| 6 | 3 | 22 | 25 | $-3$ | 9 |
| 7 | 4 | 34 | 30 | $+4$ | 16 |
| 8 | 4 | 26 | 30 | $-4$ | 16 |

1. **Main OLS fit:** The sample means are $\bar{x} = 2.5$ and $\bar{y} = 22.5$, with $\sum_{i=1}^8 (x_i - \bar{x})^2 = 10$ and $\sum_{i=1}^8 (x_i - \bar{x})(y_i - \bar{y}) = 50$. Thus $\hat{\beta}_1 = 50/10 = 5$ and $\hat{\beta}_0 = 22.5 - 5(2.5) = 10$, giving fitted values $\hat{y}_i = 10 + 5x_i$ and residuals $e_i = y_i - \hat{y}_i$ as listed above. The residual sum of squares is $\mathrm{RSS} = \sum_{i=1}^8 e_i^2 = 2(1 + 4 + 9 + 16) = 60$, so the MLE error variance under $H_0$ is $\hat{\sigma}^2 = 60/8 = 7.5$ (while the unbiased variance estimate is $s^2 = 60/6 = 10$).

2. **Auxiliary regression:** Regress $u_i = e_i^2$ on $(1, x_i)$, so $q = 1$. The mean of $u_i$ is $\bar{u} = \hat{\sigma}^2 = 7.5$, and the centered values $u_i - \bar{u}$ are $(-6.5, -6.5, -3.5, -3.5, 1.5, 1.5, 8.5, 8.5)$. Computing the sums of squares:
   $$
   \mathrm{TSS}_u = \sum_{i=1}^8 (u_i - \bar{u})^2 = 2(6.5^2 + 3.5^2 + 1.5^2 + 8.5^2) = 2(129) = 258,
   $$
   $$
   \sum_{i=1}^8 (x_i - \bar{x})(u_i - \bar{u}) = 2\bigl[(-1.5)(-6.5) + (-0.5)(-3.5) + (0.5)(1.5) + (1.5)(8.5)\bigr] = 2(25) = 50.
   $$
   Hence the auxiliary slope is $\hat{\gamma}_1 = 50/10 = 5$, the intercept is $\hat{\gamma}_0 = 7.5 - 5(2.5) = -5$, the explained sum of squares is $\mathrm{ESS}_u = \hat{\gamma}_1^2 \sum_{i=1}^8 (x_i - \bar{x})^2 = 25 \times 10 = 250$, and
   $$
   R_{\text{aux}}^2 = \frac{\mathrm{ESS}_u}{\mathrm{TSS}_u} = \frac{250}{258} = \frac{125}{129} \approx 0.9690.
   $$

3. **Test statistics and comparison:**
   - **Koenker's studentized Breusch–Pagan statistic:**
     $$
     \mathrm{LM}_K = n R_{\text{aux}}^2 = 8 \times \frac{125}{129} = \frac{1000}{129} \approx 7.7519.
     $$
     Comparing against the $\chi^2_1$ asymptotic reference distribution ($\chi^2_{1,0.95} \approx 3.8415$) gives $p = \mathbb{P}(\chi^2_1 \ge 7.7519) \approx 0.0054$, strongly rejecting homoscedasticity (noting that with $n = 8$, the $\chi^2_1$ approximation is rough and serves here to illustrate the algebra).
   - **Original Gaussian Breusch–Pagan statistic:**
     $$
     \mathrm{BP}_{\text{orig}} = \frac{\mathrm{ESS}_u}{2\hat{\sigma}^4} = \frac{250}{2(7.5)^2} = \frac{250}{112.5} = \frac{20}{9} \approx 2.2222 \qquad (p \approx 0.1360).
     $$
     The two statistics diverge sharply because the empirical residual variance $\hat{V} = 258/8 = 32.25$ is much smaller than the Gaussian assumption $2\hat{\sigma}^4 = 112.5$ (here $\hat{\kappa} = 1 + 32.25/56.25 = 118/75 \approx 1.573 < 3$), illustrating how strongly $\mathrm{BP}_{\text{orig}}$ depends on the fourth-moment normality assumption.

4. **Classical vs. HC standard errors:** For the slope $\hat{\beta}_1 = 5$, the classical OLS variance estimate is $\widehat{\mathrm{Var}}_{\text{OLS}}(\hat{\beta}_1) = s^2 / 10 = 1.000$ ($\mathrm{SE}_{\text{OLS}} = 1.000$). The White HC0 numerator is $\sum_{i=1}^8 (x_i - \bar{x})^2 e_i^2 = 2[2.25(1) + 0.25(4) + 0.25(9) + 2.25(16)] = 83$, giving $\widehat{\mathrm{Var}}_{\text{HC0}}(\hat{\beta}_1) = 83/100 = 0.830$ ($\mathrm{SE}_{\text{HC0}} \approx 0.911$) and, with the small-sample degree-of-freedom factor $n/(n-2) = 8/6$, $\widehat{\mathrm{Var}}_{\text{HC1}}(\hat{\beta}_1) = (8/6)(0.830) = 83/75 \approx 1.1067$ ($\mathrm{SE}_{\text{HC1}} \approx 1.052$).

## Assumptions and limits

1. **Confusing heteroscedasticity with mean misspecification:** Omitting a quadratic term or interaction from the regression mean pushes systematic structure into the residuals $e_i$, causing $e_i^2$ to correlate with $\mathbf{x}_i$ and triggering a significant Breusch–Pagan or White test even when the true errors are homoscedastic {{cite:white1980}} (p. 823). Always inspect residual-versus-fitted plots for curvature before treating a significant test as pure variance heterogeneity.
2. **Pre-test bias from conditional inference:** Using the Breusch–Pagan test as a binary gatekeeper ("use classical standard errors if $p > 0.05$, otherwise switch to HC standard errors") distorts the actual coverage of subsequent confidence intervals because the test has limited power in moderate samples. In observational and econometric applications where homoscedasticity is rarely guaranteed a priori, reporting HC2 or HC3 standard errors directly—rather than conditioning on a pre-test—is generally preferred.
3. **Using the unstudentized statistic with skewed or heavy-tailed data:** Because $\mathrm{BP}_{\text{orig}} \xrightarrow{d} \frac{\kappa - 1}{2}\chi^2_q$, moderate excess kurtosis (such as $\kappa = 5$) doubles the test statistic and produces false rejections far above the nominal level {{cite:koenker1981}} (p. 109). Use Koenker's studentized $n R_{\text{aux}}^2$ statistic by default.
4. **Asymptotic validity and finite-sample accuracy:** Both $\mathrm{BP}_{\text{orig}}$ and $\mathrm{LM}_K$ rely on asymptotic $\chi^2_q$ critical values. In small samples with high-leverage points or many auxiliary regressors $q$, the $F$-version of the auxiliary regression test or wild bootstrap $p$-values provide better finite-sample size control.

## Connections

- **[Ordinary least squares](ordinary-least-squares.qmd) and [least squares estimators are unbiased](least-squares-estimators-are-unbiased.qmd):** Heteroscedasticity leaves OLS unbiased and consistent, but breaks Gauss–Markov efficiency and invalidates classical variance formulas.
- **[Sandwich estimator](sandwich-estimator.qmd) and [standard error](standard-error.qmd):** White's HC0–HC3 covariance matrices apply the sandwich form to obtain asymptotically valid standard errors and [confidence intervals](confidence-interval.qmd) without specifying the variance function.
- **[Normal linear model](normal-linear-model.qmd) and [error and residual](error-and-residual.qmd):** The Breusch–Pagan test diagnoses departures from the constant-variance assumption $\boldsymbol{\Omega} = \sigma^2 \mathbf{I}_n$ by regressing squared OLS residuals on candidate variance covariates.
- **[Multicollinearity](multicollinearity.qmd) and [Wald test](wald-test.qmd):** Unlike multicollinearity—which inflates true variance via ill-conditioned $\mathbf{X}^\top \mathbf{X}$ while preserving valid classical standard errors—heteroscedasticity biases classical standard errors and Wald statistics directly.

## Check yourself

### Exercise 1: Comparing studentized and original Breusch–Pagan statistics

An OLS regression with an intercept and $q = 2$ predictors ($p = 3$) is fitted to $n = 60$ observations, yielding $\mathrm{RSS} = 120$. Regressing the squared residuals $e_i^2$ on the two predictors gives $R_{\text{aux}}^2 = 0.15$ and total sum of squares $\mathrm{TSS}_u = \sum_{i=1}^{60} (e_i^2 - \hat{\sigma}^2)^2 = 600$.

1. Compute $\hat{\sigma}^2$ and Koenker's studentized statistic $\mathrm{LM}_K$. Test homoscedasticity at $\alpha = 0.05$ using the exact $\chi^2_2$ survival function $\mathbb{P}(\chi^2_2 \ge t) = e^{-t/2}$.
2. Compute the original Gaussian Breusch–Pagan statistic $\mathrm{BP}_{\text{orig}}$ and explain quantitatively why it differs from $\mathrm{LM}_K$.

::: {.callout-tip collapse="true"}
### Answer

1. The MLE variance estimate under $H_0$ is $\hat{\sigma}^2 = \mathrm{RSS}/n = 120/60 = 2$. Koenker's studentized statistic is
   $$
   \mathrm{LM}_K = n R_{\text{aux}}^2 = 60 \times 0.15 = 9.0.
   $$
   Under $H_0$, $\mathrm{LM}_K \overset{a}{\sim} \chi^2_2$. The exact asymptotic $p$-value is $p = e^{-9/2} = e^{-4.5} \approx 0.0111$ (compared with the $\alpha = 0.05$ critical value $2\ln(20) \approx 5.9915$), so we reject homoscedasticity at the $5\%$ level.
2. The auxiliary explained sum of squares is $\mathrm{ESS}_u = R_{\text{aux}}^2 \cdot \mathrm{TSS}_u = 0.15 \times 600 = 90$, so
   $$
   \mathrm{BP}_{\text{orig}} = \frac{\mathrm{ESS}_u}{2\hat{\sigma}^4} = \frac{90}{2(2)^2} = \frac{90}{8} = 11.25 \qquad (p = e^{-11.25/2} \approx 0.0036).
   $$
   Because $\hat{V} = \mathrm{TSS}_u / n = 600/60 = 10$ exceeds the Gaussian benchmark $2\hat{\sigma}^4 = 8$ (corresponding to empirical residual kurtosis $\hat{\kappa} = 1 + 10/4 = 3.5 > 3$), the original statistic is inflated by the factor $\hat{V}/(2\hat{\sigma}^4) = 10/8 = 1.25$ relative to $\mathrm{LM}_K$.
:::

### Exercise 2: OLS efficiency loss under multiplicative heteroscedasticity

Consider the through-the-origin regression $Y_i = \beta x_i + \varepsilon_i$ for $i = 1, \dots, n$, where $x_i > 0$ are fixed, $\E[\varepsilon_i \mid X] = 0$, $\mathrm{Cov}(\varepsilon_i, \varepsilon_j \mid X) = 0$ ($i \neq j$), and $\mathrm{Var}(\varepsilon_i \mid X) = \sigma^2 x_i^2$.

1. Verify that $\hat{\beta}_{\text{OLS}} = \frac{\sum x_i Y_i}{\sum x_i^2}$ is unbiased for $\beta$.
2. Derive $\mathrm{Var}(\hat{\beta}_{\text{OLS}} \mid X)$ and compare it with the variance of the WLS estimator $\hat{\beta}_{\text{WLS}} = \frac{1}{n}\sum_{i=1}^n \frac{Y_i}{x_i}$.
3. Compute the variance ratio $\mathrm{Var}(\hat{\beta}_{\text{OLS}} \mid X) / \mathrm{Var}(\hat{\beta}_{\text{WLS}} \mid X)$ for $n = 4$ with $x = (1, 1, 3, 3)$.

::: {.callout-tip collapse="true"}
### Answer

1. Substituting $Y_i = \beta x_i + \varepsilon_i$ gives $\hat{\beta}_{\text{OLS}} = \beta + \frac{\sum x_i \varepsilon_i}{\sum x_i^2}$, so $\E[\hat{\beta}_{\text{OLS}} \mid X] = \beta + \frac{\sum x_i \E[\varepsilon_i \mid X]}{\sum x_i^2} = \beta$.
2. By independence across $i$,
   $$
   \mathrm{Var}(\hat{\beta}_{\text{OLS}} \mid X) = \frac{\sum_{i=1}^n x_i^2 \mathrm{Var}(\varepsilon_i \mid X)}{\left(\sum_{i=1}^n x_i^2\right)^2} = \sigma^2 \frac{\sum_{i=1}^n x_i^4}{\left(\sum_{i=1}^n x_i^2\right)^2}.
   $$
   Dividing the model by $x_i$ produces homoscedastic errors $\varepsilon_i/x_i$ with variance $\sigma^2$, so $\hat{\beta}_{\text{WLS}} = \frac{1}{n}\sum_{i=1}^n (Y_i/x_i)$ has variance $\mathrm{Var}(\hat{\beta}_{\text{WLS}} \mid X) = \sigma^2/n$. By the Cauchy–Schwarz inequality, $n \sum x_i^4 \ge (\sum x_i^2)^2$, with equality if and only if all $x_i$ are equal.
3. For $x = (1, 1, 3, 3)$, $\sum x_i^2 = 1 + 1 + 9 + 9 = 20$ and $\sum x_i^4 = 1 + 1 + 81 + 81 = 164$. Thus $\mathrm{Var}(\hat{\beta}_{\text{OLS}} \mid X) = \frac{164}{400}\sigma^2 = 0.41\sigma^2$ and $\mathrm{Var}(\hat{\beta}_{\text{WLS}} \mid X) = 0.25\sigma^2$, giving a variance ratio of $0.41 / 0.25 = 41/25 = 1.64$ (OLS has $64\%$ larger variance than WLS).
:::

### Exercise 3: Linear Breusch–Pagan test versus White's test

In a simple linear regression $Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$, suppose the predictor $x_i$ is drawn independently from a symmetric distribution with $\E[x_i] = 0$, $\E[x_i^3] = 0$, and finite fourth moment, while the conditional error variance is $\mathrm{Var}(\varepsilon_i \mid x_i) = \sigma_0^2 + \alpha x_i^2$ with $\alpha > 0$.

1. Show that the population covariance $\mathrm{Cov}(\varepsilon_i^2, x_i)$ equals zero, and state what this implies for the asymptotic power of a standard Breusch–Pagan test regressing $e_i^2$ on $(1, x_i)$.
2. Explain why White's test, which regresses $e_i^2$ on $(1, x_i, x_i^2)$, is consistent against this alternative.

::: {.callout-tip collapse="true"}
### Answer

1. Using the law of iterated expectations and $\E[x_i] = 0$,
   $$
   \mathrm{Cov}(\varepsilon_i^2, x_i) = \E[\varepsilon_i^2 x_i] = \E\bigl[\E[\varepsilon_i^2 \mid x_i]\, x_i\bigr] = \E[(\sigma_0^2 + \alpha x_i^2)x_i] = \sigma_0^2 \E[x_i] + \alpha \E[x_i^3] = 0.
   $$
   Because the population slope of the linear auxiliary regression of $\varepsilon_i^2$ on $(1, x_i)$ is zero, $R_{\text{aux}}^2 = O_p(n^{-1})$ and the standard Breusch–Pagan test has trivial asymptotic power (equal to its nominal significance level) against this symmetric U-shaped variance pattern.
2. White's test includes $x_i^2$ in the auxiliary regression. Since
   $$
   \mathrm{Cov}(\varepsilon_i^2, x_i^2) = \mathrm{Cov}(\sigma_0^2 + \alpha x_i^2, x_i^2) = \alpha\,\mathrm{Var}(x_i^2) > 0,
   $$
   the population auxiliary $R^2$ is strictly positive, so $n R_{\text{aux}}^2 \to \infty$ in probability and the power of White's test approaches $1$ as $n \to \infty$.
:::
