"""Topic pages, other names, and extra term links.

A chapter heading gets a page of its own when something names it: a link
phrase, a named topic, an other name, a See also group, material in
article_extras.py, a title shared with a heading in another chapter, or PAGES
below. build_wiki.py copies the section's text onto the page and puts a "Main
article" line under the heading. Other headings stay in their chapter only;
the address of a page one used to have redirects to the heading. This file
holds what the build cannot work out for itself.

TITLES    A page title for a heading whose own words need its chapter to make
          sense ("The ingredients" becomes "Ingredients of a hypothesis test").
          Two headings given the same title share one page, with both texts.
SAME_AS   Headings that are the same idea as an existing article. They get a
          "Main article" line pointing there instead of a page of their own.
PAGES     Headings that name an idea a reader would look up, and keep a page
          of their own although no phrase links to them yet.
TOPICS    Ideas the chapters name inside a paragraph. Each gets a page with a
          short lead and the paragraphs that discuss it. A topic with the same
          title as a heading's page adds its lead and links to that page.
ALIASES   Other names for an existing page. Each becomes a redirect.
RELATED   Pages on one idea in different parts, listed under each other's
          See also.
LINKS     Phrases to link beyond the topic names, tried in this order before
          the build's own term list (LINKS_LAST after it).

A place in a chapter is written "file#anchor" for a heading, or
"file: phrase" for the paragraph that first contains the phrase.
"""

import re

# Part names, as in build_wiki.PARTS.
P, SP, I, D = "Probability", "Stochastic processes", "Statistical inference", "Data analysis"
B, G, S, L = "Bayesian statistics", "Generalised linear models", "Smoothing", "Statistical learning"
C, T = "Correlated data", "Time series"


def phrase_regex(phrase: str) -> str:
    """A plain phrase as a pattern: either dash or a space between words, either
    apostrophe, and an optional plural. A phrase that starts "re:" is a pattern."""
    if phrase.startswith("re:"):
        return phrase[3:]
    if re.search(r"[\[\]()?|\\*+]", phrase):
        return phrase  # already a pattern, such as "Wald tests?"
    out = re.escape(phrase)
    out = out.replace(r"\ ", "[- ]").replace(r"\-", "[- ]?").replace("–", "(?:--|–|-)").replace("'", "['’]?")
    if not re.search(r"(s|[A-Z])$", phrase) and phrase[-1].isalpha():
        out += "(?:s|es)?"
    return out


def link(phrases, target, scope=None, exclude=()):
    """A term link. target is "slug" (an article or topic page), "CODE" (a
    chapter), or "CODE#Heading text" (a heading in a chapter)."""
    pattern = "|".join(phrase_regex(p) for p in ([phrases] if isinstance(phrases, str) else phrases))
    if "#" in target:
        code, key = target.split("#", 1)
    elif re.fullmatch(r"[A-Z]+\d+", target):
        code, key = target, ""
    else:
        code, key = "ART", target
    return (pattern, code, key, set(scope) if scope else None, set(exclude))


def topic(term, home, lead, also=(), links=(), scope=None, exclude=(), late=False):
    return {
        "term": term,
        "home": home,
        "lead": lead.strip(),
        "also": list(also),
        "links": list(links),
        "scope": set(scope) if scope else None,
        "exclude": set(exclude),
        "late": late,
    }



# ---------------------------------------------------------------------------
# Titles for headings that need their chapter to make sense. Headings given
# the same title share a page.
# ---------------------------------------------------------------------------

_TITLES = """
01-introduction-to-glms.qmd#s-binary-responses | Binary responses in a GLM
01-introduction-to-glms.qmd#s-clotting-times | Clotting-time data
01-introduction-to-glms.qmd#s-disease-and-cholesterol | Cholesterol and heart disease
01-introduction-to-glms.qmd#s-the-cholesterol-fit | Cholesterol and heart disease
01-introduction-to-glms.qmd#s-maximum-likelihood-and-fisher-scoring | Maximum likelihood in a GLM
01-introduction-to-glms.qmd#s-three-links | Logit, probit and complementary log-log links
01-introduction-to-glms.qmd#s-what-the-software-prints | Reading glm output in R
01-introduction-to-glms.qmd#s-the-normal-distribution | Normal distribution as an exponential family
01-introduction-to-glms.qmd#s-the-poisson-distribution | Poisson distribution as an exponential family
01-introduction-to-glms.qmd#s-the-binomial-distribution | Binomial distribution as an exponential family
02-inference-and-counts.qmd#s-binomial-counts | Binomial counts in a GLM
02-inference-and-counts.qmd#s-cholesterol-with-standard-errors | Cholesterol and heart disease
02-inference-and-counts.qmd#s-counts | Count responses
02-inference-and-counts.qmd#s-mine-injuries | Mine fracture counts
02-inference-and-counts.qmd#s-two-models-with-a-real-distribution | Count models beyond the Poisson
03-gamma-and-quasi.qmd#s-clotting-times-three-ways | Clotting-time data
03-gamma-and-quasi.qmd#s-leaf-blotch | Leaf-blotch data
03-gamma-and-quasi.qmd#s-positive-continuous-responses | Positive continuous responses
04-categorical-responses.qmd#s-addiction-categories | Addiction data
04-categorical-responses.qmd#s-nominal-categories | Nominal responses
04-categorical-responses.qmd#s-ordinal-data-built-from-binary-splits | Ordinal responses
05-comparisons-and-deviance.qmd#s-reading-the-addiction-model | Addiction data
05-comparisons-and-deviance.qmd#s-bradley-terry | Bradley–Terry model
05-comparisons-and-deviance.qmd#s-residuals-are-not | Residuals in a GLM
06-smooth-means.qmd#s-a-roughness-penalty | Roughness penalty
06-smooth-means.qmd#s-kyphosis-and-age | Kyphosis data
06-smooth-means.qmd#s-lidar | Lidar data
08-random-intercepts.qmd#s-a-random-intercept | Random intercept model
08-random-intercepts.qmd#s-what-is-fixed-and-what-is-random | Fixed and random effects
08-slopes-and-glmms.qmd#s-a-bernoulli-response | Generalised linear mixed model
08-slopes-and-glmms.qmd#s-a-slope-that-belongs-to-the-block | Random slopes
08-slopes-and-glmms.qmd#s-sleep-deprivation | Sleep-deprivation data
09-marginal-models.qmd#s-the-average-and-the-person | Marginal and conditional effects
09-marginal-models.qmd#s-warp-breaks | Warp-breaks data
11-forecasting.qmd#s-accidental-deaths | Accidental-deaths data
11-forecasting.qmd#s-a-hundred-minutes-of-traffic | Traffic data
12-time-series.qmd#s-stationarity | Stationarity of a time series
bayes-01-foundations.qmd#s-what-is-random | What is random in Bayesian inference
bayes-02-beta-binomial.qmd#s-conjugate-update-with-every-constant-shown | Beta–Binomial conjugate update
bayes-02-beta-binomial.qmd#s-numerical-example-five-future-tosses | Five future tosses
bayes-02-beta-binomial.qmd#s-worked-prior-sensitivity-calculation | Prior sensitivity
bayes-03-normal-models.qmd#s-unknown-mean-known-variance | Normal mean with known variance
bayes-03-normal-models.qmd#s-unknown-variance-known-mean | Normal variance with known mean
bayes-04-mcmc.qmd#s-metropolis-hastings | Metropolis–Hastings algorithm
bayes-04-mcmc.qmd#s-normal-mean-and-variance-example | Gibbs sampler for a normal mean and variance
bayes-04-mcmc.qmd#s-a-four-state-random-walk | Four-state random walk
bayes-05-categorical.qmd#s-moments-and-the-mode | Moments and mode of the Dirichlet
bayes-06-testing.qmd#s-posterior-odds-and-bayes-factors | Bayes factors and posterior odds
bayes-08-hierarchy.qmd#s-a-first-hierarchy-tg5-cattle-studies | TG5 cattle studies
bayes-08-hierarchy.qmd#s-rat-tumours-why-a-hierarchy | Rat-tumour data
bayes-09-linear-regression.qmd#s-worked-regression-example | Eight-point Bayesian regression
da-02-descriptive-statistics.qmd#s-the-table | Data table
da-02-descriptive-statistics.qmd#s-transformations | Transformations of data
da-08-linear-model-examples.qmd#s-transformations | Transformations of data
da-03-using-r.qmd#s-data-frames | Data frames in R
da-03-using-r.qmd#s-values-vectors-and-assignment | Vectors and assignment in R
da-03-using-r.qmd#s-plots-and-model-fits | Plots and model fits in R
da-04-estimation-examples.qmd#s-large-samples | Large-sample intervals
da-04-estimation-examples.qmd#s-proportions | Intervals for proportions
da-06-anova-examples.qmd#s-checking-the-model | Checking an analysis-of-variance model
da-06-anova-examples.qmd#s-two-factors | Two-factor analysis of variance
da-07-regression-examples.qmd#s-checking-the-assumptions | Checking regression assumptions
da-07-regression-examples.qmd#s-one-explanatory-variable | Regression with one explanatory variable
da-07-regression-examples.qmd#s-several-explanatory-variables | Regression with several explanatory variables
da-08-linear-model-examples.qmd#s-birth-weight | Birth-weight data
da-08-linear-model-examples.qmd#s-checking-the-final-model | Checking a linear model
da-09-chi-square-examples.qmd#s-seeing-the-approximation | Seeing the chi-squared approximation
inf-01-statistical-inference.qmd#s-a-running-example-milk-cartons | Milk-carton example
inf-01-statistical-inference.qmd#s-what-the-rest-of-this-section-does | Overview of statistical inference
inf-02-estimation.qmd#s-binomial | Maximum likelihood for a binomial proportion
inf-02-estimation.qmd#s-normal | Maximum likelihood for a normal sample
inf-03-confidence-intervals.qmd#s-a-difference-of-means | Interval for a difference of means
inf-03-confidence-intervals.qmd#s-a-proportion | Interval for a proportion
inf-03-confidence-intervals.qmd#s-a-ratio-of-variances | Interval for a ratio of variances
inf-03-confidence-intervals.qmd#s-a-variance | Interval for a normal variance
inf-03-confidence-intervals.qmd#s-coverage | Coverage
inf-03-confidence-intervals.qmd#s-how-large-a-sample | Sample size for a confidence interval
inf-03-confidence-intervals.qmd#s-one-normal-sample | Intervals for one normal sample
inf-03-confidence-intervals.qmd#s-two-normal-samples | Intervals for two normal samples
inf-04-hypothesis-tests.qmd#s-one-proportion | Test for one proportion
inf-04-hypothesis-tests.qmd#s-tests-and-intervals | Tests and confidence intervals
inf-04-hypothesis-tests.qmd#s-the-eight-steps | Eight steps of a hypothesis test
inf-04-hypothesis-tests.qmd#s-the-ingredients | Ingredients of a hypothesis test
inf-04-hypothesis-tests.qmd#s-two-samples | Two-sample tests
inf-05-chi-square.qmd#s-estimated-parameters | Chi-squared test with estimated parameters
inf-05-chi-square.qmd#s-known-cell-probabilities | Chi-squared test with known cell probabilities
inf-06-regression.qmd#s-a-bivariate-normal-sample | Correlation in a bivariate normal sample
inf-07-anova.qmd#s-blocks | Blocks in analysis of variance
inf-07-anova.qmd#s-two-treatments-the-paired-t-test | Paired t test as a block design
prob-01-experiments.qmd#s-probability | Axioms of probability
prob-02-random-variables.qmd#s-bernoulli-and-binomial | Bernoulli and binomial distributions
prob-02-random-variables.qmd#s-gamma-and-chi-squared | Gamma and chi-squared distributions
prob-02-random-variables.qmd#s-transforms | Generating functions
prob-05-transforms-and-limits.qmd#s-one-variable-and-a-sum | Distribution of a function or a sum
prob-06-markov-chains.qmd#s-simulation | Simulating a Markov chain
prob-07-reliability.qmd#s-lifetimes | Lifetimes of systems
prob-07-reliability.qmd#s-structure | Structure of a system
sl-01-multivariate-normal.qmd#s-one-species-or-three | Iris: one species or three
sl-01-multivariate-normal.qmd#s-the-normal-density | Multivariate normal density
sl-02-normal-inference.qmd#s-a-confidence-region-for-the-mean | Confidence region for a normal mean vector
sl-02-normal-inference.qmd#s-a-joint-mean-test-for-setosa | Joint mean test for setosa
sl-02-normal-inference.qmd#s-confidence-statements | Simultaneous confidence statements
sl-02-normal-inference.qmd#s-the-mean | Maximum likelihood for a normal mean vector
sl-02-normal-inference.qmd#s-the-covariance-and-the-invariance-lemma | Maximum likelihood for a covariance matrix
sl-02-normal-inference.qmd#s-the-likelihood-of-a-normal-sample | Likelihood of a multivariate normal sample
sl-02-normal-inference.qmd#s-hypotheses-and-the-likelihood-ratio | Hotelling's T² as a likelihood-ratio test
sl-02-normal-inference.qmd#s-the-two-sample-test | Two-sample Hotelling T² test
sl-02-normal-inference.qmd#s-the-univariate-test-as-a-template | Univariate t test as a template for T²
sl-03-principal-components.qmd#s-choosing-components | Choosing the number of principal components
sl-03-principal-components.qmd#s-derivation-by-lagrange-multipliers | Principal components by Lagrange multipliers
sl-03-principal-components.qmd#s-reconstruction | Reconstruction from principal components
sl-04-kmeans.qmd#s-initialisation-and-restarts | Initialising k-means
sl-04-kmeans.qmd#s-the-criterion | K-means criterion
sl-04-kmeans.qmd#s-voronoi-geometry | Voronoi tessellation
sl-05-mixtures-em.qmd#s-iris-membership | Iris mixture membership
sl-05-mixtures-em.qmd#s-pathologies-and-practical-advice | Pathologies of mixture likelihoods
sl-05-mixtures-em.qmd#s-uncertainty-about-the-parameters | Uncertainty about mixture parameters
sl-06-model-selection.qmd#s-bayes-factors-and-posterior-odds | Bayes factors and posterior odds
sl-06-model-selection.qmd#s-laplace-approximation-of-the-integral | Laplace approximation
sl-06-model-selection.qmd#s-make-the-bic-convention-explicit | BIC sign conventions
sl-06-model-selection.qmd#s-reading-the-criterion | Reading the BIC
sl-06-model-selection.qmd#s-the-kullback-leibler-connection | Kullback–Leibler divergence
sl-08-discriminant-analysis.qmd#s-posterior-probabilities-and-the-bayes-rule | Bayes classifier
sl-08-discriminant-analysis.qmd#s-the-discriminant-boundary | LDA decision boundary
sl-08-discriminant-analysis.qmd#s-unequal-costs | Classification with unequal costs
sl-09-error-rates.qmd#s-choosing-an-estimator | Choosing an error-rate estimator
sl-10-logistic-regression.qmd#s-logistic-and-probit | Logistic and probit models
sl-10-logistic-regression.qmd#s-more-than-two-classes | Multinomial logistic regression
sl-10-logistic-regression.qmd#s-score-and-hessian | Score and Hessian of logistic regression
sl-11-nearest-neighbours.qmd#s-distance-and-scale | Distance and scale in nearest neighbours
sl-12-classification-trees.qmd#s-building-a-tree | Building a classification tree
sl-12-classification-trees.qmd#s-controlling-the-size | Tree size and pruning
sl-13-ensembles.qmd#s-an-error-decomposition-for-regression | Ensemble error decomposition
sl-13-ensembles.qmd#s-the-three-free-quantities | Random-forest tuning parameters
sl-13-ensembles.qmd#s-the-weight-update-is-a-stagewise-step | AdaBoost as forward stagewise fitting
sl-14-neural-units.qmd#s-a-hidden-layer | Hidden layer
sl-14-neural-units.qmd#s-approximation-on-a-cube | Universal approximation
sl-14-neural-units.qmd#s-names-used-from-here-on | Neural-network terminology
sl-14-neural-units.qmd#s-the-unit | Neural unit
sl-14-neural-units.qmd#s-what-one-threshold-unit-can-separate | Linear separability
sl-14-neural-units.qmd#s-what-still-has-to-be-chosen | Choices in a neural network
sl-14-neural-units.qmd#s-where-the-calculation-came-from | History of the neural unit
sl-14-neural-units.qmd#s-why-a-single-unit-cannot-compute-xor | XOR problem
sl-14-neural-units.qmd#s-with-a-bias | Threshold unit with a bias
sl-14-neural-units.qmd#s-without-a-bias | Threshold unit without a bias
sl-15-backpropagation.qmd#s-the-error | Training error of a network
sl-15-backpropagation.qmd#s-the-delta-form | Delta rule
sl-15-backpropagation.qmd#s-behaviour-on-xor | Backpropagation on XOR
sl-16-networks-in-practice.qmd#s-applications | Applications of neural networks
sl-16-networks-in-practice.qmd#s-a-variance-argument | Variance argument for weight initialisation
sl-16-networks-in-practice.qmd#s-generalisation | Generalisation of a network
sl-16-networks-in-practice.qmd#s-preparing-the-data | Preparing data for a network
sl-17-support-vectors.qmd#s-the-hard-margin-quadratic-programme | Hard-margin support vector machine
sl-17-support-vectors.qmd#s-the-nonlinear-programme | Kernel support vector machine
sl-17-support-vectors.qmd#s-what-the-multipliers-say | Support vectors and their multipliers
sl-18-high-dimensional.qmd#s-choosing | Choosing the lasso penalty
sl-18-high-dimensional.qmd#s-extensions | Extensions of the lasso
sl-18-high-dimensional.qmd#s-principal-components-of-the-matrix | Principal components of the colon-cancer matrix
sl-18-high-dimensional.qmd#s-regression | Regression when p is greater than n
sl-18-high-dimensional.qmd#s-the-alon-colon-cancer-matrix | Alon colon-cancer data
sl-18-high-dimensional.qmd#s-what-the-question-is | Questions to ask of high-dimensional data
sl-18-high-dimensional.qmd#s-where-the-columns-come-from | Where high-dimensional columns come from
sl-19-graphical-models.qmd#s-choosing-edges | Choosing graph edges
sl-19-graphical-models.qmd#s-the-constrained-likelihood | Constrained likelihood for a graph
sl-19-graphical-models.qmd#s-the-log-density | Log density of a Gaussian graphical model
sl-19-graphical-models.qmd#s-solving-by-regression | Fitting a graph by regression
sp-01-stochastic-processes.qmd#s-a-modelling-checklist | Modelling checklist for a stochastic process
sp-01-stochastic-processes.qmd#s-a-small-toolkit | Toolkit for stochastic processes
sp-01-stochastic-processes.qmd#s-the-object-being-modelled | What a stochastic process models
sp-02-branching.qmd#s-definition-and-the-probability-generating-function | Galton–Watson process
sp-02-branching.qmd#s-extinction-as-a-fixed-point | Extinction probability
sp-03-random-walks.qmd#s-accumulation-and-scale | Drift and scale of a random walk
sp-03-random-walks.qmd#s-expected-duration | Expected duration of a random walk
sp-04-discrete-markov.qmd#s-hitting-questions-use-the-same-principle | Hitting probabilities
sp-04-discrete-markov.qmd#s-transition-rules | Transition matrix
sp-05-classes-and-reversibility.qmd#s-communication-and-closed-classes | Communicating classes
sp-06-poisson-processes.qmd#s-a-poisson-process-in-the-plane | Spatial Poisson process
sp-06-poisson-processes.qmd#s-changing-rates | Nonhomogeneous Poisson process
sp-06-poisson-processes.qmd#s-forward-equations-and-a-rare-event-limit | Forward equations of the Poisson process
sp-06-poisson-processes.qmd#s-homogeneous-counts-and-waiting-times | Counts and waiting times of a Poisson process
sp-07-continuous-markov.qmd#s-building-a-sample-path | Simulating a continuous-time Markov chain
sp-07-continuous-markov.qmd#s-evolution-equations | Kolmogorov forward and backward equations
sp-07-continuous-markov.qmd#s-stationarity-balance-and-recurrence | Stationarity in continuous time
sp-07-continuous-markov.qmd#s-the-two-state-chain | Two-state continuous-time chain
sp-08-queues.qmd#s-a-repair-model | Machine-repair model
sp-08-queues.qmd#s-one-server-m-m-1 | M/M/1 queue
sp-08-queues.qmd#s-several-servers-and-a-finite-waiting-room | Multi-server and finite-capacity queues
sp-08-queues.qmd#s-unlimited-servers-m-m | M/M/∞ queue
sp-09-probability-spaces.qmd#s-countable-operations-on-a-sequence-of-events | Limits of sequences of events
sp-11-convergence.qmd#s-four-modes | Four modes of convergence
sp-11-convergence.qmd#s-inequalities-and-passing-a-limit-inside-the-expectation | Inequalities and limits under the expectation
sp-12-extremes.qmd#s-three-tails | Three tail types for maxima
sp-12-extremes.qmd#s-what-the-classification-says | Extreme-value classification
"""
TITLES = dict(tuple(x.strip() for x in line.split("|")) for line in _TITLES.strip().splitlines())

# The file name is already published. The title can change; this slug stays.
SLUGS = {
    "02-inference-and-counts.qmd#s-mine-injuries": "mine-injury-data",
    "sl-18-high-dimensional.qmd#s-regression": "regression-when-p-n",
    "03-gamma-and-quasi.qmd#s-bids-for-a-bankrupt-firm": "bids-for-a-bankrupt-firm",
}

# Headings that are an existing article under another name.
SAME_AS = {
    "01-introduction-to-glms.qmd#s-mean-and-variance": "mean-and-variance-of-an-exponential-family",
    "bayes-01-foundations.qmd#s-prior-predictive-and-posterior-predictive-distributions": "prior-and-posterior-predictive-distributions",
    "bayes-02-beta-binomial.qmd#s-nonconjugate-priors": "conjugacy-is-optional",
    "da-06-anova-examples.qmd#s-one-factor": "one-way-analysis-of-variance",
    "inf-07-anova.qmd#s-one-factor": "one-way-analysis-of-variance",
    "prob-01-experiments.qmd#s-independence": "independent-events",
    "prob-02-random-variables.qmd#s-exponential": "exponential-distribution",
    "prob-02-random-variables.qmd#s-geometric": "geometric-distribution",
    "prob-02-random-variables.qmd#s-hypergeometric": "hypergeometric-distribution",
    "prob-02-random-variables.qmd#s-normal": "normal-distribution",
    "prob-02-random-variables.qmd#s-poisson": "poisson-distribution",
    "prob-02-random-variables.qmd#s-uniform": "uniform-distribution",
    "prob-03-simulation.qmd#s-acceptance-and-rejection": "acceptance-rejection-method",
    "prob-03-simulation.qmd#s-inverse-transform": "inverse-transform-method",
    "sl-02-normal-inference.qmd#s-the-null-distribution": "null-distribution-of-hotelling-s",
    "sl-03-principal-components.qmd#s-directions-and-scores": "principal-component-directions-and-scores",
    "sl-04-kmeans.qmd#s-lloyd-s-algorithm": "lloyd-s-k-means-algorithm",
    "sl-09-error-rates.qmd#s-a-confusion-matrix": "confusion-matrix",
    "sl-09-error-rates.qmd#s-fold-cross-validation": "fold-cross-validation",
    "sl-09-error-rates.qmd#s-leave-one-out": "leave-one-out-cross-validation",
    "sl-09-error-rates.qmd#s-the-error-of-a-fixed-rule": "fixed-rule-error",
    "sl-11-nearest-neighbours.qmd#s-a-rank-distance": "rank-distance",
    "sl-14-neural-units.qmd#s-the-unit": "artificial-neuron",
    "sl-17-support-vectors.qmd#s-the-dual": "hard-margin-dual",
    "sp-09-probability-spaces.qmd#s-borel-cantelli": "borel-cantelli-lemmas",
}

# Duplicate boxes in secondary chapters that unify onto one canonical concept article.
BOX_SAME_AS = {
    "def-sl-01-multivariate-normal": (
        "multivariate-normal-distribution",
        "multivariate-normal-distribution-sl-01-multivariate-normal",
    ),
    "def-nonparametric-bootstrap": ("bootstrap", "nonparametric-bootstrap"),
    "prp-sl-02-invariance": (
        "invariance-of-maximum-likelihood",
        "invariance-of-the-maximum-likelihood-estimator",
    ),
    "def-covariance-matrix": (
        "mean-vector-and-covariance-matrix",
        "expectation-vector-and-covariance-matrix",
    ),
}

# Retired duplicate article slugs unified onto a canonical article slug.
MERGED = {
    "multivariate-normal-distribution-sl-01-multivariate-normal": "multivariate-normal-distribution",
    "one-factor-analysis-of-variance": "one-way-analysis-of-variance",
    "nonparametric-bootstrap": "bootstrap",
    "invariance-of-the-maximum-likelihood-estimator": "invariance-of-maximum-likelihood",
    "expectation-vector-and-covariance-matrix": "mean-vector-and-covariance-matrix",
    "neural-unit": "artificial-neuron",
    "nonconjugate-priors": "conjugacy-is-optional",
}

