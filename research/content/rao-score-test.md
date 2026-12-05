## Lead context

Also known in econometrics and constrained optimisation as the *Lagrange multiplier test*, it forms the third classical pillar of likelihood-based [hypothesis testing](null-and-alternative-hypotheses.qmd) alongside the [likelihood-ratio test](likelihood-ratio-test.qmd) and the [Wald test](wald-test.qmd).{{cite:rao1948}} (§3, pp. 53–54){{cite:engle1984}} (§§1, 3, pp. 776, 780–783) Whereas a Wald test fits only the unrestricted alternative model and measures how far the [maximum likelihood](maximum-likelihood.qmd) estimate sits from the hypothesised value, and a likelihood-ratio test fits both models to compare their maximised log-likelihoods, the Rao score test fits *only* the null-restricted model and asks whether the [score](score-function.qmd) there is too steep to arise from sampling variability alone.{{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 511){{cite:engle1984}} (§3, pp. 781–782)

Fitting under the null hypothesis alone gives the procedure a decisive computational and diagnostic advantage. Screening hundreds of candidate covariates, interactions, serial-correlation lags or variance-function terms against an already fitted baseline regression reduces each test to an inner product of baseline residuals without refitting a separate nonlinear alternative for every candidate specification.{{cite:engle1984}} (§§7–8, pp. 801–806) Even when the unrestricted likelihood exhibits multiple roots, flat ridges or boundary divergence, evaluating the gradient at a well-behaved null point bypasses numerical optimisation over the full parameter space altogether.{{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, Ex. 12.4.4, p. 512)

Scaling the restricted score quadratically by the inverse expected [Fisher information](fisher-information.qmd) makes the test statistic strictly invariant under smooth one-to-one reparameterisations — an exact invariance shared with the likelihood-ratio statistic but violated in finite samples by the ordinary Wald statistic.{{cite:rao1948}} (§3, p. 53) Under standard interior regularity conditions, all three statistics share the same limiting central [chi-squared distribution](chi-squared-distribution.qmd) under the null hypothesis and the same noncentral chi-squared local power under Pitman $\sqrt{n}$-alternatives,{{cite:lehmann_romano2005}} (Ch. 12, §§12.4.2–12.4.4, pp. 510–516){{cite:engle1984}} (§6, Theorem 1, pp. 798–800) while inverting the scalar score test produces finite-sample [confidence intervals](confidence-interval.qmd) — most notably Edwin B. Wilson's binomial [proportion interval](interval-for-a-proportion.qmd) — that remain well behaved near parameter boundaries where plug-in Wald intervals collapse.{{cite:rao1948}} (§5, pp. 56–57){{cite:agresti_coull1998}} (§§1–2, pp. 119–120)

## Motivating example — Testing an omitted covariate from a null-only Poisson fit

Suppose a hospital safety registry monitors adverse infusion reactions across $n = 100$ independent patient-days, split evenly between $n_0 = 50$ patient-days under a standard infusion protocol ($x_i = 0$) and $n_1 = 50$ patient-days under a rapid infusion protocol ($x_i = 1$). The standard protocol records $Y_0 = \sum_{x_i = 0} y_i = 35$ adverse reactions and the rapid protocol records $Y_1 = \sum_{x_i = 1} y_i = 65$ adverse reactions, giving $Y_+ = Y_0 + Y_1 = 100$ total events. Modelling daily counts by a canonical log-link [Poisson regression](poisson-regression.qmd) with mean $\mu_i = \exp(\beta_0 + \beta_1 x_i)$, we test equal protocol rates $H_0\colon \beta_1 = 0$ against $H_1\colon \beta_1 \neq 0$, leaving the baseline log-rate $\beta_0 \in \mathbb{R}$ as an unrestricted nuisance parameter.

Under $H_0\colon \beta_1 = 0$, all $100$ patient-days share a single common mean $\mu = e^{\beta_0}$, whose restricted maximum likelihood estimate is immediately $\tilde{\mu} = Y_+ / n = 100 / 100 = 1$ event per patient-day ($\tilde{\beta}_0 = \log 1 = 0$). No two-parameter fit is needed. Differentiating the full log-likelihood $\ell(\beta_0, \beta_1) = \sum_{i=1}^n \{y_i(\beta_0 + \beta_1 x_i) - \exp(\beta_0 + \beta_1 x_i) - \log(y_i!)\}$ gives the score vector and expected Fisher information matrix

$$U(\beta_0, \beta_1) = \begin{pmatrix} \sum_{i=1}^n (y_i - \mu_i) \\ \sum_{i=1}^n x_i(y_i - \mu_i) \end{pmatrix}, \qquad \mathcal{I}(\beta_0, \beta_1) = \begin{pmatrix} \sum_{i=1}^n \mu_i & \sum_{i=1}^n x_i \mu_i \\ \sum_{i=1}^n x_i \mu_i & \sum_{i=1}^n x_i^2 \mu_i \end{pmatrix}.$$

Evaluating both quantities at the null-restricted estimate $\tilde{\beta} = (0, 0)^\top$ where every $\tilde{\mu}_i = 1$ yields

$$U(\tilde{\beta}) = \begin{pmatrix} 100 - 100(1) \\ 65 - 50(1) \end{pmatrix} = \begin{pmatrix} 0 \\ 15 \end{pmatrix}, \qquad \mathcal{I}(\tilde{\beta}) = \begin{pmatrix} 100 & 50 \\ 50 & 50 \end{pmatrix}.$$

The intercept score vanishes by construction, while the protocol score $U_{\beta_1}(\tilde{\beta}) = 15$ counts the excess events on the rapid protocol relative to the pooled null rate. Accounting for estimation of the nuisance intercept $\beta_0$ reduces the asymptotic variance of $U_{\beta_1}(\tilde{\beta})$ from the raw diagonal entry $\mathcal{I}_{11}(\tilde{\beta}) = 50$ to the Schur complement $\mathcal{I}_{11\cdot 0}(\tilde{\beta}) = 50 - 50^2 / 100 = 25$.{{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, eq. 12.76, p. 513){{cite:engle1984}} (§3, eq. 13, p. 783) Dividing the squared score by this efficient information gives the Rao score statistic

$$S = \frac{U_{\beta_1}(\tilde{\beta})^2}{\mathcal{I}_{11\cdot 0}(\tilde{\beta})} = \frac{15^2}{25} = \frac{225}{25} = 9.$$

Fitting the unrestricted two-parameter model ($\hat{\mu}_0 = 35/50 = 0.70$, $\hat{\mu}_1 = 65/50 = 1.30$, $\hat{\beta}_1 = \log(13/7) \approx 0.619039$ with asymptotic variance $1/35 + 1/65 = 4/91$) allows a direct four-way comparison across tests and parameter scales:

| Test procedure and parameterisation | Models fitted | Test statistic | Asymptotic $\chi^2_1$ $p$-value |
|---|---|---:|---:|
| Rao score test ($H_0\colon \beta_1 = 0$ or rate ratio $\rho = e^{\beta_1} = 1$) | Null only ($\tilde{\mu} = 1$) | $9$ | $0.0027$ |
| Likelihood-ratio test ($H_0\colon \beta_1 = 0$ or $\rho = 1$) | Null and full | $70\log(0.7) + 130\log(1.3) \approx 9.1401$ | $0.0025$ |
| Wald test on log-rate ratio ($H_0\colon \beta_1 = 0$) | Full only | $\frac{91}{4}[\log(13/7)]^2 \approx 8.7180$ | $0.0032$ |
| Wald test on rate ratio ($H_0\colon \rho = e^{\beta_1} = 1$) | Full only | $\frac{(13/7 - 1)^2}{676/4459} = \frac{63}{13} \approx 4.8462$ | $0.0277$ |

Three lessons stand out immediately. First, on the canonical log-rate scale, the Rao score statistic ($9$), likelihood-ratio statistic ($9.1401$) and Wald statistic ($8.7180$) agree closely and all reject $H_0$ near $p \approx 0.003$, yet only the score test avoids fitting the alternative model.{{cite:engle1984}} (§3, pp. 782–783) Second, reparameterising the same hypothesis from the log-rate ratio $\beta_1 = 0$ to the multiplicative rate ratio $\rho = e^{\beta_1} = 1$ leaves both the Rao score statistic ($9$) and the likelihood-ratio statistic ($9.1401$) completely unchanged, whereas the delta-method Wald statistic drops nearly in half from $8.7180$ to $63/13 \approx 4.8462$ and inflates the $p$-value tenfold to $0.0277$. Third, if the hospital registry wanted to screen $500$ candidate ward or shift indicators against the baseline constant-rate model, the Rao score test would reuse the single baseline residual vector $y - \tilde{\mu}\mathbf{1}$ across all $500$ inner products rather than running $500$ iterative Poisson fits.{{cite:engle1984}} (§7, pp. 801–802)

## Intuition

At an interior unrestricted [maximum likelihood](maximum-likelihood.qmd) estimate $\hat{\theta}$, the log-likelihood $\ell(\theta)$ reaches a peak where its tangent slope vanishes: $U(\hat{\theta}) = \nabla_\theta \ell(\hat{\theta}) = 0$.{{cite:engle1984}} (§3, p. 780) If a hypothesised parameter value $\theta_0$ truly generated the sample, $\hat{\theta}$ should lie close to $\theta_0$ and the slope $U(\theta_0)$ evaluated at $\theta_0$ should differ from zero only by random sampling fluctuation around its mean $\E_{\theta_0}[U(\theta_0)] = 0$.{{cite:rao1948}} (§2, p. 51){{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 511) A steep positive or negative slope at $\theta_0$ signals that releasing the null constraint allows the likelihood to climb sharply away from $\theta_0$.

Raw slope by itself is not calibrated because its numerical size depends both on parameter units and on how tightly curved the log-likelihood is. When the log-likelihood is broadly flat, random samples routinely produce modest slopes far from the peak; when the log-likelihood is sharply peaked, strong curvature generates large score swings even for small parameter shifts. Under standard regularity conditions, the expected [Fisher information](fisher-information.qmd) $\mathcal{I}(\theta_0) = \Var_{\theta_0}\{U(\theta_0)\} = -\E_{\theta_0}[\nabla_\theta^2 \ell(\theta_0)]$ captures both effects simultaneously: it equals the sampling covariance of the score vector *and* the expected negative curvature of the log-likelihood at $\theta_0$.{{cite:rao1948}} (§2, p. 51){{cite:white1982}} (§3, Thm. 3.3, p. 7) Standardising $U(\theta_0)$ by $\mathcal{I}(\theta_0)^{-1/2}$ converts the gradient into dimensionless standard-deviation units.

For a smooth scalar log-likelihood $\ell(\theta)$ with unrestricted maximiser $\hat{\theta}$ and simple null $\theta_0$, the three classical likelihood tests inspect three distinct geometric aspects of one curve:{{cite:engle1984}} (§3, Fig. 3.1, pp. 781–782)

1. The **[Wald test](wald-test.qmd)** measures the squared *horizontal* parameter distance $(\hat{\theta} - \theta_0)^2$, weighted by curvature $\mathcal{I}(\hat{\theta})$ at the unrestricted peak;
2. The **[likelihood-ratio test](likelihood-ratio-test.qmd)** measures twice the *vertical* log-likelihood drop $2\{\ell(\hat{\theta}) - \ell(\theta_0)\}$ from the unrestricted peak down to the null height;
3. The **Rao score test** measures the squared *tangent slope* $U(\theta_0)^2$ at the null coordinate, divided by curvature $\mathcal{I}(\theta_0)$ at $\theta_0$.

Whenever the log-likelihood is an exact concave quadratic $\ell(\theta) = b - \frac{1}{2}(\theta - \hat{\theta})^\top A (\theta - \hat{\theta})$ with known positive-definite curvature matrix $A = \mathcal{I}$ (as in a Gaussian linear model with known error variance), differentiating gives $U(\theta_0) = -A(\theta_0 - \hat{\theta})$, so $U(\theta_0)^\top A^{-1} U(\theta_0) = (\hat{\theta} - \theta_0)^\top A (\hat{\theta} - \theta_0) = 2\{\ell(\hat{\theta}) - \ell(\theta_0)\}$: all three statistics coincide identically in every finite sample.{{cite:engle1984}} (§3, Lemmas 1–2, pp. 782–784) Finite-sample differences among the three tests arise solely because non-quadratic log-likelihoods have third- and higher-order derivatives that make curvature vary between $\theta_0$ and $\hat{\theta}$.{{cite:engle1984}} (§3, p. 782; §6, eq. 48, p. 798)

When the null hypothesis constrains only a subvector $\psi = \psi_0$ while leaving nuisance parameters $\lambda$ free, maximising $\ell(\psi_0, \lambda)$ over $\lambda$ flattens the likelihood along every nuisance direction ($U_\lambda(\psi_0, \hat{\lambda}_0) = 0$) while leaving the restricted gradient $U_\psi(\psi_0, \hat{\lambda}_0)$ free to pull against the wall $\psi = \psi_0$. In constrained optimisation, that residual pull equals the Lagrange multiplier — the shadow price showing how fast the maximised log-likelihood would rise per unit relaxation of the null constraint.{{cite:engle1984}} (§3, pp. 781–783)

## Definition

Let $X = (X_1, \dots, X_n)$ have joint probability density or mass function $f(x; \theta)$ indexed by $\theta \in \Theta \subseteq \mathbb{R}^p$, with twice continuously differentiable log-likelihood $\ell(\theta) = \log f(X; \theta)$, [score vector](score-function.qmd) $U(\theta) = \nabla_\theta \ell(\theta) \in \mathbb{R}^p$, and positive-definite $p \times p$ expected [Fisher information](fisher-information.qmd) matrix

$$\mathcal{I}(\theta) = \Var_\theta\{U(\theta)\} = \E_\theta\!\left[U(\theta) U(\theta)^\top\right] = -\E_\theta\!\left[\nabla_\theta^2 \ell(\theta)\right].$$

### Simple null hypothesis

For a scalar parameter $\theta \in \mathbb{R}$ ($p = 1$) and simple null hypothesis $H_0\colon \theta = \theta_0$, the signed **score test statistic** and two-sided **Rao score statistic** are:{{cite:rao1948}} (§3, p. 53){{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 512)

$$Z_{\mathrm{S}}(\theta_0) = \frac{U(\theta_0)}{\sqrt{\mathcal{I}(\theta_0)}}, \qquad S(\theta_0) = Z_{\mathrm{S}}(\theta_0)^2 = \frac{U(\theta_0)^2}{\mathcal{I}(\theta_0)}.$$

An asymptotic level-$\alpha$ test rejects $H_0$ against $H_1\colon \theta > \theta_0$ when $Z_{\mathrm{S}}(\theta_0) > z_{1-\alpha}$, against $H_1\colon \theta < \theta_0$ when $Z_{\mathrm{S}}(\theta_0) < -z_{1-\alpha}$, and against $H_1\colon \theta \neq \theta_0$ when $S(\theta_0) > \chi^2_{1, 1-\alpha} = z_{1-\alpha/2}^2$.{{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 512)

For a vector parameter $\theta \in \mathbb{R}^p$ ($p \ge 2$) and simple null hypothesis $H_0\colon \theta = \theta_0$ against $H_1\colon \theta \neq \theta_0$, any fixed local direction $h \in \mathbb{R}^p \setminus \{0\}$ yields a scalar directional score $h^\top U(\theta_0)$ with null variance $h^\top \mathcal{I}(\theta_0) h$ and standardized square $(h^\top U(\theta_0))^2 / (h^\top \mathcal{I}(\theta_0) h)$. Maximising this ratio over all non-zero directions $h \in \mathbb{R}^p$ by the Cauchy–Schwarz inequality attains its supremum at $h \propto \mathcal{I}(\theta_0)^{-1} U(\theta_0)$, defining the multiparameter **Rao score statistic**:{{cite:rao1948}} (§3, eqs. 3.2–3.4, p. 53){{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 512)

$$S(\theta_0) = \sup_{h \neq 0} \frac{\left[h^\top U(\theta_0)\right]^2}{h^\top \mathcal{I}(\theta_0) h} = U(\theta_0)^\top \mathcal{I}(\theta_0)^{-1} U(\theta_0).$$

For $n$ independent and identically distributed observations with single-observation information $\mathcal{I}_1(\theta_0)$, $\mathcal{I}(\theta_0) = n \mathcal{I}_1(\theta_0)$ and $S(\theta_0) = \frac{1}{n} U(\theta_0)^\top \mathcal{I}_1(\theta_0)^{-1} U(\theta_0)$. An asymptotic level-$\alpha$ test rejects $H_0$ when $S(\theta_0) > \chi^2_{p, 1-\alpha}$.{{cite:rao1948}} (§3, eq. 3.4, p. 53)

### Composite null hypothesis with nuisance parameters

Partition $\theta = (\psi^\top, \lambda^\top)^\top \in \mathbb{R}^q \times \mathbb{R}^{p-q}$ into a $q$-dimensional target parameter $\psi$ ($1 \le q < p$) and a $(p - q)$-dimensional nuisance parameter $\lambda$, and consider testing $H_0\colon \psi = \psi_0$ against $H_1\colon \psi \neq \psi_0$ with $\lambda$ unrestricted. Let $\tilde{\theta} = (\psi_0^\top, \hat{\lambda}_0^\top)^\top$ denote the null-restricted maximum likelihood estimator obtained by maximising $\ell(\psi_0, \lambda)$ over $\lambda$, so that $U_\lambda(\tilde{\theta}) = 0$ at an interior restricted optimum.{{cite:engle1984}} (§3, pp. 782–783) Partition $U(\theta)$ and $\mathcal{I}(\theta)$ conformably as

$$U(\theta) = \begin{pmatrix} U_\psi(\theta) \\ U_\lambda(\theta) \end{pmatrix}, \qquad \mathcal{I}(\theta) = \begin{pmatrix} \mathcal{I}_{\psi\psi}(\theta) & \mathcal{I}_{\psi\lambda}(\theta) \\ \mathcal{I}_{\lambda\psi}(\theta) & \mathcal{I}_{\lambda\lambda}(\theta) \end{pmatrix}, \qquad \mathcal{I}(\theta)^{-1} = \begin{pmatrix} \mathcal{I}^{\psi\psi}(\theta) & \mathcal{I}^{\psi\lambda}(\theta) \\ \mathcal{I}^{\lambda\psi}(\theta) & \mathcal{I}^{\lambda\lambda}(\theta) \end{pmatrix}.$$

By block matrix inversion, the inverse of the upper-left inverse block $\mathcal{I}^{\psi\psi}(\theta)$ is the Schur complement — the **efficient Fisher information** for $\psi$ in the presence of unknown $\lambda$:{{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, eqs. 12.75–12.76, pp. 512–513){{cite:engle1984}} (§3, p. 783)

$$\mathcal{I}_{\psi\psi\cdot\lambda}(\theta) = \left[\mathcal{I}^{\psi\psi}(\theta)\right]^{-1} = \mathcal{I}_{\psi\psi}(\theta) - \mathcal{I}_{\psi\lambda}(\theta)\mathcal{I}_{\lambda\lambda}(\theta)^{-1}\mathcal{I}_{\lambda\psi}(\theta).$$

Evaluating the quadratic form at $\tilde{\theta}$ where $U_\lambda(\tilde{\theta}) = 0$ annihilates all nuisance score blocks and gives the composite-null **Rao score statistic**:{{cite:rao1948}} (§3, p. 54){{cite:engle1984}} (§3, eq. 13, p. 783)

$$S = U(\tilde{\theta})^\top \mathcal{I}(\tilde{\theta})^{-1} U(\tilde{\theta}) = U_\psi(\tilde{\theta})^\top \mathcal{I}^{\psi\psi}(\tilde{\theta}) U_\psi(\tilde{\theta}) = U_\psi(\tilde{\theta})^\top \mathcal{I}_{\psi\psi\cdot\lambda}(\tilde{\theta})^{-1} U_\psi(\tilde{\theta}).$$

Equivalently, $\tilde{U}_{\psi\cdot\lambda} = U_\psi(\tilde{\theta})$ is the sample **efficient score** evaluated at $\tilde{\theta}$ (whereas for any $\sqrt{n}$-consistent nuisance estimator $\tilde{\lambda}$ that does not set $U_\lambda = 0$ identically, subtracting the regression projection yields Neyman's $C(\alpha)$ efficient score $U_\psi(\psi_0, \tilde{\lambda}) - \mathcal{I}_{\psi\lambda}\mathcal{I}_{\lambda\lambda}^{-1} U_\lambda(\psi_0, \tilde{\lambda})$).{{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 513){{cite:engle1984}} (§1, p. 776) Under $H_0$, $S$ is referred to $\chi^2_{q, 1-\alpha}$.

### General nonlinear constraints and Lagrange multiplier equivalence

More generally, let the composite null hypothesis impose $q$ smooth independent equality constraints $H_0\colon h(\theta) = 0$, where $h\colon \Theta \to \mathbb{R}^q$ ($1 \le q \le p$) has $p \times q$ transposed Jacobian $H(\theta) = \nabla_\theta h(\theta)^\top$ (with entries $H_{jk}(\theta) = \partial h_k(\theta)/\partial\theta_j$) of full column rank $q$.{{cite:rao1948}} (§2, eqs. 2.2–2.3, p. 51; §3, eq. 3.5, pp. 53–54){{cite:white1982}} (§3, p. 8) Maximising $\ell(\theta)$ subject to $h(\theta) = 0$ introduces a Lagrange multiplier vector $\mu \in \mathbb{R}^q$ and the Lagrangian objective:{{cite:dodge2008}} (pp. 292–293){{cite:engle1984}} (§3, pp. 781, 783)

$$\mathcal{L}(\theta, \mu) = \ell(\theta) + h(\theta)^\top \mu.$$

At an interior constrained maximum $(\tilde{\theta}, \tilde{\mu})$, setting partial derivatives with respect to $\theta$ and $\mu$ to zero yields the first-order conditions

$$U(\tilde{\theta}) + H(\tilde{\theta})\tilde{\mu} = 0 \iff U(\tilde{\theta}) = -H(\tilde{\theta})\tilde{\mu}, \qquad h(\tilde{\theta}) = 0$$

(under the opposite sign convention $\mathcal{L}(\theta, \mu) = \ell(\theta) - h(\theta)^\top \mu$, one has $U(\tilde{\theta}) = H(\tilde{\theta})\tilde{\mu}$ with the same quadratic form).{{cite:rao1948}} (§2, eq. 2.3, p. 51){{cite:engle1984}} (§3, pp. 781, 783) Substituting $U(\tilde{\theta}) = -H(\tilde{\theta})\tilde{\mu}$ into $U(\tilde{\theta})^\top \mathcal{I}(\tilde{\theta})^{-1} U(\tilde{\theta})$ produces Samuel D. Silvey's **Lagrange multiplier statistic**:{{cite:rao1948}} (§3, p. 54){{cite:engle1984}} (§3, pp. 781, 783)

$$S = U(\tilde{\theta})^\top \mathcal{I}(\tilde{\theta})^{-1} U(\tilde{\theta}) = \tilde{\mu}^\top H(\tilde{\theta})^\top \mathcal{I}(\tilde{\theta})^{-1} H(\tilde{\theta})\, \tilde{\mu}.$$

Under $H_0\colon h(\theta) = 0$, the asymptotic covariance matrix of $\tilde{\mu}$ is $\big[H(\theta_0)^\top \mathcal{I}(\theta_0)^{-1} H(\theta_0)\big]^{-1}$, so quadratic standardisation of the estimated multiplier vector $\tilde{\mu}$ and quadratic standardisation of the restricted score vector $U(\tilde{\theta})$ are one and the same test.

### Expected, observed and outer-product information variants

In applications where the expected Fisher information $\mathcal{I}(\tilde{\theta}) = -\E_{\tilde{\theta}}[\nabla_\theta^2 \ell(\tilde{\theta})]$ requires an intractable expectation, two asymptotically equivalent replacements under correct model specification are widely used:{{cite:white1982}} (§3, Thm. 3.3 & pp. 6–8){{cite:engle1984}} (§3, p. 785; §6, condition d, p. 797)

- **Observed-information score statistic:** replaces $\mathcal{I}(\tilde{\theta})$ by the observed negative Hessian $J(\tilde{\theta}) = -\nabla_\theta^2 \ell(\tilde{\theta})$, giving $S_{\mathrm{obs}} = U(\tilde{\theta})^\top J(\tilde{\theta})^{-1} U(\tilde{\theta})$. For canonical-link [generalised linear models](generalised-linear-model.qmd) with fixed covariates, $J(\beta) = \mathcal{I}(\beta) = X^\top W(\beta) X$ contains no random responses, so $S_{\mathrm{obs}}$ and $S$ coincide identically; in non-canonical or non-concave models they can differ substantially away from $\hat{\theta}$.
- **Outer-product-of-gradients (OPG) score statistic:** for independent observations with individual score vectors $u_i(\theta) = \nabla_\theta \log f(X_i; \theta)$ summing to $U(\theta) = \sum_{i=1}^n u_i(\theta)$, replaces $\mathcal{I}(\tilde{\theta})$ by $n B_n(\tilde{\theta}) = \sum_{i=1}^n u_i(\tilde{\theta}) u_i(\tilde{\theta})^\top$. Writing $\tilde{G}$ for the $n \times p$ matrix with rows $u_i(\tilde{\theta})^\top$, $S_{\mathrm{OPG}} = \mathbf{1}^\top \tilde{G} (\tilde{G}^\top \tilde{G})^{-1} \tilde{G}^\top \mathbf{1} = n R_{\mathrm{OPG}}^2$ equals $n$ times the uncentered $R^2$ from regressing a column of ones on the individual score contributions — convenient because it uses first derivatives only, though often noisier in small samples than expected or observed curvature.{{cite:white1982}} (§3, pp. 7–8)

## Properties — Invariance, asymptotic chi-squared law and local power

### Exact invariance under smooth reparameterisations

Suppose $\phi = g(\theta)$ is a continuously differentiable one-to-one reparameterisation onto $\Phi = g(\Theta)$ whose $p \times p$ Jacobian $G(\theta) = \partial \phi / \partial \theta^\top$ is nonsingular at $\tilde{\theta}$, and let $\tilde{\phi} = g(\tilde{\theta})$ denote the corresponding restricted maximum likelihood estimator by [invariance of maximum likelihood](invariance-of-maximum-likelihood.qmd). Applying the chain rule transforms the score vector and expected Fisher information matrix covariantly:

$$U_\phi(\tilde{\phi}) = \left(G(\tilde{\theta})^{-1}\right)^\top U_\theta(\tilde{\theta}), \qquad \mathcal{I}_\phi(\tilde{\phi}) = \Var_{\tilde{\phi}}\!\left\{U_\phi(\tilde{\phi})\right\} = \left(G(\tilde{\theta})^{-1}\right)^\top \mathcal{I}_\theta(\tilde{\theta})\, G(\tilde{\theta})^{-1}.$$

Inverting $\mathcal{I}_\phi(\tilde{\phi})$ reverses the matrix product and cancels every Jacobian factor identically:

$$S_\phi(\tilde{\phi}) = U_\phi(\tilde{\phi})^\top \mathcal{I}_\phi(\tilde{\phi})^{-1} U_\phi(\tilde{\phi}) = U_\theta(\tilde{\theta})^\top G(\tilde{\theta})^{-1} \left[G(\tilde{\theta}) \mathcal{I}_\theta(\tilde{\theta})^{-1} G(\tilde{\theta})^\top\right] \left(G(\tilde{\theta})^{-1}\right)^\top U_\theta(\tilde{\theta}) = S_\theta(\tilde{\theta}).$$

Thus the expected-information Rao score statistic takes the *exact same numerical value* in every finite sample regardless of whether a hypothesis is written on a probability, odds, log-odds, rate or reciprocal-mean scale.{{cite:rao1948}} (§3, p. 53) By contrast, the Wald statistic $W_\phi = (\hat{\phi} - \phi_0)^\top \mathcal{I}_\phi(\hat{\phi}) (\hat{\phi} - \phi_0) = [g(\hat{\theta}) - g(\theta_0)]^\top [G(\hat{\theta})^{-1}]^\top \mathcal{I}_\theta(\hat{\theta}) G(\hat{\theta})^{-1} [g(\hat{\theta}) - g(\theta_0)]$ replaces the nonlinear chord $g(\hat{\theta}) - g(\theta_0)$ by its tangent $G(\hat{\theta})(\hat{\theta} - \theta_0)$ only asymptotically, allowing nonlinear reparameterisations to produce arbitrarily small or large finite-sample Wald values on the exact same dataset.

### Asymptotic null chi-squared law and local Pitman power

Let $X_1, \dots, X_n$ be independent and identically distributed from a regular family $\{f(x; \theta) \colon \theta \in \Theta\}$ that is quadratic-mean differentiable (or satisfies Cramér–Le Cam third-derivative domination) at an interior null parameter $\theta_0 = (\psi_0^\top, \lambda_0^\top)^\top \in \operatorname{int}(\Theta)$ with positive-definite single-observation Fisher information $\mathcal{I}_1(\theta_0)$.{{cite:lehmann_romano2005}} (Ch. 12, §§12.4.3–12.4.4, Thm. 12.4.2, pp. 511–516){{cite:engle1984}} (§6, conditions a–e, p. 797) Consider testing $H_0\colon \psi = \psi_0$ ($q$ restrictions) under the Pitman sequence of local alternatives $\theta_n = (\psi_0^\top + \delta^\top / \sqrt{n},\, \lambda_0^\top)^\top$ for fixed $\delta \in \mathbb{R}^q$:

1. **Asymptotic null distribution ($\delta = 0$).** Under $H_0$, $\frac{1}{\sqrt{n}} U_\psi(\tilde{\theta}) \xrightarrow{d} \mathcal{N}_q\big(0,\, \mathcal{I}_{1,\psi\psi\cdot\lambda}(\theta_0)\big)$ and $S_n \xrightarrow{d} \chi^2_q$, with degrees of freedom equal to the number of independent scalar constraints $q$.{{cite:rao1948}} (§§2–3, pp. 51–54){{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, pp. 512–513)
2. **Local Pitman power and first-order equivalence ($\delta \neq 0$).** Under $\theta_n$, the Rao score statistic $S_n$, the likelihood-ratio statistic $G_n^2 = 2\{\ell(\hat{\theta}) - \ell(\tilde{\theta})\}$, and the Wald statistic $W_n = n(\hat{\psi} - \psi_0)^\top \mathcal{I}_{1,\psi\psi\cdot\lambda}(\hat{\theta})(\hat{\psi} - \psi_0)$ satisfy $S_n - G_n^2 \xrightarrow{p} 0$ and $S_n - W_n \xrightarrow{p} 0$, and all three converge in distribution to the same noncentral chi-squared distribution $\chi^2_q(\Lambda)$ with noncentrality parameter:{{cite:lehmann_romano2005}} (Ch. 12, §§12.4.2–12.4.4, eq. 12.74, pp. 510–516){{cite:engle1984}} (§6, Theorem 1 & pp. 798–800)

$$\Lambda = \delta^\top \mathcal{I}_{1,\psi\psi\cdot\lambda}(\theta_0)\, \delta = \delta^\top \left[\mathcal{I}_{1,\psi\psi}(\theta_0) - \mathcal{I}_{1,\psi\lambda}(\theta_0)\mathcal{I}_{1,\lambda\lambda}(\theta_0)^{-1}\mathcal{I}_{1,\lambda\psi}(\theta_0)\right] \delta.$$

3. **Local optimality.** For a scalar parameter ($q = 1$) without nuisance parameters, differentiating the [power function](power-function.qmd) $\beta_\phi(\theta) = \E_\theta[\phi(X)]$ at $\theta_0$ under the integral sign gives $\beta_\phi'(\theta_0) = \E_{\theta_0}[\phi(X) U(\theta_0)]$; by the generalised [Neyman–Pearson lemma](neyman-pearson-lemma.qmd), rejecting for large $U(\theta_0)$ maximises $\beta_\phi'(\theta_0)$ among all level-$\alpha$ tests, making the one-sided score test locally most powerful when calibrated exactly and locally asymptotically uniformly most powerful.{{cite:rao1948}} (§3, eqs. 3.1–3.2, p. 53){{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 511) For $q \ge 2$, $S_n$ is asymptotically locally most powerful among tests invariant to orthogonal rotations in the Fisher-information metric.{{cite:engle1984}} (§6, pp. 799–801)

::: {.callout-note collapse="true" title="Proof"}
::: {.proof}
Under $\theta_n = (\psi_0^\top + \delta^\top/\sqrt{n},\, \lambda_0^\top)^\top$, Le Cam's local asymptotic expansion (or a first-order Taylor expansion of $\frac{1}{\sqrt{n}} U(\theta_0)$ around $\theta_n$ combined with the multivariate [central limit theorem](central-limit-theorem.qmd) at $\theta_n$) gives

$$\frac{1}{\sqrt{n}} \begin{pmatrix} U_\psi(\theta_0) \\ U_\lambda(\theta_0) \end{pmatrix} \xrightarrow{d} \mathcal{N}_p\!\left(\begin{pmatrix} \mathcal{I}_{1,\psi\psi}(\theta_0)\delta \\ \mathcal{I}_{1,\lambda\psi}(\theta_0)\delta \end{pmatrix},\, \mathcal{I}_1(\theta_0)\right).$$

Expanding the restricted nuisance score equation $0 = \frac{1}{\sqrt{n}} U_\lambda(\psi_0, \hat{\lambda}_0)$ around $\lambda_0$ gives

$$0 = \frac{1}{\sqrt{n}} U_\lambda(\theta_0) - \mathcal{I}_{1,\lambda\lambda}(\theta_0)\sqrt{n}(\hat{\lambda}_0 - \lambda_0) + o_p(1) \implies \sqrt{n}(\hat{\lambda}_0 - \lambda_0) = \mathcal{I}_{1,\lambda\lambda}(\theta_0)^{-1} \frac{1}{\sqrt{n}} U_\lambda(\theta_0) + o_p(1),$$

because $-\frac{1}{n}\nabla_{\lambda\lambda}^2 \ell(\psi_0, \bar{\lambda}) \xrightarrow{p} \mathcal{I}_{1,\lambda\lambda}(\theta_0)$ by the uniform law of large numbers and contiguity. Expanding $\frac{1}{\sqrt{n}} U_\psi(\psi_0, \hat{\lambda}_0)$ around $\lambda_0$ and substituting $\sqrt{n}(\hat{\lambda}_0 - \lambda_0)$ yields

$$\frac{1}{\sqrt{n}} U_\psi(\tilde{\theta}) = \frac{1}{\sqrt{n}} U_\psi(\theta_0) - \mathcal{I}_{1,\psi\lambda}(\theta_0)\sqrt{n}(\hat{\lambda}_0 - \lambda_0) + o_p(1) = \begin{pmatrix} I_q & -\mathcal{I}_{1,\psi\lambda}(\theta_0)\mathcal{I}_{1,\lambda\lambda}(\theta_0)^{-1} \end{pmatrix} \frac{1}{\sqrt{n}} U(\theta_0) + o_p(1).$$

Write $M = \begin{pmatrix} I_q & -\mathcal{I}_{1,\psi\lambda}(\theta_0)\mathcal{I}_{1,\lambda\lambda}(\theta_0)^{-1} \end{pmatrix}$. Applying the linear map $M$ to the limiting normal distribution of $\frac{1}{\sqrt{n}} U(\theta_0)$ produces asymptotic mean

$$M \begin{pmatrix} \mathcal{I}_{1,\psi\psi}(\theta_0)\delta \\ \mathcal{I}_{1,\lambda\psi}(\theta_0)\delta \end{pmatrix} = \left[\mathcal{I}_{1,\psi\psi}(\theta_0) - \mathcal{I}_{1,\psi\lambda}(\theta_0)\mathcal{I}_{1,\lambda\lambda}(\theta_0)^{-1}\mathcal{I}_{1,\lambda\psi}(\theta_0)\right]\delta = \mathcal{I}_{1,\psi\psi\cdot\lambda}(\theta_0)\delta$$

and asymptotic covariance matrix $M \mathcal{I}_1(\theta_0) M^\top = \mathcal{I}_{1,\psi\psi\cdot\lambda}(\theta_0)$. Since $\frac{1}{n}\mathcal{I}_{\psi\psi\cdot\lambda}(\tilde{\theta}) \xrightarrow{p} \mathcal{I}_{1,\psi\psi\cdot\lambda}(\theta_0) \succ 0$ by continuity of $\mathcal{I}_1(\cdot)$ and consistency of $\tilde{\theta} \xrightarrow{p} \theta_0$, Slutsky's theorem gives

$$\mathcal{I}_{\psi\psi\cdot\lambda}(\tilde{\theta})^{-1/2} U_\psi(\tilde{\theta}) \xrightarrow{d} \mathcal{N}_q\!\left(\mathcal{I}_{1,\psi\psi\cdot\lambda}(\theta_0)^{1/2}\delta,\, I_q\right).$$

Taking the squared Euclidean norm via the continuous mapping theorem proves $S_n \xrightarrow{d} \chi^2_q(\Lambda)$ with $\Lambda = \delta^\top \mathcal{I}_{1,\psi\psi\cdot\lambda}(\theta_0)\delta$, specialising to central $\chi^2_q$ when $\delta = 0$.{{cite:lehmann_romano2005}} (Ch. 12, §§12.4.3–12.4.4, pp. 511–516){{cite:engle1984}} (§6, eqs. 47–49, pp. 797–800)
:::
:::

### Equivalence to Pearson's chi-squared statistic and linear-model $n R^2$ tests

Two celebrated classical statistics emerge as exact algebraic special cases of the Rao score test:

- **Multinomial goodness-of-fit.** Let $(Y_1, \dots, Y_K) \sim \mathrm{Multinomial}(n; p_1, \dots, p_K)$ and test $H_0\colon p_j = \pi_j$ for $j = 1, \dots, K$ ($\pi_j > 0$, $\sum_{j=1}^K \pi_j = 1$). Parameterising by the $K - 1$ free probabilities $\theta = (p_1, \dots, p_{K-1})^\top$ with $p_K = 1 - \sum_{j=1}^{K-1} p_j$, the score at $\pi$ has components $U_j(\pi) = Y_j / \pi_j - Y_K / \pi_K$ and the $(K - 1) \times (K - 1)$ expected information matrix is $\mathcal{I}(\pi) = n\big(\operatorname{diag}(\pi_1^{-1}, \dots, \pi_{K-1}^{-1}) + \pi_K^{-1}\mathbf{1}\mathbf{1}^\top\big)$, whose Sherman–Morrison inverse is $\mathcal{I}(\pi)^{-1} = \frac{1}{n}\big(\operatorname{diag}(\pi_1, \dots, \pi_{K-1}) - \tilde{\pi}\tilde{\pi}^\top\big)$ for $\tilde{\pi} = (\pi_1, \dots, \pi_{K-1})^\top$. Expanding $U(\pi)^\top \mathcal{I}(\pi)^{-1} U(\pi)$ yields Karl Pearson's [goodness-of-fit statistic](chi-squared-test-with-known-cell-probabilities.qmd) identically:{{cite:lehmann_romano2005}} (Ch. 12, §12.4.4, Ex. 12.4.6, p. 515; Problem 12.56, p. 524){{cite:agresti_ryu2010}} (§2, p. 216)

$$S(\pi) = U(\pi)^\top \mathcal{I}(\pi)^{-1} U(\pi) = \sum_{j=1}^K \frac{(Y_j - n\pi_j)^2}{n\pi_j}.$$

- **Auxiliary $n R^2$ regression and the $W \ge G^2 \ge S$ inequality.** In the Gaussian linear model $y = X_1\beta_1 + X_2\beta_2 + \varepsilon$ with $\varepsilon \sim \mathcal{N}_n(0, \sigma^2 I_n)$ and unknown $\sigma^2$, let $\mathrm{RSS}_0 = \|\tilde{e}\|^2$ and $\mathrm{RSS}_1 = \|\hat{e}\|^2$ be the residual sums of squares from ordinary least squares under $H_0\colon \beta_1 = 0$ ($q$ restrictions) and under the full model. Because $(\beta, \sigma^2)$ are information-orthogonal and the restricted error-variance MLE is $\tilde{\sigma}^2 = \mathrm{RSS}_0 / n$, the Rao score statistic reduces to $S = n(\mathrm{RSS}_0 - \mathrm{RSS}_1)/\mathrm{RSS}_0 = n R_0^2$, where $R_0^2$ is the uncentered coefficient of determination from regressing the null residuals $\tilde{e}$ on $(X_1, X_2)$.{{cite:engle1984}} (§4, eq. 27, p. 788; §5.2, eqs. 37–38, p. 791) Writing $r = (\mathrm{RSS}_0 - \mathrm{RSS}_1)/\mathrm{RSS}_1 \ge 0$, the three maximum-likelihood statistics are $W = n r$, $G^2 = n\log(1 + r)$ and $S = n r / (1 + r)$. Since $r/(1 + r) \le \log(1 + r) \le r$ for all $r \ge 0$ (with strict inequalities whenever $r > 0$), every sample obeys the deterministic **Berndt–Savin–Breusch inequality**:{{cite:engle1984}} (§4, p. 788; §5.3, eq. 41, pp. 792–793)

$$W \ge G^2 \ge S.$$

### Inversion to score confidence intervals and regions

By the general duality between [tests and confidence intervals](tests-and-confidence-intervals.qmd), collecting all parameter values not rejected by a level-$\alpha$ Rao score test defines an asymptotic $100(1 - \alpha)\%$ **score confidence region** $\{\theta_0 \in \Theta \colon S(\theta_0) \le \chi^2_{p, 1-\alpha}\}$, and profiling out nuisance parameters defines a $100(1 - \alpha)\%$ **profile score confidence interval** $\{\psi_0 \colon U_\psi(\psi_0, \hat{\lambda}_0(\psi_0))^\top \mathcal{I}^{\psi\psi}(\psi_0, \hat{\lambda}_0(\psi_0)) U_\psi(\psi_0, \hat{\lambda}_0(\psi_0)) \le \chi^2_{1, 1-\alpha}\}$ that inherits the exact reparameterisation equivariance of $S$.{{cite:rao1948}} (§5, pp. 56–57)

For a binomial count $Y \sim \mathrm{Binomial}(n, p)$ with sample proportion $\hat{p} = Y/n$, $U(p_0) = n(\hat{p} - p_0)/[p_0(1 - p_0)]$ and $\mathcal{I}(p_0) = n/[p_0(1 - p_0)]$, so $S(p_0) = n(\hat{p} - p_0)^2 / [p_0(1 - p_0)]$.{{cite:engle1984}} (§4, eq. 17, p. 786) Retaining $p_0(1 - p_0)$ in the denominator and solving the quadratic inequality $S(p_0) \le z^2$ ($z = z_{1-\alpha/2}$) gives Wilson's score [interval for a proportion](interval-for-a-proportion.qmd):{{cite:agresti_coull1998}} (§1, eq. 2, p. 120)

$$\frac{\hat{p} + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat{p}(1 - \hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}.$$

Unlike the [Wald interval](wald-interval.qmd) $\hat{p} \pm z\sqrt{\hat{p}(1 - \hat{p})/n}$, which collapses to zero width at $\hat{p} = 0$ or $1$ and severely undercovers for small or extreme binomial probabilities, the score interval centres at the shrinkage midpoint $\frac{n}{n + z^2}\hat{p} + \frac{z^2}{n + z^2}\frac{1}{2}$, stays strictly inside $[0, 1]$ for all $Y \in \{0, \dots, n\}$, and maintains actual coverage close to $1 - \alpha$ even at small $n$.{{cite:agresti_coull1998}} (§§1–2, Table 1, pp. 119–120)

## Worked example — Exponential lifetimes, scale invariance, and a composite regression test

### 1. Simple null, confidence-interval inversion and reparameterisation

Suppose $n = 25$ independent electronic relays have failure times $X_1, \dots, X_{25} \stackrel{\text{iid}}{\sim} \mathrm{Exponential}(\theta)$ with density $f(x; \theta) = \theta e^{-\theta x}$ ($x > 0$, failure rate $\theta > 0$ per thousand hours), and total observed lifetime $\sum_{i=1}^{25} x_i = 20$ thousand hours ($\bar{x} = 20/25 = 4/5 = 0.80$, unrestricted rate MLE $\hat{\theta} = 1/\bar{x} = 5/4 = 1.25$). Test $H_0\colon \theta = 1$ against $H_1\colon \theta \neq 1$ at level $\alpha = 0.05$.

The log-likelihood is $\ell(\theta) = 25\log\theta - 20\theta$, with score $U(\theta) = 25/\theta - 20$ and expected (and observed) Fisher information $\mathcal{I}(\theta) = 25/\theta^2$. Evaluating at $\theta_0 = 1$ gives $U(1) = 25 - 20 = 5$ and $\mathcal{I}(1) = 25$, so

$$S(1) = \frac{5^2}{25} = 1 \qquad \left(p = 2\{1 - \Phi(1)\} \approx 0.3173\right).$$

For arbitrary $\theta_0 > 0$, $S(\theta_0) = (25/\theta_0 - 20)^2 / (25/\theta_0^2) = (5 - 4\theta_0)^2$. Inverting $S(\theta_0) \le z_{0.975}^2 = 1.96^2$ solves $|5 - 4\theta_0| \le 1.96$, or $4\theta_0 \in [3.04,\, 6.96]$, giving the $95\%$ score confidence interval

$$\theta \in [0.76,\, 1.74].$$

Now compare the likelihood-ratio and Wald statistics across the rate parameterisation $\theta$ and the mean-lifetime parameterisation $\mu = 1/\theta$ ($H_0\colon \mu = 1$, $\hat{\mu} = \bar{x} = 4/5 = 0.80$):

- **Likelihood-ratio statistic (both scales):** $G^2 = 2\{\ell(5/4) - \ell(1)\} = 2\{25\log(5/4) - 25 + 20\} = 50\log(5/4) - 10 \approx 1.1572$.
- **Rate-scale Wald statistic:** $\mathcal{I}_\theta(\hat{\theta}) = 25/(5/4)^2 = 16$, giving $W_\theta = (5/4 - 1)^2 \times 16 = 1$ (matching $S(1) = 1$ because $U(\theta_0)/\sqrt{\mathcal{I}(\theta_0)} = \sqrt{n}(1 - \theta_0/\hat{\theta})$ is exact linear in $\theta_0$ for an exponential rate).
- **Mean-scale Rao score versus Wald statistic:** On the mean scale, $\tilde{\ell}(\mu) = -25\log\mu - 20/\mu$, so $U_\mu(\mu) = -25/\mu + 20/\mu^2$ and expected Fisher information is $\mathcal{I}_\mu(\mu) = \E_\mu[-(25/\mu^2 - 50\bar{X}/\mu^3)] = 25/\mu^2$. At $\mu_0 = 1$, $U_\mu(1) = -5$ and $\mathcal{I}_\mu(1) = 25$, confirming exact invariance $S_\mu(1) = (-5)^2 / 25 = 1$, and inverting $|5 - 4/\mu_0| \le 1.96$ maps $[0.76, 1.74]$ directly to $\mu \in [50/87,\, 25/19] \approx [0.5747,\, 1.3158]$. By contrast, evaluating $\mathcal{I}_\mu(\hat{\mu}) = 25/(4/5)^2 = 625/16$ at $\hat{\mu} = 4/5$ yields the mean-scale Wald statistic

$$W_\mu = \left(\frac{4}{5} - 1\right)^2 \times \frac{625}{16} = \frac{1}{25} \times \frac{625}{16} = \frac{25}{16} = 1.5625 \neq 1.$$

### 2. Composite linear regression test and the finite-sample trinity ordering

In a Gaussian linear regression $y = X_2\beta_2 + X_1\beta_1 + \varepsilon$ with $n = 40$ observations, $p_2 = 2$ baseline covariates (intercept and age) and $q = 2$ candidate biomarker covariates in $X_1$, suppose the baseline ordinary least squares fit gives $\mathrm{RSS}_0 = 100$ and the full four-parameter fit gives $\mathrm{RSS}_1 = 80$. Regressing the baseline residuals $\tilde{e}$ on all four columns explains sum of squares $\mathrm{RSS}_0 - \mathrm{RSS}_1 = 20$, so $R_0^2 = 20/100 = 1/5 = 0.20$ and $r = (100 - 80)/80 = 1/4 = 0.25$. The three maximum-likelihood statistics for $H_0\colon \beta_1 = 0$ are

$$S = n R_0^2 = 40 \times \frac{1}{5} = 8, \qquad G^2 = 40\log\!\left(\frac{100}{80}\right) = 40\log\!\left(\frac{5}{4}\right) \approx 8.9257, \qquad W = 40 \times \frac{20}{80} = 10,$$

illustrating $W = 10 > G^2 \approx 8.9257 > S = 8$. Because the $\chi^2_2$ upper-tail probability is $\mathbb{P}(\chi^2_2 > c) = e^{-c/2}$, the asymptotic $\chi^2_2$ $p$-values are $e^{-4} \approx 0.0183$ for $S$, $(4/5)^{20} \approx 0.0115$ for $G^2$, and $e^{-5} \approx 0.0067$ for $W$, whereas exact finite-sample calibration converts all three monotonically into the single $F_{2, 36}$ ratio $F = \frac{20/2}{80/36} = \frac{9}{2} = 4.5$.

### Your turn

A reliability laboratory observes $n = 16$ independent lifetimes $X_1, \dots, X_{16} \stackrel{\text{iid}}{\sim} \mathrm{Exponential}(\theta)$ with total lifetime $\sum_{i=1}^{16} x_i = 20$ thousand hours ($\bar{x} = 5/4 = 1.25$, $\hat{\theta} = 4/5 = 0.80$).

1. Compute the score $U(1)$, expected Fisher information $\mathcal{I}(1)$, and Rao score statistic $S(1)$ for testing $H_0\colon \theta = 1$ against $H_1\colon \theta \neq 1$.
2. Invert $S(\theta_0) \le 1.96^2$ to find the exact $95\%$ score confidence interval for the rate $\theta$ and the corresponding $95\%$ score confidence interval for the mean lifetime $\mu = 1/\theta$.
3. Compute the likelihood-ratio statistic $G^2$ and the mean-scale Wald statistic $W_\mu$ for $H_0\colon \mu = 1$, and compare $W_\mu$ with $S_\mu(1)$.

::: {.callout-tip collapse="true" title="Answer"}

1. Here $\ell(\theta) = 16\log\theta - 20\theta$, so $U(\theta) = 16/\theta - 20$ and $\mathcal{I}(\theta) = 16/\theta^2$. At $\theta_0 = 1$, $U(1) = 16 - 20 = -4$ and $\mathcal{I}(1) = 16$, giving $S(1) = (-4)^2 / 16 = 16/16 = 1$.
2. For general $\theta_0 > 0$, $S(\theta_0) = (16/\theta_0 - 20)^2 / (16/\theta_0^2) = (4 - 5\theta_0)^2$. Solving $|4 - 5\theta_0| \le 1.96$ gives $5\theta_0 \in [2.04,\, 5.96]$, so the $95\%$ score confidence interval for $\theta$ is $[0.408,\, 1.192] = [51/125,\, 149/125]$. By exact reparameterisation equivariance, inverting on the mean scale $\mu = 1/\theta$ yields $[1/1.192,\, 1/0.408] = [125/149,\, 125/51] \approx [0.8389,\, 2.4510]$ (whereas the symmetric mean-scale Wald interval $\hat{\mu} \pm 1.96(\hat{\mu}/4) = 1.25 \pm 0.6125 = [0.6375,\, 1.8625]$ shifts markedly downward).
3. The likelihood-ratio statistic is $G^2 = 2\{16\log(4/5) - 16 + 20\} = 32\log(4/5) + 8 \approx 0.8594$. On the mean scale $\mu$, $\hat{\mu} = 5/4 = 1.25$ and $\mathcal{I}_\mu(\hat{\mu}) = 16/(5/4)^2 = 256/25$, so $W_\mu = (5/4 - 1)^2 \times (256/25) = (1/16)(256/25) = 16/25 = 0.64$, whereas the mean-scale Rao score statistic remains $S_\mu(1) = (16 - 20)^2 / 16 = 1$.

:::

## Common misconceptions

### Assuming observed information always stays positive and invariant at the null

At an interior unrestricted maximum $\hat{\theta}$, a smooth log-likelihood is locally concave ($J(\hat{\theta}) = -\nabla_\theta^2 \ell(\hat{\theta}) \succeq 0$) and $U(\hat{\theta}) = 0$. Neither property holds automatically at a null value $\theta_0 \neq \hat{\theta}$. When $\ell(\theta)$ is non-concave, observed curvature $J(\theta_0)$ at $\theta_0$ can be zero or *negative*, producing a nonsensical negative observed-information score statistic. For a single Cauchy observation $X_1 = 2$ from $f(x; \theta) = \pi^{-1}\{1 + (x - \theta)^2\}^{-1}$ under $H_0\colon \theta = 0$, differentiating $\ell(\theta) = -\log\pi - \log\{1 + (2 - \theta)^2\}$ gives $U(0) = 4/5 = 0.80$ and observed information

$$J(\theta) = -\ell''(\theta) = \frac{2\left[1 - (2 - \theta)^2\right]}{\left[1 + (2 - \theta)^2\right]^2} \implies J(0) = \frac{2(1 - 4)}{25} = -\frac{6}{25} = -0.24 < 0,$$

because $|X_1 - \theta_0| = 2 > 1$ lies past the inflection point of the Cauchy log-density. Plugging $J(0)$ into $U(0)^2 / J(0)$ gives $(16/25)/(-6/25) = -8/3 \approx -2.6667 < 0$ for a $\chi^2_1$ reference, whereas the expected Fisher information $\mathcal{I}(0) = 1/2 > 0$ yields $S(0) = (16/25)/(1/2) = 32/25 = 1.28 > 0$.{{cite:lehmann_romano2005}} (Ch. 13, §13.3, Ex. 13.3.3, p. 547) Even when $J(\theta_0) > 0$, differentiating twice under $\phi = g(\theta)$ introduces an extra term $-(\partial^2 \theta/\partial \phi^2) U_\theta(\theta_0)$ whenever $U_\theta(\theta_0) \neq 0$: in the $n = 25$ exponential worked example, $J_\theta(1) = 25$ gave $S_{\mathrm{obs},\theta}(1) = 1$, whereas on the mean scale $J_\mu(1) = -\tilde{\ell}''(1) = -25 + 40 = 15$ gives $S_{\mathrm{obs},\mu}(1) = (-5)^2 / 15 = 5/3 \approx 1.6667 \neq 1$. Exact parameterisation invariance belongs to the *expected*-information (and OPG) score statistics, not in general to $S_{\mathrm{obs}}$.

### Equating local optimality with global power against distant alternatives

Because the one-sided score test maximises the derivative $\beta_\phi'(\theta_0)$ of the power curve at $\theta_0$, it is tempting to assume that a Rao score test must be powerful against large departures from $\theta_0$ as well. That conclusion requires monotone likelihood ratios or concave log-likelihoods and fails spectacularly for heavy-tailed densities with redescending scores.{{cite:lehmann_romano2005}} (Ch. 13, §13.3, Ex. 13.3.3, pp. 547–548) For $X_1, \dots, X_n \stackrel{\text{iid}}{\sim} \mathrm{Cauchy}(\theta, 1)$ testing $H_0\colon \theta = 0$ against $H_1\colon \theta > 0$, $\mathcal{I}_1(0) = 1/2$ and the one-sided Rao score statistic

$$Z_{\mathrm{S}}(0) = \sqrt{\frac{2}{n}} \sum_{i=1}^n \frac{2 X_i}{1 + X_i^2}$$

is locally asymptotically uniformly most powerful near $\theta = 0$. Yet for any fixed sample size $n$, as $\theta \to +\infty$ every observation shifts to $+\infty$ and $2X_i/(1 + X_i^2) \xrightarrow{p} 0$, driving $Z_{\mathrm{S}}(0) \xrightarrow{p} 0$ and sending the rejection probability $\mathbb{P}_\theta\{Z_{\mathrm{S}}(0) > z_{1-\alpha}\}$ to $0$ — strictly below the Type I error rate $\alpha$.{{cite:lehmann_romano2005}} (Ch. 13, §13.3, eqs. 13.56–13.57, p. 547) Inspecting only the local slope at $\theta_0$ cannot distinguish a true null from a distant parameter regime where the likelihood has flattened out in the tails.

### Dividing by the unadjusted diagonal block $\mathcal{I}_{\psi\psi}$ when nuisance parameters are estimated

In composite problems $\theta = (\psi, \lambda)$, a common mistake scales $U_\psi(\tilde{\theta})$ by the marginal block inverse $\mathcal{I}_{\psi\psi}(\tilde{\theta})^{-1}$ rather than the partitioned inverse block $\mathcal{I}^{\psi\psi}(\tilde{\theta}) = \mathcal{I}_{\psi\psi\cdot\lambda}(\tilde{\theta})^{-1}$. Because $\mathcal{I}_{\psi\lambda}\mathcal{I}_{\lambda\lambda}^{-1}\mathcal{I}_{\lambda\psi}$ is positive semidefinite, $\mathcal{I}_{\psi\psi\cdot\lambda}(\tilde{\theta}) \preceq \mathcal{I}_{\psi\psi}(\tilde{\theta})$, with equality if and only if $\psi$ and $\lambda$ are orthogonal ($\mathcal{I}_{\psi\lambda}(\tilde{\theta}) = 0$).{{cite:lehmann_romano2005}} (Ch. 12, Problem 12.49, p. 523) Replacing $\hat{\lambda}_0$ for unknown $\lambda_0$ projects out nuisance fluctuations and *reduces* the variance of $U_\psi(\tilde{\theta})$ from $\mathcal{I}_{\psi\psi}$ to $\mathcal{I}_{\psi\psi\cdot\lambda}$; dividing by the larger matrix $\mathcal{I}_{\psi\psi}$ therefore understates $S$ and yields an overly conservative test. In the motivating Poisson infusion example, dividing $U_{\beta_1}(\tilde{\beta})^2 = 225$ by $\mathcal{I}_{11}(\tilde{\beta}) = 50$ instead of $\mathcal{I}_{11\cdot 0}(\tilde{\beta}) = 25$ cuts the statistic in half from $9$ to $4.5$.

### Reading $W \ge G^2 \ge S$ in linear regression as a true power advantage for Wald

Because $W \ge G^2 \ge S$ holds identically for linear restrictions in Gaussian regression with estimated error variance, rejecting via $W$ while failing to reject via $S$ against the same $\chi^2_q$ critical value is often misread as evidence that the Wald test has superior power.{{cite:engle1984}} (§5.3, pp. 792–793) In fact, the identical algebraic inequality holds when $H_0$ is *true*: $W$ divides by the smaller unrestricted variance estimate $\mathrm{RSS}_1/n$ while $S$ divides by the larger restricted estimate $\mathrm{RSS}_0/n$, inflating $W$'s finite-sample Type I error above nominal $\alpha$ and deflating $S$'s below $\alpha$. Once each statistic is referred to its exact finite-sample quantile, all three are strictly monotone transformations of the same $F$ ratio and make identical decisions on every sample.{{cite:engle1984}} (§4, p. 788; §5.3, p. 793)

## Assumptions and limits

1. **Fixed support and quadratic-mean differentiability.** Both fundamental score identities — $\E_{\theta_0}[U(\theta_0)] = 0$ and $\Var_{\theta_0}\{U(\theta_0)\} = -\E_{\theta_0}[\nabla_\theta^2 \ell(\theta_0)]$ — rely on parameter-independent minimal support and dominated differentiability under the integral sign (or Hájek–Le Cam quadratic-mean differentiability).{{cite:white1982}} (§3, Assumption A7 & Thm. 3.3, p. 7){{cite:lehmann_romano2005}} (Ch. 12, §12.4.3, p. 511) For $X_1, \dots, X_n \stackrel{\text{iid}}{\sim} \mathrm{Uniform}(0, \theta)$, the interior log-likelihood gradient $U(\theta) = -n/\theta$ has non-zero expectation $-n/\theta$, extreme order statistics converge at rate $n$ rather than $\sqrt{n}$, and the score test does not apply.
2. **Interior null parameter ($\theta_0 \in \operatorname{int}(\Theta)$).** Standard asymptotic normality of $\tilde{\theta}$ and the central $\chi^2_q$ null law require $\theta_0$ to lie strictly inside an open subset of $\Theta$.{{cite:engle1984}} (§6, condition a, p. 797){{cite:lehmann_romano2005}} (Ch. 12, §12.4.4, Thm. 12.4.2, p. 515) When testing whether a variance component $\sigma_u^2 \ge 0$ equals zero, only perturbations $\sigma_u^2 > 0$ are admissible; unrestricted estimators pile up at zero with positive probability (producing $\frac{1}{2}\chi^2_0 + \frac{1}{2}\chi^2_1$ chi-bar limits for likelihood-ratio tests), and score tests must be formulated as one-sided directional tests when the right-hand score derivative is non-degenerate.
3. **Nonsingular Fisher information and parameter identifiability under $H_0$.** Inverting $\mathcal{I}(\tilde{\theta})$ requires $\mathcal{I}(\theta_0) \succ 0$ and a constraint Jacobian $H(\theta_0)$ of full column rank $q$.{{cite:rao1948}} (§2, p. 51){{cite:engle1984}} (§6, condition c, p. 797) When a nuisance parameter is identified *only* under the alternative — as in testing $H_0\colon \beta = 0$ in $y_t = \beta x_t^\alpha + \varepsilon_t$ where the exponent $\alpha$ vanishes under $H_0$, or testing zero mixing weight in a two-component mixture — the joint Fisher information under $H_0$ is singular and $S(\alpha)$ depends on the unidentified value $\alpha$.{{cite:engle1984}} (§11, p. 823) Valid testing evaluates the process $\{S(\alpha)\}$ across a grid of admissible $\alpha$ values and calibrates $\sup_\alpha S(\alpha)$ using Gaussian-process tail bounds rather than $\chi^2_1$.{{cite:engle1984}} (§11, pp. 823–824)
4. **Model misspecification and sandwich-robust generalized score tests.** If the true data-generating distribution $g$ lies outside the working parametric family $\{f(\cdot; \theta)\}$, the constrained quasi-MLE $\tilde{\theta}$ converges to a pseudo-true parameter $\theta_*$ minimising Kullback–Leibler divergence subject to $h(\theta) = 0$, where the information matrix equality fails: $A(\theta_*) = \E_g[\nabla_\theta^2 \log f(X; \theta_*)]$ no longer equals $-B(\theta_*)$ for $B(\theta_*) = \E_g[u(X; \theta_*) u(X; \theta_*)^\top]$.{{cite:white1982}} (§3, Thm. 3.3 & p. 7) Scaling $U(\tilde{\theta})$ by $-A_n(\tilde{\theta})^{-1}$ or $B_n(\tilde{\theta})^{-1}$ alone distorts asymptotic Type I error (for example, under overdispersed count data with $\Var(Y_i \mid x_i) = \phi\mu_i$, the naive Poisson score statistic converges to $\phi\chi^2_q$). Halbert White's misspecification-robust Lagrange multiplier (generalized score) statistic restores an asymptotic $\chi^2_q$ null law via the Huber–White sandwich estimator $C_n(\tilde{\theta}) = A_n(\tilde{\theta})^{-1} B_n(\tilde{\theta}) A_n(\tilde{\theta})^{-1}$:{{cite:white1982}} (§3, Thm. 3.5, eq. 3.3, p. 8){{cite:engle1984}} (§11, p. 822)

$$S_{\mathrm{rob}} = \frac{1}{n} U(\tilde{\theta})^\top A_n(\tilde{\theta})^{-1} H(\tilde{\theta}) \left[H(\tilde{\theta})^\top C_n(\tilde{\theta}) H(\tilde{\theta})\right]^{-1} H(\tilde{\theta})^\top A_n(\tilde{\theta})^{-1} U(\tilde{\theta}) \xrightarrow{d} \chi^2_q,$$

where $A_n(\theta) = \frac{1}{n}\nabla_\theta^2 \ell(\theta)$ and $B_n(\theta) = \frac{1}{n}\sum_{i=1}^n u_i(\theta) u_i(\theta)^\top$ (simplifying for a simple null $H(\theta) = I_p$ to $\frac{1}{n} U(\theta_0)^\top B_n(\theta_0)^{-1} U(\theta_0)$). Crucially, while both Rao score and Wald statistics recover exact asymptotic $\chi^2_q$ calibration via this sandwich variance replacement, the likelihood-ratio statistic $2\{\ell(\hat{\theta}) - \ell(\tilde{\theta})\}$ converges under misspecification to a weighted sum of independent $\chi^2_1$ variables and cannot be corrected by a single scalar rescaling when $q \ge 2$.{{cite:white1982}} (§3, p. 8)

## Connections

- [Score function](score-function.qmd) and [Fisher information](fisher-information.qmd) — define the log-likelihood gradient $U(\theta)$ and expected curvature matrix $\mathcal{I}(\theta)$ combined in $U(\tilde{\theta})^\top \mathcal{I}(\tilde{\theta})^{-1} U(\tilde{\theta})$.
- [Wald test](wald-test.qmd) and [likelihood-ratio test](likelihood-ratio-test.qmd) — form the classical large-sample likelihood trinity alongside the Rao score test, sharing the same $\chi^2_q(\Lambda)$ local Pitman limit under regularity.
- [Maximum likelihood](maximum-likelihood.qmd), [asymptotic normality of maximum likelihood](asymptotic-normality-of-maximum-likelihood.qmd), and [invariance of maximum likelihood](invariance-of-maximum-likelihood.qmd) — govern the restricted nuisance estimator $\tilde{\theta}$ and the Jacobian cancellation that keeps expected-information score statistics invariant under smooth reparameterisations.
- [Fisher scoring](fisher-scoring.qmd) — updates a null-restricted fit by $\tilde{\theta}^{(1)} = \tilde{\theta} + \mathcal{I}(\tilde{\theta})^{-1} U(\tilde{\theta})$, making $S = (\tilde{\theta}^{(1)} - \tilde{\theta})^\top \mathcal{I}(\tilde{\theta})(\tilde{\theta}^{(1)} - \tilde{\theta})$ identical to a Wald quadratic form after one scoring step from the null.
- [Chi-squared distribution](chi-squared-distribution.qmd) and [chi-squared test with known cell probabilities](chi-squared-test-with-known-cell-probabilities.qmd) — supply the limiting null reference law and the multinomial specialisation where Rao's score statistic equals Pearson's $\sum_j (Y_j - n\pi_j)^2/(n\pi_j)$ identically.
- [Confidence interval](confidence-interval.qmd), [tests and confidence intervals](tests-and-confidence-intervals.qmd), [interval for a proportion](interval-for-a-proportion.qmd), and [Wald interval](wald-interval.qmd) — link inversion of $S(\theta_0) \le z_{1-\alpha/2}^2$ to Wilson's boundary-safe binomial score interval.
- [Log-rank test](log-rank-test.qmd) and [Cox proportional hazards model](cox-proportional-hazards-model.qmd) — in right-censored survival data without ties, the two-group log-rank test is identically the partial-likelihood Rao score test of zero log hazard ratio.
- [Maximum likelihood under the wrong model](maximum-likelihood-under-the-wrong-model.qmd) and [quasi-score and quasi-likelihood](quasi-score-and-quasi-likelihood.qmd) — extend score testing to misspecified likelihoods and moment estimating equations via the Huber–White sandwich variance.

## Check yourself

1. In $n = 20$ independent Bernoulli trials testing $H_0\colon p = 0.50$ against $H_1\colon p \neq 0.50$, suppose $Y = 16$ successes occur ($\hat{p} = 0.80$). Compute the Rao score statistic $S(0.50)$, the Wald statistic $W$, and the likelihood-ratio statistic $G^2$. Then explain what happens to $S(0.50)$ and $W$ if all $20$ trials are successes ($Y = 20$).

::: {.callout-tip collapse="true" title="Answer"}

At $p_0 = 0.50$ with $n = 20$ and $\hat{p} = 16/20 = 0.80$:
- The Rao score statistic uses the null variance $p_0(1 - p_0)/n = 0.25/20$, giving $S(0.50) = 20(0.80 - 0.50)^2 / (0.50 \times 0.50) = 20(0.09)/0.25 = 36/5 = 7.2$.
- The Wald statistic uses the unrestricted plug-in variance $\hat{p}(1 - \hat{p})/n = 0.16/20$, giving $W = 20(0.80 - 0.50)^2 / (0.80 \times 0.20) = 1.80/0.16 = 45/4 = 11.25$.
- The likelihood-ratio statistic is $G^2 = 2\{16\log(0.80/0.50) + 4\log(0.20/0.50)\} = 32\log(1.6) + 8\log(0.4) \approx 7.7098$.

If $Y = 20$ ($\hat{p} = 1$), the Rao score statistic remains completely well defined at $S(0.50) = 20(1 - 0.50)^2 / 0.25 = 20$, whereas the plug-in variance $\hat{p}(1 - \hat{p})/n$ vanishes so the Wald denominator collapses to zero.

:::

2. A two-parameter model with $\theta = (\psi, \lambda)$ is fitted under $H_0\colon \psi = 0$, yielding restricted estimate $\tilde{\theta} = (0, \hat{\lambda}_0)^\top$, score vector $U(\tilde{\theta}) = (12, 0)^\top$, and expected Fisher information matrix

$$\mathcal{I}(\tilde{\theta}) = \begin{pmatrix} 50 & 30 \\ 30 & 25 \end{pmatrix}.$$

Compute the efficient information $\mathcal{I}_{\psi\psi\cdot\lambda}(\tilde{\theta})$, the valid Rao score statistic $S$, and the naive ratio $U_\psi(\tilde{\theta})^2 / \mathcal{I}_{\psi\psi}(\tilde{\theta})$. How does ignoring nuisance estimation affect the level-$\alpha = 0.05$ decision ($\chi^2_{1, 0.95} \approx 3.8415$)?

::: {.callout-tip collapse="true" title="Answer"}

The efficient Fisher information for $\psi$ adjusting for $\hat{\lambda}_0$ is the Schur complement $\mathcal{I}_{\psi\psi\cdot\lambda}(\tilde{\theta}) = 50 - 30^2 / 25 = 50 - 900/25 = 50 - 36 = 14$. Hence the valid Rao score statistic is $S = 12^2 / 14 = 144/14 = 72/7 \approx 10.2857 > 3.8415$, decisively rejecting $H_0$ ($p \approx 0.0013$). The naive unadjusted ratio divides by $\mathcal{I}_{\psi\psi}(\tilde{\theta}) = 50$ to get $12^2 / 50 = 144/50 = 72/25 = 2.88 < 3.8415$ ($p \approx 0.0897$), falsely failing to reject $H_0$ because strong off-diagonal correlation ($\mathcal{I}_{\psi\lambda} = 30$) makes the constrained score much less variable than the marginal score at fixed $\lambda$.

:::

3. An analyst fits a working $\mathrm{Poisson}(\lambda)$ likelihood to $n = 100$ independent count observations to test $H_0\colon \lambda = 4$ against $H_1\colon \lambda \neq 4$. The sample mean is $\bar{y} = 4.60$ and the average squared deviation around the null mean is $\frac{1}{100}\sum_{i=1}^{100} (y_i - 4)^2 = 12$. Compute both the model-based Poisson Rao score statistic $S_{\mathrm{Pois}}(4)$ and White's misspecification-robust score statistic $S_{\mathrm{rob}}(4)$, and explain why their conclusions differ at $\alpha = 0.05$.

::: {.callout-tip collapse="true" title="Answer"}

For a working $\mathrm{Poisson}(\lambda)$ model, each observation's score is $u_i(\lambda) = (y_i - \lambda)/\lambda$. At $\lambda_0 = 4$, the total score is $U(4) = \sum_{i=1}^{100}(y_i - 4)/4 = 100(4.60 - 4)/4 = 60/4 = 15$, and the Poisson expected Fisher information is $\mathcal{I}(4) = n/\lambda_0 = 100/4 = 25$, giving $S_{\mathrm{Pois}}(4) = 15^2 / 25 = 225/25 = 9 > 3.8415$ ($p \approx 0.0027$, rejecting $H_0$). However, the empirical second moment around $4$ is $12 = 3 \times 4$ (threefold overdispersion relative to the Poisson variance assumption $\Var(Y_i) = 4$), so the outer-product score variance is $n B_n(4) = \sum_{i=1}^{100} [(y_i - 4)/4]^2 = \frac{100 \times 12}{16} = 75$. For a simple null, White's sandwich-robust statistic simplifies to $S_{\mathrm{rob}}(4) = U(4)^2 / [n B_n(4)] = 225 / 75 = 3 < 3.8415$ ($p \approx 0.0833$, failing to reject $H_0$): the apparent Poisson significance was an artefact of understating count variance threefold.

:::

## History

Two foundational score procedures preceded the general theory by decades: Karl Pearson's 1900 multinomial goodness-of-fit criterion and Edwin B. Wilson's 1927 binomial confidence interval both turned out retroactively to be exact specialisations of Rao score testing and inversion.{{cite:lehmann_romano2005}} (Ch. 12, §12.4.4, Ex. 12.4.6, p. 515; Problem 12.56, p. 524){{cite:agresti_coull1998}} (§1, p. 120) Building on Ronald A. Fisher's terminology of the *efficient score* and one-sided locally most powerful tests developed with S. J. Poti in 1946, Calyampudi Radhakrishna Rao — while completing his 1948 Cambridge doctorate on genetic linkage and anthropometric data{{cite:dodge2008}} (p. 450) — published the general multiparameter simple and composite score test, constrained Lagrangian derivation, parallel-sample homogeneity test and score-inverted confidence regions in *Mathematical Proceedings of the Cambridge Philosophical Society* in 1948, explicitly noting its computational simplicity and theoretical advantages alongside Abraham Wald's 1943 large-sample test.{{cite:rao1948}} (§§1–5, pp. 50–57)

Eleven years later, John Aitchison and Samuel D. Silvey in 1958 and Silvey in 1959 rederived constrained likelihood testing through classical Lagrange multipliers{{cite:dodge2008}} (pp. 292–293) and proved its algebraic identity with Rao's score statistic, establishing the *Lagrange multiplier test* terminology across econometrics, while Jerzy Neyman introduced the closely related $\sqrt{n}$-consistent $C(\alpha)$ residual-score test in 1959.{{cite:engle1984}} (§1, p. 776; §3, p. 781){{cite:white1982}} (§3, p. 8) Starting in the late 1970s, Trevor S. Breusch, Adrian R. Pagan, Leslie G. Godfrey and Robert F. Engle demonstrated that Lagrange multiplier tests for omitted variables, heteroscedasticity, serial correlation and autoregressive conditional heteroscedasticity collapse to elementary $n R^2$ auxiliary regressions on baseline residuals, turning the score principle into the standard diagnostic workhorse of applied econometrics and popularising the geometric unification of the Wald, likelihood-ratio and Lagrange multiplier trinity.{{cite:engle1984}} (§§1, 3, 5, 7–8, pp. 776, 780–784, 791–793, 801–806)

In 1982 Halbert White (alongside John T. Kent in biostatistics) established sandwich-robust Lagrange multiplier tests and the information-matrix specification test for misspecified quasi-likelihood models, showing why score and Wald statistics admit direct variance robustification whereas likelihood-ratio statistics do not.{{cite:white1982}} (§§3–4, Thms. 3.3–3.5, pp. 7–11){{cite:engle1984}} (§11, pp. 822–823) Subsequent work in categorical data analysis, generalised linear models and biostatistics established the superior finite-sample coverage of score-inverted intervals for proportions and contingency-table parameters and extended pseudo-score and estimating-equation score tests to complex designs.{{cite:agresti_coull1998}} (§§1–2, pp. 119–120){{cite:agresti_ryu2010}} (§§1–2, pp. 215–217)
