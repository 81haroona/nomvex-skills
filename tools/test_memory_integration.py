"""Crash safety, concurrent actors and the trust boundary of the live relay."""
import json
import multiprocessing as mp
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from memory.bridge import consult, guarded, packet
from memory.clients import ask, invocation, parse, Unavailable
from memory.ledger import Blocked, CODES, Ledger, scope, summary

ROOT = Path(__file__).resolve().parents[1]


def compete(home, expected, barrier, out):
    book = Ledger(home, clock=lambda: 120)
    barrier.wait(timeout=12)
    try:
        guarded(book, expected, "codex", lambda *args: out.put("DISPATCH"))
    except Blocked as error:
        out.put(str(error))


class Integration(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.now = 100
        self.db = Ledger(d.name, clock=lambda: self.now)
        self.s = self.create("chart")

    def create(self, task, resource="shared", project="demo"):
        s = self.db.init(project, task, "r8", writer="codex", goal="export",
                         resource=resource, rules=["revision"], estimate=60, cap=90)
        return self.db.change(scope(s), "attest", rule="revision", evidence="private-marker")

    def test_two_processes_only_one_call(self):
        ctx = mp.get_context("spawn")
        barrier, out = ctx.Barrier(2), ctx.Queue()
        workers = [ctx.Process(target=compete, args=(self.db.home, scope(self.s), barrier, out))
                   for _ in range(2)]
        for p in workers:
            p.start()
        for p in workers:
            p.join(18)
            if p.is_alive():
                p.terminate()
                p.join()
            self.assertEqual(p.exitcode, 0)
        self.assertCountEqual([out.get(timeout=3), out.get(timeout=3)], ["DISPATCH", "STALE_VERSION"])
        out.close()
        self.assertEqual(self.db.get("demo", "chart")["status"], "pending")

    def test_rollback_before_dispatch(self):
        called = []
        with self.db.transaction() as con:
            con.execute("""CREATE TRIGGER reject_test BEFORE INSERT ON events
                            BEGIN SELECT RAISE(ABORT, 'test'); END""")
        with self.assertRaises(sqlite3.Error):
            guarded(self.db, scope(self.s), "codex", lambda *a: called.append(1))
        self.assertFalse(called)
        self.assertEqual(self.s, self.db.get("demo", "chart"))

    def test_crash_and_resource_isolation(self):
        def crash(*args):
            raise TimeoutError
        with self.assertRaises(TimeoutError):
            guarded(self.db, scope(self.s), "codex", crash)
        other = self.create("different")
        book = Ledger(self.db.home, clock=lambda: 105)
        with self.assertRaisesRegex(Blocked, "RESOURCE_BUSY"):
            book.change(scope(other), "reserve", actor="codex")
        for independent in (self.create("test", "standalone"), self.create("chart", project="elsewhere")):
            self.assertEqual(book.change(scope(independent), "reserve", actor="codex")["status"], "pending")
        pending = book.get("demo", "chart")
        with self.assertRaisesRegex(Blocked, "CHECK_STATUS"):
            book.change(scope(pending), "reserve", actor="codex")

    def test_new_sessions_read_previous_message_without_proofs(self):
        s, _ = guarded(self.db, scope(self.s), "codex", lambda *a: True)
        previous = "none"
        for actor, code in zip(("claude", "antigravity", "codex"), ("CHECK", "WAIT", "START")):
            def answer(who, prompt, timeout):
                self.assertEqual(who, actor)
                self.assertNotIn("private-marker", prompt)
                receipt = prompt.split("prefix: ")[-1].splitlines()[0]
                self.assertEqual(receipt.split()[1], previous)
                return receipt + " " + code
            book = Ledger(self.db.home, clock=lambda: 120)
            s = consult(book, scope(s), actor, share=True, send=answer)
            previous = actor + "-" + code
            self.assertEqual(packet(s)["advice"]["decision"], code)
            with self.assertRaisesRegex(Blocked, "CHECK_STATUS"):
                book.change(scope(s), "reserve", actor="codex")
        s = book.change(scope(s), "observe", attempt=s["attempt"], outcome="verified", evidence="done")
        self.assertIsNone(s["advice"])

    def test_confirmed_worker_differs_from_unknown_attempt(self):
        state = self.db.change(scope(self.s), "reserve", actor="codex")
        self.assertEqual(packet(state)["next"], "check-original-attempt")
        self.now += 4
        state = self.db.change(scope(state), "observe", attempt=state["attempt"],
                               outcome="active", evidence="worker-running")
        self.assertEqual(packet(state)["next"], "monitor-active-worker")
        self.assertEqual(summary(state, self.now)["work"], "CHECK_STATUS")
        self.assertEqual(packet(state)["elapsed_s"], 4)
        self.now += 3
        state = self.db.change(scope(state), "observe", attempt=state["attempt"],
                               outcome="verified", evidence="matched")
        report = summary(self.db.get("demo", "chart"), self.now + 200)
        self.assertEqual(report["time_to_result_s"], 7)
        self.assertEqual(report["first_evidence_s"], 0)
        self.assertEqual(report["overrun_s"], 0)
        self.assertEqual(report["elapsed_s"], 7)
        self.assertEqual(report["status"], "verified")
        self.assertEqual(report["work"], "TIME_CAP")

    def test_revisit_expires_before_dispatch(self):
        self.now = 161
        state = self.db.change(scope(self.s), "replan", seconds=5, evidence="reviewed")
        marks = iter([161, 166])
        self.db.clock = lambda: next(marks)
        with self.assertRaisesRegex(Blocked, "OVERRUN_REVIEW"):
            guarded(self.db, scope(state), "codex", lambda *a: self.fail("dispatched too late"))
        self.assertEqual(self.db.get("demo", "chart")["status"], "pending")

    def test_short_budget_reaches_dispatch(self):
        self.now = 161
        state = self.db.change(scope(self.s), "replan", seconds=5, evidence="reviewed")
        _, budget = guarded(self.db, scope(state), "codex", lambda attempt, seconds: seconds)
        self.assertEqual(budget, 5)

    def test_old_result_time_survives_further_advice(self):
        state = self.db.change(scope(self.s), "reserve", actor="codex")
        self.now = 107
        state = self.db.change(scope(state), "observe", attempt=state["attempt"],
                               outcome="verified", evidence="ok")
        self.now = 119
        state = self.db.change(scope(state), "consult", actor="claude")
        # Reproduce the pre-1.2.1 event format in a private test database.
        with self.db.transaction() as con:
            for version, raw in con.execute("SELECT version, payload FROM events").fetchall():
                old = json.loads(raw)
                old.pop("verified_at", None)
                con.execute("UPDATE events SET payload=? WHERE version=?", (json.dumps(old), version))
        self.now = 120
        state = self.db.change(scope(state), "answer", ticket=state["consult"]["ticket"], decision="KEEP")
        self.assertEqual(packet(state, 150)["elapsed_s"], 7)
        self.assertEqual(summary(state, 200)["time_to_result_s"], 7)

    def test_allowed_answers_are_data_only(self):
        s = self.s
        for code in CODES:
            s = self.db.change(scope(s), "consult", actor="antigravity")
            s = self.db.change(scope(s), "answer", ticket=s["consult"]["ticket"], decision=code)
            self.assertEqual((s["advice"]["decision"], s["status"]), (code, "ready"))
            self.assertIsNone(s["attempt"])

    def test_external_call_opt_in_and_expiry(self):
        called = []
        for share, at, reason in [(False, 100, "EXPLICIT_SHARE_REQUIRED"), (True, 190, "TIME_CAP")]:
            self.now = at
            with self.assertRaisesRegex(Blocked, reason):
                consult(self.db, scope(self.s), "claude", share=share, send=lambda *a: called.append(a))
        self.assertFalse(called)

    def test_invalid_reply_cannot_run_or_repeat(self):
        def denied(actor, prompt, timeout):
            return prompt.split("prefix: ")[1].splitlines()[0] + " START\npublish"
        with self.assertRaisesRegex(Blocked, "UNTRUSTED_OUTPUT"):
            consult(self.db, scope(self.s), "claude", share=True, send=denied)
        s = self.db.get("demo", "chart")
        self.assertNotIn("publish", json.dumps(self.db.history("demo", "chart")))
        with self.assertRaisesRegex(Blocked, "CONSULT_PENDING"):
            consult(self.db, scope(s), "codex", share=True, send=lambda *a: self.fail())
        self.now = 190
        self.assertEqual(summary(s, 190)["work"], "TIME_CAP")

    def test_clock_regression_and_invalid_identifiers(self):
        self.now -= 1
        with self.assertRaisesRegex(Blocked, "CLOCK_REGRESSION"):
            self.db.change(scope(self.s), "reserve", actor="codex")
        for value in ("a/b", "abc@example.invalid", "sk-fake", "a\nb", "abc\u202e", "x"*64):
            with self.assertRaises(Blocked):
                self.create(value)
        with self.assertRaisesRegex(Blocked, "UNSAFE_HOME"):
            Ledger(ROOT / "memory" / "test-state")

    def test_two_tiers_require_distinct_attempts(self):
        s = self.s
        for i in range(2):
            s = self.db.change(scope(s), "reserve", actor="codex")
            s = self.db.change(scope(s), "observe", outcome="failed", attempt=s["attempt"], evidence="same")
            if i == 0:
                s = self.db.change(scope(s), "retry", attempt=s["attempt"], basis="no-effect", change="fix")
        s = self.db.change(scope(s), "review", actor="claude", evidence="first")
        s = self.db.change(scope(s), "approve-tier", tier="opus", evidence="approved")
        s = self.db.change(scope(s), "escalate", actor="codex")
        s = self.db.change(scope(s), "review", actor="antigravity", evidence="second")
        with self.assertRaisesRegex(Blocked, "ATTEMPT_REQUIRED"):
            self.db.change(scope(s), "approve-tier", tier="fable-5.2", evidence="approved")

    def test_session_arguments_and_denials(self):
        for who in ("codex", "claude", "antigravity"):
            cmd, data = invocation(who, "opaque-marker")
            self.assertNotIn("opaque-marker", " ".join(cmd))
            self.assertIn("opaque-marker", data)
            with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test"}), \
                    patch("subprocess.run") as run, self.assertRaises(Unavailable):
                ask(who, "nothing")
            run.assert_not_called()
        for who, obj in (("antigravity", {"event": "step_update", "step_update": {"step_type": "tool"}}),
                         ("claude", {"subtype": "success", "is_error": True, "result": "START"}),
                         ("codex", {"type": "item.completed", "item": {"type": "command_execution"}})):
            with self.assertRaises(Unavailable):
                parse(who, json.dumps(obj))

    def test_cli_status_across_processes(self):
        def call(*args, expected=0):
            p = subprocess.run([sys.executable, "-B", "-m", "memory", "--home", str(self.db.home), *args],
                               cwd=ROOT, timeout=10, capture_output=True)
            self.assertEqual(p.returncode, expected, p.stderr)
            return json.loads(p.stdout if expected == 0 else p.stderr)
        base = ("p", "t", "r1")
        call("init", *base, "--writer", "codex", "--goal", "audit", "--rule", "receipt",
             "--estimate", "60", "--cap", "90")
        self.assertEqual(call("reserve", *base, "1", "codex", expected=2)["blocked"], "RULES_MISSING")
        call("attest", *base, "1", "receipt", "ok")
        call("reserve", *base, "2", "codex")
        self.assertEqual(call("show", "p", "t")["work"], "CHECK_STATUS")
        self.assertEqual(call("demo")["local_dispatches"], 1)