# Headings that keep a page although nothing links to them by name. A heading
# that a link phrase, topic, alias or See also group names keeps its page
# without being listed here. Giving one of these a link phrase is better still.
PAGES = {
    "05-comparisons-and-deviance.qmd#s-residuals-are-not",  # Residuals in a GLM
    "da-02-descriptive-statistics.qmd#s-summary-statistics",
    "da-04-estimation-examples.qmd#s-large-samples",  # Large-sample intervals
    "inf-02-estimation.qmd#s-binomial",  # Maximum likelihood for a binomial proportion
    "inf-02-estimation.qmd#s-loss-and-risk",
    "inf-02-estimation.qmd#s-normal",  # Maximum likelihood for a normal sample
    "inf-02-estimation.qmd#s-nuisance-parameters",
    "inf-03-confidence-intervals.qmd#s-a-difference-of-means",
    "inf-03-confidence-intervals.qmd#s-a-proportion",
    "inf-03-confidence-intervals.qmd#s-a-ratio-of-variances",
    "inf-03-confidence-intervals.qmd#s-a-variance",
    "inf-03-confidence-intervals.qmd#s-coverage",
    "inf-03-confidence-intervals.qmd#s-how-large-a-sample",
    "inf-04-hypothesis-tests.qmd#s-one-proportion",
    "inf-04-hypothesis-tests.qmd#s-tests-and-intervals",
    "inf-04-hypothesis-tests.qmd#s-the-chi-squared-test-for-a-variance",
    "inf-04-hypothesis-tests.qmd#s-the-ingredients",
    "inf-05-chi-square.qmd#s-contingency-tables",
    "inf-05-chi-square.qmd#s-estimated-parameters",
    "inf-05-chi-square.qmd#s-known-cell-probabilities",
    "inf-10-large-sample-estimation.qmd#s-asymptotic-normality-of-maximum-likelihood",
    "inf-10-large-sample-estimation.qmd#s-maximum-likelihood-under-the-wrong-model",
    "inf-15-two-factor-anova.qmd#s-sum-to-zero-and-contrast-constraints",
    "prob-01-experiments.qmd#s-probability",  # Axioms of probability
    "sl-02-normal-inference.qmd#s-confidence-statements",
    "sl-02-normal-inference.qmd#s-the-covariance-and-the-invariance-lemma",
    "sl-02-normal-inference.qmd#s-the-mean",  # Maximum likelihood for a normal mean vector
    "sl-03-principal-components.qmd#s-choosing-components",
    "sl-04-kmeans.qmd#s-the-criterion",
    "sl-08-discriminant-analysis.qmd#s-unequal-costs",
    "sl-14-neural-units.qmd#s-what-one-threshold-unit-can-separate",  # Linear separability
    "sl-16-networks-in-practice.qmd#s-batch-and-online-learning",
    "sl-17-support-vectors.qmd#s-the-nonlinear-programme",  # Kernel support vector machine
    "sl-19-graphical-models.qmd#s-markov-graphs",
    "sp-06-poisson-processes.qmd#s-forward-equations-and-a-rare-event-limit",
    "sp-07-continuous-markov.qmd#s-the-two-state-chain",
    "sp-08-queues.qmd#s-a-repair-model",
    "sp-09-probability-spaces.qmd#s-countable-operations-on-a-sequence-of-events",
    "ur-02-probability-and-simulation.qmd#s-a-permutation-test",
    "ur-02-probability-and-simulation.qmd#s-the-d-p-q-and-r-functions",
}
TOPICS: list[dict] = []
ALIASES: dict[str, str] = {}
RELATED: list[tuple[str, ...]] = []
LINKS: list[tuple] = []
LINKS_LAST: list[tuple] = []


# ---------------------------------------------------------------------------
# Named topics: Probability and Stochastic processes
# ---------------------------------------------------------------------------

TOPICS += [
    topic("Markov's inequality", "sp-01-stochastic-processes.qmd: Markov's inequality is the comparison",
          r"For a non-negative random variable $X$ and $a>0$, $\mathbb{P}(X\ge a)\le\mathbb{E}X/a$. It needs nothing but the mean, and applied to $(X-\mathbb{E}X)^2$ it gives Chebyshev's inequality.",
          also=["prob-05-transforms-and-limits.qmd: Markov's inequality is"],
          links=["Markov's inequality", "Markov inequality"]),
    topic("Chebyshev's inequality", "sp-01-stochastic-processes.qmd: That is Chebyshev's inequality",
          r"For a random variable with finite variance and $\varepsilon>0$, $\mathbb{P}(|X-\mathbb{E}X|\ge\varepsilon)\le\operatorname{Var}(X)/\varepsilon^2$. It is Markov's inequality applied to $(X-\mathbb{E}X)^2$, and it proves the weak law of large numbers and the consistency of an estimator whose mean squared error tends to zero.",
          also=["prob-05-transforms-and-limits.qmd: follows from Chebyshev's inequality", "inf-02-estimation.qmd: Chebyshev"],
          links=["Chebyshev's inequality", "Chebyshev inequality"]),
    topic("Jensen's inequality", "sp-11-convergence.qmd: Jensen's inequality says",
          r"If $\varphi$ is convex and $X$ and $\varphi(X)$ are integrable, then $\varphi(\mathbb{E}X)\le\mathbb{E}\varphi(X)$; for concave $\varphi$ the inequality reverses. With $\varphi(x)=x^2$ it says $\operatorname{Var}(X)\ge0$.",
          also=["sl-11-nearest-neighbours.qmd: Jensen's inequality", "sl-12-classification-trees.qmd: Jensen", "12-time-series.qmd: Jensen"],
          links=["Jensen's inequality"]),
    topic("Cauchy–Schwarz inequality", "prob-04-joint-distributions.qmd: Cauchy–Schwarz inequality applied",
          r"For random variables with finite second moments, $(\mathbb{E}XY)^2\le\mathbb{E}X^2\,\mathbb{E}Y^2$, with equality only when one is a constant multiple of the other. Applied to centred variables it gives $|\rho(X,Y)|\le1$.",
          also=["inf-02-estimation.qmd: Cauchy", "sl-08-discriminant-analysis.qmd: Cauchy"],
          links=["Cauchy–Schwarz inequality", "Cauchy–Schwarz"]),
    topic("Chapman–Kolmogorov equations", "prob-06-markov-chains.qmd: The Chapman–Kolmogorov equations are",
          r"For a time-homogeneous Markov chain the transition probabilities compose: $P^{m+n}=P^mP^n$ in discrete time, and $P(s+t)=P(s)P(t)$ in continuous time. To be at $j$ after the longer interval, the chain must be somewhere at the intermediate time.",
          also=["sp-07-continuous-markov.qmd: The Chapman–Kolmogorov identity"],
          links=["Chapman–Kolmogorov equations", "Chapman–Kolmogorov identity", "Chapman–Kolmogorov product", "Chapman–Kolmogorov"]),
    topic("First-passage time", "sp-03-random-walks.qmd: A first-passage event",
          r"The first time $T_A=\inf\{n\ge0:X_n\in A\}$ that a process enters a set $A$, with $T_A=\infty$ if it never does. Its law depends on the whole path, not on the state at one fixed time. Gambler's ruin and hitting probabilities are questions about it.",
          also=["sp-04-discrete-markov.qmd#s-hitting-questions-use-the-same-principle"],
          links=["first[- ]passage times?", "re:hitting times?", "first passage"]),
    topic("Irreducible Markov chain", "sp-05-classes-and-reversibility.qmd: States $i$ and $j$ communicate",
          r"A chain is irreducible when every state can be reached from every other, so that all states form one communicating class. A finite irreducible chain has a unique stationary distribution; with aperiodicity added, $P^n$ converges to it from any start.",
          also=["prob-06-markov-chains.qmd#s-the-limiting-distribution"],
          links=["irreducible", "irreducibility"]),
    topic("Aperiodic Markov chain", "sp-05-classes-and-reversibility.qmd: Period $1$ means aperiodic",
          r"The period of a state $i$ is $d(i)=\gcd\{n\ge1:p_{ii}^{(n)}>0\}$, and the state is aperiodic when $d(i)=1$. States in one communicating class share a period. A periodic chain can have a stationary law and still never converge to it, as the two-state alternation shows.{{cite:durrett2019}} (§5.6, pp. 312–313)",
          links=["aperiodic", "aperiodicity", "periodic chains?", "re:period of (?:a|the) (?:state|chain)"]),
    topic("Transient and recurrent states", "sp-05-classes-and-reversibility.qmd: State $i$ is recurrent when",
          r"State $i$ is recurrent when a chain started there returns with probability one, and transient otherwise. A recurrent state is positive recurrent when the expected return time is finite and null recurrent when it is infinite. In a finite chain every state of a closed class is positive recurrent.",
          links=["transient states?", "recurrent states?", "positive recurrent", "null recurrent", "recurrence", "transience"], scope=[SP]),
    topic("Doubly stochastic matrix", "sp-04-discrete-markov.qmd: If $P$ is doubly stochastic",
          r"A transition matrix whose columns, as well as its rows, sum to $1$. On $m$ states the uniform distribution $(1/m,\ldots,1/m)$ is then stationary. The condition is sufficient for a uniform stationary law, not necessary for a stationary law to exist.",
          links=["doubly stochastic"]),
    topic("Intensity function", "sp-06-poisson-processes.qmd: The cumulative intensity is",
          r"The rate $\lambda(t)\ge0$ of a non-homogeneous Poisson process, and its integral $\Lambda(t)=\int_0^t\lambda(u)\,du$, the cumulative intensity. The count in $(s,t]$ is Poisson with mean $\Lambda(t)-\Lambda(s)$. A constant intensity gives the homogeneous process.",
          links=["intensity functions?", "cumulative intensity", "rate functions?"], scope=[SP]),
    topic("Interarrival time", "sp-06-poisson-processes.qmd: Independent increments make the later interarrival times",
          r"The wait $W_n=T_n-T_{n-1}$ between successive events of a counting process. For a homogeneous Poisson process of rate $\lambda$ the interarrival times are independent exponentials with mean $1/\lambda$, and the arrival times $T_n$ are their partial sums; the converse construction gives a Poisson process too.",
          links=["interarrival times?", "inter-arrival times?"]),
    topic("Jump chain", "sp-07-continuous-markov.qmd#s-holding-times-the-jump-chain-and-the-generator",
          r"The discrete-time chain of states that a continuous-time Markov chain visits, ignoring how long it stays in each. From state $i$ it moves to $j\ne i$ with probability $q_{ij}/q_i$, where $q_i=-q_{ii}$ is the total rate of leaving $i$.",
          links=["jump chains?", "embedded chains?"]),
    topic("Holding time", "sp-07-continuous-markov.qmd#s-holding-times-the-jump-chain-and-the-generator",
          r"The time a continuous-time Markov chain stays in a state before it jumps. From state $i$ it is exponential with rate $q_i=-q_{ii}$ and independent of the past, which is what the memoryless property requires of a Markov process in continuous time.",
          links=["holding times?", "sojourn times?"]),
    topic("Local balance", "sp-08-queues.qmd: Local balance equates the flow",
          r"For a birth–death chain the stationary flow across each cut between neighbouring states balances: $\pi_n\lambda_n=\pi_{n+1}\mu_{n+1}$. It is detailed balance for a chain that moves one step at a time, and it gives the stationary law as a product of birth rates over death rates.",
          links=["local balance"]),
    topic("Blocking probability", r"sp-08-queues.qmd: Blocking probability $\pi_K$",
          r"In a queue with room for at most $K$ customers, the long-run fraction of arrivals turned away, which under Poisson arrivals is the stationary probability $\pi_K$ that the system is full. It rises with the load $\rho$, and it is the price a finite queue pays for having a stationary law at every load.",
          links=["blocking probabilit(?:y|ies)", "re:blocked arrivals?"]),
    topic("Throughput", "sp-08-queues.qmd: Throughput, the long-run rate of accepted arrivals",
          r"The long-run rate at which customers are accepted, and in equilibrium also served. For a queue that refuses arrivals when full it is $\lambda(1-\pi_K)$, below the offered rate $\lambda$. Little's law must use this rate, not the offered one.",
          links=["throughput"], scope=[SP]),
    topic("Sigma-algebra", r"sp-09-probability-spaces.qmd: A sigma-algebra $\mathcal{F}$ on",
          r"A collection $\mathcal{F}$ of subsets of $\Omega$ that contains $\Omega$ and is closed under complements and countable unions, and hence under countable intersections. The events of a probability space are the members of a sigma-algebra, so that the countable operations used for limits of events stay inside the collection.",
          also=["sp-09-probability-spaces.qmd: a sigma-algebra is a collection large enough"],
          links=["sigma-algebras?", "σ-algebras?", "sigma-fields?", "σ-fields?"]),
    topic("Countable additivity", "sp-09-probability-spaces.qmd: is countably additive",
          r"The axiom that probability adds over countably many disjoint events: $\mathrm{P}(\bigcup_n A_n)=\sum_n\mathrm{P}(A_n)$. Finite additivity is not enough for limits of events; countable additivity gives continuity along monotone sequences and the Borel–Cantelli lemmas.",
          links=["countable additivity", "countably additive"]),
    topic("Lebesgue decomposition", "sp-10-random-variables.qmd: The Lebesgue decomposition splits",
          r"Every distribution on the real line is uniquely a mixture of a discrete part (atoms), an absolutely continuous part (with a density) and a singular continuous part. The distribution function correspondingly has jumps, a differentiable part, and a part that increases on a set of length zero.",
          links=["Lebesgue decomposition"]),
    topic("Kolmogorov extension theorem", "sp-10-random-variables.qmd: Kolmogorov extension theorem",
          r"A consistent family of finite-dimensional distributions determines a stochastic process on the product space. It is an existence result: it does not give continuous sample paths or any other regularity a model may need.",
          links=["Kolmogorov extension theorem", "Kolmogorov('s)? extension"]),
    topic("Atom of a distribution", "sp-10-random-variables.qmd: The jump at $x$ equals that atom",
          r"A point $x$ with $\mathrm{P}(X=x)>0$. The distribution function jumps there by exactly that probability, $F_X(x)-F_X(x-)$, and right-continuity puts the atom in $F_X(x)=\mathrm{P}(X\le x)$.",
          links=["re:atoms?(?= (?:at|of) )"], scope=[SP, P]),
    topic("Lévy's continuity theorem", "sp-11-convergence.qmd: Lévy's continuity theorem says",
          r"If the characteristic functions $\varphi_{X_n}(t)$ converge for every $t$ to a function $\varphi$ that is continuous at $0$, then $X_n$ converges in distribution to the law with characteristic function $\varphi$. It is one route to the central limit theorem.",
          links=["Lévy's continuity theorem", "continuity theorem"]),
    topic("Pareto distribution", "sp-12-extremes.qmd: a Pareto tail",
          r"A law with power-law tail $\mathrm{P}(X>x)=x^{-\alpha}$ for $x\ge1$, with $\alpha>0$. Its mean is finite only when $\alpha>1$ and its variance only when $\alpha>2$. The maximum of $n$ draws, divided by $n^{1/\alpha}$, converges to the Fréchet law.",
          links=["Pareto distributions?", "Pareto tails?", "Pareto laws?", "Pareto"]),
    topic("State space", "sp-01-stochastic-processes.qmd: with state space $S$ and index set $T$",
          r"The set $S$ of values a stochastic process can take, such as $\{0,1,2,\ldots\}$ for a count or a finite set of weather types. Together with the index set $T$ (discrete or continuous time) it fixes what kind of process a model is, and a Markov model is only as good as the choice of state.",
          also=["sp-04-discrete-markov.qmd#s-the-markov-assumption-as-a-chosen-state"],
          links=["state spaces?"]),
    topic("Fubini's theorem", "prob-07-reliability.qmd: Fubini's theorem applied",
          r"For a non-negative function, or one whose absolute value is integrable, a double integral or a double sum may be computed in either order. Applied to $\mathbb{E}T=\mathbb{E}\int_0^T1\,dt$ it gives $\mathbb{E}T=\int_0^\infty\mathbb{P}(T>t)\,dt$ for a non-negative $T$.",
          links=["Fubini's theorem", "Fubini"]),
    topic("Birthday problem", "prob-01-experiments.qmd#exm-the-birthday-problem",
          r"With $n$ people and $365$ equally likely, independent birthdays, the probability that at least two share a birthday is $1-\prod_{k=0}^{n-1}(365-k)/365$. It first exceeds $1/2$ at $n=23$: there are $\binom{23}{2}=253$ pairs, each a chance of a match.",
          links=["birthday problem", "birthday paradox"]),
    topic("Monty Hall problem", "prob-01-experiments.qmd#exm-the-monty-hall-problem",
          r"A prize is behind one of three doors. You pick a door; the host, who knows where the prize is, opens one of the other doors to show no prize and offers a switch. Switching wins with probability $2/3$, because it wins exactly when the first pick was wrong.",
          links=["Monty Hall"]),
    topic("Box–Muller method", "prob-03-simulation.qmd: by the Box–Muller map",
          r"Two independent uniforms $U,V$ on $(0,1)$ give two independent standard normals, $Z_1=\sqrt{-2\log U}\cos(2\pi V)$ and $Z_2=\sqrt{-2\log U}\sin(2\pi V)$. The polar coordinates of a standard bivariate normal are an exponential squared radius and a uniform angle, which is why it works.",
          links=["Box–Muller method", "Box–Muller transform", "Box–Muller map", "Box–Muller"]),
    topic("Cauchy distribution", "prob-03-simulation.qmd: Cauchy distribution functions invert",
          r"The law with density $1/\{\pi(1+x^2)\}$ on the real line. It has no mean, so averages of Cauchy draws never settle down, and the law of large numbers does not apply. Its distribution function $\tfrac12+\arctan(x)/\pi$ inverts in closed form, so it is easy to simulate.",
          links=["Cauchy distributions?", "Cauchy laws?"]),
    topic("Random seed", "prob-03-simulation.qmd: starting from a seed",
          r"The starting value $X_0$ of a pseudorandom number generator. The same seed reproduces the same sequence of draws, which is why a simulation records it, with `set.seed` in R.",
          links=["random seeds?", "re:set\\.seed"]),
    topic("Conditional expectation", "prob-04-joint-distributions.qmd: The conditional expectation",
          r"$\mathbb{E}(Y\mid X=x)$ is the mean of $Y$ under its conditional distribution given $X=x$. As a function of $X$ it is the random variable $\mathbb{E}(Y\mid X)$, whose average is $\mathbb{E}Y$ by the tower property. Among functions of $X$ it is the best predictor of $Y$ in mean squared error, and for a jointly normal pair it is linear in $x$.",
          also=["sl-01-multivariate-normal.qmd#s-the-conditional-mean-line-and-least-squares"],
          links=["conditional expectations?", "conditional means?"]),
    topic("Convolution", "prob-05-transforms-and-limits.qmd: the convolution",
          r"The distribution of a sum of independent random variables. For densities, $f_{X+Y}(z)=\int f_X(x)f_Y(z-x)\,dx$; for mass functions the integral is a sum. Generating functions turn a convolution into a product.",
          links=["convolutions?"]),
    topic("Jacobian", "prob-05-transforms-and-limits.qmd#s-the-transformation-rule",
          r"The determinant of the matrix of partial derivatives of a change of variables. In the transformation rule it rescales a density: if $\mathbf{Y}=g(\mathbf{X})$ with $g$ one-to-one and differentiable, $f_{\mathbf{Y}}(\mathbf{y})=f_{\mathbf{X}}(g^{-1}(\mathbf{y}))\,|\det J_{g^{-1}}(\mathbf{y})|$.{{cite:dodge2008}} (p. 540, “Transformation”)",
          links=["Jacobians?", "Jacobian determinants?"]),
    topic("Random walk with drift", "12-time-series.qmd: A random walk is the case",
          r"A random walk whose increments have non-zero mean $\mu$: $S_n=S_0+\sum_{i\le n}Y_i$ with $\mathbb{E}Y_i=\mu$. Its mean moves like $n\mu$ while its spread grows like $\sqrt n$, so in the long run the drift dominates.",
          also=["sp-03-random-walks.qmd: Drift accumulates like $n$"],
          links=["random walks? with drift"], scope=[T, SP]),
]

ALIASES.update({
    "Monotone convergence theorem": "monotone-convergence-fatou-and-dominated-convergence",
    "Fatou's lemma": "monotone-convergence-fatou-and-dominated-convergence",
    "Dominated convergence theorem": "monotone-convergence-fatou-and-dominated-convergence",
    "Convergence in probability": "modes-of-convergence",
    "Convergence in distribution": "modes-of-convergence",
    "Almost sure convergence": "modes-of-convergence",
    "Convergence in mean": "modes-of-convergence",
    "Weak law of large numbers": "law-of-large-numbers",
    "Strong law of large numbers": "strong-law",
    "Recurrence (Markov chain)": "recurrence-and-period",
    "Period of a state": "recurrence-and-period",
    "Gumbel distribution": "exponential-tails-and-the-gumbel-law",
    "Fréchet distribution": "power-law-tails-and-the-frechet-law",
    "Borel sigma-algebra": "generated-and-borel-sigma-algebras",
    "Simple random variable": "simple-variables-and-expectation",
    "Reversible Markov chain": "detailed-balance",
    "Q-matrix": "generator",
    "Birth–death process": "birth-death-balance",
    "Superposition of Poisson processes": "superposition-and-thinning",
    "Thinning of a Poisson process": "superposition-and-thinning",
    "Galton–Watson branching process": "galton-watson-process",
    "Inverse-transform sampling": "inverse-transform-method",
    "Probability mass function": "discrete-distribution",
    "Probability density function": "continuous-distribution",
    "Cook distance": "cook-s-distance",
    "Cook's D": "cook-s-distance",
    "Cook’s D": "cook-s-distance",
    "Cook's D statistic": "cook-s-distance",
    "Phi coefficient": "phi-coefficient-and-cramer-s-v",
    "Cramér's V": "phi-coefficient-and-cramer-s-v",
    "Cramer's V": "phi-coefficient-and-cramer-s-v",
    "Tschuprow's T": "phi-coefficient-and-cramer-s-v",
    "Cohen's kappa statistic": "cohen-s-kappa",
    "Weighted kappa": "cohen-s-kappa",
    "weighted kappa": "cohen-s-kappa",
    "Fisher's z transformation": "fisher-z-transformation",
    "Fisher's z-transformation": "fisher-z-transformation",
    "Fisher r-to-z transformation": "fisher-z-transformation",
    "Hosmer-Lemeshow goodness-of-fit test": "hosmer-lemeshow-test",
    "Hosmer–Lemeshow goodness-of-fit test": "hosmer-lemeshow-test",
    "Dunnett test": "dunnett-s-test",
    "Dunnett's multiple comparison test": "dunnett-s-test",
    "Dunnett's procedure": "dunnett-s-test",
    "Box–Cox power transformation": "box-cox-transformation",
    "Box-Cox power transformation": "box-cox-transformation",
    "Box–Cox family": "box-cox-transformation",
    "Point-biserial correlation coefficient": "point-biserial-correlation",
    "Point-biserial r": "point-biserial-correlation",
    "Coefficient alpha": "cronbach-s-alpha",
    "Cronbach alpha": "cronbach-s-alpha",
    "Kuder–Richardson Formula 20": "cronbach-s-alpha",
    "Durbin–Watson statistic": "durbin-watson-test",
    "Durbin–Watson bounds test": "durbin-watson-test",
    "Durbin's h-test": "durbin-watson-test",
    "Wald–Wolfowitz runs test": "runs-test",
    "Wald-Wolfowitz runs test": "runs-test",
    "Runs up and down test": "runs-test",
    "Maximum normed residual test": "grubbs-test",
    "Extreme studentized deviate test": "grubbs-test",
    "Grubbs outlier test": "grubbs-test",
    "Median test": "mood-s-median-test",
    "Westenberg–Mood median test": "mood-s-median-test",
    "Brown–Mood median test": "mood-s-median-test",
    "Bland–Altman plot": "bland-altman-analysis",
    "Limits of agreement": "bland-altman-analysis",
    "Tukey mean-difference plot": "bland-altman-analysis",
    "Mann–Kendall test": "mann-kendall-test-and-theil-sen-estimator",
    "Theil–Sen estimator": "mann-kendall-test-and-theil-sen-estimator",
    "Sen's slope": "mann-kendall-test-and-theil-sen-estimator",
    "Seasonal Mann–Kendall test": "mann-kendall-test-and-theil-sen-estimator",
    "Mauchly's test of sphericity": "mauchly-s-sphericity-test",
    "Sphericity": "mauchly-s-sphericity-test",
    "Greenhouse–Geisser correction": "mauchly-s-sphericity-test",
    "Huynh–Feldt correction": "mauchly-s-sphericity-test",
    "Holm–Bonferroni method": "holm-s-step-down-procedure",
    "Holm's method": "holm-s-step-down-procedure",
    "step-down multiple testing": "holm-s-step-down-procedure",
    "sequentially rejective Bonferroni procedure": "holm-s-step-down-procedure",
    "standardized mean difference": "cohen-s-d",
    "Hedges' g": "cohen-s-d",
    "Glass's delta": "cohen-s-d",
    "Cohen's d_s": "cohen-s-d",
    "relative risk": "relative-risk-and-risk-difference",
    "risk ratio": "relative-risk-and-risk-difference",
    "risk difference": "relative-risk-and-risk-difference",
    "absolute risk reduction": "relative-risk-and-risk-difference",
})


# ---------------------------------------------------------------------------
# Named topics: Statistical inference, Data analysis, Bayesian statistics
# ---------------------------------------------------------------------------

