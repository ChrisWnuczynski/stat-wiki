---
title: "Holm's step-down procedure"
subtitle: "Sequentially rejective Bonferroni procedure for strong family-wise error rate control under arbitrary dependence"
date: "2026-12-14"
categories: [Statistical inference]
summary: "Step-down rejection rule and monotonic Holm-adjusted p-values, proof of strong FWER control under arbitrary dependence, uniform dominance over Bonferroni, closed testing derivation, weighted Holm extension, comparison with Hochberg and Hommel step-up methods, worked m = 5 example, assumptions/limits, connections, and exercises."
---

## Lead context

Holm's step-down procedure—also known as the Holm–Bonferroni method or the sequentially rejective Bonferroni procedure—is a multiple hypothesis testing method that controls the family-wise error rate strongly at a prescribed significance level without assuming independence or any specific dependence structure among the test statistics. Rather than applying the same strict Bonferroni threshold to every hypothesis in a family, it orders the observed p-values from smallest to largest and compares each against a progressively less stringent threshold, stopping at the first non-rejection.

Because every hypothesis rejected by the standard Bonferroni correction is also rejected by Holm's procedure, while Holm's procedure can reject additional hypotheses whenever at least one p-value clears the initial hurdle, it is strictly and uniformly more powerful than Bonferroni under identical assumptions. It is a special case of the closed testing principle and serves as the default distribution-free benchmark for family-wise error rate control in clinical trials, post-hoc comparisons, and exploratory analyses with small to moderate numbers of hypotheses.

## Definition — Step-down rule, adjusted $p$-values, and strong FWER control

When $m$ null hypotheses $H_1, H_2, \dots, H_m$ are tested simultaneously at a nominal level $\alpha \in (0, 1)$, let $I_0 \subseteq \{1, \dots, m\}$ denote the unknown index set of true null hypotheses, with cardinality $m_0 = |I_0|$. A multiple testing procedure **controls the family-wise error rate (FWER) strongly** at level $\alpha$ if
$$
\operatorname{FWER} = P\!\left(\text{reject at least one } H_i \text{ with } i \in I_0\right) \le \alpha
$$
for every configuration of true and false null hypotheses (that is, for every $I_0 \subseteq \{1, \dots, m\}$), not merely under the global null $m_0 = m$.

The classical Bonferroni correction achieves strong FWER control by rejecting $H_i$ whenever $p_i \le \alpha / m$, relying only on Boole's inequality:
$$
\operatorname{FWER} = P\!\left(\bigcup_{i \in I_0} \left\{p_i \le \frac{\alpha}{m}\right\}\right) \le \sum_{i \in I_0} P\!\left(p_i \le \frac{\alpha}{m}\right) \le m_0 \cdot \frac{\alpha}{m} \le \alpha,
$$
provided every true null $p$-value is super-uniform ($P(p_i \le u) \le u$ for all $u \in [0, 1]$ and $i \in I_0$). Whenever $m_0 < m$, however, Bonferroni leaves a fraction $(1 - m_0 / m)\alpha$ of the allowable Type I error budget unused. Holm {{cite:holm1979}} showed that this wasted error budget can be reclaimed sequentially without adding any distributional or dependence assumption.

### Step-down rejection rule

Given $p$-values $p_1, \dots, p_m$ corresponding to $H_1, \dots, H_m$ and a target family-wise level $\alpha \in (0, 1)$, Holm's procedure {{cite:holm1979}} operates as follows:

1. **Order the $p$-values** in non-decreasing order:
   $$
   p_{(1)} \le p_{(2)} \le \dots \le p_{(m)},
   $$
   with corresponding hypotheses $H_{(1)}, H_{(2)}, \dots, H_{(m)}$.
2. **Step down sequentially** for $k = 1, 2, \dots, m$:
   - Compare $p_{(k)}$ with the threshold
     $$
     \alpha_k = \frac{\alpha}{m - k + 1}.
     $$
   - If $p_{(k)} \le \alpha_k$, reject $H_{(k)}$ and proceed to $k + 1$.
   - If $p_{(k)} > \alpha_k$, **stop immediately**: fail to reject $H_{(k)}, H_{(k+1)}, \dots, H_{(m)}$.

Equivalently, let $k^*$ be the smallest index $k \in \{1, \dots, m\}$ such that $p_{(k)} > \alpha / (m - k + 1)$. Holm's procedure rejects $H_{(1)}, \dots, H_{(k^* - 1)}$ and retains $H_{(k^*)}, \dots, H_{(m)}$ (rejecting all $m$ hypotheses if no such $k^*$ exists, and rejecting none if $k^* = 1$). Because the procedure starts at the most significant hypothesis ($k = 1$, smallest $p$-value) and steps downward in evidence strength until the first non-rejection, it is called a **step-down** procedure.

