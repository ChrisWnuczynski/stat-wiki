## Lead context

When a diagnostic assay, clinical biomarker or statistical learning model outputs a continuous or ordinal score rather than a hard binary label, converting that score into a two-class decision requires choosing a cutoff and declaring observations at or above that cutoff positive.{{cite:fawcett2006_roc}} (§§2, 4, pp. 861–863){{cite:pepe_longton_janes2009}} (§1.1, p. 1) Any single cutoff yields one two-by-two [confusion matrix](confusion-matrix.qmd), one pair of [sensitivity and specificity](sensitivity-and-specificity.qmd) values, and one overall [classification accuracy](classification-accuracy.qmd), mixing the intrinsic separation of the two score distributions with an operational threshold choice and the marginal class [base rate](base-rate.qmd).{{cite:fawcett2006_roc}} (§§4.1–4.2, pp. 863–866){{cite:james_islr2013}} (Ch. 4, §4.4.2, pp. 147–148)

A **receiver operating characteristic (ROC) curve** separates intrinsic discriminatory capacity from threshold selection by sweeping the cutoff across the entire real line and plotting sensitivity (the true-positive rate) on the vertical axis against one minus specificity (the false-positive rate) on the horizontal axis.{{cite:pepe_longton_janes2009}} (§1.1, p. 1){{cite:goncalves2014_roc}} (§2, eq. 2.1, pp. 4–5) Because both coordinates condition on true reference status, the population ROC curve is invariant both to strictly increasing transformations of the score scale and to shifts in marginal disease prevalence when class-conditional score distributions remain unchanged.{{cite:pepe_longton_janes2009}} (§1.1, p. 1){{cite:fawcett2006_roc}} (§4.2, pp. 864–865) Locally, the slope of a smooth ROC curve at any threshold equals the diagnostic score [likelihood ratio](likelihood-ratios-in-diagnostic-testing.qmd), linking tangent geometry on the ROC convex hull directly to [Bayes optimal](bayes-classifier.qmd) threshold selection under asymmetric [misclassification costs](classification-with-unequal-costs.qmd).{{cite:fawcett2006_roc}} (§6, eq. 1, pp. 867–868)

Reducing the curve to a single threshold-free scalar via its **area under the curve** (AUC, also called the concordance index or c-statistic) admits an exact probabilistic interpretation: for independent draws from the positive and negative classes, AUC equals the probability that the positive case outscores the negative control plus one half the probability of an exact tie.{{cite:hanley_mcneil1982}} (Results, §§I–III, pp. 30–31){{cite:pepe_longton_janes2009}} (§5.1, p. 9) Consequently, the area under the trapezoidal empirical ROC curve equals the normalised two-sample Mann–Whitney statistic from the [Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd), enabling distribution-free variance and paired-curve covariance estimation via Sen's structural components (DeLong's method).{{cite:cleves2002_roc}} (§2.1, pp. 281–283){{cite:stata_roccomp2025}} (Methods and formulas, p. 12) At the same time, rank invariance means that AUC is completely blind to probability calibration, and prevalence invariance means that an area above ninety per cent can coexist with a dismal [positive predictive value](positive-predictive-value.qmd) when screening for a rare condition.{{cite:fawcett2006_roc}} (§4.1, pp. 863–865){{cite:davis_goadrich2006}} (§1, p. 233)

## Motivating example — Threshold choice and prevalence dependence of single-cutoff metrics

Consider a continuous high-sensitivity cardiac biomarker $S$ (in $\text{ng/L}$) evaluated against an adjudicated reference diagnosis $D \in \{0, 1\}$ ($D = 1$ for myocardial injury, $D = 0$ for unaffected controls). Suppose that within each reference class the biomarker distribution is identical across two clinical settings — an emergency chest-pain unit where injury prevalence is $\pi = \mathbb{P}(D = 1) = 0.50$ and an outpatient screening cohort where prevalence is $\pi = 0.05$ — and four candidate decision cutoffs $c \in \{50, 30, 20, 10\}\text{ ng/L}$ produce the operating rates below.

| Cutoff $c$ (ng/L) | False-positive rate $\mathrm{FPR}(c)$ | Specificity $\mathrm{Sp}(c)$ | True-positive rate $\mathrm{TPR}(c)$ | Balanced accuracy ($\pi = 0.50$) | Screening accuracy ($\pi = 0.05$) | Positive predictive value $\mathrm{PPV}$ ($\pi = 0.05$) |
|---:|---:|---:|---:|---:|---:|---:|
| $50$ | $0.02 = 1/50$ | $0.98$ | $0.50 = 1/2$ | $0.7400 = 37/50$ | $0.9560 = 239/250$ | $25/44 \approx 0.5682$ |
| $30$ | $0.10 = 1/10$ | $0.90$ | $0.80 = 4/5$ | $0.8500 = 17/20$ | $0.8950 = 179/200$ | $8/27 \approx 0.2963$ |
| $20$ | $0.25 = 1/4$ | $0.75$ | $0.92 = 23/25$ | $0.8350 = 167/200$ | $0.7585 = 1517/2000$ | $92/567 \approx 0.1623$ |
| $10$ | $0.60 = 3/5$ | $0.40$ | $0.98 = 49/50$ | $0.6900 = 69/100$ | $0.4290 = 429/1000$ | $49/619 \approx 0.0792$ |

Overall [classification accuracy](classification-accuracy.qmd) at cutoff $c$ is the prevalence-weighted average $\mathrm{Acc}(c; \pi) = \pi\,\mathrm{TPR}(c) + (1 - \pi)\,\mathrm{Sp}(c)$. In the balanced chest-pain unit ($\pi = 0.50$), $c = 30\text{ ng/L}$ maximises accuracy at $0.8500$. Transporting that exact same $c = 30\text{ ng/L}$ rule to the outpatient cohort ($\pi = 0.05$) yields $\mathrm{Acc}(30; 0.05) = 0.05(0.80) + 0.95(0.90) = 0.8950$ — numerically *lower* than a trivial classifier that ignores the blood test altogether and calls every patient negative, which achieves accuracy $1 - \pi = 0.9500$.{{cite:fawcett2006_roc}} (§§1, 4.2, pp. 861, 864–865) Yet the assay has not lost its biological signal in outpatients: raising the cutoff to $c = 50\text{ ng/L}$ restores accuracy above the baseline ($0.9560 > 0.9500$) by curbing false positives in the $95\%$ unaffected majority.

Reporting only a single-threshold accuracy — or comparing two laboratories that happen to binarise the same continuous marker at $c = 50$ versus $c = 20$ — confounds the marker's intrinsic separating power with a reversible cutoff decision.{{cite:james_islr2013}} (Ch. 4, §4.4.2, pp. 147–148) Plotting the locus of pairs $(\mathrm{FPR}(c), \mathrm{TPR}(c))$ across all $c \in (-\infty, \infty)$ isolates the invariant trade-off curve shared by both clinics: $(0.02, 0.50)$, $(0.10, 0.80)$, $(0.25, 0.92)$ and $(0.60, 0.98)$ lie on a single ROC curve regardless of $\pi$, leaving deployment prevalence and error costs to select which point on that curve should govern clinical action.{{cite:fawcett2006_roc}} (§§4.2, 6, pp. 864–868)

## Intuition

### Sweeping the decision threshold across the unit square

Let higher values of a real-valued score $S$ indicate stronger evidence for the positive class ($D = 1$), and consider the family of threshold classifiers $\delta_c(S) = \mathbf{1}(S \ge c)$ indexed by $c \in [-\infty, +\infty]$.{{cite:pepe_longton_janes2009}} (§1.1, p. 1)

- As $c \to +\infty$, the acceptance region $\{S \ge c\}$ becomes empty: no negative control triggers a false alarm and no positive case is detected, anchoring the curve at the conservative lower-left corner $(0, 0)$.{{cite:fawcett2006_roc}} (§§3–4, pp. 862–863)
- Lowering $c$ from $c_{\text{high}}$ to $c_{\text{low}} < c_{\text{high}}$ expands the acceptance set because $\{S \ge c_{\text{high}}\} \subseteq \{S \ge c_{\text{low}}\}$. By monotonicity of probability, neither $\mathrm{FPR}(c) = \mathbb{P}(S \ge c \mid D = 0)$ nor $\mathrm{TPR}(c) = \mathbb{P}(S \ge c \mid D = 1)$ can decrease as $c$ falls, so $(\mathrm{FPR}(c), \mathrm{TPR}(c))$ traces a monotone non-decreasing path up and to the right through $[0, 1]^2$.{{cite:pepe_longton_janes2009}} (§1.1, p. 1)
- As $c \to -\infty$, every observation is declared positive, anchoring the liberal upper-right corner $(1, 1)$.{{cite:fawcett2006_roc}} (§§3–4, pp. 862–863)

Three geometric landmarks organise ROC space:

1. **Upper-left corner $(0, 1)$.** If every positive case strictly exceeds every negative control ($\mathbb{P}(X_1 > c^* > X_0) = 1$ for some $c^*$), then threshold $c^*$ achieves $\mathrm{FPR}(c^*) = 0$ and $\mathrm{TPR}(c^*) = 1$, rising vertically from $(0, 0)$ to $(0, 1)$ and running horizontally to $(1, 1)$ with unit area.{{cite:fawcett2006_roc}} (§3, p. 862; §4.1, Fig. 4, p. 865)
2. **Chance diagonal $v = u$.** If the score carries no information about class membership ($S \perp\!\!\!\perp D$, so $F_1 = F_0$), then $\mathrm{TPR}(c) = \mathrm{FPR}(c)$ at every threshold $c$. Equivalently, an uninformative coin that predicts positive with probability $p \in [0, 1]$ independent of the data lands at $(p, p)$ on the $45^\circ$ diagonal, enclosing area $1/2$.{{cite:fawcett2006_roc}} (§3.1, p. 863; §7, p. 868)
3. **Sub-diagonal reflection.** A point $(u, v)$ with $v < u$ performs worse than random guessing when used directly, yet reveals genuine class signal pointed in the wrong direction: negating every binary call ($\tilde{\delta} = 1 - \delta$, or replacing $S$ by $-S$) turns false positives into true negatives and true positives into false negatives, reflecting $(u, v) \mapsto (1 - u, 1 - v)$ across $(1/2, 1/2)$ into the upper-left triangle where $1 - v > 1 - u$.{{cite:fawcett2006_roc}} (§3.1, p. 863)

