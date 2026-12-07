## Lead context

In [binary logistic regression](binary-logistic-regression.qmd) with continuous predictors, almost every observation has a unique covariate pattern, so the standard [Pearson chi-squared statistic](pearson-statistic.qmd) and [residual deviance](residual-deviance.qmd) lose their asymptotic chi-squared null distributions under sparse cell counts.{{cite:hosmer_lemeshow1980}} (pp. 1043–1045){{cite:hosmer_lemeshow_sturdivant2013}} (Ch. 5, §5.2.2, pp. 157–158) The Hosmer–Lemeshow test restores a grouped contingency-table comparison by sorting subjects by their fitted event probabilities, partitioning them into risk groups (most commonly ten deciles of risk), and comparing observed and model-expected event and non-event counts within each group.

For a model fitted on the development sample with ten risk groups, David Hosmer and Stanley Lemeshow showed via simulation and asymptotic theory that the grouped Pearson statistic is well approximated under a correctly specified model by a [chi-squared distribution](chi-squared-distribution.qmd) with eight degrees of freedom — more generally, the number of groups minus two.{{cite:hosmer_lemeshow1980}} (pp. 1047–1055){{cite:lemeshow_hosmer1982}} (pp. 95–98) The test assesses overall calibration across predicted risk strata rather than discrimination between cases and non-cases.

Despite its wide use in clinical and epidemiological modelling, the Hosmer–Lemeshow test has well-documented limitations. Its p-value can vary substantially with the arbitrary choice of group count or cut-points, it has low power against omitted interactions or subgroup miscalibration that cancels within a risk bin, and it rejects tiny, clinically trivial miscalibration in very large samples.{{cite:hosmer1997_gof}} (pp. 965–978) For modern logistic regression diagnostics, Hosmer and co-authors recommend pairing or replacing it with ungrouped methods such as the le Cessie–van Houwelingen smoothed-residual test alongside graphical calibration plots.{{cite:le_cessie_van_houwelingen1991}} (pp. 1267–1275){{cite:hosmer1997_gof}} (pp. 975–978)

## Motivating example — Why sparse binary data break ungrouped goodness-of-fit tests

Suppose a clinical risk model predicts binary post-operative complications ($Y_i \in \{0, 1\}$) from continuous age and biomarker measurements for $n = 200$ patients, yielding $200$ distinct covariate patterns ($m_i = 1$ observation per pattern).

- **Ungrouped Pearson statistic fails:** With $m_i = 1$, each observation contributes $(y_i - \hat{\pi}_i)^2 / (\hat{\pi}_i(1 - \hat{\pi}_i))$. Even when the logistic model is *exact*, this ungrouped sum does not follow $\chi^2_{n - p - 1}$ because the asymptotic chi-squared approximation requires expected counts per covariate pattern to grow large, not remain bounded below $1$.{{cite:hosmer_lemeshow1980}} (pp. 1043–1045)
- **Grouped risk strata restore aggregate counts:** Partitioning the $200$ patients into $g = 5$ equal-sized quintiles of fitted probability ($n_k = 40$ per group) pools individual binary outcomes into five group-level event counts $O_{1k}$ and expected counts $E_{1k} = \sum_{i \in G_k} \hat{\pi}_i$. Comparing $O_{1k}$ against $E_{1k}$ (and non-events $O_{0k}$ against $E_{0k}$) checks whether the model's predicted probabilities match observed event frequencies across the risk spectrum.{{cite:lemeshow_hosmer1982}} (pp. 93–96)

## Intuition

A well-calibrated binary logistic model satisfies $\E[Y_i \mid X_i] = \pi(X_i)$ for every covariate vector $X_i$. Grouping observations into $g$ bins $G_1, \dots, G_g$ ordered by fitted probability $\hat{\pi}_i$ tests the weaker aggregate implication that within every risk stratum $G_k$, the observed event count $O_{1k} = \sum_{i \in G_k} Y_i$ should remain close to the sum of predicted probabilities $E_{1k} = \sum_{i \in G_k} \hat{\pi}_i$.

