"""Tests for academic bibliography records, concept-specific mappings, and site rules."""

from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import article_extras
import build_wiki
import citations
import tex_math
import research_pending
import verify_citations
import wiki_graph

ROOT = Path(__file__).resolve().parent


def _note_contains_locator(refs: str, locator: str) -> bool:
    """The note shows the locator, comparing plain-rendered maths against data-locator."""
    plain = citations.plain_attr_text(locator)
    rendered = re.sub(
        r'<span class="math (?:inline|display)">(.*?)</span>',
        lambda m: citations.plain_attr_text("$" + html.unescape(m.group(1)) + "$"),
        refs,
    )
    visible = citations.plain_attr_text(html.unescape(re.sub(r"<[^>]+>", "", rendered)))
    return plain in visible

BANNED_VISIBLE = re.compile(
    r"\bSTAT\s*\d"
    r"|\bgithub\b(?!\.io)"
    r"|\bapplied\s+practice\s+sets?\b"
    r"|\bpractice\s+sets?\b"
    r"|\bbooklets?\b"
    r"|\blecture\s+notes\b"
    r"|\bcourse\s+notes\b",
    re.I,
)


def _citations_todo(path: Path) -> dict[str, str]:
    todo: dict[str, str] = {}
    if not path.is_file():
        return todo
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("- "):
            continue
        slug, _, reason = line[2:].partition("|")
        slug, reason = slug.strip(), reason.strip()
        if slug:
            todo[slug] = reason
    return todo


class CitationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bib = json.loads((ROOT / "bibliography.json").read_text(encoding="utf-8"))
        self.works = self.bib["works"]

    def test_no_raw_citation_markers_in_generated_pages_or_search(self) -> None:
        """A copied glossary snippet must not leak markers into HTML or search."""
        for folder, patterns in (
            *((ROOT / name, ("*.qmd",)) for name in ("articles", "notes", "questions", "reference")),
            (ROOT / "_site", ("*.html", "search.json")),
        ):
            if not folder.is_dir():
                continue
            for pattern in patterns:
                for path in folder.rglob(pattern):
                    self.assertNotIn("{{cite:", path.read_text(encoding="utf-8"), str(path))

    def test_glossary_citation_renderer_emits_numbered_reference(self) -> None:
        linker = citations.PageCitationLinker(())
        row = linker.process_text("| Example | A result{{cite:gauss1809}}. |")
        self.assertNotIn("{{cite:", row)
        self.assertIn('href="#cite_note-1"', row)
        self.assertIn('id="cite_note-1"', linker.render_references_section())

    def test_adjacent_citation_semicolons_collapse_cleanly(self) -> None:
        # Basic, tight, and spaced semicolons between adjacent markers collapse.
        for sep in ("; ", ";", " ; ", ";\n"):
            with self.subTest(sep=sep):
                linker = citations.PageCitationLinker(("fisher1922", "student1908"), self.works)
                out = linker.process_text(f"Claim.{{{{cite:fisher1922}}}}{sep}{{{{cite:student1908}}}}")
                self.assertNotIn(";", out)
                self.assertRegex(out, r"Claim\.<sup\b[^>]*>.*?\[1\]</a></sup><sup\b[^>]*>.*?\[2\]</a></sup>$")

        # Locators and order are preserved across two or more adjacent citations, and round-trip.
        located = citations.PageCitationLinker(("dodge2008", "openintro2019", "gauss1809"), self.works)
        text = (
            "The denominator is the untied count.{{cite:dodge2008}} (p. 486); "
            "{{cite:openintro2019}} (§4.3, “Binomial distribution”) "
            "Three sources agree{{cite:dodge2008}} (p. 1); {{cite:openintro2019}} (p. 2); {{cite:gauss1809}} (p. 3)."
        )
        rendered = located.process_text(text)
        visible = re.sub(r"<sup\b[^>]*>.*?</sup>", lambda m: re.search(r"\[\d+\]", m.group(0)).group(0), rendered)
        self.assertEqual(
            visible,
            "The denominator is the untied count.[1][2] Three sources agree.[1][2][3]",
        )
        self.assertIn('data-locator="p. 486"', rendered)
        self.assertIn('data-locator="§4.3, “Binomial distribution”"', rendered)
        self.assertIn('data-locator="p. 3"', rendered)
        refs = located.render_references_section()
        self.assertIn("(p. 486)", refs)
        self.assertIn("(§4.3, “Binomial distribution”)", refs)
        self.assertIn("(p. 3)", refs)
        again = citations.PageCitationLinker(("dodge2008", "openintro2019", "gauss1809"), self.works)
        self.assertEqual(again.process_text(rendered), rendered)
        self.assertEqual(again.render_references_section(), refs)

        # Legitimate prose semicolons after single or non-adjacent citations stay intact.
        prose = (
            "First clause{{cite:welch1947}} (pp. 28–35); "
            "second clause{{cite:satterthwaite1946}} (pp. 110–114)."
        )
        prose_linker = citations.PageCitationLinker(("welch1947", "satterthwaite1946"), self.works)
        prose_out = prose_linker.process_text(prose)
        prose_visible = re.sub(
            r"<sup\b[^>]*>.*?</sup>",
            lambda m: re.search(r"\[\d+\]", m.group(0)).group(0),
            prose_out,
        )
        self.assertEqual(prose_visible, "First clause;[1] second clause.[2]")

    def test_clean_snippet_strips_citation_superscripts_and_markers(self) -> None:
        cases = [
            (
                '`USAccDeaths` is a monthly count, ending in December 1978.'
                '<sup id="cite_ref-1" class="cite-ref" data-cite-key="brockwell_davis1991">'
                '<a href="#cite_note-1" title="Brockwell &amp; Davis (1991)">[1]</a></sup>'
                '<sup id="cite_ref-2" class="cite-ref" data-cite-key="hyndman_athanasopoulos2021">'
                '<a href="#cite_note-2" title="Hyndman &amp; Athanasopoulos (2021)">[2]</a></sup> …',
                "`USAccDeaths` is a monthly count, ending in December 1978.",
            ),
            (
                'Claim<sup class="cite-ref">[1](#cite_note-1)</sup>'
                '<sup class="cite-ref">[2](#cite_note-2)</sup> with a [term link](variance.qmd){.term}.',
                "Claim with a term link.",
            ),
            (
                "Training data with $y_i\\in\\{-1,+1\\}$"
                "{{cite:freund_schapire1997}}{{cite:freund_schapire1995}}{{cite:hastie_esl2009}}.",
                "Training data with $y_i\\in\\{-1,+1\\}$.",
            ),
            (
                "A result {{cite:gauss1809}} (p. 12); {{cite:fisher1922}} ([§2](https://example.com), pp. 309–316).",
                "A result.",
            ),
            (
                # A snippet cut mid-citation has no complete sentence to
                # keep: since STA-969 it cleans to "" rather than being
                # marked with an ellipsis, and the glossary generator's
                # own check fails the build on an empty cell.
                "Built to estimate the bias {{cite:dodge2008}} (pp. 271–272) and the standard error {{cite:efron1979}} (§5, pp.",
                "",
            ),
            (
                "The $1$-nearest-neighbour rule predicts the label of the closest training point."
                "{{cite:cover_hart1967}} (pp. 21–22, nearest-neighbour rule).",
                "The $1$-nearest-neighbour rule predicts the label of the closest training point.",
            ),
            (
                "The negative predictive value is the probability the condition is absent given a negative test,"
                "{{cite:lindholm2022_ml}} (§4.5, p. 87, Tbl. 4.1){{cite:openintro2019}} (§3.2.7, Bayes' theorem) …",
                "The negative predictive value is the probability the condition is absent given a negative test …",
            ),
            (
                "Suppose $f$ is zero outside $[a,b]$[^note] and $|x|$ is bounded.",
                "Suppose $f$ is zero outside $[a,b]$ and $\\|x\\|$ is bounded.",
            ),
            (
                "Area is measured in m<sup>2</sup><sup class=\"cite-ref\">[1](#cite_note-1)</sup>.",
                "Area is measured in m<sup>2</sup>.",
            ),
            (
                "Area is measured in m<sup>2</sup> (square metres).",
                "Area is measured in m<sup>2</sup> (square metres).",
            ),
            (
                "A result {{cite:gauss1809}} (p. 12) (for continuous distributions) holds in m<sup>2</sup>.",
                "A result (for continuous distributions) holds in m<sup>2</sup>.",
            ),
            (
                "The sample variance<sup id=\"cite_ref-1\" class=\"cite-ref\" data-cite-key=\"openintro2019\"><a href=\"#cite_note-1\">[1]</a></sup> (in squared units) is nonnegative.",
                "The sample variance (in squared units) is nonnegative.",
            ),
            (
                "A result {{cite:gauss1809}} (p. 12) (“RSS” for short) stays intact, while {{cite:fisher1922}} (“Distribution Functions”) strips.",
                "A result (“RSS” for short) stays intact, while strips.",
            ),
            (
                "A result {{cite:gauss1809}} (assuming finite variance) preserves prose parens.",
                "A result (assuming finite variance) preserves prose parens.",
            ),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(build_wiki.clean_snippet(raw), expected)

    def test_built_glossary_snippets_contain_no_citation_superscripts(self) -> None:
        glossary = ROOT / "reference" / "glossary.qmd"
        if not glossary.is_file():
            self.skipTest("Generated glossary is not built yet")
        text = glossary.read_text(encoding="utf-8")
        self.assertNotIn('class="cite-ref"', text)
        self.assertNotIn("{{cite:", text)
        for line in text.splitlines():
            if not line.startswith("| ["):
                continue
            meaning = re.split(r"(?<!\\)\|", line)[2].strip()
            self.assertIsNone(re.search(r"\[\d+\]", meaning), line)
            self.assertIsNone(re.search(r"\((?:§|Ch\.|Thm\.|pp?\.|Glossary)\b", meaning), line)

    def test_bibliography_schema_and_provenance(self) -> None:
        errors = verify_citations.validate_schema(self.bib)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(self.works), 300)

    def test_parallel_pending_bibliography_detects_conflicts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pending = root / "research" / "pending"
            pending.mkdir(parents=True)
            work = self.works["dodge2008"]
            (pending / "first.json").write_text(json.dumps({"bibliography": {"new_key": work}}))
            merged = research_pending.merge_pending_works(root, self.works)
            self.assertEqual(merged["new_key"], work)
            (pending / "empty.json").write_text(json.dumps({"bibliography": []}))
            merged = research_pending.merge_pending_works(root, self.works)
            self.assertEqual(merged["new_key"], work)
            (pending / "second.json").write_text(json.dumps({"bibliography": {
                "new_key": {**work, "year": work["year"] + 1}
            }}))
            with self.assertRaisesRegex(ValueError, "conflicting bibliography entry new_key"):
                research_pending.merge_pending_works(root, self.works)

    def test_course_label_filter_respects_word_boundaries(self) -> None:
        for label in ("STAT3500", "stat 2003", "sources/STAT3006/notes"):
            with self.subTest(label=label):
                self.assertRegex(label, BANNED_VISIBLE)
        for title in ("SciKit-GStat 1.0", "GeoStat 2.1"):
            with self.subTest(title=title):
                self.assertNotRegex(title, BANNED_VISIBLE)

    def test_zero_banned_terms_in_bibliography_and_mappings(self) -> None:
        for rel in ("bibliography.json", "citations.py", "overview.qmd"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            match = BANNED_VISIBLE.search(text)
            self.assertIsNone(match, f"Banned term {match.group(0)!r} in {rel}" if match else "")
        for lab in sorted((ROOT / "labs").glob("*.qmd")):
            if lab.name.startswith("_"):
                continue
            text = lab.read_text(encoding="utf-8")
            match = BANNED_VISIBLE.search(text)
            self.assertIsNone(match, f"Banned term {match.group(0)!r} in {lab}" if match else "")

    def test_every_mapped_citation_key_exists(self) -> None:
        missing: list[tuple[str, str]] = []
        for k in citations.OVERVIEW_REFS:
            if k not in self.works:
                missing.append(("overview.qmd", k))
        for page, keys in citations.REFERENCE_REFS.items():
            for k in keys:
                if k not in self.works:
                    missing.append((f"reference/{page}", k))
        for page, keys in citations.LAB_REFS.items():
            for k in keys:
                if k not in self.works:
                    missing.append((f"labs/{page}", k))
        for qid, keys in citations.QUESTION_REFS.items():
            for k in keys:
                if k not in self.works:
                    missing.append((f"questions/{qid}", k))
        for fname, keys in citations.CHAPTER_REFS.items():
            self.assertTrue(keys, f"Chapter {fname} has empty citation tuple")
            for k in keys:
                if k not in self.works:
                    missing.append((f"notes/{fname}", k))
        for slugs, keys in citations.ARTICLE_GROUPS:
            self.assertTrue(slugs)
            self.assertTrue(keys)
            for k in keys:
                if k not in self.works:
                    missing.append((f"article:{slugs[0]}", k))
        for needle, keys in citations.KEYWORD_FALLBACKS:
            for k in keys:
                if k not in self.works:
                    missing.append((f"fallback:{needle}", k))
        self.assertEqual(missing, [])

    def test_all_chapters_in_parts_are_mapped_and_preserve_source_attributions(self) -> None:
        part_chapters = [fname for _, files in build_wiki.PARTS for fname, kind in files if kind == "notes"]
        self.assertEqual(len(part_chapters), 97)
        for fname in part_chapters:
            self.assertIn(fname, citations.CHAPTER_REFS, f"Unmapped chapter {fname}")
            self.assertGreaterEqual(len(citations.CHAPTER_REFS[fname]), 2, fname)

        required_chapter_pairs = [
            ("02-inference-and-counts.qmd", "bliss1935"),
            ("02-inference-and-counts.qmd", "myers_glm2010"),
            ("02-inference-and-counts.qmd", "conway_maxwell1962"),
            ("02-inference-and-counts.qmd", "shmueli2005"),
            ("02-inference-and-counts.qmd", "huang2017_cmp"),
            ("03-gamma-and-quasi.qmd", "cameron_johansson1997"),
            ("03-gamma-and-quasi.qmd", "huang_rathouz2017"),
            ("03-gamma-and-quasi.qmd", "wedderburn1974"),
            ("04-categorical-responses.qmd", "mccullagh1980"),
            ("04-categorical-responses.qmd", "yee2015"),
            ("05-comparisons-and-deviance.qmd", "bradley_terry1952"),
            ("05-comparisons-and-deviance.qmd", "mccullagh_nelder1989"),
            ("06-pit-residuals.qmd", "dunn_smyth1996"),
            ("06-smooth-means.qmd", "green_silverman1994"),
            ("06-smooth-means.qmd", "ruppert_wand_carroll2003"),
            ("07-additive-and-mixed.qmd", "hastie_tibshirani1986"),
            ("07-additive-and-mixed.qmd", "hastie_tibshirani1990"),
            ("09-marginal-models.qmd", "liang_zeger1986"),
            ("09-marginal-models.qmd", "song2007_burn"),
            ("12-time-series.qmd", "wold1938"),
            ("11-forecasting.qmd", "hyndman_khandakar2008"),
            ("bayes-04-mcmc.qmd", "metropolis1953"),
            ("bayes-04-mcmc.qmd", "hastings1970"),
            ("bayes-04-mcmc.qmd", "geman_geman1984"),
            ("bayes-04-mcmc.qmd", "gubernatis2005"),
            ("bayes-08-hierarchy.qmd", "dempster_selwyn_weeks1983"),
            ("bayes-08-hierarchy.qmd", "gelman2006"),
            ("bayes-08-hierarchy.qmd", "gelman_bda2013"),
            ("sl-05-mixtures-em.qmd", "dempster_laird_rubin1977"),
            ("sl-05-mixtures-em.qmd", "wu1983"),
            ("sl-05-mixtures-em.qmd", "mclachlan_peel2000_book"),
            ("sl-05-mixtures-em.qmd", "peel_mclachlan2000_t"),
            ("sl-06-model-selection.qmd", "akaike1974"),
            ("sl-06-model-selection.qmd", "schwarz1978"),
            ("sl-06-model-selection.qmd", "smyth2000"),
            ("sl-09-error-rates.qmd", "efron1979"),
            ("sl-09-error-rates.qmd", "cawley_talbot2010"),
            ("sl-11-nearest-neighbours.qmd", "olshen1977"),
            ("sl-11-nearest-neighbours.qmd", "devroye1978"),
            ("sl-13-ensembles.qmd", "schapire1990"),
            ("sl-13-ensembles.qmd", "freund_schapire1995"),
            ("sl-13-ensembles.qmd", "friedman_hastie_tibshirani2000"),
            ("sl-13-ensembles.qmd", "breiman2001_rf"),
            ("sl-16-networks-in-practice.qmd", "bridle1990"),
            ("sl-16-networks-in-practice.qmd", "krogh_hertz1992"),
            ("sl-16-networks-in-practice.qmd", "pomerleau1989"),
            ("sl-16-networks-in-practice.qmd", "lecun1998"),
            ("sl-17-support-vectors.qmd", "boser_guyon_vapnik1992"),
            ("sl-17-support-vectors.qmd", "cortes_vapnik1995"),
            ("sl-18-high-dimensional.qmd", "dempster1958"),
            ("sl-18-high-dimensional.qmd", "hoerl_kennard1970"),
            ("sl-18-high-dimensional.qmd", "donoho_johnstone1994"),
            ("sl-18-high-dimensional.qmd", "breiman1995_garrote"),
            ("sl-18-high-dimensional.qmd", "tibshirani1996"),
            ("sl-18-high-dimensional.qmd", "zou2006"),
            ("sl-18-high-dimensional.qmd", "benjamini_hochberg1995"),
            ("sl-18-high-dimensional.qmd", "alon1999"),
            ("sl-19-graphical-models.qmd", "lauritzen1996"),
            ("sl-19-graphical-models.qmd", "speed_kiiveri1986"),
            ("sl-19-graphical-models.qmd", "friedman_glasso2008"),
            ("sl-19-graphical-models.qmd", "foygel_drton2010"),
            ("ur-04-mixtures-and-clustering.qmd", "baek_mclachlan_flack2010"),
        ]
        for fname, key in required_chapter_pairs:
            self.assertIn(key, citations.CHAPTER_REFS[fname], f"{fname} missing {key}")

    def test_article_mappings_are_concept_specific_not_generic(self) -> None:
        counts = Counter(citations.ARTICLE_REFS.values())
        most_common_refs, top_count = counts.most_common(1)[0]
        self.assertLessEqual(
            top_count,
            10,
            f"Reference tuple {most_common_refs} reused {top_count} times; mappings must stay concept-specific",
        )
        self.assertGreaterEqual(len(counts), 120)

        specific_checks = [
            ("bayes-rule", "bayes1763"),
            ("student-t-distribution", "student1908"),
            ("wald-interval", "wilson1927"),
            ("neyman-pearson-lemma", "neyman_pearson1933"),
            ("cramer-rao-lower-bound", "rao1945"),
            ("rao-blackwell-theorem", "blackwell1947"),
            ("lehmann-scheffe-theorem", "lehmann_scheffe1950"),
            ("basu-s-theorem", "basu1955"),
            ("wilks-theorem", "wilks1938"),
            ("welch-interval", "welch1947"),
            ("metropolis-hastings-update", "hastings1970"),
            ("systematic-scan-gibbs-sampler", "geman_geman1984"),
            ("generalised-linear-model", "nelder_wedderburn1972"),
            ("quasi-likelihood", "wedderburn1974"),
            ("bradley-terry-model", "bradley_terry1952"),
            ("conway-maxwell-poisson-distribution", "conway_maxwell1962"),
            ("wold-decomposition", "wold1938"),
            ("little-s-law", "little1961"),
            ("akaike-information-criterion", "akaike1974"),
            ("bayesian-information-criterion", "schwarz1978"),
            ("em-algorithm", "dempster_laird_rubin1977"),
            ("bootstrap", "efron1979"),
            ("lasso", "tibshirani1996"),
            ("ridge-regression", "hoerl_kennard1970"),
            ("benjamini-hochberg", "benjamini_hochberg1995"),
            ("random-forest", "breiman2001_rf"),
            ("adaboost", "freund_schapire1997"),
            ("graphical-lasso", "friedman_glasso2008"),
            ("iris-data", "fisher1936"),
            ("birth-weight-data", "hosmer_lemeshow2000"),
            ("sleep-deprivation-data", "belenky2003"),
            ("heart-failure-data", "chicco_jurman2020"),
            ("alon-colon-cancer-data", "alon1999"),
        ]
        for slug, expected_key in specific_checks:
            self.assertIn(expected_key, citations.ARTICLE_REFS[slug], f"{slug} missing {expected_key}")

    def test_alias_retirement_and_unknown_article_resilience(self) -> None:
        # American spelling / plural / alias resolution
        aliased = {
            "slug": "glm",
            "term": "GLM",
            "aliases": ["generalized-linear-models.html"],
            "box": {"chapter": Path("notes/01-introduction-to-glms.qmd")},
        }
        self.assertIn("nelder_wedderburn1972", citations.citations_for_article(aliased))

        # Chapter-disambiguated slug resolution
        disambig = {
            "slug": "normal-distribution-sl-01-multivariate-normal",
            "term": "Normal distribution",
            "aliases": [],
            "box": {"chapter": Path("notes/sl-01-multivariate-normal.qmd")},
        }
        self.assertIn("siegrist2022_normal_distribution", citations.citations_for_article(disambig))

        # Brand-new future slug falls back cleanly by keyword or chapter without crashing
        future_kw = {
            "slug": "adaptive-metropolis-sampler",
            "term": "Adaptive Metropolis sampler",
            "aliases": [],
            "box": {"chapter": Path("notes/bayes-04-mcmc.qmd")},
        }
        refs_kw = citations.citations_for_article(future_kw)
        self.assertIn("metropolis1953", refs_kw)
        self.assertTrue(all(k in self.works for k in refs_kw))

        future_ch = {
            "slug": "completely-new-concept-xyz",
            "term": "Completely new concept",
            "aliases": [],
            "box": {"chapter": Path("notes/sp-08-queues.qmd")},
        }
        refs_ch = citations.citations_for_article(future_ch)
        self.assertTrue(refs_ch)
        self.assertTrue(all(k in self.works for k in refs_ch))

    def test_built_pages_carry_references_and_no_banned_labels(self) -> None:
        notes_dir = ROOT / "notes"
        articles_dir = ROOT / "articles"
        if not notes_dir.is_dir() or not articles_dir.is_dir():
            self.skipTest("Generated wiki directories are not built yet")

        # 1. All 97 PARTS chapters + 3 final-prep chapters
        part_chapters = [fname for _, files in build_wiki.PARTS for fname, kind in files if kind == "notes"]
        for fname in part_chapters + ["final-preparation.qmd", "final-bayesian.qmd", "final-applied.qmd"]:
            path = notes_dir / fname
            self.assertTrue(path.is_file(), f"Missing chapter {path}")
            text = path.read_text(encoding="utf-8")
            self.assertIn("## References {#references}", text, fname)
            self.assertRegex(text, r"https?://", fname)
            self.assertIsNone(BANNED_VISIBLE.search(text), f"Banned term in {path}")

        # 2. All unified concept articles: direct concept-specific citations and >= 150 words before References
        article_files = sorted(articles_dir.glob("*.qmd"))
        self.assertGreaterEqual(len(article_files), 700)
        for path in article_files:
            text = path.read_text(encoding="utf-8")
            self.assertIn(path.stem, citations.ARTICLE_REFS, f"Live canonical article {path.stem} missing direct citation mapping")
            self.assertIn("## References {#references}", text, path.name)
            self.assertRegex(text, r"https?://", path.name)
            self.assertIsNone(BANNED_VISIBLE.search(text), f"Banned term in {path}")
            body_before_refs = re.sub(r"\A---\n.*?\n---\n+", "", text, count=1, flags=re.S).split("## References {#references}")[0]
            body_before_refs = re.sub(r"^[ \t]*:{3,}[^\n]*$", " ", body_before_refs, flags=re.M)
            body_before_refs = re.sub(r"!?\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", r" \1 ", body_before_refs)
            body_before_refs = re.sub(r"\{[#.][^}\n]*\}|[#*|]", " ", body_before_refs)
            self.assertGreaterEqual(len(body_before_refs.split()), 150, f"Thin live article {path.name}")

        # 3. Overview, reference sheets, labs, and dataset questions
        static_and_sheets = [
            ROOT / "overview.qmd",
            ROOT / "reference" / "distributions.qmd",
            ROOT / "reference" / "formulas.qmd",
            *[ROOT / "labs" / name for name in citations.LAB_REFS],
            *[ROOT / "questions" / f"{qid}.qmd" for qid in citations.QUESTION_REFS],
        ]
        for path in static_and_sheets:
            self.assertTrue(path.is_file(), f"Missing page {path}")
            text = path.read_text(encoding="utf-8")
            self.assertIn("## References {#references}", text, str(path))
            self.assertRegex(text, r"https?://", str(path))
            self.assertIsNone(BANNED_VISIBLE.search(text), f"Banned term in {path}")

        self._assert_clickable_reference_lists(
            [notes_dir / name for name in part_chapters]
            + list(article_files)
            + static_and_sheets
        )

    def test_articles_below_three_inline_citations_are_listed(self) -> None:
        articles_dir = ROOT / "articles"
        if not articles_dir.is_dir():
            self.skipTest("Generated wiki directories are not built yet")
        todo = _citations_todo(ROOT / "citations-todo.md")
        for slug, reason in todo.items():
            self.assertTrue(reason, f"{slug} is listed without a reason")
            self.assertTrue((articles_dir / f"{slug}.qmd").is_file(), f"Unknown todo article {slug}")
        under: list[str] = []
        for path in sorted(articles_dir.glob("*.qmd")):
            text = path.read_text(encoding="utf-8")
            body = text.split("## References", 1)[0]
            if len(re.findall(r'class="cite-ref"', body)) < 3:
                under.append(path.stem)
        print(f"{len(under)} articles have fewer than 3 inline citations")
        missing = [slug for slug in under if slug not in todo]
        self.assertEqual(
            missing,
            [],
            f"{len(under)} articles have fewer than 3 inline citations; "
            f"not listed in citations-todo.md: {missing}",
        )

    def test_researched_article_citations_have_locations(self) -> None:
        articles_dir = ROOT / "articles"
        if not articles_dir.is_dir():
            self.skipTest("Generated wiki directories are not built yet")
        progress = (ROOT / "research" / "PROGRESS.md").read_text(encoding="utf-8")
        completed = int(re.search(r"Done:\s*\*\*(\d+)\*\*", progress).group(1))
        rows = re.findall(r"^\|\s*(\d+)\s*\|\s*\[[^]]+\]\(([^)]+)\)", progress, re.M)
        self.assertGreaterEqual(len(rows), completed)
        for rank, ref in rows:
            if int(rank) > completed:
                continue
            path = articles_dir / f"{Path(ref).stem}.qmd"
            body = path.read_text(encoding="utf-8").split("## See also", 1)[0]
            research_path = ROOT / "research" / "content" / f"{Path(ref).stem}.md"
            research = research_path.read_text(encoding="utf-8")
            if int(rank) >= 48:
                custom_sections = re.findall(r"(?m)^## ([^\n—]+) — ([^\n]+)$", research)
                self.assertTrue(custom_sections, f"No topic-specific section heading in {path.name}")
                for canonical, display in custom_sections:
                    shown = tex_math.convert_tex_delimiters(display.strip())
                    self.assertRegex(
                        body,
                        rf"(?m)^## {re.escape(shown)} \{{#[^}}]+\}}$",
                        f"Missing topic-specific heading in {path.name}",
                    )
                    self.assertNotIn(f"## {canonical} {{#", body,
                                     f"Generic heading remains in {path.name}")
                self.assertNotRegex(
                    research,
                    r"\{\{cite:[^}]+\}\}\s*\([^)]*(?:Abstract|publisher (?:contents|summary|record))",
                    f"Abstract or publisher listing used as article evidence in {path.name}",
                )
                self.assertNotRegex(
                    body,
                    r'<sup[^>]*class="cite-ref"[^>]*>.*?</sup>\s*\([^)]*(?:Abstract|publisher (?:contents|summary|record))',
                    f"Abstract or publisher listing passed through to {path.name}",
                )
            self.assertRegex(
                research,
                r"(?m)^## Motivating example(?: — [^\n]+)?\n",
                f"Missing Motivating example in {path.name}",
            )
            worked_heading = re.search(r"(?m)^(#{2,3}) Worked example(?: — [^\n]+)?\n", research)
            self.assertIsNotNone(worked_heading, f"Missing Worked example in {path.name}")
            worked_tail = research[worked_heading.end():]
            next_section = re.search(rf"(?m)^#{{2,{len(worked_heading.group(1))}}} ", worked_tail)
            worked = worked_tail[:next_section.start()] if next_section else worked_tail
            self.assertIn("Your turn", worked, f"Missing practice prompt in {path.name}")
            self.assertIn('collapse="true"', worked, f"Practice answer is not hidden in {path.name}")
            self.assertIn("## Check yourself {#check-yourself}", body, f"Missing self-check in {path.name}")
            check = body.split("## Check yourself {#check-yourself}", 1)[1].split("\n## ", 1)[0]
            without_links = re.sub(r"\[[^]]+\]\([^)]+\)", "", check)
            without_headings = re.sub(r"(?m)^#{1,6}[^\n]*$", "", without_links)
            self.assertRegex(without_headings, r"\b\w{3,}\b", f"Link-only self-check in {path.name}")
            question_ids = re.findall(r"(?m)^### .*\{#self-check-([^}]+)\}", check)
            # Ranks 1–217 use question-bank items. Later pages keep their own
            # hidden answers under the same heading.
            if int(rank) <= 217:
                self.assertIn(len(question_ids), {2, 3}, f"Expected 2–3 bank questions in {path.name}")
                self.assertEqual(check.count('collapse="true" title="Answer"'), len(question_ids),
                                 f"Unhidden or missing answer in {path.name}")
                for qid in question_ids:
                    self.assertIn(f"../questions/{qid}.qmd", check, f"Missing bank link in {path.name}")
            else:
                self.assertGreaterEqual(check.count('collapse="true" title="Answer"'), 2,
                                         f"Expected hidden answers in {path.name}")
            self.assertIsNone(
                # "Inherited traits", "retained draws" and an opened door are subject matter.
                re.search(
                    r"\b(?:inherited(?!\s+traits\b)|retained\s+(?:example|figure|formula|property|section|content|chapter)|"
                    r"existing\s+(?:example|figure|formula|property|section|content|chapter|diagram)|"
                    r"original definition|opened\s+(?:source|paper|pdf|book|text)|verified\s+source|"
                    r"source chapter|the example above was kept|not claiming|not (?:a )?claim(?! that a joint distribution)|"
                    r"not claimed|not proved here|copied account|question-bank(?! page)|answered bank|"
                    r"your turn point|linked chapter|collapsed proof|source examples on this page|"
                    r"the manual|the catalogue)\b|"
                    r"\bDodge\s+(?:records|states|traces|notes|writes|says|places|gives|lists)\b",
                    body, re.I,
                ),
                f"Editor-facing prose in {path.name}",
            )
            # Ranks 1–217 had every copied citation located. Ranks 218–367 still
            # include chapter excerpts whose markers were not given locators.
            if int(rank) <= 217:
                refs = path.read_text(encoding="utf-8").split("## References", 1)[-1]
                for match in re.finditer(r'<sup[^>]*class="cite-ref"[^>]*>.*?</sup>', body):
                    locator = re.search(r'data-locator="([^"]*)"', match.group(0))
                    self.assertIsNotNone(
                        locator,
                        f"Unlocated citation in {path.name} near line {body.count(chr(10), 0, match.start()) + 1}",
                    )
                    self.assertTrue(
                        _note_contains_locator(refs, html.unescape(locator.group(1))),
                        f"Locator missing from the notes in {path.name}",
                    )

    def test_no_generated_article_leaves_a_locator_after_the_citation(self) -> None:
        articles = ROOT / "articles"
        if not articles.is_dir():
            self.skipTest("Generated wiki directories are not built yet")
        bad = []
        for path in sorted(articles.glob("*.qmd")):
            if re.search(r"</sup>[ \t]*\(", path.read_text(encoding="utf-8")):
                bad.append(path.name)
        self.assertEqual(bad, [])

    def test_no_citation_inside_hidden_answer(self) -> None:
        answer = re.compile(
            r':{3,} \{\.callout-tip collapse="true" title="Answer"\}(.*?)(?=\n:{3,})',
            re.S,
        )
        hits = []
        for path in (ROOT / "research" / "content").glob("*.md"):
            for block in answer.findall(path.read_text(encoding="utf-8")):
                if "{{cite:" in block:
                    hits.append(path.stem)
                    break
        self.assertEqual(hits, [])

    def test_check_yourself_heading_is_literal(self) -> None:
        if not (ROOT / "articles").is_dir():
            self.skipTest("Generated wiki directories are not built yet")
        ranking = json.loads((ROOT / "research" / "ranking.json").read_text(encoding="utf-8"))
        bad = []
        missing = []
        for rank, row in enumerate(ranking, start=1):
            if not 68 <= rank <= 367:
                continue
            slug = row["slug"]
            text = (ROOT / "research" / "content" / f"{slug}.md").read_text(encoding="utf-8")
            for line in text.splitlines():
                if line.startswith("## Check yourself") and line.strip() != "## Check yourself":
                    bad.append(f"{slug}: {line}")
            article = (ROOT / "articles" / f"{slug}.qmd").read_text(encoding="utf-8")
            if not re.search(r"(?m)^## Check yourself \{#check-yourself\}$", article):
                missing.append(slug)
        self.assertEqual(bad, [])
        self.assertEqual(missing, [])

    def test_rank_band_does_not_cite_lecture_notes_or_slides(self) -> None:
        lecture_marks = (
            "lecture", "slides", "ocw.mit.edu", "cs229", "crash-course", "crash course",
            "ucla-biostat", "statlect",
        )
        lecture_keys = {
            key for key, work in self.works.items()
            if any(mark in " ".join((
                key, work.get("title") or "", work.get("url") or "",
                (work.get("verification") or {}).get("id") or "",
            )).lower() for mark in lecture_marks)
            and key not in {
                "pishro_nik2014", "grinstead_snell1997", "hernan_robins2020",
                "shalev_bendavid2014", "hyndman_athanasopoulos2021",
                "goodfellow_bengio_courville2016", "levin_peres2017",
            }
        }
        named = {
            "fithian2023_exp_families", "meinshausen2022_timeseries",
            "deligiannidis2022_foundations", "kulich2022_regression",
            "tokdar2018_dirichlet", "stephens2023_definetti",
            "cameron2004_asymptotic", "geyer2005_markov_chain",
            "hoff2013_bayes_estimators", "zhou2020_glm", "ng_cs229_em2006",
            "wasserman_lecture26", "wasserman705_lecture26",
            "cambridge_stats1b2016", "mit_ocw_conjugate2022",
        }
        lecture_keys |= named
        ranking = json.loads((ROOT / "research" / "ranking.json").read_text(encoding="utf-8"))
        hits = []
        for rank, row in enumerate(ranking, start=1):
            if not 68 <= rank <= 367:
                continue
            text = (ROOT / "research" / "content" / f"{row['slug']}.md").read_text(encoding="utf-8")
            used = set(re.findall(r"\{\{cite:([^}]+)\}\}", text)) & lecture_keys
            if used:
                hits.append(f"{row['slug']}: {sorted(used)}")
        self.assertEqual(hits, [])

    def test_bibliography_has_no_duplicate_verification_urls(self) -> None:
        seen: dict[str, str] = {}
        duplicates = []
        for key, work in self.works.items():
            for raw in (work.get("url"), (work.get("verification") or {}).get("id")):
                if not raw or not str(raw).startswith("http"):
                    continue
                url = str(raw).rstrip("/").lower()
                if url in seen and seen[url] != key:
                    duplicates.append(f"{seen[url]} and {key} share {url}")
                else:
                    seen.setdefault(url, key)
        self.assertEqual(duplicates, [])

    def test_replacement_lead_keeps_source_citation_locations(self) -> None:
        blocks = [(True, "lead", "Definition.{{cite:fisher1922}} (pp. 309–316) and {{cite:nist_glossary2002}} (Glossary, ‘statistic’)")]
        self.assertEqual(
            build_wiki.source_lead_citations(blocks),
            "{{cite:fisher1922}} (pp. 309–316){{cite:nist_glossary2002}} (Glossary, ‘statistic’)",
        )

    def test_completed_article_calculations_match_generated_text(self) -> None:
        if not (ROOT / "articles").is_dir():
            self.skipTest("Generated wiki directories are not built yet")
        progress = (ROOT / "research" / "PROGRESS.md").read_text(encoding="utf-8")
        completed = int(re.search(r"Done:\s*\*\*(\d+)\*\*", progress).group(1))
        scripts = re.findall(r"^\|\s*(\d+)\s*\|[^\n]*?\[check\]\(\.\./checks/([\w-]+)\.py\)", progress, re.M)
        self.assertEqual(len([rank for rank, _ in scripts if int(rank) <= completed]), completed)
        for rank, slug in scripts:
            if int(rank) > completed:
                continue
            path = ROOT / "checks" / f"{slug}.py"
            with self.subTest(slug=slug):
                self.assertTrue(path.is_file(), f"Missing check script for {slug}: {path}")
                source = path.read_text(encoding="utf-8")
                self.assertTrue(
                    '"articles"' in source or "articles/" in source,
                    f"{slug} does not inspect its generated article",
                )

    def test_every_check_script_runs_without_pending_files(self) -> None:
        scripts = sorted((ROOT / "checks").glob("*.py"))
        self.assertGreater(len(scripts), 100)
        pending_mention = re.compile(r"research/pending|research[\"']\s*/\s*[\"']pending")
        has_articles = (ROOT / "articles").is_dir()
        to_run: list[Path] = []
        for path in scripts:
            source = path.read_text(encoding="utf-8")
            with self.subTest(static=path.name):
                self.assertIsNone(pending_mention.search(source), path.name)
            if path.stem == "kyphosis-data" and not has_articles:
                continue
            to_run.append(path)

        def _run_one(path: Path) -> tuple[str, int, float, str]:
            started = time.perf_counter()
            run = subprocess.run([sys.executable, str(path)], cwd=ROOT, capture_output=True, text=True)
            elapsed = time.perf_counter() - started
            return path.name, run.returncode, elapsed, f"{run.stdout}{run.stderr}"

        workers = max(1, os.cpu_count() or 1)
        wall_start = time.perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_run_one, to_run))
        wall_elapsed = time.perf_counter() - wall_start

        slowest = sorted(results, key=lambda item: item[2], reverse=True)[:10]
        summary = ", ".join(f"{name} ({sec:.2f}s)" for name, _, sec, _ in slowest)
        print(f"\nRan {len(results)} check scripts in {wall_elapsed:.2f}s ({workers} workers); slowest: {summary}")

        for name, code, _sec, output in results:
            with self.subTest(script=name):
                self.assertEqual(code, 0, f"{name}: {output}")


