import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.search_assets import MANIFEST, PRIMARY, patch_quarto_search, write_assets


class SearchAssetsTests(unittest.TestCase):
    def test_deferred_bodies_exclude_question_index_and_source_files(self):
        with TemporaryDirectory() as work:
            site = Path(work)
            raw = [
                dict(objectID=href, href=href, title=href, section="", text=text)
                for href, text in [
                    ("questions/index.html#bank", "large question index"),
                    ("questions/q-1.html", "actual question"),
                    ("files/source.html", "large source file"),
                    ("articles/normal.html#tails", "normal tail"),
                ]
            ]
            original = json.dumps(raw)
            (site / "search.json").write_text(original, encoding="utf-8")
            glossary = site / "search-glossary-heads.json"
            glossary.write_text(json.dumps({"articles/normal.html#tails": ["Gaussian tails"]}), encoding="utf-8")
            size, count = write_assets(site, glossary)
            headers = json.loads((site / PRIMARY).read_text(encoding="utf-8"))
            self.assertEqual([doc["href"] for doc in headers], [doc["href"] for doc in raw])
            self.assertTrue(all("text" not in doc for doc in headers))
            self.assertEqual(headers[-1]["aliases"], ["Gaussian tails"])
            shards = json.loads((site / MANIFEST).read_text(encoding="utf-8"))
            self.assertEqual(len(shards), count)
            bodies = dict(pair for shard in shards for pair in json.loads((site / shard).read_text(encoding="utf-8")))
            self.assertEqual(bodies, {"questions/q-1.html": "actual question", "articles/normal.html#tails": "normal tail"})
            self.assertLess(size, 600_000)
            self.assertEqual((site / "search.json").read_text(encoding="utf-8"), original)
            write_assets(site, glossary)
            self.assertEqual(json.loads((site / MANIFEST).read_text(encoding="utf-8")), shards)

    def test_patch_quarto_changes_only_the_index_request_and_is_idempotent(self):
        with TemporaryDirectory() as work:
            site = Path(work)
            bundle = site / "site_libs" / "quarto-search" / "quarto-search.js"
            bundle.parent.mkdir(parents=True)
            bundle.write_text('const response = await fetch(offsetURL("search.json"));\n', encoding="utf-8")
            patch_quarto_search(site)
            expected = 'const response = await fetch(offsetURL("search-primary.json"));\n'
            self.assertEqual(bundle.read_text(encoding="utf-8"), expected)
            patch_quarto_search(site)
            self.assertEqual(bundle.read_text(encoding="utf-8"), expected)
