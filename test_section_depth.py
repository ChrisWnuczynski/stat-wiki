"""Unit tests for per-section depth tags pilot (STA-1015)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import section_depth

ROOT = Path(__file__).resolve().parent


def _luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i : i + 2], 16) / 255.0 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a: str, b: str) -> float:
    la, lb = _luminance(a), _luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


class SectionDepthTagTests(unittest.TestCase):
    def test_pilot_set_matches_three_exemplar_pages_and_valid_tags(self) -> None:
        self.assertEqual(
            set(section_depth.PILOT_SECTION_DEPTHS),
            {"central-limit-theorem", "kaplan-meier-estimator", "normal-distribution"},
        )
        for slug, sections in section_depth.PILOT_SECTION_DEPTHS.items():
            for anchor, tag in sections.items():
                self.assertIn(tag, section_depth.DEPTH_LABELS, (slug, anchor, tag))
        self.assertEqual(section_depth.PILOT_SECTION_DEPTHS["kaplan-meier-estimator"]["properties"], "skip-on-first-pass")
        self.assertEqual(section_depth.PILOT_SECTION_DEPTHS["kaplan-meier-estimator"]["worked-example"], "core")
        self.assertEqual(section_depth.PILOT_SECTION_DEPTHS["normal-distribution"]["properties"], "extension")
        self.assertEqual(section_depth.PILOT_SECTION_DEPTHS["normal-distribution"]["used-in"], "core")
        self.assertEqual(section_depth.PILOT_SECTION_DEPTHS["central-limit-theorem"]["generalizations"], "extension")
        self.assertEqual(section_depth.PILOT_SECTION_DEPTHS["central-limit-theorem"]["history"], "skip-on-first-pass")

    def test_apply_is_idempotent_keeps_section_order_and_ignores_non_pilot(self) -> None:
        sample = (
            "## Statement {#statement}\n\nText A.\n\n"
            "## Generalizations {#generalizations}\n\nText B.\n\n"
            "## History {#history}\n\nText C.\n"
        )
        self.assertEqual(section_depth.apply_section_depth_tags(sample, "variance"), sample)

        out = section_depth.apply_section_depth_tags(sample, "central-limit-theorem")
        self.assertEqual(section_depth.apply_section_depth_tags(out, "central-limit-theorem"), out)
        # Section order is preserved (Option B, not Option A).
        headings = re.findall(r"(?m)^## [^\n]+$", out)
        self.assertEqual(
            headings,
            ["## Statement {#statement}", "## Generalizations {#generalizations}", "## History {#history}"],
        )
        # Programmatically determinable labels (not colour alone).
        self.assertIn('<span class="visually-hidden">Section depth: </span>Core</span>', out)
        self.assertIn('<span class="visually-hidden">Section depth: </span>Extension</span>', out)
        self.assertIn('<span class="visually-hidden">Section depth: </span>Skip on first pass</span>', out)
        self.assertIn('data-section-depth="core"', out)
        self.assertIn('data-section-depth="extension"', out)
        self.assertIn('data-section-depth="skip-on-first-pass"', out)

        with_lead = (
            "In probability, the **central limit theorem** describes sums.\n\n"
            "## Statement {#statement}\n\nText A.\n"
        )
        lead_out = section_depth.apply_section_depth_tags(with_lead, "central-limit-theorem")
        self.assertTrue(
            lead_out.startswith("In probability, the **central limit theorem** describes sums.\n\n"),
            lead_out[:120],
        )

    def test_badge_colours_clear_wcag_aa_in_light_and_dark_themes(self) -> None:
        style = section_depth._SECTION_DEPTH_STYLE_BLOCK
        pairs = re.findall(r"color:(#[0-9a-fA-F]{6});background:(#[0-9a-fA-F]{6})", style)
        self.assertEqual(len(pairs), 6)
        for fg, bg in pairs:
            self.assertGreaterEqual(_contrast(fg, bg), 4.5, (fg, bg))
        self.assertIn("forced-colors:active", style)

    def test_generated_pilot_articles_have_all_declared_section_tags(self) -> None:
        articles = ROOT / "articles"
        if not articles.is_dir():
            self.skipTest("Generated wiki directories are not built yet")
        for slug, sections in section_depth.PILOT_SECTION_DEPTHS.items():
            text = (articles / f"{slug}.qmd").read_text(encoding="utf-8")
            self.assertIn('id="section-depth-styles"', text, slug)
            for anchor, tag in sections.items():
                self.assertIn(f"{{#{anchor}}}", text, (slug, anchor))
                self.assertIn(f'data-section-depth="{tag}"', text, (slug, anchor, tag))


if __name__ == "__main__":
    unittest.main()
