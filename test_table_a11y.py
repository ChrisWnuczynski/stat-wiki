"""Captions, column scope, and row headers on generated tables."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import table_a11y


PAGE = """<!DOCTYPE html><html><body>
<header id="quarto-header"><nav>
<table><tr><td>Menu</td><td>Link</td></tr></table>
</nav></header>
<main id="quarto-document-content">
<h2>Estimates</h2>
<table class="caption-top table">
<thead>
<tr class="header">
<th style="text-align: right;">Event time</th>
<th style="text-align: right;">At risk</th>
</tr>
</thead>
<tbody>
<tr class="odd">
<td style="text-align: right;">2</td>
<td style="text-align: right;">8</td>
</tr>
<tr class="even">
<td style="text-align: right;">3</td>
<td style="text-align: right;"><span class="math inline">\\mu</span></td>
</tr>
</tbody>
</table>
<div class="infobox">
<div class="infobox-title">
<p>Normal distribution</p>
</div>
<table class="caption-top table">
<thead>
<tr class="header">
<th style="text-align: left;">Fact</th>
<th style="text-align: left;">Value</th>
</tr>
</thead>
<tbody>
<tr class="odd">
<td style="text-align: left;">Mean</td>
<td style="text-align: left;"><span class="math inline">\\mu</span></td>
</tr>
</tbody>
</table>
</div>
<table role="presentation"><tr><td>Only</td></tr></table>
<table><caption>Author caption</caption><tbody>
<tr><td>Kept</td><td>1</td></tr>
</tbody></table>
</main>
</body></html>
"""


class TableAccessibilityTests(unittest.TestCase):
    def test_content_tables_gain_captions_scope_and_row_headers(self) -> None:
        fixed = table_a11y.accessible_tables(PAGE)
        self.assertEqual(table_a11y.accessible_tables(fixed), fixed)
        self.assertIn('<th style="text-align: right;" scope="col">Event time</th>', fixed)
        self.assertIn('<th style="text-align: right;" scope="col">At risk</th>', fixed)
        # The first number is a measurement, not a row label.
        self.assertIn('<td style="text-align: right;">2</td>', fixed)
        self.assertNotIn('scope="row">2<', fixed)
        self.assertIn('<td style="text-align: right;"><span class="math inline">\\mu</span></td>', fixed)
        self.assertIn('<caption class="a11y-caption">Estimates: Event time, At risk</caption>', fixed)
        self.assertIn('<caption class="a11y-caption">Normal distribution</caption>', fixed)
        self.assertNotIn("Fact, Value", fixed)
        self.assertIn('<th style="text-align: left;" scope="row">Mean</th>', fixed)
        self.assertIn('<th style="text-align: left;" scope="col">Fact</th>', fixed)
        # The navigation table and a presentation table are not data tables.
        self.assertIn("<nav>\n<table><tr><td>Menu</td><td>Link</td></tr></table>", fixed)
        self.assertIn('<table role="presentation"><tr><td>Only</td></tr></table>', fixed)
        self.assertEqual(fixed.count("<caption>Author caption</caption>"), 1)
        self.assertIn("<td>Kept</td>", fixed)
        self.assertNotIn('scope="col" scope="col"', fixed)
        self.assertNotIn('scope="row" scope="row"', fixed)

    def test_numeric_body_cells_stay_data_and_grouped_headers_are_left_alone(self) -> None:
        page = """<main id="quarto-document-content">
