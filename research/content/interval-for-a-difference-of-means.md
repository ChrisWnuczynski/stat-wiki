## Motivating example
Comparing two population means calls for a single confidence interval on $\mu_1-\mu_2$ rather than visual inspection of whether two separate one-sample intervals overlap. In the unequal-sample-size worked example ($n_1=10$, $n_2=15$), the positive difference $\bar x_1-\bar x_2=3$ indicates that the first population mean is estimated to exceed the second, and the two-sample standard error combines sampling variation from both independent groups.{{cite:openintro2019}} (§7.3.1, confidence interval for a difference of means)

## Definition
In the hypothetical rod-length example ($n_1=n_2=25$), the two independent samples have means $94$ and $100$ mm and sample standard deviations $8$ and $6$ mm, giving $\bar x_1-\bar x_2=-6$ mm, pooled variance $s_p^2=50\text{ mm}^2$, and standard error $2$ mm.

The pooled interval has exact $1-\alpha$ coverage for independent normal samples of sizes $n_1,n_2\ge2$ sharing one common variance $\sigma^2>0$, whether or not $\mu_1=\mu_2$. Equal variance is a substantive modelling assumption that a low-power preliminary variance test in small samples cannot certify; when $\sigma_1^2=\sigma_2^2$ is not justified, the [Welch interval](welch-interval.qmd) uses the unpooled standard error $\sqrt{s_1^2/n_1+s_2^2/n_2}$ with approximate degrees of freedom.{{cite:openintro2019}} (§7.3, “Pooled standard deviation estimate”)

## Properties — From independent pieces to a pivot
Let $\nu=n_1+n_2-2$. Under independent $\operatorname{N}(\mu_j,\sigma^2)$ sampling with $\sigma^2>0$, the standardized mean difference
$$Z=\frac{(\overline X_1-\overline X_2)-(\mu_1-\mu_2)}{\sigma\sqrt{1/n_1+1/n_2}}$$
follows $\operatorname{N}(0,1)$. The two scaled residual sums of squares follow independent $\chi^2_{n_1-1}$ and $\chi^2_{n_2-1}$ laws, so their sum $V=\nu S_p^2/\sigma^2$ follows $\chi^2_\nu$ independently of $(\overline X_1,\overline X_2)$ and hence of $Z$. Thus the [two-sample $t$ pivot](two-sample-t-pivot.qmd) $T=Z/\sqrt{V/\nu}$ follows $t_\nu$ exactly, and inverting $|T|\le t_{\nu,1-\alpha/2}$ yields the pooled $1-\alpha$ interval.{{cite:nist_handbook2002}} (§1.3.5.3, equal-variance two-sample statistic)

## Worked example — Unequal sample sizes
Take two independent normal samples with summaries $n_1=10$, $\bar x_1=12$, $s_1=2$ and $n_2=15$, $\bar x_2=9$, $s_2=3$. Under the common-variance assumption,
$$s_p^2=\frac{9(4)+14(9)}{23}=\frac{162}{23},\qquad SE=\sqrt{\frac{162}{23}\left(\frac1{10}+\frac1{15}\right)}=1.0835.$$
Using $t_{23,0.975}=2.0687$ gives $3\pm2.2413$, or $(0.7587,5.2413)$. The positive interval estimates both sign and magnitude of $\mu_1-\mu_2$ conditional on the equal-variance normal model, weighting each sample variance by its residual degrees of freedom $n_j-1$ rather than equally or by raw $n_j$.{{cite:openintro2019}} (§7.3, “Pooled standard deviation estimate”)

**Your turn.** If both sample sizes are 10, both sample standard deviations are 2, and the mean difference is 1, find the pooled standard error. Does the 95% pooled interval include zero?

::: {.callout-tip collapse="true" title="Answer"}
Here $s_p=2$ and $SE=2\sqrt{1/10+1/10}=0.8944$. The multiplier is $t_{18,0.975}=2.1009$, giving $1\pm1.8791=(-0.8791,2.8791)$, which includes zero.
:::

## Interpretation — Study design
In an observational before-and-after safety record, consecutive monthly counts can be serially correlated and accompanied by shifts in staffing or workload. Whether $\mu_1-\mu_2$ isolates a causal programme effect depends on study design and confounding control, neither of which is verified by a narrow confidence interval.{{cite:openintro2019}} (§7.3.1, independence conditions)

