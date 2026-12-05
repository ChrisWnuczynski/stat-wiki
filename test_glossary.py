"""Glossary cells: complete sentences, standalone definitions (STA-969).

The generator must never cut a Meaning cell mid-sentence, and a
definition cell must be the page's actual definition: whole sentences
plus the display equation they point at, inlined. glossary_cell_problems
is the generator check that fails the build when a cell regresses.
"""

import unittest

import build_wiki


class TestSnippetFrom(unittest.TestCase):
    def test_short_paragraph_unchanged(self):
        lines = ["A statistic is a function of the sample. It does not depend on the parameter."]
        self.assertEqual(build_wiki.snippet_from(lines), " ".join(lines))

    def test_long_paragraph_keeps_whole_sentences_only(self):
        lines = [
            "Suppose $T_{1n}$ and $T_{2n}$ both estimate $g(\\theta)$, and both are "
            "consistent, and the first has asymptotic variance $\\sigma_1^2$ while "
            "the second has asymptotic variance $\\sigma_2^2$, with both variances "
            "positive and finite for every parameter value in the interior of the "
            "parameter space, and the estimators are asymptotically normal. "
            "The ratio of the variances is the asymptotic relative efficiency."
        ]
        out = build_wiki.snippet_from(lines)
        self.assertNotIn("…", out)
        self.assertTrue(out.endswith("normal."))  # second sentence left out whole, not cut

    def test_prose_running_into_an_equation_is_not_a_snippet(self):
        lines = ["A statistic $T$ is *complete* for a family if", "", "$$", "\\E q(T) = 0", "$$"]
        self.assertEqual(build_wiki.snippet_from(lines), "")


class TestDefinitionCell(unittest.TestCase):
    def test_equation_completes_a_the_following_lead_in(self):
        lines = [
            "For a regression on $n$ observations, the adjusted $R^2$ is then the following.{{cite:wherry1931}}",
            "",
            "$$",
            "R^2_{\\mathrm{adj}}=1-(1-R^2)\\frac{n-1}{n-p-1}.",
            "$$",
        ]
        out = build_wiki.definition_cell(lines)
        self.assertIn("the adjusted $R^2$ is then $R^2_{\\mathrm{adj}}=", out)
        self.assertTrue(out.endswith("$. {{cite:wherry1931}}"))
        self.assertNotIn("the following", out)
        self.assertEqual(build_wiki.glossary_cell_problems("definition", out), [])

    def test_leading_derivation_step_is_dropped(self):
        lines = [
            "Multiply the approximate MAP rule by $-2$, which reverses the direction of the optimisation. The same rule is",
            "",
            "$$",
            "k^*\\approx\\arg\\min_k \\mathrm{BIC}_k.",
            "$$",
        ]
        out = build_wiki.definition_cell(lines)
        self.assertTrue(out.startswith("The same rule is $"))
        self.assertTrue(out.endswith("\\mathrm{BIC}_k$."))
        self.assertEqual(build_wiki.glossary_cell_problems("definition", out), [])

    def test_prose_equation_prose_reads_as_one_sentence(self):
        lines = [
            "A statistic $T$ is *complete* for a family if",
            "",
            "$$",
            "\\E_\\theta\\{q(T)\\}=0,\\qquad \\theta\\in\\Omega,",
            "$$",
            "",
            " implies $q(T)=0$ almost surely for every $\\theta\\in\\Omega$.",
        ]
        out = build_wiki.definition_cell(lines)
        self.assertIn("for a family if $\\E_\\theta", out)
        self.assertIn("$ implies $q(T)=0$ almost surely", out)
        self.assertEqual(build_wiki.glossary_cell_problems("definition", out), [])

    def test_unusable_box_returns_empty_for_the_fallback(self):
        lines = ["Therefore the result follows from the previous section."]
        self.assertEqual(build_wiki.definition_cell(lines), "")


class TestSentenceSplitting(unittest.TestCase):
    def test_citation_locators_are_not_sentence_ends(self):
        text = "The value is tabulated in the source.{{cite:wang2025}} (Ch. 3, §4.4.2) It is positive."
        pieces = build_wiki._split_sentences(text)
        self.assertEqual(len(pieces), 2)
        self.assertTrue(pieces[0].endswith("§4.4.2)"))
        self.assertEqual(pieces[1], "It is positive.")

    def test_page_locators_do_not_split(self):
        text = "The bias is estimated from the table (pp. 271–272) and the standard error from the text."
        self.assertEqual(len(build_wiki._split_sentences(text)), 1)

    def test_list_box_is_not_a_definition_cell(self):
        lines = [
            "For one pass through the data with current weights:",
            "",
            "1. Forward: compute and store the activations.",
            "2. Backward: compute the deltas.",
        ]
        self.assertEqual(build_wiki.definition_cell(lines), "")

    def test_cut_citation_cleans_to_complete_sentences(self):
        text = "Built to estimate the bias and the standard error. The difficulty is that the bias {{cite:efron1979}} (§5, pp. 13"
        cleaned = build_wiki.clean_snippet(text)
        self.assertNotIn("…", cleaned)
        self.assertEqual(cleaned, "Built to estimate the bias and the standard error.")


class TestGlossaryCellProblems(unittest.TestCase):
    def test_truncated_cells_are_flagged(self):
        for cell in [
            "The penalty is $2d_k$ …",
            "With …",
            "A statistic $T$ is *complete* for a family if …",
            "The categories are:",
            "Two estimators, the first consistent,",
        ]:
            self.assertTrue(build_wiki.glossary_cell_problems("definition", cell), cell)

    def test_pointer_without_the_equation_is_flagged(self):
        problems = build_wiki.glossary_cell_problems("definition", "The adjusted $R^2$ is then the following.")
        self.assertTrue(any("equation" in p for p in problems))

    def test_connective_opening_is_flagged_for_definitions_only(self):
        cell = "Therefore the estimator is unbiased."
        self.assertTrue(build_wiki.glossary_cell_problems("definition", cell))
        self.assertEqual(build_wiki.glossary_cell_problems("theorem", cell), [])

    def test_unbalanced_math_is_flagged(self):
        self.assertTrue(build_wiki.glossary_cell_problems("definition", "The mean is $\\mu."))

    def test_complete_cells_pass(self):
        for cell in [
            "The Bayesian information criterion is a criterion for model selection.",
            "A statistic $T$ is *complete* for a family if $\\E_\\theta\\{q(T)\\}=0$ for every $\\theta$ implies $q(T)=0$ almost surely.",
            "Redirects to [Mean](mean.qmd).",
        ]:
            self.assertEqual(build_wiki.glossary_cell_problems("definition", cell), [], cell)


if __name__ == "__main__":
    unittest.main()
