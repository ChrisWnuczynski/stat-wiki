## Lead context

When the same subjects are measured twice on a binary outcome — before and after a treatment, say, or by two diagnostic tests applied to the same patients — the two sample proportions are not independent, and the ordinary machinery for comparing proportions does not apply. The standard test for this design is McNemar's test: it asks whether the proportion positive at the first measurement equals the proportion positive at the second, a hypothesis called *marginal homogeneity*.{{cite:agresti2007}} (Ch. 8, §8.1, pp. 244–246)The test is due to Quinn McNemar, who published it in 1947 as a note on the sampling error of the difference between correlated proportions.{{cite:mcnemar1947}}

The argument of the test is short enough to state in advance. In the $2 \times 2$ table of paired outcomes, marginal homogeneity turns out to be exactly the statement that the two *discordant* cell probabilities — the probability of changing from positive to negative and the probability of changing from negative to positive — are equal. Conditional on the number of discordant pairs, the count in one discordant cell therefore follows a binomial distribution with success probability $1/2$ under the null hypothesis, and every version of McNemar's test is a test of that single binomial statement: the familiar chi-squared statistic is its large-sample approximation, and the exact version is the binomial test itself.{{cite:medcalc_mcnemar}} ("Paired Binary Data and the 2×2 Table")

## Motivating example — Two proportions from the same subjects

Suppose a binary symptom is recorded for each of $n = 50$ patients before and after a course of treatment. Cross-classifying the two measurements gives four counts: $a$ patients positive at both measurements, $b$ positive before and negative after, $c$ negative before and positive after, and $d$ negative at both. Take the illustrative values $a = 10$, $b = 25$, $c = 9$, $d = 6$. The proportion positive falls from $(a + b)/n = 35/50 = 0.70$ before treatment to $(a + c)/n = 19/50 = 0.38$ after it. Did the treatment change anything, or is the imbalance between $b = 25$ improvements and $c = 9$ deteriorations compatible with chance?

Two features of the design defeat the standard two-proportion analysis. First, the two proportions are computed from the *same* patients, so they are correlated; a standard error that treats them as independent samples omits the covariance between them and is generally too large when the pairing induces positive association.{{cite:agresti2007}} (Ch. 8, §8.1.2, p. 246) Second, the [chi-squared test of independence](chi-squared-test-of-independence.qmd) on the $2 \times 2$ table answers a different question altogether: its null hypothesis is that the two measurements are independent — that the first result carries no information about the second — not that their marginal proportions agree. A treatment can leave the margins exactly equal while the two measurements remain strongly dependent, and conversely.{{cite:pembury_smith_ruxton2020}} (Introduction) McNemar's test is built to target the marginal question directly.

## Intuition

Strip the problem down to the patients who changed. The $a + d = 16$ patients whose status did not change contribute the same value to both marginal proportions, so they cannot be responsible for any difference between them; the entire observed difference $0.70 - 0.38$ is produced by the $b + c = 34$ patients who changed status, $25$ in one direction and $9$ in the other. Under the null hypothesis that the two directions of change are equally likely, each changed patient is a fair coin flip between "improved" and "deteriorated", and the question becomes whether $25$ heads in $34$ flips is surprising. That is the whole test. Everything else — the chi-squared statistic, the continuity correction, the exact and mid-$p$ variants — is a choice about how to attach a probability to that coin-flipping statement.

This also explains the test's most counterintuitive property: its precision is governed by the number of discordant pairs $b + c$, not by the total sample size $n$. A study of $10{,}000$ patients in which only $8$ change status presents exactly the same inferential problem as $8$ coin flips, however impressive the total $n$ appears.

## Definition

### The paired table and the null hypothesis

Let each of $n$ independent pairs — the same subject measured twice, or a matched pair of subjects — contribute one observation to the table

|  | Second: positive | Second: negative | Row total |
|---|---:|---:|---:|
| **First: positive** | $a$ | $b$ | $a + b$ |
| **First: negative** | $c$ | $d$ | $c + d$ |
| **Column total** | $a + c$ | $b + d$ | $n$ |

