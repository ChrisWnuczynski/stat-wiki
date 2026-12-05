## Lead context

Fitting a linear model by [ordinary least squares](ordinary-least-squares.qmd) replaces each observed response by a fitted value that is a weighted average of all the responses, with weights determined entirely by the design matrix. One of those weights has a special status: the weight that an observation places on its own response in its own fitted value. That weight is the leverage of the observation, and it measures how far the observation's predictor values lie from the centre of the design and how strongly the observation can pull the fitted surface towards itself.{{cite:weisberg2005}} (§8.1, pp. 167–168){{cite:hoaglin_welsch1978}} (§2, p. 17)

Leverage matters because the most common informal diagnostic — looking at the size of a residual — is systematically misleading exactly where leverage is large. A high-leverage observation drags the fit towards itself, so its residual is small even when the observation flatly contradicts the pattern set by the remaining data; conversely, a high-leverage observation that agrees with the rest of the data may be the single most informative point in the sample. Leverage separates two questions that residual size conflates: what the design *allows* an observation to do, and what the observation *actually does* to the fit. The first question is answered by the hat matrix before any response is observed; the second requires influence measures such as Cook's distance, which combine leverage with the residual.{{cite:cook1977}} (§2, p. 16)

## Motivating example — One fitted value, four weights

Fit a straight line $\hat{y} = \hat{\beta}_0 + \hat{\beta}_1 x$ to four observations with predictor values $x = (0, 1, 2, 3)$. Whatever the responses turn out to be, the first fitted value is the fixed combination

$$\hat{y}_1 = \tfrac{7}{10} y_1 + \tfrac{4}{10} y_2 + \tfrac{1}{10} y_3 - \tfrac{2}{10} y_4.$$

The weights are not a modelling choice: they are forced by the geometry of least squares at these four predictor values, and they would be the same weights if the responses were heights, concentrations or counts. Three features deserve attention. First, the first observation supplies $70\%$ of its own fitted value — if $y_1$ moves up by one unit, $\hat{y}_1$ follows it up by $0.7$ units. Second, the fourth response enters $\hat{y}_1$ with a *negative* weight: raising $y_4$ steepens the line and thereby lowers the fitted value at the far left. Third, the weights sum to one, as they must whenever the model contains an intercept. Hoaglin and Welsch call the diagonal weight $h_{ii}$ "the leverage of $y_i$ on $\hat{y}_i$",{{cite:hoaglin_welsch1978}} (§2, p. 17) and the name is apt in the mechanical sense: a weight far from the centre of the design acts like a force applied far from a fulcrum, and the diagonal weights $h_{11} = 0.7$ and $h_{44} = 0.7$ at the two ends of this design exceed the middle weights $h_{22} = h_{33} = 0.3$ precisely because the end points sit farthest from $\bar{x} = 1.5$.

The rest of this article makes the example general. The weights above are the first row of the hat matrix; its diagonal entries are the leverages; and the properties of that one matrix — symmetry, idempotence, trace, and the bounds $0 \le h_{ii} \le 1$ — generate every standard fact about leverage, including the rules of thumb used to screen for it and the precise sense in which leverage is not influence.

## Intuition

The name "hat matrix" records what the matrix does: it is the matrix that "puts the hat on $y$", carrying the observed response vector to the fitted vector, $\hat{y} = Hy$.{{cite:weisberg2005}} (§8.1, pp. 167–168, eq. (8.2)) Geometrically, $\hat{y}$ is the perpendicular — orthogonal — projection of $y$ onto the column space of the design matrix $X$, the flat of all vectors $X\beta$ that the model can produce.{{cite:hoaglin_welsch1978}} (§2, p. 17) The fitted value at position $i$ is therefore a compromise among all the responses, negotiated through the geometry of the design: responses whose predictor rows resemble row $i$ receive large weights in $\hat{y}_i$, and the observation's own response receives weight $h_{ii}$.

For a single predictor the geometry collapses into a formula simple enough to carry in one's head: leverage grows with the *squared* distance of $x_i$ from the centroid $\bar{x}$, relative to the total spread of the design. Doubling an observation's distance from $\bar{x}$ quadruples the variable part of its leverage. This is why leverage is a property of the design alone — it can be computed, and a design can be criticised or repaired, before a single response is measured — and why remote design points deserve scrutiny out of proportion to their number: the fit is obliged to pass close to them, whether or not they deserve that trust.

