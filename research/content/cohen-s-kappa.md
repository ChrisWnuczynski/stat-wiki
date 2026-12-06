## Lead context

When two independent raters classify the same subjects into categorical labels, raw percentage agreement is inflated whenever one category dominates the population, because two raters guessing independently still match frequently by chance.{{cite:cohen1960}} (pp. 37–39){{cite:agresti2002}} (Ch. 10, §10.5.5, pp. 431–432) Cohen's kappa corrects observed agreement for the agreement expected under statistical independence given each rater's marginal category distribution, scaling the excess above chance as a fraction of the maximum possible excess.

Unweighted kappa treats every off-diagonal disagreement equally and is suited to unordered nominal scales.{{cite:cohen1960}} (pp. 39–41) For ordered categories such as disease severity or Likert ratings, weighted kappa assigns partial credit to near-agreements through a symmetric weight matrix — most commonly linear or quadratic weights — so that misclassifications one category apart are penalised less harshly than extreme reversals.{{cite:cohen1968}} (pp. 213–217){{cite:agresti2002}} (Ch. 10, §10.5.5, pp. 433–434)

Because chance agreement is defined from the observed marginals, kappa is sensitive both to category prevalence and to systematic rater bias. Under extreme prevalence imbalance, high raw agreement can coexist with a low kappa value; conversely, asymmetric marginal distributions can inflate kappa relative to symmetric ones at the same raw agreement.{{cite:feinstein_cicchetti1990}} (pp. 543–548) Valid large-sample inference uses the Fleiss–Cohen–Everitt asymptotic standard error rather than Cohen's original approximation, and kappa should always be reported alongside the underlying agreement table or marginal distributions.{{cite:fleiss_cohen_everitt1969}} (pp. 323–326)

## Motivating example — Why raw percent agreement misleads

Suppose two radiologists independently classify $n = 100$ scans as positive or negative in three different clinical settings:

- **Table A (Balanced prevalence, $50\%$ positive):** $a = 45$, $b = 5$, $c = 5$, $d = 45$. Raw agreement is $p_o = 90/100 = 0.90$. Both raters assign $50\%$ positive and $50\%$ negative, so independent chance agreement is $p_e = 0.50^2 + 0.50^2 = 0.50$. Thus $\hat{\kappa} = \frac{0.90 - 0.50}{1 - 0.50} = \frac{4}{5} = 0.80$.
- **Table B (Rare condition, $10\%$ positive, identical $p_o = 0.90$):** $a = 5$, $b = 5$, $c = 5$, $d = 85$. Raw agreement is again $p_o = 90/100 = 0.90$, yet both raters call $90\%$ of scans negative, raising chance agreement to $p_e = 0.10^2 + 0.90^2 = 0.82$. Excess agreement above chance is only $0.08$ out of a possible $0.18$, so $\hat{\kappa} = \frac{0.08}{0.18} = \frac{4}{9} \approx 0.4444$.
- **Table C (Purely independent raters, $10\%$ positive):** $a = 1$, $b = 9$, $c = 9$, $d = 81$. The raters are completely independent, yet raw agreement is still $p_o = 82/100 = 0.82$ because both assign negative most of the time. Since $p_e = 0.82$, $\hat{\kappa} = 0$.

| Cohort | Counts $(a, b, c, d)$ | Raw agreement $p_o$ | Chance agreement $p_e$ | Cohen's $\hat{\kappa}$ |
|---|---|---:|---:|---:|
| Table A (balanced) | $(45, 5, 5, 45)$ | $0.9000$ | $0.5000$ | $0.8000$ |
| Table B (rare condition) | $(5, 5, 5, 85)$ | $0.9000$ | $0.8200$ | $0.4444$ |
| Table C (independent) | $(1, 9, 9, 81)$ | $0.8200$ | $0.8200$ | $0.0000$ |

