## Lead context

In [contingency tables](contingency-tables.qmd) of nominal categorical variables, Pearson's chi-squared statistic grows linearly with total sample size and therefore cannot by itself measure the strength of association.{{cite:agresti2002}} (Ch. 2, §2.2, pp. 43–46){{cite:cohen1988}} (Ch. 7, §7.2, pp. 215–227) The phi coefficient and Cramér's V rescale the chi-squared statistic by sample size and table dimensions to produce bounded, dimensionless measures of nominal association.

For a two-by-two table, the signed phi coefficient equals the ordinary [Pearson sample correlation](sample-correlation-coefficient.qmd) between the two binary indicator variables, taking values between minus one and plus one and satisfying the exact identity that Pearson's chi-squared statistic equals sample size times phi squared.{{cite:yule1912}} (pp. 596–601){{cite:agresti2002}} (Ch. 3, §3.2, pp. 80–82) For a general rectangular contingency table, Cramér's V normalises the mean-square contingency by the smaller of the row and column degrees of freedom so that the index remains between zero and one, reducing to the absolute value of phi in the two-by-two case.{{cite:bergsma2013}} (§1, pp. 323–324)

Two structural limitations govern interpretation in practice. First, whenever row and column marginal distributions differ in a two-by-two table, the attainable upper bound on phi falls strictly below one, so a modest raw value can represent the strongest association permitted by the marginals.{{cite:davenport_elsanhurry1991}} (pp. 821–826) Second, because the plug-in sample Cramér's V is positively biased under independence — especially in large tables with moderate sample sizes — Wicher Bergsma's bias-corrected estimator is preferred when comparing association strength across tables of different sizes.{{cite:bergsma2013}} (§§2–3, pp. 324–327)

## Motivating example — Why $X^2$ alone cannot measure association strength

Suppose a diagnostic screen (positive or negative) is cross-tabulated against disease status (present or absent) in three studies, yielding three $2 \times 2$ tables:

- **Table A ($n = 100$, balanced marginals):** $a = 35$, $b = 15$, $c = 15$, $d = 35$. All four expected counts under independence are $25$, so Pearson's statistic is $X^2 = 4 \times \frac{10^2}{25} = 16$. The phi coefficient is $\phi = \frac{35(35) - 15(15)}{\sqrt{50 \cdot 50 \cdot 50 \cdot 50}} = \frac{1000}{2500} = \frac{2}{5} = 0.40$, and $V = |\phi| = 0.40$.
- **Table B ($n = 1000$, identical cell proportions scaled tenfold):** $a = 350$, $b = 150$, $c = 150$, $d = 350$. Multiplying every cell count by $10$ multiplies Pearson's statistic tenfold to $X^2 = 160$, making the $p$-value orders of magnitude smaller — yet the strength of association is unchanged, and both $\phi = 0.40$ and $V = 0.40$ remain identical to Table A.
- **Table C ($n = 100$, skewed marginals with zero false positives):** $a = 10$, $b = 0$, $c = 40$, $d = 50$. Row marginals are $(10, 90)$ and column marginals are $(50, 50)$. Every screen-positive patient has disease ($b = 0$), which is the strongest possible positive association compatible with these marginals. Yet $\phi = \frac{10(50) - 0(40)}{\sqrt{10 \cdot 90 \cdot 50 \cdot 50}} = \frac{500}{1500} = \frac{1}{3} \approx 0.3333$ (with $X^2 = n\phi^2 = 100/9 \approx 11.1111$) is *smaller* than Table A's $0.40$ because the unequal marginals cap phi at $\phi_{\max} = \sqrt{\frac{10 \cdot 50}{90 \cdot 50}} = \frac{1}{3}$.{{cite:davenport_elsanhurry1991}} (pp. 821–823)

| Study | Counts $(a, b, c, d)$ | $n$ | Pearson $X^2$ | Signed $\phi$ | Cramér's $V$ | Marginal bound $\phi_{\max}$ |
|---|---|---:|---:|---:|---:|---:|
| Table A | $(35, 15, 15, 35)$ | $100$ | $16.0000$ | $0.4000$ | $0.4000$ | $1.0000$ |
| Table B | $(350, 150, 150, 350)$ | $1000$ | $160.0000$ | $0.4000$ | $0.4000$ | $1.0000$ |
| Table C | $(10, 0, 40, 50)$ | $100$ | $11.1111$ | $0.3333$ | $0.3333$ | $0.3333$ |

