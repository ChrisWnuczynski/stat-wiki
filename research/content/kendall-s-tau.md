## Lead context

Where the Pearson [correlation](correlation.qmd) measures straight-line clustering on the original numerical scales and [Spearman's rank correlation coefficient](spearman-s-rank-correlation-coefficient.qmd) applies that linear formula to sample [rankings](ranking.qmd), this summary works directly on pairwise orderings: across every unordered pair of observations, it subtracts the proportion of discordant pairs — those ordered in opposite directions on the two variables — from the proportion of concordant pairs ordered in the same direction.{{cite:nelsen2006}} (Ch. 5, §5.1.1, eqs. 5.1.1–5.1.2, p. 158){{cite:dodge2008}} (pp. 278–279) Plus one indicates complete monotone agreement, minus one indicates complete monotone reversal, and zero indicates an exact balance between concordant and discordant pairs, which holds whenever the two variables are [independent](independent-random-variables.qmd) with continuous marginals.{{cite:nelsen2006}} (Ch. 5, §5.1.2, Def. 5.1.7 & Thm. 5.1.8, pp. 168–169)

Because each pair enters only through the signs of its coordinate differences, the coefficient is invariant under strictly increasing transformations of either variable and resists high-leverage [outliers](outlier.qmd) that distort sample means and standard deviations.{{cite:nelsen2006}} (Ch. 5, §5.1.2, Thm. 5.1.8, p. 169){{cite:helsel_hirsch2002}} (Ch. 8, §§8.2, 8.4, pp. 212, 218–219) For continuous random variables, its population functional depends on the joint distribution exclusively through the underlying copula,{{cite:nelsen2006}} (Ch. 5, §5.1.1, Thm. 5.1.3, eq. 5.1.7, p. 161) and across the entire class of continuous bivariate elliptical and meta-elliptical distributions — including heavy-tailed Student families alongside the [multivariate normal distribution](multivariate-normal-distribution.qmd) — it relates to the dispersion correlation parameter through Greiner's exact arcsine identity.{{cite:fang_fang_kotz2002}} (§3.1, Thm. 3.1, eq. 3.3, p. 8)

Statistically, the untied sample estimator is a symmetric second-order Hoeffding U-statistic, making it an exact [unbiased estimator](unbiased-estimator.qmd) of its population counterpart with closed-form finite-sample null [variance](variance.qmd) and root-sample-size asymptotic normality via linear projection.{{cite:vandervaart1998}} (Ch. 12, §12.1, Thm. 12.3 & Ex. 12.5, pp. 161–165) When discrete or [ordinal responses](ordinal-responses.qmd) create ties, standardisations due to Maurice G. Kendall and Alan Stuart adjust the denominator for tied pairs or [contingency table](contingency-tables.qmd) dimensions,{{cite:agresti2002}} (Ch. 2, Prob. 2.37, p. 68){{cite:berry_johnston_zahran_mielke2009}} (pp. 1144–1145) while merge-sort inversion counting reduces exact evaluation from quadratic pair enumeration to log-linear time.{{cite:sepulveda2025_kendallknight}} (pp. 1, 3–5)

## Motivating example — Leverage distortion and nonlinear monotone curves

Linear product-moment correlation conflates two distinct features of bivariate data: whether $Y$ rises consistently with $X$, and whether that rise follows a straight line free of extreme spacing.{{cite:helsel_hirsch2002}} (Ch. 8, §§8.1.1, 8.4, pp. 210–211, 218–219) Consider two contrasting paired datasets where rank-based concordance and linear correlation diverge sharply.

First, examine five noiseless paired measurements lying on a strictly increasing base-$10$ exponential curve, $(x_i, y_i) = (i, 10^{i-1})$ for $i = 1, 2, 3, 4, 5$, namely $(1, 1)$, $(2, 10)$, $(3, 100)$, $(4, 1000)$ and $(5, 10{,}000)$. Every increase in $x$ produces a strict increase in $y$: all $\binom{5}{2} = 10$ unordered pairs satisfy $(x_j - x_i)(y_j - y_i) > 0$, giving $C = 10$ concordant pairs and $D = 0$ discordant pairs. Both Kendall's $\tau_a = (10 - 0)/10 = 1$ and Spearman's $\rho_S = 1$ report deterministic monotone agreement, whereas the [sample correlation coefficient](sample-correlation-coefficient.qmd) evaluates $\bar{x} = 3$, $\bar{y} = 2222.2$, $\sum_{i=1}^5 (x_i - \bar{x})(y_i - \bar{y}) = 20{,}988$, $\sum_{i=1}^5 (x_i - \bar{x})^2 = 10$ and $\sum_{i=1}^5 (y_i - \bar{y})^2 = 381{,}596{,}184/5$, diluting Pearson's $r$ to $20{,}988 / \sqrt{763{,}192{,}368} \approx 0.760$ solely because exponential growth bends upward away from a straight line.{{cite:helsel_hirsch2002}} (Ch. 8, §8.1.1, pp. 210–211)

Second, consider the ten-observation hydrologic dataset analysed by Dennis R. Helsel and Robert M. Hirsch, ordered by increasing $x$:{{cite:helsel_hirsch2002}} (Ch. 8, §§8.2.2, 8.3–8.4, Example 1, pp. 214–219)

| Index $i$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ | $8$ | $9$ | $10$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $x_i$ | $2$ | $24$ | $99$ | $197$ | $377$ | $544$ | $632$ | $3452$ | $6587$ | $53{,}170$ |
| $y_i$ | $1.22$ | $2.20$ | $4.80$ | $1.28$ | $1.97$ | $1.46$ | $2.64$ | $2.34$ | $4.84$ | $2.96$ |
| Concordant $j > i$ | $9$ | $5$ | $1$ | $6$ | $4$ | $4$ | $2$ | $2$ | $0$ | $0$ |
| Discordant $j > i$ | $0$ | $3$ | $6$ | $0$ | $1$ | $0$ | $1$ | $0$ | $1$ | $0$ |

Across the $\binom{10}{2} = 45$ distinct pairs, $C = 9 + 5 + 1 + 6 + 4 + 4 + 2 + 2 + 0 + 0 = 33$ pairs are concordant ($33/45 = 11/15 \approx 0.733$ empirical concordance probability) and $D = 0 + 3 + 6 + 0 + 1 + 0 + 1 + 0 + 1 + 0 = 12$ pairs are discordant ($12/45 = 4/15 \approx 0.267$), yielding net concordance $S = C - D = 21$.{{cite:helsel_hirsch2002}} (Ch. 8, §8.2.2, p. 215) Comparing the two summaries side by side exposes the effect of the tenth point $(53{,}170,\, 2.96)$:

| Regime | Sample size $n$ | Pairs $(C, D)$ | Kendall $\tau_a$ | Spearman $\rho_S$ | Pearson $r$ |
|---|---:|---:|---:|---:|---:|
| Exponential curve $(i, 10^{i-1})$ | $5$ | $(10, 0)$ | $1$ | $1$ | $0.760$ |
| Hydrologic sample with outlier $x_{10} = 53{,}170$ | $10$ | $(33, 12)$ | $7/15 \approx 0.467$ | $97/165 \approx 0.588$ | $0.174$ |
| Same sample with $x_{10}$ rescaled to $7500$ | $10$ | $(33, 12)$ | $7/15 \approx 0.467$ | $97/165 \approx 0.588$ | $0.476$ |

In the hydrologic sample, observation $10$ sits more than eight times above the ninth largest $x$-value ($6587$) while pairing with an intermediate $y$-value ($2.96$), inflating the sample standard deviation of $x$ to $s_x \approx 16{,}531.6$ around $\bar{x} = 6508.4$ and collapsing Pearson's $r$ to $0.174$ (two-sided $t$-test $p \approx 0.63$).{{cite:helsel_hirsch2002}} (Ch. 8, §8.4, p. 219) Moving $x_{10}$ inward from $53{,}170$ to $7500$ preserves every pairwise ordering — leaving $C = 33$, $D = 12$, $\tau_a = 7/15 \approx 0.467$ (exact two-sided $p \approx 0.073$) and $\rho_S = 97/165 \approx 0.588$ completely unchanged — while Pearson's $r$ nearly triples to $0.476$. Moreover, $\tau_a = 7/15$ carries an immediate operational reading: a randomly drawn pair of distinct sites is $46.7$ percentage points more likely to change in the same direction on $x$ and $y$ ($73.3\%$) than in opposite directions ($26.7\%$).{{cite:nelsen2006}} (Ch. 5, §5.1.1, p. 158)

## Intuition

Take $n$ paired observations $(x_1, y_1), \dots, (x_n, y_n)$ with no tied values on either coordinate, and inspect every unordered pair $\{i, j\}$ ($1 \le i < j \le n$), of which there are $n_0 = \binom{n}{2} = \frac{1}{2}n(n - 1)$. Plotting the two points $(x_i, y_i)$ and $(x_j, y_j)$ in the plane, the line segment joining them has positive slope when $(x_i - x_j)(y_i - y_j) > 0$ (**concordant**) and negative slope when $(x_i - x_j)(y_i - y_j) < 0$ (**discordant**).{{cite:nelsen2006}} (Ch. 5, §5.1, pp. 157–158){{cite:vandervaart1998}} (Ch. 12, §12.1, Ex. 12.5 & Fig. 12.1, pp. 164–165)

Let $C$ count the concordant pairs and $D$ count the discordant pairs. Without ties, every pair is either concordant or discordant, so $C + D = n_0$. Drawing one unordered pair $\{i, j\}$ uniformly at random from the $n_0$ possibilities assigns empirical concordance probability $\hat{\Pi}_c = C/n_0$ and discordance probability $\hat{\Pi}_d = D/n_0 = 1 - \hat{\Pi}_c$. Kendall's $\tau_a$ is simply the difference between these two probabilities:{{cite:nelsen2006}} (Ch. 5, §5.1.1, eq. 5.1.1, p. 158)

$$\tau_a = \frac{C - D}{n_0} = \hat{\Pi}_c - \hat{\Pi}_d = 2\hat{\Pi}_c - 1 = 1 - 2\hat{\Pi}_d.$$

Solving back gives $\hat{\Pi}_c = \frac{1 + \tau_a}{2}$ and $\hat{\Pi}_d = \frac{1 - \tau_a}{2}$: when $\tau_a = 0.50$, three quarters of all observation pairs agree in order ($\hat{\Pi}_c = 0.75$) and one quarter disagree ($\hat{\Pi}_d = 0.25$). Unlike Spearman's $\rho_S$, whose rank-difference formula weights a swap between ranks $1$ and $n$ far more heavily than an adjacent swap, Kendall's $\tau_a$ treats every pairwise disagreement equally — analogous to how the [sign test](sign-test.qmd) weights all positive paired differences equally whereas the [Wilcoxon signed-rank test](wilcoxon-signed-rank-test.qmd) weights them by rank magnitude.{{cite:helsel_hirsch2002}} (Ch. 8, §8.3, p. 217)

This equal-weight pairwise structure connects $\tau_a$ directly to combinatorics on permutations. Sort the $n$ observations so that $x_{(1)} < x_{(2)} < \cdots < x_{(n)}$, and let $\pi = (\pi_1, \dots, \pi_n)$ be the resulting sequence of $y$-ranks. A pair $i < j$ is discordant if and only if $\pi_i > \pi_j$, which in combinatorics is an **inversion** of the permutation $\pi$.{{cite:dodge2008}} (p. 278){{cite:sepulveda2025_kendallknight}} (p. 3) Because adjacent-transposition sorting (bubble sort or insertion sort) removes at most one inversion per swap and always finds an adjacent out-of-order pair whenever $D > 0$, the discordant count $D$ equals the minimum number of adjacent swaps needed to sort $\pi$ into $(1, 2, \dots, n)$ — the **Kendall tau distance** on the symmetric group $\mathfrak{S}_n$. Substituting $C = n_0 - D$ into $(C - D)/n_0$ yields the affine inversion identity{{cite:dodge2008}} (p. 278){{cite:sepulveda2025_kendallknight}} (p. 3)

$$\tau_a = 1 - \frac{2D}{\binom{n}{2}} = 1 - \frac{4D}{n(n - 1)}.$$

## Definition

### Population functional

Let $(X, Y)$ be a pair of real-valued random variables with joint distribution $H$, and let $(X_1, Y_1)$ and $(X_2, Y_2)$ be independent and identically distributed copies drawn from $H$. Define the sign function $\operatorname{sgn}(u)$ to equal $+1$ for $u > 0$, $0$ for $u = 0$, and $-1$ for $u < 0$. The population **Kendall's tau** (often written $\tau$ or $\tau_a$ when distinguishing tied populations) is the difference between the probability of concordance and the probability of discordance:{{cite:nelsen2006}} (Ch. 5, §5.1.1, eq. 5.1.2, p. 158){{cite:fang_fang_kotz2002}} (§3.1, eq. 3.2, p. 8)

$$\tau = \mathbb{P}\!\bigl((X_1 - X_2)(Y_1 - Y_2) > 0\bigr) - \mathbb{P}\!\bigl((X_1 - X_2)(Y_1 - Y_2) < 0\bigr) = \E\!\left[\operatorname{sgn}(X_1 - X_2)\operatorname{sgn}(Y_1 - Y_2)\right].$$

Writing $\Pi_c = \mathbb{P}\bigl((X_1 - X_2)(Y_1 - Y_2) > 0\bigr)$ and $\Pi_d = \mathbb{P}\bigl((X_1 - X_2)(Y_1 - Y_2) < 0\bigr)$, the parameter equals $\tau = \Pi_c - \Pi_d$.{{cite:agresti2002}} (Ch. 2, §2.4.3, p. 58) When $X$ and $Y$ have continuous marginal distributions, ties occur with probability zero ($\mathbb{P}(X_1 = X_2 \text{ or } Y_1 = Y_2) = 0$), so $\Pi_c + \Pi_d = 1$ and $\tau = 2\Pi_c - 1 = 1 - 2\Pi_d$.{{cite:nelsen2006}} (Ch. 5, §5.1.1, eq. 5.1.5, p. 159) Notice also that $\E[\operatorname{sgn}(X_1 - X_2)] = \E[\operatorname{sgn}(Y_1 - Y_2)] = 0$ by exchangeability of the two independent copies, so $\tau = \Cov\bigl(\operatorname{sgn}(X_1 - X_2),\, \operatorname{sgn}(Y_1 - Y_2)\bigr)$. If ties have positive probability, normalising this covariance by the marginal standard deviations of the two sign indicators produces the population counterpart of $\tau_b$, namely $(\Pi_c - \Pi_d)/\sqrt{(1 - \mathbb{P}(X_1 = X_2))(1 - \mathbb{P}(Y_1 = Y_2))}$, whereas conditioning on untied pairs yields Leo A. Goodman and William H. Kruskal's $\gamma = (\Pi_c - \Pi_d)/(\Pi_c + \Pi_d)$.{{cite:agresti2002}} (Ch. 2, §2.4.4, eq. 2.14, p. 59; Prob. 2.37, p. 68)

### Untied sample statistic ($\tau_a$)

Given paired observations $(X_1, Y_1), \dots, (X_n, Y_n)$ with $n \ge 2$, let $n_0 = \binom{n}{2} = \frac{1}{2}n(n - 1)$ be the total number of unordered pairs, and define

$$C = \sum_{1 \le i < j \le n} \mathbf{1}\!\bigl\{(X_i - X_j)(Y_i - Y_j) > 0\bigr\}, \qquad D = \sum_{1 \le i < j \le n} \mathbf{1}\!\bigl\{(X_i - X_j)(Y_i - Y_j) < 0\bigr\},$$

with Kendall score $S = C - D = \sum_{1 \le i < j \le n} \operatorname{sgn}(X_i - X_j)\operatorname{sgn}(Y_i - Y_j)$.{{cite:helsel_hirsch2002}} (Ch. 8, §8.2.1, eqs. 8.1–8.2, p. 213){{cite:berry_johnston_zahran_mielke2009}} (p. 1145) **Kendall's $\tau_a$** divides the net concordance score by all $n_0$ pairs:{{cite:nelsen2006}} (Ch. 5, §5.1.1, eq. 5.1.1, p. 158){{cite:agresti2002}} (Ch. 2, Note 2.4, p. 60)

$$\tau_a = \frac{C - D}{n_0} = \frac{2(C - D)}{n(n - 1)}.$$

### Tie-adjusted formulations ($\tau_b$ and Stuart's $\tau_c$)

When discrete measurements or grouped ordinal categories produce ties, the $n_0$ unordered pairs partition into five mutually exclusive classes: concordant pairs ($C$), discordant pairs ($D$), pairs tied on $X$ alone, pairs tied on $Y$ alone, and pairs tied on both $X$ and $Y$ ($n_{XY}$). Suppose the $X$ sample contains distinct values with tie-group multiplicities $t_1, \dots, t_g$ ($\sum_{u=1}^g t_u = n$) and the $Y$ sample contains distinct values with multiplicities $u_1, \dots, u_h$ ($\sum_{v=1}^h u_v = n$; untied singletons have $t_u = 1$ or $u_v = 1$ and contribute zero to $\binom{1}{2} = 0$). The total numbers of pairs tied on $X$ (whether or not also tied on $Y$) and tied on $Y$ are

$$n_X = \sum_{u=1}^g \binom{t_u}{2} = \frac{1}{2}\sum_{u=1}^g t_u(t_u - 1), \qquad n_Y = \sum_{v=1}^h \binom{u_v}{2} = \frac{1}{2}\sum_{v=1}^h u_v(u_v - 1),$$

satisfying the inclusion–exclusion identity $n_0 = C + D + n_X + n_Y - n_{XY}$, where $n_{XY} = \sum_{u,v} \binom{n_{uv}}{2}$ counts joint ties inside the same bivariate cell $(u, v)$.{{cite:agresti2002}} (Ch. 2, Prob. 2.37a, p. 68)

1. **Kendall's $\tau_b$.** Provided neither variable is constant ($n_X < n_0$ and $n_Y < n_0$), **Kendall's $\tau_b$** replaces $n_0$ by the geometric mean of the counts of $X$-untied pairs and $Y$-untied pairs:{{cite:agresti2002}} (Ch. 2, Prob. 2.37b, p. 68){{cite:sepulveda2025_kendallknight}} (pp. 2–3)

$$\tau_b = \frac{C - D}{\sqrt{(n_0 - n_X)(n_0 - n_Y)}}.$$

Equivalently, writing $e = n_X - n_{XY}$ for pairs tied on $X$ only and $f = n_Y - n_{XY}$ for pairs tied on $Y$ only, $n_0 - n_X = C + D + f$ and $n_0 - n_Y = C + D + e$, giving $\tau_b = (C - D)/\sqrt{(C + D + e)(C + D + f)}$.{{cite:sepulveda2025_kendallknight}} (p. 2) Geometrically, $\tau_b$ is the exact sample Pearson correlation between the $n(n - 1)$ ordered-pair sign indicators $a_{ij} = \operatorname{sgn}(X_i - X_j)$ and $b_{ij} = \operatorname{sgn}(Y_i - Y_j)$ ($i \neq j$), because $\sum_{i \neq j} a_{ij} = \sum_{i \neq j} b_{ij} = 0$, $\sum_{i \neq j} a_{ij}b_{ij} = 2(C - D)$, $\sum_{i \neq j} a_{ij}^2 = 2(n_0 - n_X)$ and $\sum_{i \neq j} b_{ij}^2 = 2(n_0 - n_Y)$.{{cite:agresti2002}} (Ch. 2, Prob. 2.37b, p. 68) By the Cauchy–Schwarz inequality, $\tau_b \in [-1, 1]$, attaining $\pm 1$ if and only if $a_{ij} = \pm b_{ij}$ for every pair — which requires the two variables to tie on the exact same pairs ($n_X = n_Y = n_{XY}$, possible in an $r \times c$ contingency table only when the active support is square with $r = c$ and strictly diagonal). When there are no ties ($n_X = n_Y = 0$), $\tau_b = \tau_a$.

2. **Stuart's $\tau_c$ (often called Kendall's $\tau_c$).** On a rectangular $r \times c$ ordinal [contingency table](contingency-tables.qmd) with $r \neq c$, at least $|r - c|$ categories cannot align along a single diagonal, preventing $|\tau_b|$ from ever reaching $1$. Noting that $|C - D|$ on an $r \times c$ table of total count $n$ cannot exceed $\frac{n^2(m - 1)}{2m}$ where $m = \min(r, c) \ge 2$ (attained when $n$ is a multiple of $m$ split evenly into $m$ diagonal blocks of size $n/m$), Alan Stuart normalised $C - D$ by this rectangular ceiling:{{cite:berry_johnston_zahran_mielke2009}} (pp. 1144–1145)