A useful mental model is the literal lever. The fitted line pivots near the centroid $(\bar{x}, \bar{y})$ of the data. An observation at the centroid has almost no ability to tilt the line, however extreme its response; an observation far from the centroid has a long lever arm, so a modest vertical displacement there rotates the whole line. Leverage quantifies the length of the lever arm; the residual quantifies how hard the observation actually pushes. Influence is the product of the two, and confusing the arm with the push is the misconception this article returns to in the worked example.

## Definition

Let $y = X\beta + \varepsilon$ be a linear model with $n$ observations, where $X$ is an $n \times p$ design matrix of full column rank $p$ — the standing assumption under which the normal equations have a unique solution.{{cite:weisberg2005}} (§8.1, p. 167) The least-squares fitted values are $\hat{y} = X\hat{\beta} = Hy$, where the **hat matrix** is

$$H = X(X^\top X)^{-1} X^\top.$$ {{cite:weisberg2005}} (§8.1, eq. (8.3), p. 168)

The **leverage** of observation $i$ is the $i$th diagonal entry,

$$h_{ii} = x_i^\top (X^\top X)^{-1} x_i,$$

where $x_i^\top$ is the $i$th row of $X$. For the four-point design of the motivating example, with rows $x_i^\top = (1, x_i)$ for $x_i \in \{0, 1, 2, 3\}$,

$$H = \frac{1}{10}\begin{pmatrix} 7 & 4 & 1 & -2 \\ 4 & 3 & 2 & 1 \\ 1 & 2 & 3 & 4 \\ -2 & 1 & 4 & 7 \end{pmatrix}, \qquad (h_{11}, h_{22}, h_{33}, h_{44}) = (0.7,\ 0.3,\ 0.3,\ 0.7).$$

For [simple linear regression](simple-linear-regression.qmd) with an intercept, Hoaglin and Welsch give the diagonal entries in closed form:{{cite:hoaglin_welsch1978}} (§3, eq. (3.1), p. 18)

$$h_{ii} = \frac{1}{n} + \frac{(x_i - \bar{x})^2}{\sum_{k=1}^n (x_k - \bar{x})^2}.$$

The same decomposition holds for any model containing an intercept. Writing $\bar{x}$ for the centroid of the predictor vectors (excluding the constant column) and $X_c$ for the centred design, $h_{ii} = \frac{1}{n} + (x_i - \bar{x})^\top (X_c^\top X_c)^{-1} (x_i - \bar{x})$. Since $X_c^\top X_c = (n-1)S$ for the sample covariance matrix $S$ of the predictors, the excess of leverage over its floor is a rescaled squared Mahalanobis distance from the centroid: $(x_i - \bar{x})^\top S^{-1} (x_i - \bar{x}) = (n-1)\bigl(h_{ii} - \frac{1}{n}\bigr)$. Leverage is therefore exactly "distance from the centre of the design", measured in the metric that the design itself induces — a point can be remote in a direction the design already spans well, or moderately remote in a thin direction, and only the second need have extreme leverage when predictors are correlated.

## Interpretation

Because $\hat{y} = Hy$ is linear in the responses, the leverage has a direct sensitivity interpretation: $h_{ii} = \partial \hat{y}_i / \partial y_i$. It is the fraction of a unit change in $y_i$ that reappears in the fitted value at the same position. A leverage of $147/157 \approx 0.94$, which the worked example exhibits, means the fit follows the observation about $94\%$ of the way: the fitted surface is largely *describing that point*, not being checked against it.

The same matrix governs the residuals $e = y - \hat{y} = (I - H)y$. Hoaglin and Welsch compute the residual covariance matrix $\operatorname{Var}(e) = \sigma^2 (I - H)$,{{cite:hoaglin_welsch1978}} (§2, eq. (2.5), p. 17) whose diagonal gives

$$\operatorname{Var}(e_i \mid X) = \sigma^2 (1 - h_{ii}),$$ {{cite:cook_weisberg1982}} (§2.1.2, p. 14)