Write $\pi_{ij}$ for the population probability of cell $(i, j)$, so that the marginal probabilities of a positive response are $\pi_{1+} = \pi_{11} + \pi_{12}$ at the first measurement and $\pi_{+1} = \pi_{11} + \pi_{21}$ at the second. The null hypothesis of **marginal homogeneity** is $H_0: \pi_{1+} = \pi_{+1}$. It is algebraically equivalent to equality of the discordant probabilities, because the concordant probability cancels:

$$\pi_{1+} - \pi_{+1} = (\pi_{11} + \pi_{12}) - (\pi_{11} + \pi_{21}) = \pi_{12} - \pi_{21},$$

so $H_0$ holds if and only if $\pi_{12} = \pi_{21}$.{{cite:agresti2007}} (Ch. 8, §8.1, p. 245)This one-line cancellation is the reason the test involves only $b$ and $c$: the hypothesis itself, once the shared term is removed, says nothing about the concordant cells.

### The conditional binomial formulation

Condition on the discordant total $n^* = b + c$. Under $H_0$, each discordant pair is independently of one type or the other with equal probability, so

$$b \sim \operatorname{Binomial}(n^*, \tfrac{1}{2}) \qquad \text{under } H_0,$$

with $c = n^* - b$.{{cite:agresti2007}} (Ch. 8, §8.1.1, pp. 245–246){{cite:medcalc_mcnemar}} ("Paired Binary Data and the 2×2 Table") Two qualifications belong with this statement. First, McNemar's test is thereby a *conditional* test: it conditions on $b + c$, treating the observed number of changes as fixed. The chi-squared form below remains valid under ordinary multinomial sampling of all $n$ pairs, so conditioning is a device of the derivation rather than a requirement of the design, but the price of conditioning is that the concordant pairs are set aside, which costs power relative to procedures that use them.{{cite:dohm_biostatistics}} (§9.6, "Unconditional paired tests")Second, the concordant pairs are irrelevant only *to this test of the marginal difference, given the discordant total*: they re-enter the estimated marginal proportions and their difference below, and they matter to model-based analyses of the same data.{{cite:pembury_smith_ruxton2020}} (Introduction) If $b + c = 0$ — no pair changed — no test is possible at all: the statistic is undefined and the data contain no evidence about the marginal difference, however large $n$ may be.

## Properties — The statistic, its variants, and related tests

### The asymptotic statistic

Under $H_0$ the binomial statement gives $\E[b] = n^*/2$ and $\Var(b) = n^*/4$, so the standardised statistic is

$$z = \frac{b - n^*/2}{\sqrt{n^*/4}} = \frac{b - c}{\sqrt{b + c}},$$

approximately standard normal when the normal approximation to the binomial is adequate. Squaring produces the usual form of McNemar's statistic,

$$\chi^2 = \frac{(b - c)^2}{b + c},$$

referred to a chi-squared distribution with $1$ degree of freedom.{{cite:agresti2007}} (Ch. 8, §8.1.1, eq. 8.1, p. 246){{cite:medcalc_mcnemar}} ("The McNemar Test Statistic") Both displays carry an essential qualification: the normal and chi-squared distributions are *approximations* to the discrete binomial law, adequate only as $b + c$ grows. The $z$ form is the primary one — it retains the direction of the difference and admits one-sided alternatives — while the $\chi^2$ form, being a square, is inherently two-sided. If $b = c$ the statistic is $0$: perfectly balanced change is exactly what the null hypothesis predicts.

### The continuity correction

Because a discrete count is being approximated by a continuous distribution, Edwards proposed in 1948 shrinking the absolute difference by $1$ before squaring:{{cite:edwards1948}}{{cite:dohm_biostatistics}} (§9.6)

$$\chi^2_{\mathrm{cc}} = \frac{\bigl(\max(0, \, |b - c| - 1)\bigr)^2}{b + c}.$$

The $\max(0, \cdot)$ is not decoration: read literally without it, the formula returns $1/(b + c)$ rather than $0$ when $b = c$, contradicting the uncorrected statistic on the very data where the null hypothesis fits best; the convention above, under which the corrected statistic also vanishes at $b = c$, is the one consistent with that requirement. The corrected statistic is smaller than the uncorrected one, so the corrected test is more conservative — it returns larger $p$-values — and the discrepancy between the two is negligible once $b + c$ is large.{{cite:medcalc_mcnemar}} ("The McNemar Test Statistic") The correction is Edwards's, not McNemar's and not Yates's, although it is analogous in spirit to Yates's correction for the independence test.{{cite:dohm_biostatistics}} (§9.6) Whether it should be applied at all is contested; see the discussion of the four variants below. Widely used software applies it by default — R's `mcnemar.test()` has `correct = TRUE` — which is a fact about software defaults, not evidence of a recommendation.{{cite:dohm_biostatistics}} (§9.6)