Tables A and B have identical $90\%$ raw agreement but represent very different concordance above chance, while Table C illustrates that $82\%$ raw agreement can arise with zero skill when base rates are skewed.{{cite:cohen1960}} (pp. 37–40)

## Intuition

Represent the joint ratings of two observers across $k \ge 2$ mutually exclusive categories as a $k \times k$ square [contingency table](contingency-tables.qmd) with joint cell probabilities $\pi_{ij} = \mathbb{P}(R_1 = i,\, R_2 = j)$, row marginals $\pi_{i+} = \sum_{j=1}^k \pi_{ij}$, and column marginals $\pi_{+j} = \sum_{i=1}^k \pi_{ij}$. Exact agreement sits on the main diagonal, with total probability $\Pi_o = \sum_{i=1}^k \pi_{ii}$.

If the two raters classified subjects independently while preserving their respective category frequencies, the probability of landing in diagonal cell $(i, i)$ would be $\pi_{i+}\pi_{+i}$, giving total chance agreement $\Pi_e = \sum_{i=1}^k \pi_{i+}\pi_{+i}$. The numerator $\Pi_o - \Pi_e$ measures agreement *beyond* chance; the denominator $1 - \Pi_e$ is the maximum agreement beyond chance achievable if the raters agreed on every subject. Their ratio is the fraction of the non-chance gap that the two raters actually close.{{cite:cohen1960}} (pp. 39–40)

## Definition

### Unweighted Cohen's kappa

For a $k \times k$ joint probability table with $\Pi_e < 1$, population and sample **Cohen's kappa** are defined by{{cite:cohen1960}} (pp. 39–41)

$$\kappa = \frac{\Pi_o - \Pi_e}{1 - \Pi_e}, \qquad \hat{\kappa} = \frac{p_o - p_e}{1 - p_e},$$

where $p_{ij} = n_{ij}/n$, $p_{i+} = \sum_{j=1}^k p_{ij}$, $p_{+j} = \sum_{i=1}^k p_{ij}$, $p_o = \sum_{i=1}^k p_{ii}$, and $p_e = \sum_{i=1}^k p_{i+}p_{+i}$. Equivalently, in terms of disagreement probabilities $q_o = 1 - p_o$ and $q_e = 1 - p_e$,

$$\hat{\kappa} = 1 - \frac{1 - p_o}{1 - p_e} = 1 - \frac{q_o}{q_e}.$$

### Weighted kappa for ordinal scales

When categories $1, \dots, k$ are ordered, let $w_{ij} \in [0, 1]$ be a symmetric agreement weight matrix with $w_{ii} = 1$ for exact matches and $0 \le w_{ij} \le 1$ for $i \neq j$. Defining observed and chance-expected weighted agreement by{{cite:cohen1968}} (pp. 213–216){{cite:agresti2002}} (Ch. 10, §10.5.5, pp. 433–434)

$$p_{o,w} = \sum_{i=1}^k \sum_{j=1}^k w_{ij}\,p_{ij}, \qquad p_{e,w} = \sum_{i=1}^k \sum_{j=1}^k w_{ij}\,p_{i+}p_{+j},$$

**weighted kappa** is

$$\hat{\kappa}_w = \frac{p_{o,w} - p_{e,w}}{1 - p_{e,w}}.$$

Setting $w_{ij} = \mathbf{1}\{i = j\}$ recovers unweighted $\hat{\kappa}$. Two standard ordinal weighting schemes for equally spaced categories $1, \dots, k$ are:{{cite:agresti2002}} (Ch. 10, §10.5.5, p. 434)

- **Linear (Cicchetti–Allison) weights:** $w_{ij} = 1 - \frac{|i - j|}{k - 1}$, where disagreement penalty grows linearly with category distance.
- **Quadratic (Fleiss–Cohen) weights:** $w_{ij} = 1 - \frac{(i - j)^2}{(k - 1)^2}$, which penalises large disagreements more heavily and makes $\hat{\kappa}_Q$ asymptotically equivalent to a two-way intraclass correlation coefficient on equally spaced scores.