Because the fitted logistic regression includes an intercept, the maximum-likelihood score equation forces $\sum_{k=1}^g O_{1k} = \sum_{k=1}^g E_{1k}$ identically, removing one degree of freedom across the $g$ groups. Estimating the slope parameters from the same data further shrinks the dispersion of $O_{1k} - E_{1k}$ relative to known probabilities, and Hosmer and Lemeshow found through extensive simulation that when the number of covariate patterns is large, the null distribution is closely approximated by $\chi^2_{g - 2}$.{{cite:hosmer_lemeshow1980}} (pp. 1047–1056){{cite:hosmer_lemeshow_sturdivant2013}} (Ch. 5, §5.2.2, pp. 158–160)

## Definition

### Grouping strategies: $\hat{C}$ (deciles of risk) and $\hat{H}$ (fixed cut-points)

Let $(y_1, \hat{\pi}_1), \dots, (y_n, \hat{\pi}_n)$ denote the observed binary outcomes and maximum-likelihood fitted probabilities from a logistic regression model. Partition the $n$ observations into $g$ mutually exclusive groups $G_1, \dots, G_g$ (conventionally $g = 10$) using one of two rules:{{cite:hosmer_lemeshow1980}} (pp. 1045–1047){{cite:lemeshow_hosmer1982}} (pp. 94–95)

- **Quantile (decile-of-risk) grouping ($\hat{C}$):** Sort observations by $\hat{\pi}_i$ and divide them into $g$ groups of approximately equal size $n_k \approx n / g$.
- **Fixed-cut-point grouping ($\hat{H}$):** Partition the probability scale $[0, 1]$ at fixed thresholds (for example $0.1, 0.2, \dots, 0.9$ for $g = 10$). Because $\hat{H}$ often produces sparse extreme bins when fitted probabilities cluster away from $0$ or $1$, the equal-size quantile version $\hat{C}$ is preferred in practice.{{cite:lemeshow_hosmer1982}} (pp. 96–99)

### Test statistic and exact binomial-variance identity

Within each group $k = 1, \dots, g$, define the group size $n_k = |G_k|$, observed events $O_{1k} = \sum_{i \in G_k} y_i$, observed non-events $O_{0k} = n_k - O_{1k}$, expected events $E_{1k} = \sum_{i \in G_k} \hat{\pi}_i = n_k \bar{\pi}_k$, and expected non-events $E_{0k} = n_k - E_{1k} = n_k(1 - \bar{\pi}_k)$, where $\bar{\pi}_k = E_{1k} / n_k$ is the mean fitted probability in group $k$. The **Hosmer–Lemeshow test statistic** is the $g \times 2$ Pearson chi-squared sum:{{cite:hosmer_lemeshow1980}} (p. 1046){{cite:hosmer_lemeshow_sturdivant2013}} (Ch. 5, §5.2.2, eq. 5.7, p. 158)

$$\hat{C} = \sum_{k=1}^g \left[\frac{(O_{1k} - E_{1k})^2}{E_{1k}} + \frac{(O_{0k} - E_{0k})^2}{E_{0k}}\right].$$

Since $O_{0k} - E_{0k} = -(O_{1k} - E_{1k})$, combining the two fractions in each term yields the equivalent one-sum form:

$$\hat{C} = \sum_{k=1}^g (O_{1k} - E_{1k})^2 \left(\frac{1}{n_k \bar{\pi}_k} + \frac{1}{n_k(1 - \bar{\pi}_k)}\right) = \sum_{k=1}^g \frac{(O_{1k} - n_k \bar{\pi}_k)^2}{n_k \bar{\pi}_k (1 - \bar{\pi}_k)}.$$

### Null reference distribution (development vs. external validation)

- **Development (internal) sample:** Under a correctly specified logistic model fitted to the same $n$ observations (with $n$ large and $g > p + 1$ covariate patterns plentiful), $\hat{C}$ is referred to $\chi^2_{g - 2}$, rejecting adequacy when $\hat{C}$ exceeds the upper $\alpha$ quantile $\chi^2_{g - 2,\, 1 - \alpha}$.{{cite:hosmer_lemeshow1980}} (pp. 1052–1056)
- **External validation sample:** When the logistic regression coefficients $\hat{\beta}$ are fixed from an external cohort and evaluated on a new sample of size $n_{\text{val}}$, no parameters are estimated on the validation outcomes, so the score constraint $\sum O_{1k} = \sum E_{1k}$ does not hold automatically and the reference null distribution is $\chi^2_g$ rather than $\chi^2_{g - 2}$.{{cite:hosmer_lemeshow_sturdivant2013}} (Ch. 5, §5.2.2, pp. 160–161)

