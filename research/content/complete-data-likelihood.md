## Motivating example
Two mixture cases have component probabilities $0.4$ and $0.6$. With the labels known, the first case contributes $0.4\times 0.5=0.2$ and the second contributes $0.6\times 0.8=0.48$. The complete likelihood of the labelled pair is $0.096$.

## Intuition — The likelihood if the labels were seen
A mixture observation is produced by one component, but the component label is not in the data. The observed likelihood sums over those labels, and the logarithm of that sum is awkward to maximise. The complete-data likelihood is the joint density or mass of the measurement and the label, not a joint probability when the measurement is continuous. With the label known, each case contributes only its active term, and the sample contribution is a product of those terms rather than a sum inside a logarithm. That product across cases assumes independent measurement-label pairs given the model parameters. Replacing the unseen indicator by its conditional probability is the step that turns this likelihood into the function EM actually maximises.{{cite:bishop2006}} (eqs. 9.35–9.36, p. 443)

## Definition — A product over the active component
Give case $i$ a latent indicator with a single $1$, in coordinate $h$ when component $h$ produced the case, and write $z_i$ for that active label, so the indicator $z_{ih}$ equals $1$ only for $h=z_i$. For weights $\pi_h$ and component densities or masses $f_h$, the product and the log sum run over active labels only,
$$
L_C=\prod_{i=1}^n \pi_{z_i} f(x_i\mid z_i),
\qquad
\ell_C=\sum_{i=1}^n\bigl[\ln\pi_{z_i}+\ln f(x_i\mid z_i)\bigr],
$$
where $f(x_i\mid z_i)$ denotes $f_{z_i}(x_i)$. The active term is $\pi_{z_i} f(x_i\mid z_i)$: inactive factors and inactive log terms are omitted, so a zero-weight component does not produce $0^0$ or $0\ln 0$. An active term of zero makes $L_C=0$ and $\ell_C=-\infty$. The product across cases assumes independent measurement-label pairs given the model parameters. If a fair label is copied across two cases that share the same component measurement laws, the joint label probability of two ones is $1/2$, not $(1/2)^2$. Bishop records the complete-data likelihood for normal component densities. The observed likelihood of one case is the sum of those component contributions, not any single one of them.{{cite:bishop2006}} (eqs. 9.35–9.36, p. 443)

::: {.callout-note collapse="true" title="Proof"}
::: {.proof}
Fix one case and two components, and suppose the active label is component $1$. The contribution is the active term $\pi_1 f_1$; the inactive factor is omitted, not written with exponent $0$. If instead the active label is component $2$, the contribution is $\pi_2 f_2$. An active term of zero makes that contribution zero, so $L_C=0$ and $\ell_C=-\infty$. The observed density of the case is the sum of those two mutually exclusive contributions, $\pi_1 f_1+\pi_2 f_2$. Taking logarithms of the active terms turns the complete-data product across cases into the sum $\ell_C$. Linearity in $z_{ih}$ is immediate from that sum once inactive log terms are omitted.{{cite:bishop2006}} (eq. 9.36, p. 443)
:::
:::

## Worked example — Two cases, two components
Take $\pi_1=0.4$, $\pi_2=0.6$. For the first case let $f_1=0.5$ and $f_2=0.1$, and suppose the label is component $1$. Its complete contribution is $0.4\times 0.5=0.2$. For the second case let $f_1=0.2$ and $f_2=0.8$, with label component $2$. Its contribution is $0.6\times 0.8=0.48$. The complete likelihood of the two labelled cases is $0.2\times 0.48=0.096$, and $\ell_C=\ln 0.096=-2.343$ to three decimal places.

The observed likelihood does not use the labels. The first case contributes $0.4\times 0.5+0.6\times 0.1=0.26$. The second contributes $0.4\times 0.2+0.6\times 0.8=0.56$. The product is $0.26\times 0.56=0.1456$, with logarithm $-1.927$ to three decimal places. The complete value $0.096$ is smaller because it includes one latent label rather than summing both.{{cite:bishop2006}} (eqs. 9.35–9.36, p. 443)

**Your turn.** Keep the same densities and weights, and switch the first label to component $2$. Find that case's complete contribution, and the complete likelihood of the two cases if the second label stays on component $2$.

::: {.callout-tip collapse="true" title="Answer"}
The first case now contributes $0.6\times 0.1=0.06$. With the second contribution still $0.48$, the complete likelihood is $0.06\times 0.48=0.0288$.
:::

## Connections — What the E step is averaging
The [EM algorithm](em-algorithm.qmd) replaces each $z_{ih}$ in $\ell_C$ by its conditional expectation given the case, then maximises. Those conditional probabilities are the responsibilities in a [finite mixture model](finite-mixture-model.qmd). The [likelihood function](likelihood-function.qmd) of the observed sample is the product of the sums, which is what $\ell_C$ avoids; that product across cases assumes independent measurement-label pairs given the model parameters. The algebra is the same for a normal component and for any other component density or mass: the active term is $\pi_{z_i} f(x_i\mid z_i)$, and inactive factors are omitted.{{cite:bishop2006}} (eqs. 9.30 and 9.36, pp. 440–443)