under the model's assumption $\operatorname{Var}(\varepsilon \mid X) = \sigma^2 I$. The factor $1 - h_{ii}$ is the quantitative content of the warning in the lead: leverage mechanically shrinks the residual. At $h_{ii} = 147/157$ the residual variance is only $10/157 \approx 6\%$ of $\sigma^2$, so a residual that looks reassuringly small may conceal a gross discrepancy between the observation and the pattern of the remaining data. This is why residuals are compared only after studentisation — dividing $e_i$ by $s\sqrt{1 - h_{ii}}$ restores a common scale.{{cite:cook_weisberg1982}} (§2.2.1, eq. (2.2.1), p. 18)

A second interpretation comes from deletion. Refitting without observation $i$ changes the coefficient vector by an amount that Cook expressed in terms of the full-fit residual and the leverage,{{cite:cook1977}} (§2, p. 16) and one consequence is the deleted-residual identity $y_i - \hat{y}_i^{(-i)} = e_i / (1 - h_{ii})$, where $\hat{y}_i^{(-i)}$ is the fitted value at $x_i$ from the model fitted without case $i$ — the identity behind the exact [leave-one-out cross-validation](leave-one-out-cross-validation.qmd) shortcut. The residual that the remaining data "would have shown" at position $i$ is the ordinary residual inflated by the factor $1/(1 - h_{ii})$: at the worked example's $h_{55} = 147/157$ the inflation factor is $157/10 = 15.7$, which is the same fact as the variance shrinkage, read from the other side.

## Properties

The standard facts about leverage are all corollaries of three algebraic properties of $H$: it is symmetric, $H^\top = H$, and idempotent, $H^2 = H$ — the defining properties of an orthogonal projection, whose eigenvalues are consequently either zero or one, $p$ of them equal to one and $n - p$ equal to zero.{{cite:hoaglin_welsch1978}} (§2, pp. 17–18)

1. **The leverages sum to $p$.** Taking the trace and cycling the product, $\operatorname{tr}(H) = \operatorname{tr}\bigl(X(X^\top X)^{-1} X^\top\bigr) = \operatorname{tr}\bigl((X^\top X)^{-1} X^\top X\bigr) = \operatorname{tr}(I_p) = p$, so $\sum_{i=1}^n h_{ii} = p$ and the average leverage is exactly $p/n$.{{cite:hoaglin_welsch1978}} (§2, eq. (2.7), p. 18) Leverage is thus a fixed budget distributed over the observations: the design allocates $p$ units of self-weight in total, and one observation can hold a large share only at the expense of the others.
2. **Each leverage lies in $[0, 1]$.**{{cite:hoaglin_welsch1978}} (§2, eq. (2.6), p. 18) Symmetry and idempotence give $h_{ii} = \sum_{j=1}^n h_{ij}^2$, a sum of squares, so $h_{ii} \ge 0$; and since the sum includes the term $h_{ii}^2$ itself, $h_{ii} \ge h_{ii}^2$, forcing $h_{ii} \le 1$.
3. **With an intercept, $h_{ii} \ge 1/n$.** When the model contains a constant term, Cook and Weisberg show $h_{ii} \ge 1/n$, with equality only at the centroid; without a constant, the lower bound is zero.{{cite:cook_weisberg1982}} (§2.1.1, pp. 12–13, eqs. (2.1.8)–(2.1.9)) The centred decomposition in the Definition section makes the reason transparent: the intercept contributes exactly $1/n$ to every leverage, and the distance term is a sum of squares. An intercept also gives $H\mathbf{1} = \mathbf{1}$: every row of $H$ sums to one, as the motivating example illustrated.
4. **Leverage depends only on $X$.** The matrix $H$, and hence every $h_{ii}$, is a function of the design alone.{{cite:hoaglin_welsch1978}} (§2, p. 17) No property of the responses — not their size, spread or agreement with the model — enters the definition.
5. **The boundary case $h_{ii} = 1$ is degenerate.** Applying property 2's argument to $I - H$, which is also symmetric and idempotent, $1 - h_{ii} = \sum_j (\delta_{ij} - h_{ij})^2$. If $h_{ii} = 1$ the entire $i$th row of $I - H$ vanishes, so $e_i = 0$ for *every* response vector: the fit interpolates the observation exactly, its residual carries no information at all, and deletion quantities with $1 - h_{ii}$ in the denominator cease to be defined. Such points arise when an observation is the sole occupant of a direction the model must fit exactly, for instance the only replicate at an extreme design point of a saturated sub-model.

