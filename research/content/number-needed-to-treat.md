## Lead context

When an active [treatment](treatment.qmd) lowers the probability of an adverse event such as death, stroke or relapse relative to a control regimen, this reciprocal gives the size of treated cohort at which the expected count of adverse events drops by one.{{cite:hernan_robins2020}} (Ch. 1, §1.3, Fine Point 1.2, p. 8){{cite:cook_sackett1995}} (pp. 452–453) Equivalently, when the endpoint is coded as a favourable clinical response such as remission or cure, it is the reciprocal of the absolute increase in the probability of that favourable outcome.{{cite:vancak_goldberg_levine2022}} (§1.1, p. 3300)

Clinical reporting relies on this scale because relative summaries such as the relative risk reduction or the [odds ratio](odds-ratio.qmd) cancel out baseline risk: halving an event probability from two in ten to one in ten and halving it from two in a thousand to one in a thousand yield the same fifty per cent relative reduction, yet require treating ten patients in the first population and a thousand in the second to prevent one expected event.{{cite:cook_sackett1995}} (p. 453) At the same time, the number needed to treat is neither an intrinsic constant of a therapy nor a count of biological responders. It changes whenever the untreated baseline risk, the comparison regimen, the outcome definition or the duration of follow-up changes,{{cite:hernan_robins2020}} (Ch. 1, §1.3, Fine Point 1.2, p. 8){{cite:altman_andersen1999}} (p. 1492) and an average of ten treated patients per prevented event is compatible both with uniform risk reduction across all ten patients and with concentrated protection in a subset.{{cite:hernan_robins2020}} (Ch. 1, §§1.2, 1.4, pp. 6, 9–10)

