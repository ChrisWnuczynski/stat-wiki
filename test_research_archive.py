"""Regression checks keeping legacy scratch notes out of research/ root."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESEARCH_DIR = ROOT / "research"
ALLOWED_RESEARCH_MARKDOWN = frozenset({"PROGRESS.md", "RANKING.md", "todo.md"})
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


class ResearchArchiveTests(unittest.TestCase):
    def test_no_untracked_or_loose_markdown_files_in_research_root(self) -> None:
        found = {path.name for path in RESEARCH_DIR.glob("*.md")}
        unexpected = sorted(found - ALLOWED_RESEARCH_MARKDOWN)
        self.assertEqual(
            unexpected,
            [],
            "Loose markdown files found directly under research/: "
            f"{unexpected}. Put live article prose in research/content/, "
            "historical notes in research/archive/, or local scratch files "
            "in gitignored research/pending/.",
        )
        self.assertEqual(found, ALLOWED_RESEARCH_MARKDOWN)

    def test_legacy_depth_pass_json_files_are_archived(self) -> None:
        leftover = sorted(
            path.name
            for pattern in ("depth-baseline-*.json", "depth-pass-*.json")
            for path in RESEARCH_DIR.glob(pattern)
        )
        self.assertEqual(
            leftover,
            [],
            f"Legacy depth-pass JSON files still sit in research/: {leftover}",
        )

    def test_archive_readme_exists(self) -> None:
        readme = RESEARCH_DIR / "archive" / "README.md"
        self.assertTrue(readme.is_file(), f"Missing {readme}")
        text = readme.read_text(encoding="utf-8")
        self.assertIn("not", text.lower())
        self.assertIn("research/content/", text)

    def test_progress_markdown_links_resolve(self) -> None:
        progress = (RESEARCH_DIR / "PROGRESS.md").read_text(encoding="utf-8")
        has_articles = (ROOT / "articles").is_dir()
        missing: list[str] = []
        for target in LINK_RE.findall(progress):
            if target.startswith(("http://", "https://", "#")):
                continue
            if target.startswith("../articles/") and not has_articles:
                continue
            resolved = (RESEARCH_DIR / target).resolve()
            if not resolved.exists():
                missing.append(target)
        self.assertEqual(missing, [], f"Broken links in research/PROGRESS.md: {missing}")


if __name__ == "__main__":
    unittest.main()
