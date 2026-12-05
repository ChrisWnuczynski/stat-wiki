## Lead context

Listing a population in order and then taking units at a fixed step is a draw that a person can carry out with a single random start. That design is systematic sampling. It is one of the random sampling methods, and it is not the same draw as a simple random sample.{{cite:dodge2008}} (pp. 470 and 533)

## Motivating example

Six hundred students are listed alphabetically and a sample of 30 is required. The interval is $600/30 = 20$. A start is drawn at random between 1 and 20. If the start is 17, the sample is the students numbered 17, 37, 57, and so on up to 597. One random number selected the whole sample.{{cite:dodge2008}} (p. 533)

## Intuition

Imagine walking a list and marking every twentieth line after a randomly chosen first line. The start is random, so the sample is a random sample of a particular kind. Neighbouring units in the list are not independent in the way two separately drawn names are. Once the start is chosen, the rest of the sample is determined. There are $r$ possible samples, one for each start, not $\binom{N}{n}$.{{cite:dodge2008}} (pp. 497 and 533)

## Definition

Systematic sampling takes individuals from a population at fixed intervals in time, space, or the order of a list. The first individual is drawn at random.{{cite:dodge2008}} (p. 533)

For a population of $N$ units and a sample of size $n$, with $r = N/n$, a start $b$ is chosen at random from $1, 2, \ldots, r$. The selected labels are

$$
b,\; b+r,\; b+2r,\; \ldots,\; b+(n-1)r.
$$


The units have to be arranged in some order before this rule can be applied. Systematic sampling is possible only if the individuals are classified in a certain order.{{cite:dodge2008}} (p. 533)

## Properties

There are $r$ possible samples, one for each start. Each of those $r$ samples is a rigid pattern through the list. Simple random sampling gives every subset of size $n$ the same probability: each of the $\binom{N}{n}$ subsets can occur. Systematic sampling gives equal probability only to the subsets that form an arithmetic progression with difference $r$. Most subsets of size $n$ cannot occur at all.{{cite:dodge2008}} (pp. 497 and 533)

The design is cheap because the field work is a regular step through an ordered frame. Dodge names simplicity, and therefore low cost, as the main advantage. The cost of that regularity appears when the trait being measured itself repeats every $r$ units, or at a divisor of $r$. The sample can then land on the same phase of the cycle every time, and the entry warns that serious errors can occur, especially if the period is a submultiple of the ratio of the progression.{{cite:dodge2008}} (p. 533)

A systematic rule is also distinct from scientific randomisation in experiments. Assigning treatment A to units 1–12 and treatment B to units 13–24 is a systematic assignment, not a random one. Taking every $r$th unit with a start that was not random, or that was chosen because it looked convenient, drops the design out of the random methods. The interval alone is not the randomisation.{{cite:nist_glossary2002}} (Glossary, "randomization, scientific"){{cite:dodge2008}} (p. 533)

Systematic sampling is listed with simple random sampling, stratified sampling, and cluster sampling among the random methods of [data collection](data-collection.qmd), the methods for which a selection probability can be stated. It is used when a complete ordered list, a time sequence, or a spatial sequence already exists and drawing a fresh random number for every unit is unnecessary. The estimate computed from the sample is then referred to the population, as with any other probability sample, provided the periodic trap has been considered. Although single-unit selection probabilities are known ($1/r$), a single systematic draw observes only one cluster (one random start), so many pairs of units have zero joint inclusion probability and the design itself yields no unbiased variance estimator from one sample alone; using the simple-random-sampling variance formula is only an approximate stand-in that relies on extra ordering assumptions.{{cite:dodge2008}} (pp. 152, 470, and 533)

## Worked example

A street has $N = 40$ houses and a sample of $n = 8$ is required. The interval is $r = 40/8 = 5$. The possible starts are 1, 2, 3, 4, and 5, so there are 5 possible samples. If the random start is $b = 3$, the labels are $3, 8, 13, 18, 23, 28, 33, 38$. The last label is $3 + (8-1)\times 5 = 38$. There are 8 labels.{{cite:dodge2008}} (p. 533)

**Your turn.** Suppose every fifth house along that $40$-house street sits on a corner lot at labels $5, 10, 15, \ldots, 40$. Under systematic sampling with $N=40$, $n=8$, $r=5$, and a uniform random start $b \in \{1,2,3,4,5\}$, what is the selection probability of drawing all $8$ corner houses, and how does it compare with simple random sampling without replacement?

::: {.callout-tip collapse="true" title="Answer"}
Only the random start $b = 5$ selects labels $5, 10, 15, \ldots, 40$, so drawing all $8$ corner houses occurs with probability $1/5 = 0.20$ (whereas starts $b = 1,2,3,4$ include none). Under simple random sampling without replacement, every $8$-house subset has probability $1/\binom{40}{8} = 1/76{,}904{,}685$, illustrating how periodicity at interval $r$ inflates sampling error.
:::

## Assumptions and limits

The list order has to be available, and $n$ has to divide $N$ in the simple form $r = N/n$ used here.{{cite:dodge2008}} (p. 533) If the characteristic cycles along the list with a period that divides $r$, the sample can be badly wrong in a way that a simple random sample of the same size would not systematically repeat.{{cite:dodge2008}} (p. 533) The design does not correct coverage error in the list itself. A frame that omits a class of units omits them for every start.{{cite:nist_glossary2002}} (Glossary, "coverage error")

The random start is the whole of the randomness, and observing only one random start leaves zero joint inclusion probability for pairs in different modulo-$r$ clusters, preventing design-unbiased variance estimation from a single systematic sample. A convenient start, or a start chosen because the first unit looked typical, is an arbitrary selection. The glossary distinguishes scientific randomisation from arbitrary assignment and from systematic assignment.{{cite:nist_glossary2002}} (Glossary, "randomization, scientific")

## Connections

[Sampling](sampling.qmd) is the general operation of selecting a part and inferring back. [Stratified and cluster sampling](stratified-and-cluster-sampling.qmd) are the other classical departures from a simple random draw, and Dodge lists all three with simple random sampling as the main random methods. The [sample](sample.qmd) is still a subset, and the [population](population.qmd) is still the list the interval walks through. A [statistical survey](statistical-survey.qmd) is a common reason to prefer a design this easy to field.

The design belongs to the sampling development that moved the question from whether to sample to how to sample. Kiaer argued for representative samples in the 1890s. By 1925, at the Rome congress, random sampling and purposive sampling were the alternatives under discussion, and Neyman later favoured random selection. Systematic sampling is one of the random methods that development left in place, beside the simple random draw in which every subset of size $n$ has the same probability.{{cite:dodge2008}} (pp. 468–470, 497, and 533)