TOPICS += [
    topic("Standard error", "inf-03-confidence-intervals.qmd#s-from-a-standard-error-to-an-interval",
          r"The standard deviation of an estimator's sampling distribution, or an estimate of it. For an independent sample mean it is $\sigma/\sqrt n$, estimated by $s/\sqrt n$. When a suitable normal approximation holds, an approximate 95% interval is the estimate plus or minus about two standard errors. A $z$ or $t$ statistic measures a difference from a hypothesised value in standard-error units.{{cite:nist_glossary2002}} (Glossary, “standard error”) {{cite:nist_mean_limits2002}} (§1.3.5.2)",
          also=["02-inference-and-counts.qmd#s-standard-errors-in-a-glm"],
          links=["standard errors?", "standard error of the mean"]),
    topic("Bias of an estimator", "inf-02-estimation.qmd: The split is the variance–bias tradeoff",
          r"$\operatorname{bias}(\hat\theta)=\mathbb{E}\hat\theta-\theta$, the average amount by which an estimator misses its target. An estimator with zero bias is unbiased. The mean squared error is the variance plus the squared bias, so a small bias can be worth accepting for a larger drop in variance.",
          links=["bias–variance trade-?off", "variance–bias trade-?off", "biased estimators?"]),
    topic("Sampling bias", "da-01-studies-and-data.qmd: Many data are collected in ways far from random",
          r"A systematic difference between a sample and the population it is meant to represent, caused by the way units were chosen. Convenience and self-selected samples are the usual sources. A larger biased sample is not a better one: the bias does not shrink with $n$.",
          links=["sampling bias", "selection bias", "convenience samples?", "self-selected samples?"]),
    topic("Measurement error", "da-01-studies-and-data.qmd: Measurements vary for more than one reason",
          r"Variation in recorded values that comes from the measuring process rather than from the units measured. Independent mean-zero error in a response adds residual variability; classical independent error in a single explanatory variable attenuates its population linear-regression slope. Differential errors, nonlinear models, and multiple error-prone predictors can have different consequences.",
          also=["01-introduction-to-glms.qmd: measurement error"],
          links=["measurement errors?"]),
    topic("Treatment", "da-01-studies-and-data.qmd: In a designed experiment some columns are controlled",
          r"The condition an experimenter assigns to a unit: a drug, a dose, a fertiliser, a teaching method. Comparing responses across treatments, with the assignment randomised, is what lets a designed experiment support a causal conclusion from the assignment; observational studies need additional assumptions to interpret a treatment contrast causally.",
          links=["treatment groups?", "treatments?"], scope=[D, I], late=True),
    topic("Significance level", "inf-04-hypothesis-tests.qmd: The size, or significance level",
          r"The probability $\alpha$ of a type I error that a test allows: the null hypothesis is rejected when the test statistic falls in a critical region of probability at most $\alpha$ under every null distribution. It is chosen before the data are seen, conventionally $\alpha=0.05$.",
          links=["significance levels?", "levels? of significance", "size of (?:a|the) test"]),
    topic("Degrees of freedom", "inf-01-statistical-inference.qmd: has the chi-squared distribution with $m$ degrees of freedom",
          r"The parameter of the chi-squared, $t$ and $F$ families, and the number of independent pieces of information behind a variance estimate: $n-1$ for a sample variance, $n-p$ for a regression with $p$ coefficients, $(r-1)(c-1)$ for a test of independence in an $r\times c$ table.",
          links=["degrees? of freedom"], late=True),
    topic("Observed and expected counts", "inf-05-chi-square.qmd: is the observed count and",
          r"In a chi-squared test the count $O_i$ observed in each category is set against the count $E_i=n\pi_i$ expected under the null hypothesis. Pearson's statistic is $\sum_i(O_i-E_i)^2/E_i$; the chi-squared approximation is trusted when the expected counts are not too small, a usual rule being all $E_i\ge5$.",
          also=["da-09-chi-square-examples.qmd#s-seeing-the-approximation"],
          links=["expected counts?", "observed counts?", "expected frequenc(?:y|ies)", "expected cell counts?"]),
    topic("Explanatory variable", "inf-06-regression.qmd: Regression analysis explains a response variable",
          r"A variable $x$ used to explain or predict a response $y$; also called a covariate or predictor. In a designed experiment it is set by the experimenter, in an observational study it is recorded. The distinction between an assigned input and an observed one matters when interpreting causal effects.{{cite:nist_process_model2002}} (§4.1.2) {{cite:dicker2025_cdc}} (“Analyzing and Interpreting Data”)",
          also=["da-07-regression-examples.qmd#s-one-explanatory-variable"],
          links=["explanatory variables?", "covariates?"], late=True),
    topic("Response variable", "inf-06-regression.qmd: Regression analysis explains a response variable",
          r"The variable $y$ a model describes or predicts from explanatory variables; also called the dependent variable or outcome. A regression models its conditional distribution, or at least its conditional mean, given the explanatory variables.",
          links=["response variables?", "dependent variables?"]),
    topic("Regression slope", "inf-06-regression.qmd#s-least-squares",
          r"In the regression line $y=\beta_0+\beta_1x$, the slope $\beta_1$ is the change in mean response per unit increase in $x$. Its least-squares estimate is $\widehat\beta_1=S_{xY}/S_{xx}$, and under the normal linear model the slope $t$ pivot gives tests and intervals for it.",
          links=["regression slopes?", "fitted slopes?"]),
    topic("Wald test", "sl-10-logistic-regression.qmd: The Wald statistic divides",
          r"A test built from an estimate and its standard error: $z=(\hat\theta-\theta_0)/\widehat{\operatorname{se}}(\hat\theta)$, referred to $\mathrm{N}(0,1)$. Inverting it gives the Wald interval $\hat\theta\pm z_{\alpha/2}\,\widehat{\operatorname{se}}(\hat\theta)$. It is the $z$ value that R prints beside each GLM coefficient.",
          also=["inf-03-confidence-intervals.qmd#s-a-proportion"],
          links=["Wald tests?", "Wald statistics?", "Wald z"]),
    topic("Likelihood-ratio test", "sl-02-normal-inference.qmd#s-hypotheses-and-the-likelihood-ratio",
          r"A test of a model against a nested submodel that compares their maximised likelihoods. Under regularity conditions $2\{\ell(\hat\theta)-\ell(\hat\theta_0)\}$ is approximately chi-squared, with degrees of freedom equal to the number of restrictions. A difference in deviances is this statistic.",
          also=["05-comparisons-and-deviance.qmd: The deviance is twice the drop in log-likelihood", "inf-12-generalised-likelihood-ratio.qmd#s-generalised-likelihood-ratio-test"],
          links=["likelihood[- ]ratio tests?", "likelihood[- ]ratio statistics?"]),
    topic("Multiple testing", "sl-18-high-dimensional.qmd#s-why-a-fixed-threshold-fails",
          r"Running many tests at level $\alpha$ makes false rejections likely: with $m$ independent true null hypotheses, the chance of at least one is $1-(1-\alpha)^m$. Corrections control either the family-wise error rate, as Bonferroni's and Tukey's methods do, or the false discovery rate, as Benjamini–Hochberg does.",
          also=["inf-07-anova.qmd#s-multiple-comparisons", "da-06-anova-examples.qmd#s-which-groups-differ"],
          links=["multiple testing", "multiple tests", "multiplicity"]),
    topic("Family-wise error rate", "sl-18-high-dimensional.qmd: The family-wise error rate is controlled",
          r"The probability of at least one false rejection among a family of tests. Bonferroni's correction and Tukey's intervals control it. It controls the chance of any false rejection, whereas the false discovery rate controls the expected proportion of false rejections among discoveries. Bonferroni's correction can lose power for large families, depending on effect sizes, dependence and design.{{cite:benjamini_hochberg1995}} (§2, p. 290)",
          also=["inf-07-anova.qmd: at familywise level"],
          links=["family-wise error rates?", "family-wise level", "family-wise", "FWER"]),
    topic("Wilcoxon rank-sum test", "da-04-estimation-examples.qmd: such as the Wilcoxon rank-sum test",
          r"A rank-based comparison of two independent samples. The usual exact permutation test assumes identical group distributions under the null. A location-shift interpretation requires a shift model; equality of means alone does not supply that null. Under this null, the group labels are exchangeable after conditioning on the pooled observations. The exact calculation uses their permutation distribution, including ties in the observed values.{{cite:fay_proschan2010}} (§§5.1.1–5.1.2, pp. 10–13)",
          links=["Wilcoxon rank-sum tests?", "Wilcoxon tests?", "rank-sum tests?", "Mann–Whitney"]),
    topic("Histogram", "da-02-descriptive-statistics.qmd: A histogram counts the data",
          r"A plot that counts the observations in adjacent bins and draws a bar for each. Its look depends on the bin width and starting point, which is why a kernel density estimate is often drawn alongside it.",
          links=["histograms?"]),
    topic("Outlier", "da-02-descriptive-statistics.qmd: Points beyond the whiskers",
          r"An observation far from the bulk of the data. A boxplot flags points more than $1.5$ interquartile ranges beyond the quartiles. An outlier may be an error, or the most informative point in the sample; it is checked, not deleted by rule.",
          links=["outliers?", "outlying"]),
    topic("Skewness", "da-02-descriptive-statistics.qmd: the skewness, a measure of asymmetry",
          r"Moment skewness measures asymmetry through the third central moment when that moment and a positive variance exist. Positive values generally indicate a longer right tail; a symmetric law with a finite third moment has zero skewness.",
          links=["skewness", "skewed", "right-skewed", "left-skewed"]),
    topic("Median", "da-02-descriptive-statistics.qmd: the sample median is the middle value",
          r"For a random variable $X$, a population median is any point $m$ with $\mathbb{P}(X\le m)\ge\tfrac12$ and $\mathbb{P}(X\ge m)\ge\tfrac12$.{{cite:siegrist2022_quantiles}} (§3.6, ‘Quantile Functions’ and ‘Special Quantiles’)",
          links=["medians?", "sample medians?"], late=True),
    topic("Range", "da-02-descriptive-statistics.qmd: The five-number summary of a sample is its minimum",
          r"The largest observation minus the smallest. It uses only the two extremes, so one outlier changes it completely; the interquartile range is the robust measure of spread.",
          links=["sample range"]),
    topic("Scatterplot", "da-02-descriptive-statistics.qmd: Two quantitative variables are plotted against each other",
          r"A plot of one quantitative variable against another, one point per unit. It shows the form, direction and strength of a relationship, and outliers, before any correlation or regression line summarises it.",
          also=["da-02-descriptive-statistics.qmd#s-two-quantitative-variables"],
          links=["scatterplots?", "scatter plots?", "scatter ?diagrams?"]),
    topic("Main effect", "da-06-anova-examples.qmd: are the main effects of the two factors",
          r"In a factorial design, the effect of one factor averaged over the levels of the others. When the factors interact, a main effect alone can mislead, because the effect of one factor then depends on the level of the other.",
          links=["main effects?"]),
    topic("Improper prior", "bayes-01-foundations.qmd: An improper prior may sometimes produce a proper posterior",
          r"A prior density whose integral is infinite, such as a flat density on the whole real line. It is not a probability distribution, and it is usable only when the posterior it produces is proper, which has to be checked rather than assumed.",
          links=["improper priors?"]),
    topic("Flat prior", "bayes-03-normal-models.qmd: flat prior",
          r"A prior density that is constant in the parameter. On an unbounded parameter it is improper. The posterior is then proportional to the likelihood, so its mode is the maximum likelihood estimate; a flat prior is flat only on the scale chosen, not on transformations of it.",
          links=["flat priors?", "uniform priors?"]),
    topic("Precision", "bayes-03-normal-models.qmd: It is often convenient to work in precisions",
          r"The reciprocal of a variance, $\tau=1/\sigma^2$. In normal models precisions add: the posterior precision of a normal mean is the prior precision plus $n/\sigma^2$, and the posterior mean is the precision-weighted average of the prior mean and the sample mean.",
          links=["precisions?"], scope=[B], late=True),
    topic("Maximum a posteriori estimate", "bayes-09-linear-regression.qmd: For an observed response vector",
          r"The posterior mode, $\arg\max_\theta p(\theta\mid y)$. With a flat prior it is the maximum likelihood estimate. In regression a normal prior on the coefficients makes it ridge regression and a Laplace prior makes it the lasso; it keeps none of the posterior's uncertainty.",
          also=["bayes-01-foundations.qmd#s-posterior-summaries"],
          links=["MAP estimat(?:e|es|ion|or)", "maximum a posteriori", "MAP"]),
    topic("Monte Carlo method", "bayes-04-mcmc.qmd: MCMC is not intrinsically Bayesian",
          r"Approximating an expectation by an average over simulated draws, $\mathbb{E}g(\theta)\approx\frac1M\sum_{m=1}^Mg(\theta^{(m)})$. For independent draws the Monte Carlo error shrinks like $1/\sqrt M$; correlated MCMC draws carry less information per draw.",
          also=["bayes-08-hierarchy.qmd#s-grid-approximation-and-posterior-simulation"],
          links=["Monte Carlo methods?", "Monte Carlo simulation", "Monte Carlo"], late=True),
    topic("Metropolis algorithm", "bayes-04-mcmc.qmd: The Metropolis algorithm used symmetric proposals",
          r"The Metropolis–Hastings sampler with a symmetric proposal, $q(\theta'\mid\theta)=q(\theta\mid\theta')$, for which the acceptance probability reduces to $\min\{1,\pi(\theta')/\pi(\theta)\}$. A random-walk proposal is the usual example.",
          links=["Metropolis algorithms?", "Metropolis sampler"]),
    topic("Ising model", "bayes-04-mcmc.qmd: An Ising model on $m$ binary sites",
          r"A model for binary spins on a lattice, $x_i\in\{-1,+1\}$, whose joint law favours neighbouring sites that agree, $p(\mathbf{x})\propto\exp(\beta\sum_{i\sim j}x_ix_j)$. Its normalising constant sums over $2^m$ configurations, but ratios of unnormalised weights are easy, which is why Metropolis methods came from statistical physics.",
          links=["Ising models?"]),
    topic("Hastings correction", "bayes-04-mcmc.qmd: The Hastings correction guarantees the right equilibrium",
          r"The factor $q(\theta\mid\theta')/q(\theta'\mid\theta)$ in the Metropolis–Hastings acceptance probability. It corrects for a proposal that is more likely in one direction than the other, and equals $1$ for a symmetric proposal.",
          links=["Hastings corrections?", "Hastings ratio"]),
    topic("Burn-in", "bayes-04-mcmc.qmd: Discarding early draws is called warm-up or burn-in",
          r"The initial stretch of a Markov chain Monte Carlo run that is discarded because the chain may not yet have forgotten its starting value; the course also calls it warm-up. Discarding it limits dependence on the start. It does not prove that the rest of the run has converged.",
          links=["burn-in", "warm-up"]),
    topic("Thinning a Markov chain", "bayes-04-mcmc.qmd: Thinning by retaining every",
          r"Keeping only every $k$th draw of an MCMC run. It reduces storage and visible autocorrelation, but it throws information away: the full chain gives a Monte Carlo average at least as precise, so thinning is justified only by storage or by an expensive later calculation.",
          links=["thinning", "thinned chains?"], scope=[B]),
    topic("Effective sample size", "bayes-04-mcmc.qmd: effective sample size are therefore part of a serious analysis",
          r"The number of independent draws that would give the same Monte Carlo precision as $M$ correlated MCMC draws, roughly $M/(1+2\sum_{k\ge1}\rho_k)$ for lag-$k$ autocorrelations $\rho_k$. Strong autocorrelation makes it much smaller than $M$.",
          links=["effective sample sizes?"], scope=[B]),
    topic("Trace plot", "bayes-04-mcmc.qmd: The trace plot and autocorrelation function are not substitutes",
          r"A plot of the sampled values of a parameter against iteration number. A chain that drifts, sticks, or disagrees with other chains shows a problem; a tidy plot is evidence of mixing, not a proof of convergence.",
          links=["trace plots?"]),
    topic("Full conditional distribution", "bayes-04-mcmc.qmd: while every full conditional is available",
          r"For a posterior distribution of parameters $X=(X_1,\ldots,X_p)$ given observed data $y$, the full conditional of $X_j$ is its distribution given $y$ and the realised values $x_{-j}$ of every other parameter. Its density is proportional to the joint posterior density as a function of $x_j$ with $x_{-j}$ fixed; normalising in $x_j$ gives $\pi(x_j\mid x_{-j},y)$. This is the update law for coordinate $j$ in a Gibbs sampler.{{cite:gelfand_smith1990}} (§§1, 2.3, pp. 398–401){{cite:geyer2005_markov_chain}} (§§10.1, 10.6, pp. 27–29)",
          also=["bayes-03-normal-models.qmd#s-both-normal-parameters-unknown"],
          links=["full conditionals?(?: distributions?)?", "full conditional densit(?:y|ies)"]),
    topic("Lehmann–Scheffé theorem", "bayes-07-exponential-families.qmd: The Lehmann--Scheffé theorem further says",
          r"An unbiased estimator that is a function of a complete sufficient statistic is the unique uniformly minimum-variance unbiased estimator of its expectation.",
          links=["Lehmann–Scheffé theorem", "Lehmann–Scheffé", "UMVUE", "minimum-variance unbiased"]),
    topic("Natural parameter", "01-introduction-to-glms.qmd: Two reductions have names",
          r"The parameter that multiplies the data, or the sufficient statistic, in the exponent of an exponential-family density. For the Poisson it is $\log\lambda$, for the Bernoulli the log-odds $\log\{p/(1-p)\}$. A canonical link sets it equal to the linear predictor.",
          also=["bayes-07-exponential-families.qmd: whose natural parameter space contains"],
          links=["natural parameters?", "canonical parameters?"]),
    topic("Prior odds", "bayes-06-testing.qmd#s-posterior-odds-and-bayes-factors",
          r"The ratio $\mathbb{P}(H_1)/\mathbb{P}(H_2)$ of prior probabilities of two hypotheses or models. Bayes' rule turns it into the posterior odds by multiplying by the Bayes factor.",
          links=["prior odds"]),
    topic("Posterior mean", "bayes-01-foundations.qmd#s-posterior-summaries",
          r"The mean $\mathbb{E}(\Theta\mid Y=y)$ of the posterior distribution, where $\Theta$ is a random parameter and $y$ is the observed data. With a finite posterior second moment, it minimizes posterior expected squared-error loss.{{cite:hoff2013_bayes_estimators}} (p. 9)",
          links=["posterior means?", "posterior expectations?"]),
    topic("Posterior median", "bayes-01-foundations.qmd#s-posterior-summaries",
          r"The median of the posterior distribution, the Bayes estimate under absolute-error loss. Unlike the mode and the mean it is unchanged by monotone reparameterisation.",
          links=["posterior medians?"]),
]

ALIASES.update({
    "Credible interval": "bayesian-credible-interval",
    "Posterior mode": "posterior-point-summaries",
    "Marginal likelihood": "marginal-likelihood-and-bayes-factor",
    "Null hypothesis": "null-and-alternative-hypotheses",
    "Alternative hypothesis": "null-and-alternative-hypotheses",
    "t distribution": "student-t-distribution",
    "Pitman–Koopman–Darmois theorem": "pitman-koopman-darmois-informal-form",
    "Confounding": "confounding-variable",
    "Stratified sampling": "stratified-and-cluster-sampling",
    "Cluster sampling": "stratified-and-cluster-sampling",
    "Boxplot": "five-number-summary-and-boxplot",
    "Quartile": "sample-quantile",
    "Percentile": "sample-quantile",
    "Quantile": "sample-quantile",
    "Standard deviation": "sample-variance-and-standard-deviation",
    "R-squared": "coefficient-of-determination",
    "Dummy variable": "dummy-variable-coding",
    "Power of a test": "power-function",
    "Paired t test": "paired-samples",
    "Covariate": "explanatory-variable",
    "Predictor variable": "explanatory-variable",
    "Warm-up": "burn-in",
    "MCMC thinning": "thinning-a-markov-chain",
    "Partial pooling": "complete-pooling-no-pooling-and-partial-pooling",
    "Gibbs sampler": "gibbs-sampling",
    "Mean": "expectation",
    "Expected value": "expectation",
    "Sample mean": "summary-statistics",
    "Average": "summary-statistics",
    "ANOVA": "one-way-analysis-of-variance",
    "Analysis of variance": "one-way-analysis-of-variance",
    "Normal": "normal-distribution",
    "Gaussian distribution": "normal-distribution",
    "Gaussian": "normal-distribution",
    "MLE": "maximum-likelihood",
    "Maximum likelihood estimator": "maximum-likelihood",
    "Maximum likelihood estimate": "maximum-likelihood",
    "CLT": "central-limit-theorem",
    "LLN": "law-of-large-numbers",
    "CDF": "cumulative-distribution-function",
    "PDF": "continuous-distribution",
    "PMF": "discrete-distribution",
    "MGF": "moment-generating-function",
    "PGF": "probability-generating-function",
    "MSE": "mean-squared-error",
    "IQR": "interquartile-range",
    "RCT": "randomised-controlled-trial",
    "Q–Q plot": "normal-quantile-plot",
    "HPD": "credible-region-constructions",
    "UMP test": "uniformly-most-powerful-test",
    "UMVU": "uniformly-minimum-variance-unbiased-estimator",
    "UMVUE": "uniformly-minimum-variance-unbiased-estimator",
    "GLRT": "generalised-likelihood-ratio-test",
    "LRT": "likelihood-ratio-test",
    "KL divergence": "kullback-leibler-divergence",
    "LOOCV": "leave-one-out-cross-validation",
    "IRLS": "fisher-scoring",
    "REML": "restricted-maximum-likelihood",
    "MAP": "maximum-a-posteriori-estimate",
    "EM": "em-algorithm",
    "LDA": "linear-discriminant-analysis",
    "QDA": "quadratic-discriminant-analysis",
    "SVD": "singular-value-decomposition",
    "CART": "decision-tree",
    "k-NN": "nearest-neighbours",
    "SGD": "stochastic-gradient-descent",
    "FDR": "false-discovery-rate",
    "FWER": "family-wise-error-rate",
    "PACF": "partial-autocorrelation",
    "ARIMA": "arima-model",
})


# ---------------------------------------------------------------------------
# Named topics: GLMs, smoothing, correlated data, time series
# ---------------------------------------------------------------------------