### The exact test and the mid-p variant

No approximation is needed to test the binomial statement directly. Doubling the smaller tail of the null binomial law gives the exact two-sided $p$-value

$$p_{\text{exact}} = 2 \sum_{k=0}^{\min(b, c)} \binom{n^*}{k} \left(\tfrac{1}{2}\right)^{n^*},$$

capped at $1$ when $b = c$, where the doubled tail would otherwise exceed $1$.{{cite:medcalc_mcnemar}} ("Exact McNemar Test") "Exact" here has a precise and limited meaning: the $p$-value is computed from the exact conditional distribution of $b$ given $n^*$, with no large-sample approximation. It does not mean the test is automatically the best choice. Because the attainable $p$-values of a discrete test form a coarse grid, the exact test typically operates well below its nominal level in small samples and pays for that conservatism in power.

The **mid-$p$** variant removes half of that conservatism by subtracting the probability of the observed split itself from the exact $p$-value:

$$p_{\text{mid}} = p_{\text{exact}} - \operatorname{P}\bigl(\operatorname{Binomial}(n^*, \tfrac{1}{2}) = b\bigr).$$

Simulation studies by Fagerland, Lydersen and Laake{{cite:fagerland2013}} found that the exact and continuity-corrected versions hold their actual type I error rate well below the nominal level and lose power accordingly, that the uncorrected asymptotic version exceeds a nominal $5\%$ level only slightly at small samples (never above $5.37\%$ in their simulations), and that the mid-$p$ version was almost as powerful as the asymptotic test without exceeding the nominal level; they recommend the asymptotic and mid-$p$ versions for routine use.{{cite:pembury_smith_ruxton2020}} ("How to carry out McNemar test in R"){{cite:dohm_biostatistics}} (§9.6, "Unconditional paired tests") This is simulation evidence about operating characteristics, not a theorem, and the four variants — classical, continuity-corrected, exact, mid-$p$ — remain in routine use. Any reported $p$-value for paired binary data should therefore name the variant that produced it; an unnamed "McNemar $p$-value" is an incomplete report.

### How large must b + c be?

Textbook advice on when the chi-squared approximation may be trusted disagrees, and the disagreement should be reported rather than concealed. Agresti's *Introduction* attaches the figure $n^* \geq 10$ to the normal approximation itself: beyond about ten discordant pairs the binomial law is close enough in shape to its normal approximation.{{cite:agresti2007}} (Ch. 8, §8.1.1, pp. 245–246) The conventional cut-over in much of the applied literature is higher: MedCalc states the chi-squared form for $n^* \geq 25$ with the exact test below that figure, and Pembury Smith and Ruxton report the same $25$ as the traditional advice — advice their summary of the simulation evidence then argues against, since the exact test it prescribes is the conservative option.{{cite:medcalc_mcnemar}} ("Exact McNemar Test"){{cite:pembury_smith_ruxton2020}} (Introduction; "How to carry out McNemar test in R")

The oldest guidance is McNemar's own, in his 1955 textbook treatment: the exact binomial calculation when the discordant total is at most $10$, and the continuity correction advised for totals from $11$ to $20$ — the same passage tradition that states his chi-squared formula only for discordant totals of at least $10$.{{cite:mcnemar1955_psychstat}} (pp. 58, 230) None of $10$, $20$ or $25$ is a validity boundary: the approximation improves continuously with $b + c$, and each figure is a rule of thumb attached to a different judgement about how much approximation error is tolerable. What is not a rule of thumb is the identity of the relevant count. The approximation, the power, and the attainable $p$-values are all governed by $b + c$ alone; a large total $n$ with few discordant pairs is a small-sample problem for this test, and Pembury Smith and Ruxton caution against using the test at all when $b + c$ falls below about ten, on power grounds.{{cite:pembury_smith_ruxton2020}} (Introduction)

