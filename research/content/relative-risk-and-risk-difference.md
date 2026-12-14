---
title: "Relative risk and risk difference"
subtitle: "Multiplicative and additive contrasts for comparing two binomial risks, confidence intervals, odds-ratio divergence, and number needed to treat"
date: "2026-12-15"
categories: [Statistical inference]
summary: "Definitions of risk difference (RD), relative risk (RR), absolute and relative risk reduction, and number needed to treat (NNT); exact algebraic relationship with the odds ratio and rare-disease approximation; Wald, Agresti–Caffo, Newcombe–Wilson, Katz log-scale, and Koopman score confidence intervals; worked randomized trial example; assumptions and limits; connections; and exercises."
---

## Lead context

Relative risk and risk difference are the two fundamental effect measures for comparing the probability of a binary outcome between an exposed or treated group and a reference group. Risk difference measures the absolute change in event probability on the probability scale, while relative risk measures the multiplicative factor by which event probability changes.

Although both quantities are simple functions of the same two group risks, they answer different scientific and decision-making questions and can convey sharply different impressions when presented alone. A large relative risk reduction applied to a rare baseline event produces a tiny absolute risk reduction, whereas a modest relative change applied to a common baseline event can avert many cases. Sound statistical reporting therefore pairs both measures with baseline risk and confidence intervals.

## Definition — Group risks, additive and multiplicative contrasts, and NNT

Consider two independent populations (for example, treatment versus control in a randomized trial, or exposed versus unexposed in a [cohort study](cohort-study.qmd)) with binary outcome probabilities $p_1 = \mathbb{P}(Y = 1 \mid \text{group } 1)$ and $p_2 = \mathbb{P}(Y = 1 \mid \text{group } 2)$, where $p_2 > 0$. From independent binomial samples $X_1 \sim \operatorname{Binomial}(n_1, p_1)$ and $X_2 \sim \operatorname{Binomial}(n_2, p_2)$, the sample risks are $\hat{p}_1 = X_1 / n_1$ and $\hat{p}_2 = X_2 / n_2$.

### Risk difference (RD) and absolute risk reduction (ARR)

The **risk difference** (also called the *attributable risk* in epidemiology) is the additive contrast on the probability scale:
$$
\mathrm{RD} = p_1 - p_2 \in [-1, 1], \qquad \widehat{\mathrm{RD}} = \hat{p}_1 - \hat{p}_2.
$$
The null value of no effect is $\mathrm{RD} = 0$. When group 1 is a preventive intervention expected to lower the risk of an adverse event ($p_1 < p_2$), clinical reports often state the **absolute risk reduction** $\mathrm{ARR} = p_2 - p_1 = -\mathrm{RD} > 0$, or the **absolute risk increase** $\mathrm{ARI} = p_1 - p_2 > 0$ when an exposure raises risk.

### Relative risk (RR) and relative risk reduction (RRR)

The **relative risk** (or *risk ratio*) is the multiplicative contrast:
$$
\mathrm{RR} = \frac{p_1}{p_2} \in [0, \infty), \qquad \widehat{\mathrm{RR}} = \frac{\hat{p}_1}{\hat{p}_2}.
$$
The null value of no effect is $\mathrm{RR} = 1$. Values $\mathrm{RR} > 1$ indicate higher risk in group 1, whereas $0 \le \mathrm{RR} < 1$ indicates lower risk. For a protective intervention, the **relative risk reduction** is $\mathrm{RRR} = 1 - \mathrm{RR} = (p_2 - p_1) / p_2 = \mathrm{ARR} / p_2$. Because $\mathrm{RR}$ is bounded below by $0$ and unbounded above, statistical inference is almost always performed on the logarithmic scale $\ln(\mathrm{RR}) \in (-\infty, \infty)$, where the null value is $0$ and swapping the two group labels simply negates the parameter.

### Number needed to treat (NNT)