### Large-sample standard error (Fleiss–Cohen–Everitt)

Under multinomial sampling of $n$ independent subjects, the delta method yields the valid asymptotic variance of $\hat{\kappa}_w$ derived by Joseph Fleiss, Jacob Cohen, and Brian Everitt, correcting the earlier fixed-marginal approximations.{{cite:fleiss_cohen_everitt1969}} (eqs. 6–8, pp. 324–325) Letting $\bar{w}_{i+} = \sum_{j=1}^k w_{ij} p_{+j}$ and $\bar{w}_{+j} = \sum_{i=1}^k w_{ij} p_{i+}$,

$$\widehat{\mathrm{Var}}(\hat{\kappa}_w) = \frac{1}{n(1 - p_{e,w})^2}\left\{\sum_{i=1}^k \sum_{j=1}^k p_{ij}\!\left[w_{ij} - (\bar{w}_{i+} + \bar{w}_{+j})(1 - \hat{\kappa}_w)\right]^2 - \left[\hat{\kappa}_w - p_{e,w}(1 - \hat{\kappa}_w)\right]^2\right\}.$$

An approximate $(1 - \alpha)$ confidence interval is $\hat{\kappa}_w \pm z_{1-\alpha/2}\sqrt{\widehat{\mathrm{Var}}(\hat{\kappa}_w)}$. To test the independence null hypothesis $H_0: \kappa_w = 0$, replacing $p_{ij}$ by $p_{i+}p_{+j}$ and setting $\hat{\kappa}_w = 0$ gives the null variance{{cite:fleiss_cohen_everitt1969}} (eq. 13, p. 325)

$$\widehat{\mathrm{Var}}_0(\hat{\kappa}_w) = \frac{1}{n(1 - p_{e,w})^2}\left\{\sum_{i=1}^k \sum_{j=1}^k p_{i+}p_{+j}\!\left[w_{ij} - (\bar{w}_{i+} + \bar{w}_{+j})\right]^2 - p_{e,w}^2\right\}.$$

## Properties — Bounds, marginal ceilings, and Landis–Koch benchmarks

### Range and marginal-dependent ceiling $\kappa_{\max}$

Because $0 \le p_o \le 1$, unweighted kappa satisfies

$$-\frac{p_e}{1 - p_e} \le \hat{\kappa} \le 1.$$

Equality $\hat{\kappa} = 1$ holds if and only if $p_o = 1$ (all mass lies on the main diagonal, which forces $p_{i+} = p_{+i}$ for every $i$). Whenever the two raters have different marginal distributions ($p_{i+} \neq p_{+i}$ for some $i$), diagonal cell $p_{ii}$ cannot exceed $\min(p_{i+}, p_{+i})$, so $p_o \le p_{o,\max} = \sum_{i=1}^k \min(p_{i+}, p_{+i}) < 1$ and kappa is bounded above by{{cite:cohen1960}} (pp. 41–42)

$$\kappa_{\max} = \frac{p_{o,\max} - p_e}{1 - p_e} < 1.$$

Negative values ($\hat{\kappa} < 0$) occur when raters agree less often than expected by chance, reaching $-1$ only when $p_o = 0$ and $p_e = 1/2$.

### Relationship to the phi coefficient and odds ratio in $2 \times 2$ tables

In a $2 \times 2$ table with cell proportions $p_{11}, p_{12}, p_{21}, p_{22}$, both the [phi coefficient](phi-coefficient-and-cramer-s-v.qmd) $\phi$ and Cohen's $\kappa$ vanish if and only if $p_{11}p_{22} = p_{12}p_{21}$ (independence), because $p_o - p_e = 2(p_{11}p_{22} - p_{12}p_{21})$. However, their denominators differ:

