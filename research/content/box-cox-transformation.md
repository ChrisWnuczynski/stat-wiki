## Lead context

Positive continuous data in regression and experimental studies frequently exhibit right skewness, multiplicative effects, or variance that grows with the mean, violating the additivity, homoscedasticity, and normality assumptions of [ordinary least squares](ordinary-least-squares.qmd). Rather than guessing among ad hoc [transformations of data](transformations-of-data.qmd) such as the logarithm, square root, or reciprocal, George Box and David Cox embedded these common power rules into a single smooth parametric family indexed by a real power parameter.{{cite:box_cox1964}} (pp. 211–215){{cite:sakia1992}} (pp. 169–171) The Box–Cox transformation maps any strictly positive response through a continuous power-and-logarithm family and estimates the transformation parameter jointly with the linear-model parameters by [maximum likelihood](maximum-likelihood.qmd), using the [Jacobian](jacobian.qmd) of the transformation to keep likelihoods directly comparable across candidate powers.

Because different power parameters change the numerical scale of the transformed response, comparing raw residual sums of squares across powers is invalid: the Jacobian term corrects for scale compression and yields a profile log-likelihood and a profile [likelihood-ratio](likelihood-ratio-test.qmd) confidence interval for the power parameter.{{cite:box_cox1964}} (pp. 215–219) In applied work, analysts rarely adopt an awkward fractional estimate literally; instead, they check whether a simple interpretable power such as zero (logarithm), one-half (square root), minus one (reciprocal), or one (no transformation) falls inside the profile confidence interval. For data containing zeros or negative values, In-Kwon Yeo and Richard Johnson introduced a continuous extension that preserves the smooth power-family structure across the entire real line.{{cite:yeo_johnson2000}} (pp. 954–959)

## Motivating example — Why raw residual variance cannot choose a power transformation

Suppose an analyst observes a strongly right-skewed positive sample $y = (1, 4, 16, 64)$ and wants to choose among no transformation ($\lambda = 1$), a square-root transformation ($\lambda = 1/2$), and a logarithmic transformation ($\lambda = 0$) before fitting a normal linear model.

- **Naive comparison of raw residual sums of squares is misleading:** On the untransformed scale ($\lambda = 1$), the sum of squared deviations from the sample mean is $\mathrm{RSS}_y(1) = 2562.75$, whereas on the log scale ($\lambda = 0$), $\mathrm{RSS}_y(0) = 20(\ln 2)^2 \approx 9.61$. That $267$-fold drop is mostly an artefact of compressing $[1, 64]$ into $[0, 4.16]$, not purely an improvement in Gaussian fit.{{cite:box_cox1964}} (pp. 215–216)
- **Jacobian normalisation restores a fair scale:** Dividing each transformed observation by $\dot{y}^{\lambda - 1}$, where $\dot{y} = (1 \cdot 4 \cdot 16 \cdot 64)^{1/4} = 8$ is the geometric mean, rescales the residual sum of squares to $\mathrm{RSS}_z(\lambda) = \mathrm{RSS}_y(\lambda)/\dot{y}^{2(\lambda - 1)}$. Now $\mathrm{RSS}_z(1) = 2562.75$, $\mathrm{RSS}_z(1/2) = 920$, and $\mathrm{RSS}_z(0) = 1280(\ln 2)^2 \approx 614.98$, separating genuine distributional improvement from mechanical scale shrinkage.{{cite:box_cox1964}} (pp. 216–217)

## Intuition

A power function $y^\lambda$ bends a positive scale smoothly: exponents $\lambda < 1$ compress the right tail relative to the left tail (correcting positive skewness and variance that increases with the mean), whereas exponents $\lambda > 1$ stretch the right tail (correcting negative skewness). Simply writing $y^\lambda$ fails at $\lambda = 0$ because $y^0 = 1$ collapses every observation to a constant, and for $\lambda < 0$ it reverses the order of the data.