## Worked example

Return to the $50$ patients of the motivating example: $a = 10$, $b = 25$, $c = 9$, $d = 6$, so $n^* = b + c = 34$ and the marginal proportions are $0.70$ and $0.38$.

**The tests.** The standardised statistic is $z = (25 - 9)/\sqrt{34} = 16/\sqrt{34} \approx 2.744$, and the chi-squared statistic is $\chi^2 = (25 - 9)^2/34 = 256/34 \approx 7.529$, with two-sided $p \approx 0.0061$. The Edwards-corrected statistic is $\chi^2_{\mathrm{cc}} = (16 - 1)^2/34 = 225/34 \approx 6.618$, with $p \approx 0.0101$. The exact binomial $p$-value is $2 \operatorname{P}(\operatorname{Binomial}(34, 1/2) \leq 9) \approx 0.0090$, and the mid-$p$ value, subtracting the point probability $\operatorname{P}(\operatorname{Binomial}(34, 1/2) = 25) \approx 0.0031$, is $p_{\text{mid}} \approx 0.0060$. The four variants order themselves exactly as the simulation evidence predicts: the uncorrected asymptotic $p$-value is the smallest, the corrected the largest, and the exact value lies between them. At any conventional level all four reject marginal homogeneity; the example is chosen so that the *comparison* of variants, not the decision, is the instructive part.

**The effect size.** A $p$-value alone is not a result. The estimated difference of the marginal proportions is

$$\hat{d} = \frac{b - c}{n} = \frac{16}{50} = 0.32,$$

with the paired standard error $\operatorname{SE}(\hat{d}) = \sqrt{(b + c) - (b - c)^2/n}\,/n = \sqrt{34 - 256/50}\,/50 \approx 0.1075$, giving the $95\%$ Wald interval $0.32 \pm 1.96 \times 0.1075 \approx (0.109, \, 0.531)$.{{cite:agresti2007}} (Ch. 8, §8.1.2, p. 246)Note that the denominator of $\hat{d}$ is the total $n = 50$: the concordant pairs, absent from the test statistic, return here, because the estimand is a difference of proportions of all $50$ patients. Note also that the standard error used for the interval is the *unconditional* paired standard error, which accounts for the covariance between the two discordant counts; it is not the null-based standard error implicit in the test statistic, and the two should not be interchanged.{{cite:swinscow_campbell2002}} (Ch. 6, "Paired alternatives"; Ch. 8, "Common questions")

**The matched odds ratio.** The ratio $\hat{\theta} = b/c = 25/9 \approx 2.78$ estimates the matched-pairs odds ratio: among patients who changed status, improvement was about $2.8$ times as frequent as deterioration. This quantity is the conditional maximum likelihood estimate of the odds ratio in the subject-specific (conditional logistic) model for matched pairs, and it is *not* the ordinary marginal odds ratio computed from the two marginal proportions; the two parameters differ whenever the pairing induces association, and they must not be conflated.{{cite:agresti2007}} (Ch. 8, §8.2.3, p. 250)A Wald interval on the log scale, with standard error $\sqrt{1/b + 1/c} = \sqrt{1/25 + 1/9} \approx 0.3887$, gives $\exp\bigl(\log(25/9) \pm 1.96 \times 0.3887\bigr) \approx (1.297, \, 5.951)$ for the matched odds ratio.{{cite:agresti2007}} (Ch. 8, §8.2.3, p. 250; Problem 8.11, p. 269) An exact conditional alternative inverts the binomial law of $b$ given $b + c$: an exact interval $[L, U]$ for the discordant probability $p = \theta/(1 + \theta)$ maps to the interval $[L/(1 - L), \, U/(1 - U)]$ for $\theta$.{{cite:breslow_day1980}} (Ch. 5, §5.2, pp. 164–166) The same point estimate and log-scale standard error appear in Agresti's *Categorical Data Analysis*, stated there in the reciprocal direction.{{cite:agresti2002}} (Ch. 10, §10.2.3, eq. 10.10, p. 417)