### Randomised thresholds and the ROC convex hull

Suppose two deterministic classifiers (or two cutoffs of the same score) achieve operating points $(u_1, v_1)$ and $(u_2, v_2)$. For any mixing weight $\lambda \in [0, 1]$, a randomised rule that independently draws $B \sim \mathrm{Bernoulli}(\lambda)$ on each new observation and applies rule $2$ when $B = 1$ and rule $1$ when $B = 0$ achieves false-positive rate $(1 - \lambda)u_1 + \lambda u_2$ and true-positive rate $(1 - \lambda)v_1 + \lambda v_2$ by linearity of conditional probability.{{cite:fawcett2006_roc}} (§10, pp. 872–873){{cite:davis_goadrich2006}} (§4, p. 237) Every chord between achievable operating points is therefore operationally attainable, and any operating point lying strictly below the upper envelope of the **ROC convex hull** is dominated by a randomised mixture of hull vertices under every linear misclassification loss.{{cite:fawcett2006_roc}} (§6, Fig. 7, pp. 867–868)

### Slope of the ROC curve as the diagnostic likelihood ratio

When the class-conditional distributions $F_0$ and $F_1$ admit positive continuous densities $f_0$ and $f_1$ on an open score interval, differentiating $\mathrm{FPR}(c) = 1 - F_0(c)$ and $\mathrm{TPR}(c) = 1 - F_1(c)$ with respect to $c$ gives $\mathrm{FPR}'(c) = -f_0(c)$ and $\mathrm{TPR}'(c) = -f_1(c)$. By the chain rule, at false-positive rate $u = 1 - F_0(c)$ (so $c = F_0^{-1}(1 - u)$), the tangent slope of the ROC curve is

$$\mathrm{ROC}'(u) = \frac{d\,\mathrm{TPR}(c)/dc}{d\,\mathrm{FPR}(c)/dc} = \frac{-f_1(c)}{-f_0(c)} = \frac{f_1(c)}{f_0(c)} = \Lambda(c).$$

That derivative is the local score-specific [diagnostic likelihood ratio](likelihood-ratios-in-diagnostic-testing.qmd) — the factor by which observing exact score $S = c$ multiplies the prior odds of $D = 1$. Whenever $\Lambda(c) = f_1(c)/f_0(c)$ is non-decreasing in $c$ (the monotone likelihood ratio property, which holds automatically when $S$ itself is a monotone function of the true posterior probability $\mathbb{P}(D = 1 \mid X)$ or likelihood ratio by the [Neyman–Pearson lemma](neyman-pearson-lemma.qmd)), lowering $c$ increases $u$ while decreasing $\Lambda(c)$. Consequently, $\mathrm{ROC}'(u)$ is non-increasing on $(0, 1)$, making the population ROC curve globally **concave** (*proper*): steepest near $(0, 0)$ where only extreme high-likelihood scores pass, and flattest near $(1, 1)$.{{cite:goncalves2014_roc}} (§3.1.1, pp. 6–7)

## Definition

### Population ROC curve (continuous, quantile and discrete forms)

Let $(S, D)$ be a pair consisting of a real-valued diagnostic score $S \in \mathbb{R}$ and a binary reference label $D \in \{0, 1\}$ with $0 < \mathbb{P}(D = 1) < 1$. Write $X_0 \sim F_0$ and $X_1 \sim F_1$ for independent random variables having the conditional [cumulative distribution functions](cumulative-distribution-function.qmd)

$$F_0(c) = \mathbb{P}(S \le c \mid D = 0), \qquad F_1(c) = \mathbb{P}(S \le c \mid D = 1), \qquad c \in \mathbb{R}.$$

For a strict threshold rule declaring positive when $S > c$, the false-positive and true-positive rates are $\mathrm{FPR}_+(c) = \mathbb{P}(X_0 > c) = 1 - F_0(c)$ and $\mathrm{TPR}_+(c) = \mathbb{P}(X_1 > c) = 1 - F_1(c)$; for the weak threshold rule $S \ge c$, replace $F_d(c)$ by its left limit $F_d(c^-) = \mathbb{P}(X_d < c)$.{{cite:pepe_longton_janes2009}} (§1.1, p. 1; §1.2, Result 1, p. 3)

When $F_0$ is continuous, $F_0(c^-) = F_0(c)$ everywhere. Defining the generalised quantile function $F_0^{-1}(p) = \inf\{x \in \mathbb{R} : F_0(x) \ge p\}$ for $p \in (0, 1)$, the **population ROC curve** is the function $\mathrm{ROC}\colon [0, 1] \to [0, 1]$ given by $\mathrm{ROC}(0) = 0$, $\mathrm{ROC}(1) = 1$, and{{cite:goncalves2014_roc}} (§2, eq. 2.1, p. 5)

$$\mathrm{ROC}(u) = 1 - F_1\!\bigl(F_0^{-1}(1 - u)\bigr), \qquad u \in (0, 1).$$

Equivalently, define the **control placement value** $U_1 = 1 - F_0(X_1) \in [0, 1]$, which records the proportion of the negative reference population whose scores exceed a randomly drawn positive case $X_1$. For continuous $F_0$, $\mathrm{ROC}(u) = \mathbb{P}(U_1 \le u)$ is simply the cumulative distribution function of $U_1$ on $[0, 1]$.{{cite:pepe_longton_janes2009}} (§1.2, Result 1, pp. 2–3)

When $F_0$ or $F_1$ has discrete point masses (atoms $c_k$ with $\Delta F_0(c_k) = \mathbb{P}(X_0 = c_k) > 0$ or $\Delta F_1(c_k) = \mathbb{P}(X_1 = c_k) > 0$, as in ordinal radiological rating scales), deterministic cutoffs jump from $(1 - F_0(c_k),\, 1 - F_1(c_k))$ at $S > c_k$ to $(1 - F_0(c_k^-),\, 1 - F_1(c_k^-))$ at $S \ge c_k$. Breaking ties at $S = c_k$ with an independent $\mathrm{Bernoulli}(\gamma)$ randomisation parameter $\gamma \in [0, 1]$ traces the straight line segment

$$\bigl(1 - F_0(c_k) + \gamma\,\Delta F_0(c_k),\; 1 - F_1(c_k) + \gamma\,\Delta F_1(c_k)\bigr), \qquad \gamma \in [0, 1],$$

yielding a continuous, non-decreasing curve from $(0, 0)$ to $(1, 1)$ for arbitrary score distributions.{{cite:fawcett2006_roc}} (§5, Fig. 6, pp. 866–867)

### Empirical ROC curve

Given independent observations $X_{1,1}, \dots, X_{1,n_1} \stackrel{\text{i.i.d.}}{\sim} F_1$ ($n_1 \ge 1$ positive cases) and $X_{0,1}, \dots, X_{0,n_0} \stackrel{\text{i.i.d.}}{\sim} F_0$ ($n_0 \ge 1$ negative controls), let $v_{(1)} > v_{(2)} > \dots > v_{(K)}$ denote the $K$ distinct score values observed in the pooled sample, and let $d_k = \sum_{i=1}^{n_1}\mathbf{1}(X_{1,i} = v_{(k)})$ and $h_k = \sum_{j=1}^{n_0}\mathbf{1}(X_{0,j} = v_{(k)})$ be the case and control counts at $v_{(k)}$. Sweeping the threshold down through the distinct values produces $K + 1$ cumulative operating vertices $(u_0, t_0) = (0, 0)$ and

$$u_k = \widehat{\mathrm{FPR}}(v_{(k)}) = \frac{1}{n_0}\sum_{\ell=1}^k h_\ell, \qquad t_k = \widehat{\mathrm{TPR}}(v_{(k)}) = \frac{1}{n_1}\sum_{\ell=1}^k d_\ell, \qquad k = 1, \dots, K,$$

terminating at $(u_K, t_K) = (1, 1)$.{{cite:fawcett2006_roc}} (§5, Algorithm 1, p. 866) Connecting consecutive vertices $(u_{k-1}, t_{k-1})$ and $(u_k, t_k)$ by straight segments defines the **trapezoidal empirical ROC curve**: when no case and control share a score ($d_k h_k = 0$ for all $k$), every segment is purely vertical ($\Delta u_k = 0, \Delta t_k = d_k/n_1$) or purely horizontal ($\Delta u_k = h_k/n_0, \Delta t_k = 0$), forming a staircase on the $n_0 \times n_1$ grid; when $d_k > 0$ cases and $h_k > 0$ controls tie at $v_{(k)}$, the diagonal chord averages over all relative orderings of the tied block rather than picking an arbitrary sort order.{{cite:fawcett2006_roc}} (§5, Fig. 6, pp. 866–867){{cite:pepe_longton_janes2009}} (§4.2, p. 9) By the Glivenko–Cantelli theorem, when $F_0$ and $F_1$ are continuous with positive control density, the empirical ROC curve converges uniformly almost surely to $\mathrm{ROC}(u)$ as $\min(n_0, n_1) \to \infty$.{{cite:goncalves2014_roc}} (§3.2.1, p. 9)

### Area under the curve and probabilistic equivalence

The **area under the ROC curve** is the Lebesgue integral of the (tie-interpolated) population ROC curve over the unit interval:{{cite:goncalves2014_roc}} (§2, eq. 2.2, p. 5)

$$\mathrm{AUC} = \int_0^1 \mathrm{ROC}(u)\,du \in [0, 1].$$