TOPICS += [
    topic("Link function", "01-introduction-to-glms.qmd#s-the-three-components-of-a-glm",
          r"The function $g$ that ties the mean of a GLM to its linear predictor, $g(\mu_i)=\mathbf{x}_i^\top\boldsymbol{\beta}$. It is chosen so that every value of the linear predictor gives a legal mean: the logit keeps a probability in $(0,1)$, the log keeps a count's mean positive.",
          also=["01-introduction-to-glms.qmd#s-three-links", "03-gamma-and-quasi.qmd: Three links are in ordinary use"],
          links=["link functions?"]),
    topic("Linear predictor", "01-introduction-to-glms.qmd#s-the-three-components-of-a-glm",
          r"The linear part of a generalised linear model, $\eta_i=\mathbf{x}_i^\top\boldsymbol{\beta}$, which the link function connects to the mean. It is where covariates, factors and interactions enter, exactly as in a linear model.{{cite:nelder_wedderburn1972}} (§§1.2–1.3, pp. 372–373)",
          links=["linear predictors?"]),
    topic("Random component", "01-introduction-to-glms.qmd#s-the-three-components-of-a-glm",
          r"The distribution assumed for the response given the covariates in a GLM, a member of an exponential family such as the normal, Poisson, binomial or gamma. It fixes the mean–variance relationship, $\operatorname{Var}(Y)=\phi V(\mu)$.",
          links=["random components?", "response distributions?"]),
    topic("Logit link", "01-introduction-to-glms.qmd: Dividing by one plus itself fixes that",
          r"$g(p)=\log\{p/(1-p)\}$, the log-odds. It maps $(0,1)$ onto the whole real line, it is the canonical link for binomial responses, and it makes each coefficient a log odds ratio.{{cite:nelder_wedderburn1972}} (§3.3, p. 379)",
          links=["logit links?", "logits?", "log[- ]odds"]),
    topic("Probit link", "01-introduction-to-glms.qmd: The probit link replaces the logistic curve",
          r"$g(p)=\Phi^{-1}(p)$, the standard normal quantile function. Probit and logit curves often look similar near probability $1/2$; matching their central slopes makes a logit coefficient about $1.6$ times a probit coefficient. Fitted coefficient ratios depend on the data and model, and a probit coefficient has no odds-ratio reading.",
          also=["sl-10-logistic-regression.qmd#s-logistic-and-probit"],
          links=["probit links?", "probit models?", "probit regressions?", "probit"]),
    topic("Complementary log-log link", "01-introduction-to-glms.qmd: The complementary log-log link is",
          r"$g(p)=\log\{-\log(1-p)\}$. Unlike the logit and probit it is not symmetric about $p=1/2$. It arises when a binary response records whether a Poisson count is positive, since then $\log\{-\log(1-p)\}=\log\lambda$, and in ordinal regression it gives a proportional-hazards model.",
          links=["complementary log-log(?: links?)?", "cloglog"]),
    topic("Identity link", "01-introduction-to-glms.qmd: The normal linear model is the GLM with identity link",
          r"$g(\mu)=\mu$, the canonical link for normal responses: the mean is the linear predictor itself. With a normal random component the GLM is the normal linear model.",
          links=["identity links?"]),
    topic("Log link", "03-gamma-and-quasi.qmd: Three links are in ordinary use",
          r"$g(\mu)=\log\mu$. It keeps the mean positive for any linear predictor and makes coefficients multiplicative: $e^{\beta_j}$ is the factor by which the mean changes per unit of $x_j$. It is the canonical link for Poisson counts and the usual choice for gamma responses.",
          also=["02-inference-and-counts.qmd#s-reading-a-log-linear-coefficient"],
          links=["log links?"]),
    topic("Inverse link", "03-gamma-and-quasi.qmd: Three links are in ordinary use",
          r"$g(\mu)=1/\mu$, the canonical link for gamma responses, up to sign. It needs the linear predictor to stay positive, which the data do not guarantee, so it can fail where the log link does not.",
          links=["inverse links?", "reciprocal links?"]),
    topic("Odds", "01-introduction-to-glms.qmd#s-interpreting-a-logistic-regression",
          r"The ratio $p/(1-p)$ of the probability of an event to the probability that it does not happen. Probability $0.8$ is odds $4$. Logistic regression models the log-odds as a linear function of the covariates.{{cite:kass_raftery1995}} (§3.1, p. 777){{cite:nelder_wedderburn1972}} (§3.3, p. 379)",
          links=["odds"], late=True),
    topic("Odds ratio", "01-introduction-to-glms.qmd#s-interpreting-a-logistic-regression",
          r"The ratio of the odds of an event in two groups. In a logistic regression $e^{\beta_j}$ is the odds ratio for a one-unit increase in $x_j$, the same at every value of the other covariates when $x_j$ has no interaction terms. An odds ratio of $1$ means no association.",
          also=["10-plants-and-series.qmd: The working association between each pair is a log odds ratio", "04-categorical-responses.qmd: Reading those coefficients as odds ratios"],
          links=["odds ratios?", "log odds ratios?"]),
    topic("Fisher information", "01-introduction-to-glms.qmd: which is the Fisher information",
          r"The expected curvature of the log-likelihood, $\mathcal{I}(\theta)=-\mathbb{E}\,\partial^2\ell/\partial\theta\,\partial\theta^\top$, which is also the variance of the score. Its inverse approximates the variance of the maximum likelihood estimator, and that is where the standard errors of a GLM come from.",
          also=["02-inference-and-counts.qmd#s-standard-errors-in-a-glm", "inf-08-information-and-bounds.qmd#s-expected-and-observed-information"],
          links=["Fisher information", "information matri(?:x|ces)", "expected information"]),
    topic("Score function", "01-introduction-to-glms.qmd: Differentiate with respect to",
          r"The gradient of the log-likelihood, $U(\theta)=\partial\ell/\partial\theta$. A finite interior maximum of a differentiable log-likelihood has $U(\hat\theta)=0$; boundary or nonattained maxima need not. At the true parameter, fixed-support differentiation and integrability conditions give a mean-zero score and variance equal to Fisher information.{{cite:nelder_wedderburn1972}} (§1.1, p. 371, information identities)",
          also=["sl-10-logistic-regression.qmd#s-score-and-hessian", "inf-08-information-and-bounds.qmd#s-mean-of-the-score"],
          links=["score functions?", "score vectors?", "score equations?"]),
    topic("Newton–Raphson method", "sl-10-logistic-regression.qmd: Newton–Raphson updates",
          r"An iteration for solving $U(\theta)=0$: $\theta^{(k+1)}=\theta^{(k)}-H(\theta^{(k)})^{-1}U(\theta^{(k)})$, with $H$ the Hessian of the log-likelihood. Fisher scoring replaces $H$ by minus the expected information. For a canonical link the two coincide, and either one is iteratively reweighted least squares.",
          also=["01-introduction-to-glms.qmd: which is the Fisher information", "inf-10-large-sample-estimation.qmd: one Newton step from a current value"],
          links=["Newton–Raphson", "Newton's method"]),
    topic("Overdispersion", "02-inference-and-counts.qmd: Here $\\phi>1$ is overdispersion",
          r"Count data are overdispersed when their variance exceeds what the model allows, usually a Poisson variance equal to the mean. Ignoring it makes standard errors too small. A quasi-Poisson dispersion or a negative binomial model allows for it.",
          also=["prob-02-random-variables.qmd: overdispersed"],
          links=["over-?dispersion", "over-?dispersed"]),
    topic("Underdispersion", "02-inference-and-counts.qmd: Here $\\phi>1$ is overdispersion",
          r"Conditional variance smaller than the reference model predicts; for a Poisson reference this is variance below the conditional mean. A quasi-Poisson model with $\phi<1$ or a Conway–Maxwell–Poisson model can describe it; a negative binomial cannot.",
          also=["03-gamma-and-quasi.qmd#s-bids-for-a-bankrupt-firm"],
          links=["under-?dispersion", "under-?dispersed"]),
    topic("Dispersion parameter", "01-introduction-to-glms.qmd: a dispersion, which plays the role",
          r"The parameter $\phi$ that scales the conditional variance of a GLM, $\operatorname{Var}(Y\mid\mathbf x)=\phi V(\mu)$. It is $\sigma^2$ for the normal and $1/\alpha$ for a gamma with shape $\alpha$; it is fixed at $1$ for the Poisson and binomial unless a quasi-likelihood frees it.{{cite:mccullagh1992_glm_intro}} (p. 544){{cite:rstats_family2026}} (Sec. Details)",
          links=["dispersion parameters?", "dispersions?"], scope=[G, S, C]),
    topic("Variance function", "03-gamma-and-quasi.qmd#s-quasi-likelihood",
          r"The function $V(\mu)$ in $\operatorname{Var}(Y)=\phi V(\mu)$: $1$ for the normal, $\mu$ for the Poisson, $\mu(1-\mu)$ for the Bernoulli, $\mu^2$ for the gamma, $\mu^3$ for the inverse Gaussian. Quasi-likelihood needs only a mean and a variance function, not a full distribution.",
          links=["variance functions?"]),
    topic("Negative binomial distribution", "02-inference-and-counts.qmd: the usual next model is the negative binomial",
          r"A count distribution with mean $\mu$ and variance $\mu+\mu^2/\nu$, built as a gamma mixture of Poisson counts: draw a rate from a gamma law, then a Poisson count at that rate. It allows overdispersion, never underdispersion, and approaches the Poisson as $\nu\to\infty$.",
          links=["negative binomial(?: distributions?| models?| regressions?)?", "gamma mixtures? of Poissons?"]),
    topic("Conway–Maxwell–Poisson distribution", "02-inference-and-counts.qmd: The Conway–Maxwell–Poisson distribution has been available",
          r"A count distribution with probability function proportional to $\lambda^y/(y!)^\nu$. The extra parameter allows overdispersion ($\nu<1$), the Poisson ($\nu=1$) and underdispersion ($\nu>1$); reparameterised by its mean it can be fitted as a GLM-like model.",
          also=["03-gamma-and-quasi.qmd#s-bids-for-a-bankrupt-firm"],
          links=["Conway–Maxwell–Poisson(?: distributions?| models?)?", "COM-Poisson"]),
    topic("Poisson regression", "02-inference-and-counts.qmd#s-counts",
          r"A generalised linear model for counts with a Poisson random component and, usually, the log link: $\log\mu_i=\mathbf{X}_i^\top\boldsymbol{\beta}$, so $e^{\beta_j}$ multiplies the expected count per unit of $x_j$. It assumes the variance equals the mean, which overdispersion breaks.",
          also=["02-inference-and-counts.qmd#s-reading-a-log-linear-coefficient"],
          links=["Poisson regressions?", "Poisson GLMs?", "log-linear models?"]),
    topic("Gamma regression", "03-gamma-and-quasi.qmd#s-positive-continuous-responses",
          r"A GLM for positive continuous responses with a gamma random component, so that the standard deviation is proportional to the mean. The log link is the usual choice; the canonical inverse link can fail when the linear predictor goes negative.",
          also=["01-introduction-to-glms.qmd#s-clotting-times"],
          links=["gamma regressions?", "gamma GLMs?"]),
    topic("Inverse Gaussian distribution", "03-gamma-and-quasi.qmd: Distinguishing the mean specification from the response distribution",
          r"A distribution on $(0,\infty)$ whose variance is proportional to the cube of its mean. In a GLM its canonical link is $\mu^{-2}$, the inverse quadratic, which needs the linear predictor to stay positive.",
          links=["inverse Gaussian(?: distributions?| models?)?"]),
    topic("Lognormal distribution", "03-gamma-and-quasi.qmd: inverse gamma, lognormal",
          r"The law of $e^Z$ when $Z$ is normal. Its variance is $(e^{\sigma^2}-1)\mu^2$, proportional to the square of its mean as for the gamma, but their likelihoods and tail behaviour differ. Both can model positive responses, and their fitted predictions should be checked against the data.",
          links=["log-?normal(?: distributions?| priors?)?"]),
    topic("Saturated model", "05-comparisons-and-deviance.qmd: The saturated fit is the baseline",
          r"A model with one parameter per observation, so that its fitted means equal the data. It fits perfectly and predicts nothing; the deviance of any other model is measured from it.",
          links=["saturated models?", "saturated fits?"]),
    topic("Residual deviance", "05-comparisons-and-deviance.qmd: The deviance is twice the drop in log-likelihood",
          r"The deviance of a fitted model, $D=2\{\ell(\mathbf{y};\mathbf{y})-\ell(\hat{\boldsymbol\mu};\mathbf{y})\}$, printed by R with its residual degrees of freedom. The difference in residual deviance between nested models is a likelihood-ratio statistic.",
          also=["05-comparisons-and-deviance.qmd: The three-factor model has residual deviance"],
          links=["residual deviances?"]),
    topic("Null deviance", "05-comparisons-and-deviance.qmd#s-three-links-one-cholesterol-slope",
          r"The deviance of the intercept-only model. The drop from the null deviance to the residual deviance measures how much the covariates explain, and is tested on the difference in degrees of freedom.",
          links=["null deviances?"]),
    topic("Scaled deviance", "05-comparisons-and-deviance.qmd: For nested mean models fitted at a common known dispersion",
          r"The deviance divided by the dispersion $\phi$. Nested likelihood differences have chi-squared references under regular asymptotic conditions. An F comparison additionally normalises by added rank and estimated dispersion; it is exact for nested Gaussian linear models under their assumptions.",
          links=["scaled deviances?"]),
    topic("Deviance residual", "05-comparisons-and-deviance.qmd: The deviance residual takes",
          r"$r_D=\operatorname{sign}(y_i-\hat\mu_i)\sqrt{d_i}$, where $d_i$ is observation $i$'s contribution to the deviance, so the squared deviance residuals add up to the deviance. It measures misfit on the likelihood's own scale.",
          links=["deviance residuals?"]),
    topic("Pearson residual", "05-comparisons-and-deviance.qmd: The Pearson residual divides",
          r"$r_P=(y-\hat\mu)/\sqrt{\hat\phi V(\hat\mu)}$, the raw residual divided by its estimated standard deviation under the model. For binary or count data a plot of Pearson residuals is striped, because the response takes only a few values at each fitted mean; probability-integral residuals remove the stripes.",
          also=["06-pit-residuals.qmd: A Pearson plot of a binary or a count fit is striped"],
          links=["Pearson residuals?", "Pearson plots?"]),
    topic("Paired comparison", "05-comparisons-and-deviance.qmd#s-bradley-terry",
          r"Data in which items are compared two at a time, each comparison recording which one is preferred or wins. The Bradley–Terry model gives each item a strength and makes the log odds that $i$ beats $j$ the difference of their strengths.",
          links=["paired comparisons?"]),
    topic("Proportional-hazards model", "04-categorical-responses.qmd: gives a proportional cumulative-hazards model",
          r"A model in which covariates multiply the hazard by a constant factor at every time. In ordinal regression, replacing the logit by the complementary log-log in the cumulative model gives this form, and the coefficients are log hazard ratios, not log odds ratios.",
          links=["proportional[- ]hazards?(?: models?)?"]),
    topic("Vector-response regression", "10-plants-and-series.qmd: This chapter stays with a vector response",
          r"A regression in which each unit contributes a vector of responses, such as several species recorded at one site or two measurements on one patient. It needs a mean model for each component and a description of how the components are associated.",
          also=["09-marginal-models.qmd#s-two-responses-one-person"],
          links=["vector responses?", "multivariate responses?"]),
    topic("Cubic smoothing spline", "06-smooth-means.qmd: is a cubic spline with a knot at each distinct",
          r"A piecewise cubic fit with a knot at each distinct observed $x_i$, obtained by penalising squared curvature. The function and its first two derivatives join continuously. For Gaussian squared-error fitting with distinct $x_i$, vanishing penalty approaches interpolation; a very large curvature penalty leaves the straight-line fit. Other likelihoods need not interpolate as the penalty vanishes.",
          links=["cubic smoothing splines?", "smoothing splines?", "cubic splines?"]),
    topic("Spline", "06-smooth-means.qmd: is a cubic spline with a knot at each distinct",
          r"A piecewise polynomial whose pieces join smoothly at points called knots. A cubic spline has continuous first and second derivatives at each knot. Regression splines use a fixed, smaller set of knots and estimate their coefficients like any linear model.",
          also=["06-smooth-means.qmd: A full cubic smoothing spline has a knot"],
          links=["splines?", "regression splines?", "penali[sz]ed splines?"], late=True),
    topic("Knot", "06-smooth-means.qmd: A full cubic smoothing spline has a knot",
          r"A point where the pieces of a spline join. A full cubic smoothing spline has a knot at every distinct observed $x$; a reduced-basis regression or penalised spline uses selected knots, whose number and placement depend on the basis and data.",
          links=["knots?"], scope=[S, G]),
    topic("Partially linear model", "07-additive-and-mixed.qmd: The compromise is a partially linear model",
          r"A regression with ordinary coefficients for the terms you want to interpret and smooth functions for the terms you only adjust for: $g(\mu)=\mathbf{x}^\top\boldsymbol\beta+f(z)$.",
          links=["partially linear models?", "semiparametric models?"]),
    topic("Effective degrees of freedom", "07-additive-and-mixed.qmd#s-sums-of-smooth-functions",
          r"For a Gaussian linear smoother, the trace of the matrix mapping responses to fitted values: a measure of fitted flexibility rather than the degree of a polynomial. It generally falls as the curvature penalty grows, approaching the dimension of the unpenalised part. [GAMs and effective degrees of freedom](../questions/c-33.qmd) asks about it.",
          also=["06-smooth-means.qmd: effective degrees of freedom is the trace"],
          links=["effective degrees? of freedom", "effective number of parameters"]),
    topic("Restricted maximum likelihood", "08-random-intercepts.qmd: Restricted maximum likelihood, which removes the fixed mean",
          r"REML estimates variance components from the likelihood of contrasts that do not involve the fixed effects. It corrects the downward bias of maximum likelihood for variances, as the divisor $n-1$ does for a sample variance, and it is the default for linear mixed models.",
          links=["restricted maximum likelihood", "REML"]),
    topic("Intraclass correlation", "08-random-intercepts.qmd: Two people in the same block share",
          r"In a random-intercept model, the correlation between two responses in the same block, $\sigma_A^2/(\sigma_A^2+\sigma^2)$: the share of the total variance that lies between blocks. It is $0$ when blocks do not differ and near $1$ when the block effect swamps the rest.",
          links=["intra-?class correlations?", "within-block correlations?"]),
    topic("Linear mixed model", "08-random-intercepts.qmd: We generate the dependence with a mixed model",
          r"A linear model with fixed effects, shared across all the data, and random effects drawn afresh for each block, so that observations in one block are correlated: $\mathbf{y}=\mathbf{X}\boldsymbol\beta+\mathbf{Z}\mathbf{b}+\boldsymbol\varepsilon$. The random intercept is the simplest case.",
          also=["08-random-intercepts.qmd#s-a-random-intercept"],
          links=["linear mixed models?", "mixed models?", "mixed-effects models?"]),
    topic("Repeated measures", "08-random-intercepts.qmd: repeated measures on the same person",
          r"Several measurements on the same unit, over time or under different conditions. They are correlated within the unit, so they are not an independent sample; mixed models and marginal models describe that dependence.",
          links=["repeated measures", "repeated measurements", "longitudinal data"]),
    topic("Sandwich estimator", "09-marginal-models.qmd: a sandwich estimator replaces the model-based variance",
          r"A variance estimate for $\hat{\boldsymbol\beta}$ of the form $A^{-1}BA^{-1}$: model-based bread $A$ around an empirical meat $B$ built from the residuals. It stays consistent when the working variance is wrong, provided the mean model is right.",
          also=["09-marginal-models.qmd: The estimator solves the generalised estimating equations"],
          links=["sandwich (?:estimators?|variances?|standard errors?)", "robust standard errors?", "sandwich"]),
    topic("Generalised estimating equations", "09-marginal-models.qmd: The estimator solves the generalised estimating equations",
          r"Estimating equations $\sum_iD_i^\top V_i^{-1}(\mathbf{y}_i-\boldsymbol\mu_i)=\mathbf{0}$ for a marginal mean model, with a working covariance $V_i$ within each cluster. They are the quasi-score for dependent data; inference uses the sandwich variance, so the working correlation need not be right.",
          links=["generali[sz]ed estimating equations?", "GEEs?", "marginal estimating equations?"]),
    topic("Working correlation", "09-marginal-models.qmd: The working association does not have to be right",
          r"The correlation structure assumed within a cluster when fitting generalised estimating equations, such as independence or exchangeable. It need not be correct: the sandwich variance protects the standard errors, though a closer working correlation gives more efficient estimates.",
          links=["working correlations?", "working association", "working covariances?"]),
    topic("White noise", "12-time-series.qmd: White noise is the building block",
          r"A sequence of uncorrelated innovations with mean zero and constant variance. It is the building block of autoregressive and moving-average models, and a series that is white noise has no autocorrelation to exploit for forecasting.",
          links=["white noise"]),
    topic("Variogram", "12-time-series.qmd: The variogram looks at the change",
          r"$\operatorname{Var}(X_s-X_t)$ as a function of the times, equal to $2(\gamma_0-\gamma_{t-s})$ for a weakly stationary process. It can exist when the covariance function does not, because a difference can be well behaved when the level is not.",
          links=["variograms?"]),
    topic("Gaussian process", "12-time-series.qmd: If every finite subcollection is multivariate normal",
          r"A process whose every finite collection of values is multivariate normal, so that it is fixed by a mean function and a covariance function. A covariance that favours smooth paths acts like the roughness penalty of a smoothing spline.",
          links=["Gaussian process(?:es)?"]),
    topic("Autocorrelation function", "12-time-series.qmd: Weak stationarity asks only for two moments",
          r"For a weakly stationary series, $\rho_k=\gamma_k/\gamma_0$, the correlation between observations $k$ steps apart, plotted against $k$ as the ACF. A moving average of order $q$ has $\rho_k=0$ beyond lag $q$; an autoregression's autocorrelation decays instead.",
          also=["11-forecasting.qmd: The autocorrelation and the partial autocorrelation"],
          links=["autocorrelation functions?", "autocorrelations?", "ACF"]),
    topic("Partial autocorrelation", "11-forecasting.qmd: The autocorrelation and the partial autocorrelation",
          r"The correlation between $X_t$ and $X_{t-k}$ after removing the linear effect of the observations in between. An autoregression of order $p$ has partial autocorrelation zero beyond lag $p$, which is how the PACF suggests an order.",
          links=["partial autocorrelations?(?: functions?)?", "PACF"]),
    topic("Strict stationarity", "12-time-series.qmd: Strict stationarity says",
          r"A series is strictly stationary when every block of observations has the same joint distribution as the same block shifted in time. The path changes; the distribution does not.",
          links=["strict(?:ly)? stationar(?:y|ity)"]),
    topic("Weak stationarity", "12-time-series.qmd: Weak stationarity asks only for two moments",
          r"A series is weakly, or second-order, stationary when its mean is constant and $\operatorname{Cov}(X_s,X_t)$ depends only on $t-s$. A Gaussian series that is weakly stationary is strictly stationary.",
          links=["weak(?:ly)? stationar(?:y|ity)", "second-order stationar(?:y|ity)", "covariance stationar(?:y|ity)"]),
    topic("Time series", "12-time-series.qmd: A time series is dependent because",
          r"Observations of one quantity in time order, $X_1,X_2,\ldots,X_T$. Neighbouring values are dependent, so a series is one realisation of a process, not an independent sample, and stationarity is what makes the dependence estimable.",
          links=["time series"], late=True),
    topic("ARIMA model", "11-forecasting.qmd: auto.arima",
          r"An autoregressive integrated moving-average model: an ARMA model fitted to a series after differencing it $d$ times. A seasonal ARIMA also differences, and models, at a seasonal lag such as $12$ for monthly data. [Unit roots and ARIMA](../questions/c-47.qmd) asks about unit roots and ARIMA.",
          links=["ARIMA(?: models?)?", "auto\\.arima", "seasonal ARIMA"]),
    topic("Unit root", "11-forecasting.qmd:",
          r"An autoregression has a unit root when its characteristic polynomial has a root at $1$, as the random walk $X_t=X_{t-1}+\varepsilon_t$ does. The series is then not stationary, its variance grows with time, and differencing it once removes the root. [Unit roots and ARIMA](../questions/c-47.qmd) asks about it.",
          links=["unit roots?"]),
    topic("Seasonality", "11-forecasting.qmd: That is the seasonality",
          r"A pattern that repeats with a fixed period, such as twelve months. It shows as oscillation of the autocorrelation at multiples of the period, and it is removed by seasonal differencing or modelled at the seasonal lag.",
          links=["seasonality", "seasonal effects?", "seasonal patterns?"]),
    topic("Trend", "11-forecasting.qmd: The overall level is not a straight trend",
          r"Slow change in the level of a series. A deterministic trend is a fixed function of time; a stochastic trend, as in a random walk, wanders and is removed by differencing rather than by subtracting a line.",
          links=["trends?"], scope=[T], late=True),
    topic("Cycle", "11-forecasting.qmd: A twelve-month cycle is the obvious feature",
          r"A repeating rise and fall in a series. A cycle of fixed period, such as twelve months, is seasonality; cycles of varying length, such as business cycles, are not, and a seasonal model does not capture them.",
          links=["cycles?"], scope=[T], late=True),
    topic("Point forecast", "11-forecasting.qmd: returns a point forecast and a prediction interval",
          r"A single predicted value of a future observation, usually the conditional mean given the series so far. It should be reported with a prediction interval, which widens with the forecast horizon.",
          links=["point forecasts?", "forecasts?", "forecast horizons?"], scope=[T, B]),
    topic("ARCH and GARCH models", "11-forecasting.qmd: Autoregressive conditional heteroscedasticity",
          r"Autoregressive conditional heteroscedasticity: models in which the variance of today's innovation depends on yesterday's squared innovations (ARCH) and, in GARCH, also on yesterday's conditional variance. They describe volatility clustering in financial returns. These pages name them and do not develop them. [ARCH and GARCH](../questions/c-50.qmd) asks about them.",
          links=["ARCH", "GARCH", "autoregressive conditional heterosc[a-z]+"]),
]

ALIASES.update({
    "AIC": "akaike-information-criterion",
    "BIC": "bayesian-information-criterion",
    "Quasi-score": "quasi-score-and-quasi-likelihood",
    "Generalised additive model": "sums-of-smooth-functions",
    "Additive model": "sums-of-smooth-functions",
    "Random effect": "fixed-and-random-effects",
    "Fixed effect": "fixed-and-random-effects",
    "Random slope": "random-slopes",
    "Robust standard error": "sandwich-estimator",
    "Autocorrelation": "autocorrelation-function",
    "Log-odds": "logit-link",
    "Probit regression": "probit-link",
    "Mixed model": "linear-mixed-model",
    "Burn data": "two-responses-one-person",
    "Unit roots": "unit-root",
})


# ---------------------------------------------------------------------------
# Named topics: Statistical learning
# ---------------------------------------------------------------------------