For a protective treatment with $\mathrm{ARR} = p_2 - p_1 > 0$, the **number needed to treat** is the reciprocal of the absolute risk reduction:
$$
\mathrm{NNT} = \frac{1}{\mathrm{ARR}} = \frac{1}{p_2 - p_1}.
$$
$\mathrm{NNT}$ gives the expected number of patients who must receive the treatment rather than the control over the study's fixed follow-up horizon to prevent one additional adverse event. When $p_1 > p_2$, the analogous quantity $1 / (p_1 - p_2)$ is the **number needed to harm** ($\mathrm{NNH}$). Note that $\mathrm{NNT}$ is strictly time-horizon dependent: a 1-year $\mathrm{NNT}$ cannot be compared directly with a 5-year $\mathrm{NNT}$.

## Properties — Relationship to the odds ratio and confidence intervals

### Exact relationship between relative risk and odds ratio

The **odds ratio** compares event odds rather than probabilities:
$$
\mathrm{OR} = \frac{p_1 / (1 - p_1)}{p_2 / (1 - p_2)} = \mathrm{RR} \cdot \frac{1 - p_2}{1 - p_1}.
$$
Solving this identity for $\mathrm{RR}$ in terms of $\mathrm{OR}$ and the baseline risk $p_2$ yields the exact conversion formula highlighted by Zhang and Yu {{cite:zhang_yu1998}}:
$$
\mathrm{RR} = \frac{\mathrm{OR}}{(1 - p_2) + p_2\,\mathrm{OR}}.
$$
Two structural consequences follow immediately:

1. **Divergence away from the null:** Whenever $p_1 \ne p_2$, the odds ratio is always farther from $1$ than the relative risk: if $\mathrm{RR} > 1$ then $\mathrm{OR} > \mathrm{RR} > 1$, and if $\mathrm{RR} < 1$ then $\mathrm{OR} < \mathrm{RR} < 1$. Treating an odds ratio as a relative risk therefore systematically exaggerates the apparent multiplicative effect {{cite:zhang_yu1998}}.
2. **Rare-disease approximation:** When both $p_1$ and $p_2$ are small (commonly below $0.10$), $(1 - p_2) / (1 - p_1) \approx 1$, so $\mathrm{OR} \approx \mathrm{RR}$. When outcomes are common (for instance, $p_2 = 0.30$ and $p_1 = 0.60$), the approximation breaks down sharply ($\mathrm{RR} = 2.0$, whereas $\mathrm{OR} = 3.5$).

### Confidence intervals for risk difference

Because $\hat{p}_1$ and $\hat{p}_2$ are independent sample proportions, $\E[\widehat{\mathrm{RD}}] = p_1 - p_2$ and $\operatorname{Var}(\widehat{\mathrm{RD}}) = p_1(1 - p_1)/n_1 + p_2(1 - p_2)/n_2$.

1. **Wald interval:** Plugging $\hat{p}_1, \hat{p}_2$ into the variance yields
   $$
   \widehat{\mathrm{RD}} \pm z_{1-\alpha/2} \sqrt{\frac{\hat{p}_1(1 - \hat{p}_1)}{n_1} + \frac{\hat{p}_2(1 - \hat{p}_2)}{n_2}}.
   $$
   While simple and asymptotically valid, the Wald interval suffers from severe under-coverage and boundary overshoot when either proportion is near $0$ or $1$ or sample sizes are small {{cite:newcombe1998}} {{cite:agresti_caffo2000}}.