## Statistical use

In practice the leverages are computed for every fit and screened. Because the average leverage is $p/n$, multiples of the average are the natural yardsticks. Hoaglin and Welsch propose $h_{ii} > 2p/n$ as "a reasonable rule of thumb" for values deserving attention,{{cite:hoaglin_welsch1978}} (§2, p. 18) and a $3p/n$ variant circulates as well; Stevens states the $3p/n$ figure as an approximate cutoff within a specified range of model sizes for Gaussian predictors, not as a universal constant.{{cite:stevens1984}} (p. 337) Huber and Ronchetti instead quote absolute landmarks, regarding leverage values "between 0.2 and 0.5" as risky and values above $0.5$ as cause for stronger concern in robust fitting.{{cite:huber_ronchetti2009}} (§7.2.1, p. 160)

These thresholds must be read as heuristics, and the article returns to the point in Common misconceptions: none of them is the critical value of a test, none has a sampling distribution under a null hypothesis, and each flags an observation for *inspection* — of its measurement, its context, and its effect on the conclusions — rather than for deletion. Their calibration also degrades as $p/n$ grows: since $h_{ii} \le 1$, the $2p/n$ rule can flag nothing at all once $p \ge n/2$, however unevenly the leverage is distributed.

Leverage earns its keep in combination with residuals. The standard displays plot $h_{ii}$ against the observation index or against studentised residuals $r_i = e_i / \bigl(s\sqrt{1-h_{ii}}\bigr)$,{{cite:cook_weisberg1982}} (§2.2.1, eq. (2.2.1), p. 18) so that the two ingredients of influence can be assessed separately before being combined into Cook's distance. Published tables make the design-only nature of the quantity vivid: Leemis tabulates the eleven leverages for Anscombe's first data set — $0.32, 0.24, 0.17, 0.13, 0.10, 0.09, 0.10, 0.13, 0.17, 0.24, 0.32$ for $x = 4, 5, \dots, 14$ — a symmetric profile summing to $p = 2$ that is fixed by the $x$-values alone and would be unchanged whatever the responses had been.{{cite:leemis2023}} (§3.2.1, Ex. 3.3, Tab. 3.3, pp. 130–131)

Finally, because leverage is a design property, it is a design *tool*. The total $\sum_i h_{ii} = p$ is fixed, so the most even allocation possible has every $h_{ii} = p/n$; designs that spread predictor values evenly keep the maximum leverage near this floor, while a design that isolates one remote point hands that point a leverage near one and with it control over the fit in its region — a consideration in [extrapolation](extrapolation.qmd), where predictions are requested exactly at such remote positions.

## Worked example — Same design, same leverage, opposite conclusions

Take the five-point design $x = (0, 1, 2, 3, 10)$ and fit $\hat{y} = \hat{\beta}_0 + \hat{\beta}_1 x$. Here $\bar{x} = 16/5$ and $\sum_k (x_k - \bar{x})^2 = 314/5$, so the closed form gives the exact leverages

$$(h_{11}, h_{22}, h_{33}, h_{44}, h_{55}) = \left(\tfrac{57}{157},\ \tfrac{87}{314},\ \tfrac{35}{157},\ \tfrac{63}{314},\ \tfrac{147}{157}\right) \approx (0.363,\ 0.277,\ 0.223,\ 0.201,\ 0.936),$$

which sum to $p = 2$ as they must. The fifth point, at distance $34/5$ from the centroid while no other point is farther than $16/5$, holds $147/157 \approx 0.936$ of its own fitted value; the $2p/n$ rule of thumb, with threshold $4/5 = 0.8$, flags it and no other point. The fifth row of the hat matrix, $(-23, -6, 11, 28, 147)/157$, shows what that means concretely: $\hat{y}_5$ is built almost entirely from $y_5$ itself, with small corrections from the other responses, two of them negative.

**Scenario A: the remote point agrees.** Let the responses be $y = (1, 3, 5, 7, 21)$, lying exactly on the line $y = 1 + 2x$. Least squares recovers $\hat{\beta}_0 = 1$, $\hat{\beta}_1 = 2$; every residual is zero; Cook's distance for the fifth point is $D_5 = 0$; and deleting the fifth point leaves the fit exactly unchanged, $\hat{\beta}^{(-5)} = (1, 2)$. The highest-leverage point in the design — leverage $0.936$, above every screening threshold — has precisely no influence on anything.