TOPICS += [
    topic("Dendrogram", "sl-07-linkage-and-density.qmd: A height in a dendrogram is the linkage dissimilarity",
          r"The tree diagram of a hierarchical clustering: leaves are observations, and each join is drawn at the dissimilarity at which two clusters merged. Cutting it at one height gives a partition. The heights belong to the linkage rule and the sample, not to any probability model.",
          also=["sl-07-linkage-and-density.qmd#s-agglomerative-and-divisive-clustering"],
          links=["dendrograms?"]),
    topic("Single linkage", "sl-07-linkage-and-density.qmd#s-properties-of-the-linkages",
          r"In hierarchical clustering, the dissimilarity between two clusters is the smallest dissimilarity between a member of one and a member of the other. It follows long, thin clusters and is prone to chaining, where a string of close points joins two distant groups.",
          also=["sl-07-linkage-and-density.qmd: Single linkage and complete linkage, defined below"],
          links=["single[- ]linkage", "nearest-neighbour linkage", "chaining"]),
    topic("Complete linkage", "sl-07-linkage-and-density.qmd#s-properties-of-the-linkages",
          r"In hierarchical clustering, the dissimilarity between two clusters is the largest dissimilarity between a member of one and a member of the other. It favours compact clusters of similar diameter and resists chaining.",
          links=["complete[- ]linkage", "furthest-neighbour linkage"]),
    topic("Average linkage", "sl-07-linkage-and-density.qmd: Average linkage, in the group-average sense",
          r"In hierarchical clustering, the dissimilarity between two clusters is the average of all dissimilarities between a member of one and a member of the other, $d_A(D_1,D_2)=\frac{1}{|D_1||D_2|}\sum_{x\in D_1}\sum_{y\in D_2}d(x,y)$. It is a compromise between single and complete linkage.",
          links=["average[- ]linkage", "group[- ]average linkage"]),
    topic("Ward's method", "sl-07-linkage-and-density.qmd#s-linkage-and-bandwidth-are-part-of-the-analysis",
          r"Agglomerative clustering that at each step merges the two clusters whose union least increases the total within-cluster sum of squares, the criterion k-means minimises. In R it is `hclust(..., method = \"ward.D2\")`.",
          links=["Ward's method", "Ward's linkage", "ward\\.D2"]),
    topic("Epanechnikov kernel", "sl-07-linkage-and-density.qmd: The Epanechnikov kernel has bounded support",
          r"The kernel $K(u)=\tfrac34(1-u^2)\mathbf1_{\{|u|\le1\}}$, with finite support and second moment $1/5$. Its parabolic shape minimises integrated squared kernel value among nonnegative unit-integral kernels with that second moment; its asymptotic density-estimation comparison also requires bandwidth and smoothness conditions.{{cite:epanechnikov1969}} (§§1–2, pp.154–156)",
          links=["Epanechnikov(?: kernels?)?"]),
    topic("Gaussian kernel", "sl-07-linkage-and-density.qmd: The normal kernel is the usual multivariate default",
          r"In density estimation, the standard normal density used as the kernel, with support the whole space. In a support vector machine, the radial basis kernel $k(\mathbf{x},\mathbf{x}')=\exp\{-\|\mathbf{x}-\mathbf{x}'\|^2/(2\sigma^2)\}$.",
          also=["sl-17-support-vectors.qmd#s-common-kernels"],
          links=["Gaussian kernels?", "normal kernels?"]),
    topic("Radial basis function kernel", "sl-17-support-vectors.qmd#s-common-kernels",
          r"$k(\mathbf{x},\mathbf{x}')=\exp\{-\|\mathbf{x}-\mathbf{x}'\|^2/(2\sigma^2)\}$, the default kernel of a support vector machine. Its feature space is infinite-dimensional. The width $\sigma$ (or $\gamma=1/(2\sigma^2)$) sets how local the boundary is and is tuned inside the training data.",
          also=["sl-17-support-vectors.qmd#s-tune-a-radial-kernel-inside-the-training-data"],
          links=["radial basis (?:function )?kernels?", "radial kernels?", "RBF kernels?"]),
    topic("Polynomial kernel", "sl-17-support-vectors.qmd#s-common-kernels",
          r"$K(\mathbf{x}_i,\mathbf{x}_j)=(1+\mathbf{x}_i^\top\mathbf{x}_j)^d$, the inner product of a feature map containing all monomials up to degree $d$, of dimension $\binom{p+d}{d}$. The quadratic kernel, $d=2$, separates XOR.",
          also=["sl-17-support-vectors.qmd#exm-sl-17-quadratic-kernel"],
          links=["polynomial kernels?", "quadratic kernels?"]),
    topic("Gram matrix", "sl-17-support-vectors.qmd: The necessary and sufficient condition is symmetry",
          r"The $n\times n$ matrix of kernel values $K_{ij}=K(\mathbf{x}_i,\mathbf{x}_j)$ on a sample. A function is a valid kernel exactly when every such matrix is symmetric and positive semi-definite, which is what keeps the support vector dual convex.",
          links=["Gram matri(?:x|ces)"]),
    topic("Dual problem", "sl-17-support-vectors.qmd: The dual problem is identical to the separable case",
          r"The optimisation over Lagrange multipliers obtained from a constrained primal problem. For the support vector machine the dual depends on the data only through inner products $\mathbf{x}_i^\top\mathbf{x}_j$, which is what lets a kernel replace them.",
          also=["sl-17-support-vectors.qmd#s-the-dual"],
          links=["dual problems?", "Lagrangian dual", "duality"], scope=[L]),
    topic("Gradient boosting", "sl-13-ensembles.qmd: gradient boosting",
          r"Boosting seen as gradient descent in function space: each new base learner is fitted to the negative gradient of the loss at the current fit and added with a small step. AdaBoost is the case of exponential loss; other losses give boosting for regression or for logistic loss.",
          also=["sl-13-ensembles.qmd#s-the-weight-update-is-a-stagewise-step"],
          links=["gradient boosting", "boosted trees?"]),
    topic("Bagging", "sl-13-ensembles.qmd#s-bagging-and-random-forests",
          r"Bootstrap aggregating: fit the same learner to many bootstrap resamples of the training data and average the predictions, or take a vote. It can reduce prediction variance for unstable learners such as deep trees; its effect on bias depends on the learner and sampling model.",
          also=["sl-13-ensembles.qmd: Bagging creates those versions by bootstrap resampling"],
          links=["bagging", "bagged", "bootstrap aggregat(?:ion|ing)"]),
    topic("Ensemble method", "sl-13-ensembles.qmd: combine their predictions",
          r"A predictor that combines many fitted models by averaging or voting. It helps when the members are individually reasonable and their errors disagree; bagging, random forests and boosting are the main constructions.",
          also=["sl-13-ensembles.qmd#s-why-averaging-helps"],
          links=["ensembles?", "ensemble methods?", "committees?"], scope=[L], late=True),
    topic("Variable importance", "sl-13-ensembles.qmd#s-out-of-bag-estimation-and-variable-importance",
          r"A random-forest summary of how much each predictor contributes, such as the rise in out-of-bag error when that predictor's values are randomly permuted. It describes the fitted forest's use of a variable, not a causal effect.",
          links=["variable importances?", "importance measures?"]),
    topic("Decision stump", "sl-13-ensembles.qmd#exm-sl-13-stumps",
          r"A classification tree with one split and two terminal predictions. Numerical stumps compare one predictor with a threshold. Their error depends on the weighted data; boosting requires a suitable advantage over chance in its base learners.",
          links=["decision stumps?", "stumps?"], scope=[L]),
    topic("Decision tree", "sl-12-classification-trees.qmd#s-building-a-tree",
          r"A predictor that partitions the input space by a sequence of binary splits on single variables and predicts a constant in each final region: a class for a classification tree, a mean for a regression tree. It is grown greedily, one split at a time, and then pruned.",
          links=["decision trees?", "classification trees?", "CART"]),
    topic("Regression tree", "sl-12-classification-trees.qmd: The price of the readable partition",
          r"A tree whose leaves predict a numerical response by the mean of the training responses in the leaf. It is grown by choosing at each node the split that most reduces the residual sum of squares, and pruned like a classification tree.",
          links=["regression trees?"]),
    topic("Gini index", "sl-12-classification-trees.qmd: Gini index",
          r"A node impurity, $I_G(m)=\sum_g\hat p_{mg}(1-\hat p_{mg})=1-\sum_g\hat p_{mg}^2$: the probability that two cases drawn at random from the node fall in different classes. It is $0$ for a pure node and largest when the classes are equally represented.",
          links=["Gini (?:index|impurity|indices)"]),
    topic("Cross-entropy", "sl-12-classification-trees.qmd: Gini index",
          r"For class proportions $\hat p_g$, tree cross-entropy impurity is the self-entropy $H(p,p)=-\sum_g\hat p_g\log\hat p_g$. More generally, cross-entropy $H(p,q)$ evaluates predictions $q$ under a target distribution $p$. For a one-hot target $y$ and softmax predictions $s$, it is $-\sum_ky_k\log s_k$, the multinomial negative log-likelihood.{{cite:goodfellow_bengio_courville2016}} (Ch. 3, §3.13; Ch. 5, §5.5, p. 130)",
          also=["sl-16-networks-in-practice.qmd#s-output-coding-softmax-and-cross-entropy"],
          links=["cross-entropy(?: loss)?", "entropy impurity", "deviance impurity"]),
    topic("Cost-complexity pruning", "sl-12-classification-trees.qmd: The CART cost-complexity criterion",
          r"Pruning a large tree by minimising the sample-weighted leaf impurity plus $\alpha$ times the number of leaves. Each $\alpha$ selects a subtree, the subtrees are nested as $\alpha$ grows, and $\alpha$ is chosen by cross-validation.",
          also=["sl-12-classification-trees.qmd#s-laboratory-prune-using-training-cross-validation"],
          links=["cost-complexity(?: pruning| criterion)?", "complexity parameter"]),
    topic("Surrogate split", "sl-12-classification-trees.qmd: CART can use surrogate splits",
          r"A split on another observed variable chosen to mimic the left–right allocation of a node's primary split. CART uses surrogates to send a case whose primary variable is missing down the tree.",
          links=["surrogate splits?"]),
    topic("Training set", "sl-09-error-rates.qmd: Scoring the training sample is easy",
          r"The data used to fit a model. Error measured on the same data, the apparent error, is optimistic because those cases helped choose the rule. An assessment uses cases excluded from every decision that built the predictor, including preprocessing and tuning.{{cite:efron1983}} (p. 316){{cite:cawley_talbot2010}} (§5.3, p. 2102)",
          also=["sl-16-networks-in-practice.qmd#s-training-validation-and-test-sets"],
          links=["training sets?", "training samples?", "training data"]),
    topic("Validation set", "sl-16-networks-in-practice.qmd: divided into a training set, a validation set, and a test set",
          r"Data held out from fitting and used to choose tuning parameters or to decide when to stop training. Because this set guides choices, its error estimate is selected along with the model. A separate test set, untouched until the end, estimates final performance.{{cite:hastie_esl2009}} (pp. 245–246){{cite:cawley_talbot2010}} (§5.3, p. 2102)",
          also=["sl-09-error-rates.qmd#s-nested-cross-validation"],
          links=["validation sets?", "validation data"]),
    topic("Sensitivity and specificity", "sl-09-error-rates.qmd#s-a-confusion-matrix",
          r"Sensitivity is the proportion of truly positive cases that a classifier labels positive; specificity is the proportion of truly negative cases it labels negative. Both are read off a confusion matrix, and moving a decision threshold trades one against the other.",
          links=["sensitivity and specificity", "specificity", "true positive rates?", "false positive rates?"], scope=[L]),
    topic("Classification accuracy", "sl-09-error-rates.qmd: If one cross-validation error both picks the best",
          r"The proportion of cases classified correctly, one minus the error rate. With unbalanced classes it can be high for a rule that never predicts the rare class: predicting the majority class for everyone can yield high overall accuracy while missing every rare-class case. The accuracy of a model chosen as the best of many is optimistic unless it is assessed on separate data.{{cite:hastie_esl2009}} (Ch. 7, §§7.10.1–7.10.2, pp. 241–246)",
          links=["classification accuracy", "accuracy"], scope=[L], late=True),
    topic("Overfitting", "sl-16-networks-in-practice.qmd: **Overfitting.**",
          r"Fitting the training data so closely that noise is learned as if it were structure: the training error keeps falling while the error on new data rises. Regularisation, early stopping and tuning on held-out data guard against it.",
          also=["sl-09-error-rates.qmd#s-the-apparent-error"],
          links=["over-?fitting", "over-?fit", "over-?fitted"]),
    topic("Underfitting", "sl-16-networks-in-practice.qmd: **Underfitting.**",
          r"A model too simple, trained too little, or given too little data to capture the structure, so that the error is high on the training data and on new data alike.",
          links=["under-?fitting", "under-?fit"]),
    topic("Early stopping", "sl-16-networks-in-practice.qmd: Validation, early stopping, and weight decay",
          r"Stopping gradient-descent training when the error on a validation set stops falling, before the training error reaches its minimum. It acts as a regulariser, much like weight decay.",
          also=["sl-16-networks-in-practice.qmd#s-generalisation"],
          links=["early stopping", "stopping rules?"]),
    topic("One-hot encoding", "sl-16-networks-in-practice.qmd: Let the target be a one-hot vector",
          r"Coding a categorical variable with $K$ levels as $K$ indicator variables, exactly one of which is $1$. A network with a softmax output is trained against this coding; for predictors in a linear model one level is usually dropped to avoid redundancy.",
          links=["one-hot(?: encoding| vectors?| coding)?"]),
    topic("Stochastic gradient descent", "sl-16-networks-in-practice.qmd: Online stochastic gradient descent samples",
          r"Gradient descent that updates the weights using the gradient of one observation's loss, or of a small batch, chosen at random. Each step is cheap and noisy but unbiased for the full gradient; with a decreasing learning rate it converges under conditions.",
          also=["sl-16-networks-in-practice.qmd#s-batch-and-online-learning"],
          links=["stochastic gradient descent", "SGD", "online learning", "online gradient descent"]),
    topic("Epoch", "sl-16-networks-in-practice.qmd: whether to update after every pattern or after every epoch",
          r"One pass through the whole training set in iterative training. Batch learning updates the weights once per epoch; online learning updates after every pattern, many times per epoch.",
          also=["sl-15-backpropagation.qmd: epoch"],
          links=["epochs?"]),
    topic("Mini-batch", "sl-16-networks-in-practice.qmd: A mini-batch shares this benefit",
          r"A small random subset of the training data whose average gradient is used for one weight update. It sits between full-batch and one-observation online learning: cheaper than a full pass, less noisy than a single case.",
          links=["mini-?batch(?:es)?"]),
    topic("Learning rate", "sl-15-backpropagation.qmd#s-gradient-descent",
          r"The step size $\eta$ in a gradient-descent update $\mathbf{w}\leftarrow\mathbf{w}-\eta\,\nabla E(\mathbf{w})$. Too large and the error oscillates or diverges; too small and training crawls. A fixed rate leaves stochastic gradient descent fluctuating near a solution.",
          links=["learning rates?", "step sizes?"], scope=[L]),
    topic("Activation function", "sl-14-neural-units.qmd: Two activations are used here",
          r"The fixed function a neural unit applies to its weighted input: the step function of the threshold unit, or the logistic sigmoid used when the weights are trained by gradient descent. A non-linear activation is what lets a hidden layer represent functions a single linear score cannot.",
          also=["sl-14-neural-units.qmd: An artificial neuron is that hyperplane followed by an activation"],
          links=["activation functions?", "activations?"], scope=[L]),
    topic("Sigmoid function", "sl-14-neural-units.qmd: Two activations are used here",
          r"The logistic function $g(z)=1/(1+e^{-z})$, which maps the real line onto $(0,1)$. It is a smooth stand-in for a threshold, its derivative is $g(z)\{1-g(z)\}$, and a sigmoid output with no hidden layer is a logistic regression.",
          links=["sigmoids?", "sigmoid functions?", "logistic functions?", "expit"]),
    topic("Factor analysis", "sl-03-principal-components.qmd: Factor analysis",
          r"A latent-variable model that expresses observed measurements as linear combinations of common factors plus independent coordinate-specific noise. The covariance separates into a low-rank shared term and a diagonal residual term.{{cite:deisenroth_faisal_ong2020}} (§10.7, p.346)",
          links=["factor analys[ie]s"], scope=[L]),
    topic("Non-negative matrix factorisation", "sl-03-principal-components.qmd: Factor analysis",
          r"Approximating a non-negative data matrix by the product of two low-rank non-negative matrices, so that components add up parts rather than cancel. It is named in the course as an alternative to principal components.",
          links=["non-?negative matrix factori[sz]ations?", "NMF"]),
    topic("Loadings", "sl-03-principal-components.qmd: The leading two correlation loadings",
          r"The coefficients of the variables in a principal component, the entries of its unit direction vector. A large loading means the variable carries weight in that component; signs are arbitrary, since a direction and its negative describe the same component.",
          links=["loadings?", "component loadings?"], scope=[L]),
    topic("Scree plot", "sl-03-principal-components.qmd: A scree plot offers a visual heuristic",
          r"A plot of the eigenvalues, the component variances, in decreasing order. A bend after which they level off is an informal guide to how many principal components to keep; it can be ambiguous, and it does not validate a predictive model.",
          links=["scree plots?", "scree"]),
    topic("Eigenvalues and eigenvectors", "sl-03-principal-components.qmd: The stationary points are the eigenvectors of",
          r"For a symmetric matrix $S$, $S\mathbf{a}=\lambda\mathbf{a}$ with $\mathbf{a}\ne\mathbf{0}$. The eigenvalues are real and the eigenvectors can be chosen orthonormal. For a covariance matrix the eigenvectors are the principal component directions and the eigenvalues the variances along them.",
          also=["sl-01-multivariate-normal.qmd#s-level-sets-are-ellipsoids"],
          links=["eigenvalues?", "eigenvectors?", "spectral decompositions?", "eigen-?decompositions?"]),
    topic("Adjusted Rand index", "sl-04-kmeans.qmd: The adjusted Rand index compares the clustering",
          r"A measure of agreement between two partitions of the same items, built from the pairs placed together or apart in both and corrected for chance, so that identical partitions score $1$ and random labelling scores about $0$. It does not need cluster $1$ to mean class $1$.",
          also=["sl-07-linkage-and-density.qmd#s-linkage-and-bandwidth-are-part-of-the-analysis"],
          links=["adjusted Rand(?: index)?", "Rand index"]),
    topic("Hartigan–Wong algorithm", "sl-04-kmeans.qmd: The default `kmeans` uses the Hartigan–Wong algorithm",
          r"The default k-means algorithm in R. It targets the same within-cluster sum of squares as Lloyd's algorithm but moves single points between clusters whenever that lowers the criterion, which lets it escape some of Lloyd's local optima.",
          links=["Hartigan–Wong(?: algorithm)?"]),
    topic("Label switching", "sl-05-mixtures-em.qmd: **Label switching.**",
          r"Renaming the components of a mixture changes the parameter vector and leaves the density unchanged, so a fitted mixture is identified only up to a permutation of labels. Comparing component parameters across fits, or across MCMC draws, needs a rule for matching labels.",
          links=["label[- ]switching"]),
    topic("EM algorithm", "sl-05-mixtures-em.qmd#s-the-e-and-m-steps",
          r"An iterative method for maximum likelihood with missing or latent data. The E step computes the expected complete-data log-likelihood given the current parameters; the M step maximises it. No iteration decreases the observed-data likelihood, but the limit can be a local maximum, so several starts are used.",
          also=["sl-05-mixtures-em.qmd#s-why-the-likelihood-never-decreases"],
          links=["EM algorithms?", "expectation[–-]maximi[sz]ation", "EM"]),
    topic("Missing data", "sl-05-mixtures-em.qmd: Each mixing weight then equals the mean fitted responsibility",
          r"Values that were meant to be observed and were not. The EM algorithm treats a mixture's component labels as missing data: with them the complete-data likelihood is easy to maximise, and the E step replaces them by their conditional probabilities.",
          links=["missing data", "missing values?", "latent variables?"]),
    topic("Identifiability", "sl-05-mixtures-em.qmd: Finite Gaussian mixtures with distinct components",
          r"A parameter is identifiable when different values give different distributions of the data. A mixture's labels, the effects of every level of a factor alongside an intercept, and the hidden units of a network are unidentified until a constraint fixes them.",
          also=["da-06-anova-examples.qmd: The parameters are not all identifiable as written"],
          links=["identifiab(?:le|ility)", "non-?identifiab(?:le|ility)", "unidentified"]),
    topic("Gibbs' inequality", "sl-05-mixtures-em.qmd: Gibbs' inequality is nonnegativity",
          r"For probability vectors $p$ and $q$, $\sum_ip_i\log p_i\ge\sum_ip_i\log q_i$, with equality only when $p=q$: the Kullback–Leibler divergence is never negative. It is the step in the proof that an EM iteration never decreases the likelihood.",
          links=["Gibbs' inequality"]),
    topic("Cholesky decomposition", "sl-02-normal-inference.qmd: and the Cholesky factor",
          r"The factorisation $\Sigma=LL^\top$ of a positive-definite matrix with $L$ lower triangular. If $\mathbf{Z}\sim\mathrm{N}_p(\mathbf{0},I)$ then $\boldsymbol\mu+L\mathbf{Z}\sim\mathrm{N}_p(\boldsymbol\mu,\Sigma)$, which is how correlated normal vectors are drawn.",
          links=["Cholesky(?: decompositions?| factori[sz]ations?| factors?)?"]),
    topic("Sylvester's criterion", "sl-01-multivariate-normal.qmd: Sylvester's criterion turns the quadratic-form condition",
          r"A symmetric matrix is positive definite exactly when all its leading principal minors are positive. Positive semi-definiteness needs every principal minor non-negative, not only the leading ones.{{cite:golub_vanloan2013}} (Ch. 4, §4.2)",
          links=["Sylvester's criterion"]),
    topic("Positive definite matrix", "sl-01-multivariate-normal.qmd: Sylvester's criterion turns the quadratic-form condition",
          r"A symmetric matrix $\Sigma$ with $\mathbf{a}^\top\Sigma\mathbf{a}>0$ for every non-zero $\mathbf{a}$; positive semi-definite when $\ge0$. Every covariance matrix is positive semi-definite, because $\mathbf{a}^\top\Sigma\mathbf{a}$ is the variance of $\mathbf{a}^\top\mathbf{X}$.{{cite:strimmer2025_mva}} (Ch. 1, §1.1)",
          links=["positive[- ]definite", "positive semi-?definite", "non-?negative definite"]),
    topic("Behrens–Fisher problem", "sl-02-normal-inference.qmd: the multivariate Behrens–Fisher problem",
          r"Comparing two normal means when the two variances are unknown and not assumed equal. The usual standardised mean difference generally depends on an unknown variance ratio; Welch's approximation is a common univariate calibration. Unequal covariance matrices cause an analogous difficulty for two mean vectors.",
          also=["da-04-estimation-examples.qmd#s-two-samples-with-unequal-variances"],
          links=["Behrens–Fisher(?: problem)?"]),
    topic("Cover–Hart bound", "sl-11-nearest-neighbours.qmd: gives the sharper Cover–Hart bound",
          r"As the training sample grows, the error rate $R$ of the one-nearest-neighbour rule satisfies $R^*\le R\le2R^*(1-R^*)$ for two classes, where $R^*$ is the Bayes error: at most twice the best achievable.",
          links=["Cover–Hart(?: bound)?"]),
    topic("Complete separation", "sl-10-logistic-regression.qmd: Complete separation is a concrete failure",
          r"When a hyperplane separates the two classes perfectly, the logistic log-likelihood has no maximum: it keeps rising toward $0$ as the coefficients grow without bound, and fitted probabilities approach $0$ and $1$. Software reports huge coefficients and standard errors.",
          links=["complete separation", "quasi-complete separation", "perfect separation"], scope=[L, G]),
    topic("Brier score", "sl-10-logistic-regression.qmd: The Brier score below scores the probabilities",
          r"The mean squared difference between predicted probabilities and the $0$–$1$ outcomes, $\frac1n\sum_i(\hat p_i-y_i)^2$. It rewards calibrated probabilities, not just correct classifications.",
          links=["Brier scores?"]),
    topic("Precision matrix", "sl-19-graphical-models.qmd: corresponds to a zero off-diagonal entry of the precision matrix",
          r"The inverse $K=\Sigma^{-1}$ of a covariance matrix. For a multivariate normal, $K_{ij}=0$ exactly when variables $i$ and $j$ are conditionally independent given the rest, and $-K_{ij}/\sqrt{K_{ii}K_{jj}}$ is their partial correlation.",
          links=["precision matri(?:x|ces)", "concentration matri(?:x|ces)", "inverse covariance"]),
    topic("Clique", "sl-19-graphical-models.qmd: A complete subset is a clique",
          r"A subset of a graph's vertices with an edge between every distinct pair. A maximal clique cannot be enlarged while staying complete. Under the positivity assumptions of the Hammersley–Clifford theorem, a Markov density factorises into clique potentials.{{cite:wainwright_jordan2008}} (§2.1.2, pp. 9–10; §2.2, pp. 11–12)",
          links=["cliques?"]),
    topic("Separating set", "sl-19-graphical-models.qmd#s-graph-terminology",
          r"A set $S$ of vertices separates $A$ from $B$ in a graph when every path from $A$ to $B$ passes through $S$. The global Markov property says that then $X_A$ and $X_B$ are conditionally independent given $X_S$.",
          also=["sl-19-graphical-models.qmd#s-markov-properties-and-factorisation"],
          links=["separating sets?", "re:separates (?=\\$)"], scope=[L]),
    topic("Markov random field", "sl-19-graphical-models.qmd: also known as Markov random fields",
          r"Another name for an undirected graphical model: random variables whose joint law satisfies the Markov properties of a graph, so that a missing edge means conditional independence given the rest.",
          links=["Markov random fields?", "undirected graphical models?"]),
    topic("Multicollinearity", "sl-18-high-dimensional.qmd: substantial multicollinearity",
          r"Strong linear dependence among predictors. It makes $\mathbf{X}^\top\mathbf{X}$ nearly singular, so least-squares coefficients become unstable with large standard errors; when $p>n$ the matrix is exactly singular. Ridge regression was introduced for it.",
          links=["multi-?collinearity", "collinearity", "collinear"]),
    topic("Sparsity", "sl-18-high-dimensional.qmd#s-why-the-penalty-gives-zeros",
          r"A model is sparse when only a few of its parameters are non-zero. Sparsity is what makes estimation possible when $p>n$; the lasso and the graphical lasso exploit it by setting coefficients exactly to zero.",
          also=["sl-18-high-dimensional.qmd#s-a-sparse-simulation-where-the-truth-is-known"],
          links=["sparsity", "sparse"], scope=[L]),
    topic("Regularisation", "sl-18-high-dimensional.qmd: Regularisation adds a preference among competing fits",
          r"Controlling a fit by penalising its coefficient size or function roughness, so that reduced training error must be balanced against complexity. Ridge uses squared coefficients, the lasso uses absolute coefficients, neural-network weight decay uses squared weights, and smoothing splines penalise curvature. Under a stated likelihood, suitable coefficient priors give the corresponding penalised posterior modes.{{cite:hoerl_kennard1970}} (§2, pp. 57–58){{cite:tibshirani1996}} (§§2.1–2.2, 5, pp. 268–270, 277){{cite:krogh_hertz1992}} (§1, p. 951){{cite:reinsch1967}} (§§2–3, pp. 177–179)",
          also=["sl-16-networks-in-practice.qmd#s-regularisation-and-weight-decay", "bayes-09-linear-regression.qmd#s-informative-priors-and-regularisation"],
          links=["regulari[sz]ation", "regulari[sz]ed", "penali[sz]ation", "penali[sz]ed"]),
    topic("Ridge regression", "sl-18-high-dimensional.qmd#s-least-squares-ridge-and-the-lasso-objective",
          r"Least squares with an $L^2$ penalty, $\hat{\boldsymbol\beta}=\arg\min\|\mathbf{y}-\mathbf{X}\boldsymbol\beta\|^2+\lambda\|\boldsymbol\beta\|^2=(\mathbf{X}^\top\mathbf{X}+\lambda I)^{-1}\mathbf{X}^\top\mathbf{y}$. It shrinks coefficients toward zero without setting any to zero, works when $p>n$, and is the posterior mode under a centred normal prior.",
          also=["bayes-09-linear-regression.qmd: For an observed response vector", "sl-16-networks-in-practice.qmd: as in ridge regression for linear coefficients"],
          links=["ridge regressions?", "ridge regulari[sz]ation", "ridge penalt(?:y|ies)", "ridge"]),
    topic("High-dimensional data", "sl-18-high-dimensional.qmd#s-why-classical-methods-fail-when",
          r"Data with more variables than observations, $p>n$, or $p$ close to $n$: thousands of gene-expression values on a few dozen tissue samples. The sample covariance is singular, least squares has no unique solution, and testing every variable creates a multiple-testing problem.",
          links=["high-dimensional (?:data|statistics|analysis|problems?|settings?)", "p *> *n"]),
    topic("Iris data", "sl-01-multivariate-normal.qmd#s-one-species-or-three",
          r"Measurements of sepal length, sepal width, petal length and petal width, in centimetres, on 150 iris flowers, 50 from each of three species: setosa, versicolor and virginica. Edgar Anderson collected them; Fisher's 1936 paper on discriminant analysis made them famous. The statistical-learning chapters use it throughout, from the multivariate normal and Hotelling's test to clustering, discriminant analysis, logistic regression and a small network.",
          also=["sl-02-normal-inference.qmd#s-a-joint-mean-test-for-setosa", "sl-03-principal-components.qmd#s-iris-with-and-without-scaling",
                "sl-04-kmeans.qmd#s-do-three-clusters-recover-three-species", "sl-05-mixtures-em.qmd#s-iris-membership",
                "sl-08-discriminant-analysis.qmd#s-lda-and-qda-on-held-out-iris-flowers", "sl-10-logistic-regression.qmd#s-laboratory-odds-and-probabilities-for-two-iris-species",
                "sl-16-networks-in-practice.qmd#s-a-small-softmax-network-for-iris"],
          links=["iris data(?: ?sets?)?", "iris flowers?", "Fisher's iris"]),
    topic("Heart-failure data", "da-02-descriptive-statistics.qmd: The running example is a study of 299 patients",
          r"Records of 299 patients after heart failure, all with severe weakness of the left ventricle, admitted to one hospital and followed for up to a year, with 13 measurements each, among them age, anaemia, serum creatinine and the ejection fraction. It runs through the descriptive-statistics chapter and returns in logistic regression.",
          also=["sl-10-logistic-regression.qmd#exm-sl-10-heart"],
          links=["heart[- ]failure (?:data|patients|study)"]),
]