2. **Agresti–Caffo interval:** Agresti and Caffo {{cite:agresti_caffo2000}} showed that adding one pseudo-success and one pseudo-failure to *each* group—defining $\tilde{p}_i = (X_i + 1) / (n_i + 2)$ and $\tilde{n}_i = n_i + 2$ for $i \in \{1, 2\}$—and then applying the Wald formula to $(\tilde{p}_1, \tilde{p}_2)$ dramatically improves actual coverage across almost the entire parameter space while remaining elementary to compute.
3. **Newcombe–Wilson hybrid score interval:** Newcombe {{cite:newcombe1998}} compared eleven methods for $p_1 - p_2$ and recommended combining the single-proportion Wilson score limits $[l_1, u_1]$ for $p_1$ and $[l_2, u_2]$ for $p_2$ (see [interval for a proportion](interval-for-a-proportion.qmd)):
   $$
   \widehat{\mathrm{RD}} - \sqrt{(\hat{p}_1 - l_1)^2 + (u_2 - \hat{p}_2)^2} \;\le\; \mathrm{RD} \;\le\; \widehat{\mathrm{RD}} + \sqrt{(u_1 - \hat{p}_1)^2 + (\hat{p}_2 - l_2)^2}.
   $$
   This interval never overshoots $[-1, 1]$, handles zero event counts gracefully without arbitrary continuity adjustments, and maintains close-to-nominal coverage {{cite:newcombe1998}}.

### Confidence intervals for relative risk

1. **Katz log-scale delta-method interval:** Applying the delta method to $\ln \widehat{\mathrm{RR}} = \ln \hat{p}_1 - \ln \hat{p}_2$ gives the asymptotic variance derived by Katz et al. {{cite:katz1978}}:
   $$
   \widehat{\operatorname{Var}}\!\left(\ln \widehat{\mathrm{RR}}\right) = \frac{1 - \hat{p}_1}{X_1} + \frac{1 - \hat{p}_2}{X_2} = \frac{1}{X_1} - \frac{1}{n_1} + \frac{1}{X_2} - \frac{1}{n_2}.
   $$
   Exponentiating the symmetric log-scale interval $\ln \widehat{\mathrm{RR}} \pm z_{1-\alpha/2} \sqrt{\widehat{\operatorname{Var}}(\ln \widehat{\mathrm{RR}})}$ produces an asymmetric interval on the ratio scale that is strictly positive whenever $X_1 > 0$ and $X_2 > 0$ {{cite:katz1978}}.
2. **Koopman score interval:** When $X_1 = 0$ or $X_2 = 0$, the Katz variance is undefined. Koopman {{cite:koopman1984}} inverted the constrained-MLE score test of $H_0: p_1 / p_2 = \theta$, obtaining a closed-form quadratic equation for the nuisance parameter $\tilde{p}_2(\theta)$ at each candidate ratio $\theta$. The resulting score interval remains well-defined even with zero cells and achieves superior small-sample coverage compared with log-Wald intervals {{cite:koopman1984}}.

### Symmetry and label-invariance properties

A subtle mathematical difference separates $\mathrm{RD}$, $\mathrm{RR}$, and $\mathrm{OR}$ under outcome relabeling (replacing "event" with "non-event", i.e., $p_i \mapsto 1 - p_i$):

- **Risk difference** simply negates: $(1 - p_1) - (1 - p_2) = -(p_1 - p_2)$.
- **Odds ratio** simply reciprocates: $\mathrm{OR}_{\text{non-event}} = 1 / \mathrm{OR}_{\text{event}}$.
- **Relative risk** is *not* invariant to outcome coding: the ratio of survival probabilities $(1 - p_1)/(1 - p_2)$ can differ dramatically from $p_1 / p_2$. For example, reducing mortality from $2\%$ to $1\%$ cuts mortality risk in half ($\mathrm{RR} = 0.50$), while increasing survival from $98\%$ to $99\%$ yields a survival ratio of $0.99 / 0.98 \approx 1.010$.

## Worked example

A five-year randomized controlled trial evaluates a preventive statin regimen against placebo for major cardiovascular events:

- **Treatment (group 1):** $n_1 = 250$ patients, $X_1 = 20$ events $\implies \hat{p}_1 = 20 / 250 = 0.080$ ($8.0\%$)
- **Control (group 2):** $n_2 = 250$ patients, $X_2 = 40$ events $\implies \hat{p}_2 = 40 / 250 = 0.160$ ($16.0\%$)