Mathematically, mapping an additive risk contrast onto its reciprocal introduces a singularity at zero treatment effect. Null effects map to infinity rather than zero, finite-sample plug-in estimators suffer upward convexity [bias](bias-of-an-estimator.qmd) and lack finite moments under binomial sampling, subgroup values combine through a [harmonic mean](harmonic-mean.qmd) rather than an arithmetic mean by [Jensen's inequality](jensen-s-inequality.qmd), and [confidence intervals](confidence-interval.qmd) from trials whose risk-difference interval crosses zero pass continuously through infinity between benefit and harm.{{cite:altman1998_nnt}} (pp. 1309–1311){{cite:vancak_goldberg_levine2022}} (§1.1, pp. 3300–3301; §2.3, eqs. 4–5, p. 3303) Sound statistical analysis is therefore carried out on the probability or survival scale first and translated to the reciprocal scale only for reporting.

## Motivating example — Relative benefit across unequal baseline risks

Consider antihypertensive drug therapy to prevent stroke over five years in two clinical strata examined by Cook and Sackett from pooled randomised trial overviews.{{cite:cook_sackett1995}} (p. 453, Table) Among moderately hypertensive patients (entry diastolic blood pressure below $115\text{ mm Hg}$ in the moderate trials), the five-year stroke probability is $0.20$ on placebo and $0.12$ on active antihypertensive therapy. Among mildly hypertensive patients (entry diastolic blood pressure below $110\text{ mm Hg}$), the five-year stroke probability is $0.015$ on placebo and $0.009$ on active therapy.{{cite:cook_sackett1995}} (p. 453, Table)

| Clinical stratum | Five-year control risk $p_0$ | Five-year active risk $p_1$ | Relative risk reduction $(p_0 - p_1)/p_0$ | Absolute risk reduction $p_0 - p_1$ | Number needed to treat $1/(p_0 - p_1)$ |
|---|---:|---:|---:|---:|---:|
| Moderate hypertension | $0.20 = 1/5$ | $0.12 = 3/25$ | $0.40$ | $0.08 = 2/25$ | $25/2 = 12.5$ (reported as $13$) |
| Mild hypertension | $0.015 = 3/200$ | $0.009 = 9/1000$ | $0.40$ | $0.006 = 3/500$ | $500/3 \approx 166.7$ (reported as $167$) |

Judged by relative efficacy alone, the two strata look indistinguishable: in both groups the relative risk is $0.60$ and the relative risk reduction is $(0.20 - 0.12)/0.20 = (0.015 - 0.009)/0.015 = 0.40$, a forty per cent proportional reduction in five-year stroke risk.{{cite:cook_sackett1995}} (p. 453) That invariance across baseline risk is precisely why multiplicative models are convenient for pooling evidence across trials, yet it conceals the scale on which treatment burden, drug cost and toxicity are paid: every treated patient bears the daily cost and side-effect exposure of therapy, whether or not that patient would have suffered a stroke untreated.{{cite:cook_sackett1995}} (p. 453)

Translating each stratum's absolute risk reduction into its reciprocal exposes the thirteen-fold clinical gap between the two groups. In moderate hypertension, $p_0 - p_1 = 0.08 = 2/25$, so $1/(p_0 - p_1) = 25/2 = 12.5$: treating $25$ patients for five years prevents $2$ expected strokes, or about $13$ patients per prevented stroke.{{cite:cook_sackett1995}} (p. 453) In mild hypertension, $p_0 - p_1 = 0.006 = 3/500$, so $1/(p_0 - p_1) = 500/3 \approx 166.7$: preventing one expected stroke over five years requires treating roughly $167$ patients.{{cite:cook_sackett1995}} (p. 453, Table) Weighing that expected gain against five years of medication cost and adverse effects routinely leads to different prescribing thresholds in the two strata despite identical relative risk reductions.{{cite:cook_sackett1995}} (p. 453)

## Intuition

Suppose an adverse outcome occurs over a fixed follow-up window with probability $p_0$ under a control condition and $p_1 < p_0$ under an active treatment. In a cohort of $m$ individuals whose counterfactual risks match that target population, the expected count of adverse events is $m p_0$ without treatment and $m p_1$ with treatment. By linearity of expectation, switching all $m$ individuals from control to active treatment reduces the expected number of adverse outcomes by $m(p_0 - p_1)$. Asking how large the treated cohort $m$ must be for this expected reduction to equal one event sets $m(p_0 - p_1) = 1$, which solves immediately to $m = 1/(p_0 - p_1)$.{{cite:hernan_robins2020}} (Ch. 1, §1.3, Fine Point 1.2, p. 8)

Because $1/(p_0 - p_1)$ is a ratio of expectations rather than a count of specific individuals, its exact value is generally a non-integer real number at least $1$. An exact value of $12.5$ means two fewer expected events per $25$ treated patients, or eight fewer per $100$. In bedside summaries, beneficial non-integer estimates are often rounded up to the next whole integer ($\lceil 12.5 \rceil = 13$) so that the quoted whole number of patients achieves at least one expected prevented event.{{cite:cook_sackett1995}} (p. 453) That rounding is purely a presentation convention at the final reporting step; intermediate calculations, baseline-risk rescalings and confidence-interval inversions must retain the unrounded real values to avoid compounding rounding error.{{cite:cook_sackett1995}} (p. 454)

The reciprocal transformation also inverts the geometry of the [effect-size](effect-size.qmd) axis. On the additive risk-reduction scale $\Delta = p_0 - p_1 \in [-1, 1]$, zero treatment effect lies at the centre $\Delta = 0$, with beneficial effects in $(0, 1]$ and harmful effects in $[-1, 0)$. Applying $\Delta \mapsto 1/\Delta$ sends complete certainty of benefit ($\Delta = 1$, where every untreated patient experiences the adverse event and no treated patient does) to $+1$, sends complete certainty of harm ($\Delta = -1$) to $-1$, and sends the null value $\Delta = 0$ to infinity.{{cite:altman1998_nnt}} (Fig. 2, pp. 1310–1311) Consequently, no real value inside the open interval $(-1, 1)$ can ever occur as a number needed to treat, and infinity sits in the middle of the continuous effect scale — separating modest benefit from modest harm — rather than at its extremes.{{cite:altman1998_nnt}} (p. 1310)

## Definition

Let $A \in \{0, 1\}$ denote a binary treatment indicator ($A = 1$ for active treatment, $A = 0$ for control or standard care), and let $Y^{a=1}, Y^{a=0} \in \{0, 1\}$ be each individual's binary [potential outcomes](potential-outcomes.qmd) over a fixed follow-up interval $[0, T]$, coded $1$ if the adverse event occurs by time $T$ and $0$ otherwise.{{cite:hernan_robins2020}} (Ch. 1, §§1.2–1.3, pp. 6–8) Write the counterfactual marginal risks as

$$p_0 = \mathbb{P}(Y^{a=0} = 1) = \E[Y^{a=0}], \qquad p_1 = \mathbb{P}(Y^{a=1} = 1) = \E[Y^{a=1}].$$

The causal risk difference is $p_1 - p_0 = \E[Y^{a=1} - Y^{a=0}]$, a special case of the [average treatment effect](average-treatment-effect.qmd) for a binary endpoint.{{cite:hernan_robins2020}} (Ch. 1, §1.2, p. 6) Reversing the subtraction so that risk reductions take positive sign defines the causal **absolute risk reduction** (termed *avoidable risk* in classical epidemiology{{cite:dodge2008}} (pp. 26–27)),

$$\mathrm{ARR} = p_0 - p_1 = \mathbb{P}(Y^{a=0} = 1) - \mathbb{P}(Y^{a=1} = 1).$$

When treatment lowers average risk ($\mathrm{ARR} > 0$, equivalently $p_1 < p_0$), the **number needed to treat** is defined as the reciprocal of the causal absolute risk reduction:{{cite:hernan_robins2020}} (Ch. 1, §1.3, Fine Point 1.2, p. 8)

$$\mathrm{NNT} = \frac{1}{\mathrm{ARR}} = \frac{1}{p_0 - p_1} = \frac{-1}{\mathbb{P}(Y^{a=1} = 1) - \mathbb{P}(Y^{a=0} = 1)}.$$

If the outcome is instead coded as a favourable indicator $B^a = 1 - Y^a \in \{0, 1\}$ (such as clinical cure or survival past $T$) with success probabilities $\pi_a = \mathbb{P}(B^a = 1) = 1 - p_a$, then $\pi_1 - \pi_0 = p_0 - p_1$ and the identical quantity is $\mathrm{NNT} = 1/(\pi_1 - \pi_0)$ whenever $\pi_1 > \pi_0$.{{cite:vancak_goldberg_levine2022}} (§1.1, p. 3300)

### Directional and extended conventions

When $p_1 \ge p_0$ ($\mathrm{ARR} \le 0$), two distinct conventions appear in the statistical literature:

1. **Signed and directional clinical convention (NNTB and NNTH).** Applying the algebraic reciprocal $1/\mathrm{ARR}$ across all $\mathrm{ARR} \neq 0$ produces a negative number whenever $p_1 > p_0$, signalling that active treatment increases the adverse event risk. Rather than reporting negative patient counts, clinical epidemiology reports positive magnitudes accompanied by directional labels introduced by Altman: **number needed to treat to benefit** ($\mathrm{NNTB} = 1/(p_0 - p_1)$ for $p_0 > p_1$) and **number needed to treat to harm** ($\mathrm{NNTH} = 1/(p_1 - p_0)$ for $p_1 > p_0$, also abbreviated $\mathrm{NNH}$ for *number needed to harm*), with $\mathrm{NNT} = \infty$ at exact equivalence $p_0 = p_1$.{{cite:altman1998_nnt}} (pp. 1309–1310){{cite:hernan_robins2020}} (Ch. 1, §1.3, Fine Point 1.2, p. 8) The same $\mathrm{NNTH}$ definition is used directly for dedicated safety endpoints such as drug-induced toxicity, where $p_1 > p_0$ measures excess adverse reactions attributable to therapy.
2. **One-sided efficacy convention.** Theoretical treatments of covariate-adjusted efficacy often define the mapping $g\colon [-1, 1] \to [1, \infty]$ piecewise by setting $g(u) = 1/u$ for $u > 0$ and $g(u) = \infty$ for $u \le 0$, grouping zero and harmful effects together as requiring infinitely many treated patients to achieve a net benefit.{{cite:vancak_goldberg_levine2022}} (§1.1, eq. 1, p. 3300) Both conventions agree on $(0, 1]$, where beneficial effects live, but they differ on $[-1, 0)$: preserving directional $\mathrm{NNTH}$ values is essential when inverting two-sided confidence intervals that cross zero so that potential harm is not disguised as mere absence of benefit.{{cite:altman1998_nnt}} (pp. 1310–1311)

### Identification and plug-in estimation

Because $Y^{a=1}$ and $Y^{a=0}$ are never jointly observed in the same individual, $p_0$ and $p_1$ are causal parameters that must be identified from observed data $(A, Y)$.{{cite:hernan_robins2020}} (Ch. 1, §1.5, pp. 10–11) Under consistency ($Y = Y^A$), exchangeability ($Y^a \perp\!\!\!\perp A$ for $a \in \{0, 1\}$, guaranteed in expectation by an ideal [randomised controlled trial](randomised-controlled-trial.qmd) without differential loss to follow-up), and positivity ($0 < \mathbb{P}(A = 1) < 1$), each counterfactual risk equals the corresponding observed conditional risk, $p_a = \mathbb{P}(Y = 1 \mid A = a)$.{{cite:hernan_robins2020}} (Ch. 2, §2.1, p. 15)

In a two-arm trial with independent sample counts $R_0 \sim \mathrm{Binomial}(n_0, p_0)$ and $R_1 \sim \mathrm{Binomial}(n_1, p_1)$, the maximum likelihood risk estimators are $\hat{p}_0 = R_0/n_0$ and $\hat{p}_1 = R_1/n_1$, giving $\widehat{\mathrm{ARR}} = \hat{p}_0 - \hat{p}_1$. By [invariance of maximum likelihood](invariance-of-maximum-likelihood.qmd), the unadjusted plug-in estimator is $\widehat{\mathrm{NNT}} = 1/(\hat{p}_0 - \hat{p}_1)$ on $\{\hat{p}_0 \neq \hat{p}_1\}$ (or $g(\hat{p}_0 - \hat{p}_1)$ under the piecewise mapping).{{cite:cook_sackett1995}} (p. 452){{cite:vancak_goldberg_levine2022}} (§2.5, Theorem 1, p. 3304)

## Interpretation — Population averages versus individual responders

The phrase *number needed to treat for one patient to benefit* invites a deterministic reading: if $\mathrm{NNT} = 10$, then among every $10$ treated patients exactly $1$ patient's outcome is changed from an event to a non-event while the remaining $9$ experience no treatment effect whatever. Counterfactual analysis shows why marginal trial data cannot license that conclusion.{{cite:hernan_robins2020}} (Ch. 1, §§1.2, 1.4, pp. 6, 9–10)

First, under deterministic binary potential outcomes $(Y^{a=0}, Y^{a=1}) \in \{0, 1\}^2$, every member of the population belongs to one of four joint response types with population proportions summing to $1$:

- **Immune** ($Y^{a=0} = 0,\, Y^{a=1} = 0$, proportion $\theta_{00}$): event-free under both regimens;
- **Helped** ($Y^{a=0} = 1,\, Y^{a=1} = 0$, proportion $\theta_{10}$): experiences the adverse event under control, spared under treatment;
- **Harmed** ($Y^{a=0} = 0,\, Y^{a=1} = 1$, proportion $\theta_{01}$): event-free under control, experiences the adverse event under treatment;
- **Doomed** ($Y^{a=0} = 1,\, Y^{a=1} = 1$, proportion $\theta_{11}$): experiences the adverse event under both regimens.

Because $p_0 = \theta_{10} + \theta_{11}$ and $p_1 = \theta_{01} + \theta_{11}$, subtracting eliminates $\theta_{11}$ and leaves

$$\mathrm{ARR} = p_0 - p_1 = \theta_{10} - \theta_{01}.$$

The absolute risk reduction therefore identifies only the *net* excess of helped over harmed proportions, not $\theta_{10}$ alone.{{cite:hernan_robins2020}} (Ch. 1, §1.2, p. 6) An observed contrast of $p_0 = 0.30$ versus $p_1 = 0.20$ ($\mathrm{ARR} = 0.10$, $\mathrm{NNT} = 10$) is produced equally by $(\theta_{10}, \theta_{01}) = (0.10, 0)$ — one in ten helped and nobody harmed — and by $(\theta_{10}, \theta_{01}) = (0.25, 0.15)$, where one in four is saved by treatment while three in twenty suffer a treatment-induced event. Only under an untestable monotonicity assumption ruling out individual harm ($\theta_{01} = 0$) does $\mathrm{ARR}$ equal $\theta_{10}$.

Second, if counterfactuals are stochastic at the individual level{{cite:hernan_robins2020}} (Ch. 1, §1.4, Technical Point 1.2, pp. 9–10) — or if the binary endpoint dichotomises a continuous physiological quantity such as blood pressure, viral load or survival time — every single patient can benefit biologically to the exact same degree. If a therapy lowers every patient's personal five-year stroke probability from $0.20$ to $0.12$, nobody is a biological non-responder, yet $\mathrm{ARR} = 0.08$ and $\mathrm{NNT} = 12.5$. Accordingly, $\mathrm{NNT}$ measures expected event counts per treated group over a stated population, comparator and time window;{{cite:hernan_robins2020}} (Ch. 1, §1.3, Fine Point 1.2, p. 8) it does not partition patients into responders and non-responders.

## Properties — Singularity, convexity and confidence intervals

### Undefined finite-sample moments and convexity bias

Although $\widehat{\mathrm{ARR}} = \hat{p}_0 - \hat{p}_1$ is an [unbiased estimator](unbiased-estimator.qmd) of $\mathrm{ARR}$ with variance $p_0(1 - p_0)/n_0 + p_1(1 - p_1)/n_1$ under independent [binomial](binomial-distribution.qmd) sampling, its reciprocal $\widehat{\mathrm{NNT}} = 1/\widehat{\mathrm{ARR}}$ has neither a finite exact expectation nor a finite exact variance in finite samples. Whenever $0 < p_0, p_1 < 1$ and the grids $\{0, 1/n_0, \dots, 1\}$ and $\{0, 1/n_1, \dots, 1\}$ share at least one interior point (in particular whenever $n_0 = n_1 = n \ge 1$), the event $\{\hat{p}_0 = \hat{p}_1\}$ has strictly positive probability $\sum_{k=0}^n \binom{n}{k}^2 p_0^k(1-p_0)^{n-k}p_1^k(1-p_1)^{n-k} > 0$. Because $|\widehat{\mathrm{NNT}}| = \infty$ on that event, $\E[|\widehat{\mathrm{NNT}}|] = \infty$.

Even conditional on $\{\hat{p}_0 > \hat{p}_1\}$ (or in large samples where $\mathbb{P}(\hat{p}_0 \le \hat{p}_1)$ becomes exponentially small for $\Delta = p_0 - p_1 > 0$), $g(u) = 1/u$ is strictly convex on $(0, \infty)$ with second derivative $g''(u) = 2/u^3 > 0$. By [Jensen's inequality](jensen-s-inequality.qmd), $\E[1/U] > 1/\E[U]$ for every non-degenerate positive random variable $U$. Expanding $1/\widehat{\Delta}$ around $\Delta > 0$ to second order gives

$$\frac{1}{\widehat{\Delta}} \approx \frac{1}{\Delta} - \frac{\widehat{\Delta} - \Delta}{\Delta^2} + \frac{(\widehat{\Delta} - \Delta)^2}{\Delta^3},$$

indicating a positive leading finite-sample bias of approximately $\operatorname{Var}(\widehat{\Delta})/\Delta^3 = \mathrm{NNT}^3 \operatorname{Var}(\widehat{\Delta})$. The larger the true $\mathrm{NNT}$ (that is, the closer $\Delta$ lies to zero), the more severely upward-biased and right-skewed the plug-in point estimator becomes.{{cite:vancak_goldberg_levine2022}} (§1.1, p. 3300; §4, p. 3311)

### Consistency and asymptotic distribution

Assume the true risk reduction is strictly positive ($\Delta = p_0 - p_1 > 0$) and the arm allocation fractions satisfy $n_a / n \to \lambda_a \in (0, 1)$ as $n = n_0 + n_1 \to \infty$. Because $\widehat{\Delta} \xrightarrow{\text{a.s.}} \Delta > 0$ and $u \mapsto 1/u$ is continuous and differentiable on $(0, \infty)$ with derivative $-1/u^2$, strong consistency and asymptotic normality follow from the continuous mapping theorem and the [delta method](delta-method.qmd):{{cite:vancak_goldberg_levine2022}} (§2.5, Theorem 1 & Appendix, pp. 3304, 3313)

$$\widehat{\mathrm{NNT}} \xrightarrow{\text{a.s.}} \mathrm{NNT}, \qquad \sqrt{n}\!\left(\widehat{\mathrm{NNT}} - \mathrm{NNT}\right) \xrightarrow{d} \mathcal{N}\!\left(0,\, \frac{\sigma_\Delta^2}{\Delta^4}\right),$$

where $\sigma_\Delta^2 = p_0(1 - p_0)/\lambda_0 + p_1(1 - p_1)/\lambda_1$. The plug-in delta-method standard error is therefore{{cite:vancak_goldberg_levine2022}} (Appendix, Lemma 1, p. 3313)

$$\widehat{\mathrm{SE}}(\widehat{\mathrm{NNT}}) = \frac{\widehat{\mathrm{SE}}(\widehat{\Delta})}{\widehat{\Delta}^2} = \widehat{\mathrm{NNT}}^2 \sqrt{\frac{\hat{p}_0(1 - \hat{p}_0)}{n_0} + \frac{\hat{p}_1(1 - \hat{p}_1)}{n_1}}.$$

Notice the $\Delta^{-4}$ variance inflation factor: halving a small absolute risk reduction multiplies the asymptotic standard error of $\widehat{\mathrm{NNT}}$ roughly fourfold. At the null value $\Delta = 0$, differentiability fails altogether and $|\widehat{\mathrm{NNT}}| \xrightarrow{p} \infty$, so normal approximation on the $\mathrm{NNT}$ scale breaks down whenever $\Delta$ is small relative to $\widehat{\mathrm{SE}}(\widehat{\Delta})$.{{cite:vancak_goldberg_levine2022}} (§2.5, p. 3304; §4, p. 3311)

### Conditional versus marginal (harmonic) aggregation

When baseline covariates $X$ modify baseline risk or treatment efficacy, distinguish the [conditional effect](marginal-and-conditional-effects.qmd) $\Delta(x) = \mathbb{P}(Y^{a=0} = 1 \mid X = x) - \mathbb{P}(Y^{a=1} = 1 \mid X = x)$ from the marginal population effect $\Delta = \E[\Delta(X)]$. Assuming $\Delta(x) > 0$ across covariate strata, the stratum-specific conditional number needed to treat is $\mathrm{NNT}(x) = 1/\Delta(x)$, whereas the population-level **harmonic number needed to treat** is:{{cite:vancak_goldberg_levine2022}} (§2.3, eqs. 3–4, pp. 3302–3303)

$$\mathrm{NNT}_{\mathrm{H}} = \frac{1}{\E[\Delta(X)]} = \frac{1}{\E\!\left[1/\mathrm{NNT}(X)\right]}.$$

Because $g(u) = 1/u$ is strictly convex on $(0, 1]$, [Jensen's inequality](jensen-s-inequality.qmd) guarantees

$$\mathrm{NNT}_{\mathrm{H}} = \frac{1}{\E[\Delta(X)]} \le \E\!\left[\frac{1}{\Delta(X)}\right] = \E[\mathrm{NNT}(X)],$$

with strict inequality whenever $\Delta(X)$ is non-constant.{{cite:vancak_goldberg_levine2022}} (§2.3, eq. 5, p. 3303) Taking the arithmetic average of subgroup $\mathrm{NNT}$ values instead of averaging subgroup risk differences before inverting systematically overstates how many patients must be treated — and diverges to $\infty$ if even a small subgroup has $\Delta(x) = 0$ while the overall population enjoys $\E[\Delta(X)] > 0$.{{cite:vancak_goldberg_levine2022}} (§2.3, p. 3303)

### Confidence intervals and inversion through infinity

Because the sampling distribution of $\widehat{\mathrm{NNT}}$ is strongly skewed (and bimodal whenever $\widehat{\Delta}$ can take either sign), symmetric delta-method intervals $\widehat{\mathrm{NNT}} \pm z_{1-\alpha/2}\,\widehat{\mathrm{SE}}(\widehat{\mathrm{NNT}})$ suffer poor finite-sample shape near small effects.{{cite:vancak_goldberg_levine2022}} (§1.1, p. 3300; §4, p. 3311) The standard transformation approach first constructs a $100(1 - \alpha)\%$ [confidence interval](confidence-interval.qmd) $[L_\Delta, U_\Delta]$ for the additive risk reduction $\Delta = p_0 - p_1$ — using the two-sample [Wald interval](wald-interval.qmd) $\widehat{\Delta} \pm z_{1-\alpha/2}\,\widehat{\mathrm{SE}}(\widehat{\Delta})$ in large samples with interior risks, or better-calibrated Wilson-score (Newcombe) or nonparametric [bootstrap](bootstrap.qmd) limits when sample sizes or event counts are small — and then maps $[L_\Delta, U_\Delta]$ under $u \mapsto 1/u$.{{cite:altman1998_nnt}} (pp. 1309–1310){{cite:vancak_goldberg_levine2022}} (§2.6, eqs. 11, 14, p. 3305) Three cases arise:

1. **Strictly beneficial interval ($0 < L_\Delta < U_\Delta$).** Because $u \mapsto 1/u$ is strictly decreasing on $(0, \infty)$, the endpoints invert and reverse order to form the finite interval $[\mathrm{NNTB}\ 1/U_\Delta,\ \mathrm{NNTB}\ 1/L_\Delta]$. In Altman's benchmark illustration, $\widehat{\Delta} = 0.10$ with $95\%$ interval $[0.05, 0.15]$ maps to $\mathrm{NNTB}\ 10$ with $95\%$ interval $[1/0.15, 1/0.05] = [6.7, 20]$.{{cite:altman1998_nnt}} (p. 1309)
2. **Strictly harmful interval ($L_\Delta < U_\Delta < 0$).** Inversion on $(-\infty, 0)$ is likewise strictly decreasing ($1/U_\Delta < 1/L_\Delta < 0$), giving the finite harm interval $[\mathrm{NNTH}\ 1/|L_\Delta|,\ \mathrm{NNTH}\ 1/|U_\Delta|]$.
3. **Interval crossing zero ($L_\Delta < 0 < U_\Delta$).** When the treatment difference is not statistically significant at level $\alpha$, $[L_\Delta, U_\Delta]$ contains $0$. Naive endpoint inversion of $[-0.05, 0.25]$ around $\widehat{\Delta} = 0.10$ yields $-20$ and $4$, which perplexed early clinical authors because $[-20, 4]$ appears both to include impossible values in $(-1, 1)$ and to exclude the point estimate $10$.{{cite:altman1998_nnt}} (p. 1309) Tracking the two halves $[-0.05, 0) \cup \{0\} \cup (0, 0.25]$ under $u \mapsto 1/u$ resolves both paradoxes: $(0, 0.25]$ maps to $[4, \infty)$ (which contains $10$), $[-0.05, 0)$ maps to $(-\infty, -20]$, and $0$ maps to $\infty$, joining the two rays at infinity on the compactified reciprocal line.{{cite:altman1998_nnt}} (Figs. 1–2, pp. 1309–1311) Every $\mathrm{NNTB} \ge 4$, the null value $\infty$, and every $\mathrm{NNTH} \ge 20$ lie inside the confidence set; only strong benefit ($\mathrm{NNTB} < 4$) and strong harm ($\mathrm{NNTH} < 20$) are excluded. Altman's standard notation writes this connected set continuously through infinity:{{cite:altman1998_nnt}} (p. 1310)

$$\text{NNTB } 10 \quad (\text{NNTH } 20 \text{ to } \infty \text{ to NNTB } 4).$$

Refusing to report a confidence interval when $p \ge 0.05$, or truncating the negative ray to report $[4, \infty)$, suppresses the range of plausible treatment harms supported by the trial.{{cite:altman1998_nnt}} (pp. 1310–1311)

## Statistical use

### Extrapolating across patient baseline risks and regression models

Empirical meta-analyses frequently find relative treatment effects (the relative risk $\mathrm{RR} = p_1/p_0$ or the [odds ratio](odds-ratio.qmd) $\mathrm{OR} = \frac{p_1/(1-p_1)}{p_0/(1-p_0)}$) much closer to constant across clinical populations than the additive risk difference.{{cite:cook_sackett1995}} (p. 453){{cite:altman_deeks2002}} (Calculating the number needed to treat) When a constant relative risk reduction $\mathrm{RRR} = 1 - \mathrm{RR}$ transfers to an individual or target cohort whose untreated baseline risk is $p_0^*$, the implied absolute risk reduction is $p_0^* \cdot \mathrm{RRR}$, giving:{{cite:cook_sackett1995}} (pp. 453–454)

$$\mathrm{NNT}(p_0^*) = \frac{1}{p_0^* \cdot \mathrm{RRR}} = \frac{\mathrm{NNT}_{\text{trial}}}{f}, \qquad f = \frac{p_0^*}{p_{0,\text{trial}}}.$$

In Cook and Sackett's hypertension example ($\mathrm{NNT}_{\text{trial}} = 12.5$ at $p_{0,\text{trial}} = 0.20$ with $\mathrm{RRR} = 0.40$), a patient at half that baseline stroke risk ($p_0^* = 0.10$, so $f = 0.5$) has $\mathrm{NNT}(0.10) = 12.5 / 0.5 = 25$.{{cite:cook_sackett1995}} (pp. 453–454)

When evidence comes instead from a [binary logistic regression](binary-logistic-regression.qmd) or pooled odds ratio $\mathrm{OR} < 1$ for an adverse event, an untreated baseline risk $p_0^*$ corresponds to baseline [odds](odds.qmd) $p_0^*/(1 - p_0^*)$ and treated risk $p_1^* = \frac{p_0^* \cdot \mathrm{OR}}{1 - p_0^* + p_0^* \cdot \mathrm{OR}}$. Subtracting $p_1^*$ from $p_0^*$ yields the exact odds-ratio conversion

$$\mathrm{NNT}(p_0^*, \mathrm{OR}) = \frac{1}{p_0^* - p_1^*} = \frac{1 - p_0^*(1 - \mathrm{OR})}{p_0^*(1 - p_0^*)(1 - \mathrm{OR})} \qquad (0 < p_0^* < 1,\; 0 < \mathrm{OR} < 1).$$

With individual-level covariate data $X_1, \dots, X_n$ and fitted parametric risk models $\hat{p}_0(x), \hat{p}_1(x)$, averaging the predicted risk differences $\hat{\Delta}_n = \frac{1}{n}\sum_{i=1}^n [\hat{p}_0(X_i) - \hat{p}_1(X_i)]$ over the target covariate distribution and taking $1/\hat{\Delta}_n$ estimates the marginal harmonic $\mathrm{NNT}_{\mathrm{H}}$ consistently.{{cite:vancak_goldberg_levine2022}} (§2.4, eqs. 6–7, pp. 3303–3304)

### Time-to-event and right-censored survival data

In [survival analysis](survival-analysis.qmd) with variable follow-up and right [censoring](censoring-statistics.qmd), raw arm proportions $R_a/n_a$ are biased whenever censoring distributions or follow-up lengths differ, and treatment benefit evolves continuously with time $t$ since randomisation.{{cite:altman_andersen1999}} (p. 1492) Let $S_1(t) = \mathbb{P}(T^{a=1} > t)$ and $S_0(t) = \mathbb{P}(T^{a=0} > t)$ denote the active and control [survival functions](survival-function.qmd) for time to an adverse event. Because cumulative event risk by time $t$ is $1 - S_a(t)$, the absolute risk reduction at horizon $t$ is $(1 - S_0(t)) - (1 - S_1(t)) = S_1(t) - S_0(t)$, defining the time-specific curve:{{cite:altman_andersen1999}} (p. 1492){{cite:vancak_goldberg_levine2022}} (§3.2, eq. 16, p. 3306)

$$\mathrm{NNT}(t) = \frac{1}{S_1(t) - S_0(t)} \qquad (S_1(t) > S_0(t)).$$

Two standard estimators follow:

- **Nonparametric Kaplan–Meier plug-in.** Substituting the [Kaplan–Meier estimators](kaplan-meier-estimator.qmd) $\hat{S}_1(t)$ and $\hat{S}_0(t)$ gives $\widehat{\mathrm{NNT}}_{\mathrm{KM}}(t) = 1/[\hat{S}_1(t) - \hat{S}_0(t)]$, with $\widehat{\mathrm{SE}}(\hat{S}_1(t) - \hat{S}_0(t)) = \sqrt{\widehat{\mathrm{SE}}(\hat{S}_1(t))^2 + \widehat{\mathrm{SE}}(\hat{S}_0(t))^2}$ computed from Greenwood's variance formula and inverted to obtain confidence limits.{{cite:altman_andersen1999}} (pp. 1492–1493){{cite:vancak_goldberg_levine2022}} (§3.3, eq. 19 & Theorem 4, pp. 3306–3307) When no participant is censored before $t$, $\hat{S}_a(t)$ equals the uncensored survival proportion $1 - R_a/n_a$, so $\widehat{\mathrm{NNT}}_{\mathrm{KM}}(t)$ reduces identically to the binomial plug-in estimator.{{cite:vancak_goldberg_levine2022}} (Appendix, Lemma 2, p. 3314)
- **Semiparametric Cox proportional-hazards plug-in.** Under a [Cox proportional hazards model](cox-proportional-hazards-model.qmd) with constant treatment [hazard](hazard-rate.qmd) ratio $h = \exp(\beta)$ ($h < 1$ indicating benefit), proportional hazards implies $S_1(t) = [S_0(t)]^h$, yielding Altman and Andersen's formula:{{cite:altman_andersen1999}} (p. 1493, eq. 1)

$$\mathrm{NNT}(t) = \frac{1}{[S_0(t)]^h - S_0(t)}.$$

A published hazard ratio $h$ (or [log-rank test](log-rank-test.qmd) summary) therefore cannot yield a number needed to treat unless paired with a baseline survival probability $S_0(t)$ at an explicit clinical horizon $t$.{{cite:altman_andersen1999}} (p. 1493) Moreover, forming a confidence interval by substituting only the confidence limits of $h$ into this expression while holding $\hat{S}_0(t)$ fixed understates uncertainty because it omits the sampling variance of the baseline survival estimator; full asymptotic variance propagation requires either the joint Breslow–Cox delta method or resampling.{{cite:altman_andersen1999}} (pp. 1493–1494){{cite:vancak_goldberg_levine2022}} (Appendix, eq. A2, pp. 3314–3315)

### Meta-analysis and forest plots

To synthesise several randomised trials into a summary number needed to treat, meta-analysis must first pool trial-level summaries on an additive risk-difference scale (such as Mantel–Haenszel or inverse-variance weighting when $\mathrm{ARR}$ is homogeneous across studies) or pool log relative risks or log odds ratios and apply the pooled relative effect to an explicit target control risk $p_0^*$.{{cite:altman1998_nnt}} (p. 1311){{cite:altman_deeks2002}} (Calculating the number needed to treat) Graphical forest plots of $\mathrm{NNT}$ across studies are constructed by plotting point estimates and confidence intervals on the linear $\mathrm{ARR}$ axis — where zero sits smoothly between benefit and harm — and relabelling the tick marks with their $\mathrm{NNTB}$ and $\mathrm{NNTH}$ reciprocals.{{cite:altman1998_nnt}} (Figs. 3–4, pp. 1311–1312)

## Worked example — Point estimation, an interval spanning infinity and baseline-risk scaling

Suppose a two-year randomised controlled trial of a secondary-prevention regimen enrols $n_0 = 200$ patients in the control arm, of whom $R_0 = 50$ experience a major cardiovascular event, and $n_1 = 200$ patients in the active arm, of whom $R_1 = 30$ experience the event.

**1. Point estimates and finite confidence interval.** The sample risks are $\hat{p}_0 = 50/200 = 1/4 = 0.25$ and $\hat{p}_1 = 30/200 = 3/20 = 0.15$. The estimated relative risk reduction is $(0.25 - 0.15)/0.25 = 2/5 = 0.40$, the estimated absolute risk reduction is $\widehat{\mathrm{ARR}} = 1/4 - 3/20 = 1/10 = 0.10$, and the plug-in number needed to treat is

$$\widehat{\mathrm{NNT}} = \frac{1}{1/10} = 10.$$

Treating $10$ patients for two years prevents $1$ expected cardiovascular event. The two-sample binomial standard error of $\widehat{\mathrm{ARR}}$ is

$$\widehat{\mathrm{SE}}(\widehat{\mathrm{ARR}}) = \sqrt{\frac{(1/4)(3/4)}{200} + \frac{(3/20)(17/20)}{200}} = \sqrt{\frac{3}{3200} + \frac{51}{80000}} = \sqrt{\frac{126}{80000}} = \frac{3\sqrt{7}}{200} \approx 0.039686.$$

Using the standard normal quantile $z_{0.975} = 1.96$, the $95\%$ Wald confidence interval for $\mathrm{ARR}$ is $0.10 \pm 1.96 \times \frac{3\sqrt{7}}{200} \approx 0.10 \pm 0.077785 = [0.022215,\, 0.177785]$. Because both endpoints are strictly positive, inverting and reversing order yields the $95\%$ confidence interval for $\mathrm{NNT}$:

$$\left[\frac{1}{0.177785},\, \frac{1}{0.022215}\right] \approx [5.62,\, 45.01].$$

Notice the pronounced asymmetry around $\widehat{\mathrm{NNT}} = 10$: small plausible risk reductions near $0.022$ stretch the upper confidence limit to $45.01$, whereas a naive symmetric delta-method interval using $\widehat{\mathrm{SE}}(\widehat{\mathrm{NNT}}) = 10^2 \times \frac{3\sqrt{7}}{200} = \frac{3\sqrt{7}}{2} \approx 3.969$ would give $10 \pm 7.78 = [2.22,\, 17.78]$, missing the upper tail entirely.

**2. Earlier pilot with identical proportions and an interval crossing zero.** Suppose an earlier pilot trial observed the exact same sample proportions ($R_0 = 10$ of $n_0 = 40$ on control, $R_1 = 6$ of $n_1 = 40$ on active treatment), so $\hat{p}_0 = 0.25$, $\hat{p}_1 = 0.15$, $\widehat{\mathrm{ARR}} = 0.10$ and $\widehat{\mathrm{NNT}} = 10$ are unchanged, but the sample size is five times smaller. The standard error scales up by $\sqrt{5}$ to

$$\widehat{\mathrm{SE}}_{\text{pilot}}(\widehat{\mathrm{ARR}}) = \sqrt{\frac{63}{8000}} = \frac{3\sqrt{35}}{200} \approx 0.088741,$$

giving a $95\%$ Wald interval for $\mathrm{ARR}$ of $0.10 \pm 1.96 \times \frac{3\sqrt{35}}{200} \approx [-0.073933,\, 0.273933]$. Because this interval crosses zero, its reciprocal rays run from $1/0.273933 \approx 3.65$ (`NNTB`) through $\infty$ to $1/(-0.073933) \approx -13.53$ (`NNTH`), reported continuously as

$$\text{NNTB } 10 \quad (95\%\text{ CI: NNTH } 13.53 \text{ to } \infty \text{ to NNTB } 3.65).$$

**3. Stratum heterogeneity and Jensen's inequality.** Suppose the full $400$-patient cohort comprises two equal-sized baseline-risk strata ($X = 0$ and $X = 1$, half the population each) with untreated two-year risks $p_0(0) = 0.10$ and $p_0(1) = 0.40$, and the $40\%$ relative risk reduction holds in both strata ($p_1(0) = 0.06$, $p_1(1) = 0.24$). The conditional risk reductions are $\Delta(0) = 0.04 = 1/25$ and $\Delta(1) = 0.16 = 4/25$, so the stratum-specific conditional numbers needed to treat are $\mathrm{NNT}(0) = 25$ and $\mathrm{NNT}(1) = 25/4 = 6.25$. Averaging risk reductions first gives $\E[\Delta(X)] = \frac{1}{2}(0.04) + \frac{1}{2}(0.16) = 0.10$ and the true population harmonic value $\mathrm{NNT}_{\mathrm{H}} = 1/0.10 = 10$. Taking the arithmetic mean of the two conditional $\mathrm{NNT}$ values instead gives $\frac{1}{2}(25) + \frac{1}{2}(6.25) = 15.625 > 10$, overstating the population number needed to treat by more than half.

### Your turn

A one-year randomised controlled trial of migraine prophylaxis assigns $n_0 = 100$ patients to placebo, where $R_0 = 40$ experience severe relapse within a year, and $n_1 = 100$ patients to active prophylaxis, where $R_1 = 20$ experience severe relapse.

1. Compute $\hat{p}_0$, $\hat{p}_1$, the estimated relative risk reduction $\widehat{\mathrm{RRR}}$, the estimated absolute risk reduction $\widehat{\mathrm{ARR}}$, and the plug-in $\widehat{\mathrm{NNT}}$.
2. Compute the exact radical and decimal value of $\widehat{\mathrm{SE}}(\widehat{\mathrm{ARR}})$, the $95\%$ Wald confidence interval for $\mathrm{ARR}$ using $z_{0.975} = 1.96$, and the inverted $95\%$ confidence interval for $\mathrm{NNT}$.
3. Assuming the relative risk reduction remains constant across baseline risk, find the adjusted one-year $\mathrm{NNT}$ for a lower-risk primary-care cohort whose untreated one-year relapse probability is $p_0^* = 0.10$.

::: {.callout-tip collapse="true" title="Answer"}

1. The sample relapse risks are $\hat{p}_0 = 40/100 = 2/5 = 0.40$ on placebo and $\hat{p}_1 = 20/100 = 1/5 = 0.20$ on active prophylaxis. The estimated relative risk reduction is $(0.40 - 0.20)/0.40 = 1/2 = 0.50$, the estimated absolute risk reduction is $\widehat{\mathrm{ARR}} = 0.40 - 0.20 = 1/5 = 0.20$, and the plug-in number needed to treat is $\widehat{\mathrm{NNT}} = 1/(1/5) = 5$.
2. The binomial variance sum is $\frac{(2/5)(3/5)}{100} + \frac{(1/5)(4/5)}{100} = \frac{6/25 + 4/25}{100} = \frac{10}{2500} = \frac{1}{250}$, so $\widehat{\mathrm{SE}}(\widehat{\mathrm{ARR}}) = \frac{1}{\sqrt{250}} = \frac{\sqrt{10}}{50} \approx 0.063246$. With $z_{0.975} = 1.96$, the $95\%$ Wald interval for $\mathrm{ARR}$ is $0.20 \pm 1.96 \times \frac{\sqrt{10}}{50} \approx 0.20 \pm 0.123961 = [0.076039,\, 0.323961]$. Because both endpoints are positive, inverting and reversing order gives the $95\%$ confidence interval $[1/0.323961,\, 1/0.076039] \approx [3.09,\, 13.15]$.
3. At untreated baseline risk $p_0^* = 0.10$ (scaling factor $f = 0.10 / 0.40 = 1/4$), a constant $50\%$ relative risk reduction produces an absolute risk reduction of $0.10 \times 0.50 = 0.05 = 1/20$, so the adjusted one-year number needed to treat is $1/0.05 = 20$ (equivalently $\widehat{\mathrm{NNT}}/f = 5/(1/4) = 20$).

:::

## Common misconceptions

### Summing raw counts across trials ("treat-as-one-trial")

A widespread shortcut in clinical reviews adds up all events and all denominators across trials ($\sum_k R_{0k} / \sum_k n_{0k}$ minus $\sum_k R_{1k} / \sum_k n_{1k}$) and inverts that crude difference. Whenever treatment allocation ratios and baseline event rates vary together across studies, collapsing the trial table induces Simpson's paradox — a form of [confounding](confounding-variable.qmd) by study stratum.{{cite:altman_deeks2002}} (Impact of unbalanced numbers, Table 1)

To see the bias in miniature, suppose two smoking-cessation or event-prevention trials each achieve an identical beneficial absolute risk reduction of $0.06$ ($\mathrm{NNTB} = 50/3 \approx 16.7$), but allocate arms in opposite $2{:}1$ ratios across low-risk and high-risk settings:

- **Trial 1 (low-risk setting):** control events $40/400 = 0.10$, active events $8/200 = 0.04$, so $\widehat{\mathrm{ARR}}_1 = 0.10 - 0.04 = 0.06$ ($\mathrm{NNTB} \approx 16.7$).
- **Trial 2 (high-risk setting):** control events $60/200 = 0.30$, active events $96/400 = 0.24$, so $\widehat{\mathrm{ARR}}_2 = 0.30 - 0.24 = 0.06$ ($\mathrm{NNTB} \approx 16.7$).

Any valid stratified meta-analysis combines the two $0.06$ risk differences to recover $\widehat{\mathrm{ARR}}_{\text{pooled}} = 0.06$ and $\mathrm{NNTB} = 50/3 \approx 16.7$. Yet summing raw counts across the two trials gives $(40 + 60)/(400 + 200) = 100/600 = 1/6 \approx 0.1667$ in controls versus $(8 + 96)/(200 + 400) = 104/600 = 13/75 \approx 0.1733$ in active arms — a negative crude risk reduction of $1/6 - 13/75 = -1/150$, flipping a uniform $\mathrm{NNTB}$ of $16.7$ in every study into an apparent harm of $\mathrm{NNTH} = 150$! Even when direction does not reverse, Altman and Deeks showed in real nicotine-gum trials that two studies each having $\widehat{\mathrm{ARR}} = 0.06$ ($\mathrm{NNTB} \approx 16.7$) collapsed to a crude risk difference of $0.033$ ($\mathrm{NNTB} \approx 30.7$) under the treat-as-one-trial method.{{cite:altman_deeks2002}} (Impact of unbalanced numbers, Table 1)

### Comparing or rescaling NNTs across unequal follow-up durations

Because cumulative incidence rises with follow-up length, a five-year trial naturally exhibits a larger absolute risk reduction — and therefore a smaller $\mathrm{NNT}$ — than a one-year trial of the exact same therapy.{{cite:altman_andersen1999}} (Discussion, p. 1494) Comparing raw $\mathrm{NNT}$ numbers across trials of different lengths penalises shorter trials arbitrarily. Conversely, dividing a two-year $\mathrm{NNT}$ in half to project a four-year $\mathrm{NNT}$ (or multiplying by average follow-up years to quote an "annualised $\mathrm{NNT}$") requires both a constant baseline event hazard and a constant relative risk reduction over time, and even under constant hazards the linear approximation $1 - e^{-\lambda t} \approx \lambda t$ breaks down as soon as cumulative risk ceases to be small.{{cite:altman_andersen1999}} (Discussion, p. 1494)

### Inverting person-year incidence rate differences

Some clinical summaries replace cumulative patient proportions with incidence rates (events divided by total person-years of follow-up) and label the reciprocal rate difference a "number needed to treat." That ratio has units of *person-years per event*, not *persons*: treating one person for ten years is not clinically or statistically interchangeable with treating ten people for one year, especially when hazards change over time or when individual patients can suffer recurrent events. Time-specific cumulative survival or cumulative incidence contrasts must be used when the target statement concerns numbers of patients.{{cite:altman_andersen1999}} (pp. 1492–1494)

## Assumptions and limits

1. **Causal identification.** Interpreting $1/(\hat{p}_0 - \hat{p}_1)$ as the reciprocal of a causal risk reduction rests on consistency, exchangeability and positivity.{{cite:hernan_robins2020}} (Ch. 2, §2.1, p. 15) In observational cohorts where treatment assignment depends on baseline prognosis $X$, unadjusted arm differences confound treatment with baseline risk; valid estimation requires standardisation, outcome regression or inverse-probability weighting via the [propensity score](propensity-score.qmd) before inverting the adjusted marginal risk contrast.{{cite:hernan_robins2020}} (Ch. 15, pp. 201–204){{cite:vancak_goldberg_levine2022}} (§§2.2–2.4, pp. 3302–3304)
2. **Information loss under dichotomisation.** When the primary clinical measurement is continuous (such as blood pressure, pain score or forced expiratory volume), defining a binary responder indicator $I(Y_1 - Y_0 > \tau)$ at a minimal clinically important difference threshold $\tau$ discards within-category variation, reduces statistical power relative to analysing the continuous scale, and makes the resulting $\mathrm{NNT}$ sensitive to where $\tau$ slices the distribution.{{cite:vancak_goldberg_levine2022}} (§1.1, p. 3300; §2.4, eqs. 8–9, p. 3304)
3. **Instability near small effects and rare outcomes.** Because $\widehat{\mathrm{SE}}(\widehat{\mathrm{NNT}})$ grows with $\mathrm{NNT}^2$, preventive interventions against rare events (where true $\mathrm{NNT}$ values are in the hundreds) exhibit heavy finite-sample bias and wide, right-skewed uncertainty intervals unless sample sizes are very large.{{cite:vancak_goldberg_levine2022}} (§4, p. 3311; §5, p. 3312) In small trials or at extreme probabilities near $0$ or $1$, [Wald intervals](wald-interval.qmd) on $\mathrm{ARR}$ undercover and can overshoot $[-1, 1]$; inverting Wilson-score risk-difference intervals or using nonparametric [bootstrap](bootstrap.qmd) percentiles improves finite-sample coverage.{{cite:vancak_goldberg_levine2022}} (§4, p. 3311; §5, p. 3312)
4. **Incomplete summary of clinical utility.** A single $\mathrm{NNTB}$ value captures one efficacy endpoint over one horizon; clinical decision-making requires pairing $\mathrm{NNTB}$ on primary benefit with $\mathrm{NNTH}$ on treatment harms, weighted by the relative severity of the prevented disease event versus the treatment side effect.{{cite:cook_sackett1995}} (pp. 452–453){{cite:vancak_goldberg_levine2022}} (§5, p. 3312)

## Connections

- [Average treatment effect](average-treatment-effect.qmd) — for binary outcomes, the negative of the absolute risk reduction whose reciprocal defines the number needed to treat.
- [Potential outcomes](potential-outcomes.qmd) — formalises why marginal event risks identify net population benefit $\theta_{10} - \theta_{01}$ without identifying individual responders.
- [Randomised controlled trial](randomised-controlled-trial.qmd) — the primary study design in which exchangeability identifies counterfactual arm risks directly from sample proportions.
- [Propensity score](propensity-score.qmd) — enables covariate-balanced estimation of marginal risk differences and harmonic numbers needed to treat in observational data.
- [Odds ratio](odds-ratio.qmd) and [binary logistic regression](binary-logistic-regression.qmd) — provide covariate-adjusted relative effects that map to patient-specific numbers needed to treat once an untreated baseline risk $p_0^*$ is specified.
- [Kaplan–Meier estimator](kaplan-meier-estimator.qmd) and [Cox proportional hazards model](cox-proportional-hazards-model.qmd) — extend the number needed to treat to right-censored survival data at a chosen follow-up time $t$.
- [Jensen's inequality](jensen-s-inequality.qmd) and [harmonic mean](harmonic-mean.qmd) — explain both the upward finite-sample bias of $1/\widehat{\mathrm{ARR}}$ and why marginal $\mathrm{NNT}$ is the harmonic rather than arithmetic mean of subgroup $\mathrm{NNT}$ values.
- [Delta method](delta-method.qmd) and [confidence interval](confidence-interval.qmd) — govern large-sample variance propagation and interval construction via inversion of risk-difference limits.

## Check yourself

1. A randomised trial estimates an absolute risk reduction of $\widehat{\mathrm{ARR}} = 0.04$ with a $95\%$ confidence interval of $[-0.02,\, 0.10]$. A colleague writes $\widehat{\mathrm{NNT}} = 25$ with $95\%$ confidence interval $[-50,\, 10]$ and objects that the interval is nonsensical because it excludes the point estimate $25$ while including $0$. Explain why both objections misread the reciprocal scale and write the interval properly.

::: {.callout-tip collapse="true" title="Answer"}

Both objections treat $[-50,\, 10]$ as an ordinary segment through zero rather than the image of $[-0.02,\, 0.10]$ under $u \mapsto 1/u$. Because $|\mathrm{ARR}| \le 1$, no number needed to treat can ever take a value in $(-1, 1)$, so $0$ is impossible on the reciprocal scale; zero risk difference maps instead to $\infty$. Splitting $[-0.02,\, 0.10]$ at $0$ maps $(0,\, 0.10]$ to $[10,\, \infty)$ (which contains the point estimate $\mathrm{NNTB}\ 25 = 1/0.04$) and maps $[-0.02,\, 0)$ to $(-\infty,\, -50]$ (harm values $\mathrm{NNTH} \ge 50$), joined continuously through $\infty$. Written properly, the result is $\text{NNTB } 25$ with $95\%$ confidence interval $\text{NNTH } 50 \text{ to } \infty \text{ to NNTB } 10$.

:::

2. In a survival trial analysed with a [Cox proportional hazards model](cox-proportional-hazards-model.qmd), the estimated treatment hazard ratio is $h = 0.50$. At $t = 3$ years, the estimated control-arm survival probability is $\hat{S}_0(3) = 0.64$. Compute the estimated three-year number needed to treat, and explain why $h = 0.50$ alone cannot determine this quantity without $\hat{S}_0(3)$.

::: {.callout-tip collapse="true" title="Answer"}

Under proportional hazards, active-arm three-year survival is $\hat{S}_1(3) = [\hat{S}_0(3)]^h = 0.64^{0.50} = \sqrt{0.64} = 0.80$. The three-year absolute survival gain (equivalently, absolute reduction in three-year event risk) is $\hat{S}_1(3) - \hat{S}_0(3) = 0.80 - 0.64 = 0.16 = 4/25$, so $\widehat{\mathrm{NNT}}(3) = 1/0.16 = 25/4 = 6.25$ (often rounded up to $7$ patients). The hazard ratio $h = 0.50$ alone fixes only the power relationship $S_1(t) = S_0(t)^{0.50}$, leaving the absolute gap $S_0(t)^{0.50} - S_0(t)$ dependent on baseline prognosis: for example, if three-year control survival were $\hat{S}_0(3) = 0.81$ instead, active survival would be $0.81^{0.50} = 0.90$ and $\widehat{\mathrm{NNT}}(3) = 1/(0.90 - 0.81) = 100/9 \approx 11.11$, nearly twice as large.

:::

3. A five-year vaccine trial lowers cumulative infection probability from $p_0 = 0.12$ under placebo to $p_1 = 0.04$ under vaccination, giving $\mathrm{NNT} = 1/0.08 = 12.5$. Does it follow that out of every $25$ vaccinated individuals, exactly $2$ acquire biological protection from the vaccine while the other $23$ experience zero change in their personal infection risk?

::: {.callout-tip collapse="true" title="Answer"}

No. The marginal probabilities $p_0 = 0.12$ and $p_1 = 0.04$ determine only the difference in expected infection counts ($3$ expected infections per $25$ unvaccinated people versus $1$ per $25$ vaccinated people, a reduction of $2$ expected infections per $25$). That identical population contrast arises if every vaccinated person's individual five-year infection probability drops homogeneously from $0.12$ to $0.04$ — in which case all $25$ individuals benefit biologically — or under heterogeneous mixtures of immune, helped, harmed and doomed response types, because both potential outcomes are never observed in the same person.

:::

## History

The number needed to treat was introduced into clinical research by Andreas Laupacis, David L. Sackett and Robin S. Roberts in *The New England Journal of Medicine* in 1988 as a bedside summary translating randomised trial risk differences into the number of patients who must receive therapy to prevent one adverse target event.{{cite:hernan_robins2020}} (Ch. 1, §1.3, Fine Point 1.2, p. 8){{cite:cook_sackett1995}} (p. 453; p. 454, ref. 2) Epidemiologists had earlier studied its additive denominator under the names *attributable risk* and *avoidable risk*, noting the reciprocal link between avoidable risk and the patient count required per avoided case,{{cite:dodge2008}} (pp. 26–27) while Richard J. Cook and Sackett popularised baseline-risk scaling for individual clinical decision-making in *BMJ* in 1995.{{cite:cook_sackett1995}} (pp. 452–454)

As evidence-based medicine journals and systematic reviews adopted the measure widely during the 1990s, its non-standard sampling behaviour drew sharp methodological scrutiny.{{cite:altman1998_nnt}} (p. 1312){{cite:vancak_goldberg_levine2022}} (§1.1, pp. 3300–3301) In 1998 Douglas G. Altman resolved the widespread omission and misreporting of non-significant confidence intervals by introducing the $\mathrm{NNTB}$ and $\mathrm{NNTH}$ notation and showing that intervals spanning zero form a single continuous region passing through infinity when viewed from the underlying risk-difference scale.{{cite:altman1998_nnt}} (pp. 1309–1312) Altman and Per Kragh Andersen extended the measure to Kaplan–Meier survival curves and Cox proportional-hazards regression in 1999,{{cite:altman_andersen1999}} (pp. 1492–1495) and Altman and Jonathan J. Deeks demonstrated in 2002 how collapsing raw counts across trials corrupts pooled numbers needed to treat through Simpson's paradox.{{cite:altman_deeks2002}} (Impact of unbalanced numbers, Table 1) Subsequent statistical work developed covariate-adjusted conditional and harmonic estimators, martingale and Breslow variance formulas for right-censored models, and bootstrap inference to tame finite-sample convexity bias.{{cite:vancak_goldberg_levine2022}} (§§2–3, pp. 3301–3308)