ALIASES.update({
    "Mahalanobis distance": "squared-mahalanobis-distance",
    "Multinomial logit": "multinomial-logistic-regression",
    "Pruning": "tree-size-and-pruning",
    "Impurity": "node-impurity",
    "Gini impurity": "gini-index",
    "Entropy impurity": "cross-entropy",
    "Mercer's condition": "which-functions-are-kernels",
    "Hotelling's T-squared test": "hotelling-s-t2-test",
    "One-factor analysis of variance": "one-way-analysis-of-variance",
    "Nonparametric bootstrap": "bootstrap",
    "Expectation vector and covariance matrix": "mean-vector-and-covariance-matrix",
    "Neural unit": "artificial-neuron",
    "Nonconjugate priors": "conjugacy-is-optional",
    "Classification tree": "decision-tree",
    "Out-of-bag error": "out-of-bag-estimation-and-variable-importance",
    "Test set": "a-held-out-test-set",
    "Logistic sigmoid": "sigmoid-function",
    "Eigenvalue": "eigenvalues-and-eigenvectors",
    "Eigenvector": "eigenvalues-and-eigenvectors",
    "ACF": "autocorrelation-function",
    "Expectation–maximisation algorithm": "em-algorithm",
    # Terms from the statistics gap list that already have a page under another name.
    "Data set": "dataset",
    "Level of measurement": "levels-of-measurement",
    "Statistical population": "population",
    "Sample (statistics)": "sample",
    "Categorical variable": "variable",
    "Ordinal data": "levels-of-measurement",
    "Data type": "levels-of-measurement",
    "Statistical data type": "levels-of-measurement",
    "Dependent variable": "response-variable",
    "Independent variable": "explanatory-variable",
    "Experiment": "designed-experiment",
    "Experimental study": "designed-experiment",
    "Randomization": "designed-experiment",
    "Randomized assignment": "designed-experiment",
    "Randomisation": "designed-experiment",
    "Sample size": "sample-size-for-a-confidence-interval",
    "Sample size determination": "sample-size-for-a-confidence-interval",
    "Statistical power": "power-function",
    "Efficient estimator": "uniformly-minimum-variance-unbiased-estimator",
    "Efficient estimators": "uniformly-minimum-variance-unbiased-estimator",
    "Hypothesis": "null-and-alternative-hypotheses",
    "Base rate fallacy": "fallacy-of-the-transposed-conditional",
    "Base rate neglect": "fallacy-of-the-transposed-conditional",
    "Decision theory": "decision-problem",
    "Statistical decision theory": "decision-problem",
    "Loss function": "decision-problem",
    "T-statistic": "one-sample-t-pivot",
    "Sample covariance": "covariance",
    "Interval estimation": "confidence-interval",
    "Trend analysis": "trend",
    "Efficiency": "asymptotic-relative-efficiency",
    "Stochastic": "stochastic-process",
    "Z-score": "standard-score",
    "Artificial intelligence": "machine-learning",
    "Residual sum of squares": "ordinary-least-squares",
    "Tukey's range test": "tukey-intervals",
    "False positive": "type-i-and-type-ii-errors",
    "Statistical significance": "significance-level",
})

ALIASES.update({
    "Statistical classification": "classification",
    "Heavy tails": "fat-tails",
    "Variable selection": "feature-selection",
    "Hawthorne study": "hawthorne-effect",
    "Coefficient of kurtosis": "kurtosis",
    "LAD regression": "least-absolute-deviations",
    "L1 regression": "least-absolute-deviations",
    "least absolute deviation regression": "least-absolute-deviations",
    "diagnostic likelihood ratio": "likelihood-ratios-in-diagnostic-testing",
    "MAPE": "mean-absolute-percentage-error",
    "Moran coefficient": "morans-i",
    "Non-linear least squares": "nonlinear-regression",
    "Pearson system": "pearson-distribution",
    "Pearson curves": "pearson-distribution",
    "Measure-theoretic probability theory": "probability-theory",
    "statistical quality control": "quality-control",
    "Sampling (statistics)": "sampling",
    "Survey sampling": "sampling",
    "spatial statistics": "spatial-analysis",
    "Spearman's rho": "spearman-s-rank-correlation-coefficient",
    "Spearman rank correlation": "spearman-s-rank-correlation-coefficient",
    "Measure of dispersion": "statistical-dispersion",
    "Measure of scale": "statistical-dispersion",
    "SPC": "statistical-process-control",
    "structural equation modeling": "structural-equation-modelling",
    "SEM": "structural-equation-modelling",
    "SNA": "system-of-national-accounts",
    "2008 SNA": "system-of-national-accounts",
    "Reference value": "true-value",
    "Prosecutor's fallacy": "fallacy-of-the-transposed-conditional",
    "Variable (mathematics)": "variable",
})

ALIASES.update({
    "signed-rank test": "wilcoxon-signed-rank-test",
    "signed rank test": "wilcoxon-signed-rank-test",
    "Brown-Forsythe test": "levene-s-test",
    "Brown–Forsythe test": "levene-s-test",
    "Friedman rank sum test": "friedman-test",
    "mean-field approximation": "variational-inference",
    "hybrid Monte Carlo": "hamiltonian-monte-carlo",
    "Bayesian nonparametrics": "dirichlet-process",
})

ALIASES.update({
    "K-S test": "kolmogorov-smirnov-test",
    "KS test": "kolmogorov-smirnov-test",
    "Welch ANOVA": "welch-s-anova",
    "Welch's one-way test": "welch-s-anova",
    "Welch one-way test": "welch-s-anova",
    "A-D test": "anderson-darling-test",
    "Anderson–Darling statistic": "anderson-darling-test",
    "Mann–Whitney U test": "wilcoxon-rank-sum-test",
    "Mann–Whitney test": "wilcoxon-rank-sum-test",
    "Mann–Whitney U": "wilcoxon-rank-sum-test",
    "Rubin causal model": "potential-outcomes",
    "Neyman–Rubin causal model": "potential-outcomes",
    "counterfactual outcomes": "potential-outcomes",
    "balancing score": "propensity-score",
    "directed acyclic graph": "causal-diagram",
    "causal DAG": "causal-diagram",
    "DAG": "causal-diagram",
    "mediated effect": "mediation-analysis",
    "product-limit estimator": "kaplan-meier-estimator",
    "Cox model": "cox-proportional-hazards-model",
    "Cox regression": "cox-proportional-hazards-model",
    "Mantel–Cox test": "log-rank-test",
    "Mantel-Cox test": "log-rank-test",
    "competing risk": "competing-risks",
    "cumulative incidence function": "competing-risks",
    "NNT": "number-needed-to-treat",
    "NNTB": "number-needed-to-treat",
    "NNTH": "number-needed-to-treat",
    "NNH": "number-needed-to-treat",
    "number needed to harm": "number-needed-to-treat",
    "number needed to treat to benefit": "number-needed-to-treat",
    "number needed to treat to harm": "number-needed-to-treat",
    "Rao's score test": "rao-score-test",
    "score test": "rao-score-test",
    "score tests": "rao-score-test",
    "Lagrange multiplier test": "rao-score-test",
    "Lagrange multiplier tests": "rao-score-test",
    "Lagrangian multiplier test": "rao-score-test",
    "LM test": "rao-score-test",
    "efficient score test": "rao-score-test",
    "Fieller confidence set": "fieller-confidence-sets",
    "Fieller confidence interval": "fieller-confidence-sets",
    "Fieller confidence intervals": "fieller-confidence-sets",
    "Fieller interval": "fieller-confidence-sets",
    "Fieller intervals": "fieller-confidence-sets",
    "Fieller's theorem": "fieller-confidence-sets",
    "Fieller theorem": "fieller-confidence-sets",
    "Fieller–Creasy problem": "fieller-confidence-sets",
    "Fieller-Creasy problem": "fieller-confidence-sets",
    "ROC curve": "roc-curves-and-auc",
    "ROC curves": "roc-curves-and-auc",
    "receiver operating characteristic": "roc-curves-and-auc",
    "receiver operating characteristic curve": "roc-curves-and-auc",
    "AUC": "roc-curves-and-auc",
    "AUROC": "roc-curves-and-auc",
    "area under the ROC curve": "roc-curves-and-auc",
    "area under the curve": "roc-curves-and-auc",
    "c-statistic": "roc-curves-and-auc",
    "concordance statistic": "roc-curves-and-auc",
    "Youden's J": "roc-curves-and-auc",
    "Youden's index": "roc-curves-and-auc",
    "Youden index": "roc-curves-and-auc",
    "Kendall tau": "kendall-s-tau",
    "Kendall rank correlation coefficient": "kendall-s-tau",
    "Kendall's rank correlation coefficient": "kendall-s-tau",
    "Kendall’s rank correlation coefficient": "kendall-s-tau",
    "Kendall's tau-a": "kendall-s-tau",
    "Kendall's tau-b": "kendall-s-tau",
    "Stuart's tau-c": "kendall-s-tau",
    "Kendall's tau-c": "kendall-s-tau",
    "Leverage point": "leverage",
    "Leverage points": "leverage",
    "High leverage point": "leverage",
    "High-leverage point": "leverage",
    "Hat matrix": "leverage",
    "Hat value": "leverage",
    "Hat values": "leverage",
    "Leverage value": "leverage",
    "Leverage values": "leverage",
    "McNemar test": "mcnemar-s-test",
    "McNemar chi-squared test": "mcnemar-s-test",
    "McNemar's chi-squared test": "mcnemar-s-test",
    "McNemar exact test": "mcnemar-s-test",
    "McNemar mid-p test": "mcnemar-s-test",
    "test for correlated proportions": "mcnemar-s-test",
    "Breusch–Pagan test": "heteroscedasticity-and-the-breusch-pagan-test",
    "Breusch-Pagan test": "heteroscedasticity-and-the-breusch-pagan-test",
    "Koenker test": "heteroscedasticity-and-the-breusch-pagan-test",
    "non-constant error variance": "heteroscedasticity-and-the-breusch-pagan-test",
})


TOPICS += [
    topic("Kernel of a density", "bayes-01-foundations.qmd: recognition of a known density kernel",
          r"The part of a density that depends on the variable, with every constant factor dropped. A posterior is computed as a kernel, $p(\theta\mid y)\propto p(y\mid\theta)\,p(\theta)$, and recognising the kernel of a named family, such as $\theta^{a-1}(1-\theta)^{b-1}$ for a Beta, identifies the posterior without computing its normalising constant.{{cite:downey2020_thinkbayes2}} (Ch. 18, “Binomial Likelihood”)",
          also=["bayes-03-normal-models.qmd#s-finding-the-conjugate-family-by-inspection"],
          links=["density kernels?", "likelihood kernels?", "posterior kernels?", "kernels?"], scope=[B], late=True),
]


# ---------------------------------------------------------------------------
# Links between pages that already exist. LINKS are tried before the build's
# own term list, so they hold long or part-specific phrases; LINKS_LAST hold
# single words that would otherwise steal a longer phrase.
# ---------------------------------------------------------------------------

LINKS += [
    link(["levels of measurement", "level of measurement"], "levels-of-measurement"),
    link(["population census"], "census"),
    link(["re:Pearson(?:['’]s)? (?:chi-squared )?statistics?", "Pearson's chi-squared"], "pearson-statistic"),
    # Cursor's list: phrases that name another chapter's idea.
    link("pure Poisson process", "poisson-distribution", scope=[G]),
    link("smoothing chapters", "S1", scope=[T]),
    link("clustered data", "C1"),
    link("proximity in space or time", "T1", scope=[C]),
    link("Poisson observation", "count-responses", scope=[T]),
    link("separate intercept for each block", "blocks-in-analysis-of-variance", scope=[C]),
    link("patients in different hospitals", "C1", scope=[D, I]),
    link("gamma clotting fit", "clotting-time-data", scope=[G]),
    link("burn data", "two-responses-one-person"),
    link("re:shape you are willing to write down", "S1", scope=[G]),
    link("re:Markov chains?", "discrete-time-markov-chain", scope=[T]),
    link("Markov chain Monte Carlo", "B4"),
    link("transition kernels?", "markov-chain", scope=[B]),
    # Model selection.
    link(["extended information criterion", "extended BIC", "EBIC"], "extended-information-criterion"),
    link(["AIC", "Akaike information criterion", "Akaike's criterion", "Akaike's information criterion"], "akaike-information-criterion"),
    link(["BIC", "Bayesian information criterion", "Schwarz criterion"], "bayesian-information-criterion"),
    link(["Kullback–Leibler divergence", "Kullback–Leibler", "KL divergence"], "kullback-leibler-divergence"),
    link(["Laplace approximation", "Laplace's method"], "laplace-approximation"),
    # Error rates and resampling.
    link(["re:[Kk][- ]fold(?: cross[- ]validation)?"], "fold-cross-validation"),
    link(["leave-one-out cross-validation", "leave-one-out", "LOOCV"], "leave-one-out-cross-validation"),
    link("nested cross-validation", "nested-cross-validation"),
    link(["cross-validation of the likelihood", "likelihood cross-validation"], "cross-validation-of-the-likelihood"),
    link(["cross-validation", "cross-validated", "cross-validate"], "cross-validation"),
    link(["apparent error", "apparent error rates?", "resubstitution error"], "apparent-error"),
    link(["confusion matrix", "re:confusion matrices"], "confusion-matrix"),
    link(["re:held[- ]out (?:test )?(?:sets?|data|samples?)", "test sets?", "test data"], "a-held-out-test-set", scope=[L]),
    link(["re:\\.632(?: correction| estimator)?"], "bootstrap-error-and-the-correction"),
    link(["bootstrap samples?", "bootstrap resamples?", "bootstrap estimates?", "bootstrapping", "bootstrapped"], "bootstrap"),
    link("jackknife", "jackknife"),
    link(["zero–one loss", "0–1 loss"], "zero-one-loss-and-risk"),
    # Classifiers.
    link(["Bayes classifier", "Bayes-optimal rule", "Bayes-optimal classifier", "Bayes error", "Bayes risk"], "bayes-classifier"),
    link(["Bayes rule"], "bayes-classifier", scope=[L], exclude=["sl-05-mixtures-em", "sl-06-model-selection"]),
    link(["linear discriminant analysis", "LDA"], "linear-discriminant-analysis"),
    link(["quadratic discriminant analysis", "QDA"], "quadratic-discriminant-analysis"),
    link(["re:Fisher['’]?s (?:linear )?discriminant(?: analysis)?", "Fisher's direction"], "fisher-s-linear-discriminant-analysis"),
    link("mixture discriminant analysis", "mixture-discriminant-analysis"),
    link("kernel density discriminant analysis", "kernel-density-discriminant-analysis"),
    link(["re:posterior class probabilit(?:y|ies)"], "posterior-class-probability"),
    link(["logistic regression"], "binary-logistic-regression", scope=[L]),
    link(["multinomial logistic regression", "multinomial logit"], "multinomial-logistic-regression", scope=[L]),
    link(["iteratively reweighted least squares", "IRLS"], "iteratively-reweighted-least-squares", scope=[L]),
    link(["decision boundary", "re:decision boundaries"], "interpretation-and-the-decision-boundary"),
    link(["rank distance"], "rank-distance"),
    link(["node impurity", "re:node impurities"], "node-impurity"),
    link(["random forest"], "random-forest"),
    link(["AdaBoost", "Real AdaBoost"], "adaboost"),
    link(["out-of-bag", "OOB"], "out-of-bag-estimation-and-variable-importance"),
    link("exponential loss", "exponential-loss"),
    link("hinge loss", "hinge-loss"),
    link(["squared error of an average", "ambiguity decomposition"], "squared-error-of-an-average"),
    link(["support vector machine", "SVM"], "L17"),
    link(["support vector", "re:support vectors"], "support-vectors-and-their-multipliers"),
    link(["slack variable"], "soft-margin-slack-variables"),
    link(["hard margin", "hard-margin"], "hard-margin-support-vector-machine"),
    link(["soft margin", "soft-margin"], "soft-margin-primal"),
    link(["kernel trick"], "kernel-trick"),
    link(["re:kernel density estimat(?:e|es|ion|or|ors)", "KDE"], "kernel-density-estimator"),
    link(["re:Vapnik['’]?s?(?: radius[–-]margin)?(?: bound)?"], "vapnik-s-radius-margin-bound"),
    link(["signed distance", "distance to a hyperplane"], "distance-to-a-hyperplane"),
    link(["perceptron learning rule", "perceptron rule"], "perceptron-learning-rule"),
    link(["perceptron"], "perceptron"),
    link(["neural network", "neural net", "multilayer perceptron", "feed-forward network", "feedforward network"], "L14"),
    link(["artificial neuron", "threshold unit", "neural unit", "McCulloch–Pitts"], "artificial-neuron"),
    link(["XOR", "exclusive or", "exclusive-or"], "xor-problem"),
    link(["hidden layer", "hidden unit"], "hidden-layer"),
    link(["universal approximation", "universal approximator"], "universal-approximation"),
    link(["backpropagation", "back-propagation", "backprop"], "L15"),
    link(["delta rule", "re:deltas?"], "delta-rule", scope=[L]),
    link(["weight decay"], "regularisation-and-weight-decay"),
    link(["weight initialisation", "weight initialization", "initial weights"], "weight-initialisation"),
    link(["softmax"], "output-coding-softmax-and-cross-entropy"),
    link(["local minima", "plateaus?"], "local-minima-plateaus-and-symmetry", scope=[L]),
    # Unsupervised learning.
    link(["principal component directions?", "principal component scores?"], "principal-component-directions-and-scores"),
    link(["principal components analysis", "principal component analysis", "PCA"], "L3"),
    link(["singular value decomposition", "SVD"], "singular-value-decomposition"),
    link(["Lloyd's algorithm", "Lloyd's k-means algorithm", "re:Lloyd['’]?s"], "lloyd-s-k-means-algorithm"),
    link(["gap statistic"], "choosing-k-the-gap-statistic"),
    link(["Voronoi", "Voronoi tessellation", "Voronoi cell"], "voronoi-tessellation"),
    link(["within-cluster sum of squares", "within-cluster scatter", "within-cluster variation"], "within-cluster-scatter"),
    link(["k-means"], "L4"),
    link(["hierarchical clustering", "agglomerative clustering"], "hierarchical-clustering"),
    link(["agglomerative", "divisive"], "agglomerative-and-divisive-clustering", scope=[L]),
    link(["finite mixture model", "finite mixture", "mixture model", "normal mixture", "Gaussian mixture"], "finite-mixture-model"),
    link(["complete-data likelihood", "complete-data log-likelihood"], "complete-data-likelihood"),
    link(["posterior membership", "re:responsibilit(?:y|ies)"], "posterior-membership"),
    link(["E step", "E-step"], "e-step"),
    link(["M step", "M-step"], "m-step"),
    # The multivariate normal and its tests.
    link(["multivariate central limit theorem"], "multivariate-central-limit-theorem"),
    link(["multinomial central limit theorem"], "multinomial-central-limit-theorem"),
    link(["re:multivariate normal(?: distributions?)?", "re:jointly normal", "re:bivariate normal(?: distributions?)?", "re:multivariate Gaussian"], "multivariate-normal-distribution", scope=[L]),
    link(["Mahalanobis distance", "Mahalanobis"], "squared-mahalanobis-distance"),
    link(["Wishart distribution", "Wishart"], "wishart-distribution"),
    link(["two-sample Hotelling", "two-sample T² test"], "two-sample-hotelling-t2-test"),
    link(["re:Hotelling['’]?s(?: T(?:\\^2|²|-squared))?(?: tests?| statistics?)?"], "hotelling-s-t2-test"),
    link(["pooled covariance", "pooled covariance matrix"], "pooled-covariance"),
    link(["partial correlation"], "partial-correlation"),
    link(["re:conditional(?:ly)? independen(?:t|ce)"], "conditional-independence"),
    link(["Gaussian graphical model"], "gaussian-graphical-models"),
    link(["graphical lasso", "glasso"], "graphical-lasso"),
    link(["Hammersley–Clifford theorem", "Hammersley–Clifford"], "hammersley-clifford"),
    link(["undirected graph"], "undirected-graph"),
    link(["re:(?:pairwise|local|global) Markov propert(?:y|ies)"], "markov-properties-and-factorisation"),
    link(["Markov property", "re:Markov properties", "memoryless future"], "markov-property"),
    # High dimensions.
    link(["rank bound"], "rank-bound"),
    link(["Benjamini–Hochberg procedure", "Benjamini–Hochberg", "BH procedure", "step-up procedure"], "benjamini-hochberg"),
    link(["false discovery rate", "FDR"], "false-discovery-rate"),
    link(["logistic lasso"], "logistic-lasso"),
    link(["soft-thresholding", "soft thresholding"], "soft-thresholding-for-orthonormal-predictors"),
    link(["subset selection", "best subset"], "subset-selection-and-shrinkage"),
    # Stochastic processes.
    link(["continuous-time Markov chain", "continuous-time chain", "CTMC"], "SP7"),
    link(["discrete-time Markov chain"], "discrete-time-markov-chain"),
    link(["Little's law"], "little-s-law"),
    link(["re:generator matri(?:x|ces)", "infinitesimal generator", "generator"], "generator", scope=[SP], exclude=("multi-server-and-finite-capacity-queues",)),
    link(["extinction probability", "re:extinction probabilities"], "extinction-probability"),
    link(["extinction criterion"], "extinction-criterion"),
    link(["offspring distribution", "offspring law", "offspring probability generating function"], "offspring-probability-generating-function"),
    link(["Galton–Watson process", "Galton–Watson branching", "branching process", "Galton–Watson"], "galton-watson-process"),
    link(["gambler's ruin"], "gambler-s-ruin"),
    link(["expected duration"], "expected-duration-of-a-random-walk"),
    link(["hitting probability", "re:hitting probabilities", "absorption probability", "re:absorption probabilities"], "hitting-probabilities"),
    link(["transition matrix", "re:transition matrices", "transition probability matrix"], "transition-matrix"),
    link(["communicating class", "closed class", "re:communicat(?:e|es|ion)"], "communicating-classes", scope=[SP, P]),
    link(["global balance"], "global-balance-and-detailed-balance"),
    link(["re:M/M/1/K", "re:M/M/c(?:/K)?", "re:M/M/2"], "multi-server-and-finite-capacity-queues"),
    link(["re:M/M/1"], "m-m-1-queue"),
    link(["re:M/M/∞"], "m-m-queue"),
    link(["re:birth[–-]death (?:chains?|process(?:es)?)"], "birth-death-balance"),
    link(["uniformisation", "uniformization"], "uniformisation"),
    link(["re:Kolmogorov['’]?s? (?:forward|backward)(?: and backward)? equations?", "re:Kolmogorov['’]?s equations", "forward equation", "backward equation"], "kolmogorov-forward-and-backward-equations", scope=[SP]),
    link(["superposition"], "superposition-and-thinning"),
    link(["thinning", "thinned"], "superposition-and-thinning", scope=[SP]),
    link(["spatial Poisson process", "re:Poisson process(?:es)? in the plane"], "spatial-poisson-process"),
    link(["re:non-?homogeneous Poisson process(?:es)?", "inhomogeneous Poisson process"], "nonhomogeneous-poisson-process"),
    link(["stochastic process"], "stochastic-process"),
    link(["probability space"], "probability-space"),
    link(["re:measurable (?:random variables?|functions?|maps?)", "measurability"], "measurable-random-variable"),
    link(["modes of convergence", "re:converg(?:es|ence) in probability", "re:converg(?:es|ence) in distribution",
          "re:almost sure(?:ly)? convergen(?:t|ce)", "re:converg(?:es|ence) almost surely", "re:converg(?:es|ence) in L\\^?p", "re:in mean square"], "modes-of-convergence"),
    link(["monotone convergence", "dominated convergence", "Fatou's lemma"], "monotone-convergence-fatou-and-dominated-convergence"),
    link(["strong law of large numbers", "strong law", "re:strong laws"], "strong-law"),
    link(["weak law of large numbers", "weak law"], "law-of-large-numbers"),
    link(["characteristic function"], "characteristic-functions"),
    link(["re:(?:stationary (?:and )?)?independent increments", "stationary increments"], "stationary-and-independent-increments"),
    link(["recurrence and period"], "recurrence-and-period"),
    link(["re:extreme[- ]value(?: theory| distributions?| laws?| classification)?"], "extreme-value-classification"),
    # Inference, Bayes, linear models.
    link(["normal linear model"], "normal-linear-model"),
    link(["simple linear regression"], "simple-linear-regression"),
    link(["confidence region"], "confidence-region-for-a-normal-mean-vector", scope=[L]),
    link(["Gibbs sampler", "Gibbs sampling", "Gibbs samplers"], "gibbs-sampling"),
    link(["systematic-scan", "systematic scan"], "systematic-scan-gibbs-sampler"),
    link(["Metropolis–Hastings algorithm", "Metropolis–Hastings sampler", "Metropolis–Hastings"], "metropolis-hastings-algorithm"),
    link(["grid approximation", "grid Monte Carlo"], "grid-monte-carlo-approximation"),
    link(["partial pooling", "complete pooling", "no pooling", "borrowing strength", "borrow strength"], "complete-pooling-no-pooling-and-partial-pooling"),
    link(["prior sensitivity", "sensitivity to the prior"], "prior-sensitivity"),
    link(["Bayes factors and posterior odds"], "bayes-factors-and-posterior-odds"),
    # GLMs and models for dependence.
    link(["re:ordinal (?:responses?|data|regressions?|categories|outcomes?)"], "ordinal-responses"),
    link(["re:nominal (?:responses?|categories|data|outcomes?)"], "nominal-responses"),
    link(["binary response"], "binary-responses-in-a-glm", scope=[G, C]),
    link(["re:count (?:data|responses?)"], "count-responses", scope=[G, C, T]),
    link(["positive continuous response"], "positive-continuous-responses"),
    link(["re:marginal and conditional effects?", "population-averaged", "population average", "subject-specific"], "marginal-and-conditional-effects"),
    link(["two-factor analysis of variance", "two-way analysis of variance", "two-way ANOVA"], "two-factor-analysis-of-variance"),
    link(["one-factor analysis of variance", "one-way analysis of variance", "one-way ANOVA"], "one-way-analysis-of-variance"),
    link(["Cramér–Rao", "Cramer–Rao", "minimum variance bound", "minimum-variance bound"], "cramer-rao-lower-bound"),
    link(["Rao–Blackwell", "Rao-Blackwell"], "rao-blackwell-theorem"),
    link(["uniformly minimum-variance unbiased", "UMVU"], "uniformly-minimum-variance-unbiased-estimator"),
    link(["asymptotic relative efficiency"], "asymptotic-relative-efficiency"),
    link(["delta method"], "delta-method"),
    link(["Neyman–Pearson lemma", "Neyman-Pearson lemma"], "neyman-pearson-lemma"),
    link(["uniformly most powerful unbiased", "UMPU"], "uniformly-most-powerful-unbiased-test"),
    link(["uniformly most powerful", "UMP test", "UMP tests"], "uniformly-most-powerful-test"),
    link(["generalised likelihood ratio", "generalized likelihood ratio", "GLRT"], "generalised-likelihood-ratio-test"),
    link(["Wilks' theorem", "Wilks’s theorem"], "wilks-theorem"),
    link(["Fisher's exact test", "Fisher exact test"], "fisher-s-exact-test"),
    link(["test of homogeneity", "tests of homogeneity"], "homogeneity-and-independence"),
    link(["general linear hypothesis", "extra sum of squares"], "general-linear-hypothesis"),
    link(["positive predictive value", "PPV"], "positive-predictive-value"),
    link(["negative predictive value", "NPV"], "negative-predictive-value"),
    link(["transposed conditional"], "fallacy-of-the-transposed-conditional"),
    link(["median-unbiased", "median unbiased"], "median-unbiased-estimators"),
    link(["multiple comparisons"], "multiple-comparisons"),
    # Datasets that run through several chapters.
    link(["re:cholesterol (?:data|fit|example)"], "cholesterol-and-heart-disease"),
    link(["re:clotting(?:[- ]time)? (?:data|times|fit)"], "clotting-time-data"),
    link(["re:lidar(?: data)?"], "lidar-data"),
    link(["re:kyphosis(?: data)?"], "kyphosis-data"),
    link(["re:mine[- ]injur(?:y|ies)", "mine fracture counts"], "mine-injury-data"),
    link(["re:leaf[- ]blotch"], "leaf-blotch-data"),
    link(["re:warp[- ]breaks"], "warp-breaks-data"),
    link(["re:sleep[- ]deprivation", "sleepstudy"], "sleep-deprivation-data"),
    link(["re:accidental[- ]deaths", "USAccDeaths"], "accidental-deaths-data"),
    link(["re:rat[- ]tumou?rs?"], "rat-tumour-data"),
    link(["re:TG5"], "tg5-cattle-studies"),
    link(["birthwt", "re:birth[- ]weight data"], "birth-weight-data"),
    link(["re:Alon(?: et al\\.?)?(?: colon[- ]cancer)?(?: data| matrix)?", "re:colon[- ]cancer (?:data|matrix|screen)"], "alon-colon-cancer-data"),
    link(["re:addiction (?:data|model|categories)"], "addiction-data"),
    link(["re:milk cartons?"], "milk-carton-example"),
    link(["NETtalk"], "nettalk"),
]

