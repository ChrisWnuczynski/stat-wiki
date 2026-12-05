import unittest
from tools.check_section_repetition import inspect, sections, values


class SectionRepetitionTests(unittest.TestCase):
    def test_fences_and_history_do_not_make_sections(self):
        text = "## Definition — title\nA useful definition.\n```md\n## Fake\n```\n## History\nIgnored.\n## Examples\nAn example."
        self.assertEqual(sections(text), {"Definition": "A useful definition.", "Examples": "An example."})

    def test_long_verbatim_repeat_is_detected(self):
        body = "The sampling design holds all variance parameters fixed while a fresh population of independent observations is sampled in each experiment."
        pairs = inspect(f"## Definition\n{body}\n## Interpretation\n{body}")
        self.assertEqual([(p.kind, p.containment) for p in pairs], [("repeat", 1.0)])

    def test_repeated_example_values_warn_without_repeated_prose(self):
        report = inspect("## Worked example\nValues 7.2, 11.4, 14.1 and 19.6.\n## Interpretation\nThe entries are 19.6 and 7.2 with 11.4, then 14.1.")
        self.assertEqual([(p.kind, p.shared) for p in report], [("numbers", 4)])
        self.assertFalse(values("Values 0, 1, 5, 100, 0.5 in 2026.{{cite:test}} (pp. 11–15)"))