<h2>Residuals</h2>
<table>
<thead><tr><th>Residual A</th><th>Residual B</th></tr></thead>
<tbody><tr><td>3</td><td>8</td></tr></tbody>
</table>
<table>
<thead>
<tr><th colspan="2">Residuals</th></tr>
<tr><th>A</th><th>B</th></tr>
</thead>
<tbody><tr><td>3</td><td>8</td></tr></tbody>
</table>
<table>
<thead><tr><th scope="colgroup" colspan="2">Already named</th></tr></thead>
<tbody><tr><td>1</td><td>2</td></tr></tbody>
</table>
</main>"""
        fixed = table_a11y.accessible_tables(page)
        self.assertIn("<th>Residual A</th>", fixed.replace(' scope="col"', ""))
        self.assertIn('<th scope="col">Residual A</th>', fixed)
        self.assertIn("<td>3</td>", fixed)
        self.assertIn("<td>8</td>", fixed)
        self.assertNotIn('scope="row"', fixed)
        grouped = fixed.split("<table>", 2)[2]
        self.assertIn('<th colspan="2">Residuals</th>', grouped)
        self.assertIn("<th>A</th>", grouped)
        self.assertNotIn("scope=", grouped.split("</table>", 1)[0])
        self.assertIn('<th scope="colgroup" colspan="2">Already named</th>', fixed)
        self.assertNotIn('scope="col" colspan="2">Already named', fixed)

    def test_a_break_inside_a_heading_still_names_the_table(self) -> None:
        page = """<main id="quarto-document-content">
<h2>Results<br>by model</h2>
<table><thead><tr><th>A</th><th>B</th></tr></thead>
<tbody><tr><td>1</td><td>2</td></tr></tbody></table>
<h2>Results<br/>by picture <img alt="of the fit"></h2>
<table><thead><tr><th>C</th><th>D</th></tr></thead>
<tbody><tr><td>4</td><td>5</td></tr></tbody></table>
</main>"""
        fixed = table_a11y.accessible_tables(page)
        self.assertIn('<caption class="a11y-caption">Results by model: A, B</caption>', fixed)
        self.assertIn("Results by picture of the fit: C, D", fixed)
        self.assertNotIn("Resultsby model", fixed)


MATH_NAMES = r"""<!DOCTYPE html><html><body><main>
<h2>Risk sets <span class="math inline">\(n_{Aj}\)</span>
<span class="math inline">\(n_{Cj}\)</span> by month</h2>
<table id="risk"><thead><tr>
<th>Month</th><th>Group A <span class="math inline">\(n_{Aj}\)</span></th>
<th>Group C <span class="math inline">\(n_{Cj}\)</span></th>
</tr></thead><tbody><tr><td>1</td><td><span class="math inline">\(n_{Aj}=8\)</span></td>
<td>9</td></tr></tbody></table>
<h2><span class="math inline">\(\widehat{S}(t)\)</span></h2>
<table id="headers"><thead><tr><th>Event time</th><th>Survival probability</th></tr></thead>
<tbody><tr><td>1</td><td>0.9</td></tr></tbody></table>
<h2>Two small groups, month by month</h2>
<table id="formulas"><thead><tr><th><span class="math inline">\(n_{Aj}\)</span></th>
<th><span class="math inline">\(n_{Cj}\)</span></th></tr></thead>
<tbody><tr><td>8</td><td>9</td></tr></tbody></table>
<table id="authored"><caption id="author-caption"><em>Authored risk comparison</em></caption>
<thead><tr><th scope="col">Group</th><th scope="col">Count</th></tr></thead>
<tbody><tr><th scope="row">A</th><td>8</td></tr></tbody></table>
<table id="labelled" aria-label="Study participants"><thead><tr><th>Group</th></tr></thead>
<tbody><tr><td>A</td></tr></tbody></table>
</main></body></html>"""


class CaptionProseTests(unittest.TestCase):
    def test_heading_and_cell_formulas_leave_useful_prose(self) -> None:
        fixed = table_a11y.accessible_tables(MATH_NAMES)
        captions = re.findall(r'<caption class="a11y-caption">(.*?)</caption>', fixed)
        self.assertEqual(captions[:3], [
            "Risk sets by month: Month, Group A, Group C",
            "Event time, Survival probability",
            "Two small groups, month by month",
        ])
        for caption in captions:
            self.assertNotRegex(caption, r"[\\{}_^]")
            self.assertNotIn("Data table", caption)
        # Removing TeX from the name must not remove it from the original maths.
        self.assertEqual(fixed.count('class="math inline"'), MATH_NAMES.count('class="math inline"'))
        self.assertEqual(fixed.count(r"n_{Aj}"), MATH_NAMES.count(r"n_{Aj}"))
        self.assertEqual(table_a11y.accessible_tables(fixed), fixed)

    def test_authored_caption_and_scopes_are_unchanged(self) -> None:
        table = re.search(r'<table id="authored">.*?</table>', MATH_NAMES, re.S).group()
        self.assertEqual(table_a11y.accessible_tables(table), table)
        # Author-provided maths is also left for the normal rendering pipeline.
        authored = table.replace("Authored risk comparison", r'<span class="math inline">\(n_{Aj}\)</span>')
        self.assertEqual(table_a11y.accessible_tables(authored), authored)

    def test_rendered_math_hidden_content_entities_and_image_alt(self) -> None:
        page = r"""<main><h2>Rates &lt; 2 &amp; fits<br/>