def _prose_paths() -> list[Path]:
    paths = sorted((ROOT / "sources").rglob("*.qmd"))
    paths.append(ROOT / "overview.qmd")
    paths.extend(sorted(p for p in (ROOT / "labs").glob("*.qmd") if not p.name.startswith("_")))
    return paths


class InlineCitationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.works = citations.load_works()

    def test_superscripts_number_by_appearance_keep_names_and_round_trip(self) -> None:
        text = (
            "Absolute error selects a median.{{cite:lehmann_casella1998}} "
            "Gelman et al. (2013) discuss the same summaries. "
            "A later sentence returns to Lehmann and Casella (1998).\n\n"
            "```\n"
            '<sup class="cite-ref" data-cite-key="student1908">[9]</sup>\n'
            "```\n"
        )
        keys = ("wald1950", "lehmann_casella1998", "gelman_bda2013")
        linker = citations.PageCitationLinker(keys, self.works)
        out = linker.process_text(text)
        visible = re.sub(r'\stitle="[^"]*"', "", out)
        self.assertNotIn("Lehmann and Casella (1998)", visible)
        self.assertNotIn("Gelman et al. (2013)", visible)
        self.assertIn("discuss the same summaries.", visible)
        self.assertIn("returns to.", visible)
        self.assertNotIn("{{cite:", out)
        self.assertIn('data-cite-key="lehmann_casella1998"', out)
        self.assertLess(out.index('id="cite_ref-1"'), out.index('id="cite_ref-2"'))
        self.assertIn('id="cite_ref-1-2"', out)
        self.assertIn('data-cite-key="student1908">[9]</sup>', out)
        section = linker.render_references_section()
        self.assertLess(section.index("Theory of Point Estimation"), section.index("Bayesian Data Analysis"))
        self.assertLess(section.index("Bayesian Data Analysis"), section.index("Statistical Decision Functions"))
        self.assertIn('href="#cite_ref-1"', section)
        self.assertIn('href="#cite_ref-1-2"', section)
        self.assertIn("<sup>a</sup>", section)
        self.assertIn("<sup>b</sup>", section)
        self.assertIn('id="cite_note-1"', section)
        self.assertIn('class="wiki-refs"', section)
        again = citations.PageCitationLinker(keys, self.works)
        self.assertEqual(again.process_text(out), out)
        self.assertEqual(again.render_references_section(), section)

    def test_locators_leave_the_sentence_and_stay_on_the_note(self) -> None:
        text = (
            'The mean is the centre.{{cite:fisher1922}} (pp. 309–316). '
            'A glossary entry agrees.{{cite:nist_glossary2002}} (Glossary, "statistic").'
        )
        linker = citations.PageCitationLinker(("fisher1922", "nist_glossary2002"), self.works)
        out = linker.process_text(text)
        visible = re.sub(r"<sup\b[^>]*>.*?</sup>", "", out)
        self.assertNotIn("(pp. 309–316)", visible)
        self.assertNotIn("(Glossary,", visible)
        self.assertIn('data-locator="pp. 309–316"', out)
        self.assertIn('data-locator="Glossary, &quot;statistic&quot;"', out)
        self.assertLess(out.index("."), out.index("<sup"))
        section = linker.render_references_section()
        self.assertIn("(pp. 309–316)", section)
        self.assertIn("(Glossary, &quot;statistic&quot;)", section)
        self.assertIn('class="cite-locator"', section)
        again = citations.PageCitationLinker(("fisher1922", "nist_glossary2002"), self.works)
        self.assertEqual(again.process_text(out), out)

    def test_any_parenthetical_after_a_cite_is_a_locator(self) -> None:
        samples = [
            "(Fig. 1, p. 2)",
            "(Fig. 1, p. 2; exponential loss, p. 7)",
            "(eqs. 3–5)",
            "(Definition 2)",
            "(Example 4)",
            '(section "The vote")',
            "(12 March 2013)",
            "(NOT-OD-15-102)",
            "(single-page commentary)",
        ]
        text = " ".join(f"Claim.{{{{cite:schapire2013_explaining_adaboost}}}} {sample}" for sample in samples)
        linker = citations.PageCitationLinker(("schapire2013_explaining_adaboost",), self.works)
        out = linker.process_text(text)
        self.assertIsNone(re.search(r"</sup>\s*\(", out))
        for sample in samples:
            self.assertIn(html.escape(sample[1:-1], quote=True), out)
        source = (ROOT / "research" / "content" / "adaboost.md").read_text(encoding="utf-8")
        rendered = citations.PageCitationLinker(("schapire2013_explaining_adaboost",), self.works).process_text(source)
        self.assertIsNone(re.search(r"</sup>\s*\(", rendered))
        self.assertIn("Fig. 1, p. 2", rendered)

    def test_locator_maths_are_typeset_and_a_bare_note_has_one_space(self) -> None:
        located = citations.PageCitationLinker(("lehmann_casella1998",), self.works)
        out = located.process_text("The bias is of order {{cite:lehmann_casella1998}} (pooled estimate of $\\sigma^2$).")
        self.assertIn('data-locator="pooled estimate of σ²"', out)
        self.assertNotIn("$", out)
        section = located.render_references_section()
        self.assertIn('<span class="math inline">\\sigma^2</span>', section)
        self.assertNotIn("$\\sigma^2$", section)
        bare = citations.PageCitationLinker(("lehmann_casella1998",), self.works)
        bare.process_text("The claim.{{cite:lehmann_casella1998}}")
        note = bare.render_references_section()
        self.assertNotIn("</span>  ", note)
        self.assertRegex(note, r'</span> Lehmann')
        articles = ROOT / "articles"
        if articles.is_dir():
            for folder in ("articles", "notes", "questions"):
                for path in sorted((ROOT / folder).glob("*.qmd")):
                    text = path.read_text(encoding="utf-8")
                    for m in re.finditer(r'data-locator="([^"]*)"', text):
                        val = html.unescape(m.group(1))
                        self.assertNotIn("$", val, f"{path}: {val}")
                        self.assertNotIn("\\", val, f"{path}: {val}")
            for path in sorted((ROOT / "questions").glob("*.qmd")):
                text = path.read_text(encoding="utf-8")
                for m in re.finditer(r'\[[^\]]+\]\([^)\s]+\s+"([^"]*)"\)\{\.qnav\}', text):
                    self.assertNotIn("$", m.group(1), f"{path}: {m.group(1)}")
                    self.assertNotIn("\\", m.group(1), f"{path}: {m.group(1)}")

    def test_explicit_marker_follows_punctuation_and_unknown_key_fails(self) -> None:
        linker = citations.PageCitationLinker(("student1908",), self.works)
        out = linker.process_text("The $t$ interval is exact{{cite:student1908}}.")
        self.assertLess(out.index("."), out.index("<sup"))
        self.assertIn(">[1]</a></sup>", out)
        self.assertIn("$t$", out)
        missing = citations.PageCitationLinker((), self.works)
        with self.assertRaises(KeyError):
            missing.process_text("No such work.{{cite:not_a_real_key}}")

    def test_named_attribution_is_not_deleted(self) -> None:
        linker = citations.PageCitationLinker(("bliss1935",), self.works)
        out = linker.process_text("Bliss (1935) introduced the link.")
        visible = re.sub(r'\stitle="[^"]*"', "", out)
        self.assertNotIn("Bliss (1935)", visible)
        self.assertIn("introduced the link.", out)
        self.assertIn('data-cite-key="bliss1935"', out)

    def test_every_inline_author_year_and_marker_resolves(self) -> None:
        unresolved: list[str] = []
        bad_markers: list[str] = []

        def check(label: str, text: str) -> None:
            for hit in citations.scan_inline_author_years(text):
                key = citations.match_work_key(hit["surnames"], hit["is_et_al"], hit["year"], (), self.works)
                if key is None:
                    unresolved.append(f"{label}: {hit['raw']}")
            for match in citations._EXPLICIT_CITE_RE.finditer(text):
                for raw in match.group(1).split(","):
                    key = raw.strip()
                    if key not in self.works:
                        bad_markers.append(f"{label}: {key}")

        for slug, text in article_extras.NOTES.items():
            check(f"note:{slug}", text)
        for path in _prose_paths():
            check(str(path.relative_to(ROOT)), path.read_text(encoding="utf-8"))
            for match in verify_citations._PANDOC_KEY_RE.finditer(path.read_text(encoding="utf-8")):
                for part in match.group("body").split(";"):
                    key_match = re.match(r"\s*@([a-z0-9_]+)", part)
                    if key_match and key_match.group(1) not in self.works:
                        bad_markers.append(f"{path.name}: {key_match.group(1)}")
        self.assertEqual(unresolved, [])
        self.assertEqual(bad_markers, [])
        self.assertEqual(verify_citations.check_pandoc_citation_keys(ROOT, self.works), [])

    def test_overview_and_labs_render_clickable_numbers_in_reading_order(self) -> None:
        overview = (ROOT / "overview.qmd").read_text(encoding="utf-8")
        body = citations._STATIC_REF_RE.sub("", overview)
        linker = citations.PageCitationLinker(citations.OVERVIEW_REFS, self.works)
        out = linker.process_text(body)
        self.assertNotIn("{{cite:", out)
        self.assertIn('class="cite-ref"', out)
        self.assertEqual(linker.ordered_cited_keys[0], "fisher1935_doe")
        self.assertIn("hastings1970", linker.ordered_cited_keys)
        section = linker.render_references_section()
        self.assertLess(section.index('id="cite_note-1"'), section.index("Design of Experiments"))
        for lab_name, keys in citations.LAB_REFS.items():
            lab = (ROOT / "labs" / lab_name).read_text(encoding="utf-8")
            lab_body = citations._STATIC_REF_RE.sub("", lab)
            lab_linker = citations.PageCitationLinker(keys, self.works)
            rendered = lab_linker.process_text(lab_body)
            self.assertIn('class="cite-ref"', rendered, lab_name)
            self.assertNotIn("{{cite:", rendered, lab_name)
            self.assertTrue(lab_linker.ordered_cited_keys, lab_name)
            again = citations.PageCitationLinker(keys, self.works)
            self.assertEqual(again.process_text(rendered), rendered, lab_name)

    def test_posterior_median_direction_and_strobl(self) -> None:
        note = article_extras.NOTES["posterior-median"]
        self.assertIn(
            "Mass on the left pulls the action down and mass on the right pulls it up.",
            note,
        )
        self.assertNotIn("pulls the action up and mass on the right pulls it down", note)
        self.assertIn("lehmann_casella1998", citations.ARTICLE_REFS["posterior-median"])
        rendered = citations.PageCitationLinker(
            citations.ARTICLE_REFS["posterior-median"], self.works
        ).process_text(note)
        # The absolute-loss result is located in the opened author-hosted BDA3.
        self.assertNotIn('data-cite-key="lehmann_casella1998"', rendered)
        self.assertIn('data-cite-key="gelman_bda2013"', rendered)
        self.assertIn('data-locator="Ch. 4, Ex. 6(b), p. 98"', rendered)
        self.assertIn("strobl2007", citations.ARTICLE_REFS["variable-importance"])
        importance = article_extras.NOTES["variable-importance"]
        self.assertIn("Strobl, Boulesteix, Zeileis, and Hothorn, 2007", importance)
        linked = citations.PageCitationLinker(
            citations.ARTICLE_REFS["variable-importance"], self.works
        ).process_text(importance)
        visible = re.sub(r'\stitle="[^"]*"', "", linked)
        self.assertNotIn("(Breiman, 2001)", visible)
        self.assertIn('data-cite-key="breiman2001_rf"', linked)
        self.assertIn('data-cite-key="strobl2007"', linked)
        self.assertNotIn("(Strobl, Boulesteix, Zeileis, and Hothorn, 2007)", visible)

    def test_graph_text_drops_citation_markup(self) -> None:
        raw = (
            r"The median satisfies $F(m)=\tfrac12$."
            '<sup id="cite_ref-1" class="cite-ref" data-cite-key="lehmann_casella1998">'
            '<a href="#cite_note-1" title="Lehmann &amp; Casella (1998)">[1]</a></sup>'
            " {{cite:gelman_bda2013}}"
        )
        cleaned = wiki_graph.strip_markup(raw)
        self.assertNotIn("cite-ref", cleaned)
        self.assertNotIn("cite_note", cleaned)
        self.assertNotIn("{{cite:", cleaned)
        self.assertNotIn("[1]", cleaned)
        self.assertIn(r"$F(m)=\tfrac12$.", cleaned)
        self.assertNotRegex(cleaned, r"<[^>]+>")


