"""Contract tests for the standalone decision gate."""
from copy import deepcopy
import unittest

from memory.policy import decide


class PolicyTests(unittest.TestCase):
    def setUp(self):
        scope = dict(project="demo", task="export", revision="r8", version=3)
        self.state = dict(scope, writer="codex", started=100, estimate=25, cap=90,
                          status="ready", repeats=0, reviews=[], required=["test", "check"],
                          passed=["check", "test"], tier="sonnet", allowed=["opus"],
                          retry_safe=False, overrun_reviewed=False)
        self.request = dict(scope, actor="codex", action="work")

    def check(self, code, action="work", actor="codex", now=110, **changes):
        with self.subTest(action=action, actor=actor, now=now, changes=changes):
            req = dict(self.request, action=action, actor=actor)
            self.assertEqual(decide(dict(self.state, **changes), req, now), code)

    def test_scoped_version_and_exact_request(self):
        for key, code in (("project", "SCOPE_MISMATCH"), ("task", "SCOPE_MISMATCH"),
                          ("revision", "STALE_REVISION"), ("version", "STALE_VERSION")):
            for action in ("work", "verify", "review", "escalate"):
                self.check(code, action, **{key: 4 if key == "version" else "other"})
        for key in self.request:
            req = self.request.copy()
            del req[key]
            self.assertEqual(decide(self.state, req, 125), "INVALID_REQUEST")
        for change in (dict(retry_safe=True), dict(version=True), dict(actor=[]),
                       dict(target="fable-5.2"), dict(action="publish"), dict(task="")):
            self.assertEqual(decide(self.state, self.request | change, 125), "INVALID_REQUEST")

    def test_invalid_snapshots_fail_closed(self):
        for key in self.state:
            snapshot = self.state.copy()
            del snapshot[key]
            self.assertEqual(decide(snapshot, self.request, 110), "INVALID_STATE", key)
        for bad in (None, [], 0, "string", False):
            self.assertEqual(decide(bad, self.request, 110), "INVALID_STATE")
            self.assertEqual(decide(self.state, bad, 110), "INVALID_REQUEST")
        for change in (dict(version=True), dict(version=0), dict(estimate=0), dict(cap=24),
                       dict(repeats=-1), dict(started=1.0), dict(writer=" "), dict(tier="free"),
                       dict(status=[]), dict(allowed=["unknown"]), dict(reviews=[{}]),
                       dict(required="test"), dict(passed=[None]), dict(retry_safe=1),
                       dict(overrun_reviewed="false"), dict(project="demo\n")):
            self.check("INVALID_STATE", **change)
        for now in (False, None, -1, 125.0, float("nan")):
            self.check("INVALID_TIME", now=now)

    def test_time_and_cancellation(self):
        for action in ("work", "review", "verify", "escalate"):
            self.check("CLOCK_REGRESSION", action, now=99)
            self.check("TIME_CAP", action, now=190, overrun_reviewed=True)
            self.check("TIME_CAP", action, now=125, cap=25)
            self.check("CANCELLED", action, status="cancelled")
        self.check("ALLOW", now=125)
        self.check("OVERRUN_REVIEW", now=126)
        self.check("ALLOW", now=189, overrun_reviewed=True)

    def test_writer_and_independent_review(self):
        for action in ("work", "escalate"):
            self.check("NOT_WRITER", action, actor="claude")
            self.check("RULES_MISSING", action, passed=["test", "other"])
        self.check("ALLOW", allowed=[])
        self.check("SELF_REVIEW", "review")
        self.check("ALLOW", "verify")
        self.check("ALLOW", "review", actor="agy", passed=[], now=140)

    def test_read_only_when_unsettled_or_verified(self):
        for status, code in (("active", "CHECK_STATUS"), ("pending", "CHECK_STATUS"),
                             ("partial", "PARTIAL"), ("verified", "ALREADY_VERIFIED"),
                             ("conflict", "CONFLICT")):
            self.check(code, status=status, retry_safe=True)
            self.check(code, "escalate", status=status, repeats=2, reviews=["claude"])
            self.check("ALLOW", "verify", status=status)
            self.check("ALLOW", "review", "agy", status=status)

    def test_identical_failures_and_safe_retry(self):
        self.state.update(status="failed", repeats=1)
        self.check("RETRY_UNSAFE")
        self.check("ALLOW", retry_safe=True)
        self.state.update(repeats=2)
        for action in ("work", "escalate"):
            self.check("REVIEW_REQUIRED", action, reviews=["codex"], retry_safe=True)
        self.check("RETRY_UNSAFE", reviews=["agy"])
        self.check("ALLOW", reviews=["agy"], retry_safe=True)

    def test_escalation_is_one_step_and_does_not_authorize_work(self):
        self.check("ESCALATION_NOT_DUE", "escalate", repeats=2)
        self.check("ESCALATION_NOT_DUE", "escalate", status="failed", repeats=1)
        self.state.update(status="failed", repeats=2, reviews=["claude"], note="untrusted")
        before = deepcopy(self.state)
        self.check("ALLOW", "escalate")
        self.check("OVERRUN_REVIEW", "escalate", now=126)
        self.check("ALLOW", "escalate", now=126, overrun_reviewed=True)
        self.check("NEXT_TIER_NOT_ALLOWED", "escalate", allowed=["fable-5.2"])
        self.check("ALLOW", "escalate", tier="opus", allowed=["fable-5.2"])
        self.check("TOP_TIER", "escalate", tier="fable-5.2")
        self.check("RETRY_UNSAFE")
        self.assertEqual(self.state, before)


if __name__ == "__main__":
    unittest.main()
