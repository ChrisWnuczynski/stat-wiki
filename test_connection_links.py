import unittest
from tools.connection_links import to_link_list


class ConnectionLinksTests(unittest.TestCase):
    def test_preserves_explicit_clause_and_deduplicates_links(self):
        source = "- [Mean](mean.qmd): Compare centres.\nFor more see [Mean again](mean.qmd) and [Variance](variance.qmd)."
        self.assertEqual(to_link_list(source, {"variance.qmd": "Quantifies dispersion."}), [
            "- [Mean](mean.qmd): Compare centres.",
            "- [Variance](variance.qmd): Quantifies dispersion.",
        ])

    def test_link_free_sections_can_be_logged_and_citations_wait_for_editor(self):
        self.assertEqual(to_link_list("No links here.", {}), [])
        self.assertIsNone(to_link_list("[Mean](mean.qmd): A historical claim.{{cite:test}} (p. 8)", {}))

    def test_six_item_limit_and_no_external_links(self):
        source = "[Outside](https://example.org): Skip.\n" + "\n".join(
            f"[Term {i}](term-{i}.qmd): One useful sentence." for i in range(8)
        )
        items = to_link_list(source, {})
        self.assertEqual(len(items), 6)
        self.assertTrue(all("example.org" not in item for item in items))
