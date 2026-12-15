"""Protect the handoff decision table and the blind comparison format."""
from itertools import product
import unittest

from build_site import validate_public_text
from test_browser_engine import NODE, ROOT, run_engine


@unittest.skipUnless(NODE, "Node.js is needed only for browser engine tests")
class ContinuityTests(unittest.TestCase):
    def test_independent_inputs(self):
        receipts = dict(old="STATUS", none="STATUS", active="WAIT", matched="KEEP",
                        failed="REVIEW", conflict="BLOCK")
        scope = dict(separate="keep", changed="recheck", unclear="map")
        progress = dict(normal="owner", repeat="review", over="replan", cap="stop")
        cases = list(product(receipts, scope, progress))
        expected = [dict(job=receipts[a], prior=scope[b], route=progress[c]) for a, b, c in cases]
        self.assertEqual(len(expected), 72)
        self.assertEqual(run_engine("return lab.resume(row);", cases), expected)

    def test_malformed_handoffs_have_no_decision(self):
        cases = [None, [], "old,separate,normal", ["matched", "separate"],
                 ["old", "separate", "normal", "extra"], ["active", "unknown", "cap"],
                 ["matched", "changed", "normal "], [["old"], "separate", "normal"],
                 ["constructor", "changed", "over"]]
        self.assertEqual(run_engine(
            "try { lab.resume(row); return false; } catch { return true; }", cases),
            [True] * len(cases))

    def test_comparison_hides_answer_and_quotes_both_inputs(self):
        files = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertTrue(files)
        bodies = [f.read_text(encoding="utf-8") for f in files]
        result = run_engine(
            r"return [lab.trial('', 'x\ny', 'guard', 'lang'),"
            r"lab.trial(row, 'x\ny', 'guard', 'lang')];", bodies)
        for file, text, (bare, guided) in zip(files, bodies, result):
            with self.subTest(skill=file.parent.name):
                self.assertEqual(bare, "guard\n\nlang\n\n> x\n> y")
                self.assertIn("## Scope", guided)
                self.assertTrue(guided.startswith("guard\n\n"))
                self.assertTrue(guided.endswith("\n\nlang\n\n> x\n> y"))
                self.assertNotIn("## Example", guided)
                self.assertNotIn(text.partition("\n## Example\n")[-1].strip(), guided)

    def test_comparison_rejects_missing_example_boundary(self):
        self.assertEqual(run_engine(
            "try {lab.trial(row,'x','guard','lang');return false;}catch{return true;}",
            ["---\nname: x\n---\n## Scope\ntext", "raw, no header", 2]), [True] * 3)


class ExampleIntegrityTests(unittest.TestCase):
    def test_public_examples_reject_control_characters_and_links(self):
        for value in ["a\u202eb", "\u200b", "go to https://example.invalid", "ＨＴＴＰＳ：／／x", ""]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_public_text(value)
        validate_public_text("Vérifiez {{link}} et {user}. تحقق من الحقول.")