**Scenario B: the remote point disagrees.** Keep the design, and with it every leverage, but change only the last response: $y = (1, 3, 5, 7, 12)$. The fit is dragged to $\hat{\beta}_0 = 364/157 \approx 2.318$ and $\hat{\beta}_1 = 161/157 \approx 1.025$: the slope is nearly halved. Yet the fifth point's own residual is $e_5 = -90/157 \approx -0.573$, the *second smallest in absolute value* among the five residuals $(-207, -54, 99, 252, -90)/157$, and its studentised residual is $r_5 = -\sqrt{3} \approx -1.73$ — unremarkable by any residual standard. The deletion quantities tell the true story: refitting without the fifth point restores $\hat{\beta}^{(-5)} = (1, 2)$ exactly, the deleted residual is $y_5 - \hat{y}_5^{(-5)} = 12 - 21 = -9$, exactly $e_5 / (1 - h_{55}) = (-90/157)/(10/157)$, and Cook's distance is

$$D_5 = \frac{r_5^2}{p} \cdot \frac{h_{55}}{1 - h_{55}} = \frac{3}{2} \cdot \frac{147}{10} = \frac{441}{20} = 22.05,$$

against $D_i < 0.5$ for each of the other four points. The residual factor $r_5^2 / p = 1.5$ is modest; the leverage factor $h_{55}/(1 - h_{55}) = 14.7$ does the damage.

The two scenarios share a design, a hat matrix and a leverage profile, and reach opposite conclusions about the remote point. Nothing in the leverage itself distinguishes them — the difference is entirely in whether the response at the remote position confirms or contradicts the pattern of the rest. That is the exact content of the slogan that leverage is potential, not actual, influence.

## Common misconceptions

### "A high-leverage point is an influential point and should be removed"

This confuses a property of the design with a property of the fit. Influence, as Cook defined it, measures the change in the fit when a case is deleted, and his distance factors into a residual part and a leverage part, $D_i = \frac{e_i^2}{p s^2} \cdot \frac{h_{ii}}{(1 - h_{ii})^2}$ in raw-residual form:{{cite:cook1977}} (§2, p. 16, eqs. (4) and (7)) either factor can be small enough to make the product negligible. Scenario A of the worked example is the standing counterexample: leverage $147/157$, residual zero, Cook's distance zero, deletion changes nothing. Deleting such a point is not harmless caution, either. In Scenario A the remote point carries most of the design's information about the slope: removing it shrinks $\sum_k (x_k - \bar{x})^2$ from $314/5$ to $5$, multiplying $\operatorname{Var}(\hat{\beta}_1) = \sigma^2 / \sum_k (x_k - \bar{x})^2$ by $314/25 \approx 12.6$. Automatic deletion of high-leverage points systematically destroys precisely the observations that pin down the model's behaviour away from the centroid.

### "A small residual shows that a point fits the model"

At high leverage the residual is small *by construction*: the fit has been pulled to the point, and $\operatorname{Var}(e_i \mid X) = \sigma^2 (1 - h_{ii})$ shrinks accordingly.{{cite:cook_weisberg1982}} (§2.1.2, p. 14) In Scenario B the point that halves the slope has the second-smallest residual in the sample, $e_5 \approx -0.573$, while the residual it *would* have shown against the fit from the remaining data is $-9$. The honest check at a high-leverage position is the deleted residual or an influence measure, never the raw residual. The limiting case makes the fallacy undeniable: at $h_{ii} = 1$ the residual is zero for every possible response, so it cannot testify to agreement with anything.

### "Exceeding $2p/n$ is a failed significance test"

The $2p/n$ and $3p/n$ cutoffs are screening conventions. Hoaglin and Welsch offer theirs explicitly as "a reasonable rule of thumb",{{cite:hoaglin_welsch1978}} (§2, p. 18) and there is no null distribution, no Type I error rate and no power calculation behind either number; Stevens's $3p/n$ was stated for a restricted range of model sizes to begin with.{{cite:stevens1984}} (p. 337) A leverage above the threshold is a prompt to examine the observation and to report how much the conclusions move when it is deleted — the sensitivity analysis, not the threshold, is the evidence. Treating the rule as a test also inverts its logic in large models: when $p/n$ is appreciable the threshold approaches or exceeds the maximum possible value $1$, so the "test" passes every design, including badly unbalanced ones.