1. **Point estimates (RD, ARR, NNT, RR, RRR):**
   $$
   \widehat{\mathrm{RD}} = 0.080 - 0.160 = -0.080, \qquad \widehat{\mathrm{ARR}} = 0.080, \qquad \widehat{\mathrm{NNT}} = \frac{1}{0.080} = 12.5,
   $$
   $$
   \widehat{\mathrm{RR}} = \frac{0.080}{0.160} = 0.50, \qquad \widehat{\mathrm{RRR}} = 1 - 0.50 = 0.50\;(50\%).
   $$
   Treating $13$ patients (rounding $12.5$ up) for five years prevents, on average, one major cardiovascular event.

2. **Comparison with the odds ratio:** The group odds are $20 / 230 \approx 0.0870$ and $40 / 210 \approx 0.1905$, giving
   $$
   \widehat{\mathrm{OR}} = \frac{20 \times 210}{40 \times 230} = \frac{21}{46} \approx 0.4565,
   $$
   which is noticeably farther from $1$ than $\widehat{\mathrm{RR}} = 0.50$. Applying the exact conversion formula confirms $(21/46) / [0.84 + 0.16(21/46)] = 0.50$.

3. **Wald 95% confidence interval for RD (and NNT):** With $z_{0.975} = 1.96$,
   $$
   \widehat{\operatorname{Var}}(\widehat{\mathrm{RD}}) = \frac{0.08 \times 0.92}{250} + \frac{0.16 \times 0.84}{250} = \frac{0.0736 + 0.1344}{250} = 0.000832,
   $$
   so $\widehat{\operatorname{SE}}(\widehat{\mathrm{RD}}) = \sqrt{0.000832} \approx 0.02884$, and the 95% CI for $\mathrm{RD}$ is
   $$
   -0.080 \pm 1.96 \times 0.02884 = [-0.1365,\; -0.0235].
   $$
   Inverting the $\mathrm{ARR}$ interval $[0.0235,\; 0.1365]$ gives a 95% CI for $\mathrm{NNT}$ of $[7.3,\; 42.6]$.

4. **Katz log-scale 95% confidence interval for RR:** On the log scale, $\ln(0.50) \approx -0.6931$ and
   $$
   \widehat{\operatorname{Var}}\!\left(\ln \widehat{\mathrm{RR}}\right) = \frac{0.92}{20} + \frac{0.84}{40} = 0.046 + 0.021 = 0.067,
   $$
   giving $\widehat{\operatorname{SE}}(\ln \widehat{\mathrm{RR}}) = \sqrt{0.067} \approx 0.25884$. The log-scale 95% CI is $-0.6931 \pm 1.96 \times 0.25884 = [-1.2005,\; -0.1858]$. Exponentiating yields
   $$
   \left[e^{-1.2005},\; e^{-0.1858}\right] = [0.301,\; 0.830].
   $$
   Both intervals exclude their null values ($0$ for $\mathrm{RD}$, $1$ for $\mathrm{RR}$), supporting a statistically significant risk reduction whose magnitude is between a $17\%$ and $70\%$ relative reduction ($2.4$ to $13.7$ percentage points in absolute risk).

## Assumptions and limits

