## Lead context
Not every column of numbers is a measurement in the same sense. A code, a rank, and a length support different arithmetic, and using the wrong one produces a number that does not mean what it appears to mean. {{cite:dodge2008}} (p. 439) {{cite:dodge2008}} (p. 440)

## Motivating example
A survey codes pain as 1 none, 2 mild, 3 severe, and also records weight in kilograms. The mean of the weights is a weight. The mean of the pain codes is not a pain. The codes have an order, and that is all the scale gives. {{cite:dodge2008}} (p. 439) {{cite:abs_glossary2023}} (Glossary, “Ordinal variable”) {{cite:abs_glossary2023}} (Glossary, “Numeric variable”)

## Intuition
Ask what the numbers were allowed to do when they were assigned. If only sameness matters, the scale is nominal. If order matters but the gaps are not lengths, the scale is ordinal. When differences are comparable across units, the measurement sits on an **interval scale** (even if the zero point is arbitrary, as on Celsius or Fahrenheit); when a fixed, non-arbitrary zero marks total absence of the attribute so ratios are meaningful too, it sits on a **ratio scale** (such as length or elapsed duration). Independently of those four scale levels, numerical measurements are discrete when they count and continuous when they measure a magnitude on an unbroken range. {{cite:stevens1946}} (Table 1, p. 678; pp. 679–680) {{cite:dodge2008}} (pp. 439–440) {{cite:abs_glossary2023}} (Glossary, “Nominal variable”)

## Definition
Stevens (1946) classifies measurement scales into four nested levels—nominal, ordinal, interval, and ratio—characterised by the empirical operations they preserve and the transformations under which their structure remains invariant. {{cite:stevens1946}} (Table 1, p. 678)

A **nominal** scale captures equality only (classification into named categories, with no ordering), and stays invariant under any one-to-one substitution of labels; sex coded as categories is nominal. An **ordinal** scale adds rank order (greater or less) and stays invariant under any strictly increasing monotone relabelling, without giving equal meaning to numerical gaps; a professional grade ordered as qualified, semi-qualified, and not qualified is ordinal. {{cite:stevens1946}} (Table 1, p. 678; pp. 678–679) {{cite:abs_glossary2023}} (Glossary, “Nominal variable”) {{cite:abs_glossary2023}} (Glossary, “Ordinal variable”)

An **interval scale** determines equality of intervals or differences, with an arbitrary zero point, and remains invariant only under positive affine transformations $x'=ax+b$ ($a>0$). {{cite:stevens1946}} (Table 1, p. 678; p. 679) Celsius and Fahrenheit temperatures are the standard example ($F=1.8\,C+32$): a $10\,^\circ\mathrm{C}$ increase from $10\,^\circ\mathrm{C}$ to $20\,^\circ\mathrm{C}$ equals the $18\,^\circ\mathrm{F}$ increase from $50\,^\circ\mathrm{F}$ to $68\,^\circ\mathrm{F}$, so ratios of *differences* are unit-invariant, whereas ratios of *raw values* depend on the arbitrary zero ($20/10=2$ in Celsius versus $68/50=1.36$ in Fahrenheit) and have no scale-invariant meaning.

A **ratio scale** has a true, fixed zero corresponding to complete absence of the attribute and preserves equality of ratios as well as differences; its admissible transformations are positive multiplications $x'=ax$ ($a>0$), without an arbitrary additive shift. {{cite:stevens1946}} (Table 1, p. 678; pp. 679–680) Length (in metres or feet), elapsed duration (in seconds or minutes), mass, and absolute temperature in kelvin (where $0\,\mathrm{K}$ is absolute zero) are ratio scales: doubling a distance or duration from $10$ to $20$ seconds doubles the numerical value in every admissible unit.

Separately from the four-level scale hierarchy, a quantitative variable has numerical modalities such as weight, age, speed, or a count of children: discrete quantitative variables take isolated values (typically counts), whereas continuous ones, such as a length or duration, are not confined to a list of integers. {{cite:abs_glossary2023}} (Glossary, “Discrete variable”) {{cite:abs_glossary2023}} (Glossary, “Continuous variable”)

Qualitative data may be stored as names, symbols, or number codes. Quantitative data are values or counts expressed as numbers, sitting on either an interval or a ratio scale. {{cite:abs_glossary2023}} (Glossary, “Qualitative data”) {{cite:abs_glossary2023}} (Glossary, “Quantitative data”)