## Properties — Approximation status, grouping sensitivity, and ungrouped alternatives

### Approximate (not exact) $\chi^2_{g - 2}$ null law

Unlike the classical [chi-squared test with estimated parameters](chi-squared-test-with-estimated-parameters.qmd) where cell boundaries are fixed in advance and maximum-likelihood estimation on grouped data removes one degree of freedom per parameter, the Hosmer–Lemeshow bins are data-dependent (defined by order statistics of $\hat{\pi}_i$) and $\hat{\beta}$ is estimated from ungrouped observations. Consequently, the true asymptotic null distribution is a weighted sum of independent $\chi^2_1$ variables whose weights depend on the covariate distribution and parameter vector; $\chi^2_{g - 2}$ is an empirical approximation that holds well when $g \ge 6$ and expected cell counts are adequate.{{cite:hosmer_lemeshow1980}} (pp. 1047–1055)

### Sensitivity to grouping and low power against covariate-space misspecification

David Hosmer, Trina Hosmer, Saskia le Cessie, and Stanley Lemeshow demonstrated that $\hat{C}$ can yield different conclusions when the number of groups $g$ changes slightly or when ties in $\hat{\pi}_i$ shift observations across adjacent bins.{{cite:hosmer1997_gof}} (pp. 965–969) Furthermore, because subjects are grouped solely by the scalar fitted probability $\hat{\pi}_i$, observations with very different covariate vectors can land in the same bin, allowing opposite-sign specification errors (such as an omitted interaction) to cancel inside $O_{1k} - E_{1k}$.{{cite:hosmer1997_gof}} (pp. 971–977)

### Ungrouped alternatives

To avoid arbitrary binning, Saskia le Cessie and Hans van Houwelingen introduced a goodness-of-fit test based on kernel-smoothed standardised residuals,{{cite:le_cessie_van_houwelingen1991}} (pp. 1267–1275) and Hosmer and co-authors showed that the unweighted residual sum of squares $S = \sum_{i=1}^n (y_i - \hat{\pi}_i)^2$ (the le Cessie–van Houwelingen–Copas–Hosmer test) and Stukel's score test achieve comparable or higher power without choosing a group count $g$.{{cite:hosmer1997_gof}} (pp. 967–978)

## Worked example — Well-calibrated vs. misspecified model across $g = 5$ risk quintiles

Consider two logistic models fitted to $n = 200$ patients and partitioned into $g = 5$ equal-sized risk quintiles ($n_k = 40$ per group) with mean fitted probabilities $\bar{\pi}_k \in \{0.10, 0.25, 0.50, 0.75, 0.90\}$ (so $\sum_{k=1}^5 E_{1k} = 100$):

| Risk quintile $k$ | $n_k$ | Mean $\bar{\pi}_k$ | $E_{1k}$ | $n_k\bar{\pi}_k(1-\bar{\pi}_k)$ | Model 1 $O_{1k}$ | Model 1 term | Model 2 $O_{1k}$ | Model 2 term |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $1$ | $40$ | $0.10$ | $4$ | $3.6$ | $5$ | $0.2778$ | $10$ | $10.0000$ |
| $2$ | $40$ | $0.25$ | $10$ | $7.5$ | $9$ | $0.1333$ | $7$ | $1.2000$ |
| $3$ | $40$ | $0.50$ | $20$ | $10.0$ | $20$ | $0.0000$ | $14$ | $3.6000$ |
| $4$ | $40$ | $0.75$ | $30$ | $7.5$ | $31$ | $0.1333$ | $29$ | $0.1333$ |
| $5$ | $40$ | $0.90$ | $36$ | $3.6$ | $35$ | $0.2778$ | $40$ | $4.4444$ |
| **Total** | **$200$** | — | **$100$** | — | **$100$** | **$0.8222$** | **$100$** | **$19.3778$** |