### Adjusted $p$-values

Rather than fixing $\alpha$ in advance, one can compute **Holm-adjusted $p$-values** $\tilde{p}_{(1)}, \dots, \tilde{p}_{(m)}$, where $\tilde{p}_{(k)}$ is the smallest family-wise level $\alpha$ at which $H_{(k)}$ would be rejected. Because rejecting $H_{(k)}$ requires $p_{(j)} \le \alpha / (m - j + 1)$ for every $j \le k$, we need $\alpha \ge (m - j + 1)\,p_{(j)}$ for all $j = 1, \dots, k$. Capping at $1$ gives
$$
\tilde{p}_{(k)} = \min\!\left(1,\; \max_{1 \le j \le k} (m - j + 1)\,p_{(j)}\right), \qquad k = 1, \dots, m,
$$
which can be computed recursively as
$$
\tilde{p}_{(1)} = \min(1,\, m\,p_{(1)}), \qquad \tilde{p}_{(k)} = \min\!\left(1,\, \max\!\left(\tilde{p}_{(k-1)},\; (m - k + 1)\,p_{(k)}\right)\right) \quad (k \ge 2).
$$
The cumulative maximum enforces monotonicity $\tilde{p}_{(1)} \le \tilde{p}_{(2)} \le \dots \le \tilde{p}_{(m)}$ so that $H_{(k)}$ is rejected at level $\alpha$ if and only if $\tilde{p}_{(k)} \le \alpha$.

### Proof of strong FWER control

**Theorem.** Suppose that for every true null hypothesis $i \in I_0$, the $p$-value satisfies $P(p_i \le u) \le u$ for all $u \in [0, 1]$. Then Holm's step-down procedure controls the family-wise error rate strongly at level $\alpha$: $\operatorname{FWER} \le \alpha$.

**Proof.** If $m_0 = |I_0| = 0$, no Type I error is possible and $\operatorname{FWER} = 0 \le \alpha$. Assume therefore that $m_0 \ge 1$. On the event $E$ that Holm's procedure rejects at least one true null hypothesis, let $k_0 \in \{1, \dots, m\}$ be the smallest rank among all true null hypotheses:
$$
H_{(k_0)} \in \{H_i : i \in I_0\} \qquad \text{and} \qquad H_{(1)}, \dots, H_{(k_0 - 1)} \text{ are all false nulls.}
$$
Because all $m_0$ true null hypotheses appear at positions $k_0, \dots, m$, at least $m_0$ hypotheses remain at or after step $k_0$:
$$
m - k_0 + 1 \ge m_0.
$$
For $E$ to occur, the step-down procedure must reject $H_{(k_0)}$ (otherwise it would stop at or before $k_0$, rejecting no true null). Rejecting $H_{(k_0)}$ implies
$$
p_{(k_0)} \le \frac{\alpha}{m - k_0 + 1} \le \frac{\alpha}{m_0}.
$$
Since $p_{(k_0)} = \min_{i \in I_0} p_i$, it follows that
$$
E \subseteq \left\{\min_{i \in I_0} p_i \le \frac{\alpha}{m_0}\right\} = \bigcup_{i \in I_0} \left\{p_i \le \frac{\alpha}{m_0}\right\}.
$$
Applying Boole's inequality and the super-uniformity of each true null $p$-value yields
$$
\operatorname{FWER} = P(E) \le \sum_{i \in I_0} P\!\left(p_i \le \frac{\alpha}{m_0}\right) \le m_0 \cdot \frac{\alpha}{m_0} = \alpha. \qquad \square
$$

## Properties — Dominance, closed testing, weights, and step-up alternatives

### Uniform dominance over Bonferroni and sharpness

Because $\alpha / (m - k + 1) \ge \alpha / m$ for every $k = 1, \dots, m$ (with strict inequality for $k \ge 2$), every hypothesis rejected by Bonferroni is rejected by Holm's procedure, and Holm's procedure can reject strictly more hypotheses whenever $p_{(1)} \le \alpha / m$ and some subsequent $p_{(k)}$ lies in $(\alpha / m,\; \alpha / (m - k + 1)]$. Moreover, the bound $\operatorname{FWER} \le \alpha$ is sharp: if $m - m_0$ false nulls always produce $p_i = 0$ and the $m_0$ true nulls have marginal $U(0, 1)$ $p$-values whose events $\{p_i \le \alpha / m_0\}$ are mutually disjoint, then Holm's procedure achieves $\operatorname{FWER} = \alpha$ exactly.

