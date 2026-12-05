"""Regression tests for the STA-206 build-level de-templating pilot."""
from __future__ import annotations

from pathlib import Path
import re
import unittest

import build_wiki
from tools.connection_links import to_link_list

ROOT = Path(__file__).resolve().parent

PILOT_SLUGS = (
    "complete-pooling-no-pooling-and-partial-pooling",
    "conditional-coefficient-posterior",
    "direct-posterior-simulation",
    "empirical-bayes",
    "error-and-residual",
    "exchangeability",
    "gaussian-linear-model",
    "grid-monte-carlo-approximation",
    "hierarchical-bayesian-model",
    "hyperparameter",
    "least-squares-decomposition",
    "likelihood-and-reference-prior",
    "marginal-hyperposterior",
    "marginal-student-posterior",
    "marginal-variance-posterior",
    "maximum-a-posteriori-estimate",
    "normal-hierarchical-shrinkage",
    "normal-inverse-gamma-conjugacy",
    "normal-inverse-gamma-prior",
    "ordinary-least-squares",
    "posterior-prediction-under-the-reference-prior",
    "posterior-predictive-target",
    "rat-tumour-data",
    "sampling-distribution-of-the-ols-estimator",
    "studentised-coefficient-pivot",
    "study-rate-full-conditional",
    "tg5-cattle-studies",
    "three-easy-confusions",
    "uniformity-depends-on-a-domain",
)

LIST_ITEM_RE = re.compile(r"^- \[([^\n\[\]]+)\]\(([^)\s]+\.qmd(?:#[\w-]+)?)\):\s+(.+)$")
ANY_LINK_RE = re.compile(r"\[([^\n\[\]]+)\]\(([^)\s]+)\)")


class DetemplatePilotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.articles_dir = ROOT / "articles"
        if not self.articles_dir.is_dir():
            self.skipTest("Generated wiki directories are not built yet")

    def test_pilot_allowlist_matches_exact_29_slugs(self) -> None:
        pilot_chapters = {"bayes-08-hierarchy", "bayes-09-linear-regression"}
        self.assertLessEqual(pilot_chapters, build_wiki.DETEMPLATE_CHAPTERS)
        matched = []
        for path in sorted(self.articles_dir.glob("*.qmd")):
            text = path.read_text(encoding="utf-8")
            sits = re.search(r"This page sits in \[[^\]]+\]\(\.\./notes/([a-z0-9-]+)\.qmd\)", text)
            if sits and sits.group(1) in pilot_chapters:
                matched.append(path.stem)
        self.assertEqual(tuple(matched), PILOT_SLUGS)
        self.assertEqual(len(PILOT_SLUGS), 29)

    def test_normal_models_rollout_keeps_question_anchor_and_solution_link(self) -> None:
        # A real home chapter, not a prerequisite link in another chapter's guide.
        article = {"box": {"chapter": Path("bayes-03-normal-models.qmd")}}
        self.assertTrue(build_wiki.is_detemplated_article(article))
        article["box"]["chapter"] = Path("sp-05-classes-and-reversibility.qmd")
        self.assertFalse(build_wiki.is_detemplated_article(article))

        slug = "normal-normal-conjugacy"
        qid = "ex-norm-mean"
        body = (self.articles_dir / f"{slug}.qmd").read_text(encoding="utf-8")
        example = body.split(f"{{#example-{qid}}}", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Question page:", example)
        self.assertIn(f"[Worked answer](../questions/{qid}.qmd#worked-answer)", example)
        self.assertNotIn('title="Worked answer"', example)
        question = (ROOT / "questions" / f"{qid}.qmd").read_text(encoding="utf-8")
        self.assertIn("{#worked-answer", question)

    def test_mcmc_rollout_links_worked_answers_without_copying_them(self) -> None:
        slugs = (
            "markov-chain",
            "metropolis-hastings-invariance",
            "metropolis-hastings-update",
            "stationarity-and-detailed-balance",
            "systematic-scan-gibbs-sampler",
            "warm-up-is-not-a-convergence-proof",
        )
        for slug in slugs:
            with self.subTest(slug=slug):
                page = (self.articles_dir / f"{slug}.qmd").read_text(encoding="utf-8")
                self.assertIn("(../notes/bayes-04-mcmc.qmd)", page)
                self.assertNotIn('title="Worked answer"', page)
                questions = build_wiki.EXAMPLES[slug]
                self.assertTrue(questions)
                for qid in questions:
                    example = page.split(f"{{#example-{qid}}}", 1)[1].split("\n### ", 1)[0]
                    self.assertIn(f"[Worked answer](../questions/{qid}.qmd#worked-answer)", example)
                    question = (ROOT / "questions" / f"{qid}.qmd").read_text(encoding="utf-8")
                    self.assertIn("{#worked-answer", question)

    def test_pilot_pages_drop_embedded_worked_answers_and_keep_anchors(self) -> None:
        removed_answers = 0
        for slug in PILOT_SLUGS:
            body = (self.articles_dir / f"{slug}.qmd").read_text(encoding="utf-8")
            self.assertNotIn('title="Worked answer"', body, slug)
            for qid in build_wiki.EXAMPLES.get(slug, []):
                removed_answers += 1
                self.assertIn(f"{{#example-{qid}}}", body, (slug, qid))
                self.assertIn(f"Question page:", body, (slug, qid))
                self.assertIn(f"[Worked answer](../questions/{qid}.qmd#worked-answer)", body, (slug, qid))
                question_page = (ROOT / "questions" / f"{qid}.qmd").read_text(encoding="utf-8")
                self.assertIn("{#worked-answer", question_page, qid)
        self.assertEqual(removed_answers, 19)

    def test_pilot_pages_replace_copied_cross_article_boxes_and_keep_anchors(self) -> None:
        replaced_properties = 0
        for slug in PILOT_SLUGS:
            body = (self.articles_dir / f"{slug}.qmd").read_text(encoding="utf-8")
            for target in build_wiki.PROPERTIES.get(slug, []):
                replaced_properties += 1
                self.assertIn(f"{{#property-{target}}}", body, (slug, target))
                # Ensure the replacement lead description is present and no boxed display equation was copied into the property block.
                section = body.split(f"{{#property-{target}}}", 1)[1]
                section = re.split(r"(?m)^#{2,3} ", section, maxsplit=1)[0]
                self.assertNotIn(r"\boxed{", section, (slug, target))
                self.assertRegex(
                    section,
                    rf"Main article: \[[^\]]+\]\({re.escape(target)}\.qmd\)",
                    (slug, target),
                )
        self.assertEqual(replaced_properties, 17)

        # Article-owned book examples point to their home articles instead of copying the full worked example body.
        for slug, exm, home_slug in (
            ("hierarchical-bayesian-model", "exm-tg5-cattle-hierarchy", "tg5-cattle-studies"),
            ("hierarchical-bayesian-model", "exm-rat-tumour-hierarchy", "rat-tumour-data"),
            ("exchangeability", "exm-rat-tumour-hierarchy", "rat-tumour-data"),
            ("hyperparameter", "exm-rat-tumour-hierarchy", "rat-tumour-data"),
        ):
            body = (self.articles_dir / f"{slug}.qmd").read_text(encoding="utf-8")
            self.assertIn(f"{{#example-{exm}}}", body, (slug, exm))
            section = body.split(f"{{#example-{exm}}}", 1)[1]
            section = re.split(r"(?m)^#{2,3} ", section, maxsplit=1)[0]
            self.assertNotIn("Worked example from [", section, (slug, exm))
            self.assertRegex(
                section,
                rf"Main article: \[[^\]]+\]\({re.escape(home_slug)}\.qmd\)",
                (slug, exm),
            )

    def test_pilot_connections_list_format_and_clause_length(self) -> None:
        # Unit check on >25-word single-sentence clause rejection vs <=25-word retention.
        long_clause = " ".join(["word"] * 26) + "."
        self.assertEqual(to_link_list(f"- [Mean](mean.qmd): {long_clause}", {}), [])
        short_then_rest = "A short five word clause. " + " ".join(["extra"] * 25) + "."
        self.assertEqual(
            to_link_list(f"- [Mean](mean.qmd): {short_then_rest}", {}),
            ["- [Mean](mean.qmd): A short five word clause."],
        )

        # Verify built pilot pages with uncited Connections.
        for slug in ("hierarchical-bayesian-model", "likelihood-and-reference-prior"):
            body = (self.articles_dir / f"{slug}.qmd").read_text(encoding="utf-8")
            self.assertIn("## Connections {#connections}", body, slug)
            conn = body.split("## Connections {#connections}", 1)[1].split("\n## ", 1)[0].strip()
            lines = [line for line in conn.splitlines() if line.strip()]
            self.assertGreaterEqual(len(lines), 1, slug)
            self.assertLessEqual(len(lines), 6, slug)
            for line in lines:
                match = LIST_ITEM_RE.match(line)
                self.assertIsNotNone(match, f"{slug}: {line}")
                clause = match.group(3)
                self.assertLessEqual(len(clause.split()), 25, f"{slug}: {clause}")
                # Exactly one internal link, at the start of the bullet.
                self.assertEqual(len(ANY_LINK_RE.findall(line)), 1, f"{slug}: {line}")

        # Link-free uncited prose Connections is omitted from the rendered page.
        confusions = (self.articles_dir / "three-easy-confusions.qmd").read_text(encoding="utf-8")
        self.assertNotIn("## Connections", confusions)

    def test_pilot_pages_preserve_check_yourself_history_and_citation_floors(self) -> None:
        # The two pre-existing single-source or 3-citation pages (exchangeability, likelihood-and-reference-prior)
        # had those exact counts on main; every other pilot page keeps >= 5 citations from >= 2 distinct sources.
        preexisting_exceptions = {"exchangeability", "likelihood-and-reference-prior"}
        for slug in PILOT_SLUGS:
            body = (self.articles_dir / f"{slug}.qmd").read_text(encoding="utf-8").split("## See also", 1)[0]
            self.assertIn("## Check yourself {#check-yourself}", body, slug)
            check = body.split("## Check yourself {#check-yourself}", 1)[1].split("\n## ", 1)[0]
            self.assertIn(check.count('collapse="true" title="Answer"'), {2, 3}, slug)

            research = (ROOT / "research" / "content" / f"{slug}.md").read_text(encoding="utf-8")
            if re.search(r"(?m)^## History\b", research) or slug in build_wiki.ARTICLE_HISTORIES:
                self.assertRegex(body, r"(?m)^## [^\n]+ \{#history\}$", slug)

            keys = re.findall(r'data-cite-key="([^"]+)"', body)
            if slug not in preexisting_exceptions:
                self.assertGreaterEqual(len(keys), 5, slug)
                self.assertGreaterEqual(len(set(keys)), 2, slug)


if __name__ == "__main__":
    unittest.main()
