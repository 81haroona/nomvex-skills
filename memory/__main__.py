"""Run from a reviewed repository root using python -B -m memory."""
import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from .bridge import consult, guarded, packet, verify_bundle
from .clients import CLIENTS
from .ledger import Blocked, FIELDS, Ledger, gate, need, scope, summary


def arguments():
    p = argparse.ArgumentParser(description="NOMVEX Memory · versioned handoffs for one trusted operator",
                                allow_abbrev=False)
    p.add_argument("--home", type=Path, help="Absolute private directory outside version control")
    cmds = p.add_subparsers(dest="command", required=True)
    cmds.add_parser("demo", help="Run the local duplicate-prevention demo in a temporary directory")
    init = cmds.add_parser("init", help="Open a task once, starting its clock")
    for key in ("project", "task", "revision"):
        init.add_argument(key)
    init.add_argument("--writer", required=True, choices=CLIENTS)
    init.add_argument("--goal", required=True)
    init.add_argument("--rule", action="append", required=True, help="Required rule ID, repeatable")
    init.add_argument("--resource", default="shared", help="Single-writer scope within the project")
    for key in ("estimate", "cap"):
        init.add_argument("--"+key, type=int, required=True, help="Seconds from task start")
    cmds.add_parser("board", help="List the latest checkpoints for one project").add_argument("project")
    for action in ("show", "history", "handoff"):
        view = cmds.add_parser(action)
        view.add_argument("project")
        view.add_argument("task")
    ops = {k: v for k, v in FIELDS.items() if k != "answer"}
    ops.update({"preflight": "actor action", "verify-bundle": "actor"})
    for action, fields in ops.items():
        cmd = cmds.add_parser(action, allow_abbrev=False)
        for key in ("project", "task", "revision", "version"):
            cmd.add_argument(key, type=int if key == "version" else str)
        for key in fields.split():
            cmd.add_argument("new_revision" if key == "revision" else key,
                             type=int if key == "seconds" else str)
        if action in ("observe", "reconcile"):
            cmd.add_argument("--failure-id", default=argparse.SUPPRESS,
                             help="Stable fault label across failed attempts with different evidence")
        if action == "consult":
            cmd.add_argument("--share", action="store_true",
                             help="Send the displayed handoff fields to the selected installed CLI")
    return vars(p.parse_args())


def demo():
    with tempfile.TemporaryDirectory() as d:
        db = Ledger(d)
        s = db.init("example", "export", "r8", goal="test-handoff", rules=["revision"],
                    writer="codex", estimate=60, cap=120)
        events = []
        calls = []

        def check(state, who):
            try:
                new, _ = guarded(db, scope(state), who, lambda attempt, seconds: calls.append(attempt))
                events.append("RESERVED")
                return new
            except Blocked as e:
                events.append(str(e))
                return state

        check(s, "codex")
        s = db.change(scope(s), "attest", rule="revision", evidence="fixture-r8")
        check(s, "claude")
        s = check(s, "codex")
        s = Ledger(d).get("example", "export")
        check(s, "codex")
        s = db.change(scope(s), "observe", attempt=s["attempt"], outcome="verified", evidence="matched")
        check(s, "codex")
        expected = ["RULES_MISSING", "NOT_WRITER", "RESERVED", "CHECK_STATUS", "ALREADY_VERIFIED"]
        need(events == expected and len(calls) == 1, "DEMO_FAILED")
        return {"decisions": events, "local_dispatches": len(calls), "external_calls": 0}


def execute(args):
    command = args.pop("command")
    if command == "demo":
        return demo()
    db = Ledger(args.pop("home"))
    if command == "board":
        return db.board(args["project"])
    project, task = args.pop("project"), args.pop("task")
    if command == "init":
        s = db.init(project, task, rules=args.pop("rule"), **args)
    elif command == "history":
        return db.history(project, task)
    elif command in ("show", "handoff"):
        s = db.get(project, task)
        if command == "handoff":
            return {"scope": scope(s), "data": packet(s, int(db.clock()))}
    else:
        ref = dict(project=project, task=task, revision=args.pop("revision"),
                   version=args.pop("version"))
        if command == "preflight":
            s = db.get(project, task)
            need(scope(s) == ref, "STALE_REFERENCE")
            code = gate(s, args["actor"], args["action"], int(db.clock()))
            need(code == "ALLOW", code)
            return {"eligibility": code, "reserved": False}
        if command == "consult":
            s = consult(db, ref, **args)
        elif command == "verify-bundle":
            s = verify_bundle(db, ref, **args)
            need(s["status"] == "verified", "CHECK_FAILED")
        else:
            if command == "advance":
                args["revision"] = args.pop("new_revision")
            s = db.change(ref, command, **args)
    return summary(s, int(db.clock()))


def main():
    try:
        answer = execute(arguments())
        print(json.dumps(answer, sort_keys=True, ensure_ascii=True))
        return 0
    except Blocked as e:
        print(json.dumps({"blocked": str(e)}), file=sys.stderr)
        return 2
    except (sqlite3.Error, OSError, ValueError, TypeError, KeyError, AttributeError,
            RecursionError, RuntimeError, subprocess.SubprocessError):
        print('{"blocked":"CHECK_LOCAL_STATE"}', file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