Subtracting $1$ and dividing by $\lambda$ fixes both problems at once. For every $\lambda \in \mathbb{R}$, the derivative $\frac{d}{dy}\!\left(\frac{y^\lambda - 1}{\lambda}\right) = y^{\lambda - 1} > 0$ is strictly positive on $(0, \infty)$ — so ordering is preserved for all $\lambda$, including negative powers — and by L'Hôpital's rule,

$$\lim_{\lambda \to 0} \frac{y^\lambda - 1}{\lambda} = \lim_{\lambda \to 0} \frac{y^\lambda \ln y}{1} = \ln y,$$

bridging positive powers, the logarithm, and negative powers into a single infinitely differentiable family.{{cite:box_cox1964}} (pp. 214–215)

## Definition

### One-parameter and two-parameter Box–Cox families

For a strictly positive observation $y > 0$ and power parameter $\lambda \in \mathbb{R}$, the **one-parameter Box–Cox transformation** is{{cite:box_cox1964}} (eq. 1, p. 214)

$$y^{(\lambda)} = \begin{cases} \dfrac{y^\lambda - 1}{\lambda}, & \lambda \neq 0, \\[8pt] \ln y, & \lambda = 0. \end{cases}$$

When observations include zeros or negative values bounded below by $-\lambda_2$, Box and Cox also defined the **two-parameter shifted family** $(y + \lambda_2)^{(\lambda_1)}$ for $y > -\lambda_2$, though estimating the shift $\lambda_2$ jointly is numerically unstable because the likelihood can diverge as $-\lambda_2$ approaches $\min_i y_i$.{{cite:box_cox1964}} (p. 214){{cite:sakia1992}} (pp. 170–171) Common special cases of the one-parameter family include:

| $\lambda$ | Box–Cox form $y^{(\lambda)}$ | Equivalent monotone rule | Typical use |
|---:|---|---|---|
| $2$ | $(y^2 - 1)/2$ | Square | Left-skewed positive responses |
| $1$ | $y - 1$ | Identity (shifted by $1$) | Already symmetric and homoscedastic |
| $1/2$ | $2(\sqrt{y} - 1)$ | Square root | Count-like data with $\mathrm{Var}(Y) \propto \mu$ |
| $0$ | $\ln y$ | Natural logarithm | Multiplicative / [lognormal](lognormal-distribution.qmd) data with $\mathrm{Var}(Y) \propto \mu^2$ |
| $-1/2$ | $2(1 - y^{-1/2})$ | Negative reciprocal square root | Strong right skewness |
| $-1$ | $1 - y^{-1}$ | Negative reciprocal (rate/speed) | Time-to-completion / concentration ratios |

### Profile log-likelihood and Jacobian-normalised form

Assume that for some unknown $\lambda$, the transformed response vector $y^{(\lambda)} = (y_1^{(\lambda)}, \dots, y_n^{(\lambda)})^\top$ follows the normal linear model $y^{(\lambda)} = X\beta + \varepsilon$ with $\varepsilon \sim \mathcal{N}_n(0, \sigma^2 I_n)$. Because the density of the original data $y = (y_1, \dots, y_n)^\top$ multiplies the normal density of $y^{(\lambda)}$ by the Jacobian determinant

$$J(\lambda; y) = \prod_{i=1}^n \left|\frac{d y_i^{(\lambda)}}{d y_i}\right| = \prod_{i=1}^n y_i^{\lambda - 1} = \dot{y}^{\,n(\lambda - 1)}, \qquad \dot{y} = \left(\prod_{i=1}^n y_i\right)^{1/n},$$

maximising the joint log-likelihood over $(\beta, \sigma^2)$ for fixed $\lambda$ yields the OLS estimate $\hat{\beta}(\lambda) = (X^\top X)^{-1} X^\top y^{(\lambda)}$, residual sum of squares $\mathrm{RSS}_y(\lambda) = \|y^{(\lambda)} - X\hat{\beta}(\lambda)\|_2^2$, and $\hat{\sigma}^2(\lambda) = \mathrm{RSS}_y(\lambda) / n$. Substituting these into the log-likelihood gives the **Box–Cox profile log-likelihood** (up to the additive constant $-\frac{n}{2}(1 + \ln(2\pi))$):{{cite:box_cox1964}} (eqs. 7–9, pp. 215–216)