$$\tau_c = \frac{2m}{m - 1}\,\frac{C - D}{n^2}, \qquad m = \min(r, c).$$

When all $n$ observations are untied on both variables, $r = c = n$, so $m = n$ and $\frac{2n}{n - 1}\frac{C - D}{n^2} = \frac{2(C - D)}{n(n - 1)} = \tau_a$; thus both $\tau_b$ and $\tau_c$ collapse to $\tau_a$ in the continuous untied setting.{{cite:berry_johnston_zahran_mielke2009}} (p. 1144)

## Properties — Rank invariance, copula identity, U-statistic variance and Knight's O(n log n) algorithm

### Monotone invariance and copula representation

For any strictly increasing functions $\alpha$ on the support of $X$ and $\beta$ on the support of $Y$, $(X_i - X_j)$ and $(\alpha(X_i) - \alpha(X_j))$ have identical signs for every pair $(i, j)$, and likewise for $Y$ and $\beta(Y)$. Consequently, $\tau_a$, $\tau_b$, $\tau_c$ and population $\tau$ are all strictly invariant under strictly increasing marginal transformations ($\tau_{\alpha(X), \beta(Y)} = \tau_{X, Y}$), while reversing one coordinate via a strictly decreasing transformation negates the coefficient ($\tau_{-X, Y} = \tau_{X, -Y} = -\tau_{X, Y}$).{{cite:nelsen2006}} (Ch. 5, §5.1.2, Def. 5.1.7 & Thm. 5.1.8, pp. 168–169)

