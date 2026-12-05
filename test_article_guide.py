"""Article pages get the same study guide chapters already have."""

from __future__ import annotations

import unittest

import build_wiki


class ArticleGuideTests(unittest.TestCase):
    def setUp(self) -> None:
        self._articles = dict(build_wiki.ARTICLES)
        self._titles = dict(build_wiki.PAGE_TITLES)
        self._order = dict(build_wiki._CHAPTER_ORDER)

    def tearDown(self) -> None:
        build_wiki.ARTICLES.clear()
        build_wiki.ARTICLES.update(self._articles)
        build_wiki.PAGE_TITLES.clear()
        build_wiki.PAGE_TITLES.update(self._titles)
        build_wiki._CHAPTER_ORDER.clear()
        build_wiki._CHAPTER_ORDER.update(self._order)

    def test_guide_uses_the_chapter_level_needs_and_neighbors(self) -> None:
        """The chapter rule for ordinary pages: level, needs and neighbours
        all come from the chapter that teaches the page. Distribution pages
        are the one exception — their guide follows the Probability
        distributions topic instead (DistributionGuideTests below)."""
        chapter = build_wiki.WIKI / "notes" / "prob-02-random-variables.qmd"
        earlier = build_wiki.WIKI / "notes" / "prob-01-experiments.qmd"
        build_wiki.PAGE_TITLES[chapter] = "Random variables"
        build_wiki.PAGE_TITLES[earlier] = "Experiments"
        build_wiki.ARTICLES["earlier-page"] = {
            "slug": "earlier-page",
            "term": "Earlier page",
            "path": build_wiki.WIKI / "articles" / "earlier-page.qmd",
            "box": {"chapter": chapter, "anchor": "aaa-not-in-the-chapter"},
        }
        build_wiki.ARTICLES["later-page"] = {
            "slug": "later-page",
            "term": "Later page",
            "path": build_wiki.WIKI / "articles" / "later-page.qmd",
            "box": {"chapter": chapter, "anchor": "zzz-not-in-the-chapter"},
        }
        guide = build_wiki.article_study_guide(build_wiki.ARTICLES["later-page"])
        self.assertIn("[Beginner]{.level}", guide)
        self.assertIn("**What you need first.**", guide)
        self.assertIn("Experiments", guide)
        self.assertIn("This page sits in [Random variables]", guide)
        self.assertIn("[‹ Earlier page](earlier-page.qmd){.qnav}", guide)
        self.assertNotIn("›", guide)

    def test_fundamentals_path_uses_the_previous_page(self) -> None:
        first, second = build_wiki.topic_hubs.FUNDAMENTALS_ORDER[:2]
        for slug in (first, second):
            build_wiki.ARTICLES[slug] = {
                "slug": slug,
                "term": slug.replace("-", " ").title(),
                "path": build_wiki.WIKI / "articles" / f"{slug}.qmd",
                "standalone": "Fundamentals",
            }
        guide = build_wiki.article_study_guide(build_wiki.ARTICLES[second])
        self.assertIn("[Beginner]{.level}", guide)
        self.assertIn(build_wiki.ARTICLES[first]["term"], guide)
        self.assertIn("Fundamentals", guide)
        self.assertIn("{.qnav}", guide)