For contrast, consider how the variants separate on a genuinely small discordant count: the Bentur et al. data tabulated by Fagerland, Lydersen and Laake, with $b = 1$ and $c = 7$ ($n^* = 8$). The uncorrected statistic is $\chi^2 = 36/8 = 4.5$ ($p \approx 0.0339$), the corrected statistic is $25/8 = 3.125$ ($p \approx 0.0771$), the exact $p$-value is $0.0703$, and the mid-$p$ value is $0.0391$: the choice of variant alone moves the result across the $0.05$ line.{{cite:fagerland2013}} (Table 1; Table 6){{cite:dohm_biostatistics}} (§9.6) On the larger counts of Agresti's textbook example, $n_{12} = 132$ and $n_{21} = 107$, the variants nearly coincide: $z = 25/\sqrt{239} \approx 1.62$ with two-sided $p \approx 0.106$.{{cite:agresti2007}} (Ch. 8, §8.1.1, p. 246)

### Relationships to other tests

#### The sign test

Code each pair by the direction of its change: $+$ for one direction, $-$ for the other, $0$ for no change. The [sign test](sign-test.qmd) discards the zeros and tests whether $+$ and $-$ are equally likely among the remainder — which is precisely the binomial statement above, applied to the $b + c$ discordant pairs. The exact McNemar test and the sign test for paired binary data are therefore the same test, and the asymptotic McNemar statistic is the normal approximation to that sign test, squared.{{cite:agresti2007}} (Ch. 8, §8.1.1, pp. 245–246) The sign test is the more general procedure — it applies to any paired data reducible to signs, such as the direction of a continuous difference, where it discards magnitudes — and McNemar's test is its specialisation to data that are already binary, where there is no magnitude to discard. The two should not be presented as competing alternatives for paired binary data.

#### Cochran's Q and the Cochran–Mantel–Haenszel statistic

Cochran's Q generalises the question to $k \geq 3$ related binary measurements on the same subjects — $k$ conditions or $k$ time points — testing equality of all $k$ marginal success probabilities against a chi-squared distribution with $k - 1$ degrees of freedom. At $k = 2$ the generalisation collapses back: **Cochran's Q at $k = 2$ is exactly McNemar's chi-squared statistic**, an algebraic identity rather than an approximation.{{cite:casrai_cochrans_q}} ("What Cochran's Q Test Does"){{cite:agresti2007}} (Ch. 8, §8.2.5, p. 252) The same identity appears from another direction: the Cochran–Mantel–Haenszel statistic applied to the $n$ subject-specific $2 \times 2$ tables is algebraically identical to $(b - c)^2/(b + c)$.{{cite:agresti2007}} (Ch. 8, §8.2.5, p. 252) After a significant Q with $k > 2$, pairwise McNemar tests with a multiplicity correction are the standard follow-up.{{cite:casrai_cochrans_q}} ("Post-Hoc Testing") Cochran's Q is an extension to more measurements, not a small-sample remedy for two; it should not be cited as a "version" of McNemar's test for sparse discordant counts.

#### Marginal homogeneity and symmetry

A square table satisfies *symmetry* if $\pi_{ij} = \pi_{ji}$ for every pair of cells, and *marginal homogeneity* if each row margin equals the corresponding column margin. Symmetry implies marginal homogeneity, and for tables larger than $2 \times 2$ the converse is false: the hypotheses are different and require different tests. In the $2 \times 2$ case alone the two coincide, both reducing to $\pi_{12} = \pi_{21}$ — which is why McNemar's test is legitimately described as a test of either hypothesis here, and why that description must not be carried over to larger tables.{{cite:agresti2007}} (Ch. 8, §8.4, p. 256)

## Common misconceptions

### "Just run the chi-squared test of independence on the table"

The independence test examines whether the two measurements are associated; McNemar's test examines whether their margins agree. These are different hypotheses, and paired data can satisfy either one without the other. In Pembury Smith and Ruxton's puzzle-box example, the independence question is whether success on one box predicts success on the other, while the McNemar question is whether one box is harder than the other.{{cite:pembury_smith_ruxton2020}} (Introduction) The independence analysis also treats the $2n$ observations as independent, discarding the pairing and the covariance it induces. A related precondition: McNemar's test requires the two classifications to be *the same variable measured twice*. A cross-classification of two different variables — sex against success, say — has no concordant and discordant diagonal in the required sense, and the test does not apply to it.{{cite:pembury_smith_ruxton2020}} (Introduction)