### 1. Model 1 (well-calibrated)

Summing $(O_{1k} - E_{1k})^2 / (n_k\bar{\pi}_k(1 - \bar{\pi}_k))$ across the five quintiles gives

$$\hat{C}_1 = \frac{1}{3.6} + \frac{1}{7.5} + 0 + \frac{1}{7.5} + \frac{1}{3.6} = \frac{5}{18} + \frac{2}{15} + \frac{2}{15} + \frac{5}{18} = \frac{37}{45} \approx 0.8222.$$

On $\mathrm{df} = g - 2 = 3$, the $95\%$ critical value is $\chi^2_{3,\, 0.95} \approx 7.8147$ ($p \approx 0.8441$), showing no evidence of miscalibration.

### 2. Model 2 (U-shaped miscalibration from an omitted quadratic term)

Model 2 under-predicts risk in the lowest and highest quintiles ($10$ vs. $4$ and $40$ vs. $36$) and over-predicts in the middle ($14$ vs. $20$), yielding

$$\hat{C}_2 = \frac{36}{3.6} + \frac{9}{7.5} + \frac{36}{10} + \frac{1}{7.5} + \frac{16}{3.6} = 10 + \frac{6}{5} + \frac{18}{5} + \frac{2}{15} + \frac{40}{9} = \frac{872}{45} \approx 19.3778.$$

On $\mathrm{df} = 3$, $\hat{C}_2 \approx 19.3778$ far exceeds $\chi^2_{3,\, 0.999} \approx 16.2662$ ($p \approx 0.0002$), strongly rejecting calibration adequacy.

### Your turn

A development-sample logistic model on $n = 200$ observations is grouped into $g = 4$ equal-sized risk quartiles ($n_k = 50$ each):

- Quartile 1: $\bar{\pi}_1 = 0.20$, $O_{1,1} = 14$.
- Quartile 2: $\bar{\pi}_2 = 0.40$, $O_{1,2} = 14$.
- Quartile 3: $\bar{\pi}_3 = 0.60$, $O_{1,3} = 28$.
- Quartile 4: $\bar{\pi}_4 = 0.80$, $O_{1,4} = 44$.

1. Compute the expected event counts $E_{1k}$ and denominators $n_k\bar{\pi}_k(1 - \bar{\pi}_k)$ for each quartile, and verify that $\sum_{k=1}^4 O_{1k} = \sum_{k=1}^4 E_{1k}$.
2. Compute the exact Hosmer–Lemeshow statistic $\hat{C}$.
3. State the development-sample degrees of freedom $\mathrm{df} = g - 2$ and compute the exact $p$-value using the $\chi^2_2$ survival function $\mathbb{P}(\chi^2_2 \ge x) = e^{-x/2}$.

::: {.callout-tip collapse="true" title="Answer"}

1. Expected event counts are $E_{1,1} = 10$, $E_{1,2} = 20$, $E_{1,3} = 30$, and $E_{1,4} = 40$, summing to $100 = 14 + 14 + 28 + 44$. The binomial variance denominators $n_k\bar{\pi}_k(1 - \bar{\pi}_k)$ are $50(0.20)(0.80) = 8$, $50(0.40)(0.60) = 12$, $50(0.60)(0.40) = 12$, and $50(0.80)(0.20) = 8$.
2. The four quartile contributions are $\frac{(14 - 10)^2}{8} = 2$, $\frac{(14 - 20)^2}{12} = 3$, $\frac{(28 - 30)^2}{12} = \frac{1}{3}$, and $\frac{(44 - 40)^2}{8} = 2$, giving $\hat{C} = 2 + 3 + \frac{1}{3} + 2 = \frac{22}{3} \approx 7.3333$.
3. On the development sample, $\mathrm{df} = g - 2 = 4 - 2 = 2$. Using $\mathbb{P}(\chi^2_2 \ge x) = e^{-x/2}$ gives $p = e^{-11/3} \approx 0.0256 < 0.05$, rejecting calibration adequacy at the $5\%$ level.

:::

## Common misconceptions