1. **Study design eligibility:** Both $\mathrm{RD}$ and $\mathrm{RR}$ require valid estimates of absolute group risks $p_1$ and $p_2$, which are directly estimable from randomized controlled trials and prospective [cohort studies](cohort-study.qmd). In a case–control study, the sampling fractions fix the ratio of cases to controls by design, so $p_1$ and $p_2$ cannot be estimated without external population incidence data; only the odds ratio is directly identifiable.
2. **Equal follow-up and censoring:** Cumulative incidence $p_i = X_i / n_i$ assumes all $n_i$ subjects are observed over the same fixed time horizon without differential loss to follow-up. When follow-up times vary or censoring is substantial, incidence rate ratios (events per person-time) or survival-analysis hazard ratios should be used instead.
3. **Zero-event cells and small samples:** The Katz log-scale interval fails when $X_1 = 0$ or $X_2 = 0$, and the Wald interval for $\mathrm{RD}$ degenerates when $\hat{p}_1 = \hat{p}_2 = 0$. Prefer Koopman's score interval for $\mathrm{RR}$ {{cite:koopman1984}} and Newcombe's Wilson score interval {{cite:newcombe1998}} or Agresti–Caffo {{cite:agresti_caffo2000}} for $\mathrm{RD}$.
4. **NNT confidence intervals crossing zero:** When the 95% CI for $\mathrm{ARR}$ spans zero (e.g., $[-0.02, 0.08]$), $\mathrm{NNT} = 1 / \mathrm{ARR}$ passes through $\pm \infty$, splitting the interval into two disjoint rays: from $\mathrm{NNT} = 12.5$ through $\infty$ to $\mathrm{NNH} = 50$. In such cases, report the $\mathrm{RD}$ confidence interval directly rather than a single $\mathrm{NNT}$ interval.
5. **Confounding in observational data:** In an [observational study](observational-study.qmd), crude $\widehat{\mathrm{RR}}$ and $\widehat{\mathrm{RD}}$ can be severely biased by confounding; multivariable log-binomial or modified Poisson regression (for adjusted $\mathrm{RR}$) or identity-link / standardization models (for adjusted $\mathrm{RD}$) are required, rather than naively plugging adjusted odds ratios from logistic regression into unadjusted formulas {{cite:zhang_yu1998}}.

## Connections