### Connection to the closed testing principle

Marcus, Peritz, and Gabriel {{cite:marcus_peritz_gabriel1976}} established the **closed testing principle**: form the closure $\mathcal{C} = \{H_I = \bigcap_{i \in I} H_i : \emptyset \neq I \subseteq \{1, \dots, m\}\}$ of all non-empty intersection hypotheses, test each $H_I$ with a valid local level-$\alpha$ test $\phi_I$, and reject an elementary hypothesis $H_i$ if and only if every intersection $H_I$ containing $H_i$ is rejected by its local test. Any closed testing procedure controls the FWER strongly at level $\alpha$, because a Type I error requires rejecting the true intersection hypothesis $H_{I_0}$, which occurs with probability at most $\alpha$.

Holm's step-down procedure is the exact shortcut to the closed testing procedure when each intersection hypothesis $H_I$ is tested by the local **Bonferroni test**
$$
\phi_I = \mathbf{1}\!\left\{\min_{i \in I} p_i \le \frac{\alpha}{|I|}\right\}.
$$
For any fixed $k$, the hardest-to-reject intersection containing $H_{(k)}$ that does not also contain an already-rejected hypothesis is $I = \{(k), (k+1), \dots, (m)\}$, which has size $|I| = m - k + 1$ and minimum $p$-value $p_{(k)}$. Thus $H_{(k)}$ survives all $2^{m-1}$ intersection tests if and only if $p_{(j)} \le \alpha / (m - j + 1)$ for every $j \le k$—reducing an exponential $2^m - 1$ family of tests to $O(m \log m)$ sorting plus a single linear pass.

### Weighted Holm procedure

Holm {{cite:holm1979}} also introduced a weighted extension that allocates pre-specified importance weights $w_1, \dots, w_m > 0$ across hypotheses (for example, prioritizing a primary endpoint over secondary endpoints in a clinical trial):

1. Compute the weighted ratios $q_i = p_i / w_i$ for $i = 1, \dots, m$ and order them as $q_{(1)} \le q_{(2)} \le \dots \le q_{(m)}$, with corresponding weights $w_{(1)}, \dots, w_{(m)}$ and hypotheses $H_{(1)}, \dots, H_{(m)}$.
2. At step $k = 1, \dots, m$, let $W_k = \sum_{j=k}^m w_{(j)}$ be the remaining weight sum. Reject $H_{(k)}$ if
   $$
   q_{(k)} \le \frac{\alpha}{W_k} \qquad \Longleftrightarrow \qquad p_{(k)} \le \alpha \cdot \frac{w_{(k)}}{\sum_{j=k}^m w_{(j)}};
   $$
   otherwise stop and retain $H_{(k)}, \dots, H_{(m)}$.

The proof of strong FWER control carries over verbatim: at the first true null index $k_0$, the remaining weight sum satisfies $W_{k_0} \ge \sum_{i \in I_0} w_i$, so
$$
\operatorname{FWER} \le \sum_{i \in I_0} P\!\left(p_i \le \alpha \cdot \frac{w_i}{\sum_{j \in I_0} w_j}\right) \le \alpha \cdot \frac{\sum_{i \in I_0} w_i}{\sum_{j \in I_0} w_j} = \alpha.
$$
Setting $w_1 = \dots = w_m = 1$ recovers the unweighted procedure.

### Comparison with step-up FWER procedures

Holm's step-down procedure sits at the base of a hierarchy of $p$-value-based FWER procedures that trade weaker dependence assumptions for greater power:

| Procedure | Direction | Dependence assumption | Threshold at rank $k$ | Power relative to Holm |
|---|---|---|---|---|
| Bonferroni | Single-step | Arbitrary | $\alpha / m$ | Uniformly dominated by Holm |
| Holm {{cite:holm1979}} | Step-down | Arbitrary | $\alpha / (m - k + 1)$ | Baseline |
| Hochberg {{cite:hochberg1988}} | Step-up | Independence / PRDS | $\alpha / (m - k + 1)$ | Uniformly $\ge$ Holm |
| Hommel {{cite:hommel1988}} | Closed Simes | Independence / PRDS | Closed Simes test | Uniformly $\ge$ Hochberg |

