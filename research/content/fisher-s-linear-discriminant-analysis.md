## Lead context
The direction separates projected class centres relative to variation within the classes; choosing a decision threshold is a further step.

## Motivating example
Two measurements may both distinguish two species, yet contain nearly the same information. Adding their raw differences can overemphasise a noisy common direction. A projection can instead reward a large difference between class means while penalising its within-class variation. This is the central criterion of Fisher's discriminant construction.{{cite:fisher1936}} (§§I–II, p. 179)

## Definition — Separation after accounting for covariance
Let $d=\mu_1-\mu_2$ and let $S$ be a positive-definite within-class covariance matrix. For a nonzero direction $a$, use
$$
J(a)=\frac{(a^\top d)^2}{2a^\top Sa}.
$$
The factor two corresponds to adding the projected variances of two classes sharing covariance $S$; omitting it changes the criterion's value but not its maximising direction. Multiplying $a$ by any nonzero scalar also leaves $J$ unchanged. The optimisation is a statement about means and covariances and does not require normal class distributions.{{cite:fisher1936}} (§II, p. 179)

## Properties — Whitening the within-class variation
Set $u=S^{1/2}a$ and $v=S^{-1/2}d$. Then
$$
J(a)=\frac{(u^\top v)^2}{2\|u\|^2}\le\frac{\|v\|^2}{2}
=\frac12d^\top S^{-1}d.
$$
Cauchy–Schwarz gives equality precisely when $u$ is parallel to $v$, for $d\ne0$. Hence $a\propto S^{-1}d$. Covariance weighting rescales and rotates the contrast before projecting it; it is more than dividing each coordinate by a separate variance when predictors are correlated.{{cite:fisher1936}} (§II, p. 179){{cite:boyd_vandenberghe2004}} (§A.5.2, symmetric eigenvalue decomposition)

If $S$ is invertible and $d=0$, every nonzero direction has criterion zero. If $S$ is singular, the inverse expression is unavailable. On a pure null direction $a$ with $a^\top S a=0$, the quotient $(a^\top d)^2/(2a^\top S a)$ divides by zero and is undefined (not merely large); unbounded values arise as a limit along nearby positive-variance directions $a+\varepsilon v$ with $v^\top S v>0$ when $a^\top d\ne 0$. If $S=0$, no direction satisfies $a^\top S a>0$, so there is no qualifying positive-variance direction at all. A pseudoinverse alone does not resolve a singular covariance when $a^\top d\ne 0$ for some $a\in\ker S$. If $S\ne 0$ and $d$ lies in the range of $S$, the same proof maximises the ratio over directions outside $\ker S$, while pure null directions remain outside the quotient's domain.{{cite:boyd_vandenberghe2004}} (§§A.5.1–A.5.2)

## Interpretation — A direction is not a complete rule
Under a Gaussian class model with a common covariance matrix, the log posterior odds are affine in $x$, with coefficient $\Sigma^{-1}(\mu_1-\mu_0)$. This supplies a probabilistic interpretation of the Fisher direction. Class priors and error costs affect the threshold; the direction alone does not specify those quantities. Different covariance estimates, class weights, and regularisation choices can therefore produce different fitted classifiers.{{cite:lindholm2022_ml}} (§10.1, pp. 248–252)

Estimating a separate covariance for each class gives quadratic discriminant analysis. Sharing a covariance reduces the number of fitted covariance parameters, but also imposes a substantive model restriction. Positive definiteness requires enough observations spanning the predictor space, not merely a sufficiently large total sample count.{{cite:lindholm2022_ml}} (§10.1, pp. 250–252)

## Worked example
Take class means $\mu_0=(0,0)^\top$, $\mu_1=(2,1)^\top$ and
$$
S=\begin{pmatrix}2&1\\1&2\end{pmatrix}.
$$
Then $S^{-1}d=(1,0)^\top$ and $J_{\max}=1$. Projecting in the raw mean-difference direction $d=(2,1)^\top$ gives
$$
J(d)=\frac{25}{28}\approx0.892857.
$$
The second coordinate's mean difference is redundant for the optimal linear contrast in this example: its correlation with the first coordinate changes the covariance-adjusted direction. With equal Gaussian priors and equal error costs, the optimal boundary is $x_1=1$, the midpoint of the projected class centres.{{cite:lindholm2022_ml}} (§10.1, linear discriminant analysis)

**Your turn.** What happens to the maximum separation if both covariance eigenvalues are doubled while the means stay fixed?

::: {.callout-tip collapse="true" title="Answer"}
Replacing $S$ by $2S$ halves every value of $J(a)$. The optimal direction is proportional to $(2S)^{-1}d=(1/2,0)^\top$, the same projection direction, and the maximum becomes $1/2$.
:::

## Check yourself
### Comparing two directions {#self-check-ex-sl-08-6}
[Fisher's direction](../questions/ex-sl-08-6.qmd): compare the optimal and raw-contrast criteria.

::: {.callout-tip collapse="true" title="Answer"}
With $d=(-3,-2)^\top$ and the displayed covariance, $S^{-1}d=(-3/2,-3/2)^\top$. The maximum is $d^\top S^{-1}d/2=15/4=3.75$. Using $a=d$ gives $a^\top Sa=68/3$ and $J(d)=507/136\approx3.727941$, which is smaller.
:::

### Covariance parameters and rank {#self-check-ex-sl-08-5}
[Parameter counts](../questions/ex-sl-08-5.qmd): count the parameters for three classes and ten predictors.

::: {.callout-tip collapse="true" title="Answer"}
There are $30$ mean parameters and two free prior probabilities. A symmetric ten-dimensional covariance has $55$ parameters. LDA therefore has $30+55+2=87$ and QDA has $30+3(55)+2=197$. Each QDA class needs at least $11$ observations whose centred predictor vectors span ten dimensions; the count alone does not guarantee nonsingularity.
:::
