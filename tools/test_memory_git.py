"""Offline checks for the optional, repository-local pre-commit guard."""
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from memory.git_gate import Rejected, staged_rules, active_work
from memory.ledger import Ledger, scope


class StagedTests(unittest.TestCase):
    def setUp(self):
        skill = "skills/nomvex-example/SKILL.md"
        self.entries = {skill: "100644", "SHA256SUMS": "100644"}
        self.blobs = {skill: b"instructions",
                      "SHA256SUMS": (sha256(b"instructions").hexdigest()+"  "+skill+"\n").encode()}

    def test_exact_bytes(self):
        staged_rules(self.entries, self.blobs.__getitem__)
        self.blobs["skills/nomvex-example/SKILL.md"] += b"\n"
        with self.assertRaisesRegex(Rejected, "CHECKSUM_MISMATCH"):
            staged_rules(self.entries, self.blobs.__getitem__)

    def test_unexpected_content(self):
        for name in ("skills/run.py", "Skills/a.txt", "skills/nomvex-example/SKILL.md"):
            with self.subTest(name=name), self.assertRaisesRegex(Rejected, "UNEXPECTED_SKILL_FILE"):
                staged_rules({**self.entries, name: "100755"}, self.blobs.__getitem__)
        for mode in ("120000", "160000"):
            with self.assertRaisesRegex(Rejected, "LINK_OR_SUBMODULE"):
                staged_rules({**self.entries, "outside": mode}, self.blobs.__getitem__)

    def test_local_files(self):
        for name in ("m/journal.sqlite3", "journal.sqlite3-wal", "demo.db", "docs/.ENV",
                     "docs/.env.local", "archive.PEM", "seed.key", "credentials.json"):
            with self.subTest(name=name), self.assertRaisesRegex(Rejected, "PRIVATE_FILE"):
                staged_rules({**self.entries, name: "100644"}, self.blobs.__getitem__)


class GitTaskTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.now = 100
        self.db = Ledger(tmp.name, clock=lambda: self.now)
        self.start = self.db.init("nomvex-skills", "demo", "abcd", writer="codex", goal="commit-index",
                                  rules=["tests", "review"], resource="git-index", estimate=10, cap=30)

    def ready(self):
        s = self.start
        for rule in ("tests", "review"):
            s = self.db.change(scope(s), "attest", rule=rule, evidence="private-note")
        return s

    def denied(self, name="abcd"):
        with self.assertRaisesRegex(Rejected, "UNRESOLVED_INDEX_TASK"):
            active_work(self.db.path, name, self.now)

    def test_new_task_restricts_commit_until_review(self):
        self.denied()
        ready = self.ready()
        self.denied()
        s = self.db.change(scope(ready), "reserve", actor="codex")
        active_work(self.db.path, "abcd", self.now)
        self.denied("dcba")
        self.db.change(scope(s), "observe", attempt=s["attempt"], outcome="verified", evidence="commit")
        active_work(self.db.path, "dcba", self.now)

    def test_deadlines(self):
        self.db.change(scope(self.ready()), "reserve", actor="codex")
        for self.now in (99, 111, 130):
            self.denied()

    def test_stop_does_not_hide_unresolved_work(self):
        s = self.db.change(scope(self.ready()), "reserve", actor="codex")
        s = self.db.change(scope(s), "stop", evidence="requested")
        self.denied()
        self.db.change(scope(s), "observe", attempt=s["attempt"], outcome="failed", evidence="no-effect")
        active_work(self.db.path, "new", self.now)

    def test_board_is_scoped(self):
        self.ready()
        self.assertEqual(self.db.board("other"), [])
        rows = self.db.board("nomvex-skills")
        self.assertEqual((rows[0]["version"], rows[0]["work"]), (3, "ALLOW"))
        self.assertNotIn("private-note", str(rows))
        self.now += 15
        self.assertEqual(self.db.board("nomvex-skills")[0]["work"], "OVERRUN_REVIEW")