**Hochberg's step-up procedure** {{cite:hochberg1988}} uses the exact same sequence of thresholds $\alpha / (m - k + 1)$ as Holm, but inspects the ordered $p$-values in reverse order ($k = m, m - 1, \dots, 1$), finding the largest $k$ with $p_{(k)} \le \alpha / (m - k + 1)$ and rejecting $H_{(1)}, \dots, H_{(k)}$. Its adjusted $p$-values use a cumulative minimum from the right:
$$
\tilde{p}_{(k)}^{\text{Hoch}} = \min\!\left(1,\; \min_{k \le j \le m} (m - j + 1)\,p_{(j)}\right).
$$
Because step-up scanning can jump past a hypothesis with $p_{(1)} > \alpha / m$ whenever a larger rank clears its threshold, Hochberg uniformly dominates Holm in power—and **Hommel's procedure** {{cite:hommel1988}}, the full closed Simes test, uniformly dominates Hochberg. However, both Hochberg and Hommel rely on Simes' inequality, which holds under independence or positive regression dependence on a subset (PRDS), and can fail to control the FWER under arbitrary negative dependence. Holm's procedure requires no such assumption.

## Worked example

Suppose a clinical study evaluates $m = 5$ secondary endpoints at family-wise significance level $\alpha = 0.05$, yielding two-sided $p$-values:

- $H_1$ (systolic blood pressure): $p_1 = 0.008$
- $H_2$ (diastolic blood pressure): $p_2 = 0.012$
- $H_3$ (LDL cholesterol): $p_3 = 0.015$
- $H_4$ (fasting glucose): $p_4 = 0.042$
- $H_5$ (resting heart rate): $p_5 = 0.180$

These are already ordered from smallest to largest. Comparing each $p_{(k)}$ against both the Holm threshold $\alpha / (m - k + 1)$ and the fixed Bonferroni threshold $\alpha / 5 = 0.010$ produces:

| Rank $k$ | Hypothesis | Raw $p_{(k)}$ | Multiplier $m - k + 1$ | Holm threshold | Raw product $(m - k + 1)p_{(k)}$ | Holm $\tilde{p}_{(k)}$ | Bonferroni $\tilde{p}^{\text{Bonf}}_{(k)}$ | Holm decision |
|---|---|---|---|---|---|---|---|---|
| 1 | $H_1$ | 0.008 | 5 | 0.0100 | 0.040 | 0.040 | 0.040 | Reject |
| 2 | $H_2$ | 0.012 | 4 | 0.0125 | 0.048 | 0.048 | 0.060 | Reject |
| 3 | $H_3$ | 0.015 | 3 | 0.0167 | 0.045 | 0.048 | 0.075 | Reject |
| 4 | $H_4$ | 0.042 | 2 | 0.0250 | 0.084 | 0.084 | 0.210 | Retain (stop) |
| 5 | $H_5$ | 0.180 | 1 | 0.0500 | 0.180 | 0.180 | 0.900 | Retain |

Three details stand out in this table:

1. **Power gain over Bonferroni.** Standard Bonferroni rejects only $H_1$ (since $0.012 > 0.010$ and $0.015 > 0.010$), whereas Holm's procedure rejects $H_1$, $H_2$, and $H_3$ while maintaining the exact same $\operatorname{FWER} \le 0.05$ guarantee under arbitrary dependence.
2. **Monotonicity enforcement.** At $k = 3$, the raw product $3 \times 0.015 = 0.045$ is smaller than the preceding adjusted value $\tilde{p}_{(2)} = 0.048$. Taking the cumulative maximum gives $\tilde{p}_{(3)} = \max(0.048, 0.045) = 0.048$.
3. **Stopping rule.** At $k = 4$, $p_{(4)} = 0.042 > 0.0250$, so the procedure halts and retains both $H_4$ and $H_5$.

## Assumptions and limits

