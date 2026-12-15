"""Local event history. Only the trusted operator may submit events.

Use one private directory per trust boundary. No provider, git or shell access.
"""
from contextlib import contextmanager, closing
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import time

from .clients import CLIENTS
from .policy import decide

TIERS = ("sonnet", "opus", "fable-5.2")
OPEN = ("pending", "active", "partial", "conflict")
CODES = ("CHECK", "KEEP", "WAIT", "REVIEW", "STOP", "RECONCILE", "START")
MAX_SECONDS = 31 * 86400
LABEL = re.compile(r"[a-z0-9][a-z0-9._-]{0,62}")
KEY = re.compile(r"(?:sk-|gh[pousr]_|github_pat_|akia|bearer[._-])", re.I)


class Blocked(Exception):
    """Contains a fixed code only."""


def need(condition, reason="INVALID_INPUT"):
    if not condition:
        raise Blocked(reason)


def label(value):
    need(type(value) is str and LABEL.fullmatch(value) and not KEY.match(value))
    return value


def new_id():
    return secrets.token_hex(8)


def folder(path=None):
    if path is None:
        if os.name == "nt":
            need(os.environ.get("LOCALAPPDATA"), "PRIVATE_HOME_REQUIRED")
            path = Path(os.environ["LOCALAPPDATA"]) / "NOMVEX" / "Memory"
        else:
            path = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "nomvex-memory"
    path = Path(path)
    need(".." not in path.parts, "UNSAFE_HOME")
    need(path.is_absolute() and not str(path).replace("\\", "/").startswith("//"),
         "PRIVATE_HOME_REQUIRED")
    for item in (path, *path.parents):
        need(not item.is_symlink() and not (item.exists() and
             getattr(item.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
             and not (item / ".git").exists(), "UNSAFE_HOME")
    path.mkdir(exist_ok=True, parents=True, mode=0o700)
    if os.name != "nt":
        info = path.stat()
        need(info.st_uid == os.getuid() and info.st_mode & 0o077 == 0, "UNSAFE_HOME")
    return path


def scope(s):
    return {k: s[k] for k in ("project", "task", "revision", "version")}


def gate(s, actor, action, now):
    need(actor in CLIENTS, "UNKNOWN_CLIENT")
    if s["halted"]:
        return "CANCELLED"
    if now < s["updated"]:
        return "CLOCK_REGRESSION"
    decision = decide(s, dict(scope(s), actor=actor, action=action), now)
    if s["consult"] and decision not in ("TIME_CAP", "INVALID_STATE"):
        return "CONSULT_PENDING"
    if (decision == "ALLOW" and action in ("work", "escalate") and s.get("overrun_reviewed")
            and now >= s["revisit"]):
        return "OVERRUN_REVIEW"
    if decision == "ALLOW" and action == "work" and s["failures"] >= 3 and not s["redesign"]:
        return "DESIGN_REVIEW_REQUIRED"
    return decision


def elapsed_seconds(s, now):
    if s["status"] == "verified":
        now = s["verified_at"] if s.get("verified_at") is not None else s["updated"]
    return now - s["started"]


def dispatch_seconds(s, now):
    """Time left before the earliest applicable stop, checked after reservation."""
    need(s["status"] == "pending" and not s["halted"], "CHECK_STATUS")
    need(now >= s["updated"], "CLOCK_REGRESSION")
    end = s["started"] + s["cap"]
    need(now < end, "TIME_CAP")
    need(now < s["dispatch_until"], "OVERRUN_REVIEW")
    return min(end, s["dispatch_until"]) - now


def summary(s, now):
    finished = s["status"] == "verified"
    elapsed = elapsed_seconds(s, now)
    first = s["first_evidence"]
    return {**s, "elapsed_s": elapsed, "remaining_s": 0 if finished else max(0, s["cap"] - elapsed),
            "first_evidence_s": first - s["started"] if first is not None else None,
            "time_to_result_s": elapsed if finished else None,
            "overrun_s": max(0, elapsed - s["estimate"]),
            "missing": sorted(set(s["required"]) - set(s["passed"])),
            "work": gate(s, s["writer"], "work", now),
            "escalate": gate(s, s["writer"], "escalate", now)}


def reset_approvals(s):
    s.update(revisit=None, tier_proof=None, retry_safe=False, reviews=[], review_proofs={}, redesign=None, retry_proof=None,
             overrun_reviewed=False, time_proof=None, allowed=[])


def load(raw):
    s = json.loads(raw)
    need(type(s) is dict and gate_shape(s), "CORRUPT_RECORD")
    return s


def gate_shape(s):
    return (decide(s, {**scope(s), "actor": s["writer"], "action": "verify"},
                   s["started"]) in ("ALLOW", "CANCELLED") and s["writer"] in CLIENTS
            and 1 <= len(s["required"]) <= 24 and len(set(s["required"])) == len(s["required"])
            and all(label(s[k]) for k in ("project", "task", "revision", "goal", "resource", "next"))
            and all(label(r) for r in s["required"])
            and type(s["failures"]) is int and s["failures"] >= s["repeats"]
            and type(s["proofs"]) is dict and all(label(v) for v in s["proofs"].values())
            and set(s["passed"]) == set(s["proofs"]) <= set(s["required"])
            and set(s["reviews"]) == set(s["review_proofs"]) <= set(CLIENTS)
            and s["writer"] not in s["reviews"] and s["updated"] >= s["started"]
            and type(s["halted"]) is bool and type(s["consult"]) in (dict, type(None))
            and (s["status"] == "ready" or bool(s["attempt"])))


class Ledger:
    def __init__(self, home=None, *, clock=time.time):
        self.home = folder(home)
        self.path = self.home / "journal.sqlite3"
        self.clock = clock
        with self.transaction() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS events (
                project TEXT NOT NULL, task TEXT NOT NULL, version INTEGER NOT NULL,
                stamp INTEGER NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL,
                PRIMARY KEY (project,task,version))""")

    @contextmanager
    def transaction(self):
        for suffix in ("", "-journal", "-wal", "-shm"):
            item = self.path.with_name(self.path.name + suffix)
            need(not item.is_symlink() and (not item.exists() or
                 (item.is_file() and item.stat().st_nlink == 1)), "UNSAFE_DATABASE")
        with closing(sqlite3.connect(self.path, isolation_level=None, timeout=3)) as con:
            con.execute("PRAGMA trusted_schema=OFF")
            con.execute("PRAGMA synchronous=FULL")
            con.execute("BEGIN IMMEDIATE")
            try:
                yield con
                con.commit()
            except BaseException:
                con.rollback()
                raise

    @staticmethod
    def _latest(con, project, task):
        row = con.execute("SELECT version,stamp,payload FROM events WHERE project=? AND task=? "
                          "ORDER BY version DESC LIMIT 1", (label(project), label(task))).fetchone()
        need(row, "UNKNOWN_TASK")
        s = load(row[2])
        need((s["version"], s["updated"], s["project"], s["task"]) ==
             (row[0], row[1], project, task), "CORRUPT_RECORD")
        if s["status"] == "verified" and s.get("verified_at") is None:
            # Earlier journals could record another consultation after verification.
            old = con.execute("SELECT stamp FROM events WHERE project=? AND task=? "
                              "AND kind IN ('observe','reconcile') ORDER BY version DESC LIMIT 1",
                              (project, task)).fetchone()
            need(old and s["started"] <= old[0] <= s["updated"], "CORRUPT_RECORD")
            s["verified_at"] = old[0]
        if s["status"] == "active" and not s["halted"]:
            s["next"] = "monitor-active-worker"
        return s

    @staticmethod
    def _append(con, s, now, kind):
        s.update(version=s["version"] + 1, updated=now)
        need(gate_shape(s), "INVALID_STATE")
        con.execute("INSERT INTO events VALUES (?,?,?,?,?,?)",
                    (s["project"], s["task"], s["version"], now, kind,
                     json.dumps(s, sort_keys=True, separators=(",", ":"), allow_nan=False)))
        return s

    def init(self, project, task, revision, *, writer, goal, rules, estimate, cap, resource="shared"):
        for field in (project, task, revision, goal, resource):
            label(field)
        need(writer in CLIENTS and type(rules) is list and 1 <= len(rules) <= 24)
        need(all(label(r) for r in rules) and len(set(rules)) == len(rules))
        need(type(estimate) is int and type(cap) is int and 1 <= estimate <= cap <= MAX_SECONDS)
        with self.transaction() as con:
            need(not con.execute("SELECT 1 FROM events WHERE project=? AND task=? LIMIT 1",
                                 (project, task)).fetchone(), "ALREADY_EXISTS")
            now = int(self.clock())
            s = dict(project=project, task=task, revision=revision, version=0,
                     writer=writer, goal=goal, started=now, estimate=estimate, cap=cap,
                     resource=resource, status="ready", halted=False, tier="sonnet",
                     attempt=None, failure=None, repeats=0, failures=0, last_change=None, required=rules, passed=[], proofs={},
                     proof=None, consult=None, advice=None, next="verify-rules", first_evidence=None)
            reset_approvals(s)
            return self._append(con, s, now, "init")

    def get(self, project, task):
        with self.transaction() as con:
            return self._latest(con, project, task)

    def board(self, project):
        """Read a consistent, project-scoped index without returning private proof labels."""
        with self.transaction() as con:
            tasks = con.execute("SELECT DISTINCT task FROM events WHERE project=? ORDER BY task",
                                (label(project),)).fetchall()
            now = int(self.clock())
            result = []
            for (task,) in tasks:
                state = summary(self._latest(con, project, task), now)
                keys = ("writer", "goal", "status", "resource", "missing", "work", "next",
                        "remaining_s", "overrun_s", "first_evidence_s", "time_to_result_s", "halted")
                result.append({**scope(state), **{key: state[key] for key in keys}})
            return result

    def history(self, project, task):
        with self.transaction() as con:
            self._latest(con, project, task)
            rows = con.execute("SELECT stamp,kind,payload FROM events WHERE project=? AND task=? "
                               "ORDER BY version", (project, task))
            return [dict(at=at, event=kind, state=load(raw)) for at, kind, raw in rows]

    @staticmethod
    def _exclusive(con, s):
        rows = con.execute("""SELECT task FROM events WHERE project=? AND task<>?
                               GROUP BY task""", (s["project"], s["task"])).fetchall()
        for (task,) in rows:
            other = Ledger._latest(con, s["project"], task)
            need(other["resource"] != s["resource"] or other["status"] not in OPEN, "RESOURCE_BUSY")

    def change(self, ref, op, **args):
        """Compare, decide and append one event. The caller never sees an uncommitted grant."""
        need(type(ref) is dict and set(ref) == {"project", "task", "revision", "version"}
             and type(ref["version"]) is int and ref["version"] > 0)
        with self.transaction() as con:
            s = self._latest(con, ref["project"], ref["task"])
            now = int(self.clock())
            need(s["revision"] == ref["revision"], "STALE_REVISION")
            need(s["version"] == ref["version"], "STALE_VERSION")
            need(now >= s["updated"], "CLOCK_REGRESSION")
            if op not in ("observe", "reconcile", "stop", "abandon", "answer"):
                need(not s["halted"], "CANCELLED")
                need(not s["consult"], "CONSULT_PENDING")
                need(now - s["started"] < s["cap"], "TIME_CAP")
            if op in ("reserve", "escalate", "consult", "review"):
                action = {"reserve": "work", "consult": "verify"}.get(op, op)
                result = gate(s, args.get("actor"), action, now)
                need(result == "ALLOW", result)
            _transition(s, op, args, now)
            if op == "reserve":
                self._exclusive(con, s)
            return self._append(con, s, now, op)


FIELDS = {
    "attest": "rule evidence", "reserve": "actor", "observe": "attempt outcome evidence",
    "reconcile": "attempt outcome evidence", "review": "actor evidence",
    "retry": "attempt basis change", "replan": "seconds evidence", "redesign": "evidence",
    "approve-tier": "tier evidence", "escalate": "actor", "stop": "evidence",
    "consult": "actor", "answer": "ticket decision", "abandon": "ticket evidence",
    "advance": "revision evidence", "next": "step",
}


def _transition(s, op, args, now):
    extras = {"failure_id"} if op in ("observe", "reconcile") and args.get("outcome") == "failed" else set()
    need(op in FIELDS and set(args) - extras == set(FIELDS[op].split()), "INVALID_EVENT")
    for field, value in args.items():
        if field == "decision":
            need(type(value) is str and value in CODES, "UNTRUSTED_OUTPUT")
        elif field != "seconds":
            label(value)
    status = s["status"]
    evidence = args.get("evidence")
    if op not in ("consult", "answer", "abandon"):
        s["advice"] = None
    if op in ("attest", "retry", "review", "redesign", "approve-tier", "escalate", "replan"):
        need(status in ("ready", "failed"), "NOT_EDITABLE")
    if op == "attest":
        rule = args["rule"]
        need(rule in s["required"], "UNRELATED_RULE")
        need(rule not in s["proofs"], "ALREADY_ATTESTED")
        s["passed"].append(rule)
        s["proofs"][rule] = evidence
        if status == "ready" and len(s["passed"]) == len(s["required"]):
            s["next"] = "reserve"
    elif op == "reserve":
        if s["retry_proof"]:
            s["last_change"] = s["retry_proof"][1]
        s["dispatch_until"] = min(s["started"] + s["cap"],
                                  s["revisit"] or s["started"] + s["estimate"] + 1)
        s["before_attempt"] = [s["failures"], s["failure"], s["repeats"]]
        s.update(attempt=new_id(), attempt_tier=s["tier"], status="pending", proof=None, next="check-original-attempt")
        reset_approvals(s)
    elif op in ("observe", "reconcile"):
        need(s["attempt"] and args["attempt"] == s["attempt"], "WRONG_ATTEMPT")
        outcome = args["outcome"]
        need(outcome in ("active", "verified", "partial", "failed", "conflict"))
        if op == "reconcile":
            need(status in ("partial", "conflict") and outcome in ("failed", "verified"),
                 "RECONCILIATION_REQUIRED")
            need(evidence != s["proof"], "NEW_EVIDENCE_REQUIRED")
        elif status in ("partial", "conflict"):
            raise Blocked("RECONCILIATION_REQUIRED")
        elif status in ("verified", "failed"):
            need(status != outcome, "ALREADY_RECORDED")
            outcome = "conflict"
        else:
            need(status in ("pending", "active") and outcome != status, "ALREADY_RECORDED")
        step = {"active": "monitor-active-worker", "verified": "done",
                "partial": "reconcile", "conflict": "reconcile", "failed": "review-failure"}
        s.update(status=outcome, proof=evidence, next=step[outcome],
                 verified_at=now if outcome == "verified" else None)
        if outcome == "failed":
            count, previous, repeats = s["before_attempt"]
            s["failures"] = count + 1
            failure_id = args.get("failure_id", evidence)
            s["repeats"] = repeats + 1 if previous == failure_id else 1
            s["failure"] = failure_id
        elif outcome == "verified":
            s.update(failures=0, failure=None, repeats=0)
        if outcome != "active":
            reset_approvals(s)
    elif op == "review":
        actor = args["actor"]
        need(status == "failed" and actor not in s["reviews"], "REVIEW_NOT_DUE")
        s["reviews"].append(actor)
        s["review_proofs"][actor] = evidence
    elif op == "redesign":
        need(status == "failed" and s["failures"] >= 3 and s["reviews"], "REVIEW_REQUIRED")
        s["redesign"] = evidence
    elif op == "retry":
        need(status == "failed" and s["attempt"] == args["attempt"], "WRONG_ATTEMPT")
        need(args["basis"] in ("no-effect", "deduplicated"), "RETRY_UNSAFE")
        need(args["change"] not in (s["failure"], s["proof"], s["last_change"]) and not s["retry_safe"], "NEW_EVIDENCE_REQUIRED")
        s.update(retry_safe=True, retry_proof=[args["basis"], args["change"]], next="check-gate")
    elif op == "replan":
        left = s["cap"] - (now - s["started"])
        need(now - s["started"] > s["estimate"], "NOT_OVERRUN")
        need(type(args["seconds"]) is int and 0 < args["seconds"] <= left, "TIME_CAP")
        s.update(overrun_reviewed=True, time_proof=evidence, revisit=now + args["seconds"])
    elif op == "approve-tier":
        need(s.get("attempt_tier") == s["tier"] or status == "ready", "ATTEMPT_REQUIRED")
        idx = TIERS.index(s["tier"])
        need(status == "failed" and s["repeats"] >= 2 and s["reviews"], "REVIEW_REQUIRED")
        need(idx + 1 < len(TIERS) and args["tier"] == TIERS[idx+1], "INVALID_TIER")
        s.update(allowed=[args["tier"]], tier_proof=evidence)
    elif op == "escalate":
        need(s.get("attempt_tier") == s["tier"], "ATTEMPT_REQUIRED")
        s.update(tier=TIERS[TIERS.index(s["tier"]) + 1], next="verify-model-change")
        reset_approvals(s)
    elif op == "stop":
        need(not s["halted"], "CANCELLED")
        s.update(halted=True, stop_proof=evidence, next="stop-and-check-active-work")
        reset_approvals(s)
    elif op == "advance":
        need(status == "verified" and args["revision"] != s["revision"], "NOT_VERIFIED")
        s.update(previous=dict(revision=s["revision"], proof=s["proof"], change=evidence),
                 revision=args["revision"], attempt=None, status="ready", failure=None, repeats=0,
                 failures=0, last_change=None,
                 proof=None, proofs={}, passed=[], next="verify-rules", tier=TIERS[0], advice=None,
                 verified_at=None)
        reset_approvals(s)
    elif op == "next":
        need(status in ("ready", "failed"), "NOT_EDITABLE")
        s["next"] = args["step"]
    elif op == "consult":
        s["consult"] = {"ticket": new_id(), "actor": args["actor"], "source": s["version"]}
    elif op in ("answer", "abandon"):
        call = s["consult"]
        need(call and call["ticket"] == args["ticket"], "WRONG_TICKET")
        if op == "answer":
            need(s["version"] == call["source"] + 1 and not s["halted"], "STALE_REPLY")
            need(now - s["started"] < s["cap"], "TIME_CAP")
            need(args["decision"] in CODES, "UNTRUSTED_OUTPUT")
            s["advice"] = dict(actor=call["actor"], source=call["source"],
                               decision=args["decision"])
        else:
            s["abandoned"] = evidence
        s["consult"] = None
    if op in ("attest", "observe", "reconcile") and s["first_evidence"] is None:
        s["first_evidence"] = now
