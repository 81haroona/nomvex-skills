"""Exercise the private grader and prompt integrity using synthetic replies."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


def run_grade(raw, folder=HERE):
    run = subprocess.run([sys.executable, "-B", str(folder / "grade.py")],
                         input=raw, capture_output=True, timeout=5)
    if run.stderr:
        raise AssertionError("Unexpected output on stderr")
    return run.returncode, json.loads(run.stdout)


class Benchmark(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(run_grade(b"E G B H C\r\n"), (0, dict(
            passed=True, score=5, total=5, misses=[])))

    def test_one_miss(self):
        self.assertEqual(run_grade(b"E G B D C"), (1, dict(
            passed=False, score=4, total=5, misses=[4])))

    def test_repeated_codes(self):
        self.assertEqual(run_grade(b"A A A A A"), (1, dict(
            passed=False, score=0, total=5, misses=[1, 2, 3, 4, 5])))

    def test_malformed_and_oversize(self):
        for raw in [b"", b"E G B H", b"E G B H C A", b"E G B H c", b"E G B H I",
                    b"E G B H C private-value", b"E G B H C\x00",
                    b"E G B H C\n" + b" " * 128]:
            with self.subTest(raw=raw):
                status, output = run_grade(raw)
                self.assertEqual(status, 2)
                self.assertFalse(output["passed"])
                self.assertIsNone(output["score"])
                self.assertNotIn("private-value", json.dumps(output))

    def test_fail_closed_on_drift(self):
        with tempfile.TemporaryDirectory() as d:
            copy = Path(d)
            for name in ("grade.py", "answers.json", "prompts.txt"):
                (copy / name).write_bytes((HERE / name).read_bytes())
            prompt = (HERE / "prompts.txt").read_text(encoding="ascii")
            (copy / "prompts.txt").write_bytes(prompt.replace("\n", "\r\n").encode())
            self.assertEqual(run_grade(b"E G B H C", copy)[0], 0)
            (copy / "prompts.txt").write_bytes((prompt + "new facts").encode())
            self.assertEqual(run_grade(b"E G B H C", copy)[0], 2)
            (copy / "prompts.txt").write_bytes(prompt.encode())
            key = json.loads((HERE / "answers.json").read_bytes())
            key["cases"].pop()
            (copy / "answers.json").write_bytes(json.dumps(key).encode())
            self.assertEqual(run_grade(b"E G B H C", copy)[0], 2)


if __name__ == "__main__":
    unittest.main()