1. **Valid marginal $p$-values.** Strong FWER control requires every true null $p$-value to be super-uniform ($P(p_i \le u) \le u$). If single-test assumptions fail—for example, if a parametric test assumes a [normal distribution](normal-distribution.qmd) under heavy skew, or a repeated-measures $F$-test violates sphericity as detected by [Mauchly's sphericity test](mauchly-s-sphericity-test.qmd)—the resulting $p$-values can be anti-conservative and Holm's adjustment cannot repair them.
2. **Simultaneous confidence intervals.** Although Holm uniformly dominates Bonferroni for hypothesis testing under identical assumptions, inverting a step-down test does not generally yield simple closed-form marginal [confidence intervals](confidence-interval.qmd), whereas single-step Bonferroni directly produces symmetric intervals at marginal level $1 - \alpha / m$.
3. **Large-$m$ regimes and FDR.** Like all FWER procedures, Holm's initial threshold is $\alpha / m$, which becomes extremely stringent when $m$ is in the hundreds or thousands. In high-dimensional exploratory settings where a small proportion of false discoveries is tolerable, controlling the false discovery rate (FDR) is typically more appropriate than FWER control.
4. **Logical restrictions among hypotheses.** When hypotheses obey logical constraints—for instance, pairwise comparisons of means where $\mu_1 = \mu_2$ and $\mu_2 = \mu_3$ together imply $\mu_1 = \mu_3$—not every subset $I$ can be the true null set $I_0$, so Shaffer's refinement can reduce the denominator $m - k + 1$ further while preserving strong FWER control.

## Connections

- **[Confidence interval](confidence-interval.qmd):** Single-step Bonferroni easily inverts into simultaneous marginal confidence intervals at level $1 - \alpha / m$, whereas Holm's step-down procedure is preferred whenever the goal is hypothesis testing rather than interval estimation.
- **[Paired samples](paired-samples.qmd) and [correlation](correlation.qmd):** Holm's procedure is routinely applied to families of paired-sample tests, correlation matrices, and post-hoc pairwise contrasts following an omnibus test.
- **[Grubbs' test](grubbs-test.qmd) and [runs test](runs-test.qmd):** Diagnostic batteries that screen multiple series for outliers or non-randomness frequently apply Holm's step-down adjustment to maintain family-wise error control across all checks.
- **[Mauchly's sphericity test](mauchly-s-sphericity-test.qmd):** Because Holm's guarantee relies on valid marginal $p$-values, checking or correcting underlying test assumptions (such as sphericity in repeated-measures designs) remains essential before applying multiplicity adjustments.

## Check yourself

### Exercise 1: Step-down versus step-up separation

Four null hypotheses yield $p$-values $p_1 = 0.014$, $p_2 = 0.016$, $p_3 = 0.060$, and $p_4 = 0.250$ at family-wise significance level $\alpha = 0.05$.

1. Compute the Holm-adjusted $p$-values and determine which hypotheses Holm's step-down procedure rejects.
2. Compute the Hochberg-adjusted $p$-values and determine which hypotheses Hochberg's step-up procedure rejects.
3. Explain why the two procedures disagree and what assumption is needed to justify Hochberg's rejections.

::: {.callout-tip collapse="true"}
### Answer

1. **Holm's step-down procedure:** The ordered $p$-values are $p_{(1)} = 0.014$, $p_{(2)} = 0.016$, $p_{(3)} = 0.060$, $p_{(4)} = 0.250$, with thresholds $\alpha / 4 = 0.0125$, $\alpha / 3 \approx 0.0167$, $\alpha / 2 = 0.025$, and $\alpha / 1 = 0.050$. At $k = 1$, $p_{(1)} = 0.014 > 0.0125$, so Holm stops immediately and rejects **no** hypotheses. The Holm-adjusted $p$-values are:
   - $\tilde{p}_{(1)} = 4 \times 0.014 = 0.056$,
   - $\tilde{p}_{(2)} = \max(0.056,\; 3 \times 0.016) = \max(0.056, 0.048) = 0.056$,
   - $\tilde{p}_{(3)} = \max(0.056,\; 2 \times 0.060) = 0.120$,
   - $\tilde{p}_{(4)} = \max(0.120,\; 1 \times 0.250) = 0.250$.
2. **Hochberg's step-up procedure:** Scanning from $k = 4$ downward, $p_{(4)} = 0.250 > 0.050$ and $p_{(3)} = 0.060 > 0.025$, but at $k = 2$, $p_{(2)} = 0.016 \le 0.05 / 3 \approx 0.0167$. Hochberg therefore rejects **both** $H_1$ and $H_2$. Its adjusted $p$-values (cumulative minimum from the right) are $\tilde{p}_{(4)}^{\text{Hoch}} = 0.250$, $\tilde{p}_{(3)}^{\text{Hoch}} = 0.120$, $\tilde{p}_{(2)}^{\text{Hoch}} = \min(0.120, 0.048) = 0.048$, and $\tilde{p}_{(1)}^{\text{Hoch}} = \min(0.048, 0.056) = 0.048$.
3. **Reason for disagreement:** Holm's step-down rule cannot advance past $k = 1$ unless $p_{(1)} \le \alpha / m$, whereas Hochberg's step-up rule allows a small $p_{(2)} \le \alpha / (m - 1)$ to pull $H_{(1)}$ into the rejection set. Justifying Hochberg's FWER control requires independence or positive regression dependence on a subset (PRDS) among the test statistics, whereas Holm requires no dependence assumption.
:::

### Exercise 2: Weighted Holm procedure

A trial tests $m = 3$ hypotheses with pre-specified weights $w_1 = 3$, $w_2 = 1$, $w_3 = 1$ at $\alpha = 0.05$, and observes $p_1 = 0.028$, $p_2 = 0.018$, and $p_3 = 0.040$.

1. Apply the weighted Holm procedure and determine which hypotheses are rejected.
2. Compare the result with the unweighted Holm procedure on the same three $p$-values.

::: {.callout-tip collapse="true"}
### Answer

1. **Weighted Holm:** The weighted ratios are $q_1 = 0.028 / 3 \approx 0.00933$, $q_2 = 0.018 / 1 = 0.018$, and $q_3 = 0.040 / 1 = 0.040$, so the ordering is $(H_1, H_2, H_3)$:
   - $k = 1$: remaining weight $W_1 = 3 + 1 + 1 = 5$, threshold $\alpha / W_1 = 0.05 / 5 = 0.010$ (equivalently $p_1 \le 0.030$). Since $q_1 \approx 0.00933 \le 0.010$, **reject** $H_1$.
   - $k = 2$: remaining weight $W_2 = 1 + 1 = 2$, threshold $\alpha / W_2 = 0.05 / 2 = 0.025$. Since $q_2 = 0.018 \le 0.025$, **reject** $H_2$.
   - $k = 3$: remaining weight $W_3 = 1$, threshold $\alpha / W_3 = 0.05 / 1 = 0.050$. Since $q_3 = 0.040 \le 0.050$, **reject** $H_3$.
   Thus the weighted Holm procedure rejects **all three** hypotheses.
2. **Unweighted Holm:** Ordering the raw $p$-values gives $p_{(1)} = 0.018$, $p_{(2)} = 0.028$, $p_{(3)} = 0.040$. At $k = 1$, $p_{(1)} = 0.018 > 0.05 / 3 \approx 0.0167$, so unweighted Holm stops immediately and rejects **none** of the hypotheses. Pre-specifying higher weight on $H_1$ allowed $H_1$ to clear the first hurdle and recycled its weight to $H_2$ and $H_3$.
:::

### Exercise 3: Sharpness of Holm's FWER bound

Consider $m = 3$ hypotheses at $\alpha = 0.05$ where $H_1$ is false with $p_1 = 0$ deterministically, while $H_2$ and $H_3$ are true nulls with marginal $U(0, 1)$ $p$-values constructed so that the events $\{p_2 \le 0.025\}$ and $\{p_3 \le 0.025\}$ are mutually exclusive.

1. Compute the exact FWER of Holm's step-down procedure.
2. Compute the exact FWER of the standard Bonferroni correction under the same configuration.

::: {.callout-tip collapse="true"}
### Answer

1. **Holm's FWER:** Because $p_1 = 0 \le 0.05 / 3$, Holm always rejects $H_1$ at step 1, leaving $H_2$ and $H_3$ to face threshold $\alpha / 2 = 0.025$ at step 2. A Type I error occurs if and only if $\min(p_2, p_3) \le 0.025$, which is the disjoint union $\{p_2 \le 0.025\} \cup \{p_3 \le 0.025\}$. Therefore
   $$
   \operatorname{FWER}_{\text{Holm}} = P(p_2 \le 0.025) + P(p_3 \le 0.025) = 0.025 + 0.025 = 0.05 = \alpha.
   $$
2. **Bonferroni's FWER:** Bonferroni tests $H_2$ and $H_3$ at threshold $\alpha / 3 = 1 / 60 \approx 0.0167$. Since $\{p_2 \le 1/60\} \subseteq \{p_2 \le 0.025\}$ and $\{p_3 \le 1/60\} \subseteq \{p_3 \le 0.025\}$ are also disjoint,
   $$
   \operatorname{FWER}_{\text{Bonf}} = \frac{1}{60} + \frac{1}{60} = \frac{1}{30} \approx 0.0333 = \frac{2}{3}\alpha < \alpha.
   $$
   This shows that Holm's FWER bound is sharp while Bonferroni leaves $(1 - m_0 / m)\alpha = \alpha / 3$ of the error budget unused.
:::