**Theorem (Two-sample concordance representation).** *For any independent score random variables $X_1 \sim F_1$ and $X_0 \sim F_0$, the area under the population ROC curve satisfies*{{cite:pepe_longton_janes2009}} (§5.1, p. 9){{cite:hanley_mcneil1982}} (Results, §§II–III, pp. 30–31)

$$\mathrm{AUC} = \mathbb{P}(X_1 > X_0) + \frac{1}{2}\mathbb{P}(X_1 = X_0).$$

*Proof.* First suppose $F_0$ is continuous, so $\mathbb{P}(X_1 = X_0) = 0$ and $\mathrm{ROC}(u) = \mathbb{P}(1 - F_0(X_1) \le u)$ for all $u \in [0, 1]$. For any random variable $W \in [0, 1]$, Tonelli's theorem gives $\int_0^1 \mathbb{P}(W \le u)\,du = \E\!\left[\int_W^1 du\right] = \E[1 - W]$. Applying this identity to $W = 1 - F_0(X_1)$ yields

$$\mathrm{AUC} = \int_0^1 \mathbb{P}\!\bigl(1 - F_0(X_1) \le u\bigr)\,du = \E\!\bigl[F_0(X_1)\bigr] = \int_{-\infty}^\infty \mathbb{P}(X_0 \le x)\,dF_1(x) = \mathbb{P}(X_0 \le X_1) = \mathbb{P}(X_1 > X_0).$$

For general $F_0$ and $F_1$ possibly containing atoms, attach independent auxiliary tie-breakers $V_1, V_0 \stackrel{\text{i.i.d.}}{\sim} \mathrm{Uniform}(0, 1)$ and define continuous lexicographic scores $\tilde{X}_d = \tilde{g}(X_d, V_d)$ ordered by $(x_1, v_1) \succ (x_0, v_0)$ iff $x_1 > x_0$ or ($x_1 = x_0$ and $v_1 > v_0$). Thresholding $\tilde{X}_d$ at $(c, 1 - \gamma)$ yields false-positive rate $1 - F_0(c) + \gamma\,\Delta F_0(c)$ and true-positive rate $1 - F_1(c) + \gamma\,\Delta F_1(c)$, tracing the exact linear chord across every atom $c$ of $F_0$. Because $\tilde{X}_0$ has a continuous distribution, the continuous formula gives

$$\mathrm{AUC} = \mathbb{P}(\tilde{X}_1 > \tilde{X}_0) = \mathbb{P}(X_1 > X_0) + \mathbb{P}(X_1 = X_0,\; V_1 > V_0) = \mathbb{P}(X_1 > X_0) + \frac{1}{2}\mathbb{P}(X_1 = X_0),$$

since $\mathbb{P}(V_1 > V_0) = 1/2$ independently of $(X_1, X_0)$. $\square$

## Properties — Rank invariance, Mann–Whitney U equivalence, binormal model and DeLong inference

### Strictly increasing transformation invariance and Gini rescaling

Let $h\colon \mathbb{R} \to \mathbb{R}$ be any strictly increasing transformation ($x < y \implies h(x) < h(y)$). For every real threshold $c$, the events $\{h(X_d) > h(c)\}$ and $\{X_d > c\}$ (and likewise $\{h(X_d) = h(c)\}$ and $\{X_d = c\}$) are identical, so the transformed pair $(h(X_0), h(X_1))$ traces the exact same ROC curve and has the exact same $\mathrm{AUC}$ as $(X_0, X_1)$.{{cite:pepe_longton_janes2009}} (§1.1, p. 1){{cite:goncalves2014_roc}} (§2, p. 5) In particular, a [binary logistic regression](binary-logistic-regression.qmd) or probit model produces the identical ROC curve whether instances are ranked by the linear predictor $\eta(x) = \beta^\top x$, the fitted odds $\exp(\beta^\top x)$, or the fitted probability $1/(1 + \exp(-\beta^\top x))$.{{cite:cleves2002_roc}} (§1, p. 280)

Because random guessing yields $\mathrm{AUC} = 1/2$, credit-scoring and tree-ensemble literatures often rescale $\mathrm{AUC}$ onto $[-1, 1]$ via the **Gini coefficient** (or Somers' $D_{YX}$),{{cite:fawcett2006_roc}} (§7, p. 868)

$$G = 2\,\mathrm{AUC} - 1 = \mathbb{P}(X_1 > X_0) - \mathbb{P}(X_1 < X_0),$$

which equals twice the signed area between the ROC curve and the chance diagonal ($G = 0$ for no discrimination, $G = 1$ for perfect separation).

### Prevalence invariance under case-control sampling

Because $\mathrm{FPR}(c) = \mathbb{P}(S \ge c \mid D = 0)$ and $\mathrm{TPR}(c) = \mathbb{P}(S \ge c \mid D = 1)$ condition separately on $D = 0$ and $D = 1$, neither coordinate involves the marginal prevalence $\pi = \mathbb{P}(D = 1)$. Provided a [case-control study](case-control-study.qmd) draws unbiased random samples from the target conditional distributions $F_1$ and $F_0$ (for example, enrolling $n_1 = 100$ cases and $n_0 = 100$ controls when population prevalence is $\pi = 0.001$), the empirical ROC curve and $\widehat{\mathrm{AUC}}$ remain consistent for the population ROC curve and $\mathrm{AUC}$ without reweighting by $\pi$.{{cite:fawcett2006_roc}} (§4.2, pp. 864–865){{cite:pepe_longton_janes2009}} (§3, p. 6)

### Equivalence of trapezoidal empirical AUC and Mann–Whitney U

Summing the areas of the $K$ trapezoids under the empirical ROC curve $(u_0, t_0), \dots, (u_K, t_K)$ gives{{cite:fawcett2006_roc}} (§7, Algorithm 2, p. 869)

$$\widehat{\mathrm{AUC}} = \sum_{k=1}^K (u_k - u_{k-1})\,\frac{t_k + t_{k-1}}{2}.$$

Applying the concordance theorem directly to the empirical laws $\hat{F}_1$ and $\hat{F}_0$ — or expanding $u_k - u_{k-1} = h_k / n_0$ and $\frac{1}{2}(t_k + t_{k-1}) = \frac{1}{n_1}\bigl(\sum_{\ell < k} d_\ell + \frac{1}{2}d_k\bigr)$ — shows that $\widehat{\mathrm{AUC}}$ is algebraically identical to the normalised Mann–Whitney two-sample $U$ statistic:{{cite:hanley_mcneil1982}} (Results, §§III–IV, pp. 31–32){{cite:cleves2002_roc}} (§2.1, pp. 282–283)

$$\widehat{\mathrm{AUC}} = \frac{U}{n_0 n_1} = \frac{1}{n_0 n_1}\sum_{i=1}^{n_1}\sum_{j=1}^{n_0} \psi(X_{1,i}, X_{0,j}), \qquad \psi(x, y) = \begin{cases} 1, & x > y, \\ \tfrac{1}{2}, & x = y, \\ 0, & x < y. \end{cases}$$

Equivalently, in terms of the [Wilcoxon rank-sum](wilcoxon-rank-sum-test.qmd) statistic $W_1 = \sum_{i=1}^{n_1} R(X_{1,i})$ computed from pooled midranks in $\{1, \dots, n_0 + n_1\}$, $U = W_1 - n_1(n_1 + 1)/2$ and $\widehat{\mathrm{AUC}} = \bigl[W_1 - n_1(n_1 + 1)/2\bigr]/(n_0 n_1)$. By linearity of expectation over all $n_0 n_1$ pairs, $\E[\psi(X_{1,i}, X_{0,j})] = \mathbb{P}(X_1 > X_0) + \frac{1}{2}\mathbb{P}(X_1 = X_0) = \theta$, so $\widehat{\mathrm{AUC}}$ is an exactly unbiased two-sample $U$-statistic estimator of $\mathrm{AUC}$ for every $n_0, n_1 \ge 1$ and every pair of distributions $(F_0, F_1)$.{{cite:goncalves2014_roc}} (§2, p. 5) Moreover, defining each case's tie-corrected empirical control placement value $\widehat{\mathrm{PV}}_{1,i} = \frac{1}{n_0}\sum_{j=1}^{n_0}\psi(X_{1,i}, X_{0,j})$, the empirical $\widehat{\mathrm{AUC}}$ is simply the sample mean $\frac{1}{n_1}\sum_{i=1}^{n_1}\widehat{\mathrm{PV}}_{1,i}$.{{cite:pepe_longton_janes2009}} (§5.1, p. 10)

### Binormal parametric model

The classical parametric model assumes that $X_0 \sim \mathcal{N}(\mu_0, \sigma_0^2)$ and $X_1 \sim \mathcal{N}(\mu_1, \sigma_1^2)$ independently with $\sigma_0, \sigma_1 > 0$ — or more generally, by rank invariance, that some unknown common strictly increasing transformation maps both distributions to [normal laws](normal-distribution.qmd) (the *semiparametric binormal* assumption).{{cite:goncalves2014_roc}} (§3.1.1, pp. 5–6){{cite:pepe_longton_janes2009}} (§2.2, p. 4) At threshold $c$, $u = \mathrm{FPR}(c) = 1 - \Phi\bigl((c - \mu_0)/\sigma_0\bigr) = \Phi\bigl((\mu_0 - c)/\sigma_0\bigr)$, so $c = \mu_0 - \sigma_0\Phi^{-1}(u)$. Substituting $c$ into $\mathrm{TPR}(c) = \Phi\bigl((\mu_1 - c)/\sigma_1\bigr)$ gives the closed-form **binormal ROC curve**:{{cite:goncalves2014_roc}} (§3.1.1, eq. 3.1, p. 6)

$$\mathrm{ROC}(u) = \Phi\!\bigl(a + b\,\Phi^{-1}(u)\bigr), \qquad a = \frac{\mu_1 - \mu_0}{\sigma_1}, \quad b = \frac{\sigma_0}{\sigma_1}, \quad u \in (0, 1).$$

Applying $\Phi^{-1}$ to both sides yields the linear probit relation $\Phi^{-1}(\mathrm{ROC}(u)) = a + b\,\Phi^{-1}(u)$, explaining why binormal ROC points plot along a straight line of intercept $a$ and slope $b$ on normal-deviate ("double probability") axes.{{cite:hanley_mcneil1982}} (Methods, p. 29){{cite:pepe_longton_janes2009}} (§4.2, p. 6) Because $X_1 - X_0 \sim \mathcal{N}(\mu_1 - \mu_0,\, \sigma_1^2 + \sigma_0^2)$ independently, the binormal area simplifies without numerical integration to:{{cite:goncalves2014_roc}} (§3.1.1, eq. 3.2, p. 6){{cite:pepe_longton_janes2009}} (§5.1, p. 10)

$$\mathrm{AUC} = \mathbb{P}(X_1 - X_0 > 0) = \Phi\!\left(\frac{\mu_1 - \mu_0}{\sqrt{\sigma_1^2 + \sigma_0^2}}\right) = \Phi\!\left(\frac{a}{\sqrt{1 + b^2}}\right).$$

In the equal-variance signal-detection model ($\sigma_1 = \sigma_0 = \sigma$, so $b = 1$), $a$ reduces to the standardised separation $d' = (\mu_1 - \mu_0)/\sigma$ and $\mathrm{AUC} = \Phi(d'/\sqrt{2})$.