$$\kappa = \frac{2(p_{11}p_{22} - p_{12}p_{21})}{p_{1+}p_{+2} + p_{2+}p_{+1}}, \qquad \phi = \frac{p_{11}p_{22} - p_{12}p_{21}}{\sqrt{p_{1+}p_{2+}p_{+1}p_{+2}}}.$$

By the arithmetic–geometric mean inequality, $p_{1+}p_{+2} + p_{2+}p_{+1} \ge 2\sqrt{p_{1+}p_{2+}p_{+1}p_{+2}}$, so $|\kappa| \le |\phi|$ always, with equality $\kappa = \phi$ if and only if the raters share identical marginals ($p_{1+} = p_{+1}$). Unlike $\phi$, which measures association even when one rater systematically labels high where the other labels low, $\kappa$ specifically measures *agreement* on identical categories.

### Landis–Koch interpretation benchmarks (heuristic)

Richard Landis and Gary Koch proposed verbal benchmark bands for interpreting kappa values:{{cite:landis_koch1977}} (Table 1, p. 165)

| Kappa range | Landis–Koch label |
|---|---|
| $< 0.00$ | Poor |
| $0.00$ – $0.20$ | Slight |
| $0.21$ – $0.40$ | Fair |
| $0.41$ – $0.60$ | Moderate |
| $0.61$ – $0.80$ | Substantial |
| $0.81$ – $1.00$ | Almost perfect |

Landis and Koch explicitly emphasised that these divisions are arbitrary descriptive benchmarks rather than universal standards; acceptable reliability depends on clinical or operational stakes, category count, and prevalence.{{cite:landis_koch1977}} (p. 165)

## Worked example — Unweighted, linear, and quadratic kappa on a $3 \times 3$ severity table

Two clinicians independently grade $n = 100$ patients as Mild ($1$), Moderate ($2$), or Severe ($3$):

| Rater 1 \ Rater 2 | Mild ($1$) | Moderate ($2$) | Severe ($3$) | Row total |
|---|---:|---:|---:|---:|
| Mild ($1$) | $30$ | $10$ | $0$ | $40$ |
| Moderate ($2$) | $5$ | $25$ | $5$ | $35$ |
| Severe ($3$) | $0$ | $5$ | $20$ | $25$ |
| **Col total** | **$35$** | **$40$** | **$25$** | **$100$** |

### 1. Unweighted $\hat{\kappa}$ and marginal ceiling $\kappa_{\max}$

Observed exact agreement is $p_o = (30 + 25 + 20)/100 = \frac{3}{4} = 0.75$. Expected chance agreement is

$$p_e = (0.40)(0.35) + (0.35)(0.40) + (0.25)(0.25) = 0.14 + 0.14 + 0.0625 = \frac{137}{400} = 0.3425.$$

Hence

$$\hat{\kappa} = \frac{0.75 - 0.3425}{1 - 0.3425} = \frac{163/400}{263/400} = \frac{163}{263} \approx 0.6198.$$

Because row marginals $(0.40, 0.35, 0.25)$ differ slightly from column marginals $(0.35, 0.40, 0.25)$, maximum attainable exact agreement is $p_{o,\max} = 0.35 + 0.35 + 0.25 = 0.95$, capping unweighted kappa at $\kappa_{\max} = \frac{0.95 - 0.3425}{1 - 0.3425} = \frac{243}{263} \approx 0.9240$.

### 2. Linear-weighted $\hat{\kappa}_L$ and quadratic-weighted $\hat{\kappa}_Q$

For $k = 3$, adjacent cells ($|i - j| = 1$) receive weight $1/2$ under linear weights and $3/4$ under quadratic weights; corner cells ($|i - j| = 2$) receive weight $0$ under both. Notice that all $25$ off-diagonal observations lie in adjacent cells ($10 + 5 + 5 + 5 = 25$) and $0$ lie in the extreme corners. The sum of chance-expected proportions in the four adjacent cells is

$$(0.40)(0.40) + (0.35)(0.35) + (0.35)(0.25) + (0.25)(0.40) = 0.16 + 0.1225 + 0.0875 + 0.10 = 0.47.$$

