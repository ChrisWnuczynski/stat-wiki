"""Unit tests for programmatic names on named blocks (STA-865)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import block_a11y
import sidebar_share

SAMPLE_PAGE = """<!DOCTYPE html><html><body>
<header id="quarto-header"><nav><div class="infobox"><p>Nav ignored</p></div></nav></header>
<main id="quarto-document-content">
<header id="title-block-header"><h1 class="title">Central limit theorem</h1></header>
<div class="chapter-guide">
<p><span class="level">Intermediate</span></p>
<p><strong>What you need first.</strong> Read <a href="../notes/prob-04-joint-distributions.html">Joint distributions</a>.</p>
</div>
<div class="infobox">
<div class="infobox-title">
<p>Central limit theorem</p>
</div>
<table><tbody><tr><td>Mean</td><td>0</td></tr></tbody></table>
</div>
<section id="statement" class="level2">
<h2>Statement</h2>
<div id="thm-clt" class="theorem">
<p><span class="theorem-title"><strong>Theorem 1 (Central limit theorem)</strong></span> Let $X_1,\\ldots,X_n$ be iid.</p>
</div>
<section id="sub" class="level3">
<h3>Multivariate case</h3>
<div id="def-mclt" class="theorem definition">
<p><span class="theorem-title"><strong>Definition 1 (Standardised sum)</strong></span> Define $Z_n$.</p>
</div>
<div id="exm-exp" class="theorem example">
<p><span class="theorem-title"><strong>Example 1 (Exponential sum)</strong></span></p>
<p>Consider 25 lifetimes.</p>
</div>
</section>
</section>
</main>
</body></html>
"""


class BlockAccessibilityTests(unittest.TestCase):
    def test_named_blocks_receive_headings_and_region_labels(self) -> None:
        out = block_a11y.accessible_blocks(SAMPLE_PAGE)
        # Idempotent on a second pass.
        self.assertEqual(block_a11y.accessible_blocks(out), out)

        # Header/nav outside <main> untouched.
        self.assertIn('<nav><div class="infobox"><p>Nav ignored</p></div></nav>', out)

        # Chapter guide gains visually-hidden h2 using its existing "What you need first" text.
        self.assertIn('<div class="chapter-guide">\n<h2 class="visually-hidden">What you need first</h2>', out)

        # Infobox becomes a labelled region named by its title.
        self.assertIn('<div class="infobox" role="region" aria-label="Central limit theorem">', out)

        # Theorem under h2 becomes h3, keeping following prose in <p>.
        self.assertIn(
            '<h3 class="theorem-title block-heading"',
            out,
        )
        self.assertIn("<strong>Theorem 1 (Central limit theorem)</strong></h3>\n<p>Let $X_1,\\ldots,X_n$ be iid.</p>", out)

        # Definition and Example under h3 become h4.
        self.assertIn("<strong>Definition 1 (Standardised sum)</strong></h4>\n<p>Define $Z_n$.</p>", out)
        # Title-only paragraph does not leave behind an empty <p></p>.
        self.assertIn("<strong>Example 1 (Exponential sum)</strong></h4>\n<p>Consider 25 lifetimes.</p>", out)
        self.assertNotIn("<p></p>", out)

    def test_chapter_guide_without_what_you_need_first_falls_back_to_study_guide(self) -> None:
        html = '<main><div class="chapter-guide"><p><span class="level">Beginner</span></p></div></main>'
        out = block_a11y.accessible_blocks(html)
        self.assertIn('<h2 class="visually-hidden">Study guide</h2>', out)
        self.assertEqual(block_a11y.accessible_blocks(out), out)

    def test_site_pass_updates_html_and_skips_redirects(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            article = site / "article.html"
            redirect = site / "redirect.html"
            article.write_text(SAMPLE_PAGE, encoding="utf-8")
            redirect_html = '<html><head><title>Redirect</title></head><body><script>var redirects={};</script><main><div class="infobox"></div></main></body></html>'
            redirect.write_text(redirect_html, encoding="utf-8")
            block_a11y.main(site)
            self.assertIn('role="region" aria-label="Central limit theorem"', article.read_text(encoding="utf-8"))
            self.assertEqual(redirect.read_text(encoding="utf-8"), redirect_html)

    def test_sidebar_share_runs_block_a11y(self) -> None:
        source = Path(sidebar_share.__file__).read_text(encoding="utf-8")
        self.assertIn("block_a11y.main(site)", source)


if __name__ == "__main__":
    unittest.main()