Tables A and B show why $X^2$ conflates effect size with sample size; Table C shows why even a normalised index such as $\phi$ must be read alongside its marginal constraints rather than on an unrestricted $[-1, 1]$ scale.

## Intuition

Consider an $r \times c$ contingency table with joint cell probabilities $\pi_{ij}$ and marginal probabilities $\pi_{i+} = \sum_{j=1}^c \pi_{ij} > 0$, $\pi_{+j} = \sum_{i=1}^r \pi_{ij} > 0$. Under statistical independence, $\pi_{ij} = \pi_{i+}\pi_{+j}$ for every cell. The **mean-square contingency** (called *inertia* in correspondence analysis) aggregates the relative squared departures from independence:{{cite:bergsma2013}} (§1, p. 323)

$$\phi^2 = \sum_{i=1}^r \sum_{j=1}^c \frac{(\pi_{ij} - \pi_{i+}\pi_{+j})^2}{\pi_{i+}\pi_{+j}} = \sum_{i=1}^r \sum_{j=1}^c \frac{\pi_{ij}^2}{\pi_{i+}\pi_{+j}} - 1.$$

In a sample of size $n$ with observed cell counts $n_{ij}$ and empirical proportions $p_{ij} = n_{ij}/n$, replacing $\pi_{ij}$ by $p_{ij}$ gives $\hat{\phi}^2 = X^2 / n$, where $X^2$ is [Pearson's chi-squared statistic](pearson-statistic.qmd). Dividing $X^2$ by $n$ removes sample-size growth, but $\phi^2$ still grows with table size: if an $r \times c$ table with $r \le c$ concentrates all probability mass on $r$ disjoint cells (one per row), then $\sum_j \pi_{ij}^2 / (\pi_{i+}\pi_{+j}) = \sum_i \pi_{i+}/\pi_{i+} = r$ when columns are also partitioned cleanly across rows, giving $\phi^2 \le r - 1 = \min(r - 1, c - 1)$. Dividing $\phi^2$ by $\min(r - 1, c - 1)$ and taking the square root maps the entire range onto $[0, 1]$ regardless of table shape.{{cite:bergsma2013}} (§1, p. 323)

## Definition

### Signed phi coefficient for $2 \times 2$ tables

For a $2 \times 2$ table with cell counts $a = n_{11}$, $b = n_{12}$, $c = n_{21}$, $d = n_{22}$, positive marginal totals $R_1 = a + b$, $R_2 = c + d$, $C_1 = a + c$, $C_2 = b + d$, and total $n = a + b + c + d$, the **phi coefficient** is{{cite:yule1912}} (pp. 596–598){{cite:agresti2002}} (Ch. 3, §3.2, p. 80)

$$\phi = \frac{ad - bc}{\sqrt{R_1 R_2 C_1 C_2}} = \frac{ad - bc}{\sqrt{(a+b)(c+d)(a+c)(b+d)}}.$$

Its sign reflects whether counts concentrate on the main diagonal ($ad > bc$, $\phi > 0$) or the off-diagonal ($ad < bc$, $\phi < 0$), and reversing either row or column order negates $\phi$. When $r = c = 2$, Pearson's statistic satisfies $X^2 = n\phi^2$ identically, so $|\phi| = \sqrt{X^2 / n}$.

### Cramér's $V$ and Tschuprow's $T$ for $r \times c$ tables

For an $r \times c$ contingency table with $r, c \ge 2$ and positive marginals, the population and plug-in sample **Cramér's $V$** are defined by{{cite:bergsma2013}} (§1, pp. 323–324)

$$V = \sqrt{\frac{\phi^2}{\min(r - 1,\, c - 1)}}, \qquad \hat{V} = \sqrt{\frac{\hat{\phi}^2}{\min(r - 1,\, c - 1)}} = \sqrt{\frac{X^2}{n\min(r - 1,\, c - 1)}}.$$

A closely related normalisation is **Tschuprow's $T$**, which replaces the minimum $\min(r - 1, c - 1)$ by the geometric mean $\sqrt{(r - 1)(c - 1)}$:{{cite:bergsma2013}} (§1, pp. 323–324)

$$T = \sqrt{\frac{\phi^2}{\sqrt{(r - 1)(c - 1)}}}, \qquad \hat{T} = \sqrt{\frac{X^2}{n\sqrt{(r - 1)(c - 1)}}}.$$

For square tables ($r = c$), $V = T$ identically, and for $2 \times 2$ tables, $V = T = |\phi|$. For rectangular tables ($r \neq c$), $T \le V$ strictly whenever $\phi^2 > 0$, because $T$ can reach $1$ only when $r = c$, whereas $V$ attains $1$ whenever each level of the larger variable determines a unique level of the smaller variable.

### Bergsma's bias-corrected Cramér's $\tilde{V}$

Under exact independence in a multinomial sample of size $n > 1$, the finite-sample expectation of the empirical mean-square contingency is $\E[\hat{\phi}^2] = \frac{(r - 1)(c - 1)}{n - 1} > 0$, which inflates $\hat{V}$ upward in small samples or large tables.{{cite:bergsma2013}} (§2, eq. 1, pp. 324–325) Wicher Bergsma proposed subtracting this exact independence bias and rescaling the effective table dimensions:{{cite:bergsma2013}} (§2, pp. 324–325)

$$\tilde{\phi}_+^2 = \max\!\left(0,\, \hat{\phi}^2 - \frac{(r - 1)(c - 1)}{n - 1}\right), \qquad \tilde{r} = r - \frac{(r - 1)^2}{n - 1}, \qquad \tilde{c} = c - \frac{(c - 1)^2}{n - 1},$$

$$\tilde{V} = \sqrt{\frac{\tilde{\phi}_+^2}{\min(\tilde{r} - 1,\, \tilde{c} - 1)}}.$$

Shrinking both the numerator and the effective dimensions $\tilde{r} - 1$ and $\tilde{c} - 1$ ensures that $\tilde{V}$ retains the exact boundary property: whenever $\hat{V} = 1$ in a square table ($\hat{\phi}^2 = r - 1$), $\tilde{\phi}_+^2 = (r - 1) - \frac{(r-1)^2}{n-1} = \tilde{r} - 1$, so $\tilde{V} = 1$ identically, while substantially lowering root mean squared error under both independence and moderate dependence.{{cite:bergsma2013}} (§§2–3, pp. 325–327)

## Properties — Equivalence to Pearson's $r$, sharp bounds, and effect-size scaling

### Exact equivalence between $\phi$ and Pearson's correlation for binary indicators

Let $(X_1, Y_1), \dots, (X_n, Y_n) \in \{0, 1\}^2$ be paired binary observations with cell counts $a = \sum X_k Y_k$, $b = \sum X_k(1 - Y_k)$, $c = \sum (1 - X_k) Y_k$, and $d = \sum (1 - X_k)(1 - Y_k)$. Then $\bar{X} = R_1 / n$, $\bar{Y} = C_1 / n$, $\sum (X_k - \bar{X})^2 = n \bar{X}(1 - \bar{X}) = R_1 R_2 / n$, $\sum (Y_k - \bar{Y})^2 = C_1 C_2 / n$, and

$$\sum_{k=1}^n (X_k - \bar{X})(Y_k - \bar{Y}) = a - n\left(\frac{R_1}{n}\right)\left(\frac{C_1}{n}\right) = \frac{a(a+b+c+d) - (a+b)(a+c)}{n} = \frac{ad - bc}{n}.$$

Dividing the numerator by $\sqrt{(R_1 R_2 / n)(C_1 C_2 / n)}$ cancels the factor $1/n$ and yields $r_{XY} = \frac{ad - bc}{\sqrt{R_1 R_2 C_1 C_2}} = \phi$ identically.{{cite:yule1912}} (pp. 596–598) Consequently, $\phi^2 = r_{XY}^2$ equals the coefficient of determination from regressing $Y$ on $X$ (or $X$ on $Y$) by ordinary least squares.

### Proof of the upper bound $0 \le V \le 1$

By symmetry, assume $r \le c$. Because $\pi_{ij} \ge 0$ and $\sum_{j=1}^c \pi_{ij} = \pi_{i+}$, every cell satisfies $\pi_{ij} \le \pi_{+j}$, so

$$\sum_{i=1}^r \sum_{j=1}^c \frac{\pi_{ij}^2}{\pi_{i+}\pi_{+j}} \le \sum_{i=1}^r \sum_{j=1}^c \frac{\pi_{ij}\,\pi_{+j}}{\pi_{i+}\pi_{+j}} = \sum_{i=1}^r \frac{1}{\pi_{i+}}\sum_{j=1}^c \pi_{ij} = \sum_{i=1}^r 1 = r.$$

Subtracting $1$ gives $0 \le \phi^2 \le r - 1 = \min(r - 1, c - 1)$, and therefore $0 \le V \le 1$. Equality $V = 0$ holds if and only if $\pi_{ij} = \pi_{i+}\pi_{+j}$ for all $(i, j)$ (exact independence); equality $V = 1$ holds if and only if each column $j$ has at most one nonzero cell ($\pi_{ij} \in \{0, \pi_{+j}\}$), meaning that the row category is a deterministic function of the column category.{{cite:bergsma2013}} (§1, p. 323)

### Marginal-dependent upper bound $\phi_{\max}$ in $2 \times 2$ tables

In a $2 \times 2$ table with fixed marginal probabilities $p_1 = R_1/n$ and $q_1 = C_1/n$ (without loss of generality assuming $p_1 \le q_1$ and $p_1 + q_1 \le 1$), the maximum possible value of $p_{11}$ is $\min(p_1, q_1) = p_1$ (forcing $b = 0$). Substituting $p_{11} = p_1$ into $\phi = \frac{p_{11} - p_1 q_1}{\sqrt{p_1(1-p_1)q_1(1-q_1)}}$ gives the exact attainable upper bound:{{cite:davenport_elsanhurry1991}} (pp. 821–823)

$$\phi_{\max} = \sqrt{\frac{p_1(1 - q_1)}{(1 - p_1)q_1}} \le 1,$$

with equality $\phi_{\max} = 1$ if and only if $p_1 = q_1$ (matching marginals). Likewise, the minimum attainable value $\phi_{\min} = -\sqrt{\frac{p_1 q_1}{(1 - p_1)(1 - q_1)}}$ reaches $-1$ only when $p_1 + q_1 = 1$. Reporting $\phi / \phi_{\max}$ alongside $\phi$ separates genuine independence from marginal mismatch, though Davenport and El-Sanhurry caution that $\phi / \phi_{\max}$ is asymmetric and has different sampling properties from $\phi$.{{cite:davenport_elsanhurry1991}} (pp. 824–827)

### Cohen's effect-size bands (heuristic, dimension-dependent)

Jacob Cohen defined the chi-squared effect-size index $w = \sqrt{\phi^2}$ with conventional small ($0.10$), medium ($0.30$), and large ($0.50$) benchmarks for $2 \times 2$ tables.{{cite:cohen1988}} (Ch. 7, §7.2, pp. 221–227) Because $V = w / \sqrt{\nu^*}$ where $\nu^* = \min(r - 1, c - 1)$, converting Cohen's $w$ conventions to Cramér's $V$ divides each threshold by $\sqrt{\nu^*}$:

| $\nu^* = \min(r - 1, c - 1)$ | Small ($w = 0.10$) | Medium ($w = 0.30$) | Large ($w = 0.50$) |
|---:|---:|---:|---:|
| $1$ (e.g. $2 \times 2$) | $0.10$ | $0.30$ | $0.50$ |
| $2$ (e.g. $3 \times 3$, $3 \times 4$) | $0.07$ | $0.21$ | $0.35$ |
| $3$ (e.g. $4 \times 4$) | $0.06$ | $0.17$ | $0.29$ |
| $4$ (e.g. $5 \times 5$) | $0.05$ | $0.15$ | $0.25$ |

These thresholds are strictly heuristic conventions intended as rough anchors when domain-specific effect sizes are absent, not universal cutoffs.{{cite:cohen1988}} (Ch. 7, §7.2, pp. 224–227)

## Worked example — Comparing $\hat{V}$, $\hat{T}$, and Bergsma's $\tilde{V}$ on a $3 \times 4$ table

Suppose $n = 120$ respondents are cross-classified by $r = 3$ job sectors and $c = 4$ preferred work arrangements, with uniform row totals $40$ and uniform column totals $30$:

| Sector | Col 1 | Col 2 | Col 3 | Col 4 | Row total |
|---|---:|---:|---:|---:|---:|
| Row 1 | $20$ | $10$ | $5$ | $5$ | $40$ |
| Row 2 | $5$ | $15$ | $15$ | $5$ | $40$ |
| Row 3 | $5$ | $5$ | $10$ | $20$ | $40$ |
| **Col total** | **$30$** | **$30$** | **$30$** | **$30$** | **$120$** |

### 1. Pearson's $X^2$, plug-in $\hat{V}$, and Tschuprow's $\hat{T}$

Every cell has expected count $E_{ij} = \frac{40 \times 30}{120} = 10$. Summing $(n_{ij} - 10)^2 / 10$ across rows gives:

- Row 1: $(10^2 + 0^2 + (-5)^2 + (-5)^2)/10 = 150/10 = 15$.
- Row 2: $((-5)^2 + 5^2 + 5^2 + (-5)^2)/10 = 100/10 = 10$.
- Row 3: $((-5)^2 + (-5)^2 + 0^2 + 10^2)/10 = 150/10 = 15$.

Thus $X^2 = 15 + 10 + 15 = 40$ on $(3 - 1)(4 - 1) = 6$ degrees of freedom, and the empirical mean-square contingency is $\hat{\phi}^2 = 40 / 120 = 1/3 \approx 0.3333$. With $\nu^* = \min(3 - 1, 4 - 1) = 2$:

$$\hat{V} = \sqrt{\frac{1/3}{2}} = \sqrt{\frac{1}{6}} = \frac{\sqrt{6}}{6} \approx 0.4082, \qquad \hat{T} = \sqrt{\frac{1/3}{\sqrt{6}}} = \frac{1}{\sqrt{3\sqrt{6}}} \approx 0.3689.$$

Because the table is rectangular ($3 \neq 4$), Tschuprow's $\hat{T}$ is strictly smaller than $\hat{V}$.

### 2. Bergsma's bias-corrected $\tilde{V}$

With $n - 1 = 119$ and $(r - 1)(c - 1) = 6$, the exact independence bias is $\frac{6}{119} \approx 0.0504$:

$$\tilde{\phi}_+^2 = \max\!\left(0,\, \frac{1}{3} - \frac{6}{119}\right) = \frac{119 - 18}{357} = \frac{101}{357} \approx 0.2829.$$

The effective dimension adjustments are $\tilde{r} - 1 = 2 - \frac{2^2}{119} = \frac{234}{119} \approx 1.9664$ and $\tilde{c} - 1 = 3 - \frac{3^2}{119} = \frac{348}{119} \approx 2.9244$, so $\min(\tilde{r} - 1, \tilde{c} - 1) = \frac{234}{119}$ and

$$\tilde{V} = \sqrt{\frac{101/357}{234/119}} = \sqrt{\frac{101}{702}} \approx 0.3793.$$

Removing the finite-sample bias trims the estimate from $0.4082$ down to $0.3793$ — still above Cohen's $\nu^* = 2$ large-effect anchor ($0.35$), while correcting the upward drift caused by estimating $6$ degrees of freedom from $n = 120$ observations.

### Your turn

A $2 \times 2$ clinical study of $n = 50$ patients yields cell counts $a = 15$, $b = 5$, $c = 5$, and $d = 25$.

1. Compute the row totals $(R_1, R_2)$, column totals $(C_1, C_2)$, and the signed phi coefficient $\phi$.
2. Compute Pearson's $X^2$ directly from $X^2 = n\phi^2$ and state Cramér's $V$.
3. Determine the attainable upper bound $\phi_{\max}$ for these marginals and explain why $\phi_{\max}$ takes that value.

::: {.callout-tip collapse="true" title="Answer"}

1. Here $R_1 = 15 + 5 = 20$, $R_2 = 5 + 25 = 30$, $C_1 = 15 + 5 = 20$, and $C_2 = 5 + 25 = 30$. Thus $ad - bc = 15(25) - 5(5) = 375 - 25 = 350$ and $\sqrt{R_1 R_2 C_1 C_2} = \sqrt{20 \cdot 30 \cdot 20 \cdot 30} = 600$, giving $\phi = \frac{350}{600} = \frac{7}{12} \approx 0.5833$.
2. Using $X^2 = n\phi^2$ gives $X^2 = 50 \times \left(\frac{7}{12}\right)^2 = 50 \times \frac{49}{144} = \frac{1225}{72} \approx 17.0139$. Because this is a $2 \times 2$ table ($\min(r - 1, c - 1) = 1$), Cramér's $V = |\phi| = \frac{7}{12} \approx 0.5833$.
3. Since the row marginal proportion $p_1 = 20/50 = 0.40$ equals the column marginal proportion $q_1 = 20/50 = 0.40$, $\phi_{\max} = \sqrt{\frac{0.40(0.60)}{0.60(0.40)}} = 1$. Matching marginals allow all off-diagonal cells to vanish simultaneously, so the full upper bound $+1$ is attainable.

:::

## Common misconceptions

### Equating a tiny chi-squared $p$-value with a large Cramér's $V$

Because $X^2 = n\min(r - 1, c - 1)\hat{V}^2$, any tiny nonzero population association produces an arbitrarily large $X^2$ and arbitrarily small $p$-value once $n$ is large enough.{{cite:agresti2002}} (Ch. 3, §3.2, p. 81) In a $2 \times 2$ table with $n = 10{,}000$ and $\phi = 0.05$, $X^2 = 10{,}000 \times 0.0025 = 25$ ($p < 10^{-6}$), yet the shared variance $\phi^2 = 0.0025$ is only a quarter of one percent. Significance tests establish whether association is distinguishable from zero; $\phi$ and $V$ quantify its magnitude.

### Assuming $\phi$ can always reach $\pm 1$ regardless of marginal distributions

In a $2 \times 2$ table with unequal marginals, perfect diagonal concentration is algebraically impossible: in Table C above ($p_1 = 0.10$, $q_1 = 0.50$), the strongest possible positive association has $b = 0$ and $\phi = \phi_{\max} = 1/3 \approx 0.3333$.{{cite:davenport_elsanhurry1991}} (pp. 821–823) Comparing $\phi$ across two studies with sharply different base rates (for instance, a $10\%$ vs. $50\%$ prevalence cohort) therefore mixes genuine association differences with marginal-distribution differences.

### Comparing uncorrected $\hat{V}$ across large or sparse tables without bias adjustment

Because $\E[\hat{\phi}^2] = \frac{(r - 1)(c - 1)}{n - 1}$ under independence, naive $\hat{V}$ is systematically inflated whenever $(r - 1)(c - 1)$ is not negligible relative to $n$.{{cite:bergsma2013}} (§1–2, pp. 323–325) On a $5 \times 5$ table ($r = c = 5$) with $n = 50$ independent observations (true $V = 0$), $\E[\hat{\phi}^2] = \frac{16}{49} \approx 0.3265$, so the root mean squared plug-in value is $\sqrt{\E[\hat{V}^2]} = \sqrt{\frac{16/49}{4}} = \frac{2}{7} \approx 0.2857$ — exceeding Cohen's $\nu^* = 4$ *large*-effect threshold ($0.25$) purely from finite-sample noise. Bergsma's $\tilde{V}$ removes this inflation.

### Treating $\phi$ or $V$ as invariant under case-control sampling

Unlike the [odds ratio](odds-ratio.qmd) $\text{OR} = ad/(bc)$, which is invariant to multiplying either row or column by a positive constant, $\phi$ and $V$ depend on the marginal sampling ratios.{{cite:yule1912}} (pp. 587–592){{cite:agresti2002}} (Ch. 2, §2.2.3, pp. 44–46) In Table A ($a=35, b=15, c=15, d=35$, $\text{OR} = 49/9 \approx 5.4444$, $\phi = 0.40$), quadrupling the first row to $(140, 60, 15, 35)$ leaves $\text{OR} = 49/9$ completely unchanged while dropping $\phi$ from $0.40$ to $\frac{4900 - 900}{\sqrt{200 \cdot 50 \cdot 155 \cdot 95}} = \frac{4000}{100\sqrt{14725}} = \frac{8}{\sqrt{589}} \approx 0.3296$. For retrospective case-control designs where case-to-control ratios are fixed by the investigator, the odds ratio should be reported instead of $\phi$.

## Assumptions and limits

1. **Nominal (unordered) scale only.** Both $\phi^2$ and $V$ are completely invariant to permuting rows or columns. When categories are ordered, they discard order information and have lower sensitivity to monotone trends than ordinal measures such as [Kendall's tau](kendall-s-tau.qmd), Goodman–Kruskal $\gamma$, or Spearman's rank correlation.{{cite:agresti2002}} (Ch. 2, §2.2, pp. 54–57)
2. **Independent observations.** The identity $\E[\hat{\phi}^2] = \frac{(r - 1)(c - 1)}{n - 1}$ and standard chi-squared inference assume independent multinomial sampling across cells. Paired binary designs (where the same subjects are measured twice) require [McNemar's test](mcnemar-s-test.qmd) or paired agreement measures rather than $\phi$ or $V$.
3. **No direction for tables larger than $2 \times 2$.** Because $V \ge 0$ is a square root, it summarises overall departure from independence without indicating which cells drive the association; inspecting [Pearson residuals](pearson-residual.qmd) is necessary to interpret *where* the association lies.
4. **Sensitivity to table collapsing and sparse cells.** Merging or splitting categories changes $\min(r - 1, c - 1)$ and alters $V$, and very sparse tables ($n$ small relative to $rc$) suffer high sampling variance even after Bergsma's bias correction.{{cite:bergsma2013}} (§3, pp. 325–327)

## Connections

- [Chi-squared test of independence](chi-squared-test-of-independence.qmd) and [Pearson statistic](pearson-statistic.qmd) — the test statistic $X^2$ whose normalisation $V = \sqrt{X^2 / (n\min(r - 1, c - 1))}$ yields Cramér's $V$.
- [Contingency tables](contingency-tables.qmd) and [observed and expected counts](observed-and-expected-counts.qmd) — the cross-tabulation structure and expected counts $E_{ij} = R_i C_j / n$ entering $\hat{\phi}^2$.
- [Sample correlation coefficient](sample-correlation-coefficient.qmd) — the general linear correlation $r$, which coincides identically with signed $\phi$ on binary $\{0, 1\}$ indicators.
- [Odds ratio](odds-ratio.qmd) — the $2 \times 2$ association measure invariant to row/column rescaling and case-control sampling, where $\phi$ fails invariance.
- [Kendall's tau](kendall-s-tau.qmd) — a rank-based association measure appropriate when categories are ordered rather than nominal.
- [McNemar's test](mcnemar-s-test.qmd) — the appropriate test for paired $2 \times 2$ binary outcomes where independent-sample $\phi$ does not apply.

## Check yourself

1. A $2 \times 2$ table has $n = 200$ observations and Pearson chi-squared statistic $X^2 = 18$. Compute $|\phi|$ and Cramér's $V$, and explain what additional information is needed to determine the sign of $\phi$.

::: {.callout-tip collapse="true" title="Answer"}

For a $2 \times 2$ table, $\min(r - 1, c - 1) = 1$, so $|\phi| = V = \sqrt{X^2 / n} = \sqrt{18 / 200} = \sqrt{9 / 100} = \frac{3}{10} = 0.30$. Because $X^2$ depends only on $(ad - bc)^2$, it discards the sign of $ad - bc$; one must inspect the cell counts (specifically whether $ad > bc$ or $ad < bc$ under the chosen category ordering) to determine whether $\phi = +0.30$ or $\phi = -0.30$.

:::

2. A $4 \times 4$ contingency table has $n = 60$ observations and $X^2 = 15$. Compute the plug-in Cramér's $\hat{V}$ and Bergsma's bias-corrected $\tilde{V}$.

::: {.callout-tip collapse="true" title="Answer"}

Here $r = c = 4$, so $\min(r - 1, c - 1) = 3$, $(r - 1)(c - 1) = 9$, and $n - 1 = 59$. The empirical mean-square contingency is $\hat{\phi}^2 = 15 / 60 = 1/4 = 0.25$, giving plug-in $\hat{V} = \sqrt{\frac{1/4}{3}} = \sqrt{\frac{1}{12}} = \frac{\sqrt{3}}{6} \approx 0.2887$. For Bergsma's correction, $\tilde{\phi}_+^2 = \max\!\left(0,\, \frac{1}{4} - \frac{9}{59}\right) = \frac{59 - 36}{236} = \frac{23}{236} \approx 0.0975$, and $\tilde{r} - 1 = \tilde{c} - 1 = 3 - \frac{9}{59} = \frac{168}{59} \approx 2.8475$. Therefore $\tilde{V} = \sqrt{\frac{23/236}{168/59}} = \sqrt{\frac{23}{672}} \approx 0.1850$, showing that over a third of the plug-in $\hat{V}$ was finite-sample upward bias.

:::

3. Explain why Cramér's $V$ can equal $1$ on a $2 \times 4$ contingency table whereas Tschuprow's $T$ cannot.

::: {.callout-tip collapse="true" title="Answer"}

For a $2 \times 4$ table, the maximum possible mean-square contingency is $\phi^2 = \min(2 - 1, 4 - 1) = 1$, which is achieved whenever each of the four columns has positive probability in only one of the two rows (for example, columns 1–2 fall strictly in row 1 and columns 3–4 fall strictly in row 2). Cramér's $V$ divides $\phi^2$ by $\min(r - 1, c - 1) = 1$, so $V = \sqrt{1/1} = 1$. Tschuprow's $T$ instead divides $\phi^2$ by $\sqrt{(r - 1)(c - 1)} = \sqrt{3}$, capping $T$ at $3^{-1/4} \approx 0.7598 < 1$ on any $2 \times 4$ table.

:::

## History

Measures of association for $2 \times 2$ tables sparked one of the fiercest early debates in mathematical statistics between Karl Pearson and his former student G. Udny Yule. Pearson derived the *mean-square contingency* $\phi^2 = X^2/n$ in 1904 alongside his contingency coefficient $C = \sqrt{\phi^2 / (1 + \phi^2)}$, while Yule systematically analysed the $2 \times 2$ product-moment coefficient $\phi$ in *Journal of the Royal Statistical Society* in 1912, contrasting its marginal dependence with his own margin-invariant indices $Q$ and $Y$.{{cite:yule1912}} (pp. 579–605)

In 1925, Alexander A. Tschuprow proposed normalising $\phi^2$ by $\sqrt{(r - 1)(c - 1)}$ to form $T$, and derived the exact finite-sample independence expectation $\E[\hat{\phi}^2] = \frac{(r - 1)(c - 1)}{n - 1}$.{{cite:bergsma2013}} (§§1–2, pp. 323–324) Harald Cramér introduced $V = \sqrt{\phi^2 / \min(r - 1, c - 1)}$ in *Mathematical Methods of Statistics* in 1946 so that the upper bound $1$ remains attainable on rectangular tables.{{cite:bergsma2013}} (§1, p. 323) Jacob Cohen later popularised dimension-scaled benchmarks for $w$ and $V$ in *Statistical Power Analysis for the Behavioral Sciences* in 1988,{{cite:cohen1988}} (Ch. 7, §7.2, pp. 215–227) Ernest C. Davenport and Nader A. El-Sanhurry synthesised the $\phi / \phi_{\max}$ literature in *Educational and Psychological Measurement* in 1991,{{cite:davenport_elsanhurry1991}} (pp. 821–828) and Wicher Bergsma introduced the boundary-preserving bias-corrected estimator $\tilde{V}$ in *Journal of the Korean Statistical Society* in 2013.{{cite:bergsma2013}} (pp. 323–328)