class DistributionGuideTests(unittest.TestCase):
    """A distribution page's primary listing is the Probability distributions
    topic, so its guide, hatnote and navbox follow the topic — the order the
    sidebar and the bottom page navigation already use — and name the chapter
    that derives it as teaching context only."""

    def setUp(self) -> None:
        self._articles = dict(build_wiki.ARTICLES)
        self._titles = dict(build_wiki.PAGE_TITLES)
        self._order = dict(build_wiki._CHAPTER_ORDER)
        build_wiki.ARTICLES.clear()
        build_wiki._CHAPTER_ORDER.clear()

    def tearDown(self) -> None:
        build_wiki.ARTICLES.clear()
        build_wiki.ARTICLES.update(self._articles)
        build_wiki.PAGE_TITLES.clear()
        build_wiki.PAGE_TITLES.update(self._titles)
        build_wiki._CHAPTER_ORDER.clear()
        build_wiki._CHAPTER_ORDER.update(self._order)

    def _register(self, slug: str, box: dict | None = None) -> dict:
        article = {
            "slug": slug,
            "term": slug.replace("-", " ").capitalize(),
            "path": build_wiki.WIKI / "articles" / f"{slug}.qmd",
        }
        if box is not None:
            article["box"] = box
        build_wiki.ARTICLES[slug] = article
        return article

    def _register_all(self, boxed: bool = True) -> None:
        """Every distribution card and concept page as a bare article."""
        chapter = build_wiki.WIKI / "notes" / "fake-chapter.qmd"
        for _title, members in build_wiki.topic_hubs.distribution_groups(
            list(build_wiki.DISTRIBUTIONS.items())
        ):
            for slug in members:
                if slug in build_wiki.topic_hubs.DISTRIBUTION_RELATIONS:
                    continue
                box = None
                if boxed and slug != "multinomial-distribution":
                    box = {"chapter": chapter, "anchor": "not-in-the-chapter"}
                self._register(slug, box)

    def test_card_with_a_teaching_chapter_guides_by_its_group(self) -> None:
        self._register_all(boxed=False)
        chapter = build_wiki.WIKI / "notes" / "02-inference-and-counts.qmd"
        build_wiki.PAGE_TITLES[chapter] = "Standard errors, and models for counts"
        article = build_wiki.ARTICLES["negative-binomial-distribution"]
        article["term"] = "Negative binomial distribution"
        article["box"] = {"chapter": chapter, "anchor": "not-in-the-chapter"}
        build_wiki.ARTICLES["hypergeometric-distribution"]["term"] = "Hypergeometric distribution"
        build_wiki.ARTICLES["poisson-distribution"]["term"] = "Poisson distribution"
        guide = build_wiki.article_study_guide(article)
        self.assertIn(
            "This page sits in [Probability distributions](../notes/probability-distributions.qmd).",
            guide,
        )
        self.assertIn(
            "It is taught in [Standard errors, and models for counts](../notes/02-inference-and-counts.qmd).",
            guide,
        )
        # The qnav pills are the distribution-group neighbours — the same
        # pages the bottom page navigation links to.
        self.assertIn("[‹ Hypergeometric distribution](hypergeometric-distribution.qmd){.qnav}", guide)
        self.assertIn("[Poisson distribution ›](poisson-distribution.qmd){.qnav}", guide)
        self.assertNotIn("Count responses", guide)
        self.assertNotIn("Overdispersion", guide)

    def test_every_distribution_pages_sequence_is_its_group(self) -> None:
        self._register_all(boxed=True)
        groups = build_wiki.topic_hubs.distribution_groups(list(build_wiki.DISTRIBUTIONS.items()))
        slugs = list(build_wiki.DISTRIBUTIONS) + build_wiki.topic_hubs.DISTRIBUTION_CONCEPTS
        for slug in slugs:
            expected = next(members for _title, members in groups if slug in members)
            expected = [member for member in expected if member in build_wiki.ARTICLES]
            with self.subTest(slug=slug):
                self.assertEqual(build_wiki.study_sequence(slug), expected)

    def test_multinomial_sequence_is_unchanged(self) -> None:
        # Multinomial has no box: its sequence already came from its
        # distribution group, and still does.
        self._register_all(boxed=True)
        self.assertNotIn("box", build_wiki.ARTICLES["multinomial-distribution"])
        groups = build_wiki.topic_hubs.distribution_groups(list(build_wiki.DISTRIBUTIONS.items()))
        multivariate = next(members for _title, members in groups if "multinomial-distribution" in members)
        self.assertEqual(build_wiki.study_sequence("multinomial-distribution"), multivariate)

    def test_topic_cards_get_the_distribution_sheet_clause(self) -> None:
        chapter = build_wiki.WIKI / "notes" / "02-inference-and-counts.qmd"
        slugs = (
            "negative-binomial-distribution",
            "conway-maxwell-poisson-distribution",
            "inverse-gaussian-distribution",
            "lognormal-distribution",
            "cauchy-distribution",
            "pareto-distribution",
        )
        for slug in slugs:
            name = build_wiki.DISTRIBUTIONS[slug]["name"]
            article = {
                "slug": slug,
                "term": f"{name} distribution",
                "path": build_wiki.WIKI / "articles" / f"{slug}.qmd",
                "box": {
                    "kind": "topic",
                    "part": "Generalised linear models",
                    "chapter": chapter,
                    "chapter_title": "Standard errors, and models for counts",
                    "anchor": "some-anchor",
                    "lead": "",
                    "excerpts": [
                        {
                            "chapter": chapter,
                            "chapter_title": "Standard errors, and models for counts",
                            "anchor": "some-anchor",
                            "text": "Body text.",
                            "main": None,
                        }
                    ],
                },
                "card": {"name": name, "anchor": build_wiki.dist_anchor(name)},
            }
            with self.subTest(slug=slug):
                hatnote = build_wiki.topic_blocks(article)[0][2]
                self.assertIn("Also on the [distribution sheet]", hatnote)
                self.assertIn(f"#{build_wiki.dist_anchor(name)})", hatnote)

    def test_topic_page_without_a_card_gets_no_sheet_clause(self) -> None:
        chapter = build_wiki.WIKI / "notes" / "02-inference-and-counts.qmd"
        article = {
            "slug": "some-topic",
            "term": "Some topic",
            "path": build_wiki.WIKI / "articles" / "some-topic.qmd",
            "box": {
                "kind": "topic",
                "part": "Generalised linear models",
                "chapter": chapter,
                "chapter_title": "Standard errors, and models for counts",
                "anchor": "some-anchor",
                "lead": "",
                "excerpts": [
                    {
                        "chapter": chapter,
                        "chapter_title": "Standard errors, and models for counts",
                        "anchor": "some-anchor",
                        "text": "Body text.",
                        "main": None,
                    }
                ],
            },
        }
        hatnote = build_wiki.topic_blocks(article)[0][2]
        self.assertNotIn("distribution sheet", hatnote)

    def test_card_navbox_is_the_distribution_topics(self) -> None:
        self._register_all(boxed=False)
        chapter = build_wiki.WIKI / "notes" / "02-inference-and-counts.qmd"
        article = build_wiki.ARTICLES["negative-binomial-distribution"]
        article["box"] = {
            "chapter": chapter,
            "chapter_title": "Standard errors, and models for counts",
            "part": "Generalised linear models",
            "kind": "topic",
        }
        article["card"] = {"name": "Negative binomial", "anchor": "dist-negative-binomial"}
        navbox = build_wiki.render_topic_navbox(article)
        self.assertIn(
            '<span class="navbox-title"><a href="../notes/probability-distributions.html">Probability distributions</a>',
            navbox,
        )
        self.assertNotIn("Concepts in <a", navbox)
        self.assertIn(
            '<span class="navbox-part">Part: <a href="../notes/probability-distributions.html">Probability distributions</a></span>',
            navbox,
        )


if __name__ == "__main__":
    unittest.main()