### "A bigger sample means a more powerful test"

The statistic $(b - c)^2/(b + c)$ does not contain $a$ or $d$ at all. Multiply the concordant counts by any factor, holding $b$ and $c$ fixed, and the statistic is unchanged: the tables $a = 400$, $d = 300$, $b = 25$, $c = 5$ and $a = 4$, $d = 3$, $b = 25$, $c = 5$ both give $\chi^2 = 400/30 \approx 13.33$. Power is bought with discordant pairs, not with total sample size, and a report of a McNemar analysis that gives $n$ but not $b$ and $c$ withholds the numbers that determine its evidentiary weight.

### "A non-significant McNemar test shows the two raters agree"

McNemar's test compares margins; it does not measure agreement. Two raters who disagree on a great many subjects, but in balanced directions — $b = c$ with $b + c$ large — produce $\chi^2 = 0$ and $p = 1$ alongside poor subject-level agreement. Agreement between the two measurements is a separate question from marginal homogeneity, and a non-significant McNemar result is not evidence for it.{{cite:agresti2007}} (Ch. 8, §8.4, p. 256) Conversely, a significant result establishes only that changes in one direction outnumber changes in the other; the *size* of the marginal shift is $\hat{d}$, which can be minute when $b + c$ is huge, and in an observational before–after design the test alone says nothing about what caused the shift.

### "Exact means safe"

For small $b + c$ the exact test is the *conservative* choice, not the safe one: its actual error rate sits well below the nominal level and its power suffers accordingly, which is what the Fagerland–Lydersen–Laake simulations quantify.{{cite:pembury_smith_ruxton2020}} ("How to carry out McNemar test in R") The honest statement is a trade-off among variants, each defensible, none uniformly correct — together with the obligation to name the variant used.

## Assumptions and limits

1. **The same binary variable, measured twice.** The two responses must share the same two categories: before and after on the same subjects, two tests or raters on the same subjects, or $1{:}1$ matched pairs, including matched case–control designs.{{cite:dohm_biostatistics}} (§9.6, Introduction) If the matching is weak, matched and unmatched analyses should broadly agree; a large discrepancy is itself diagnostic.{{cite:swinscow_campbell2002}} (Ch. 8, "Common questions")
2. **Independence between pairs.** The dependence the test exists to handle is *within* pairs. Pairs must be independent of one another; clustered data, or several pairs contributed by one subject and analysed as if independent, invalidate the binomial variance on which every variant rests.
3. **The approximation condition is separate from the design assumptions.** Adequacy of the normal approximation (a statement about $b + c$) is not a design assumption, and no normality, equal-variance or distributional condition on the original responses is involved anywhere in the argument: the only distribution used is the binomial law of the discordant count, which follows from the pairing and the null hypothesis. Calling the test "nonparametric" must not be read as "assumption-free" — assumptions 1 and 2 are real, and violating the second invalidates the test.
4. **Conditioning discards information by design.** The test conditions on $b + c$ and so ignores the concordant pairs; unconditional and model-based procedures (for example random-intercept models for repeated binary responses) use those pairs and can reach different conclusions on the same data.{{cite:pembury_smith_ruxton2020}} (Introduction) McNemar's test answers the marginal question for the paired design with minimal machinery; it is not the last word on paired binary data.

## Connections