## Assumptions and limits

1. **Full column rank.** The formula $H = X(X^\top X)^{-1} X^\top$ presumes that $X$ has full column rank $p$. The projection itself — and hence the leverages — remains well defined for a rank-deficient design, with $p$ replaced by $\operatorname{rank}(X)$; Weisberg notes that the same projection is obtained by retaining a basis for the column space.{{cite:weisberg2005}} (§8.1, p. 167) Software that silently drops aliased columns is implicitly making this replacement, and the leverage budget is then the rank, not the nominal number of columns.
2. **The variance statements are model-based.** The projection facts — symmetry, idempotence, trace, bounds — are pure algebra and hold for any responses whatsoever. By contrast $\operatorname{Var}(e_i \mid X) = \sigma^2(1 - h_{ii})$ uses the model's assumption $\operatorname{Var}(\varepsilon \mid X) = \sigma^2 I$;{{cite:cook_weisberg1982}} (§2.1.2, p. 14) under heteroscedasticity or correlation the residual variance at a high-leverage point is no longer guaranteed to shrink by the factor $1 - h_{ii}$, and leverage alone does not describe the point's grip on the fit.
3. **Leverage is silent about correctness.** A leverage value cannot distinguish a data-entry error at a remote position from the most valuable observation in the study. Both receive the same $h_{ii}$; only the response, the measurement process and the subject-matter context can separate them, which is why the screening rules end in inspection rather than deletion.
4. **The $h_{ii} = 1$ degeneracy breaks deletion diagnostics.** Where leverage attains its maximum, the residual is identically zero and deleted residuals and Cook's distance lose their denominators. Such points must be assessed structurally — what the model would say without the direction they alone determine — rather than by any residual-based statistic.
5. **The design-only property is special to least squares.** In generalised linear models the analogous hat matrix involves the fitted weights, $W^{1/2} X (X^\top W X)^{-1} X^\top W^{1/2}$, so the diagonal entries depend on the fitted values and hence on the responses: the clean separation between what the design allows and what the data do is an ordinary-least-squares phenomenon, and in the generalised setting leverage must be interpreted together with the fit, as the treatment of [residuals in a GLM](residuals-in-a-glm.qmd) reflects.

## Connections

- [Ordinary least squares](ordinary-least-squares.qmd) and [multiple linear regression](multiple-linear-regression.qmd) — the fitting method and model class in which $H$ arises; leverage is a property of the fit's geometry before it is a diagnostic.
- [Error and residual](error-and-residual.qmd) — develops $\operatorname{Var}(e_i \mid X) = \sigma^2(1 - h_{ii})$ and the consequences for reading residual plots.
- [Leave-one-out cross-validation](leave-one-out-cross-validation.qmd) — the deleted-residual identity $e_i / (1 - h_{ii})$ makes exact leave-one-out assessment possible from a single fit.
- [Extrapolation](extrapolation.qmd) — prediction positions beyond the design are leverage taken to its limit: the fitted value there is dominated by the model's form rather than by nearby data.
- [Multicollinearity](multicollinearity.qmd) — correlated predictors rotate the Mahalanobis metric in the Definition section, so a point can have high leverage by being unusual in a thin direction of the design even when every marginal predictor value looks ordinary.

## Check yourself

1. A straight line with intercept is fitted to the four predictor values $x = (0, 1, 2, 4)$. Compute all four leverages from the closed form, verify that they sum to $p$, and assess each against the $2p/n$ rule of thumb. What does the comparison reveal about the rule when $n$ is small?

::: {.callout-tip collapse="true" title="Answer"}

Here $\bar{x} = 7/4$ and $\sum_k (x_k - \bar{x})^2 = 35/4$, so $h_{ii} = \frac{1}{4} + \frac{(x_i - 7/4)^2}{35/4}$ gives $(h_{11}, h_{22}, h_{33}, h_{44}) = \left(\frac{3}{5}, \frac{11}{35}, \frac{9}{35}, \frac{29}{35}\right) \approx (0.600, 0.314, 0.257, 0.829)$, summing to $70/35 = 2 = p$. The $2p/n$ threshold is $2 \cdot 2 / 4 = 1$, and since no leverage can exceed $1$, the rule flags nothing — even though $h_{44} = 29/35$ is more than $1.65$ times the average leverage $p/n = 1/2$ and the point at $x = 4$ supplies over four-fifths of its own fitted value. With $p/n$ this large the multiple-of-the-average yardstick has no room to operate; the leverages must be judged relative to $p/n$ directly, which is the small-sample failure mode of the rule of thumb described in Statistical use.