- **Linear weights ($w_{\text{adj}} = 1/2$):** $p_{o,L} = 0.75 + \frac{1}{2}(0.25) = \frac{7}{8} = 0.8750$, and $p_{e,L} = 0.3425 + \frac{1}{2}(0.47) = \frac{231}{400} = 0.5775$, giving

$$\hat{\kappa}_L = \frac{0.8750 - 0.5775}{1 - 0.5775} = \frac{119}{169} \approx 0.7041.$$

- **Quadratic weights ($w_{\text{adj}} = 3/4$):** $p_{o,Q} = 0.75 + \frac{3}{4}(0.25) = \frac{15}{16} = 0.9375$, and $p_{e,Q} = 0.3425 + \frac{3}{4}(0.47) = \frac{139}{200} = 0.6950$, giving

$$\hat{\kappa}_Q = \frac{0.9375 - 0.6950}{1 - 0.6950} = \frac{97}{122} \approx 0.7951.$$

Because every disagreement is a mild one-step shift rather than a Mild–Severe reversal, moving from unweighted ($\frac{163}{263} \approx 0.6198$) to linear ($\frac{119}{169} \approx 0.7041$) to quadratic ($\frac{97}{122} \approx 0.7951$) weights increases the summary substantially.{{cite:cohen1968}} (pp. 216–218)

### Your turn

Two reviewers screen $n = 80$ abstracts as Include or Exclude, yielding $a = 32$ (both Include), $b = 8$ (Rater 1 Include, Rater 2 Exclude), $c = 4$ (Rater 1 Exclude, Rater 2 Include), and $d = 36$ (both Exclude).

1. Compute the observed agreement $p_o$, row and column marginals, and chance agreement $p_e$.
2. Compute unweighted Cohen's $\hat{\kappa}$.
3. Compute the marginal-constrained upper bound $\kappa_{\max}$.

::: {.callout-tip collapse="true" title="Answer"}

1. Here $p_o = (32 + 36)/80 = 68/80 = \frac{17}{20} = 0.85$. Row marginals are $(40/80, 40/80) = (0.50, 0.50)$ and column marginals are $(36/80, 44/80) = (0.45, 0.55)$, giving $p_e = 0.50(0.45) + 0.50(0.55) = \frac{1}{2} = 0.50$.
2. Unweighted kappa is $\hat{\kappa} = \frac{0.85 - 0.50}{1 - 0.50} = \frac{0.35}{0.50} = \frac{7}{10} = 0.70$.
3. Maximum attainable agreement for these marginals is $p_{o,\max} = \min(0.50, 0.45) + \min(0.50, 0.55) = 0.45 + 0.50 = 0.95$, so $\kappa_{\max} = \frac{0.95 - 0.50}{1 - 0.50} = \frac{0.45}{0.50} = \frac{9}{10} = 0.90$.

:::

## Common misconceptions

### Interpreting low kappa as poor agreement when prevalence is extreme (Feinstein–Cicchetti Paradox 1)

Suppose $n = 100$ subjects are rated with counts $a = 90$, $b = 4$, $c = 5$, $d = 1$. The raters agree on $91\%$ of cases ($p_o = 0.91$), yet the high prevalence drives chance agreement to $p_e = (0.94)(0.95) + (0.06)(0.05) = 0.8960$, collapsing kappa to $\hat{\kappa} = \frac{0.014}{0.104} = \frac{7}{52} \approx 0.1346$ ("slight" on the Landis–Koch scale).{{cite:feinstein_cicchetti1990}} (pp. 543–546) Comparing raw $\hat{\kappa}$ across populations with different base rates therefore conflates rater reliability with prevalence.

### Assuming unbiased raters always achieve higher kappa than biased raters (Feinstein–Cicchetti Paradox 2)