LINKS_LAST += [
    link(["boosting", "boosted"], "boosting", scope=[L]),
    link(["gradient descent"], "gradient-descent"),
    link(["lasso", "L1 penalty"], "lasso"),
    link(["bootstrap"], "bootstrap"),
    link(["re:kernels?"], "kernel", scope=[L], exclude=["sl-07-linkage-and-density"]),
    link(["re:kernels?"], "kernel-density-estimator", scope=[L, D], exclude=["kernel"]),
    link(["re:linkages?"], "single-complete-and-average-linkage", scope=[L]),
    link(["re:bandwidths?"], "choosing-the-bandwidth", scope=[L, D]),
    link(["re:margins?"], "linear-separators-and-the-margin", scope=[L], exclude=["sl-13-ensembles"]),
    link(["re:mixtures?"], "finite-mixture-model", scope=[L]),
    link(["re:principal components?"], "L3"),
    link(["re:discriminant analysis"], "L8"),
    link(["re:graphical models?"], "L19"),
    link(["re:nearest[- ]neighbou?rs?", "k-NN", "kNN"], "nearest-neighbours"),
    link(["re:impurit(?:y|ies)"], "node-impurity", scope=[L]),
    link(["re:random walks?"], "SP3"),
    link(["re:queues?|queueing|queuing"], "SP8"),
    link(["re:Poisson process(?:es)?"], "homogeneous-poisson-process"),
    link(["re:Borel[–-]Cantelli(?: lemmas?)?"], "borel-cantelli-lemmas"),
    link(["re:uniform(?:ly)? integrab(?:le|ility)"], "uniform-integrability"),
    link(["re:recurren(?:t|ce)"], "recurrence-and-period", scope=[SP]),
    link(["re:smoothing"], "S1", scope=[T, G, C, L, B]),
    link(["re:linear regressions?"], "I6"),
    link(["re:linear models?"], "I6", scope=[G, S, C, T, D, L, B]),
    link(["re:hypothesis tests?", "re:significance tests?"], "I4"),
    link(["re:chi-squared tests?"], "I5"),
    link(["re:statistical inference"], "I1"),
    link(["re:least squares"], "least-squares"),
    link(["re:maximum likelihood"], "maximum-likelihood"),
    link(["re:log-likelihoods?", "re:likelihoods?"], "likelihood-function"),
    link(["re:unbiased(?: estimators?)?"], "unbiased-estimator"),
    link(["re:p-values?"], "p-value"),
    link(["re:pivots?|pivotal quantit(?:y|ies)"], "pivot"),
    link(["re:null hypothes[ie]s|alternative hypothes[ie]s"], "null-and-alternative-hypotheses"),
    link(["re:interactions?"], "interaction", scope=[G, S, C, T, B, L]),
    link(["re:random samples?"], "random-sample"),
    link(["re:sample quantiles?|percentiles?|quartiles?"], "sample-quantile"),
    link(["re:conditional probabilit(?:y|ies)"], "conditional-probability"),
    link(["re:conditional distributions?|conditional densit(?:y|ies)"], "conditional-distribution"),
    link(["re:likelihood functions?"], "likelihood-function"),
    link(["re:covariance matri(?:x|ces)", "re:covariances?"], "mean-vector-and-covariance-matrix", scope=[L]),
    link(["re:covariances?"], "covariance"),
    link(["re:correlations?"], "correlation"),
    link(["re:random variables?"], "measurable-random-variable", scope=[SP]),
    link(["re:random variables?"], "random-variable"),
    link(["re:expectations?|expected values?"], "expectation"),
    link(["re:variances?"], "variance"),
    link(["re:estimators?"], "estimator"),
    link(["re:statistic"], "statistic"),
    link(["re:events?"], "event", scope=[P, SP, I, D, B]),
    link(["re:proposals?(?: distributions?| densit(?:y|ies))?"], "random-walk-and-independent-proposals", scope=[B]),
    link(["re:cholesterol"], "cholesterol-and-heart-disease", scope=[G]),
    link(["re:iris"], "iris-data", scope=[L]),
    link(["re:addiction"], "addiction-data", scope=[G]),
]

LINKS += [
    link(["Wilcoxon signed-rank test", "Wilcoxon signed-rank", "signed-rank test"], "wilcoxon-signed-rank-test"),
    link(["Shapiro–Wilk test", "Shapiro-Wilk test"], "shapiro-wilk-test"),
    link(["Friedman rank sum test", "Friedman test"], "friedman-test"),
    link(["Levene's test", "Levene test", "Brown-Forsythe test", "Brown–Forsythe test"], "levene-s-test"),
    link(["variational inference", "variational Bayes", "mean-field approximation", "evidence lower bound"], "variational-inference"),
    link(["Hamiltonian Monte Carlo", "hybrid Monte Carlo", "No-U-Turn sampler"], "hamiltonian-monte-carlo"),
    link(["importance sampling", "self-normalised importance sampling"], "importance-sampling"),
    link(["Dirichlet process", "Bayesian nonparametrics", "Chinese restaurant process", "stick-breaking"], "dirichlet-process"),
]

LINKS += [
    link(["Kolmogorov–Smirnov test", "Kolmogorov-Smirnov test", "K-S test"], "kolmogorov-smirnov-test"),
    link(["Welch's ANOVA", "Welch ANOVA", "Welch's one-way test", "Welch one-way test"], "welch-s-anova"),
    link(["Games–Howell", "Games-Howell"], "welch-s-anova"),
    link(["Anderson–Darling test", "Anderson-Darling test", "Anderson–Darling statistic", "Anderson-Darling statistic"], "anderson-darling-test"),
    link(["Mann-Whitney U test", "Mann–Whitney U test", "Mann-Whitney test", "Mann–Whitney test"], "wilcoxon-rank-sum-test"),
    link(["propensity score", "propensity scores", "balancing score"], "propensity-score"),
    link(["potential outcomes", "potential outcome", "counterfactual outcomes", "Rubin causal model"], "potential-outcomes"),
    link(["causal diagram", "causal diagrams", "causal DAG", "directed acyclic graph", "directed acyclic graphs"], "causal-diagram"),
    link(["mediation analysis", "causal mediation", "mediated effect", "natural direct effect", "natural indirect effect"], "mediation-analysis"),
    link(["Kaplan–Meier estimator", "Kaplan-Meier estimator", "Kaplan–Meier curve", "product-limit estimator"], "kaplan-meier-estimator"),
    link(["Cox proportional hazards model", "Cox model", "Cox regression"], "cox-proportional-hazards-model"),
    link(["log-rank test", "Mantel–Cox test", "Mantel-Cox test"], "log-rank-test"),
    link(["competing risks", "competing risk", "cumulative incidence function"], "competing-risks"),
    link(["number needed to treat", "numbers needed to treat", "number needed to harm", "NNTB", "NNTH"], "number-needed-to-treat"),
    link(["Rao score test", "Rao's score test", "score test", "score tests", "Lagrange multiplier test", "Lagrange multiplier tests", "LM test"], "rao-score-test"),
    link(["Fieller confidence sets", "Fieller confidence set", "Fieller confidence intervals", "Fieller confidence interval", "Fieller's theorem", "Fieller interval", "Fieller intervals"], "fieller-confidence-sets"),
    link(["ROC curves and AUC", "ROC curve", "ROC curves", "receiver operating characteristic curve", "receiver operating characteristic", "area under the ROC curve", "AUROC", "Youden's index", "Youden's J"], "roc-curves-and-auc"),
    link(["Kendall's tau", "Kendall’s tau", "Kendall rank correlation coefficient", "Kendall's rank correlation coefficient", "Stuart's tau-c"], "kendall-s-tau"),
    link(["Leverage", "leverage point", "leverage points", "high leverage point", "high leverage points", "hat matrix", "hat value", "hat values"], "leverage"),
    link(["McNemar's test", "McNemar’s test", "McNemar test", "McNemar exact test"], "mcnemar-s-test"),
    link(["Cook's distance", "Cook’s distance", "Cook distance", "Cook's D", "Cook’s D"], "cook-s-distance"),
    link(["Phi coefficient and Cramér's V", "phi coefficient", "Cramér's V", "Cramer's V", "Cramér’s V", "Tschuprow's T"], "phi-coefficient-and-cramer-s-v"),
    link(["Cohen's kappa", "Cohen’s kappa", "Cohen's kappa statistic", "weighted kappa", "Weighted kappa"], "cohen-s-kappa"),
    link(["Fisher z transformation", "Fisher's z transformation", "Fisher’s z transformation", "Fisher's z-transformation", "Fisher r-to-z transformation"], "fisher-z-transformation"),
    link(["Hosmer–Lemeshow test", "Hosmer-Lemeshow test", "Hosmer–Lemeshow goodness-of-fit test", "Hosmer-Lemeshow goodness-of-fit test"], "hosmer-lemeshow-test"),
    link(["Dunnett's test", "Dunnett’s test", "Dunnett test", "Dunnett's multiple comparison test", "Dunnett's procedure"], "dunnett-s-test"),
    link(["Box–Cox transformation", "Box-Cox transformation", "Box–Cox power transformation", "Box-Cox power transformation", "Box–Cox family"], "box-cox-transformation"),
]

RELATED += [
    ("markov-chain", "finite-state-markov-chain", "discrete-time-markov-chain", "markov-property"),
    ("stationary-distribution", "stationarity-and-detailed-balance", "limiting-distribution", "stationarity-of-a-time-series"),
    ("detailed-balance", "stationarity-and-detailed-balance", "detailed-balance-implies-stationarity", "local-balance"),
    ("multivariate-normal-distribution", "conditional-distribution-of-a-multivariate-normal", "wishart-distribution"),
    ("affine-images-of-normal-vectors", "linear-images-of-a-normal-vector"),
    ("mean-vector-and-covariance-matrix", "covariance", "pooled-covariance"),
    ("joint-probability-density", "joint-distribution-and-density"),
    ("correlation", "sample-correlation-coefficient", "partial-correlation"),
    ("probability-space", "probability-measure", "sigma-algebra", "axioms-of-probability"),
    ("random-variable", "measurable-random-variable"),
    ("law-of-large-numbers", "strong-law"),
    ("central-limit-theorem", "multivariate-central-limit-theorem", "multinomial-central-limit-theorem"),
    ("invariance-of-maximum-likelihood", "maximum-likelihood", "maximum-likelihood-for-a-covariance-matrix"),
    ("bayes-rule", "posterior-class-probability", "posterior-membership", "bayes-classifier"),
    ("bayes-optimal-rule", "bayes-action-for-two-hypotheses", "bayes-classifier"),
    ("binary-logistic-regression", "interpreting-a-logistic-regression", "logit-link", "odds-ratio"),
    ("marginal-likelihood-and-bayes-factor", "bayes-factors-and-posterior-odds", "bayesian-information-criterion"),
    ("bonferroni-correction", "family-wise-error-rate", "multiple-testing", "false-discovery-rate", "benjamini-hochberg", "tukey-intervals"),
    ("kernel", "kernel-density-estimator", "kernel-of-a-density", "gaussian-kernel"),
    ("ordinary-least-squares", "least-squares-line", "least-squares", "simple-linear-regression", "multiple-linear-regression", "gaussian-linear-model", "normal-linear-model"),
    ("normal-hierarchical-shrinkage", "ridge-regression", "regularisation", "maximum-a-posteriori-estimate"),
    ("quasi-score-and-quasi-likelihood", "quasi-likelihood", "variance-function"),
    ("em-algorithm", "em-for-a-normal-mixture", "monotonicity-of-em", "complete-data-likelihood"),
    ("lloyd-s-k-means-algorithm", "k-means-as-a-limiting-case", "hartigan-wong-algorithm"),
    ("one-sample-t-test", "hotelling-s-t2-test", "univariate-t-test-as-a-template-for-t2"),
    ("two-sample-t-test", "two-sample-hotelling-test", "two-sample-hotelling-t2-test"),
    ("welch-interval", "behrens-fisher-problem"),
    ("burn-in", "warm-up-is-not-a-convergence-proof"),
    ("metropolis-hastings-algorithm", "metropolis-hastings-update", "metropolis-hastings-invariance", "metropolis-algorithm", "hastings-correction"),
    ("gibbs-sampling", "systematic-scan-gibbs-sampler", "full-conditional-distribution"),
    ("random-walk-with-drift", "drift-and-scale-of-a-random-walk", "gambler-s-ruin", "four-state-random-walk"),
    ("poisson-distribution", "homogeneous-poisson-process", "poisson-regression"),
    ("exponential-family", "natural-exponential-family", "natural-parameter", "canonical-link"),
    ("deviance", "residual-deviance", "null-deviance", "scaled-deviance", "saturated-model", "deviance-residual"),
    ("hazard-rate", "proportional-hazards-model", "survival-function"),
    ("weibull-distribution", "a-finite-endpoint-and-a-weibull-extreme-value-law"),
    ("principal-component-directions-and-scores", "principal-component-directions", "eigenvalues-and-eigenvectors", "singular-value-decomposition"),
    ("cross-validation", "fold-cross-validation", "leave-one-out-cross-validation", "nested-cross-validation", "cross-validation-of-the-likelihood"),
    ("akaike-information-criterion", "bayesian-information-criterion", "extended-information-criterion"),
    ("roughness-penalty", "cubic-smoothing-spline", "gaussian-process"),
    ("random-intercept-model", "hierarchical-bayesian-model", "blocks-in-analysis-of-variance", "randomised-block-design"),
    ("softmax-is-multinomial-logistic-regression", "multinomial-logistic-regression", "baseline-category-logit-model"),
    ("generalised-estimating-equations", "marginal-model", "sandwich-estimator", "working-correlation"),
    ("autocorrelation-function", "partial-autocorrelation", "autoregression-and-moving-averages"),
    ("artificial-neuron", "perceptron", "sigmoid-function", "activation-function"),
    ("logit-link", "probit-link", "complementary-log-log-link", "identity-link", "log-link", "inverse-link", "canonical-link"),
    ("overdispersion", "underdispersion", "quasi-poisson", "negative-binomial-distribution", "conway-maxwell-poisson-distribution"),
    ("markov-s-inequality", "chebyshev-s-inequality", "jensen-s-inequality", "cauchy-schwarz-inequality"),
]

LINKS_LAST += [
    link(["re:cumulative distribution functions?|distribution functions?|cdfs?"], "cumulative-distribution-function"),
    link(["re:continuous distributions?"], "continuous-distribution"),
    link(["re:discrete distributions?"], "discrete-distribution"),
    link(["re:sample spaces?"], "sample-space"),
    link(["re:probability measures?"], "probability-measure"),
    link(["re:Markov chains?"], "markov-chain", scope=[L, I, D]),
    link(["re:detailed balance"], "detailed-balance", scope=[L, I, D, P]),
    link(["re:stationary distributions?"], "stationary-distribution", scope=[L, I, D, P, T]),
    link(["re:transformation rule|change of variables"], "transformation-rule"),
    link(["re:observational studies?"], "observational-study"),
]

RELATED += [
    ("akaike-information-criterion", "deviance", "analysis-of-deviance"),
    ("cramer-rao-lower-bound", "fisher-information", "score-function", "rao-blackwell-theorem", "uniformly-minimum-variance-unbiased-estimator"),
    ("neyman-pearson-lemma", "uniformly-most-powerful-test", "uniformly-most-powerful-unbiased-test", "neyman-pearson-approach"),
    ("generalised-likelihood-ratio-test", "wilks-theorem", "likelihood-ratio-test", "pearson-statistic"),
    ("fisher-s-exact-test", "homogeneity-and-independence", "chi-squared-test-of-independence"),
    ("general-linear-hypothesis", "two-factor-analysis-of-variance", "one-way-analysis-of-variance", "normal-linear-model"),
    ("positive-predictive-value", "negative-predictive-value", "fallacy-of-the-transposed-conditional", "sensitivity-and-specificity"),
    ("expectation", "summary-statistics", "moments-of-the-sample-mean-and-variance", "median"),
    ("bootstrap", "bootstrap-error-and-the-correction", "bagging"),
    ("statistic", "estimator", "statistic-and-estimator"),
    ("chi-squared-test-with-estimated-parameters", "pearson-test-with-estimated-parameters", "pearson-statistic"),
    ("agglomerative-and-divisive-clustering", "hierarchical-clustering", "single-complete-and-average-linkage", "dendrogram"),
    ("distance-to-a-hyperplane", "signed-distance", "linear-separators-and-the-margin"),
    ("gradient-descent", "basic-gradient-descent-learning", "stochastic-gradient-descent"),
    ("jackknife", "jackknife-bias-and-standard-error", "leave-one-out-cross-validation"),
    ("universal-approximation", "one-hidden-layer-approximates-continuous-functions", "hidden-layer"),
    ("xor-problem", "a-single-threshold-unit-cannot-compute-xor", "linear-separability"),
    ("pseudo-counts-and-sequential-updating", "two-pseudo-count-conventions", "beta-binomial-conjugacy"),
    ("binomial-test", "test-for-one-proportion", "two-proportion-z-test"),
]


# ---------------------------------------------------------------------------
# Search shorthand aliases and structured disambiguation
#
# SEARCH_SHORTHANDS map standard statistical abbreviations, notation, and
# unpunctuated/eponymous variants to their canonical target hrefs (articles/,
# notes/, reference/, or labs/) for search-aliases.json and redirect stubs.
# DISAMBIGUATION maps genuinely multi-meaning terms to ordered, clearly
# labelled choices so live search, search.qmd, 404.qmd, and ambiguous alias
# routes present every intended reading rather than silently picking one.
# HATNOTES add concise cross-links to article hatnotes where readers risk
# landing on the wrong variant.
# ---------------------------------------------------------------------------

SEARCH_SHORTHANDS: dict[str, str] = {
    # 1- and 2-character statistical shorthands & symbols
    "sd": "articles/sample-variance-and-standard-deviation.html",
    "s.d.": "articles/sample-variance-and-standard-deviation.html",
    "std": "articles/sample-variance-and-standard-deviation.html",
    "std dev": "articles/sample-variance-and-standard-deviation.html",
    "stdev": "articles/sample-variance-and-standard-deviation.html",
    "se": "articles/standard-error.html",
    "s.e.": "articles/standard-error.html",
    "sem": "articles/standard-error.html",
    "ci": "articles/confidence-interval.html",
    "pi": "articles/prediction-interval.html",
    "cv": "articles/cross-validation.html",
    "df": "articles/degrees-of-freedom.html",
    "dof": "articles/degrees-of-freedom.html",
    "edf": "articles/effective-degrees-of-freedom.html",
    "rv": "articles/random-variable.html",
    "r.v.": "articles/random-variable.html",
    "iid": "articles/random-sample.html",
    "i.i.d.": "articles/random-sample.html",
    "independent and identically distributed": "articles/random-sample.html",
    "bf": "articles/marginal-likelihood-and-bayes-factor.html",
    "kl": "articles/kullback-leibler-divergence.html",
    "kld": "articles/kullback-leibler-divergence.html",
    "em": "articles/em-algorithm.html",
    "ar": "articles/autoregression-and-moving-averages.html",
    "ma": "articles/autoregression-and-moving-averages.html",
    "t": "articles/student-t-distribution.html",
    "z": "articles/normal-distribution.html",
    "f": "articles/f-distribution.html",
    "p": "articles/p-value.html",
    "r": "articles/sample-correlation-coefficient.html",
    "r2": "articles/coefficient-of-determination.html",
    "r^2": "articles/coefficient-of-determination.html",
    "r squared": "articles/coefficient-of-determination.html",
    "adjusted r2": "articles/adjusted-r-squared.html",
    "adj r2": "articles/adjusted-r-squared.html",
    "chi2": "articles/chi-squared-distribution.html",
    "chi^2": "articles/chi-squared-distribution.html",
    "chisq": "articles/chi-squared-distribution.html",
    "chi square": "articles/chi-squared-distribution.html",
    "chi-square": "articles/chi-squared-distribution.html",
    "t2": "articles/hotelling-s-t2-test.html",
    "t^2": "articles/hotelling-s-t2-test.html",
    "l1": "articles/lasso.html",
    "l2": "articles/ridge-regression.html",
    "qq": "articles/normal-quantile-plot.html",
    "q-q": "articles/normal-quantile-plot.html",
    # Moments, sums of squares, and estimation shorthands
    "var": "articles/variance.html",
    "cov": "articles/covariance.html",
    "corr": "articles/correlation.html",
    "cor": "articles/correlation.html",
    "rss": "articles/ordinary-least-squares.html",
    "sse": "articles/least-squares-decomposition.html",
    "residual sum of squares": "articles/ordinary-least-squares.html",
    "sum of squared errors": "articles/least-squares-decomposition.html",
    "sum of squared residuals": "articles/ordinary-least-squares.html",
    "ess": "articles/anova-sum-of-squares-decomposition.html",
    "explained sum of squares": "articles/anova-sum-of-squares-decomposition.html",
    "ssr": "articles/anova-sum-of-squares-decomposition.html",
    "tss": "articles/anova-sum-of-squares-decomposition.html",
    "sst": "articles/anova-sum-of-squares-decomposition.html",
    "total sum of squares": "articles/anova-sum-of-squares-decomposition.html",
    "sum of squares": "articles/anova-sum-of-squares-decomposition.html",
    "rmse": "articles/mean-squared-error.html",
    "root mean squared error": "articles/mean-squared-error.html",
    "bias": "articles/bias-of-an-estimator.html",
    "mom": "articles/method-of-moments.html",
    "wlln": "articles/law-of-large-numbers.html",
    "slln": "articles/strong-law.html",
    "cf": "articles/characteristic-functions.html",
    "ecdf": "notes/ur-02-probability-and-simulation.html#s-an-empirical-distribution-and-a-kernel-density",
    "empirical distribution": "notes/ur-02-probability-and-simulation.html#s-an-empirical-distribution-and-a-kernel-density",
    "empirical cdf": "notes/ur-02-probability-and-simulation.html#s-an-empirical-distribution-and-a-kernel-density",
    "srs": "articles/simple-random-sample.html",
    "lmm": "articles/linear-mixed-model.html",
    "mh": "articles/metropolis-hastings-algorithm.html",
    "mda": "articles/mixture-discriminant-analysis.html",
    "rbf": "articles/radial-basis-function-kernel.html",
    "gd": "articles/gradient-descent.html",
    "mlp": "notes/sl-14-neural-units.html",
    "nn": "notes/sl-14-neural-units.html",
    "k-fold": "articles/fold-cross-validation.html",
    "kfold": "articles/fold-cross-validation.html",
    "k-fold cv": "articles/fold-cross-validation.html",
    "k-means": "notes/sl-04-kmeans.html",
    "kmeans": "notes/sl-04-kmeans.html",
    "bh": "articles/benjamini-hochberg.html",
    "ump": "articles/uniformly-most-powerful-test.html",
    "crlb": "articles/cramer-rao-lower-bound.html",
    "mvb": "articles/cramer-rao-lower-bound.html",
    "are": "articles/asymptotic-relative-efficiency.html",
    "ks": "notes/ur-02-probability-and-simulation.html",
    "kolmogorov-smirnov": "notes/ur-02-probability-and-simulation.html",
    "kolmogorov smirnov": "notes/ur-02-probability-and-simulation.html",
    "pit": "notes/06-pit-residuals.html",
    "ari": "articles/adjusted-rand-index.html",
    "eda": "articles/exploratory-data-analysis.html",
    "lcg": "articles/linear-congruential-generator.html",
    "tpr": "articles/sensitivity-and-specificity.html",
    "fpr": "articles/sensitivity-and-specificity.html",
    "sensitivity": "articles/sensitivity-and-specificity.html",
    "roc": "articles/roc-curves-and-auc.html",
    "roc curve": "articles/roc-curves-and-auc.html",
    # Hyphen, distribution, and test variants
    "pvalue": "articles/p-value.html",
    "p-value": "articles/p-value.html",
    "p value": "articles/p-value.html",
    "z distribution": "articles/normal-distribution.html",
    "standard normal": "articles/normal-distribution.html",
    "standard normal distribution": "articles/normal-distribution.html",
    "z score": "articles/standard-score.html",
    "z-score": "articles/standard-score.html",
    "student's t": "articles/student-t-distribution.html",
    "students t": "articles/student-t-distribution.html",
    "student t": "articles/student-t-distribution.html",
    "t-test": "articles/one-sample-t-test.html",
    "t test": "articles/one-sample-t-test.html",
    "student's t-test": "articles/one-sample-t-test.html",
    "welch's t-test": "articles/welch-interval.html",
    "welch t-test": "articles/welch-interval.html",
    "welch test": "articles/welch-interval.html",
    "z-test": "articles/two-proportion-z-test.html",
    "z test": "articles/two-proportion-z-test.html",
    "one-sample z test": "articles/one-sample-t-test.html#in-inf-04-hypothesis-tests-s-the-one-sample-t-test",
    "f-test": "articles/f-test-for-equal-variances.html",
    "f test": "articles/f-test-for-equal-variances.html",
    "log-likelihood": "articles/likelihood-function.html",
    "log likelihood": "articles/likelihood-function.html",
    "loglikelihood": "articles/likelihood-function.html",
    "normal equations": "articles/ordinary-least-squares.html",
    "normal equation": "articles/ordinary-least-squares.html",
    "parametric bootstrap": "notes/sl-05-mixtures-em.html#s-uncertainty-about-the-parameters",
    # Eponyms, possessives, and diacritic variants
    "bayes' theorem": "articles/bayes-rule.html",
    "bayes theorem": "articles/bayes-rule.html",
    "bayes' rule": "articles/bayes-rule.html",
    "bayes": "articles/bayes-rule.html",
    "cramer": "articles/cramer-rao-lower-bound.html",
    "cramers": "articles/cramer-rao-lower-bound.html",
    "cramer's": "articles/cramer-rao-lower-bound.html",
    "cramér": "articles/cramer-rao-lower-bound.html",
    "cramer-rao bound": "articles/cramer-rao-lower-bound.html",
    "frechet": "articles/power-law-tails-and-the-frechet-law.html",
    "fréchet": "articles/power-law-tails-and-the-frechet-law.html",
    "frechet law": "articles/power-law-tails-and-the-frechet-law.html",
    "gumbel": "articles/exponential-tails-and-the-gumbel-law.html",
    "gumbel law": "articles/exponential-tails-and-the-gumbel-law.html",
    "levy": "articles/levy-s-continuity-theorem.html",
    "lévy": "articles/levy-s-continuity-theorem.html",
    "levy continuity theorem": "articles/levy-s-continuity-theorem.html",
    "wilks": "articles/wilks-theorem.html",
    "wilks'": "articles/wilks-theorem.html",
    "tukey": "articles/tukey-intervals.html",
    "tukey's": "articles/tukey-intervals.html",
    "tukey's hsd": "articles/tukey-intervals.html",
    "tukey hsd": "articles/tukey-intervals.html",
    "tukey's method": "articles/tukey-intervals.html",
    "hotelling": "articles/hotelling-s-t2-test.html",
    "hotelling's": "articles/hotelling-s-t2-test.html",
    "hotelling's t2": "articles/hotelling-s-t2-test.html",
    "jensen": "articles/jensen-s-inequality.html",
    "jensen inequality": "articles/jensen-s-inequality.html",
    "chebyshev": "articles/chebyshev-s-inequality.html",
    "markov inequality": "articles/markov-s-inequality.html",
    "basu": "articles/basu-s-theorem.html",
    "basu theorem": "articles/basu-s-theorem.html",
    "sylvester": "articles/sylvester-s-criterion.html",
    "ward": "articles/ward-s-method.html",
    "little": "articles/little-s-law.html",
    "gambler ruin": "articles/gambler-s-ruin.html",
    "simpson's paradox": "articles/confounding-variable.html",
    "simpson paradox": "articles/confounding-variable.html",
    "simpson's": "articles/confounding-variable.html",
    "stirling": "articles/k-means-criterion.html",
    "stirling's": "articles/k-means-criterion.html",
    "stirling number": "articles/k-means-criterion.html",
    "slutsky": "articles/asymptotic-normality-of-maximum-likelihood.html",
    "slutsky's theorem": "articles/asymptotic-normality-of-maximum-likelihood.html",
    "slutsky theorem": "articles/asymptotic-normality-of-maximum-likelihood.html",
    "holder's inequality": "notes/sp-11-convergence.html#s-inequalities-and-passing-a-limit-inside-the-expectation",
    "hölder's inequality": "notes/sp-11-convergence.html#s-inequalities-and-passing-a-limit-inside-the-expectation",
    "holder": "notes/sp-11-convergence.html#s-inequalities-and-passing-a-limit-inside-the-expectation",
    "ito": "articles/stochastic-process.html",
    "itô": "articles/stochastic-process.html",
    "renyi": "articles/kullback-leibler-divergence.html",
    "rényi": "articles/kullback-leibler-divergence.html",
}