When $X$ and $Y$ are continuous with marginal distribution functions $F$ and $G$, Sklar's theorem expresses their joint distribution uniquely as $H(x, y) = C(F(x), G(y))$ for a bivariate copula $C\colon [0, 1]^2 \to [0, 1]$, the joint distribution function of the uniform probability-integral transforms $U = F(X)$ and $V = G(Y)$. Conditioning on $(X_1, Y_1)$ and applying $(u, v) = (F(x), G(y))$ gives $\mathbb{P}(X_2 < X_1, Y_2 < Y_1) = \iint_{[0,1]^2} C(u, v)\,dC(u, v)$ and $\mathbb{P}(X_2 > X_1, Y_2 > Y_1) = \iint_{[0,1]^2} [1 - u - v + C(u, v)]\,dC(u, v) = \iint_{[0,1]^2} C(u, v)\,dC(u, v)$ because $\E[U] = \E[V] = 1/2$. Summing the two regions yields $\Pi_c = 2\iint_{[0,1]^2} C(u, v)\,dC(u, v)$ and hence the copula identity:{{cite:nelsen2006}} (Ch. 5, §5.1.1, Thms. 5.1.1 & 5.1.3, eqs. 5.1.4, 5.1.7–5.1.8, pp. 159–162)

$$\tau = 4\iint_{[0,1]^2} C(u, v)\,dC(u, v) - 1 = 4\E\!\left[C(U, V)\right] - 1.$$