## Properties
Frequencies and the mode are defined for every level, including nominal scales, because one-to-one relabelling leaves category counts unchanged. {{cite:stevens1946}} (Table 1, p. 678) {{cite:dodge2008}} (p. 208) {{cite:abs_glossary2023}} (Glossary, “Frequency”) A median, quartiles, and other order quantiles split an ordered list into shares and stay invariant under strictly increasing monotone recodings, so they require at least an ordinal scale. {{cite:stevens1946}} (Table 1, p. 678) {{cite:abs_glossary2023}} (Glossary, “Median”) {{cite:abs_glossary2023}} (Glossary, “Quartiles”)

Interval scales additionally justify differences, the arithmetic mean, standard deviation, and Pearson correlation: under a positive affine change $x'=ax+b$ ($a>0$), the mean shifts as $a\overline x+b$, the standard deviation scales as $a\,s$, and standardised differences $(x_i-\overline x)/s$ remain invariant. {{cite:stevens1946}} (Table 1, p. 678; p. 679) {{cite:abs_glossary2023}} (Glossary, “Mean”) {{cite:dodge2008}} (p. 440) Ratio scales are required before summaries that depend on a fixed zero—such as raw ratios, the coefficient of variation $s/\overline x$, the geometric mean, or harmonic mean—remain invariant, because an additive shift $b\neq 0$ alters them. {{cite:stevens1946}} (Table 1, p. 678; pp. 679–680)

## Statistical use
The level is chosen before the summary. A bar chart is the natural picture of a category. A histogram is the natural picture of a numerical measurement grouped into classes. A model that treats a nominal code as a slope is a model of the code, not of an underlying length. {{cite:abs_glossary2023}} (Glossary, “Bar chart”) {{cite:abs_glossary2023}} (Glossary, “Histogram”) {{cite:dodge2008}} (p. 353)

## Worked example
Five students have letter grades A, C, B, A, C and test scores 90, 70, 80, 95, 70. The grades are ordinal if A is above B and B is above C. Their frequencies are A 2, B 1, C 2. The scores are quantitative. Their mean is (90+70+80+95+70)/5 = 405/5 = 81. Replacing A, B, C by 3, 2, 1 and averaging gives (3+1+2+3+1)/5 = 2, which is a code average, not a grade and not a score. {{cite:dodge2008}} (p. 439) {{cite:abs_glossary2023}} (Glossary, “Mean”) {{cite:dodge2008}} (p. 208)

**Your turn.** One more student scores 85 and is graded B. What are the mean score and the frequency of B?

::: {.callout-tip collapse="true" title="Answer"}
The scores total 405 + 85 = 490 over 6 students, so the mean is 490/6. The grade B now appears twice.
:::

## Common misconceptions
A numerical code is not a quantitative measurement. An ordinal scale is not a scale of equal steps: the gap from "mild" to "severe" need not equal the gap from "none" to "mild", even when the codes differ by 1. {{cite:dodge2008}} (p. 439) {{cite:abs_glossary2023}} (Glossary, “Ordinal variable”) Nor does an arbitrary-zero interval scale support ratio comparisons: saying that $20\,^\circ\mathrm{C}$ is "twice as hot" as $10\,^\circ\mathrm{C}$ yields the ratio $20/10=2$, which reverses into $68/50=1.36$ under Fahrenheit conversion even though both scales measure the same temperatures. {{cite:stevens1946}} (p. 679)

## Assumptions and limits
The four-level classification used here—nominal, ordinal, interval, and ratio—captures which algebraic transformations preserve a measurement's meaning, independently of whether its numerical values are discrete or continuous. {{cite:stevens1946}} (Table 1, p. 678; pp. 679–680) A numerical code does not by itself create equal steps or a true zero, and Stevens notes that real-world measurement rules often only approximate strict group invariance. {{cite:stevens1946}} (pp. 677–680) {{cite:dodge2008}} (pp. 439–440) {{cite:abs_glossary2023}} (Glossary, “Nominal variable”)

## Connections
The [variable](variable.qmd) is what is measured. Counting how often a category appears is a summary every level allows. [Summary statistics](summary-statistics.qmd) add a mean and a spread when the values are numerical. A count and a length do not share a distribution just because both were stored as numbers. {{cite:dodge2008}} (p. 353) {{cite:abs_glossary2023}} (Glossary, “Quantitative data”)

## History
Classifying characteristics into categories and into magnitudes is older than any single scale taxonomy, and S. S. Stevens (1946) systematised the modern four-level hierarchy—nominal, ordinal, interval, and ratio—in terms of the empirical operations and mathematical transformation groups that leave each scale invariant. {{cite:stevens1946}} (pp. 677–680) {{cite:dodge2008}} (p. 439; p. 518) The practical rule on these pages is the one the arithmetic needs: do not average what was only named or only ranked, and do not take raw ratios where zero is arbitrary.