- **[Two-proportion $z$-test](two-proportion-z-test.qmd) and [chi-squared test of independence](chi-squared-test-of-independence.qmd):** Testing $H_0: \mathrm{RD} = 0$ is algebraically identical to testing $H_0: \mathrm{RR} = 1$ and $H_0: \mathrm{OR} = 1$, and the squared two-proportion $z$-statistic equals Pearson's $2 \times 2$ chi-squared statistic.
- **[Interval for a proportion](interval-for-a-proportion.qmd) and [confidence interval](confidence-interval.qmd):** Newcombe's hybrid interval for $\mathrm{RD}$ builds directly from the single-proportion Wilson score limits to avoid Wald under-coverage.
- **[Cohort study](cohort-study.qmd) and [observational study](observational-study.qmd):** Prospective cohort designs yield direct cumulative incidence estimates for $\mathrm{RR}$ and $\mathrm{RD}$, whereas case–control designs identify only the odds ratio.
- **[Standard error](standard-error.qmd) and [Cohen's $d$](cohen-s-d.qmd):** While Cohen's $d$ standardizes mean differences for continuous outcomes, $\mathrm{RR}$ and $\mathrm{RD}$ serve the parallel role of primary effect-size measures for binary outcomes.

## Check yourself

### Exercise 1: Same relative risk, different baseline risks

Two preventive interventions each cut event risk in half ($\mathrm{RR} = 0.50$, $\mathrm{RRR} = 50\%$):
- **Scenario A (rare outcome):** Control risk $p_2 = 0.002$ ($0.2\%$), treatment risk $p_1 = 0.001$ ($0.1\%$).
- **Scenario B (common outcome):** Control risk $p_2 = 0.40$ ($40\%$), treatment risk $p_1 = 0.20$ ($20\%$).

1. Compute $\mathrm{RD}$, $\mathrm{ARR}$, and $\mathrm{NNT}$ for both scenarios.
2. Explain why reporting $\mathrm{RRR} = 50\%$ without baseline risk or $\mathrm{ARR}$ is misleading for clinical or policy decisions.

::: {.callout-tip collapse="true"}
### Answer

1. **Scenario A:** $\mathrm{RD} = 0.001 - 0.002 = -0.001$, $\mathrm{ARR} = 0.001$ ($0.1$ percentage points), and $\mathrm{NNT} = 1 / 0.001 = 1000$.
   **Scenario B:** $\mathrm{RD} = 0.20 - 0.40 = -0.20$, $\mathrm{ARR} = 0.20$ ($20$ percentage points), and $\mathrm{NNT} = 1 / 0.20 = 5$.
2. **Interpretation:** Although both interventions achieve an identical $50\%$ relative reduction, Scenario B prevents $200$ times as many events per treated patient as Scenario A ($\mathrm{NNT} = 5$ versus $1000$). Cost, side-effect burden, and resource allocation depend on absolute risk reduction, not relative risk alone.
:::

### Exercise 2: Odds ratio divergence for a common outcome

In a cohort study of a common adverse reaction, the unexposed risk is $p_2 = 0.30$ and the exposed risk is $p_1 = 0.60$.

1. Compute the relative risk $\mathrm{RR}$, the risk difference $\mathrm{RD}$, and the odds ratio $\mathrm{OR}$.
2. Verify the exact conversion identity $\mathrm{RR} = \mathrm{OR} / [(1 - p_2) + p_2\,\mathrm{OR}]$.
3. Explain why interpreting $\mathrm{OR}$ as $\mathrm{RR}$ would overstate the effect here.

::: {.callout-tip collapse="true"}
### Answer

1. **Effect measures:**
   $$
   \mathrm{RR} = \frac{0.60}{0.30} = 2.00, \qquad \mathrm{RD} = 0.60 - 0.30 = 0.30,
   $$
   $$
   \mathrm{OR} = \frac{0.60 / 0.40}{0.30 / 0.70} = \frac{1.50}{3/7} = 3.50.
   $$
2. **Exact conversion check:**
   $$
   \frac{\mathrm{OR}}{(1 - p_2) + p_2\,\mathrm{OR}} = \frac{3.50}{0.70 + 0.30 \times 3.50} = \frac{3.50}{1.75} = 2.00 = \mathrm{RR}.
   $$
3. **Overstatement:** Because the outcome is common ($30\%$ in the unexposed group), $(1 - p_2) / (1 - p_1) = 0.70 / 0.40 = 1.75$ is far from $1$. Calling $\mathrm{OR} = 3.50$ a "3.5-fold increase in risk" exaggerates the true doubling of risk ($\mathrm{RR} = 2.00$) by $75\%$.
:::

### Exercise 3: Agresti–Caffo interval with a zero cell

A small pilot trial observes $X_1 = 1$ event out of $n_1 = 10$ treated patients ($\hat{p}_1 = 0.10$) and $X_2 = 0$ events out of $n_2 = 10$ control patients ($\hat{p}_2 = 0.00$).

1. Explain why the unadjusted Wald interval for $\mathrm{RD}$ is unreliable here.
2. Compute the Agresti–Caffo adjusted proportions $\tilde{p}_1, \tilde{p}_2$, the adjusted difference $\tilde{p}_1 - \tilde{p}_2$, and the 95% Agresti–Caffo confidence interval for $\mathrm{RD}$ (using $z_{0.975} = 1.96$).

::: {.callout-tip collapse="true"}
### Answer

1. **Wald failure:** With $\hat{p}_2 = 0$, the control-group variance term $\hat{p}_2(1 - \hat{p}_2) / n_2$ collapses to $0$, pretending the control risk is known with zero uncertainty despite $n_2 = 10$ and producing severe under-coverage.
2. **Agresti–Caffo calculation:** Adding $1$ success and $1$ failure to each group gives $\tilde{n}_1 = \tilde{n}_2 = 12$,
   $$
   \tilde{p}_1 = \frac{1 + 1}{10 + 2} = \frac{1}{6} \approx 0.1667, \qquad \tilde{p}_2 = \frac{0 + 1}{10 + 2} = \frac{1}{12} \approx 0.0833,
   $$
   so $\tilde{p}_1 - \tilde{p}_2 = 1 / 12 \approx 0.0833$. The adjusted variance is
   $$
   \frac{(1/6)(5/6)}{12} + \frac{(1/12)(11/12)}{12} = \frac{5}{432} + \frac{11}{1728} = \frac{31}{1728} \approx 0.017940,
   $$
   with standard error $\sqrt{31 / 1728} \approx 0.13394$. Thus the 95% Agresti–Caffo confidence interval is
   $$
   0.08333 \pm 1.96 \times 0.13394 = [-0.179,\; 0.346],
   $$
   which stays inside $[-1, 1]$ and reflects the substantial uncertainty of a 20-patient pilot study.
:::