- [Sign test](sign-test.qmd) — the identical binomial test on the discordant pairs; the general procedure of which McNemar's test is the binary specialisation.
- [Chi-squared test of independence](chi-squared-test-of-independence.qmd) — the test for the *other* hypothesis about a $2 \times 2$ table, association rather than marginal homogeneity; invalid for this question on paired data.
- [Contingency tables](contingency-tables.qmd) — the square-table setting in which marginal homogeneity and symmetry are defined, and in which they part company beyond $2 \times 2$.
- [Binomial distribution](binomial-distribution.qmd) — the exact conditional law of the discordant count under the null hypothesis.
- [Odds ratio](odds-ratio.qmd) — the matched-pairs odds ratio $b/c$ is a conditional parameter, distinct from the marginal odds ratio of the two proportions.
- [Confidence interval](confidence-interval.qmd) — the effect $\hat{d} = (b - c)/n$ should be reported with its paired-standard-error interval, not with the test's null-based standard error.
- [Fisher's exact test](fisher-s-exact-test.qmd) — the conditional exact test for the independence hypothesis in a $2 \times 2$ table of *independent* samples; the contrast in conditioning and in hypothesis is instructive.
- [Wilcoxon signed-rank test](wilcoxon-signed-rank-test.qmd) — the paired-data analogue for quantitative differences, which uses magnitudes that binary data do not possess.

## Check yourself

Fifty subjects are assessed for the presence of a marker before and after an intervention, giving $a = 20$, $b = 12$, $c = 3$, $d = 15$.

1. Compute McNemar's chi-squared statistic, with and without the Edwards continuity correction, and the exact two-sided $p$-value.
2. Estimate the difference of the marginal proportions and give a $95\%$ Wald confidence interval for it, using the paired standard error.
3. A colleague objects that the sample is "only $50$, too small for a chi-squared test". Assess the objection.

::: {.callout-tip collapse="true" title="Answer"}

1. Here $n^* = b + c = 15$. Uncorrected: $\chi^2 = (12 - 3)^2/15 = 81/15 = 5.4$, with $p \approx 0.0201$. Corrected: $\chi^2_{\mathrm{cc}} = (9 - 1)^2/15 = 64/15 \approx 4.267$, with $p \approx 0.0389$. Exact: $p = 2 \operatorname{P}(\operatorname{Binomial}(15, 1/2) \leq 3) = 2(1 + 15 + 105 + 455)/2^{15} = 1152/32768 \approx 0.0352$.
2. $\hat{d} = (12 - 3)/50 = 0.18$, with paired standard error $\sqrt{15 - 81/50}\,/50 = \sqrt{13.38}/50 \approx 0.0732$; the $95\%$ interval is $0.18 \pm 1.96 \times 0.0732 \approx (0.037, \, 0.323)$.
3. The objection cites the wrong count. The approximation quality and power of McNemar's test are governed by the discordant total $n^* = 15$, not by $n = 50$; $15$ sits between the sources' rules of thumb of $10$ and $25$, which is exactly the regime in which the variant matters — as part 1 shows, the uncorrected, corrected and exact $p$-values straddle conventional levels — so the defensible response is to report the exact (or mid-$p$) value alongside the asymptotic one and to name the variant, not to abandon the analysis for small $n$ or to trust the chi-squared value uncritically.

:::

## History

The test takes its name from Quinn McNemar's 1947 note in *Psychometrika*, "Note on the sampling error of the difference between correlated proportions or percentages", which treated the standard error of a difference between proportions computed from the same subjects.{{cite:mcnemar1947}} The continuity correction followed a year later, in Allen L. Edwards's 1948 note on the correction for continuity for correlated proportions in the same journal.{{cite:edwards1948}} McNemar's own textbook treatment, in the second edition of his *Psychological Statistics* (1955), introduced the test through the design of the same respondents answering yes or no before and after a film, in his notation $A$ and $D$ for the two discordant counts; its worked example — two Stanford–Binet items passed by $49\%$ and $68\%$ of $100$ children, with discordant counts $10$ and $29$ — gives $\chi^2 = (29 - 10)^2/39 \approx 9.26$, the square of the critical ratio $3.04$.{{cite:mcnemar1955_psychstat}} (pp. 56, 225, 230) The test entered textbooks in several notational guises — as a $z$ statistic for the difference of discordant counts in Swinscow and Campbell's *Statistics at Square One*, and in Agresti's categorical-data texts as the $2 \times 2$ case of marginal homogeneity, connected there to the Cochran–Mantel–Haenszel statistic and to conditional logistic models for matched pairs.{{cite:swinscow_campbell2002}} (Ch. 6, "Paired alternatives"; Ch. 8, "McNemar's test"){{cite:agresti2007}} (Ch. 8, §§8.1–8.4, pp. 244–258) The modern reassessment of its variants is due to Fagerland, Lydersen and Laake, whose simulation studies in 2013 and 2014 compared the classical, corrected, exact and mid-$p$ versions and shifted recommendations away from the exact and corrected forms.{{cite:fagerland2013}}{{cite:fagerland2014}}{{cite:pembury_smith_ruxton2020}} ("How to carry out McNemar test in R")