<span class="math inline"><span class="katex"><span class="katex-mathml">
<math><semantics><mi>n</mi><annotation encoding="application/x-tex">n_{Aj}</annotation>
</semantics></math></span><span class="katex-html" aria-hidden="true">nAj</span></span></span>
<img alt="by group"/><a aria-hidden="true">Anchor</a></h2>
<table><thead><tr><th>Count<math><mi>n</mi></math></th>
<th><span class="math-example">ordinary text</span></th></tr></thead>
<tbody><tr><td>1</td><td>2</td></tr></tbody></table></main>"""
        fixed = table_a11y.accessible_tables(page)
        self.assertIn('Rates &lt; 2 &amp; fits by group: Count, ordinary text</caption>', fixed)
        self.assertEqual(fixed.count("<math>"), 2)
        self.assertIn('encoding="application/x-tex">n_{Aj}</annotation>', fixed)

    def test_formula_is_removed_before_name_length_limit(self) -> None:
        prose = "Observed survival by treatment group " * 7
        page = (f'<main><h2>{prose}<span class="math inline">' + r'\(n_{Aj}\)' +
                '</span></h2><table><thead><tr><th>Time</th></tr></thead>'
                '<tbody><tr><td>1</td></tr></tbody></table></main>')
        fixed = table_a11y.accessible_tables(page)
        caption = re.search(r'<caption class="a11y-caption">(.*?)</caption>', fixed).group(1)
        self.assertLessEqual(len(caption), 180)
        self.assertEqual(caption, prose[:179].rstrip() + "…")
        self.assertNotRegex(caption, r"[\\{}_^]")

    def test_parenthesised_and_bracketed_formulas_leave_no_empty_shells(self) -> None:
        from tools.visual_check import maths_findings

        page = (
            r'<main><h2>Threshold choice and prevalence dependence</h2>'
            r'<table><thead><tr>'
            r'<th>Cutoff <span class="math inline">\(c\)</span> (<span class="math inline">\(\text{ng/L}\)</span>)</th>'
            r'<th>Accuracy (<span class="math inline">\(\pi = 0.50\)</span>)</th>'
            r'<th>Accuracy (<span class="math inline">\(\pi = 0.05\)</span>)</th>'
            r'<th><span class="math inline">\(\mathrm{PPV}\)</span> (<span class="math inline">\(\pi = 0.05\)</span>)</th>'
            r'<th>Interval [<span class="math inline">\(a\)</span>, <span class="math inline">\(b\)</span>]</th>'
            r'<th>Accuracy (balanced, <span class="math inline">\(\pi = 0.50\)</span>, <span class="math inline">\(c = 30\)</span>)</th>'
            r'<th>Rate (ng/L)</th>'
            r'</tr></thead><tbody><tr><td>50</td><td>0.74</td><td>0.96</td><td>0.57</td>'
            r'<td>0.1</td><td>0.74</td><td>1.2</td></tr></tbody></table></main>'
        )
        fixed = table_a11y.accessible_tables(page)
        caption = re.search(r'<caption class="a11y-caption">(.*?)</caption>', fixed).group(1)
        self.assertEqual(
            caption,
            "Threshold choice and prevalence dependence: Cutoff, Accuracy, Interval, Accuracy (balanced), Rate (ng/L)",
        )
        self.assertEqual(maths_findings(fixed), ([], []))


# Opt in where Chromium is installed; ordinary static unit tests need no browser.
# STATWIKI_VISUAL_BROWSER_TESTS=1 python -m unittest test_table_a11y -v
@unittest.skipUnless(os.environ.get("STATWIKI_VISUAL_BROWSER_TESTS") == "1",
                     "set STATWIKI_VISUAL_BROWSER_TESTS=1 to run Chromium fixtures")
class TableNameBrowserTests(unittest.TestCase):
    """Real computed names with the site's clipping CSS and build-time KaTeX."""

    @classmethod
    def setUpClass(cls) -> None:
        from playwright.sync_api import sync_playwright

        cls.root = Path(__file__).resolve().parent
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.site = Path(cls.tmp.name)
        css = (cls.root / "styles.css").read_text(encoding="utf-8")
        css += (cls.root / "katex/katex.min.css").read_text(encoding="utf-8")
        cls.source = MATH_NAMES.replace("<body>", f"<head><style>{css}</style></head><body>")
        for name, html in (("baseline", cls.source),
                           ("fixed", table_a11y.accessible_tables(cls.source))):
            (cls.site / f"{name}.html").write_text(html, encoding="utf-8")
        subprocess.run(["node", str(cls.root / "tools/prerender_math.mjs"),
                        "--site", str(cls.site)], cwd=cls.root, check=True,
                       capture_output=True, text=True)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def test_computed_names_and_clipping_with_and_without_javascript(self) -> None:
        for javascript in (True, False):
            with self.subTest(javascript=javascript):
                context = self.browser.new_context(java_script_enabled=javascript)
                self.addCleanup(context.close)
                page = context.new_page()
                page.goto((self.site / "fixed.html").as_uri())
                session = context.new_cdp_session(page)
                tree = session.send("Accessibility.getFullAXTree")["nodes"]
                names = [n.get("name", {}).get("value") for n in tree
                         if n.get("role", {}).get("value") == "table"]
                self.assertEqual(names, [
                    "Risk sets by month: Month, Group A, Group C",
                    "Event time, Survival probability", "Two small groups, month by month",
                    "Authored risk comparison", "Study participants",
                ])
                caption = page.locator("#risk caption")
                self.assertEqual(caption.evaluate("el => getComputedStyle(el).clip"),
                                 "rect(0px, 0px, 0px, 0px)")
                self.assertEqual(caption.bounding_box()["width"], 1)
                self.assertEqual(caption.bounding_box()["height"], 1)
                self.assertGreater(page.locator("#risk").bounding_box()["height"], 1)
                self.assertEqual(page.locator(".katex-error").count(), 0)
                self.assertTrue(any(n.get("role", {}).get("value") == "MathMLMath" for n in tree))

    def test_visible_and_assistive_cell_math_is_preserved(self) -> None:
        context = self.browser.new_context()
        self.addCleanup(context.close)
        page = context.new_page()
        contents = []
        for name in ("baseline", "fixed"):
            page.goto((self.site / f"{name}.html").as_uri())
            contents.append(page.locator("th .math, td .math").evaluate_all(
                "els => els.map(el => ({html: el.innerHTML, "
                "visible: el.querySelector('.katex-html').textContent, "
                "mathml: el.querySelector('math').outerHTML}))"))
            self.assertEqual(page.locator(".katex-error").count(), 0)
            # The visual KaTeX copy is hidden from AT; MathML remains exposed.
            self.assertEqual(page.locator('.katex-html:not([aria-hidden="true"])').count(), 0)
            self.assertEqual(page.locator('math[aria-hidden="true"]').count(), 0)
        self.assertEqual(contents[0], contents[1])
        self.assertEqual(len(contents[1]), 5)


if __name__ == "__main__":
    unittest.main()
