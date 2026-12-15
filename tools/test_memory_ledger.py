"""Transactions against a temporary private journal, with no external clients."""
import tempfile
import unittest

from memory.ledger import Blocked, Ledger, scope, summary


class LedgerLifecycle(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.now = 100
        self.book = Ledger(private.name, clock=lambda: self.now)
        self.options = dict(writer="codex", goal="export-chart", rules=["fixture"],
                            estimate=25, cap=90)
        self.s = self.book.init("demo", "chart", "r8", **self.options)

    def step(self, op, **args):
        self.s = self.book.change(scope(self.s), op, **args)

    def denied(self, reason, op, **args):
        with self.assertRaisesRegex(Blocked, f"^{reason}$"):
            self.step(op, **args)
        self.assertEqual(self.book.get("demo", "chart"), self.s)

    def attest(self):
        self.step("attest", rule="fixture", evidence="test-record")

    def reserve(self):
        self.step("reserve", actor="codex")
        return self.s["attempt"]

    def report(self, outcome, evidence):
        self.step("observe", attempt=self.s["attempt"], outcome=outcome, evidence=evidence)

    def retry(self, change):
        self.step("retry", attempt=self.s["attempt"], basis="no-effect", change=change)

    def fail_twice(self):
        self.attest()
        self.reserve()
        self.report("failed", "error-x")
        self.retry("new-fixture")
        self.reserve()
        self.report("failed", "error-x")

    def test_same_fault_with_different_evidence(self):
        self.attest()
        for proof in ("receipt-1", "receipt-2"):
            attempt = self.reserve()
            self.step("observe", outcome="failed", attempt=attempt, evidence=proof, failure_id="timeout")
            self.retry("repair-" + proof)
        self.assertEqual(self.s["repeats"], 2)
        self.assertEqual(self.s["proof"], "receipt-2")
        self.denied("REVIEW_REQUIRED", "reserve", actor="codex")

    def test_scoped_ids_and_versions(self):
        with self.assertRaisesRegex(Blocked, "^ALREADY_EXISTS$"):
            self.book.init("demo", "chart", "r9", **self.options)
        for invalid in ("", "two words", "../elsewhere", "a" * 64, "task\n", 4):
            with self.assertRaisesRegex(Blocked, "^INVALID_INPUT$"):
                self.book.init("demo", invalid, "r8", **self.options)
        for patch in ({"version": True}, {"extra": "value"}):
            with self.assertRaisesRegex(Blocked, "^INVALID_INPUT$"):
                self.book.change(scope(self.s) | patch, "stop", evidence="stop")
        old = scope(self.s)
        self.attest()
        with self.assertRaisesRegex(Blocked, "^STALE_VERSION$"):
            self.book.change(old, "reserve", actor="codex")
        self.denied("UNKNOWN_CLIENT", "reserve", actor="someone")
        self.denied("INVALID_EVENT", "reserve", actor="codex", override="yes")
        self.denied("NOT_WRITER", "reserve", actor="claude")

    def test_resume_from_another_session_without_duplicate_work(self):
        self.denied("RULES_MISSING", "reserve", actor="codex")
        self.denied("UNRELATED_RULE", "attest", rule="other", evidence="record")
        self.now += 3
        self.attest()
        self.denied("ALREADY_ATTESTED", "attest", rule="fixture", evidence="new")
        attempt = self.reserve()
        self.denied("CHECK_STATUS", "reserve", actor="codex")
        self.denied("WRONG_ATTEMPT", "observe", attempt="wrong", outcome="verified", evidence="receipt")
        self.report("active", "worker")
        fresh = Ledger(self.book.home, clock=lambda: self.now)
        self.assertEqual(fresh.get("demo", "chart"), self.s)
        self.book = fresh
        self.denied("CHECK_STATUS", "reserve", actor="codex")
        self.denied("ALREADY_RECORDED", "observe", attempt=attempt, outcome="active", evidence="again")
        self.report("verified", "receipt")
        self.denied("ALREADY_VERIFIED", "reserve", actor="codex")
        self.assertEqual(self.s["first_evidence"], 103)
        events = self.book.history("demo", "chart")
        self.assertEqual([x["event"] for x in events], ["init", "attest", "reserve", "observe", "observe"])
        self.assertEqual([x["state"]["version"] for x in events], list(range(1, 6)))

    def test_revision_requires_a_verified_receipt_and_fresh_rules(self):
        self.attest()
        attempt = self.reserve()
        self.denied("NOT_VERIFIED", "advance", revision="r9", evidence="changed")
        self.report("verified", "old-proof")
        old = scope(self.s)
        self.step("advance", revision="r9", evidence="changed")
        self.assertEqual(self.s["previous"], dict(revision="r8", proof="old-proof", change="changed"))
        self.assertEqual((self.s["proofs"], self.s["passed"], self.s["attempt"]), ({}, [], None))
        with self.assertRaisesRegex(Blocked, "^STALE_REVISION$"):
            self.book.change(old, "attest", rule="fixture", evidence="old-proof")
        self.denied("RULES_MISSING", "reserve", actor="codex")
        self.attest()
        self.assertNotEqual(self.reserve(), attempt)
        self.denied("WRONG_ATTEMPT", "observe", attempt=attempt, outcome="verified", evidence="old-proof")

    def test_partial_and_conflict_need_matching_reconciliation(self):
        self.attest()
        attempt = self.reserve()
        self.report("partial", "part")
        self.denied("PARTIAL", "reserve", actor="codex")
        self.denied("RECONCILIATION_REQUIRED", "observe", attempt=attempt, outcome="verified", evidence="done")
        self.denied("NEW_EVIDENCE_REQUIRED", "reconcile", attempt=attempt, outcome="verified", evidence="part")
        self.step("reconcile", attempt=attempt, outcome="verified", evidence="matched")
        self.report("failed", "dispute")
        self.denied("CONFLICT", "reserve", actor="codex")
        self.step("reconcile", attempt=attempt, outcome="verified", evidence="proof")
        self.assertEqual(self.s["status"], "verified")

    def test_same_attempt_cannot_create_a_second_failure(self):
        self.attest()
        attempt = self.reserve()
        self.report("failed", "error-x")
        self.report("verified", "dispute")
        self.step("reconcile", attempt=attempt, outcome="failed", evidence="error-x")
        self.assertEqual(self.s["repeats"], 1)
        self.step("review", actor="claude", evidence="review")
        self.denied("REVIEW_REQUIRED", "approve-tier", tier="opus", evidence="budget")

    def test_retry_evidence_and_count_are_bound_to_actual_runs(self):
        self.attest()
        first = self.reserve()
        self.report("failed", "error-x")
        self.denied("RETRY_UNSAFE", "reserve", actor="codex")
        self.denied("RETRY_UNSAFE", "retry", attempt=first, basis="unknown", change="fix")
        self.denied("NEW_EVIDENCE_REQUIRED", "retry", attempt=first, basis="no-effect", change="error-x")
        self.retry("first-fix")
        second = self.reserve()
        self.assertNotEqual(first, second)
        self.assertFalse(self.s["retry_safe"])
        self.report("failed", "error-y")
        self.assertEqual(self.s["repeats"], 1)
        self.denied("WRONG_ATTEMPT", "retry", attempt=first, basis="deduplicated", change="fix")
        self.denied("NEW_EVIDENCE_REQUIRED", "retry", attempt=second, basis="no-effect", change="first-fix")
        self.step("retry", attempt=second, basis="deduplicated", change="second-fix")
        self.assertTrue(self.s["retry_safe"])
        self.reserve()
        self.report("failed", "error-z")
        self.assertEqual((self.s["failures"], self.s["repeats"]), (3, 1))
        self.retry("new-design")
        self.denied("DESIGN_REVIEW_REQUIRED", "reserve", actor="codex")
        self.denied("ESCALATION_NOT_DUE", "escalate", actor="codex")

    def test_review_and_redesign_before_another_identical_retry(self):
        self.fail_twice()
        self.retry("second-fix")
        self.denied("REVIEW_REQUIRED", "reserve", actor="codex")
        self.denied("SELF_REVIEW", "review", actor="codex", evidence="own")
        self.step("review", actor="antigravity", evidence="independent")
        self.denied("REVIEW_NOT_DUE", "review", actor="antigravity", evidence="repeat")
        self.reserve()
        self.assertEqual(self.s["reviews"], [])
        self.report("failed", "error-x")
        self.assertEqual(self.s["repeats"], 3)
        self.denied("REVIEW_REQUIRED", "redesign", evidence="new-design")
        self.step("review", actor="claude", evidence="third-review")
        self.retry("different-design")
        self.denied("DESIGN_REVIEW_REQUIRED", "reserve", actor="codex")
        self.step("redesign", evidence="design-proof")
        self.reserve()
        self.assertEqual(self.s["status"], "pending")
        self.assertIsNone(self.s["redesign"])

    def test_tier_requires_ordered_approval_and_never_reserves(self):
        self.fail_twice()
        self.denied("REVIEW_REQUIRED", "approve-tier", tier="opus", evidence="budget")
        self.step("review", actor="claude", evidence="review")
        self.denied("INVALID_TIER", "approve-tier", tier="fable-5.2", evidence="skip")
        self.denied("NEXT_TIER_NOT_ALLOWED", "escalate", actor="codex")
        self.step("approve-tier", tier="opus", evidence="budget")
        self.denied("NOT_WRITER", "escalate", actor="claude")
        old_id = self.s["attempt"]
        self.step("escalate", actor="codex")
        self.assertEqual((self.s["tier"], self.s["status"], self.s["attempt"]), ("opus", "failed", old_id))
        self.assertFalse(self.s["retry_safe"])
        self.assertEqual(self.s["allowed"], [])
        self.denied("REVIEW_REQUIRED", "reserve", actor="codex")
        self.step("review", actor="antigravity", evidence="new-review")
        self.retry("new-approach")
        self.reserve()
        self.report("failed", "error-x")
        self.step("review", actor="claude", evidence="third-review")
        self.step("approve-tier", tier="fable-5.2", evidence="approved")
        self.step("escalate", actor="codex")
        self.assertEqual(self.s["tier"], "fable-5.2")
        self.step("review", actor="claude", evidence="final-review")
        self.denied("TOP_TIER", "escalate", actor="codex")

    def test_replan_has_expiry_and_never_extends_cap(self):
        self.attest()
        self.now = 125
        self.denied("NOT_OVERRUN", "replan", seconds=1, evidence="early")
        self.assertEqual(summary(self.s, self.now)["work"], "ALLOW")
        self.now = 126
        self.denied("OVERRUN_REVIEW", "reserve", actor="codex")
        for seconds in (True, 0, 65):
            self.denied("TIME_CAP", "replan", seconds=seconds, evidence="late")
        self.step("replan", seconds=4, evidence="small-check")
        self.assertEqual(summary(self.s, 129)["work"], "ALLOW")
        self.now = 130
        self.denied("OVERRUN_REVIEW", "reserve", actor="codex")
        self.step("replan", seconds=60, evidence="last-check")
        self.now = 190
        self.denied("TIME_CAP", "reserve", actor="codex")
        self.assertEqual(summary(self.s, self.now)["work"], "TIME_CAP")

    def test_clock_regression_and_late_receipt_after_stop(self):
        self.now = 110
        self.attest()
        self.now = 109
        self.denied("CLOCK_REGRESSION", "reserve", actor="codex")
        self.now = 125
        self.reserve()
        self.step("stop", evidence="operator")
        self.denied("CANCELLED", "reserve", actor="codex")
        self.now = 191
        self.report("verified", "late")
        self.assertTrue(self.s["halted"])
        self.assertEqual(self.s["proof"], "late")
        self.denied("CANCELLED", "advance", revision="r9", evidence="changed")

    def test_consultation_ticket_cannot_write_or_override_new_evidence(self):
        self.attest()
        self.reserve()
        self.step("consult", actor="antigravity")
        ticket = self.s["consult"]["ticket"]
        self.denied("CONSULT_PENDING", "reserve", actor="codex")
        self.denied("WRONG_TICKET", "answer", ticket="other", decision="KEEP")
        self.denied("UNTRUSTED_OUTPUT", "answer", ticket=ticket, decision="publish")
        self.report("active", "still-running")
        self.denied("STALE_REPLY", "answer", ticket=ticket, decision="START")
        self.step("abandon", ticket=ticket, evidence="stale")
        self.step("consult", actor="claude")
        current = self.s["consult"]["ticket"]
        self.assertNotEqual(current, ticket)
        self.step("answer", ticket=current, decision="START")
        self.assertEqual(self.s["advice"]["decision"], "START")
        self.denied("CHECK_STATUS", "reserve", actor="codex")