### Assuming a non-significant Hosmer–Lemeshow test proves the model is correctly specified

Because subjects are grouped solely by fitted probability $\hat{\pi}_i$, opposite miscalibrations in different covariate regions can cancel within a single risk bin. Suppose a bin of $n_k = 40$ subjects with $\bar{\pi}_k = 0.50$ ($E_{1k} = 20$) pools $20$ subjects whose true risk is $0.80$ ($16$ observed events) with $20$ subjects whose true risk is $0.20$ ($4$ observed events). Then $O_{1k} = 16 + 4 = 20 = E_{1k}$, contributing $\frac{(20 - 20)^2}{10} = 0$ to $\hat{C}$ despite severe subgroup miscalibration.{{cite:hosmer1997_gof}} (pp. 966, 971–973)

### Confusing calibration (Hosmer–Lemeshow) with discrimination (ROC AUC)

The Hosmer–Lemeshow test measures *calibration* (whether predicted probabilities match observed event rates), whereas the area under the [ROC curve](roc-curves-and-auc.qmd) measures *discrimination* (whether cases receive higher predicted probabilities than non-cases). Adding a constant $+2$ to every predicted log-odds leaves ROC AUC identically unchanged while destroying calibration and driving $\hat{C}$ sharply upward.

### Treating a tiny $p$-value in a massive dataset as clinically unacceptable miscalibration

For any fixed calibration error $\delta_k = \pi_k^{\text{true}} - \bar{\pi}_k \neq 0$, each bin's contribution to $\hat{C}$ grows linearly with $n_k$. At $n = 100{,}000$, a $0.3$ percentage-point calibration drift easily produces $p < 0.001$; conversely, at $n = 100$, moderate non-linearities often go undetected.{{cite:hosmer1997_gof}} (pp. 971–977) Calibration plots and calibration intercept/slope estimates should accompany $\hat{C}$.

### Using $\mathrm{df} = g - 2$ on an external validation dataset

The $g - 2$ approximation applies only when the logistic parameters were estimated on the same dataset. On an external validation sample with fixed coefficients, the correct null reference distribution has $\mathrm{df} = g$.{{cite:hosmer_lemeshow_sturdivant2013}} (Ch. 5, §5.2.2, pp. 160–161)

## Assumptions and limits

1. **Binary outcomes and independent observations.** Clustered, longitudinal, or matched case-control data violate the independent Bernoulli variance denominator $n_k\bar{\pi}_k(1 - \bar{\pi}_k)$.
2. **Sufficient expected counts per bin.** The $\chi^2_{g - 2}$ approximation requires adequate expected events and non-events in most bins (conventionally most $E_{1k}, E_{0k} \ge 5$ and none near zero); when $n$ is small or the outcome is rare, fewer groups ($g < 10$) or ungrouped smoothed-residual tests are required.{{cite:hosmer_lemeshow_sturdivant2013}} (Ch. 5, §5.2.2, pp. 158–160)
3. **Many distinct covariate patterns.** If the model contains only a few categorical predictors so that the number of distinct covariate patterns $J$ is small relative to $n$, the ordinary Pearson chi-squared or residual deviance test on the $J$ patterns is valid directly and avoids arbitrary decile grouping.{{cite:hosmer_lemeshow1980}} (pp. 1044–1045)
4. **Arbitrary bin count and tie-breaking.** Because $\hat{C}$ depends on $g$ and on how tied fitted probabilities are split across decile boundaries, borderline $p$-values should never be interpreted in isolation from graphical calibration curves and ungrouped diagnostics.{{cite:hosmer1997_gof}} (pp. 965–978)

## Connections

- [Binary logistic regression](binary-logistic-regression.qmd) — the binary response model whose calibration across predicted risk strata the Hosmer–Lemeshow test evaluates.
- [Pearson statistic](pearson-statistic.qmd) and [Pearson residual](pearson-residual.qmd) — the cell-level chi-squared discrepancy aggregated across $g \times 2$ risk bins in $\hat{C}$.
- [Residual deviance](residual-deviance.qmd) — the likelihood-based goodness-of-fit statistic that works for grouped binomial data with replicated covariate patterns but loses its $\chi^2$ null distribution on ungrouped binary data.
- [ROC curves and AUC](roc-curves-and-auc.qmd) — measures rank discrimination rather than probability calibration, complementing Hosmer–Lemeshow diagnostics.
- [Chi-squared test with estimated parameters](chi-squared-test-with-estimated-parameters.qmd) — the classical fixed-bin theory contrasting with Hosmer–Lemeshow's data-dependent risk quantiles and empirical $\chi^2_{g - 2}$ approximation.

