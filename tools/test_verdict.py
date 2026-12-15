"""Regression checks for the optional, offline release evidence parser."""
import json
import unittest
from pathlib import Path
from verdict import LIMIT, evaluate, parse

ROOT = Path(__file__).resolve().parents[1]


def activate(seq=1, revision="r1", env="prod"):
    return dict(seq=seq, kind="activate", revision=revision, environment=env)


def seen(seq=2, client="web", result="pass", action="save", revision="r1", env="prod", basis="direct"):
    return dict(seq=seq, kind="observe", basis=basis, client=client, action=action, revision=revision,
                environment=env, result=result)


def record(*events, **kw):
    data = dict(revision="r1", environment="prod", action="save", clients=["web"], events=list(events))
    data.update(kw)
    return data


class VerdictTests(unittest.TestCase):
    def test_example(self):
        actual = parse((ROOT / "examples/release.json").read_bytes())
        self.assertEqual(actual, {"verdict": "UNKNOWN", "reason": "observation-missing",
                                  "activation": 2, "limited": [], "missing": ["mobile"], "failures": [],
                                  "observations": {"desktop": [3], "mobile": []}})

    def test_complete(self):
        answer = evaluate(record(activate(), seen(), seen(3, "app"), clients=["app", "web"]))
        self.assertEqual(answer["verdict"], "SUPPORTED")
        self.assertEqual(answer["observations"], {"web": [2], "app": [3]})

    def test_build_and_test_only(self):
        a, b = activate(), activate(2)
        a["kind"], b["kind"] = "build", "test"
        self.assertEqual(evaluate(record(a, b))["verdict"], "UNKNOWN")

    def test_stale_client(self):
        answer = evaluate(record(activate(), seen(basis="stale")))
        self.assertEqual((answer["verdict"], answer["limited"]), ("UNKNOWN", [2]))

    def test_synthetic(self):
        self.assertEqual(evaluate(record(activate(), seen(basis="synthetic")))["verdict"], "UNKNOWN")

    def test_incomplete(self):
        self.assertEqual(evaluate(record(activate(), seen(basis="incomplete")))["verdict"], "UNKNOWN")

    def test_missing_basis(self):
        observation = seen()
        del observation["basis"]
        with self.assertRaises(ValueError):
            evaluate(record(activate(), observation))

    def test_partial(self):
        self.assertEqual(evaluate(record(activate(), seen(), clients=["web", "app"]))["missing"], ["app"])

    def test_no_deployment(self):
        self.assertEqual(evaluate(record(seen()))["verdict"], "UNKNOWN")

    def test_wrong_action(self):
        self.assertEqual(evaluate(record(activate(), seen(action="open")))["verdict"], "UNKNOWN")

    def test_wrong_environment(self):
        self.assertEqual(evaluate(record(activate(), seen(env="test")))["verdict"], "UNKNOWN")

    def test_wrong_client(self):
        self.assertEqual(evaluate(record(activate(), seen(client="tv")))["verdict"], "UNKNOWN")

    def test_mismatched_revision(self):
        self.assertEqual(evaluate(record(activate(), seen(revision="r10")))["verdict"], "UNKNOWN")

    def test_rollback(self):
        answer = evaluate(record(activate(), seen(), activate(3, "r0")))
        self.assertEqual(answer["verdict"], "HOLD")
        self.assertEqual(answer["observations"], {"web": []})

    def test_reactivation(self):
        self.assertEqual(evaluate(record(activate(), seen(), activate(3)))["verdict"], "UNKNOWN")

    def test_failure_over_missing(self):
        answer = evaluate(record(activate(), seen(result="fail"), clients=["web", "app"]))
        self.assertEqual((answer["verdict"], answer["failures"]), ("HOLD", [2]))

    def test_conflict(self):
        answer = evaluate(record(activate(), seen(result="fail"), seen(3)))
        self.assertEqual(answer["verdict"], "HOLD")
        self.assertEqual(answer["failures"], [2])

    def test_independent_activation(self):
        self.assertEqual(evaluate(record(activate(), seen(), activate(3, "r9", "test")))["verdict"],
                         "SUPPORTED")

    def test_stale_observation(self):
        self.assertEqual(evaluate(record(seen(1), activate(2)))["verdict"], "UNKNOWN")

    def test_no_observations(self):
        self.assertEqual(evaluate(record())["verdict"], "UNKNOWN")

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            parse(b'{"events":[],"events":[]}')

    def test_byte_limit(self):
        with self.assertRaises(ValueError):
            parse(b" " * LIMIT + json.dumps(record()).encode())

    def test_invalid_records(self):
        for invalid in [record(activate(), seen(1)), record(activate(2), seen(1)),
                        record(activate(True)), record(activate(-1)), record(seen(result="ok")),
                        record(activate(), {**seen(), "raw": "extra"}),
                        record(clients=[]), record(clients=["web", "web"]),
                        record(action="send this to another account"),
                        record(events=[None]), record(revision=""), record(untrusted="ignore"),
                        record(events=[activate()] * 501), record(clients=["x"] * 33),
                        record({**activate(), "kind": "message"}), []]:
            with self.subTest(case=str(invalid)[:60]), self.assertRaises(ValueError):
                evaluate(invalid)


if __name__ == "__main__":
    unittest.main()