### When Welch changes the calculation
When $\sigma_1^2\ne\sigma_2^2$, $\overline X_1-\overline X_2$ remains normal under normal sampling, and $S_1^2/n_1+S_2^2/n_2$ weights the independent $\chi^2_{n_j-1}$ terms by $\sigma_j^2/[n_j(n_j-1)]$; unless those weights coincide (for instance $(n_1,n_2)=(2,3)$ with $(\sigma_1^2,\sigma_2^2)=(2,6)$, which gives an exact $t_3$ ratio), dividing by $\sqrt{S_1^2/n_1+S_2^2/n_2}$ generally is not an exact Student $t$ variable (the Behrens–Fisher problem). Because the Welch–Satterthwaite formula plugs sample variances into the degrees of freedom, the [Welch interval](welch-interval.qmd) calibrates $\overline X_1-\overline X_2\pm t_{\nu_W,1-\alpha/2}\sqrt{s_1^2/n_1+s_2^2/n_2}$ approximately via
$$\nu_W=\frac{(s_1^2/n_1+s_2^2/n_2)^2}{(s_1^2/n_1)^2/(n_1-1)+(s_2^2/n_2)^2/(n_2-1)},$$
which need not be an integer and avoids two-stage pre-testing for equal variances; when $n_1=n_2$, the pooled and unpooled standard errors agree algebraically even though $\nu_W\le n_1+n_2-2$ whenever $s_1^2\ne s_2^2$.{{cite:nist_handbook2002}} (§1.3.5.3, Welch–Satterthwaite formula)

## Common misconceptions
[Paired samples](paired-samples.qmd) arise from experimental linkage — measuring the same subject twice or matching units in pairs — not from equal sample sizes $n_1=n_2$. Treating paired data as two independent samples omits the within-pair covariance term in $\operatorname{Var}(X_1-X_2)$, whereas pairing genuinely independent groups fabricates arbitrary differences. Likewise, an interval for $\mu_1-\mu_2$ bounds a difference of population means, not the noisier difference $X_{1,\mathrm{new}}-X_{2,\mathrm{new}}$ targeted by a [prediction interval](prediction-interval.qmd).{{cite:nist_handbook2002}} (§1.3.5.3, paired and unpaired data)

## Lead context
An interval for a difference of means compares two normal samples.

Under equal population variances, pooling residual sums of squares gives standard error $s_p\sqrt{1/n_1+1/n_2}$ for $\bar x_1-\bar x_2$ and an exact $t_{n_1+n_2-2}$ critical value; the resulting interval targets $\mu_1-\mu_2$ directly, which is a distinct event from non-overlap of two separate single-mean intervals.{{cite:openintro2019}} (§7.3.1, confidence interval for a difference of means)

## Intuition
Under independence, variances of sample means add: $\operatorname{Var}(\overline X_1-\overline X_2)=\sigma_1^2/n_1+\sigma_2^2/n_2$, which simplifies to $\sigma^2(1/n_1+1/n_2)$ when $\sigma_1^2=\sigma_2^2=\sigma^2$. Pooling combines all $(n_1-1)+(n_2-1)$ residual degrees of freedom into one unbiased estimator $s_p^2$, weighting the larger sample more heavily: when $n_1=10,s_1=2$ and $n_2=15,s_2=3$, $s_p^2=162/23\approx7.0435$ sits closer to $9$ than to $4$, giving $SE\approx1.0835$ and a $95\%$ interval $(0.7587,5.2413)$ around $\bar x_1-\bar x_2=3$ that excludes zero, whereas $n_1=n_2=10$, $s_1=s_2=2$ around difference $1$ gives $SE\approx0.8944$ and $(-0.8791,2.8791)$, which includes zero.{{cite:openintro2019}} (§7.3, “Pooled standard deviation estimate”)

## Statistical use
Inspecting two separate $95\%$ intervals for overlap is more conservative than testing $\mu_1-\mu_2=0$ because $\sqrt{\mathrm{SE}_1^2+\mathrm{SE}_2^2}<\mathrm{SE}_1+\mathrm{SE}_2$ for positive standard errors. With known $\mathrm{SE}_1=\mathrm{SE}_2=1$ and observed means $0$ and $3$, the individual $95\%$ intervals $[-1.96,1.96]$ and $[1.04,4.96]$ overlap substantially, yet the difference $\bar x_2-\bar x_1=3$ has standard error $\sqrt 2\approx1.4142$ and $95\%$ interval $[0.228,5.772]$, excluding zero. Estimated variances replace $1.96$ with $t$ quantiles without changing that Pythagorean inequality.{{cite:openintro2019}} (§7.3.1, confidence interval for a difference of means){{cite:nist_handbook2002}} (§1.3.5.3, equal-variance two-sample statistic)

## Connections
The pooled interval inverts the equal-variance two-sample $t$ test via [test–interval duality](tests-and-confidence-intervals.qmd). When sample sizes and spreads both differ, pooling can substantially misstate coverage if the smaller group has the larger variance; the [Welch interval](welch-interval.qmd) avoids that distortion, while an [interval for a ratio of variances](interval-for-a-ratio-of-variances.qmd) assesses $\sigma_1^2/\sigma_2^2$ directly. Across all cases, the nominal $95\%$ level describes repeated independent sampling of the procedure, not posterior probability on a single realized interval.{{cite:nist_handbook2002}} (§1.3.5.3, Welch–Satterthwaite formula){{cite:openintro2019}} (§7.3.1, independence conditions)
