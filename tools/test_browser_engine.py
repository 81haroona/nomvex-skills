"""Cross-check the optional browser tools with independent Python results."""
from itertools import combinations, product
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from verdict import evaluate

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


def run_engine(expression, cases):
    script = (
        "const lab = require('./docs/engine.js');"
        "const rows = JSON.parse(require('node:fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(rows.map(row => {" + expression + "})));"
    )
    reply = subprocess.run(
        [NODE, "-e", script], cwd=ROOT, input=json.dumps(cases),
        encoding="utf-8", capture_output=True, check=True, timeout=20,
    )
    return json.loads(reply.stdout)


@unittest.skipUnless(NODE, "Node.js is needed only for browser engine tests")
class BrowserEngine(unittest.TestCase):
    def test_release_matrix(self):
        observations = ("pass", "fail", "stale", "menu", "none", "synthetic", "retry")
        cases = list(product(("live", "prior", "unconfirmed"), observations, observations))
        results = run_engine(
            "const event = lab.sample(...row);"
            "return [event,lab.verdict(lab.readJSON(JSON.stringify(event)))];", cases)
        self.assertEqual(len(results), 147)
        for key, (event, outcome) in zip(cases, results):
            with self.subTest(case=key):
                self.assertEqual(outcome, evaluate(event))
                active, a, b = key
                if active == "prior" or {"fail", "retry"}.intersection((a, b)):
                    expected = "HOLD"
                elif active == "live" and a == b == "pass":
                    expected = "SUPPORTED"
                else:
                    expected = "UNKNOWN"
                self.assertEqual(outcome["verdict"], expected)

    def test_strict_input(self):
        record = (ROOT / "examples/release.json").read_text(encoding="utf-8")
        data = json.loads(record)
        bad = [
            record[:record.index("{") + 1] + '"revis\\u0069on":"duplicate",' + record[record.index("{")+1:],
            record + " " * 131072, "[]", "null", "<script>", "{",
            json.dumps({**data, "clients": ["phone", "phone"]}),
            json.dumps({**data, "revision": "two words"}),
            json.dumps({**data, "events": data["events"] * 2}),
        ]
        for seq in ("1.0", "1e0", "true", "-1", "2147483648"):
            first = {**data["events"][0], "seq": "TEST"}
            text = json.dumps({**data, "events": [first]})
            bad.append(text.replace('"TEST"', seq))
        accepted = run_engine(
            "try { lab.verdict(lab.readJSON(row)); return true; } catch { return false; }",
            [record] + bad)
        self.assertEqual(accepted, [True] + [False] * len(bad))

    def test_all_ties_and_next_budget(self):
        choices = [(0, 0), (0, 2), (1, 4), (2, 4), (3, 5)]
        cases = [(budget, items) for items in product(choices, repeat=4) for budget in range(8)]
        answers = run_engine("return lab.solve(...row);", cases)
        self.assertEqual(len(answers), 5000)
        subsets = [s for n in range(5) for s in combinations(range(4), n)]
        for (budget, items), result in zip(cases, answers):
            scores = {s: (sum(items[i][0] for i in s), sum(items[i][1] for i in s))
                      for s in subsets}
            fits = {s: v for s, (cost, v) in scores.items() if cost <= budget}
            best = max(fits.values())
            better = [cost for cost, value in scores.values() if value > best]
            self.assertEqual(result["checked"], 16)
            self.assertEqual(result["feasible"], len(fits))
            self.assertEqual(result["top"], best)
            self.assertEqual(result["next"], min(better, default=None))
            self.assertCountEqual(
                [(tuple(r["ids"]), r["cost"], r["value"]) for r in result["best"]],
                [(s, *scores[s]) for s, v in fits.items() if v == best],
            )

    def test_planner_bounds(self):
        cases = [[0, []], [0, [[1, 2]] * 5], [-1, [[1, 1]]], [1, [[0.5, 1]]],
                 [1, [[True, 1]]], [100000, [[1, 1]]], [1, [[1, 100000]]]]
        self.assertEqual(run_engine(
            "try { lab.solve(...row); return true; } catch { return false; }", cases),
            [False] * len(cases))
