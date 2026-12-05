"""Chapter reading order and one autolink pass across a split chapter."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import build_wiki


class ChapterOpeningTests(unittest.TestCase):
    def test_a_heading_stays_under_the_infobox(self) -> None:
        prose = "## What is random?\n\nStatistical inference is not exhausted by two schools.\n"
        before, after = build_wiki.chapter_prose_around_infobox(prose)
        self.assertEqual(before, "")
        self.assertTrue(after.startswith("## What is random?"))

    def test_an_opening_paragraph_stays_before_the_infobox(self) -> None:
        prose = "A random variable is a numerical summary.\n\n## Random variables\n\nThe rest.\n"
        before, after = build_wiki.chapter_prose_around_infobox(prose)
        self.assertIn("A random variable is a numerical summary.", before)
        self.assertNotIn("## Random variables", before)
        self.assertTrue(after.startswith("## Random variables"))

    def test_a_leading_callout_stays_above_a_heading(self) -> None:
        prose = "::: {.callout}\nNote.\n:::\n\n## Heading\n\nParagraph.\n"
        before, after = build_wiki.chapter_prose_around_infobox(prose)
        self.assertIn(":::", before)
        self.assertNotIn("## Heading", before)
        self.assertTrue(after.startswith("## Heading"))


class SharedAutolinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.saved = list(build_wiki._COMPILED)
        article = Path("articles/linear-predictor.qmd")
        section = Path("articles/three-components-of-a-glm.qmd")
        home = Path("notes/elsewhere.qmd")
        pattern = re.compile(r"(?<![\w–-])(?:linear predictors?)(?![\w–-])", re.I)
        build_wiki._COMPILED[:] = [
            (pattern, None, article, "", None, home, set()),
            (pattern, None, section, "", None, home, set()),
        ]
        self.page = Path("notes/01-introduction-to-glms.qmd")

    def tearDown(self) -> None:
        build_wiki._COMPILED[:] = self.saved

    def test_split_prose_links_each_term_once_and_keeps_the_second_target(self) -> None:
        opening = "A first model keeps a linear predictor in the opening.\n\n"
        remainder = "Later the linear predictor is the systematic part.\n"
        linked: set = set()
        first = build_wiki.autolink(opening, self.page, "Generalised linear models", linked)
        second = build_wiki.autolink(remainder, self.page, "Generalised linear models", linked)
        combined = first + second
        self.assertEqual(combined.count("articles/linear-predictor.qmd"), 1)
        self.assertIn("articles/three-components-of-a-glm.qmd", second)
        self.assertNotIn("articles/linear-predictor.qmd", second)
        # A fresh set on the second block would point that mention at the article.
        repeated = build_wiki.autolink(remainder, self.page, "Generalised linear models")
        self.assertIn("articles/linear-predictor.qmd", repeated)


class FastAutolinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.saved = list(build_wiki._COMPILED)

    def tearDown(self) -> None:
        build_wiki._COMPILED[:] = self.saved

    def test_extract_alt_prefixes_handles_groups_optionals_and_fallbacks(self) -> None:
        self.assertEqual(build_wiki._extract_alt_prefixes(r"Gaussian"), ["gaussian"])
        self.assertEqual(build_wiki._extract_alt_prefixes(r"neighbou?rs?"), ["neighbo"])
        self.assertEqual(
            build_wiki._extract_alt_prefixes(r"(?:weak(?:ly)?|strict(?:ly)?|second-order) stationar(?:y|ity)"),
            ["weak", "strict", "second"],
        )
        self.assertIsNone(build_wiki._extract_alt_prefixes(r"(?:stationary )?independent increments"))
        self.assertIsNone(build_wiki._extract_alt_prefixes(r"p-values?"))
        self.assertIsNone(build_wiki._extract_alt_prefixes(r"\.632 estimator"))

    def test_indexed_autolink_matches_bruteforce_and_tracks_compiled_changes(self) -> None:
        def make_entry(pattern: str, slug_: str, scope=None):
            words = build_wiki.split_alternatives(pattern)
            acro = "|".join(w for w in words if build_wiki.ACRONYMS.match(w))
            rest = "|".join(w for w in words if not build_wiki.ACRONYMS.match(w))
            loose = re.compile(rf"(?<![\w–-])(?:{rest})(?![\w–-])", re.I) if rest else None
            strict = re.compile(rf"(?<![\w–-])(?:{acro})(?![\w–-])") if acro else None
            return (loose, strict, Path(f"articles/{slug_}.qmd"), "", scope, Path("notes/home.qmd"), set())

        build_wiki._COMPILED[:] = [
            make_entry(r"Beta–Binomial distributions?", "beta-binomial"),
            make_entry(r"binomial distributions?", "binomial"),
            make_entry(r"MAP|maximum a posteriori", "map"),
            make_entry(r"p-values?", "p-value"),
            make_entry(r"Cramér(?:'s)? V", "cramers-v"),
            make_entry(r"(?:weak(?:ly)?|strict(?:ly)?) stationar(?:y|ity)", "stationarity"),
        ]
        prose = (
            "A map is not MAP, and a Beta–Binomial distribution differs from a binomial distribution.\n\n"
            "Check the p-value, Cramér's V, and strict stationarity, but leave `$MAP$` and `p-value` alone.\n"
        )
        page = Path("notes/other.qmd")
        got = build_wiki.autolink(prose, page, None)
        self.assertIn("A map is not [MAP](../articles/map.qmd){.term}", got)
        self.assertIn("[Beta–Binomial distribution](../articles/beta-binomial.qmd){.term}", got)
        self.assertIn("[binomial distribution](../articles/binomial.qmd){.term}", got)
        self.assertIn("[p-value](../articles/p-value.qmd){.term}", got)
        self.assertIn("[Cramér's V](../articles/cramers-v.qmd){.term}", got)
        self.assertIn("[strict stationarity](../articles/stationarity.qmd){.term}", got)
        self.assertIn("`$MAP$`", got)
        self.assertIn("`p-value`", got)

        # Mutating _COMPILED directly must invalidate the cached prefix index.
        build_wiki._COMPILED[:] = [make_entry(r"variance", "variance")]
        got2 = build_wiki.autolink("Variance is finite.", page, None)
        self.assertIn("[Variance](../articles/variance.qmd){.term}", got2)

    def test_article_home_and_str_cache_match(self) -> None:
        chap_a = Path("notes/a.qmd")
        chap_b = Path("notes/b.qmd")
        art = {"slug": "test-cache-slug", "box": {"chapter": chap_a}}
        self.assertEqual(build_wiki.article_home(art), chap_a)
        self.assertEqual(build_wiki.article_home_str(art), str(chap_a))
        art["box"] = {"chapter": chap_b}
        self.assertEqual(build_wiki.article_home(art), chap_b)
        self.assertEqual(build_wiki.article_home_str(art), str(chap_b))