Fix $n = 100$ and raw agreement $p_o = 0.70$ ($30$ total disagreements). In a symmetric table with no rater bias ($a = 45, b = 15, c = 15, d = 25$), both marginals are $(0.60, 0.40)$, giving $p_e = 0.52$ and $\hat{\kappa}_{\text{sym}} = \frac{0.18}{0.48} = \frac{3}{8} = 0.3750$. If all $30$ disagreements instead lie in one direction ($a = 45, b = 30, c = 0, d = 25$), row marginals $(0.75, 0.25)$ and column marginals $(0.45, 0.55)$ reduce $p_e$ to $0.4750$, *raising* kappa to $\hat{\kappa}_{\text{asym}} = \frac{0.225}{0.525} = \frac{3}{7} \approx 0.4286$.{{cite:feinstein_cicchetti1990}} (pp. 545–548) Severe marginal disagreement (which [McNemar's test](mcnemar-s-test.qmd) flags immediately) lowers $p_e$ and paradoxically boosts $\hat{\kappa}$.

### Treating a significant test of $H_0: \kappa = 0$ as proof of adequate reliability

Testing $H_0: \kappa = 0$ asks only whether raters agree better than random guessing, which is a far weaker bar than clinical or scientific adequacy. In large samples, a trivial $\hat{\kappa} = 0.15$ easily yields $p < 0.001$; confidence intervals around $\hat{\kappa}$ (and inspection of off-diagonal cells) are far more informative than null-hypothesis $p$-values.{{cite:fleiss_cohen_everitt1969}} (pp. 325–326)

### Comparing weighted kappa across different weight matrices or category counts

As the worked example demonstrates, the same $3 \times 3$ table yields $\hat{\kappa} = 0.6198$, $\hat{\kappa}_L = 0.7041$, and $\hat{\kappa}_Q = 0.7951$. Collapsing or splitting categories also alters both $p_o$ and $p_e$. Kappa values are comparable only when computed on identical category schemes, identical weight matrices, and similar base rates.

## Assumptions and limits

1. **Two fixed raters and paired subjects.** Cohen's $\kappa$ applies to exactly two raters evaluating the same $n$ subjects independently. Studies with three or more raters require multi-rater extensions such as Fleiss's kappa (for unlabelled raters) or Krippendorff's alpha (which also handles missing data and arbitrary measurement scales).
2. **Mutually exclusive, exhaustive categories.** Every subject must receive exactly one category from each rater; multi-label ratings violate the multinomial cell model.
3. **Independent subjects and independent rating processes.** Asymptotic standard errors assume subjects are sampled independently and raters do not confer.{{cite:fleiss_cohen_everitt1969}} (p. 323)
4. **No separation of prevalence, bias, and agreement.** Because a single scalar collapses diagonal and off-diagonal structure, reporting the full $k \times k$ table, observed positive/negative agreement, or a test of marginal homogeneity ([McNemar's test](mcnemar-s-test.qmd) in $2 \times 2$ tables) alongside $\hat{\kappa}$ prevents misinterpretation.{{cite:feinstein_cicchetti1990}} (pp. 547–549)

## Connections

- [Contingency tables](contingency-tables.qmd) — the $k \times k$ cross-classification of two raters' assignments from which $p_o$ and $p_e$ are computed.
- [Phi coefficient and Cramér's V](phi-coefficient-and-cramer-s-v.qmd) — association measures for contingency tables; in $2 \times 2$ tables, $|\kappa| \le |\phi|$ with equality if and only if both raters have identical marginals.
- [McNemar's test](mcnemar-s-test.qmd) — tests marginal homogeneity ($p_{1+} = p_{+1}$) in paired $2 \times 2$ tables, diagnosing systematic rater bias that Cohen's $\kappa$ alone can mask.
- [Chi-squared test of independence](chi-squared-test-of-independence.qmd) — tests independence ($\pi_{ij} = \pi_{i+}\pi_{+j}$) rather than chance-corrected diagonal agreement.
- [Kendall's tau](kendall-s-tau.qmd) — measures monotone rank association rather than exact category agreement on ordinal scales.

## Check yourself

1. Two observers classify $n = 200$ items with observed agreement $p_o = 0.85$ and chance agreement $p_e = 0.50$. Compute $\hat{\kappa}$, and explain what a negative value $\hat{\kappa} < 0$ indicates.

::: {.callout-tip collapse="true" title="Answer"}

Here $\hat{\kappa} = \frac{0.85 - 0.50}{1 - 0.50} = \frac{0.35}{0.50} = \frac{7}{10} = 0.70$. A negative value $\hat{\kappa} < 0$ occurs whenever $p_o < p_e$, meaning the two observers agree less frequently than would be expected if they classified items independently with the same marginal category frequencies.

:::

2. A $2 \times 2$ agreement table has row marginals $(0.40, 0.60)$ and column marginals $(0.70, 0.30)$. Compute the maximum attainable unweighted kappa $\kappa_{\max}$.

::: {.callout-tip collapse="true" title="Answer"}

The maximum possible diagonal probability is $p_{o,\max} = \min(0.40, 0.70) + \min(0.60, 0.30) = 0.40 + 0.30 = 0.70$, and chance agreement is $p_e = (0.40)(0.70) + (0.60)(0.30) = 0.28 + 0.18 = 0.46$. Therefore $\kappa_{\max} = \frac{0.70 - 0.46}{1 - 0.46} = \frac{0.24}{0.54} = \frac{4}{9} \approx 0.4444$.

:::

3. Explain why two pairs of raters who both achieve $90\%$ raw agreement can obtain $\hat{\kappa} = 0.80$ in one study and $\hat{\kappa} = \frac{4}{9} \approx 0.4444$ in another, and what should be reported alongside $\hat{\kappa}$ to prevent misinterpretation.

::: {.callout-tip collapse="true" title="Answer"}

Chance agreement $p_e = \sum_i p_{i+}p_{+i}$ increases sharply as category prevalence moves away from uniformity: with balanced $50/50$ marginals, $p_e = 0.50$ and $p_o = 0.90$ gives $\hat{\kappa} = 0.80$, whereas with $10/90$ marginals, $p_e = 0.82$ and the same $p_o = 0.90$ gives $\hat{\kappa} = 0.08/0.18 = \frac{4}{9} \approx 0.4444$. Reporting the full agreement table (or category marginals, $p_o$, and $\kappa_{\max}$) alongside $\hat{\kappa}$ separates genuine rater reliability from prevalence and marginal bias.

:::

## History

Jacob Cohen introduced unweighted $\kappa$ in *Educational and Psychological Measurement* in 1960 as a chance-corrected coefficient of nominal-scale agreement for clinical and psychological classification, improving upon Scott's $\pi$ by allowing each rater to retain a distinct marginal distribution.{{cite:cohen1960}} (pp. 37–46) Cohen extended the framework to weighted kappa $\kappa_w$ in *Psychological Bulletin* in 1968 to accommodate ordered scales and unequal disagreement costs.{{cite:cohen1968}} (pp. 213–220)

In 1969, Joseph L. Fleiss, Jacob Cohen, and Brian S. Everitt published the corrected large-sample asymptotic standard errors for both unweighted and weighted kappa in *Psychological Bulletin*, replacing earlier inconsistent fixed-marginal formulas.{{cite:fleiss_cohen_everitt1969}} (pp. 323–327) J. Richard Landis and Gary G. Koch subsequently embedded kappa-type statistics in a general weighted-least-squares framework for categorical observer agreement in *Biometrics* in 1977 and introduced their widely cited benchmark labels,{{cite:landis_koch1977}} (pp. 159–174) while Alvan R. Feinstein and Domenic V. Cicchetti systematised the prevalence and marginal-asymmetry paradoxes in *Journal of Clinical Epidemiology* in 1990.{{cite:feinstein_cicchetti1990}} (pp. 543–549)