$$\ell_p(\lambda) = -\frac{n}{2} \ln\!\left(\frac{\mathrm{RSS}_y(\lambda)}{n}\right) + (\lambda - 1) \sum_{i=1}^n \ln y_i.$$

Equivalently, defining the **Jacobian-normalised transformation** $z_i^{(\lambda)} = y_i^{(\lambda)} / \dot{y}^{\,\lambda - 1}$ gives $\mathrm{RSS}_z(\lambda) = \mathrm{RSS}_y(\lambda) / \dot{y}^{\,2(\lambda - 1)}$ and simplifies the profile log-likelihood to

$$\ell_p(\lambda) = -\frac{n}{2} \ln\!\left(\frac{\mathrm{RSS}_z(\lambda)}{n}\right),$$

so the maximum likelihood estimator $\hat{\lambda}$ minimises $\mathrm{RSS}_z(\lambda)$ directly.{{cite:box_cox1964}} (p. 216)

### Profile likelihood-ratio confidence interval for $\lambda$

By Wilks's theorem for the [likelihood-ratio test](likelihood-ratio-test.qmd), an approximate $100(1 - \alpha)\%$ confidence set for $\lambda$ consists of all values satisfying{{cite:box_cox1964}} (p. 216){{cite:sakia1992}} (pp. 171–172)

$$2\bigl[\ell_p(\hat{\lambda}) - \ell_p(\lambda)\bigr] \le \chi^2_{1,\, 1 - \alpha} \iff \ell_p(\lambda) \ge \ell_p(\hat{\lambda}) - \frac{1}{2}\chi^2_{1,\, 1 - \alpha}.$$

At $\alpha = 0.05$, $\frac{1}{2}\chi^2_{1,\,0.95} \approx 1.9207$, so any simple power $\lambda_0$ whose profile log-likelihood lies within $1.92$ units of the peak is statistically compatible with the data at the $5\%$ level.

## Properties — Support truncation, post-selection inference, and Yeo–Johnson

### Exact normality is impossible when $\lambda \neq 0$

When $Y > 0$ and $\lambda > 0$, the transformed variable $Y^{(\lambda)} = (Y^\lambda - 1)/\lambda$ is bounded below by $-1/\lambda$; when $\lambda < 0$, it is bounded above by $-1/\lambda$. Because a Gaussian distribution has unbounded support $(-\infty, \infty)$, $Y^{(\lambda)}$ can never be *exactly* normal for any $\lambda \neq 0$ — only $\lambda = 0$ (where $Y$ is lognormal) achieves exact normality on all of $\mathbb{R}$.{{cite:sakia1992}} (pp. 173–174) In practice, the normal approximation is adequate provided the probability mass placed by $\mathcal{N}(x_i^\top \beta, \sigma^2)$ beyond the boundary $-1/\lambda$ is negligible.

### Back-transformation bias on the original scale