:::

2. Suppose some observation in a least-squares fit has $h_{ii} = 1$. Prove that its residual is zero for every possible response vector, and state what happens to the deleted residual $e_i / (1 - h_{ii})$ and to any attempt to judge the point by its residual.

::: {.callout-tip collapse="true" title="Answer"}

The matrix $I - H$ is symmetric and idempotent, so its $i$th diagonal entry equals the sum of squares of its $i$th row: $1 - h_{ii} = \sum_{j=1}^n (\delta_{ij} - h_{ij})^2$. If $h_{ii} = 1$ the right side is zero, every entry of the row vanishes, and $e_i = \sum_j (\delta_{ij} - h_{ij}) y_j = 0$ identically in $y$: the fit passes through the point whatever its response. The deleted residual $e_i/(1-h_{ii})$ is $0/0$ — undefined, reflecting that the remaining data may place the fitted surface anywhere at $x_i$ along the direction this point alone determined. Judging the point by its residual is vacuous, since the residual is zero by algebraic necessity rather than by agreement with the model.

:::

3. For the four-point design of the motivating example, the responses are $y = (2, 3, 5, 7)$. Use the first row of the hat matrix to compute $\hat{y}_1$, and check the answer against the fitted line obtained directly.

::: {.callout-tip collapse="true" title="Answer"}

The first row of $H$ is $(7, 4, 1, -2)/10$, so $\hat{y}_1 = \frac{1}{10}\bigl(7(2) + 4(3) + 1(5) - 2(7)\bigr) = \frac{17}{10} = 1.7$. Directly: $\bar{x} = 3/2$, $\bar{y} = 17/4$, $\sum_k (x_k - \bar{x})(y_k - \bar{y}) = 17/2$ and $\sum_k (x_k - \bar{x})^2 = 5$, giving slope $17/10$ and intercept $\bar{y} - \frac{17}{10}\bar{x} = 17/10$; the fitted line $\hat{y} = 1.7 + 1.7x$ at $x = 0$ yields $\hat{y}_1 = 1.7$, as the hat matrix promised. The residual is $e_1 = 2 - 1.7 = 0.3$, and note $\operatorname{Var}(e_1 \mid X) = \sigma^2 (1 - h_{11}) = 0.3\,\sigma^2$: at the design's endpoint the residual is drawn from less than a third of the error variance.

:::

## History

The hat matrix and its diagonal were brought to prominence by David C. Hoaglin and Roy E. Welsch, whose paper "The Hat Matrix in Regression and ANOVA" appeared in *The American Statistician* in 1978, preceded by their MIT Sloan working paper of January 1977.{{cite:hoaglin_welsch1977}} (§2, p. 5){{cite:hoaglin_welsch1978}} (§2, pp. 17–18) The $2p/n$ screening rule belongs to this work — it is stated in the 1977 working paper, immediately after the identity $\sum_i h_{ii} = p$, and repeated in the journal article the following year{{cite:hoaglin_welsch1977}} (§2, p. 5){{cite:hoaglin_welsch1978}} (§2, p. 18) — and not, as is sometimes assumed, to Huber's later robust-statistics literature, which addresses high leverage through absolute landmarks instead.{{cite:huber_ronchetti2009}} (§7.2.1, p. 160) In the same period R. Dennis Cook supplied the complementary half of the theory: his 1977 paper defined the distance that bears his name, measuring how the fitted coefficients move when a case is deleted and thereby turning the qualitative distinction between leverage and influence into a computable quantity.{{cite:cook1977}} (§2, p. 16) Cook and Weisberg's 1982 monograph *Residuals and Influence in Regression* then codified the practice — bounds, studentisation, and deletion diagnostics organised around the hat matrix — on which modern regression diagnostics still rests.{{cite:cook_weisberg1982}} (§2.1.1, pp. 12–13; §2.2.1, p. 18)