### Hanley–McNeil variance and DeLong covariance for correlated curves

Although the $n_0 n_1$ pairwise indicators $\psi(X_{1,i}, X_{0,j})$ are identically distributed with mean $\theta$, pairs sharing the same case $i$ or the same control $j$ are positively correlated, so $\widehat{\mathrm{AUC}}$ does not follow a simple binomial variance $\theta(1-\theta)/(n_0 n_1)$.{{cite:hanley_mcneil1982}} (Results, §III, pp. 31–32)

1. **Hanley–McNeil variance.** For continuous scores without ties, expanding $\operatorname{Var}\!\bigl(\frac{1}{n_0 n_1}\sum_{i,j}\mathbf{1}(X_{1,i} > X_{0,j})\bigr)$ collects $n_0 n_1$ diagonal terms of variance $\theta(1-\theta)$, $n_0 n_1(n_1 - 1)$ shared-control pairs of covariance $Q_1 - \theta^2$, and $n_1 n_0(n_0 - 1)$ shared-case pairs of covariance $Q_2 - \theta^2$:{{cite:hanley_mcneil1982}} (Results, §III, Formula 1, p. 32){{cite:cleves2002_roc}} (§2.1, p. 282)

$$\operatorname{Var}(\widehat{\mathrm{AUC}}) = \frac{\theta(1 - \theta) + (n_1 - 1)(Q_1 - \theta^2) + (n_0 - 1)(Q_2 - \theta^2)}{n_0 n_1},$$

where $Q_1 = \mathbb{P}(\min(X_{1,1}, X_{1,2}) > X_{0,1})$ is the probability that two randomly chosen cases both outscore one randomly chosen control, and $Q_2 = \mathbb{P}(X_{1,1} > \max(X_{0,1}, X_{0,2}))$ is the probability that one randomly chosen case outscores two randomly chosen controls. For pre-study sample-size planning, Hanley and McNeil introduced the negative-exponential working approximations $Q_1 = \theta/(2 - \theta)$ and $Q_2 = 2\theta^2/(1 + \theta)$, which express $\operatorname{Var}(\widehat{\mathrm{AUC}})$ as a function of $(\theta, n_1, n_0)$ alone; on coarsely tied ordinal rating scales, however, this approximation tends to overestimate the empirical standard error.{{cite:hanley_mcneil1982}} (Results, §V, eq. 2, p. 33){{cite:cleves2002_roc}} (§3.2, p. 286; §4, p. 288)

2. **DeLong structural-components covariance for correlated ROC curves.** When $R \ge 2$ diagnostic tests or models produce score vectors $(X_{1,i}^{(1)}, \dots, X_{1,i}^{(R)})$ on the *same* $n_1$ cases and $(X_{0,j}^{(1)}, \dots, X_{0,j}^{(R)})$ on the *same* $n_0$ controls, their empirical areas $\hat{\boldsymbol{\theta}} = (\hat\theta_1, \dots, \hat\theta_R)^\top$ are correlated because difficult cases or atypical controls depress all $R$ classifiers together.{{cite:hanley_mcneil1982}} (Discussion, p. 35) DeLong, DeLong and Clarke-Pearson applied Sen's structural-components projection for generalised two-sample $U$-statistics: for each classifier $r \in \{1, \dots, R\}$, compute the case and control placement averages{{cite:cleves2002_roc}} (§2.1, pp. 282–283){{cite:stata_roccomp2025}} (Methods and formulas, p. 12)

$$V_{10}^{(r)}(X_{1,i}) = \frac{1}{n_0}\sum_{j=1}^{n_0}\psi\!\bigl(X_{1,i}^{(r)}, X_{0,j}^{(r)}\bigr) \quad (i = 1, \dots, n_1), \qquad V_{01}^{(r)}(X_{0,j}) = \frac{1}{n_1}\sum_{i=1}^{n_1}\psi\!\bigl(X_{1,i}^{(r)}, X_{0,j}^{(r)}\bigr) \quad (j = 1, \dots, n_0),$$

whose sample averages both equal $\hat\theta_r$. Form the $R \times R$ sample covariance matrices $S_{10}$ and $S_{01}$ with $(r, s)$ entries{{cite:stata_roccomp2025}} (Methods and formulas, p. 12)

$$S_{10}^{(r,s)} = \frac{1}{n_1 - 1}\sum_{i=1}^{n_1}\bigl(V_{10}^{(r)}(X_{1,i}) - \hat\theta_r\bigr)\bigl(V_{10}^{(s)}(X_{1,i}) - \hat\theta_s\bigr), \qquad S_{01}^{(r,s)} = \frac{1}{n_0 - 1}\sum_{j=1}^{n_0}\bigl(V_{01}^{(r)}(X_{0,j}) - \hat\theta_r\bigr)\bigl(V_{01}^{(s)}(X_{0,j}) - \hat\theta_s\bigr).$$

The estimated asymptotic covariance matrix of $\hat{\boldsymbol{\theta}}$ is{{cite:stata_roccomp2025}} (Methods and formulas, p. 12)

$$\widehat{\boldsymbol{\Sigma}} = \frac{1}{n_1} S_{10} + \frac{1}{n_0} S_{01}.$$

For a single curve ($R = 1$), $\widehat{\Sigma}_{11} = S_{10}^{(1,1)}/n_1 + S_{01}^{(1,1)}/n_0$ provides a fast, tie-adaptive variance estimate requiring no parametric model.{{cite:cleves2002_roc}} (§2.1, p. 283) For two paired curves ($R = 2$) with non-degenerate difference ($\theta_1, \theta_2 \in (0, 1)$ and positive limiting contrast variance), $\widehat{\operatorname{Var}}(\hat\theta_1 - \hat\theta_2) = \widehat{\Sigma}_{11} + \widehat{\Sigma}_{22} - 2\widehat{\Sigma}_{12}$, and $Z = (\hat\theta_1 - \hat\theta_2)/\sqrt{\widehat{\operatorname{Var}}(\hat\theta_1 - \hat\theta_2)}$ is asymptotically $\mathcal{N}(0, 1)$ under $H_0\colon \theta_1 = \theta_2$; more generally, for a full-row-rank contrast matrix $L$, $(\hat{\boldsymbol{\theta}} - \boldsymbol{\theta})^\top L^\top (L\widehat{\boldsymbol{\Sigma}}L^\top)^{-1} L(\hat{\boldsymbol{\theta}} - \boldsymbol{\theta})$ is asymptotically $\chi^2_{\operatorname{rank}(L)}$.{{cite:stata_roccomp2025}} (Methods and formulas, p. 12)

### Optimal threshold selection: Bayes cost-prevalence slope versus Youden's index

Choosing a concrete deployment cutoff $c$ requires bringing back the target prevalence $\pi = \mathbb{P}(D = 1)$ and the net misclassification costs $C_{\mathrm{FP}} > 0$ (excess loss of a false positive over a true negative) and $C_{\mathrm{FN}} > 0$ (excess loss of a false negative over a true positive).{{cite:fawcett2006_roc}} (§6, p. 867) The [expected loss](expected-loss.qmd) at threshold $c$ is

$$R(c) = (1 - \pi)\,C_{\mathrm{FP}}\,\mathrm{FPR}(c) + \pi\,C_{\mathrm{FN}}\,\bigl(1 - \mathrm{TPR}(c)\bigr) = \pi\,C_{\mathrm{FN}} - \pi\,C_{\mathrm{FN}}\!\left[\mathrm{TPR}(c) - m^*\,\mathrm{FPR}(c)\right],$$

where the **Bayes iso-performance slope** is{{cite:fawcett2006_roc}} (§6, eq. 1, p. 867)

$$m^* = \frac{(1 - \pi)\,C_{\mathrm{FP}}}{\pi\,C_{\mathrm{FN}}}.$$

Lines of slope $m^*$ in $(u, v) = (\mathrm{FPR}, \mathrm{TPR})$ space connect operating points of identical expected loss, with higher vertical intercepts $v - m^* u$ corresponding to smaller expected loss. Minimising $R(c)$ therefore places the operating point where the highest line of slope $m^*$ touches the ROC convex hull; when $\mathrm{ROC}(u)$ is differentiable and strictly concave with an interior optimum $u^* = 1 - F_0(c^*)$, first-order tangency equates the ROC slope (and hence the score likelihood ratio) to $m^*$:

$$\mathrm{ROC}'(u^*) = \frac{f_1(c^*)}{f_0(c^*)} = \frac{(1 - \pi)\,C_{\mathrm{FP}}}{\pi\,C_{\mathrm{FN}}}.$$