def _assert_clickable_reference_lists(self, paths: list[Path]) -> None:
    """Every built page's superscripts, note ids, and jump-back links agree."""
    problems: list[str] = []
    sup_re = re.compile(
        r'<sup\b[^>]*\bid="(cite_ref-\d+(?:-\d+)?)"[^>]*\bdata-cite-key="([a-z0-9_]+)"[^>]*>'
        r'<a href="#(cite_note-\d+)"[^>]*>\[(\d+)\]</a></sup>'
    )
    note_re = re.compile(r'<li id="(cite_note-(\d+))">')
    back_re = re.compile(r'href="#(cite_ref-\d+(?:-\d+)?)"')
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if "{{cite:" in text:
            problems.append(f"{path.name}: raw citation marker left in the built page")
        if "## References {#references}" not in text:
            problems.append(f"{path.name}: missing references")
            continue
        sups = sup_re.findall(text)
        notes = {note_id: int(num) for note_id, num in note_re.findall(text)}
        if not sups:
            continue
        seen_numbers: list[int] = []
        ref_ids: list[str] = []
        for ref_id, _key, note_id, num_s in sups:
            num = int(num_s)
            ref_ids.append(ref_id)
            if note_id not in notes or notes[note_id] != num:
                problems.append(f"{path.name}: {ref_id} points at missing {note_id}")
            if num not in seen_numbers:
                seen_numbers.append(num)
        if seen_numbers != list(range(1, len(seen_numbers) + 1)):
            problems.append(f"{path.name}: citation numbers are not 1..k in first-appearance order")
        if text.count('class="cite-ref"') != len(sups):
            problems.append(f"{path.name}: a superscript is missing an id, key, or note link")
        back_ids = back_re.findall(text.split("## References {#references}", 1)[1])
        if sorted(back_ids) != sorted(ref_ids):
            problems.append(f"{path.name}: jump-back links do not match in-text superscripts")
    self.assertEqual(problems, [])


CitationTests._assert_clickable_reference_lists = _assert_clickable_reference_lists


if __name__ == "__main__":
    unittest.main()
