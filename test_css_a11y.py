"""Regression checks for CSS and Ask widget accessibility fixes (STA-204, STA-877, STA-981, STA-1029)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STYLES = (ROOT / "styles.css").read_text(encoding="utf-8")
ASK_LOADER = (ROOT / "ask" / "widget" / "src" / "loader.ts").read_text(encoding="utf-8")
ASK_STYLES = (ROOT / "ask" / "widget" / "src" / "styles.css").read_text(encoding="utf-8")


def _luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i : i + 2], 16) / 255.0 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a: str, b: str) -> float:
    la, lb = _luminance(a), _luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


class CssAccessibilityTests(unittest.TestCase):
    def test_sta_204_reduced_motion_and_mobile_ask_launcher(self) -> None:
        self.assertRegex(
            STYLES,
            r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{[^}]*scroll-behavior:\s*auto\s*!important",
        )
        self.assertRegex(
            ASK_STYLES,
            r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{[^}]*\.ask-thinking\s*>\s*span\[aria-hidden\]\s*\{\s*animation:\s*none;",
        )
        mobile = re.search(r"@media\s*\(max-width:\s*700px\)\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}", ASK_LOADER)
        self.assertIsNotNone(mobile)
        block = mobile.group(1)
        self.assertIn("padding:14px 16px", block)
        self.assertNotIn("width:1px", block, "Mobile Ask launcher must keep its visible label")

    def test_sta_877_page_navigation_stacks_on_narrow_viewports(self) -> None:
        match = re.search(
            r"@media\s*\(max-width:\s*767px\)\s*\{([\s\S]*?)\n\}",
            STYLES[STYLES.index(".page-navigation") :],
        )
        self.assertIsNotNone(match)
        block = match.group(1)
        self.assertIn(".page-navigation", block)
        self.assertIn("flex-direction: column;", block)
        self.assertIn("max-width: 100%;", block)

    def test_sta_981_scrollbar_contrast_forced_colors_and_roadmap_scaling(self) -> None:
        light_thumb = re.search(r":root\s*\{[^}]*--scroll-thumb:\s*(#[0-9a-fA-F]{6})\s*;", STYLES)
        self.assertIsNotNone(light_thumb)
        self.assertGreaterEqual(_contrast(light_thumb.group(1), "#ffffff"), 3.0)
        self.assertGreaterEqual(_contrast(light_thumb.group(1), "#f8f9fa"), 3.0)

        forced = re.search(r"@media\s*\(forced-colors:\s*active\)\s*\{([\s\S]*?)\n\}", STYLES)
        self.assertIsNotNone(forced)
        self.assertIn(".can-scroll-x", forced.group(1))
        self.assertIn("CanvasText", forced.group(1))

        roadmap_narrow = re.search(r"@media\s*\(max-width:\s*560px\)\s*\{([\s\S]*?)\n\}", STYLES)
        self.assertIsNotNone(roadmap_narrow)
        self.assertIn(".overview-roadmap", roadmap_narrow.group(1))
        self.assertIn("min-width: 0;", roadmap_narrow.group(1))

    def test_sta_1029_form_field_border_contrast_and_qnav_wrapping(self) -> None:
        # Global --wiki-border stays faint in both themes (Option A, not Option B).
        light_root = re.search(r":root\s*\{([\s\S]*?)\n\}", STYLES).group(1)
        dark_root = re.search(r"body\.quarto-dark\s*\{([\s\S]*?)\n\}", STYLES).group(1)
        self.assertIn("--wiki-border: #a2a9b1;", light_root)
        self.assertIn("--wiki-border: #54595d;", dark_root)

        light_field = re.search(r"--wiki-field-border:\s*(#[0-9a-fA-F]{6})\s*;", light_root)
        dark_field = re.search(r"--wiki-field-border:\s*(#[0-9a-fA-F]{6})\s*;", dark_root)
        self.assertIsNotNone(light_field)
        self.assertIsNotNone(dark_field)
        self.assertGreaterEqual(_contrast(light_field.group(1), "#ffffff"), 3.0)
        self.assertGreaterEqual(_contrast(dark_field.group(1), "#101418"), 3.0)
        self.assertGreaterEqual(_contrast(dark_field.group(1), "#1b1e22"), 3.0)

        for selector in (".qfilter input", ".home-search-input", ".site-search input"):
            self.assertIn(selector, STYLES)
        self.assertIn("border: 1px solid var(--wiki-field-border);", STYLES)
        self.assertIn("border: 1px solid var(--ask-field-border);", ASK_STYLES)

        qnav_rule = re.search(r"\.hatnote a\.qnav,\s*\.chapter-guide a\.qnav\s*\{([^}]*)\}", STYLES)
        self.assertIsNotNone(qnav_rule)
        body = qnav_rule.group(1)
        self.assertNotIn("white-space: nowrap", body)
        self.assertNotIn("overflow: hidden", body)
        self.assertNotIn("text-overflow: ellipsis", body)
        self.assertIn("white-space: normal", body)


if __name__ == "__main__":
    unittest.main()