Under independence, $C(u, v) = uv$ and $4\int_0^1 \int_0^1 uv\,du\,dv - 1 = 4(1/4) - 1 = 0$; at the Fréchet–Hoeffding upper bound $M(u, v) = \min(u, v)$ ($Y$ almost surely a strictly increasing function of $X$), $4\int_0^1 u\,du - 1 = +1$; and at the lower bound $W(u, v) = \max(u + v - 1, 0)$ ($Y$ almost surely a strictly decreasing function of $X$), $\tau = -1$.{{cite:nelsen2006}} (Ch. 5, §5.1.1, Ex. 5.1, pp. 160–161; §5.1.2, Thm. 5.1.8, p. 169) For an Archimedean copula $C(u, v) = \varphi^{-1}(\varphi(u) + \varphi(v))$ with convex generator $\varphi$, the double integral simplifies to the one-dimensional generator integral $\tau = 1 + 4\int_0^1 \frac{\varphi(t)}{\varphi'(t)}\,dt$ — yielding, for example, $\tau = \theta/(\theta + 2)$ for the Clayton copula family ($\theta \ge -1$).{{cite:nelsen2006}} (Ch. 5, §5.1.1, Cor. 5.1.4 & Ex. 5.4, eq. 5.1.9, p. 163)

### Greiner's arcsine relation for bivariate normal and elliptical laws

Suppose $(Z_1, Z_2)$ follows a continuous bivariate elliptical distribution with location $(\mu_1, \mu_2)$, positive dispersion scales $(\sigma_1, \sigma_2)$ and dispersion correlation parameter $\rho \in (-1, 1)$ — or more generally suppose $(X, Y) = (F_1^{-1}(Q_g(Z_1)), F_2^{-1}(Q_g(Z_2)))$ has a continuous meta-elliptical distribution with arbitrary strictly increasing marginals $F_1, F_2$. Then population $\tau$ depends only on $\rho$ and is invariant across the radial generator family:{{cite:fang_fang_kotz2002}} (§3.1, Thm. 3.1, eq. 3.3, p. 8)

$$\tau = \frac{2}{\pi}\arcsin(\rho), \qquad \rho = \sin\!\left(\frac{\pi}{2}\tau\right).$$

To see directly where the arcsine arises in the Gaussian case, let $(X_1, Y_1), (X_2, Y_2)$ be independent bivariate normal vectors with correlation $\rho$. Their difference $(D_X, D_Y) = (X_1 - X_2, Y_1 - Y_2)$ is centred bivariate normal with correlation $\rho$, which admits the polar representation $(D_X/\sqrt{2}\sigma_1,\, D_Y/\sqrt{2}\sigma_2) \stackrel{d}{=} R(U\cos\phi + V\sin\phi,\, V)$ where $\phi = \arcsin(\rho) \in (-\pi/2, \pi/2)$ and $(U, V) = (\cos\Theta, \sin\Theta)$ has uniform angle $\Theta \sim \mathrm{Uniform}[-\pi, \pi)$. By radial symmetry, $\Pi_c = 2\,\mathbb{P}(D_X > 0, D_Y > 0) = 2\,\mathbb{P}(\cos(\Theta - \phi) > 0,\, \sin\Theta > 0) = 2\cdot\frac{\pi/2 + \phi}{2\pi} = \frac{1}{2} + \frac{\phi}{\pi}$, so $\tau = 2\Pi_c - 1 = \frac{2}{\pi}\arcsin(\rho)$. Because any continuous elliptical difference vector $(X_1 - X_2, Y_1 - Y_2) \stackrel{d}{=} \tilde{R} A (U, V)^\top$ shares the exact same angular distribution once radial scaling $\tilde{R} > 0$ cancels out of the sign product, the identical formula holds for multivariate $t$, symmetric Kotz and symmetric Pearson type II/VII laws — even when heavy tails render fourth or second moments infinite!{{cite:fang_fang_kotz2002}} (§2, Exs. 2.1–2.3, pp. 5–7; §3.1, Thm. 3.1, p. 8) By contrast, Spearman's $\rho_S$ equals $\frac{6}{\pi}\arcsin(\rho/2)$ under bivariate normality yet varies with the radial generator $g$ across non-Gaussian elliptical families.{{cite:fang_fang_kotz2002}} (§2, Thm. 2.2, eq. 2.7, p. 5) Inverting Greiner's relation as $\hat{\rho} = \sin\!\bigl(\frac{\pi}{2}\hat{\tau}\bigr)$ therefore yields a rank-based estimator of elliptical dispersion correlation that remains consistent and outlier-resistant under heavy tails.

### U-statistic structure, exact null variance and asymptotic normality

For an i.i.d. sample $Z_i = (X_i, Y_i)$ ($i = 1, \dots, n$), $\tau_a$ is a symmetric one-sample $U$-statistic of degree $r = 2$:

$$\tau_a = \frac{1}{\binom{n}{2}}\sum_{1 \le i < j \le n} h(Z_i, Z_j), \qquad h\bigl((x_1, y_1), (x_2, y_2)\bigr) = \operatorname{sgn}(x_1 - x_2)\operatorname{sgn}(y_1 - y_2).$$

By linearity of expectation, $\E[\tau_a] = \E[h(Z_1, Z_2)] = \tau$ for every $n \ge 2$ and every bivariate distribution, without continuity or normality assumptions.{{cite:vandervaart1998}} (Ch. 12, §12.1, p. 161) Let $\zeta_1 = \Cov(h(Z_1, Z_2), h(Z_1, Z_3)) = \Var(h_1(Z_1))$ where $h_1(z) = \E[h(z, Z_2)] - \tau$ is the first-order conditional kernel, and let $\zeta_2 = \Var(h(Z_1, Z_2))$. Counting pairs of index subsets $\{i, j\}$ and $\{i', j'\}$ that share $c = 1$ observation ($2(n - 2)$ partners per pair) versus $c = 2$ observations (the pair itself) gives the exact finite-sample $U$-statistic variance:{{cite:vandervaart1998}} (Ch. 12, §12.1, p. 163)

$$\Var(\tau_a) = \binom{n}{2}^{-1}\left[\binom{2}{1}\binom{n-2}{1}\zeta_1 + \binom{2}{2}\binom{n-2}{0}\zeta_2\right] = \frac{4(n - 2)}{n(n - 1)}\zeta_1 + \frac{2}{n(n - 1)}\zeta_2.$$

Under the null hypothesis that $X$ and $Y$ are independent with continuous marginal distribution functions $F$ and $G$, $\tau = 0$ and $h(Z_1, Z_2) \in \{-1, +1\}$ almost surely, so $\zeta_2 = \E[h(Z_1, Z_2)^2] = 1$. Meanwhile, conditioning on $Z_1 = (x, y)$ factors by independence as $h_1(x, y) = \E[\operatorname{sgn}(x - X_2)]\,\E[\operatorname{sgn}(y - Y_2)] = (2F(x) - 1)(2G(y) - 1)$. Since $2F(X_1) - 1$ and $2G(Y_1) - 1$ are independent $\mathrm{Uniform}(-1, 1)$ variables, each with mean $0$ and variance $\frac{1}{3}$, their product has variance $\zeta_1 = \frac{1}{3}\cdot\frac{1}{3} = \frac{1}{9}$. Substituting $\zeta_1 = 1/9$ and $\zeta_2 = 1$ into the exact $U$-statistic variance gives:{{cite:vandervaart1998}} (Ch. 12, §12.1, pp. 163–165){{cite:dodge2008}} (p. 279)

$$\Var_0(\tau_a) = \frac{4(n - 2)}{9n(n - 1)} + \frac{2}{n(n - 1)} = \frac{4n - 8 + 18}{9n(n - 1)} = \frac{2(2n + 5)}{9n(n - 1)}, \qquad \Var_0(C - D) = \binom{n}{2}^2 \Var_0(\tau_a) = \frac{n(n - 1)(2n + 5)}{18}.$$

Because $h$ is bounded ($|h| \le 1$, so $\E[h^2] \le 1 < \infty$), Hájek–Hoeffding projection expresses $\tau_a - \tau = \frac{2}{n}\sum_{i=1}^n h_1(Z_i) + R_n$ with remainder $\sqrt{n}R_n \xrightarrow{p} 0$. Whenever $\zeta_1 > 0$, the [central limit theorem](central-limit-theorem.qmd) and Slutsky's lemma yield root-$n$ asymptotic normality:{{cite:vandervaart1998}} (Ch. 12, §12.1, Thm. 12.3 & Ex. 12.5, pp. 162–165)

$$\sqrt{n}(\tau_a - \tau) \xrightarrow{d} \mathcal{N}(0,\, \sigma_\tau^2), \qquad \sigma_\tau^2 = 4\zeta_1 = 4\Var\!\bigl(h_1(X_1, Y_1)\bigr).$$

For continuous $(X, Y)$, writing $F^{\le}(x, y) = \mathbb{P}(X \le x, Y \le y)$ and $F^{\ge}(x, y) = \mathbb{P}(X > x, Y > y)$, the conditional concordance probability given $(x, y)$ is $F^{\le}(x, y) + F^{\ge}(x, y)$, so $h_1(x, y) = 2\bigl(F^{\le}(x, y) + F^{\ge}(x, y)\bigr) - 1 - \tau$ and $\sigma_\tau^2 = 16\,\Var\bigl(F^{\le}(X_1, Y_1) + F^{\ge}(X_1, Y_1)\bigr)$.{{cite:vandervaart1998}} (Ch. 12, §12.1, Ex. 12.5, p. 164) Under independence this reduces to $\sqrt{n}\tau_a \xrightarrow{d} \mathcal{N}(0, 4/9)$, making $Z = \tau_a / \sqrt{\frac{2(2n+5)}{9n(n-1)}}$ asymptotically standard normal and distribution-free across all continuous marginals.{{cite:vandervaart1998}} (Ch. 12, §12.1, Ex. 12.5, pp. 164–165) Against local bivariate normal alternatives $\rho_n = \delta/\sqrt{n}$, $\tau(\rho_n) \approx \frac{2}{\pi}\rho_n$ while asymptotic null standard deviation is $\frac{2}{3\sqrt{n}}$, giving Pitman [asymptotic relative efficiency](asymptotic-relative-efficiency.qmd) $((2/\pi)/(2/3))^2 = \frac{9}{\pi^2} \approx 0.912$ ($91.2\%$) relative to Pearson's $r$ at exact normality — a modest $8.8\%$ efficiency price for complete rank invariance and heavy-tail robustness.

### Conditional null variance under ties

When fixed marginal tie multiplicities $\{t_u\}_{u=1}^g$ on $X$ and $\{u_v\}_{v=1}^h$ on $Y$ are present, testing independence via a conditional [permutation test](a-permutation-test.qmd) pairs the $X$ values with a uniform random permutation $\Pi$ of the $Y$ values, so $S = C - D = \sum_{i < j} a_{ij} b_{\Pi(i)\Pi(j)}$ has exact conditional mean $\E_0[S] = 0$ by antisymmetry ($b_{lk} = -b_{kl}$). Squaring $S$ and averaging over $\Pi$ leaves zero expectation on disjoint four-index terms, $\frac{(n_0 - n_X)(n_0 - n_Y)}{n_0}$ on identical-pair terms, and $\frac{1}{n(n-1)(n-2)}\bigl(\sum_i A_i^2 - 2(n_0 - n_X)\bigr)\bigl(\sum_k B_k^2 - 2(n_0 - n_Y)\bigr)$ on singly overlapping triples, where the sign-matrix row sum $A_i = \sum_{j \neq i} a_{ij} = 2R_{X,i} - (n + 1)$ is twice the midrank deviation and satisfies $\sum_{i=1}^n A_i^2 = \frac{1}{3}\bigl[n(n^2 - 1) - \sum_u t_u(t_u^2 - 1)\bigr]$. Expanding and collecting terms yields Kendall's exact conditional tie-adjusted null variance:

$$\Var_0(C - D) = \frac{v_0 - v_X - v_Y}{18} + \frac{v_{1X} v_{1Y}}{2n(n - 1)} + \frac{v_{2X} v_{2Y}}{9n(n - 1)(n - 2)},$$

where

$$v_0 = n(n - 1)(2n + 5), \qquad v_X = \sum_{u=1}^g t_u(t_u - 1)(2t_u + 5), \qquad v_Y = \sum_{v=1}^h u_v(u_v - 1)(2u_v + 5),$$

$$v_{1X} = \sum_{u=1}^g t_u(t_u - 1) = 2n_X, \quad v_{1Y} = \sum_{v=1}^h u_v(u_v - 1) = 2n_Y, \quad v_{2X} = \sum_{u=1}^g t_u(t_u - 1)(t_u - 2), \quad v_{2Y} = \sum_{v=1}^h u_v(u_v - 1)(u_v - 2).$$

When ties occur in only one variable (for example, $u_v \equiv 1$ in a Mann–Kendall trend test against untied observation times $1, \dots, n$), $v_Y = v_{1Y} = v_{2Y} = 0$, collapsing the formula to $\Var_0(C - D) = \frac{1}{18}\bigl[n(n - 1)(2n + 5) - \sum_u t_u(t_u - 1)(2t_u + 5)\bigr]$.{{cite:helsel_hirsch2002}} (Ch. 8, §8.2.3, eq. 8.4, p. 216) Because untied or singly-tied $S$ changes in steps of $2$ across adjacent transpositions, normal approximations often apply a continuity correction $Z_c = \operatorname{sgn}(S)(|S| - 1)/\sqrt{\Var_0(C - D)}$ for $S \neq 0$ (though under arbitrary two-way ties $S$ can step by $1$, where uncorrected $Z = S/\sqrt{\Var_0(C - D)}$ or exact permutation enumeration is used).{{cite:helsel_hirsch2002}} (Ch. 8, §8.2.2, eq. 8.3, pp. 213–214) Crucially, testing $\tau_a = 0$, $\tau_b = 0$ and $\tau_c = 0$ produces the exact same $Z$-statistic and $p$-value because their denominators depend only on the fixed marginal counts.

### Knight's O(n log n) inversion-counting algorithm

Evaluating $C$ and $D$ directly from their double-sum definitions inspects all $\binom{n}{2}$ pairs in $O(n^2)$ time — nearly $2 \times 10^8$ unordered pairs ($4 \times 10^8$ ordered comparisons) at $n = 20{,}000$.{{cite:sepulveda2025_kendallknight}} (pp. 1–3) William R. Knight observed in 1966 that $D$ can instead be computed in $O(n\log n)$ time via divide-and-conquer sorting:{{cite:sepulveda2025_kendallknight}} (pp. 3–5, 10)

1. Sort the $n$ pairs lexicographically by ascending $X_i$, breaking ties in $X_i$ by ascending $Y_i$, in $O(n\log n)$ time. A single $O(n)$ scan of the sorted list records the $X$-tie group sizes $\{t_u\}$ (giving $n_X$) and the joint-tie group sizes $\{n_{uv}\}$ (giving $n_{XY}$), because identical $(X, Y)$ pairs now sit contiguously.
2. Run a merge sort on the resulting $Y$-sequence while accumulating the swap counter $s_Y$: whenever the merge step copies an element from the right sorted half ahead of $k$ remaining elements in the left sorted half (using strict comparison $y_{\text{right}} < y_{\text{left}}$ so equal $Y$-values do not register as inversions), add $k$ to $s_Y$. Because pairs tied on $X$ were pre-sorted by ascending $Y$, no pair tied on $X$ ever contributes to $s_Y$, so the accumulated merge-sort inversion count equals $D$ exactly! A final $O(n)$ scan of the now-sorted $Y$ array gives $\{u_v\}$ and $n_Y$. (Equivalently, scanning the $X$-sorted $Y$-ranks into a Fenwick binary indexed tree of depth $1 + \lfloor\log_2 n\rfloor$ accumulates $D$ in $O(n\log n)$ time.{{cite:sepulveda2025_kendallknight}} (pp. 3–4))
3. Recover $C$ from the exact partition $C = n_0 - n_X - n_Y + n_{XY} - D$, so $C - D = n_0 - n_X - n_Y + n_{XY} - 2D$, and divide by $n_0$, $\sqrt{(n_0 - n_X)(n_0 - n_Y)}$ or $\frac{n^2(m-1)}{2m}$ in $O(1)$ arithmetic operations.{{cite:sepulveda2025_kendallknight}} (pp. 3–4)

## Worked example — Tied observations, null variance and elliptical calibration

### 1. Tied paired ratings and exact null variance

Eight specimens ($n = 8$) are scored independently on histological severity $X \in \{1, \dots, 6\}$ and biomarker grade $Y \in \{1, \dots, 6\}$, already sorted lexicographically by $(X_i, Y_i)$:

| Specimen $i$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ | $8$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Severity $X_i$ | $1$ | $2$ | $2$ | $2$ | $3$ | $4$ | $5$ | $6$ |
| Grade $Y_i$ | $1$ | $2$ | $3$ | $3$ | $3$ | $5$ | $4$ | $6$ |

**Pair and tie counts.** There are $n_0 = \binom{8}{2} = 28$ unordered pairs. On $X$, specimens $\{2, 3, 4\}$ form a single tie group of multiplicity $t_1 = 3$ (all other multiplicities are $1$), so $n_X = \binom{3}{2} = 3$. On $Y$, specimens $\{3, 4, 5\}$ form a single tie group of multiplicity $u_1 = 3$, so $n_Y = \binom{3}{2} = 3$. Specimens $3$ and $4$ share the exact cell $(2, 3)$, creating $n_{XY} = \binom{2}{2} = 1$ joint tie.

Scanning $Y$ after sorting by $(X, Y)$, the only strict inversion $i < j$ with $X_i < X_j$ and $Y_i > Y_j$ occurs at $(i, j) = (6, 7)$, where $(4, 5)$ precedes $(5, 4)$; hence $D = 1$. By the inclusion–exclusion identity, the concordant count is

$$C = n_0 - n_X - n_Y + n_{XY} - D = 28 - 3 - 3 + 1 - 1 = 22,$$

which matches direct enumeration ($7$ concordances from $i = 1$, $4$ from $i = 2$, $3$ each from $i = 3$ and $i = 4$, $3$ from $i = 5$, $1$ from $i = 6$ with $j = 8$, and $1$ from $i = 7$ with $j = 8$, summing to $7 + 4 + 3 + 3 + 3 + 1 + 1 = 22$). The net score is $S = C - D = 22 - 1 = 21$.

**Sample coefficients.** Because $n_0 - n_X = 28 - 3 = 25$ and $n_0 - n_Y = 28 - 3 = 25$, and both variables use $r = c = 6$ distinct observed levels ($m = \min(6, 6) = 6$), the three sample summaries are:

$$\tau_a = \frac{21}{28} = \frac{3}{4} = 0.75, \qquad \tau_b = \frac{21}{\sqrt{25 \times 25}} = \frac{21}{25} = 0.84, \qquad \tau_c = \frac{2 \times 6}{6 - 1}\cdot\frac{21}{8^2} = \frac{12}{5}\cdot\frac{21}{64} = \frac{63}{80} = 0.7875.$$

**Untied versus tie-adjusted null variance.** Ignoring ties, the untied formulas at $n = 8$ give $\Var_0^{\text{untied}}(\tau_a) = \frac{2(16 + 5)}{9 \times 8 \times 7} = \frac{42}{504} = \frac{1}{12} \approx 0.083333$ and $\Var_0^{\text{untied}}(S) = \frac{8 \times 7 \times 21}{18} = \frac{1176}{18} = \frac{196}{3} \approx 65.3333$. Incorporating the two triple ties ($t_1 = 3$, $u_1 = 3$) gives $v_0 = 1176$, $v_X = v_Y = 3 \times 2 \times 11 = 66$, $v_{1X} = v_{1Y} = 6$, and $v_{2X} = v_{2Y} = 3 \times 2 \times 1 = 6$, so the exact conditional permutation variance of $S$ is

$$\Var_0(C - D) = \frac{1176 - 66 - 66}{18} + \frac{6 \times 6}{2 \times 8 \times 7} + \frac{6 \times 6}{9 \times 8 \times 7 \times 6} = 58 + \frac{9}{28} + \frac{1}{84} = 58 + \frac{28}{84} = \frac{175}{3} \approx 58.3333,$$

with exact standard deviation $\sigma_0(S) = \sqrt{175/3} = \frac{5\sqrt{21}}{3} \approx 7.6376$. The uncorrected normal test statistic is $Z = 21 / (5\sqrt{21}/3) = \frac{3\sqrt{21}}{5} \approx 2.750$ (two-sided normal $p \approx 0.0060$, continuity-corrected $Z_c = 20/\sigma_0(S) = \frac{4\sqrt{21}}{7} \approx 2.619$, $p \approx 0.0088$); enumerating all $8! = 40{,}320$ permutations confirms $\Var_0(S) = 175/3$ identically and gives an exact two-sided permutation $p$-value of $126/40{,}320 = 1/320 = 0.003125$.

### 2. Elliptical correlation calibration

Suppose daily log-returns of two financial assets follow a bivariate $t_4$ elliptical distribution with dispersion correlation $\rho$, and a sample of trading days yields $\hat{\tau} = \frac{1}{3}$. By Greiner's relation, the implied elliptical correlation estimate is

$$\hat{\rho} = \sin\!\left(\frac{\pi}{2}\cdot\frac{1}{3}\right) = \sin\!\left(\frac{\pi}{6}\right) = \frac{1}{2} = 0.50.$$

Conversely, if a bivariate normal population has linear correlation $\rho = \frac{4}{5} = 0.80$, its population Kendall's tau is $\tau = \frac{2}{\pi}\arcsin(0.80) \approx 0.5903$, whereas its population Spearman grade correlation is $\rho_S = \frac{6}{\pi}\arcsin(0.40) \approx 0.7859$.

### Your turn

Six patients ($n = 6$) are cross-classified by baseline disease stage $X \in \{1, 2\}$ ($r = 2$) and three-level clinical response $Y \in \{1, 2, 3\}$ ($c = 3$) with cell counts $n_{11} = 2$, $n_{12} = 1$, $n_{13} = 0$ in row $1$ and $n_{21} = 0$, $n_{22} = 1$, $n_{23} = 2$ in row $2$, corresponding to paired observations $(1,1), (1,1), (1,2), (2,2), (2,3), (2,3)$.

1. Find $n_0$, $C$, $D$, $n_X$, $n_Y$ and $n_{XY}$, and verify $n_0 = C + D + n_X + n_Y - n_{XY}$.
2. Compute $\tau_a$, $\tau_b$ (in exact simplified radical and decimal form), and Stuart's $\tau_c$.
3. Compute the exact tie-adjusted conditional null variance $\Var_0(C - D)$ under random pairing.

::: {.callout-tip collapse="true" title="Answer"}

1. With $n = 6$, $n_0 = \binom{6}{2} = 15$. Every pair from distinct rows with strict $Y$-ordering is concordant: the $2$ patients in cell $(1, 1)$ are concordant with cell $(2, 2)$ ($1$ patient) and cell $(2, 3)$ ($2$ patients) for $2 \times 3 = 6$ pairs, and cell $(1, 2)$ ($1$ patient) is concordant with cell $(2, 3)$ ($2$ patients) for $1 \times 2 = 2$ pairs, giving $C = 6 + 2 = 8$ and $D = 0$ ($S = 8$). Row totals are $(3, 3)$, so $n_X = \binom{3}{2} + \binom{3}{2} = 6$; column totals are $(2, 2, 2)$, so $n_Y = 3\binom{2}{2} = 3$; and cells $(1, 1)$ and $(2, 3)$ each contribute $\binom{2}{2} = 1$ joint tie, giving $n_{XY} = 2$. Checking the partition: $8 + 0 + 6 + 3 - 2 = 15 = n_0$.
2. From $S = 8$, $\tau_a = 8/15 \approx 0.5333$. Since $n_0 - n_X = 15 - 6 = 9$ and $n_0 - n_Y = 15 - 3 = 12$, $\tau_b = \frac{8}{\sqrt{9 \times 12}} = \frac{8}{6\sqrt{3}} = \frac{4\sqrt{3}}{9} \approx 0.7698$. With $r = 2$ and $c = 3$, $m = \min(2, 3) = 2$, so Stuart's $\tau_c = \frac{2 \times 2}{2 - 1}\cdot\frac{8}{6^2} = \frac{32}{36} = \frac{8}{9} \approx 0.8889$.
3. Here $v_0 = 6 \times 5 \times 17 = 510$, $v_X = 2(3 \times 2 \times 11) = 132$, $v_Y = 3(2 \times 1 \times 9) = 54$, $v_{1X} = 12$, $v_{1Y} = 6$, $v_{2X} = 2(3 \times 2 \times 1) = 12$, and $v_{2Y} = 0$ (since every column multiplicity is $2$). Thus $\Var_0(C - D) = \frac{510 - 132 - 54}{18} + \frac{12 \times 6}{2 \times 6 \times 5} + 0 = 18 + \frac{6}{5} = \frac{96}{5} = 19.20$.

:::

## Common misconceptions

### Assuming $\tau = 0$ implies statistical independence

Independence of continuous $X$ and $Y$ forces $\tau = 0$, but the converse is false: $\tau$ detects overall *monotone* concordance, not general functional dependence.{{cite:nelsen2006}} (Ch. 5, §5.3.1, pp. 207–208){{cite:agresti2002}} (Ch. 2, §2.4.4, p. 59) Let $X \sim \mathrm{Uniform}(-1, 1)$ and set $Y = X^2$, so $Y$ is a deterministic function of $X$. For two independent draws $X_1, X_2 \sim \mathrm{Uniform}(-1, 1)$,

$$(X_1 - X_2)(Y_1 - Y_2) = (X_1 - X_2)(X_1^2 - X_2^2) = (X_1 - X_2)^2(X_1 + X_2).$$

Because $(X_1 - X_2)^2 > 0$ almost surely, the pair is concordant if and only if $X_1 + X_2 > 0$ and discordant if and only if $X_1 + X_2 < 0$. By symmetry of $\mathrm{Uniform}(-1, 1)$ around zero, $(-X_1, -X_2) \stackrel{d}{=} (X_1, X_2)$ and $\mathbb{P}(X_1 + X_2 = 0) = 0$, so $\mathbb{P}(X_1 + X_2 > 0) = \mathbb{P}(X_1 + X_2 < 0) = \frac{1}{2}$ and $\tau = \frac{1}{2} - \frac{1}{2} = 0$ identically. Failing to reject $H_0\colon \tau = 0$ rules out net monotone trend, never U-shaped or symmetric nonlinear dependence; omnibus dependence measures such as Hoeffding's $D$ or Schweizer–Wolff $\sigma_C = 12\iint_{[0,1]^2} |C(u, v) - uv|\,du\,dv$ are required when non-monotone alternatives matter.{{cite:nelsen2006}} (Ch. 5, §5.3.1, Def. 5.3.1, p. 208){{cite:helsel_hirsch2002}} (Ch. 8, §8.1.1, Fig. 8.3, pp. 210–211)

### Judging $\tau$ on Pearson's numerical effect-size scale

Because $\tau$, $\rho_S$ and Pearson's $\rho$ all inhabit $[-1, 1]$ and agree at $0$ and $\pm 1$, practitioners frequently apply conventional Pearson thresholds ($0.10$, $0.30$, $0.50$) directly to $\tau$. On interior associations, $\tau$ is systematically smaller in magnitude than both $\rho$ and $\rho_S$ because it averages binary sign products rather than standardised distances or rank products.{{cite:helsel_hirsch2002}} (Ch. 8, §§8.2–8.3, pp. 212, 217){{cite:nelsen2006}} (Ch. 5, §5.1.3, p. 174) Under a bivariate normal law with moderate correlation $\rho = 0.50$, Greiner's identity gives $\tau = \frac{2}{\pi}\arcsin(0.50) = \frac{1}{3} \approx 0.333$ whereas Spearman's correlation is $\rho_S = \frac{6}{\pi}\arcsin(0.25) \approx 0.483$;{{cite:fang_fang_kotz2002}} (§2, p. 5; §3.1, eq. 3.3, p. 8) even when linear correlation reaches $\rho = 1/\sqrt{2} \approx 0.707$ (accounting for $\rho^2 = 50\%$ of linear variance), $\tau = \frac{2}{\pi}\arcsin(1/\sqrt{2}) = 0.50$, and $\rho = 0.90$ corresponds to $\tau \approx 0.713$.{{cite:helsel_hirsch2002}} (Ch. 8, §8.2, p. 212) Interpreting $\tau$ directly via $\Pi_c = (1 + \tau)/2$ avoids cross-scale distortion.

### Applying $\tau_a$ to coarsely tied tables — or expecting $\tau_c$ to reach $\pm 1$ under skewed marginals

On ordinal contingency tables, $\tau_a = (C - D)/\binom{n}{2}$ retains all intra-row and intra-column ties inside its denominator, making $\pm 1$ algebraically unreachable even under noiseless diagonal concentration. In a balanced $2 \times 2$ table of $n = 20$ subjects concentrated strictly on the main diagonal ($n_{11} = n_{22} = 10$, $n_{12} = n_{21} = 0$), every untied pair is concordant ($C = 10 \times 10 = 100$, $D = 0$) and $\tau_b = \tau_c = 1$, yet $\binom{20}{2} = 190$ forces $\tau_a = 100/190 = 10/19 \approx 0.526$. Even Stuart's $\tau_c$ reaches $\pm 1$ only when the smaller dimension has uniform marginals $n/m$ and sequential blocks of the larger dimension's marginals sum to $n/m$: in a $2 \times 2$ table of $n = 60$ subjects with row totals $(30, 30)$, skewed column totals $(5, 55)$ and zero discordant pairs ($n_{11} = 5, n_{12} = 25, n_{21} = 0, n_{22} = 30$), the maximum possible score given those marginals is $C - D = 5 \times 30 = 150$, whereas Stuart's ceiling $n^2(m-1)/(2m) = 900$ deflates $\tau_c$ to $150/900 = 1/6 \approx 0.167$.{{cite:berry_johnston_zahran_mielke2009}} (pp. 1145, 1147–1148, Table 3)

## Assumptions and limits

1. **Paired i.i.d. sampling and serial dependence.** Unbiasedness, the $U$-statistic variance $\Var_0(\tau_a) = \frac{2(2n+5)}{9n(n-1)}$, and standard permutation $p$-values assume that $(X_1, Y_1), \dots, (X_n, Y_n)$ are independent pairs (or exchangeable under the null). When $\tau$ is applied to time-ordered observations $(t, Y_t)$ in the Mann–Kendall trend test, positive [autocorrelation](autocorrelation-function.qmd) inflates $\Var(C - D)$ well above $\frac{n(n-1)(2n+5)}{18}$ and produces spurious rejections unless block resampling, pre-whitening or seasonal stratification is used.
2. **Ordinal measurement and discarded spacing.** Both coordinates must belong to at least ordinal [levels of measurement](levels-of-measurement.qmd) so that $<$ and $>$ are meaningful; unordered nominal variables with three or more categories have no canonical concordance sign.{{cite:agresti2002}} (Ch. 2, Note 2.4, p. 60){{cite:dodge2008}} (p. 280) Conversely, when physical or clinical decision-making depends on numerical rate of change $\Delta Y / \Delta X$ rather than rank order alone, $\tau$ intentionally discards that spacing; pairing $\tau$ with the Theil–Sen median pairwise slope $\operatorname{median}_{i < j} \frac{Y_j - Y_i}{X_j - X_i}$ (which equals zero roughly when $C = D$) restores a scale-equivariant slope estimate.
3. **Small-sample discreteness of the null distribution.** Under untied independence, $S = C - D$ takes at most $n_0 + 1$ discrete values separated by steps of $2$. Although the distribution of $S$ converges toward normality considerably faster than Spearman's $\rho_S$ — making the continuity-corrected normal approximation accurate for untied samples of size $n > 10$ — exact recursive permutation tables (tabulated by L. Kaarsemaker and A. van Wijngaarden and built into statistical packages via dynamic programming over inversion counts) should be used whenever $n \le 10$ or heavy two-way ties coarsen the support of $S$.{{cite:helsel_hirsch2002}} (Ch. 8, §§8.2.1–8.2.2, 8.3, pp. 213–214, 217){{cite:dodge2008}} (pp. 279–280){{cite:sepulveda2025_kendallknight}} (p. 6)
4. **Universal $\tau$–$\rho_S$ bounds and non-transitivity.** For any continuous bivariate distribution, population $\tau$ and Spearman's $\rho_S$ are constrained to a closed lens by Henry E. Daniels's inequality $-1 \le 3\tau - 2\rho_S \le 1$ and the Durbin–Stuart quadratic bounds $\frac{1 + \rho_S}{2} \ge \bigl(\frac{1 + \tau}{2}\bigr)^2$ and $\frac{1 - \rho_S}{2} \ge \bigl(\frac{1 - \tau}{2}\bigr)^2$, equivalently{{cite:nelsen2006}} (Ch. 5, §5.1.3, Thms. 5.1.10–5.1.11 & Cor. 5.1.12, eqs. 5.1.17, 5.1.20a–5.1.21, pp. 175–177)

$$\frac{3\tau - 1}{2} \le \rho_S \le \frac{1 + 2\tau - \tau^2}{2} \quad (\tau \ge 0), \qquad \frac{\tau^2 + 2\tau - 1}{2} \le \rho_S \le \frac{1 + 3\tau}{2} \quad (\tau \le 0).$$

Across three variables $(X, Y, Z)$, positive Kendall concordance is **not transitive**: because swap distance obeys the metric triangle inequality $D(X, Z) \le D(X, Y) + D(Y, Z)$, substituting $D = \binom{n}{2}(1 - \tau_a)/2$ yields the sharp lower bound $\tau_a(X, Z) \ge \tau_a(X, Y) + \tau_a(Y, Z) - 1$. For the three rankings $X = (1, 2, 3)$, $Y = (1, 3, 2)$ and $Z = (2, 3, 1)$, $\tau_a(X, Y) = +1/3$ and $\tau_a(Y, Z) = +1/3$, yet $\tau_a(X, Z) = -1/3 < 0$; positive sign is guaranteed transitively only when $\tau_a(X, Y) + \tau_a(Y, Z) > 1$. Likewise, while a $p \times p$ sample $\tau_b$ matrix is always positive semidefinite as a Gram matrix of pairwise sign vectors, applying $\hat{\Sigma}_{jk} = \sin\!\bigl(\frac{\pi}{2}\hat{\tau}_{jk}\bigr)$ entrywise for $p \ge 3$ can produce small negative eigenvalues in finite samples, requiring nearest-correlation-matrix projection before Cholesky factorisation.

## Connections

- [Spearman's rank correlation coefficient](spearman-s-rank-correlation-coefficient.qmd) — Pearson's correlation on midranks (population grade correlation $\rho_S = 12\iint C(u,v)\,du\,dv - 3$), coupled to $\tau$ by the sharp Daniels and Durbin–Stuart inequalities.
- [Correlation](correlation.qmd) and [sample correlation coefficient](sample-correlation-coefficient.qmd) — linear second-moment association linked to $\tau$ under elliptical distributions by $\tau = \frac{2}{\pi}\arcsin(\rho)$.
- [Ranking](ranking.qmd) and [rank distance](rank-distance.qmd) — coordinate-wise order transformations that discard spacing; on untied permutations, discordant count $D$ defines the swap-metric analogue of coordinate rank metrics.
- [Contingency tables](contingency-tables.qmd), [ordinal responses](ordinal-responses.qmd) and [chi-squared test of independence](chi-squared-test-of-independence.qmd) — two-way cross-classifications where $\tau_b$ and Stuart's $\tau_c$ focus power on a single monotone-trend degree of freedom rather than $(r - 1)(c - 1)$ omnibus cells.
- [Sign test](sign-test.qmd), [Wilcoxon signed-rank test](wilcoxon-signed-rank-test.qmd) and [Wilcoxon rank-sum test](wilcoxon-rank-sum-test.qmd) — close rank-based relatives within Hoeffding's $U$-statistic family; when $X \in \{0, 1\}$ is binary, testing $C - D = 0$ is algebraically equivalent to the two-sample Wilcoxon–Mann–Whitney rank-sum test.
- [Permutation test](a-permutation-test.qmd) and [bootstrap](bootstrap.qmd) — exact finite-sample reference distribution under independence and resampling [confidence intervals](confidence-interval.qmd) under non-null dependence with heavy ties.

## Check yourself

1. Two judges rank $n = 6$ musical finalists without ties. Ordering finalists by Judge 1's ranks $(1, 2, 3, 4, 5, 6)$ gives Judge 2's rank sequence $(2, 1, 5, 3, 6, 4)$. Count the inversion distance $D$, find $C$ and $\tau_a$, and compute the exact null standard deviation $\sigma_0(\tau_a)$ under independence.

::: {.callout-tip collapse="true" title="Answer"}

Scanning $(2, 1, 5, 3, 6, 4)$ for pairs $i < j$ with $\pi_i > \pi_j$ finds four inversions: $(2, 1)$, $(5, 3)$, $(5, 4)$ and $(6, 4)$ — position by position, $2$ exceeds $\{1\}$ ($1$ inversion), $1$ exceeds none ($0$), $5$ exceeds $\{3, 4\}$ ($2$), $3$ exceeds none ($0$), $6$ exceeds $\{4\}$ ($1$), and $4$ exceeds none ($0$), giving $D = 1 + 0 + 2 + 0 + 1 + 0 = 4$ adjacent swaps. Out of $n_0 = \binom{6}{2} = 15$ pairs, $C = 15 - 4 = 11$, so $\tau_a = (11 - 4)/15 = 7/15 \approx 0.4667$ (equivalently $1 - 4(4)/(6 \times 5) = 1 - 16/30 = 7/15$). Under independence, $\Var_0(\tau_a) = \frac{2(2 \times 6 + 5)}{9 \times 6 \times 5} = \frac{34}{270} = \frac{17}{135} \approx 0.1259$, so $\sigma_0(\tau_a) = \sqrt{17/135} \approx 0.3549$.

:::

2. A continuous bivariate distribution has population Kendall's tau equal to $\tau = \frac{1}{2}$.
   (a) If the distribution belongs to a continuous bivariate elliptical family (such as a bivariate $t_3$ distribution, whose fourth moments are infinite), find its dispersion correlation parameter $\rho$.
   (b) Without assuming ellipticity or any parametric copula family, find the exact universal interval of values that Spearman's population $\rho_S$ can take when $\tau = \frac{1}{2}$.

::: {.callout-tip collapse="true" title="Answer"}

(a) Inverting $\tau = \frac{2}{\pi}\arcsin(\rho)$ at $\tau = \frac{1}{2}$ gives $\rho = \sin\!\bigl(\frac{\pi}{2}\cdot\frac{1}{2}\bigr) = \sin(\pi/4) = \frac{\sqrt{2}}{2} \approx 0.7071$, regardless of the degrees of freedom or radial generator of the continuous elliptical law.
(b) For $\tau = \frac{1}{2} \ge 0$, Daniels's lower bound gives $\rho_S \ge \frac{3(1/2) - 1}{2} = \frac{1}{4} = 0.25$, while the Durbin–Stuart upper bound gives $\rho_S \le \frac{1 + 2(1/2) - (1/2)^2}{2} = \frac{7/4}{2} = \frac{7}{8} = 0.875$. Every continuous bivariate distribution with $\tau = 1/2$ therefore satisfies $\rho_S \in [0.25,\, 0.875]$ (for comparison, the Gaussian copula at $\tau = 1/2$, $\rho = \sqrt{2}/2$, sits at $\rho_S = \frac{6}{\pi}\arcsin(\sqrt{2}/4) \approx 0.6902$).

:::

3. Let $(X, Y)$ be positive continuous random variables whose copula belongs to the Clayton family with parameter $\theta = 2$, where $\tau = \theta/(\theta + 2)$. Find $\tau_{X, Y}$, $\tau_{\ln X,\, Y^3}$ and $\tau_{X,\, 1/Y}$, explaining each result without re-integrating the joint density.

::: {.callout-tip collapse="true" title="Answer"}

At $\theta = 2$, $\tau_{X, Y} = 2/(2 + 2) = 1/2 = 0.50$. On $(0, \infty)$, $x \mapsto \ln x$ and $y \mapsto y^3$ are both strictly increasing, so every pair of draws preserves the signs of both coordinate differences and $\tau_{\ln X,\, Y^3} = \tau_{X, Y} = 1/2$. By contrast, $y \mapsto 1/y$ is strictly decreasing on $(0, \infty)$, reversing the sign of $Y_1 - Y_2$ for every untied pair while leaving $X_1 - X_2$ unchanged; concordant and discordant pairs swap roles completely, giving $\tau_{X,\, 1/Y} = -\tau_{X, Y} = -1/2$.

:::

## History

Early precursors of pairwise rank and difference-sign correlation appeared at the turn of the twentieth century in German psychophysics and educational measurement through Gustav Theodor Fechner in 1897, Gottlob Friedrich Lipps in 1906 and Gustav Deuchler in 1914,{{cite:dodge2008}} (pp. 278, 281) while bivariate normal quadrant integrals underlying the arcsine law $\tau = \frac{2}{\pi}\arcsin(\rho)$ were evaluated by Thomas Joannes Stieltjes in 1889, William Fleetwood Sheppard in 1898, Richard Greiner in 1909 and Fredrik Esscher in 1924. Maurice G. Kendall independently rediscovered the rank statistic and placed it on a systematic distribution-free footing in his 1938 *Biometrika* paper *A New Measure of Rank Correlation*, deriving its exact permutation recursions and null variance $\frac{2(2n+5)}{9n(n-1)}$;{{cite:dodge2008}} (pp. 277–279, 281){{cite:berry_johnston_zahran_mielke2009}} (pp. 1144, 1148) he introduced the tie-adjusted coefficient $\tau_b$ and conditional tied variance in *Biometrika* in 1945 and consolidated the theory in his 1948 monograph *Rank Correlation Methods*.{{cite:dodge2008}} (pp. 277–278, 281){{cite:agresti2002}} (Ch. 2, Prob. 2.37, p. 68){{cite:berry_johnston_zahran_mielke2009}} (pp. 1144, 1148)

In 1948 Wassily Hoeffding published his foundational *Annals of Mathematical Statistics* paper on $U$-statistics, treating Kendall's difference-sign correlation as a prototype second-order $U$-statistic and establishing its large-sample normality under arbitrary non-degenerate bivariate distributions via linear projection.{{cite:vandervaart1998}} (Ch. 11, p. 160; Ch. 12, §12.1, Ex. 12.5, pp. 164–165) Henry E. Daniels in 1950 and James Durbin and Alan Stuart in 1951 derived the sharp universal bounds linking $\tau$ and Spearman's $\rho_S$,{{cite:nelsen2006}} (Ch. 5, §5.1.3, Thms. 5.1.10–5.1.11, pp. 175–177) Stuart proposed the rectangular contingency-table coefficient $\tau_c$ in *Biometrika* in 1953,{{cite:berry_johnston_zahran_mielke2009}} (pp. 1144–1145, 1148) and William H. Kruskal unified the probabilistic interpretations of $\tau$, $\rho_S$ and $\gamma$ in *Journal of the American Statistical Association* in 1958.{{cite:nelsen2006}} (Ch. 5, §§5.1.1, 5.1.3, pp. 158, 175–176){{cite:agresti2002}} (Ch. 2, Note 2.4, p. 60) William R. Knight broke the quadratic computational barrier in *Journal of the American Statistical Association* in 1966 with an $O(n\log n)$ merge-sort inversion algorithm — later paired with Peter M. Fenwick's 1994 binary indexed trees in high-dimensional software —{{cite:sepulveda2025_kendallknight}} (pp. 1, 3–4, 10) while modern copula and quantitative-risk research around 2000–2006 established the copula representation and extended Greiner's arcsine identity across all continuous elliptical and meta-elliptical distributions.{{cite:fang_fang_kotz2002}} (§3.1, Thm. 3.1, p. 8){{cite:nelsen2006}} (Ch. 5, §5.1.1, Thm. 5.1.3, p. 161)