A widely reported prevalence-free alternative is **Youden's index**,{{cite:goncalves2014_roc}} (§2, p. 5)

$$J(c) = \mathrm{Se}(c) + \mathrm{Sp}(c) - 1 = \mathrm{TPR}(c) - \mathrm{FPR}(c) = F_0(c) - F_1(c) \in [-1, 1],$$

whose supremum $J = \sup_c J(c)$ measures the maximum vertical distance from the ROC curve above the chance diagonal (coinciding with the one-sided two-sample [Kolmogorov–Smirnov](kolmogorov-smirnov-test.qmd) distance when $F_0 \ge F_1$). Comparing $J(c) = \mathrm{TPR}(c) - 1\cdot\mathrm{FPR}(c)$ against the Bayes objective $\mathrm{TPR}(c) - m^*\,\mathrm{FPR}(c)$ shows immediately that maximising Youden's $J$ sets the tangent slope to $m^* = 1$: it is Bayes-optimal **if and only if** $(1 - \pi)C_{\mathrm{FP}} = \pi C_{\mathrm{FN}}$ (for instance, equal error costs at $50\%$ prevalence). When a condition is rare ($\pi \ll 1/2$) and error costs are comparable, $m^* \gg 1$, so the Youden cutoff sits far too high and to the right on the ROC curve, flooding clinical follow-up with false positives.

## Worked example — Empirical ROC, trapezoidal AUC, Mann–Whitney U and binormal curve

Suppose a diagnostic biomarker is measured on $n_1 = 4$ diseased cases with scores $X_1 = (9,\, 7,\, 5,\, 3)$ and $n_0 = 5$ unaffected controls with scores $X_0 = (6,\, 5,\, 4,\, 2,\, 1)$. Notice the single cross-group tie at score $5$ ($d = 1$ case and $h = 1$ control).

**1. Empirical operating vertices and trapezoidal $\widehat{\mathrm{AUC}}$.** Sweeping $c$ downward across the $K = 8$ distinct pooled values $(9, 7, 6, 5, 4, 3, 2, 1)$ generates the cumulative counts and operating points $(u_k, t_k) = (\widehat{\mathrm{FPR}}(v_{(k)}), \widehat{\mathrm{TPR}}(v_{(k)}))$ below, alongside Youden's $J(v_{(k)}) = t_k - u_k$ and each step's trapezoid area $\Delta u_k \cdot \frac{1}{2}(t_k + t_{k-1})$.

| Threshold $c$ | False positives $\mathrm{FP}$ ($\le 5$) | True positives $\mathrm{TP}$ ($\le 4$) | False-positive rate $\widehat{\mathrm{FPR}} = u_k$ | True-positive rate $\widehat{\mathrm{TPR}} = t_k$ | Youden $J = t_k - u_k$ | Trapezoid area $(u_k - u_{k-1})(t_k + t_{k-1})/2$ |
|---|---:|---:|---:|---:|---:|---:|
| $> 9$ | $0$ | $0$ | $0$ | $0$ | $0$ | — |
| $9$ | $0$ | $1$ | $0$ | $1/4 = 0.25$ | $0.25$ | $0$ |
| $7$ | $0$ | $2$ | $0$ | $2/4 = 0.50$ | $0.50$ | $0$ |
| $6$ | $1$ | $2$ | $1/5 = 0.20$ | $2/4 = 0.50$ | $0.30$ | $(1/5)(1/2) = 1/10 = 0.100$ |
| $5$ (tie) | $2$ | $3$ | $2/5 = 0.40$ | $3/4 = 0.75$ | $0.35$ | $(1/5)(5/8) = 1/8 = 0.125$ |
| $4$ | $3$ | $3$ | $3/5 = 0.60$ | $3/4 = 0.75$ | $0.15$ | $(1/5)(3/4) = 3/20 = 0.150$ |
| $3$ | $3$ | $4$ | $3/5 = 0.60$ | $4/4 = 1.00$ | $0.40$ | $0$ |
| $2$ | $4$ | $4$ | $4/5 = 0.80$ | $4/4 = 1.00$ | $0.20$ | $(1/5)(1) = 1/5 = 0.200$ |
| $1$ | $5$ | $4$ | $5/5 = 1.00$ | $4/4 = 1.00$ | $0$ | $(1/5)(1) = 1/5 = 0.200$ |

Summing the non-zero trapezoid areas yields the empirical area under the ROC curve:

$$\widehat{\mathrm{AUC}} = \frac{1}{10} + \frac{1}{8} + \frac{3}{20} + \frac{1}{5} + \frac{1}{5} = \frac{4 + 5 + 6 + 8 + 8}{40} = \frac{31}{40} = 0.775,$$

with Gini coefficient $G = 2(31/40) - 1 = 11/20 = 0.55$ and maximal Youden index $\hat{J} = 0.50$ at $c = 7$. Observe the role of the diagonal chord across the tie at $c = 5$: an arbitrary sort placing the case $5$ ahead of the control $5$ would give area $16/20 = 0.80$, while placing the control $5$ first would give $15/20 = 0.75$; the trapezoid chord averages those two extremes to $0.775$, eliminating the $\pm \frac{1 \times 1}{2 \times 4 \times 5} = \pm 0.025$ ordering discrepancy.{{cite:fawcett2006_roc}} (§5, p. 867)

**2. Exact Mann–Whitney $U$, Wilcoxon midranks and DeLong standard error.** Across all $n_1 n_0 = 4 \times 5 = 20$ case–control pairs:

- Case $9$ beats all $5$ controls: $\sum_j \psi(9, X_{0,j}) = 5$, so $V_{10}(9) = 5/5 = 1$;
- Case $7$ beats all $5$ controls: $\sum_j \psi(7, X_{0,j}) = 5$, so $V_{10}(7) = 5/5 = 1$;
- Case $5$ loses to $6$, ties $5$ ($+1/2$), and beats $4, 2, 1$ ($+3$): $\sum_j \psi(5, X_{0,j}) = 7/2 = 3.5$, so $V_{10}(5) = 7/10 = 0.70$;
- Case $3$ loses to $6, 5, 4$ and beats $2, 1$: $\sum_j \psi(3, X_{0,j}) = 2$, so $V_{10}(3) = 2/5 = 0.40$.

Adding the pairwise wins gives $U = 5 + 5 + 3.5 + 2 = 15.5 = 31/2$, confirming $U/(n_0 n_1) = (31/2)/20 = 31/40 = 0.775 = \widehat{\mathrm{AUC}}$. Equivalently, pooling all $N = 9$ sorted scores $(1, 2, 3, 4, 5, 5, 6, 7, 9)$ assigns midranks $(1, 2, 3, 4, 5.5, 5.5, 7, 8, 9)$; the four cases hold midranks $3, 5.5, 8, 9$ with sum $W_1 = 25.5$, giving $U = W_1 - 4(5)/2 = 25.5 - 10 = 15.5$.

For DeLong's variance estimator, the control structural components $V_{01}(X_{0,j}) = \frac{1}{4}\sum_{i=1}^4 \psi(X_{1,i}, X_{0,j})$ for $X_0 = (6, 5, 4, 2, 1)$ are $(1/2,\; 5/8,\; 3/4,\; 1,\; 1) = (0.50,\; 0.625,\; 0.75,\; 1.00,\; 1.00)$, also averaging to $\hat\theta = 31/40 = 0.775$. The two component sample variances are

$$S_{10} = \frac{1}{4 - 1}\left[\left(\frac{9}{40}\right)^2 + \left(\frac{9}{40}\right)^2 + \left(-\frac{3}{40}\right)^2 + \left(-\frac{15}{40}\right)^2\right] = \frac{81 + 81 + 9 + 225}{3 \times 1600} = \frac{396}{4800} = \frac{33}{400} = 0.0825,$$

$$S_{01} = \frac{1}{5 - 1}\left[\left(-\frac{11}{40}\right)^2 + \left(-\frac{6}{40}\right)^2 + \left(-\frac{1}{40}\right)^2 + \left(\frac{9}{40}\right)^2 + \left(\frac{9}{40}\right)^2\right] = \frac{121 + 36 + 1 + 81 + 81}{4 \times 1600} = \frac{320}{6400} = \frac{1}{20} = 0.05.$$

Hence DeLong's nonparametric variance and standard error come out to exact rational numbers:

$$\widehat{\operatorname{Var}}_{\mathrm{DeLong}}(\widehat{\mathrm{AUC}}) = \frac{S_{10}}{4} + \frac{S_{01}}{5} = \frac{33}{1600} + \frac{1}{100} = \frac{49}{1600} = 0.030625, \qquad \widehat{\mathrm{SE}}_{\mathrm{DeLong}}(\widehat{\mathrm{AUC}}) = \sqrt{\frac{49}{1600}} = \frac{7}{40} = 0.175.$$

**3. Parametric binormal comparison.** Suppose a large-scale reference study models a continuous assay as $X_0 \sim \mathcal{N}(10, 3^2)$ in controls and $X_1 \sim \mathcal{N}(15, 4^2)$ in cases. The binormal intercept and slope parameters are $a = (15 - 10)/4 = 5/4 = 1.25$ and $b = 3/4 = 0.75$, giving the curve $\mathrm{ROC}(u) = \Phi\bigl(1.25 + 0.75\,\Phi^{-1}(u)\bigr)$. Because $\sqrt{\sigma_1^2 + \sigma_0^2} = \sqrt{4^2 + 3^2} = 5$, the population area is

$$\mathrm{AUC} = \Phi\!\left(\frac{15 - 10}{\sqrt{4^2 + 3^2}}\right) = \Phi(1) \approx 0.841345.$$

At cutoff $c = 13$ (one control standard deviation above $\mu_0$), $\mathrm{FPR}(13) = \Phi(-1) \approx 0.158655$ and $\mathrm{TPR}(13) = \Phi\bigl((15 - 13)/4\bigr) = \Phi(0.5) \approx 0.691462$, matching $\Phi\bigl(1.25 + 0.75(-1)\bigr) = \Phi(0.5)$.