If $Y^{(\lambda)} \mid X = x \sim \mathcal{N}(\mu(x), \sigma^2)$, inverting the Box–Cox map at the fitted mean $\hat{\mu}(x)$ estimates the conditional *median* of $Y$, not the conditional *mean* $\E[Y \mid X = x]$, because the inverse map $g_\lambda(w) = (\lambda w + 1)^{1/\lambda}$ (or $e^w$ for $\lambda = 0$) is strictly convex whenever $\lambda < 1$. By [Jensen's inequality](jensen-s-inequality.qmd), $\E[Y \mid X = x] > g_\lambda(\mu(x))$; for $\lambda = 0$, $\E[Y \mid X = x] = \exp(\mu(x) + \sigma^2 / 2)$ rather than $\exp(\mu(x))$.{{cite:sakia1992}} (pp. 174–175)

### Inference after estimating $\lambda$: the Bickel–Doksum vs. Hinkley–Runger debate

Peter Bickel and Kjell Doksum showed that if $\beta$ is defined as a parameter of the fixed true scale and $\hat{\lambda}$ is estimated from the same data, ignoring the uncertainty in $\hat{\lambda}$ can dramatically understate the unconditional variance of $\hat{\beta}(\hat{\lambda})$.{{cite:bickel_doksum1981}} (pp. 296–311) David Hinkley and George Runger replied that in applied science the parameters of interest are defined *conditionally on the chosen measurement scale* (for instance, once $\lambda = 0$ is selected from the profile interval, scientific inference concerns log-scale contrasts), under which standard conditional inference with $\lambda$ fixed is appropriate.{{cite:hinkley_runger1984}} (pp. 302–309)

### Yeo–Johnson extension for zero and negative data

To handle responses $y \in \mathbb{R}$ without adding an arbitrary shift constant, In-Kwon Yeo and Richard Johnson defined the continuous, strictly increasing family{{cite:yeo_johnson2000}} (eq. 1, p. 955)

$$\psi(\lambda, y) = \begin{cases} \dfrac{(y + 1)^\lambda - 1}{\lambda}, & \lambda \neq 0,\; y \ge 0, \\[8pt] \ln(y + 1), & \lambda = 0,\; y \ge 0, \\[8pt] -\dfrac{(-y + 1)^{2 - \lambda} - 1}{2 - \lambda}, & \lambda \neq 2,\; y < 0, \\[8pt] -\ln(-y + 1), & \lambda = 2,\; y < 0. \end{cases}$$

It matches the shifted Box–Cox curve on $y \ge 0$, joins smoothly at $y = 0$ with continuous first and second derivatives, and admits the same Jacobian-adjusted profile likelihood estimation.

## Worked example — Profile log-likelihood on a log-symmetric sample ($n = 4$)

Consider the intercept-only model $y_i^{(\lambda)} = \mu + \varepsilon_i$ on the $n = 4$ positive observations $y = (1, 4, 16, 64) = (2^0, 2^2, 2^4, 2^6)$. The geometric mean is $\dot{y} = (2^{12})^{1/4} = 2^3 = 8$, and $\sum_{i=1}^4 \ln y_i = 12 \ln 2$.

| Candidate $\lambda$ | Transformed values $y^{(\lambda)}$ | Raw $\mathrm{RSS}_y(\lambda)$ | $\dot{y}^{2(\lambda - 1)}$ | Normalised $\mathrm{RSS}_z(\lambda)$ | $\ell_p(\lambda) = -2\ln(\mathrm{RSS}_z/4)$ |
|---:|---|---:|---:|---:|---:|
| $1$ (identity) | $(0,\; 3,\; 15,\; 63)$ | $2562.75$ | $1$ | $2562.75$ | $-12.9251$ |
| $1/2$ (square root) | $(0,\; 2,\; 6,\; 14)$ | $115$ | $1/8$ | $920$ | $-10.8762$ |
| $0$ (logarithm) | $(0,\; 2\ln 2,\; 4\ln 2,\; 6\ln 2)$ | $20(\ln 2)^2 \approx 9.6091$ | $1/64$ | $1280(\ln 2)^2 \approx 614.9799$ | $-10.0706$ |

### 1. Exact optimality of $\hat{\lambda} = 0$ by log-symmetry

Writing $u_i = y_i / \dot{y} \in \{2^{-3}, 2^{-1}, 2^1, 2^3\}$, the set $\{u_i\}$ is invariant under reciprocals ($u_i \mapsto u_i^{-1}$). Because $z_i^{(\lambda)} - \bar{z}^{(\lambda)} = \frac{\dot{y}}{\lambda}(u_i^\lambda - \overline{u^\lambda})$, replacing $\lambda$ by $-\lambda$ merely reverses the ordering and negates every centred value, so $\mathrm{RSS}_z(-\lambda) = \mathrm{RSS}_z(\lambda)$ is an exact even function of $\lambda$. Its unique global minimum is attained at $\hat{\lambda} = 0$, where $y^{(0)} = (0, 2\ln 2, 4\ln 2, 6\ln 2)$ is perfectly symmetric (sample skewness $0$).

### 2. Testing $\lambda = 1$ and $\lambda = 1/2$ via the profile likelihood ratio

- **Testing $H_0: \lambda = 1$ (no transformation):** $2\bigl[\ell_p(0) - \ell_p(1)\bigr] = 4\ln\!\left(\frac{2562.75}{1280(\ln 2)^2}\right) \approx 5.7090 > \chi^2_{1,\,0.95} \approx 3.8415$ ($p \approx 0.0169$), rejecting the untransformed scale at the $5\%$ level.
- **Testing $H_0: \lambda = 1/2$ (square root):** $2\bigl[\ell_p(0) - \ell_p(1/2)\bigr] = 4\ln\!\left(\frac{920}{1280(\ln 2)^2}\right) \approx 1.6111 < 3.8415$ ($p \approx 0.2043$), so $\lambda = 1/2$ remains inside the $95\%$ profile confidence interval alongside $\lambda = 0$.

### Your turn

1. Evaluate the one-parameter Box–Cox transformation $y^{(\lambda)}$ at $y = 16$ for $\lambda \in \{1,\; 1/2,\; 0,\; -1/2,\; -1\}$, and verify that $y^{(\lambda)}$ increases strictly with $\lambda$.
2. For the two-point sample $y = (1, 9)$ (geometric mean $\dot{y} = 3$), compute the raw residual sums of squares $\mathrm{RSS}_y(\lambda)$ and the Jacobian-normalised residual sums of squares $\mathrm{RSS}_z(\lambda) = \mathrm{RSS}_y(\lambda)/\dot{y}^{2(\lambda - 1)}$ at $\lambda = 1$, $\lambda = 1/2$, and $\lambda = 0$. By what factor does raw $\mathrm{RSS}_y$ exaggerate the improvement of $\lambda = 0$ over $\lambda = 1$?

::: {.callout-tip collapse="true" title="Answer"}

1. At $y = 16$: $y^{(1)} = 15$, $y^{(1/2)} = 2(4 - 1) = 6$, $y^{(0)} = \ln 16 = 4\ln 2 \approx 2.7726$, $y^{(-1/2)} = (1/4 - 1)/(-1/2) = 3/2 = 1.5$, and $y^{(-1)} = (1/16 - 1)/(-1) = 15/16 = 0.9375$. Indeed $0.9375 < 1.5 < 2.7726 < 6 < 15$.
2. For $y = (1, 9)$ with $\dot{y} = 3$:
   - At $\lambda = 1$: $y^{(1)} = (0, 8)$, mean $4$, $\mathrm{RSS}_y(1) = 32$, $\dot{y}^0 = 1$, so $\mathrm{RSS}_z(1) = 32$.
   - At $\lambda = 1/2$: $y^{(1/2)} = (0, 4)$, mean $2$, $\mathrm{RSS}_y(1/2) = 8$, $\dot{y}^{-1} = 1/3$, so $\mathrm{RSS}_z(1/2) = 8 \times 3 = 24$.
   - At $\lambda = 0$: $y^{(0)} = (0, 2\ln 3)$, mean $\ln 3$, $\mathrm{RSS}_y(0) = 2(\ln 3)^2 \approx 2.4139$, $\dot{y}^{-2} = 1/9$, so $\mathrm{RSS}_z(0) = 18(\ln 3)^2 \approx 21.7251$.
   The raw ratio $\mathrm{RSS}_y(1)/\mathrm{RSS}_y(0) \approx 13.26$ exaggerates the true Jacobian-adjusted ratio $\mathrm{RSS}_z(1)/\mathrm{RSS}_z(0) \approx 1.47$ by an exact factor of $\dot{y}^2 = 9$.

:::

## Common misconceptions

### Selecting $\lambda$ by comparing raw $R^2$ or raw $\mathrm{RSS}_y(\lambda)$ without the Jacobian

Different values of $\lambda$ put the response on completely different numerical scales. Omitting the Jacobian term $(\lambda - 1)\sum \ln y_i$ favours strongly negative or near-zero powers solely because they shrink the spread of the transformed numbers. Always maximise the Jacobian-adjusted profile log-likelihood $\ell_p(\lambda)$ (equivalently minimise $\mathrm{RSS}_z(\lambda)$).{{cite:box_cox1964}} (pp. 215–217)

### Applying Box–Cox blindly to the marginal response $Y$ instead of the regression residuals

In linear regression, the Box–Cox likelihood assumes that the *conditional errors* $Y^{(\lambda)} - X\beta$ are normal and homoscedastic, not that the marginal distribution of $Y$ is normal. A bimodal or skewed marginal distribution of $Y$ can arise purely from a bimodal or skewed covariate $X$ even when the errors on the original scale ($\lambda = 1$) are perfectly Gaussian.

### Using the exact MLE $\hat{\lambda} = 0.14$ literally instead of checking a simple interpretable power

Because Box–Cox profile likelihoods are often flat around their peak, a $95\%$ confidence interval around $\hat{\lambda} = 0.14$ frequently contains $\lambda = 0$ (logarithm) or $\lambda = 1/2$ (square root). Adopting $y^{0.14}$ sacrifices physical interpretability for negligible likelihood gain, whereas choosing a simple power inside the $95\%$ profile interval keeps units and scientific contrasts intelligible.{{cite:box_cox1964}} (pp. 216–224){{cite:hinkley_runger1984}} (pp. 302–305)

### Back-transforming fitted means directly without accounting for Jensen's inequality

Inverting $\hat{\mu}(x)$ via $g_\lambda(\hat{\mu}(x))$ estimates the conditional median rather than the conditional mean on the original scale. For log-transformed positive data ($\lambda = 0$), ignoring the $\exp(\sigma^2/2)$ factor systematically under-predicts mean totals and expected costs.{{cite:sakia1992}} (pp. 174–175)

## Assumptions and limits

1. **Strictly positive responses.** The one-parameter Box–Cox transformation requires $y_i > 0$ for every observation; datasets containing zeros or negative values require either a well-justified domain shift or the Yeo–Johnson transformation.{{cite:yeo_johnson2000}} (pp. 954–956)
2. **A single power must simultaneously address additivity, constant variance, and normality.** Box–Cox assumes one value of $\lambda$ reconciles all three linear-model assumptions at once. When mean-variance structure and linearity pull $\lambda$ in opposite directions, a generalised linear model with separate link and variance functions is preferable to forcing a single response transformation.{{cite:sakia1992}} (pp. 173–176)
3. **Sensitivity to outliers.** Because the profile log-likelihood is built on Gaussian residual sums of squares and $\sum \ln y_i$, a single extreme low or high observation can pull $\hat{\lambda}$ sharply away from the bulk of the data; checking [normal quantile plots](normal-quantile-plot.qmd) and residuals after transformation is essential.
4. **Discrete or bounded outcomes.** Binary, count-with-many-zeros, or bounded proportion responses cannot be made approximately normal by any power transformation and should be modelled directly with binomial, Poisson, or beta regression.

## Connections

- [Transformations of data](transformations-of-data.qmd) — places the Box–Cox power family within the broader toolkit of monotone re-expressions and variance-stabilising maps.
- [Jacobian](jacobian.qmd) — supplies the change-of-variables determinant $\prod y_i^{\lambda - 1}$ that makes Box–Cox likelihoods comparable across different values of $\lambda$.
- [Lognormal distribution](lognormal-distribution.qmd) — the exact distribution of $Y$ when the Box–Cox model holds with $\lambda = 0$.
- [Maximum likelihood](maximum-likelihood.qmd) and [likelihood-ratio test](likelihood-ratio-test.qmd) — define the profile log-likelihood $\ell_p(\lambda)$ and the $\chi^2_1$ profile confidence interval for $\lambda$.
- [Ordinary least squares](ordinary-least-squares.qmd), [normal quantile plot](normal-quantile-plot.qmd), and [Shapiro–Wilk test](shapiro-wilk-test.qmd) — the regression estimation method and residual-normality diagnostics that motivate and evaluate a Box–Cox transformation.
- [Jensen's inequality](jensen-s-inequality.qmd) — explains why naively back-transforming fitted means underestimates $\E[Y \mid X]$ whenever $\lambda < 1$.

## Check yourself

1. Why does the Box–Cox transformation define $y^{(\lambda)} = (y^\lambda - 1)/\lambda$ for $\lambda \neq 0$ rather than simply $y^\lambda$?

::: {.callout-tip collapse="true" title="Answer"}

Using $(y^\lambda - 1)/\lambda$ makes the family continuous at $\lambda = 0$ (since $\lim_{\lambda \to 0}(y^\lambda - 1)/\lambda = \ln y$ by L'Hôpital's rule) and keeps the derivative $y^{\lambda - 1} > 0$ strictly positive for every $\lambda \in \mathbb{R}$, preserving the ordering of observations even when $\lambda < 0$.

:::

2. In a regression with $n = 30$ positive observations, the Box–Cox profile log-likelihood peaks at $\hat{\lambda} = 0.18$ with $\ell_p(0.18) = -42.10$, while $\ell_p(0) = -43.05$ and $\ell_p(1) = -47.40$. Using $\chi^2_{1,\,0.95} \approx 3.8415$, determine which of $\lambda = 0$ and $\lambda = 1$ lie inside the $95\%$ profile confidence interval.

::: {.callout-tip collapse="true" title="Answer"}

The $95\%$ profile threshold is $\ell_p(\hat{\lambda}) - \frac{1}{2}\chi^2_{1,\,0.95} \approx -42.10 - 1.92 = -44.02$. Since $\ell_p(0) = -43.05 \ge -44.02$ ($2[\ell_p(\hat{\lambda}) - \ell_p(0)] = 1.90 < 3.8415$), $\lambda = 0$ (logarithm) lies inside the $95\%$ confidence interval, whereas $\ell_p(1) = -47.40 < -44.02$ ($2[\ell_p(\hat{\lambda}) - \ell_p(1)] = 10.60 > 3.8415$) rejects $\lambda = 1$.

:::

3. Why can $Y^{(\lambda)}$ never be exactly normally distributed for any $\lambda \neq 0$ when $Y > 0$?

::: {.callout-tip collapse="true" title="Answer"}

Because $Y > 0$, $Y^{(\lambda)} = (Y^\lambda - 1)/\lambda$ is strictly bounded below by $-1/\lambda$ when $\lambda > 0$ and strictly bounded above by $-1/\lambda$ when $\lambda < 0$, whereas every normal distribution assigns positive probability to the entire real line $(-\infty, \infty)$. Only at $\lambda = 0$ ($\ln Y$) is the image unbounded on both sides.

:::

## History

George E. P. Box and David R. Cox introduced the parametric power transformation family and its Jacobian-adjusted profile likelihood and Bayesian analysis in a landmark read paper before the Royal Statistical Society in *Journal of the Royal Statistical Society: Series B* in 1964, unifying earlier ad hoc variance-stabilising transformations such as Bartlett's square-root and log rules.{{cite:box_cox1964}} (pp. 211–243)

In 1981, Peter J. Bickel and Kjell A. Doksum published a critical reassessment in *Journal of the American Statistical Association* highlighting variance inflation when $\lambda$ is estimated from the data,{{cite:bickel_doksum1981}} (pp. 296–311) prompting David V. Hinkley and George Runger's 1984 clarification on scale-conditional inference.{{cite:hinkley_runger1984}} (pp. 302–309) Remi M. Sakia surveyed the first three decades of theory, diagnostics, and back-transformation methods in *The Statistician* in 1992,{{cite:sakia1992}} (pp. 169–178) and In-Kwon Yeo and Richard A. Johnson extended the power family smoothly to zero and negative observations in *Biometrika* in 2000.{{cite:yeo_johnson2000}} (pp. 954–959)