## Check yourself

1. Why does the Hosmer–Lemeshow test refer $\hat{C}$ to $\chi^2_{g - 2}$ on a development sample, and what degrees of freedom should be used when evaluating a pre-fitted model on an external validation sample?

::: {.callout-tip collapse="true" title="Answer"}

On a development sample, maximum-likelihood estimation of the intercept constrains $\sum_{k=1}^g O_{1k} = \sum_{k=1}^g E_{1k}$ (removing one degree of freedom), and estimating the slope parameters from the same outcomes further reduces residual variability so that $\chi^2_{g - 2}$ approximates the null distribution well. On an external validation sample, the coefficients are fixed in advance rather than fitted to the validation outcomes, so no degrees of freedom are lost and $\chi^2_g$ is the appropriate null reference distribution.

:::

2. A decile ($g = 10$) Hosmer–Lemeshow test on a development sample yields $\hat{C} = 16.0$. State the reference degrees of freedom and explain why altering $g$ from $10$ to $8$ or $12$ can change the conclusion near $\alpha = 0.05$.

::: {.callout-tip collapse="true" title="Answer"}

For $g = 10$ on a development sample, the reference distribution is $\chi^2_{10 - 2} = \chi^2_8$ (whose $95\%$ critical value is approximately $15.51$, so $\hat{C} = 16.0$ is narrowly significant). Changing $g$ shifts bin boundaries and regroups observations with different local residuals, which can either concentrate or cancel local miscalibration and move the $p$-value across the $0.05$ threshold without any change to the underlying model.

:::

3. Explain why the ungrouped Pearson chi-squared test fails for binary logistic regression with continuous covariates, and name one ungrouped modern alternative to the Hosmer–Lemeshow test.

::: {.callout-tip collapse="true" title="Answer"}

When predictors are continuous, almost every covariate pattern has $m_i = 1$ observation, so expected cell counts stay bounded below $1$ instead of growing large and the ungrouped Pearson statistic does not follow an asymptotic $\chi^2_{n - p - 1}$ distribution. Modern ungrouped alternatives include the le Cessie–van Houwelingen smoothed-residual test, the unweighted residual sum-of-squares test, and Stukel's score test.

:::

## History

David W. Hosmer and Stanley Lemeshow introduced the $\hat{C}$ and $\hat{H}$ grouped goodness-of-fit statistics for multiple logistic regression in *Communications in Statistics — Theory and Methods* in 1980, analysing their null distributions via Moore–Spruill chi-squared theory and Monte Carlo simulation.{{cite:hosmer_lemeshow1980}} (pp. 1043–1069) Lemeshow and Hosmer reviewed logistic goodness-of-fit statistics for epidemiologic applications in *American Journal of Epidemiology* in 1982, recommending the decile-of-risk statistic $\hat{C}$.{{cite:lemeshow_hosmer1982}} (pp. 92–106)

In 1991, Saskia le Cessie and Hans C. van Houwelingen introduced kernel-smoothed residual tests in *Biometrics* to overcome arbitrary probability binning.{{cite:le_cessie_van_houwelingen1991}} (pp. 1267–1282) Six years later, Hosmer, Hosmer, le Cessie, and Lemeshow published a landmark simulation comparison in *Statistics in Medicine* in 1997 documenting $\hat{C}$'s grouping instability and limited power against omitted interactions, recommending ungrouped smoothed-residual and unweighted sum-of-squares tests alongside calibration assessment — a perspective consolidated in the third edition of *Applied Logistic Regression* in 2013.{{cite:hosmer1997_gof}} (pp. 965–980){{cite:hosmer_lemeshow_sturdivant2013}} (Ch. 5, §5.2.2, pp. 157–169)