**Your turn.** For $n_1 = 3$ positive cases with scores $X_1 = (8,\, 6,\, 4)$ and $n_0 = 4$ negative controls with scores $X_0 = (7,\, 4,\, 2,\, 1)$:

1. List the empirical ROC operating points $(u_k, t_k)$ across all distinct score thresholds and compute $\widehat{\mathrm{AUC}}$ via the trapezoidal rule.
2. Compute all $3 \times 4 = 12$ pairwise comparisons $U = \sum_{i=1}^3\sum_{j=1}^4 \psi(X_{1,i}, X_{0,j})$ and verify that $U/(n_0 n_1) = \widehat{\mathrm{AUC}}$.
3. Find the threshold that maximises Youden's index $\hat{J}(c) = \widehat{\mathrm{TPR}}(c) - \widehat{\mathrm{FPR}}(c)$ and state its maximal value.

::: {.callout-tip collapse="true" title="Answer"}

1. Sorting the $K = 6$ distinct values $(8, 7, 6, 4, 2, 1)$ down from $> 8$ gives vertices $(0, 0)$ at $c > 8$, $(0, 1/3)$ at $c = 8$, $(1/4, 1/3)$ at $c = 7$, $(1/4, 2/3)$ at $c = 6$, $(1/2, 1)$ at the tied threshold $c = 4$ (where $1$ case and $1$ control tie), $(3/4, 1)$ at $c = 2$, and $(1, 1)$ at $c = 1$. The four horizontal/diagonal steps of width $\Delta u_k = 1/4$ contribute trapezoid areas $(1/4)(1/3) = 1/12$ (from $u = 0$ to $1/4$), $(1/4)\frac{2/3 + 1}{2} = 5/24$ (across the tie from $u = 1/4$ to $1/2$), $(1/4)(1) = 1/4$ (from $u = 1/2$ to $3/4$), and $(1/4)(1) = 1/4$ (from $u = 3/4$ to $1$). Their sum is $\widehat{\mathrm{AUC}} = \frac{2 + 5 + 6 + 6}{24} = \frac{19}{24} \approx 0.791667$.
2. Pairwise wins against $X_0 = (7, 4, 2, 1)$: case $8$ beats all $4$ controls ($4$ wins); case $6$ loses to $7$ and beats $4, 2, 1$ ($3$ wins); case $4$ loses to $7$, ties $4$ ($1/2$ win), and beats $2, 1$ ($2$ wins, total $2.5$). Summing gives $U = 4 + 3 + 2.5 = 9.5 = 19/2$, and dividing by $n_0 n_1 = 12$ yields $(19/2)/12 = 19/24 = \widehat{\mathrm{AUC}}$.
3. Evaluating $\hat{J} = t_k - u_k$ at the vertices gives $0$ ($c > 8$), $1/3$ ($c = 8$), $1/12$ ($c = 7$), $5/12$ ($c = 6$), $1/2$ ($c = 4$), $1/4$ ($c = 2$), and $0$ ($c = 1$). The maximal Youden index is $\hat{J} = 1/2 = 0.50$, achieved at threshold $c = 4$ where $\widehat{\mathrm{TPR}}(4) = 1$ and $\widehat{\mathrm{FPR}}(4) = 1/2$.

:::

## Common misconceptions

### Mistaking high AUC for high positive predictive value under rare prevalence

Because ROC curves plot $\mathrm{TPR}$ against $\mathrm{FPR} = \mathrm{FP}/( \mathrm{FP} + \mathrm{TN})$, a tiny false-positive rate can still generate vastly more false alarms than true detections whenever unaffected controls outnumber diseased cases by orders of magnitude.{{cite:davis_goadrich2006}} (§1, p. 233) Suppose a screening biomarker follows the equal-variance binormal model $X_0 \sim \mathcal{N}(0, 1)$ and $X_1 \sim \mathcal{N}(2, 1)$, achieving $\mathrm{AUC} = \Phi(\sqrt{2}) \approx 0.921350$ — well above conventional "excellent discrimination" benchmarks. In a general-population screen with disease prevalence $\pi = 0.001 = 1/1000$:

- At the Youden-optimal threshold $c = 1$ ($\mathrm{TPR}(1) = \Phi(1) \approx 0.841345$, $\mathrm{Sp}(1) = \Phi(1) \approx 0.841345$, $\mathrm{FPR}(1) = \Phi(-1) \approx 0.158655$), [Bayes' rule](bayes-rule.qmd) gives a [positive predictive value](positive-predictive-value.qmd) of

$$\mathrm{PPV}(1) = \frac{0.001 \times 0.841345}{0.001 \times 0.841345 + 0.999 \times 0.158655} \approx \frac{0.000841}{0.159338} \approx 0.005280 \text{ ($0.53\%$)}.$$

- Even raising the threshold to $c = 2$ ($\mathrm{TPR}(2) = 0.50$, $\mathrm{Sp}(2) = \Phi(2) \approx 0.977250$, $\mathrm{FPR}(2) \approx 0.022750$) yields $\mathrm{PPV}(2) = \frac{0.0005}{0.0005 + 0.999(0.022750)} \approx 0.021526$ ($2.15\%$): nearly $98\%$ of positive screens are false positives.

**Precision–recall (PR) curves** expose this imbalance directly by plotting precision $\mathrm{PPV}(c) = \mathrm{TP}/(\mathrm{TP} + \mathrm{FP})$ on the vertical axis against recall $\mathrm{TPR}(c)$ on the horizontal axis, replacing $\mathrm{TN}$ in the denominator with $\mathrm{TP}$.{{cite:davis_goadrich2006}} (§§1–2, pp. 233–234) On any fixed dataset $(n_1, n_0)$, one curve dominates another everywhere in ROC space if and only if it dominates everywhere in PR space, yet linear interpolation in PR space is invalid (intermediate points follow hyperbolic trajectories) and maximising $\mathrm{AUC\text{-}ROC}$ across crossing curves does not necessarily maximise $\mathrm{AUC\text{-}PR}$: in a benchmark with $20$ positives and $2000$ negatives, one ranking achieved higher $\mathrm{AUC\text{-}ROC}$ ($0.875$ versus $0.813$) while suffering a thirteen-fold collapse in $\mathrm{AUC\text{-}PR}$ ($0.038$ versus $0.514$) because it placed more negatives ahead of the top-ranked positives.{{cite:davis_goadrich2006}} (§3, Thm. 3.2, p. 235; §§4–5, pp. 237–238)

### Assuming AUC measures probability calibration

Because $\mathrm{AUC}$ depends solely on the relative ordering of predicted scores, any strictly increasing distortion of predicted probabilities leaves the ROC curve and $\mathrm{AUC}$ completely unchanged while wrecking probability calibration and decision making at fixed probability thresholds.{{cite:fawcett2006_roc}} (§4.1, pp. 863–865)

Consider a population partitioned into two equally common risk strata ($Z \in \{0, 1\}$, $\mathbb{P}(Z = 1) = 1/2$) whose true event probabilities are $p(0) = 0.10$ and $p(1) = 0.90$. Conditional on $Y = 1$, Bayes' rule gives $\mathbb{P}(Z = 1 \mid Y = 1) = 0.90$, while conditional on $Y = 0$, $\mathbb{P}(Z = 0 \mid Y = 0) = 0.90$; hence an independent case–control pair $(Z_1, Z_0)$ satisfies $\mathbb{P}(Z_1 > Z_0) = 0.81$ and $\mathbb{P}(Z_1 = Z_0) = 2(0.90)(0.10) = 0.18$, giving an exact population concordance of

$$\mathrm{AUC} = 0.81 + \frac{1}{2}(0.18) = 0.90 = \frac{9}{10}.$$

Compare three probability forecasters that assign strictly higher forecasts to $Z = 1$ than to $Z = 0$:

- **Forecaster A (perfectly calibrated):** $q_A(0) = 0.10$, $q_A(1) = 0.90$. Its $\mathrm{AUC}$ is $0.90$, and its expected [Brier score](brier-score.qmd) $\E[(q_A(Z) - Y)^2] = \frac{1}{2}[0.10(0.90) + 0.90(0.10)] = 0.09$ attains the theoretical minimum.{{cite:gneiting_raftery2007_scoring}} (§3, Ex. 1, p. 363)
- **Forecaster B (cubic distortion $q_B = q_A^3$):** $q_B(0) = 0.001$, $q_B(1) = 0.729$. Because $p \mapsto p^3$ is strictly increasing on $[0, 1]$, $\mathrm{AUC}_B = 0.90$ is identical, yet systematic underprediction inflates expected Brier loss to $0.09 + \frac{1}{2}[(0.001 - 0.10)^2 + (0.729 - 0.90)^2] = 0.109521$.
- **Forecaster C (affine compression $q_C = 0.50 + 0.01\,q_A$):** $q_C(0) = 0.501$, $q_C(1) = 0.509$. Again $\mathrm{AUC}_C = 0.90$ is unchanged, yet expected Brier loss jumps to $0.09 + \frac{1}{2}[(0.501 - 0.10)^2 + (0.509 - 0.90)^2] = 0.246841$ (nearly matching the uninformative $0.25$ score of guessing $0.50$ everywhere), and applying the standard equal-cost Bayes threshold $q \ge 0.50$ misclassifies *every* low-risk $Z = 0$ patient as positive despite their true $10\%$ risk.{{cite:fawcett2006_roc}} (§4.1, Fig. 4, pp. 864–865)

Evaluating probabilistic risk models therefore requires pairing discrimination ($\mathrm{AUC}$) with calibration plots and strictly proper scoring rules such as the [Brier score](brier-score.qmd) or log-likelihood.{{cite:gneiting_raftery2007_scoring}} (§§2–3, pp. 360–363)

### Comparing crossing ROC curves by global AUC alone when false-positive rates are restricted

Integrating $\mathrm{ROC}(u)$ from $u = 0$ to $u = 1$ weights false-positive regimes near $u = 0.80$ just as heavily as clinically relevant regimes near $u = 0.02$, even though high false-positive rates are unusable in population screening, blood-bank safety or automated alert triage.{{cite:pepe_longton_janes2009}} (§5.1, pp. 9–10){{cite:fawcett2006_roc}} (§7, Fig. 8a, p. 868)

Suppose two piecewise-linear concave ROC curves cross at $u = 7/34 \approx 0.2059$:

- **Classifier A (high-specificity rule):** connects $(0, 0) \to (0.10, 0.80) \to (1, 1)$, achieving global area $\mathrm{AUC}_A = \frac{1}{2}(0.10)(0.80) + 0.90\,\frac{0.80 + 1.00}{2} = 0.04 + 0.81 = 0.85 = 17/20$.
- **Classifier B (high-sensitivity rule):** connects $(0, 0) \to (0.25, 1.00) \to (1, 1)$, with $\mathrm{ROC}_B(u) = 4u$ on $[0, 0.25]$, achieving a *larger* global area $\mathrm{AUC}_B = \frac{1}{2}(0.25)(1.00) + 0.75(1.00) = 0.875 = 7/8 > 0.85$.

If clinical capacity caps the acceptable false-positive rate at $f_0 = 0.10$, Classifier A detects $80\%$ of cases at $u = 0.10$ whereas Classifier B detects only $4(0.10) = 40\%$. Comparing the **partial AUC** $\mathrm{pAUC}(f_0) = \int_0^{f_0}\mathrm{ROC}(u)\,du$ over $[0, 0.10]$ reverses the global ranking:{{cite:pepe_longton_janes2009}} (§5.1, p. 10)

$$\mathrm{pAUC}_A(0.10) = \frac{1}{2}(0.10)(0.80) = 0.04 = \frac{1}{25}, \qquad \mathrm{pAUC}_B(0.10) = \frac{1}{2}(0.10)(0.40) = 0.02 = \frac{1}{50},$$

so Classifier A has **twice** the partial area of Classifier B on the admissible operating region (corresponding to McClish standardised partial areas $\frac{1}{2}\bigl(1 + \frac{\mathrm{pAUC} - 0.005}{0.10 - 0.005}\bigr)$ of $13/19 \approx 0.6842$ for A versus $11/19 \approx 0.5789$ for B, where $0.005 = f_0^2/2$ is the chance-diagonal area and $0.10 = f_0$ is the perfect-classifier area on $[0, 0.10]$).

## Assumptions and limits

1. **Spectrum stability and transportability.** Algebraic invariance of $(\mathrm{FPR}, \mathrm{TPR})$ to marginal prevalence $\pi$ holds only when the class-conditional score distributions $F_0$ and $F_1$ stay fixed across populations. In clinical practice, tertiary referral hospitals enrich $D = 1$ with severe, late-stage cases (raising $F_1$ toward extreme scores) while primary-care comorbidities widen $F_0$ (raising false-positive rates), a phenomenon known as *spectrum effect* that shifts the ROC curve itself when transported between settings; covariate-specific ROC regression models address measured spectrum modifiers.{{cite:goncalves2014_roc}} (§4.1, p. 11){{cite:pepe_longton_janes2009}} (§§2.1, 4.2, pp. 4, 8)
2. **Verification (work-up) bias and imperfect reference standards.** When definitive reference verification $V = 1$ (such as invasive biopsy or angiography) is performed preferentially on subjects with high screening scores $S$, complete-case analysis restricted to $V = 1$ inflates apparent sensitivity, depresses apparent specificity, and distorts the empirical ROC curve and $\widehat{\mathrm{AUC}}$ unless verification is missing completely at random.{{cite:alonzo2014_verification}} (§§1, 3.1, 4.1, pp. 69, 71, 76–77) In Alonzo's 1000-patient screening benchmark (true $\mathrm{Se} = 0.80$, true $\mathrm{Sp} = 0.90$, prevalence $\pi = 0.10$), verifying $100\%$ of test-positives ($80$ diseased, $90$ healthy) but only $10\%$ of test-negatives ($2$ diseased, $81$ healthy) distorts complete-case sensitivity to $80/82 \approx 0.9756$ and specificity to $81/171 \approx 0.4737$, requiring Begg–Greenes or inverse-probability weighting corrections under missing-at-random verification.{{cite:alonzo2014_verification}} (§§3.1–3.2, Table 2, eqs. 3.1–3.3, pp. 71–72) Errors in an imperfect reference standard similarly bias apparent ROC curves toward or away from the diagonal depending on whether test and reference errors are conditionally independent or positively correlated.{{cite:goncalves2014_roc}} (§4.4, pp. 14–15)
3. **Improper (non-concave) binormal curves when variances differ.** Differentiating the classical binormal curve $\mathrm{ROC}(u) = \Phi(a + b\,\Phi^{-1}(u))$ shows that $\mathrm{ROC}(u)$ is globally concave on $(0, 1)$ **if and only if** $b = \sigma_0 / \sigma_1 = 1$.{{cite:goncalves2014_roc}} (§3.1.1, pp. 6–7) Whenever $\sigma_1 \neq \sigma_0$ ($b \neq 1$), the Gaussian log-likelihood ratio $\ln[f_1(x)/f_0(x)]$ is quadratic rather than monotone in $x$, forcing the binormal curve to become non-concave and dip *below* the chance diagonal near $(1, 1)$ when $b < 1$ ($\sigma_1 > \sigma_0$) or near $(0, 0)$ when $b > 1$ ($\sigma_1 < \sigma_0$). For example, if $X_0 \sim \mathcal{N}(0, 1)$ and $X_1 \sim \mathcal{N}(1, 2^2)$ ($a = 0.5$, $b = 0.5$, $\mathrm{AUC} = \Phi(1/\sqrt{5}) \approx 0.672640$), at $u = \Phi(2) \approx 0.977250$ (threshold $c = -2$) the binormal curve drops to $\mathrm{ROC}(u) = \Phi(0.5 + 0.5 \times 2) = \Phi(1.5) \approx 0.933193 < u$. "Proper" ROC models — such as likelihood-ratio-transformed proper binormal curves or bi-gamma models — restore global concavity and monotone slopes.{{cite:goncalves2014_roc}} (§3.1.1, pp. 6–7)
4. **Paired versus unpaired inference, out-of-sample evaluation and boundary degeneracy.** Treating two ROC curves measured on the same patients as independent samples drops the positive covariance term $-2\widehat{\Sigma}_{12}$ in $\operatorname{Var}(\hat\theta_1 - \hat\theta_2)$, inflating standard errors and sacrificing statistical power; conversely, repeated measurements per patient require clustered [bootstrap](bootstrap.qmd) or clustered structural-component variance estimation.{{cite:hanley_mcneil1982}} (Discussion, p. 35){{cite:pepe_longton_janes2009}} (§3, p. 6) Fitted multivariable classifiers must also have their ROC curves and $\widehat{\mathrm{AUC}}$ computed on held-out test data or via [cross-validation](cross-validation.qmd) to avoid resubstitution optimism,{{cite:fawcett2006_roc}} (§8, pp. 869–871){{cite:james_islr2013}} (Ch. 4, §4.4.2, p. 147) and symmetric Wald intervals $\hat\theta \pm z_{1-\alpha/2}\widehat{\mathrm{SE}}$ can overshoot $1$ or undercover near $\theta = 1$ (or degenerate under nested-model nulls where an added predictor has true coefficient zero), where logit-transformed, binomial-exact or stratified bootstrap [confidence intervals](confidence-interval.qmd) are preferred.{{cite:hanley_mcneil1982}} (Results, §V, p. 34){{cite:pepe_longton_janes2009}} (§§3, 5.2, pp. 6, 10–11)

## Connections

- [Sensitivity and specificity](sensitivity-and-specificity.qmd) and [confusion matrix](confusion-matrix.qmd) — supply the single-threshold row proportions $(\mathrm{TPR}(c), 1 - \mathrm{FPR}(c))$ whose locus across all thresholds $c$ forms the ROC curve.
- [Likelihood ratios in diagnostic testing](likelihood-ratios-in-diagnostic-testing.qmd) and [Neyman–Pearson lemma](neyman-pearson-lemma.qmd) — identify the local tangent slope $\mathrm{ROC}'(u)$ with the score density ratio $f_1(c)/f_0(c)$ and prove that scoring by the likelihood ratio maximises $\mathrm{TPR}$ at every $\mathrm{FPR}$, producing a concave ROC curve.
- [Positive predictive value](positive-predictive-value.qmd), [negative predictive value](negative-predictive-value.qmd) and [base rate](base-rate.qmd) — connect ROC operating points to post-test clinical probabilities via [Bayes' rule](bayes-rule.qmd) and explain why precision–recall curves diverge sharply from ROC curves under heavy class imbalance.
- [Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) and [Kolmogorov–Smirnov test](kolmogorov-smirnov-test.qmd) — link nonparametric ROC summaries directly to classical two-sample rank and empirical-distribution statistics: trapezoidal $\widehat{\mathrm{AUC}} = U/(n_0 n_1)$ equals the normalised Mann–Whitney $U$ statistic, while maximal Youden's $J = \sup_c(F_0(c) - F_1(c))$ equals the one-sided two-sample Smirnov vertical distance.
- [Classification with unequal costs](classification-with-unequal-costs.qmd), [Bayes classifier](bayes-classifier.qmd) and [expected loss](expected-loss.qmd) — determine the optimal operating threshold on the ROC convex hull via tangency with iso-performance lines of slope $(1 - \pi)C_{\mathrm{FP}}/(\pi C_{\mathrm{FN}})$.
- [Brier score](brier-score.qmd) and [binary logistic regression](binary-logistic-regression.qmd) — complement rank-based $\mathrm{AUC}$ discrimination with strictly proper probability scoring that penalises miscalibration.

## Check yourself

1. A continuous diagnostic marker follows $X_0 \sim \mathcal{N}(0, 1)$ in unaffected controls and $X_1 \sim \mathcal{N}(2, 1)$ in diseased cases.
   (a) Write down $\mathrm{ROC}(u)$, give the exact $\mathrm{AUC}$ in terms of $\Phi$ (and to four decimal places), and find the cutoff $c_J$ maximising Youden's index $J(c)$ together with its $(\mathrm{FPR}, \mathrm{TPR})$ and maximal value $J(c_J)$.
   (b) Suppose this marker is deployed in a cohort with disease prevalence $\pi = 0.20$ and equal misclassification costs $C_{\mathrm{FP}} = C_{\mathrm{FN}} = 1$. Find the Bayes-optimal cutoff $c^*$, verify that it strictly lowers expected misclassification cost relative to $c_J$, and explain geometrically why $c^* > c_J$.

::: {.callout-tip collapse="true" title="Answer"}

(a) With $\mu_0 = 0, \sigma_0 = 1$ and $\mu_1 = 2, \sigma_1 = 1$, the binormal parameters are $a = 2$ and $b = 1$, giving $\mathrm{ROC}(u) = \Phi\bigl(2 + \Phi^{-1}(u)\bigr)$ and $\mathrm{AUC} = \Phi\bigl(2/\sqrt{1^2 + 1^2}\bigr) = \Phi(\sqrt{2}) \approx 0.9214$. Setting the likelihood ratio $\Lambda(c) = f_1(c)/f_0(c) = \exp\bigl(-(c - 2)^2/2 + c^2/2\bigr) = \exp(2c - 2)$ equal to $1$ yields the Youden-optimal cutoff $c_J = 1$, where $\mathrm{FPR}(1) = \Phi(-1) \approx 0.1587$, $\mathrm{TPR}(1) = \Phi(1) \approx 0.8413$, and $J(1) = \Phi(1) - \Phi(-1) = 2\Phi(1) - 1 \approx 0.6827$.

(b) At $\pi = 0.20$ and $C_{\mathrm{FP}} = C_{\mathrm{FN}} = 1$, the iso-performance slope is $m^* = \frac{(1 - 0.20) \times 1}{0.20 \times 1} = 4$. Equating $\Lambda(c^*) = \exp(2c^* - 2) = 4$ gives $2c^* - 2 = 2\ln 2$, so $c^* = 1 + \ln 2 \approx 1.6931 > c_J$. At $c^*$, $\mathrm{FPR}(c^*) = \Phi(-1 - \ln 2) \approx 0.0452$ and $\mathrm{TPR}(c^*) = \Phi(1 - \ln 2) \approx 0.6205$, giving expected cost $0.80(0.045214) + 0.20(1 - 0.620522) \approx 0.1121$, strictly below the expected cost at $c_J = 1$, which is $0.80(0.158655) + 0.20(0.158655) \approx 0.1587$. Geometrically, because unaffected controls outnumber cases four to one, tangency with slope $m^* = 4$ occurs lower and further left on the concave ROC curve than tangency with unit slope $m = 1$, requiring a stricter score cutoff.

:::

2. Two candidate biomarkers are measured on the *same* validation cohort of $n_1 = 50$ cases and $n_0 = 50$ controls, producing empirical areas $\widehat{\mathrm{AUC}}_1 = 0.82$ and $\widehat{\mathrm{AUC}}_2 = 0.76$ with DeLong covariance matrix entries $\widehat{\Sigma}_{11} = 0.0016$, $\widehat{\Sigma}_{22} = 0.0025$ and $\widehat{\Sigma}_{12} = 0.0016$. Compare the two-sided $z$-statistic for $H_0\colon \mathrm{AUC}_1 = \mathrm{AUC}_2$ computed properly from the paired DeLong covariance against the naive $z$-statistic that treats the two curves as independent.

::: {.callout-tip collapse="true" title="Answer"}

The observed difference is $\hat\theta_1 - \hat\theta_2 = 0.82 - 0.76 = 0.06$. Accounting for the paired design via DeLong's covariance gives $\widehat{\operatorname{Var}}(\hat\theta_1 - \hat\theta_2) = \widehat{\Sigma}_{11} + \widehat{\Sigma}_{22} - 2\widehat{\Sigma}_{12} = 0.0016 + 0.0025 - 2(0.0016) = 0.0009$, so $\widehat{\mathrm{SE}}_{\text{paired}} = \sqrt{0.0009} = 0.03$ and $Z_{\text{paired}} = 0.06 / 0.03 = 2.00$ (two-sided $p \approx 0.0455$, rejecting equality at the $5\%$ level). Mistakenly treating the two curves as independent omits $-2\widehat{\Sigma}_{12}$ (here correlation $0.0016 / (0.04 \times 0.05) = 0.80$), inflating the variance to $0.0016 + 0.0025 = 0.0041$, the standard error to $\sqrt{0.0041} \approx 0.0640$, and collapsing the test statistic to $Z_{\text{unpaired}} = 0.06 / \sqrt{0.0041} \approx 0.94$ (two-sided $p \approx 0.349$).

:::

3. Evaluating a continuous score $S$ on a held-out test set yields $\widehat{\mathrm{AUC}} = 0.24$, and at a specific cutoff $c_0$ the classifier has $(\widehat{\mathrm{FPR}}, \widehat{\mathrm{TPR}}) = (0.80, 0.20)$. Does $\widehat{\mathrm{AUC}} = 0.24 < 0.50$ imply that $S$ is less informative than random guessing? State the operating point and $\widehat{\mathrm{AUC}}$ obtained by reversing the score orientation ($S \mapsto -S$), and construct a randomised rule from the reversed cutoff and $(0, 0)$ that achieves $\widehat{\mathrm{FPR}} = 0.10$.

::: {.callout-tip collapse="true" title="Answer"}

No. An $\widehat{\mathrm{AUC}}$ of $0.24$ sits $0.26$ *below* $0.50$, showing substantial separation between the classes with the polarity reversed (higher values of $S$ actually indicate the negative class $D = 0$). Reversing every binary call at $c_0$ maps $(0.80, 0.20) \mapsto (1 - 0.80, 1 - 0.20) = (0.20, 0.80)$, and replacing $S$ by $-S$ reverses all pairwise comparisons while preserving ties ($\psi(-x, -y) = 1 - \psi(x, y)$), yielding $\widehat{\mathrm{AUC}}_{-S} = 1 - 0.24 = 0.76$. Mixing the reversed cutoff classifier at $(0.20, 0.80)$ with the conservative never-positive rule at $(0, 0)$ using weight $\lambda = 0.10 / 0.20 = 1/2$ (applying the reversed classifier on a fair coin flip and calling negative otherwise) achieves $(\widehat{\mathrm{FPR}}, \widehat{\mathrm{TPR}}) = \frac{1}{2}(0.20, 0.80) + \frac{1}{2}(0, 0) = (0.10, 0.40)$ along the ROC convex hull.

:::

## History

Receiver operating characteristic analysis emerged during and immediately after the Second World War in radar engineering, where electronic receivers had to distinguish reflected aircraft signals from background thermal noise across adjustable gain thresholds.{{cite:goncalves2014_roc}} (§1, p. 3){{cite:james_islr2013}} (Ch. 4, §4.4.2, p. 147) In 1954 Wesley W. Peterson, Theodore G. Birdsall and William C. Fox at the University of Michigan formalised statistical signal detectability theory, proving that the likelihood ratio $f_1(x)/f_0(x)$ is the optimal decision variable and equals the slope of the operating characteristic curve. Meanwhile, in 1950 William John Youden introduced his diagnostic rating index $J = \mathrm{Se} + \mathrm{Sp} - 1$ at the National Bureau of Standards,{{cite:dodge2008}} (p. 581){{cite:goncalves2014_roc}} (§2, p. 5) and Lee B. Lusted brought ROC plots into medical radiology in 1960, while David M. Green and John A. Swets popularised ROC curves, two-alternative forced-choice experiments and binormal psychophysical models in *Signal Detection Theory and Psychophysics* in 1966.{{cite:goncalves2014_roc}} (§1, p. 3){{cite:hanley_mcneil1982}} (Methods, p. 30; References, p. 36)

Mathematical unification with nonparametric rank statistics followed in 1975, when Donald Bamber proved in the *Journal of Mathematical Psychology* that the area below the trapezoidal empirical ROC curve equals the normalised Mann–Whitney $U$ statistic estimating $\mathbb{P}(X_1 > X_0) + \frac{1}{2}\mathbb{P}(X_1 = X_0)$ and derived its exact finite-sample $U$-statistic variance.{{cite:cleves2002_roc}} (§2.1, p. 282){{cite:hanley_mcneil1982}} (Methods, p. 30; References, p. 36) James A. Hanley and Barbara J. McNeil translated Bamber's equivalence into clinical radiology in 1982, introducing the $Q_1, Q_2$ variance representation and closed-form sample-size planning formulas,{{cite:hanley_mcneil1982}} (pp. 29–36) and in 1988 Elizabeth R. DeLong, David M. DeLong and Daniel L. Clarke-Pearson applied Pranab K. Sen's structural-components method in *Biometrics* to obtain fast, distribution-free covariance matrices for comparing two or more correlated ROC areas measured on the same patients.{{cite:cleves2002_roc}} (§2.1, pp. 282–283){{cite:stata_roccomp2025}} (Methods and formulas, pp. 12–13) Beginning in the late 1980s, Donna K. McClish and Margaret Sullivan Pepe developed partial-AUC inference and placement-value ROC regression,{{cite:pepe_longton_janes2009}} (§§1.2, 5.1, pp. 2–3, 9–10) while machine-learning researchers led by Foster Provost, Tom Fawcett, Jesse Davis and Mark Goadrich established ROC convex-hull analysis and clarified the exact relationship between ROC and precision–recall curves under severe class imbalance.{{cite:fawcett2006_roc}} (§§1, 6, pp. 861, 867–868){{cite:davis_goadrich2006}} (§§1, 3–5, pp. 233–238)