DISAMBIGUATION: dict[str, dict] = {
    "mean": {
        "term": "Mean",
        "aliases": ["average", "arithmetic mean", "population mean"],
        "options": [
            ("articles/summary-statistics.html", "Sample mean (summary statistics)", "Arithmetic average x̄ = (1/n)∑xᵢ of observed data"),
            ("articles/expectation.html", "Expectation (population mean)", "Theoretical mean E[X] of a random variable or distribution"),
            ("articles/posterior-mean.html", "Posterior mean", "Bayesian posterior expectation E[θ | y] under squared-error loss"),
            ("articles/mean-vector-and-covariance-matrix.html", "Mean vector", "Multivariate expectation vector μ = E[X]"),
        ],
    },
    "variance": {
        "term": "Variance",
        "aliases": ["var"],
        "options": [
            ("articles/variance.html", "Variance (random variable)", "Population variance Var(X) = E[(X − EX)²] of a probability law"),
            ("articles/sample-variance-and-standard-deviation.html", "Sample variance and standard deviation", "Unbiased data dispersion s² = (1/(n−1))∑(xᵢ − x̄)²"),
            ("articles/variance-function.html", "Variance function", "Mean–variance relationship V(μ) in a generalised linear model"),
            ("articles/one-way-analysis-of-variance.html", "Analysis of variance (ANOVA)", "Partitioning group and residual sums of squares"),
        ],
    },
    "standard-deviation": {
        "term": "Standard deviation",
        "aliases": ["sd", "s.d.", "std", "std dev", "stdev"],
        "options": [
            ("articles/sample-variance-and-standard-deviation.html", "Sample standard deviation", "Square root s = √s² of the sample variance, in data units"),
            ("articles/variance.html", "Population standard deviation", "Square root σ = √Var(X) of a random variable's variance"),
            ("articles/standard-error.html", "Standard error", "Standard deviation of an estimator's sampling distribution"),
        ],
    },
    "t-test": {
        "term": "t-test",
        "aliases": ["t test", "student t test", "student's t test", "students t test"],
        "options": [
            ("articles/one-sample-t-test.html", "One-sample t test", "Testing H₀: μ = μ₀ for a single normal sample with unknown σ²"),
            ("articles/two-sample-t-test.html", "Two-sample t test (pooled)", "Comparing two independent normal means with common variance"),
            ("articles/welch-interval.html", "Welch two-sample t procedure", "Comparing two normal means without assuming equal variances"),
            ("articles/paired-samples.html", "Paired t test", "One-sample t test on within-pair differences Dᵢ = Xᵢ − Yᵢ"),
            ("articles/student-t-distribution.html", "Student t distribution", "Reference distribution on ν degrees of freedom"),
        ],
    },
    "z-test": {
        "term": "z-test",
        "aliases": ["z test"],
        "options": [
            ("articles/two-proportion-z-test.html", "Two-proportion z test", "Large-sample normal test comparing two binomial proportions"),
            ("articles/one-sample-t-test.html#in-inf-04-hypothesis-tests-s-the-one-sample-t-test", "One-sample z test (known σ)", "Normal-mean test Z = (X̄ − μ₀)/(σ/√n) when σ is known"),
            ("articles/wald-test.html", "Wald z test", "Estimate divided by its standard error in GLMs and large samples"),
        ],
    },
    "f-test": {
        "term": "F-test",
        "aliases": ["f test"],
        "options": [
            ("articles/f-test-for-equal-variances.html", "F test for equal variances", "Ratio s₁²/s₂² comparing two normal population variances"),
            ("articles/one-way-analysis-of-variance.html", "ANOVA F test", "Comparing k group means via between- and within-group mean squares"),
            ("articles/general-linear-hypothesis.html", "Linear-hypothesis F test", "Nested residual sum-of-squares F test in linear models"),
        ],
    },
    "kernel": {
        "term": "Kernel",
        "aliases": ["kernels"],
        "options": [
            ("articles/kernel-density-estimator.html", "Kernel density estimator (KDE)", "Non-parametric smoothing bump K_h(x − xᵢ) integrating to 1"),
            ("articles/kernel.html", "Mercer / SVM feature kernel", "Positive semi-definite inner product K(xᵢ, xⱼ) = φ(xᵢ)ᵀφ(xⱼ)"),
            ("articles/kernel-of-a-density.html", "Kernel of a density", "Variable-dependent factor of a likelihood or Bayesian posterior"),
            ("articles/markov-chain.html", "Markov transition kernel", "Conditional law K(x, A) governing one step of a Markov chain"),
        ],
    },
    "score": {
        "term": "Score",
        "aliases": ["scores"],
        "options": [
            ("articles/score-function.html", "Score function", "Log-likelihood gradient U(θ) = ∂ℓ/∂θ in likelihood inference"),
            ("articles/principal-component-directions-and-scores.html", "Principal component scores", "Projections of observations onto principal component directions"),
            ("articles/quasi-score-and-quasi-likelihood.html", "Quasi-score", "Mean–variance estimating equation replacing a full log-likelihood"),
            ("articles/brier-score.html", "Brier score", "Quadratic scoring rule for calibrated probability predictions"),
        ],
    },
    "residual": {
        "term": "Residual",
        "aliases": ["residuals"],
        "options": [
            ("articles/error-and-residual.html", "Linear-model residual (vs true error)", "Fitted gap eᵢ = yᵢ − xᵢᵀβ̂ versus unobservable disturbance εᵢ"),
            ("articles/residuals-in-a-glm.html", "Residuals in a GLM", "Why raw y − μ̂ fails for counts and binary outcomes"),
            ("articles/deviance-residual.html", "Deviance residual", "Signed square root of each observation's deviance contribution"),
            ("articles/pearson-residual.html", "Pearson residual", "Raw residual scaled by the estimated model standard deviation"),
            ("notes/06-pit-residuals.html", "Probability-integral (PIT) residuals", "Uniform-scale diagnostic F(yᵢ; θ̂) removing discrete banding"),
        ],
    },
    "bootstrap": {
        "term": "Bootstrap",
        "aliases": ["bootstrapping"],
        "options": [
            ("articles/bootstrap.html", "Non-parametric bootstrap", "Resampling n observations with replacement from the empirical law"),
            ("notes/sl-05-mixtures-em.html#s-uncertainty-about-the-parameters", "Parametric bootstrap", "Simulating fresh samples from a fitted parametric model"),
            ("articles/bootstrap-error-and-the-correction.html", "Bootstrap error and .632 correction", "Out-of-bootstrap prediction error estimation for classifiers"),
        ],
    },
    "independence": {
        "term": "Independence",
        "aliases": ["independent"],
        "options": [
            ("articles/independent-events.html", "Independent events", "Events with P(A ∩ B) = P(A)P(B) and product rule for collections"),
            ("articles/independent-random-variables.html", "Independent random variables", "Factorisation of joint distributions, densities, and expectations"),
            ("articles/conditional-independence.html", "Conditional independence", "Independence of X and Y given Z, and graphical-model separation"),
            ("articles/chi-squared-test-of-independence.html", "Chi-squared test of independence", "Testing row–column independence in a contingency table"),
        ],
    },
    "normal": {
        "term": "Normal",
        "aliases": ["gaussian"],
        "options": [
            ("articles/normal-distribution.html", "Normal distribution", "Univariate Gaussian law N(μ, σ²) on the real line"),
            ("articles/multivariate-normal-distribution.html", "Multivariate normal distribution", "Joint Gaussian vector N_p(μ, Σ) and its marginals/conditionals"),
            ("articles/normal-linear-model.html", "Normal linear model", "Regression Y = Xβ + ε with Gaussian errors"),
            ("articles/ordinary-least-squares.html", "Normal equations (least squares)", "First-order system Xᵀ(y − Xβ̂) = 0 for ordinary least squares"),
        ],
    },
    "prior": {
        "term": "Prior",
        "aliases": ["priors", "prior distribution"],
        "options": [
            ("notes/bayes-01-foundations.html", "Bayesian foundations (prior to posterior)", "Representing pre-data parameter uncertainty by p(θ)"),
            ("articles/generic-exponential-family-conjugate-update.html", "Conjugate prior", "Prior family closed under exponential-family likelihood updating"),
            ("articles/flat-prior.html", "Flat (uniform) prior", "Constant prior density and its dependence on parameterisation"),
            ("articles/improper-prior.html", "Improper prior", "Non-integrable prior density requiring a check of posterior propriety"),
            ("articles/likelihood-and-reference-prior.html", "Reference prior", "Default non-informative prior in Bayesian linear regression"),
        ],
    },
    "power": {
        "term": "Power",
        "aliases": ["statistical power"],
        "options": [
            ("articles/power-function.html", "Power function of a test", "Probability β(θ) = P_θ(reject H₀) across alternatives"),
            ("articles/uniformly-most-powerful-test.html", "Uniformly most powerful (UMP) test", "Test maximising power simultaneously at every alternative"),
            ("articles/power-law-tails-and-the-frechet-law.html", "Power-law tails and the Fréchet law", "Heavy Pareto-type tails P(X > x) ~ x⁻ᵅ in extreme-value theory"),
        ],
    },
    "information": {
        "term": "Information",
        "aliases": [],
        "options": [
            ("articles/fisher-information.html", "Fisher information", "Expected log-likelihood curvature I(θ) = Var(U(θ)) and Cramér–Rao bound"),
            ("articles/akaike-information-criterion.html", "Akaike information criterion (AIC)", "Predictive log-likelihood model comparison −2ℓ(θ̂) + 2p"),
            ("articles/bayesian-information-criterion.html", "Bayesian information criterion (BIC)", "Marginal-likelihood Laplace approximation −2ℓ(θ̂) + p log n"),
            ("articles/kullback-leibler-divergence.html", "Kullback–Leibler divergence", "Relative entropy D_KL(p ∥ q) measuring discrepancy between laws"),
        ],
    },
    "scale": {
        "term": "Scale",
        "aliases": ["standardisation", "standardization", "z-score scaling"],
        "options": [
            ("articles/scaling.html", "Scaling and standardisation", "Centring and unit-variance scaling in PCA and multivariate analysis"),
            ("notes/sl-11-nearest-neighbours.html#s-distance-and-scale", "Distance and scale in nearest neighbours", "How coordinate units determine Euclidean neighbourhood geometry"),
            ("articles/dispersion-parameter.html", "Scale / dispersion parameter", "Scale parameter φ in exponential-family and GLM variances"),
            ("articles/drift-and-scale-of-a-random-walk.html", "Drift and scale of a random walk", "Growth of mean like n and spread like √n"),
        ],
    },
    "interval": {
        "term": "Statistical interval",
        "aliases": ["intervals"],
        "options": [
            ("articles/confidence-interval.html", "Confidence interval", "Frequentist random interval covering θ with probability 1 − α"),
            ("articles/bayesian-credible-interval.html", "Bayesian credible interval", "Posterior region containing θ with fixed posterior probability 1 − α"),
            ("articles/prediction-interval.html", "Prediction interval", "Interval for a future observation Y_new incorporating noise"),
        ],
    },
    "stationarity": {
        "term": "Stationarity",
        "aliases": ["stationary"],
        "options": [
            ("articles/stationary-distribution.html", "Stationary distribution (Markov chain)", "Invariant law π = πP unchanged by one step of a chain"),
            ("articles/stationarity-of-a-time-series.html", "Stationarity of a time series", "Shift-invariant behaviour along a stochastic series"),
            ("articles/weak-stationarity.html", "Weak (second-order) stationarity", "Constant mean and lag-dependent autocovariance Cov(X_s, X_t)"),
            ("articles/strict-stationarity.html", "Strict stationarity", "Invariance of all finite-dimensional joint distributions under shifts"),
        ],
    },
    "cross-validation": {
        "term": "Cross-validation",
        "aliases": ["cv"],
        "options": [
            ("articles/cross-validation.html", "Cross-validation", "Out-of-sample risk estimation by holding out data splits"),
            ("articles/fold-cross-validation.html", "K-fold cross-validation", "Partitioning data into K folds to rotate training and validation"),
            ("articles/leave-one-out-cross-validation.html", "Leave-one-out cross-validation (LOOCV)", "Fitting n times with one observation held out each time"),
            ("articles/nested-cross-validation.html", "Nested cross-validation", "Inner tuning loop inside an outer honest error assessment"),
        ],
    },
}


# Concise Wikipedia-style hatnote cross-links on concept articles where a
# reader searching an ambiguous term may want a sibling concept instead.
# Each entry maps an article slug to a list of (description_prefix, target_rel_qmd, link_label).
HATNOTES: dict[str, list[tuple[str, str, str]]] = {
    "expectation": [
        ("For the arithmetic average of observed data", "summary-statistics.qmd", "Summary statistics"),
        ("for the Bayesian posterior average", "posterior-mean.qmd", "Posterior mean"),
    ],
    "summary-statistics": [
        ("For the theoretical mean of a probability distribution", "expectation.qmd", "Expectation"),
    ],
    "posterior-mean": [
        ("For the expectation of a random variable", "expectation.qmd", "Expectation"),
        ("for the sample average", "summary-statistics.qmd", "Summary statistics"),
    ],
    "variance": [
        ("For the sample variance and standard deviation of data", "sample-variance-and-standard-deviation.qmd", "Sample variance and standard deviation"),
        ("for comparing group means", "one-way-analysis-of-variance.qmd", "One-way analysis of variance"),
    ],
    "sample-variance-and-standard-deviation": [
        ("For the variance of a random variable", "variance.qmd", "Variance"),
        ("for the spread of an estimator across samples", "standard-error.qmd", "Standard error"),
    ],
    "standard-error": [
        ("Not to be confused with the spread of the observations themselves; see", "sample-variance-and-standard-deviation.qmd", "Sample variance and standard deviation"),
    ],
    "one-sample-t-test": [
        ("For two independent samples", "two-sample-t-test.qmd", "Two-sample t test"),
        ("for unequal variances", "welch-interval.qmd", "Welch interval"),
        ("for matched pairs", "paired-samples.qmd", "Paired samples"),
    ],
    "two-sample-t-test": [
        ("For unequal group variances", "welch-interval.qmd", "Welch interval"),
        ("for matched pairs", "paired-samples.qmd", "Paired samples"),
        ("for a single sample", "one-sample-t-test.qmd", "One-sample t test"),
    ],
    "paired-samples": [
        ("For two independent samples", "two-sample-t-test.qmd", "Two-sample t test"),
        ("for a single sample", "one-sample-t-test.qmd", "One-sample t test"),
    ],
    "welch-interval": [
        ("For the equal-variance pooled test", "two-sample-t-test.qmd", "Two-sample t test"),
        ("for matched pairs", "paired-samples.qmd", "Paired samples"),
    ],
    "kernel": [
        ("For smoothing bumps in density estimation", "kernel-density-estimator.qmd", "Kernel density estimator"),
        ("for the unnormalised part of a density", "kernel-of-a-density.qmd", "Kernel of a density"),
    ],
    "kernel-density-estimator": [
        ("For inner-product feature kernels in support vector machines", "kernel.qmd", "Kernel"),
        ("for the variable-dependent factor of a density", "kernel-of-a-density.qmd", "Kernel of a density"),
    ],
    "kernel-of-a-density": [
        ("For non-parametric density smoothing", "kernel-density-estimator.qmd", "Kernel density estimator"),
        ("for feature-space inner-product kernels", "kernel.qmd", "Kernel"),
    ],
    "score-function": [
        ("For projected coordinates in principal component analysis", "principal-component-directions-and-scores.qmd", "Principal component directions and scores"),
        ("for probability-forecast scoring", "brier-score.qmd", "Brier score"),
    ],
    "principal-component-directions-and-scores": [
        ("For the log-likelihood gradient in estimation", "score-function.qmd", "Score function"),
    ],
    "error-and-residual": [
        ("For deviance, Pearson, and quantile residuals in GLMs", "residuals-in-a-glm.qmd", "Residuals in a GLM"),
    ],
    "residuals-in-a-glm": [
        ("For linear-model residuals versus unobservable errors", "error-and-residual.qmd", "Error and residual"),
        ("for discrete probability-integral residuals", "../notes/06-pit-residuals.qmd", "Probability-integral residuals"),
    ],
    "bootstrap": [
        ("For simulating from a fitted parametric model", "../notes/sl-05-mixtures-em.qmd#s-uncertainty-about-the-parameters", "Parametric bootstrap"),
    ],
    "independent-events": [
        ("For independent random variables", "independent-random-variables.qmd", "Independent random variables"),
        ("for conditional independence", "conditional-independence.qmd", "Conditional independence"),
    ],
    "independent-random-variables": [
        ("For independent events", "independent-events.qmd", "Independent events"),
        ("for conditional independence", "conditional-independence.qmd", "Conditional independence"),
    ],
    "conditional-independence": [
        ("For marginal independence of random variables", "independent-random-variables.qmd", "Independent random variables"),
    ],
    "normal-distribution": [
        ("For joint Gaussian vectors", "multivariate-normal-distribution.qmd", "Multivariate normal distribution"),
        ("for least-squares normal equations", "ordinary-least-squares.qmd", "Ordinary least squares"),
    ],
    "multivariate-normal-distribution": [
        ("For the univariate normal law", "normal-distribution.qmd", "Normal distribution"),
    ],
    "bayes-rule": [
        ("For the optimal classification rule", "bayes-classifier.qmd", "Bayes classifier"),
        ("for model comparison", "marginal-likelihood-and-bayes-factor.qmd", "Marginal likelihood and Bayes factor"),
    ],
    "bayes-classifier": [
        ("For Bayes' theorem on conditional probabilities", "bayes-rule.qmd", "Bayes' rule"),
    ],
    "confidence-interval": [
        ("For Bayesian posterior intervals", "bayesian-credible-interval.qmd", "Bayesian credible interval"),
        ("for intervals for a future observation", "prediction-interval.qmd", "Prediction interval"),
    ],
    "bayesian-credible-interval": [
        ("For frequentist coverage intervals", "confidence-interval.qmd", "Confidence interval"),
    ],
    "power-function": [
        ("For uniformly most powerful tests", "uniformly-most-powerful-test.qmd", "Uniformly most powerful test"),
        ("for heavy power-law tails", "power-law-tails-and-the-frechet-law.qmd", "Power-law tails, and the Fréchet law"),
    ],
    "fisher-information": [
        ("For AIC and BIC model selection criteria", "akaike-information-criterion.qmd", "Akaike information criterion"),
        ("for Kullback–Leibler divergence", "kullback-leibler-divergence.qmd", "Kullback–Leibler divergence"),
    ],
    "stationary-distribution": [
        ("For stationarity of a time series", "stationarity-of-a-time-series.qmd", "Stationarity of a time series"),
    ],
    "stationarity-of-a-time-series": [
        ("For the invariant distribution of a Markov chain", "stationary-distribution.qmd", "Stationary distribution"),
    ],
}


# An exact article-slug mapping keeps laboratory links on the pages that teach
# the same model or diagnostic. The repository currently has four interactive
# laboratory pages; labs/index.qmd is their index, not a fifth lab.
LAB_FOR_TOPIC = {
    "kernel-density-estimator": ("kernel-density.qmd", "Kernel density", "change the bandwidth and watch the fitted density"),
    "gaussian-kernel": ("kernel-density.qmd", "Kernel density", "change the bandwidth and watch the fitted density"),
    "epanechnikov-kernel": ("kernel-density.qmd", "Kernel density", "compare kernel density curves"),
    "beta-distribution": ("beta-binomial.qmd", "Beta–Binomial updating", "change the prior and see how the posterior moves"),
    "binomial-distribution": ("beta-binomial.qmd", "Beta–Binomial updating", "change the trial counts and see the posterior update"),
    "bernoulli-distribution": ("beta-binomial.qmd", "Beta–Binomial updating", "change the trial counts and see the posterior update"),
    "beta-binomial-conjugacy": ("beta-binomial.qmd", "Beta–Binomial updating", "compare the prior and posterior"),
    "beta-binomial-posterior-prediction": ("beta-binomial.qmd", "Beta–Binomial updating", "compare predictions under different priors"),
    "posterior-mean": ("beta-binomial.qmd", "Beta–Binomial updating", "change prior counts and see how they shift the posterior mean"),
    "markov-chain": ("markov-chain.qmd", "Markov chains", "change transition probabilities and watch the chain evolve"),
    "finite-state-markov-chain": ("markov-chain.qmd", "Markov chains", "change transition probabilities and watch the chain evolve"),
    "transition-matrix": ("markov-chain.qmd", "Markov chains", "change transition probabilities and watch the chain evolve"),
    "stationary-distribution": ("markov-chain.qmd", "Markov chains", "compare long-run state frequencies"),
    "detailed-balance-implies-stationarity": ("markov-chain.qmd", "Markov chains", "compare long-run state frequencies"),
    "irreducible-markov-chain": ("markov-chain.qmd", "Markov chains", "see how reachability changes long-run behaviour"),
    "aperiodic-markov-chain": ("markov-chain.qmd", "Markov chains", "see how periodicity changes convergence"),
    "confidence-interval": ("ci-coverage.qmd", "Interval coverage", "compare interval methods across repeated samples"),
    "coverage": ("ci-coverage.qmd", "Interval coverage", "compare the observed coverage with the nominal level"),
    "standard-error": ("ci-coverage.qmd", "Interval coverage", "see how sample size changes interval width"),
    "sample-size-for-a-confidence-interval": ("ci-coverage.qmd", "Interval coverage", "see how sample size changes interval width"),
    "one-sample-t-pivot": ("ci-coverage.qmd", "Interval coverage", "compare interval methods across repeated samples"),
    "normal-distribution": ("distributions.qmd", "Distribution explorer", "move the mean and the standard deviation and watch the density and the distribution function"),
    "poisson-distribution": ("distributions.qmd", "Distribution explorer", "move the mean and watch the probability masses"),
    "exponential-distribution": ("distributions.qmd", "Distribution explorer", "move the rate and watch the density and the distribution function"),
    "uniform-distribution": ("distributions.qmd", "Distribution explorer", "move the endpoints and watch the density"),
    "gamma-distribution": ("distributions.qmd", "Distribution explorer", "move the shape and the rate"),
    "geometric-distribution": ("distributions.qmd", "Distribution explorer", "move the success probability and watch the masses"),
    "chi-squared-distribution": ("distributions.qmd", "Distribution explorer", "move the degrees of freedom"),
    "student-t-distribution": ("distributions.qmd", "Distribution explorer", "move the degrees of freedom and compare the tails with the normal"),
    "cauchy-distribution": ("distributions.qmd", "Distribution explorer", "move the scale and watch the heavy tails"),
    "lognormal-distribution": ("distributions.qmd", "Distribution explorer", "move the log-mean and the log-scale"),
    "pareto-distribution": ("distributions.qmd", "Distribution explorer", "move the shape and watch the tail"),
    "weibull-distribution": ("distributions.qmd", "Distribution explorer", "move the shape and the rate"),
    "f-distribution": ("distributions.qmd", "Distribution explorer", "move the two degrees of freedom"),
}
