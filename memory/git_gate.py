"""Local Git pre-commit checks for a trusted NOMVEX Skills checkout only.

The installed file is a snapshot. It never imports Python from staged content.
"""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import shlex
import shutil
import sqlite3
import subprocess
import sys
import time

ORIGIN = "https://github.com/81haroona/nomvex-skills"
MARKER = "# NOMVEX Memory staged checks v1"


class Rejected(Exception):
    pass


def require(ok, code):
    if not ok:
        raise Rejected(code)


def git(*args):
    return subprocess.run([GIT, *args], check=True, capture_output=True, timeout=20).stdout


def identity():
    require(git("remote", "get-url", "origin").decode().strip() in (ORIGIN, ORIGIN + ".git"),
            "WRONG_ORIGIN")
    require(Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() == Path.cwd().resolve(),
            "WRONG_ROOT")


def staged_rules(entries, blob):
    """Use only the staged bytes. No checkout, filters or script execution."""
    skill_files = set()
    for path, mode in entries.items():
        name = path.lower().split("/")[-1]
        require(mode in ("100644", "100755"), "LINK_OR_SUBMODULE")
        require(not (name in (".env", "credentials.json", "id_rsa", "id_ed25519")
                     or name.startswith(".env.") or name.endswith((".key", ".pem", ".pfx", ".db",
                        ".sqlite", ".sqlite3", "-wal", "-shm", "-journal"))), "PRIVATE_FILE")
        if path.lower().startswith("skills/"):
            require(re.fullmatch(r"skills/nomvex-[a-z0-9-]+/SKILL\.md", path)
                    and mode == "100644", "UNEXPECTED_SKILL_FILE")
            skill_files.add(path)
    require("SHA256SUMS" in entries and skill_files, "NO_MANIFEST")
    lines = blob("SHA256SUMS").decode("ascii").splitlines()
    expected = [hashlib.sha256(blob(name)).hexdigest() + "  " + name for name in sorted(skill_files)]
    require(lines == expected, "CHECKSUM_MISMATCH")


def active_work(path, tree, now):
    """A managed git-index task narrows the allowed commit to its reviewed tree."""
    require(path.is_file() and not path.is_symlink(), "MISSING_JOURNAL")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=3)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        rows = db.execute("""SELECT payload FROM events x WHERE project='nomvex-skills'
            AND version=(SELECT MAX(version) FROM events y
                         WHERE y.project=x.project AND y.task=x.task)""").fetchall()
    for raw, in rows:
        s = json.loads(raw)
        if s["resource"] != "git-index" or s["status"] == "verified":
            continue
        if s["halted"] and s["status"] in ("ready", "failed") and s.get("stop_proof"):
            continue
        require(not s["halted"] and s["status"] == "pending" and s["consult"] is None
                and s["attempt"] and s["goal"] == "commit-index" and s["revision"] == tree
                and s["updated"] <= now < min(s["dispatch_until"], s["started"] + s["cap"])
                and s["required"] and set(s["required"]) == set(s["passed"])
                and {"review", "tests"} <= set(s["passed"]), "UNRESOLVED_INDEX_TASK")


def check(path):
    identity()
    git("diff", "--cached", "--check")
    tree = git("write-tree").decode().strip()
    require(re.fullmatch("[0-9a-f]{40,64}", tree), "BAD_TREE")
    active_work(path, tree, int(time.time()))
    entries, objects = {}, {}
    for raw in git("ls-tree", "-r", "-z", tree).split(b"\0"):
        if raw:
            meta, name = raw.decode("utf-8").split("\t", 1)
            mode, _, oid = meta.split()
            entries[name], objects[name] = mode, oid
    staged_rules(entries, lambda name: git("cat-file", "blob", objects[name]))
    require(git("write-tree").decode().strip() == tree, "INDEX_CHANGED")
    print("NOMVEX Memory checked the staged files and task reservations.")


def configure(action):
    from .ledger import Ledger
    identity()
    configured = subprocess.run([GIT, "config", "--get", "core.hooksPath"], capture_output=True)
    require(configured.returncode == 1, "CUSTOM_HOOKS")
    hooks = Path(".git/hooks")
    require(hooks.is_dir() and not hooks.is_symlink() and hooks.resolve().parent == Path.cwd()/".git",
            "UNSUPPORTED_CHECKOUT")
    target, snapshot = hooks / "pre-commit", hooks / "nomvex-memory.py"
    db = Ledger()
    parts = (Path(sys.executable), "-I", "-B", snapshot.resolve(), "hook", GIT, db.path)
    line = "exec " + " ".join(shlex.quote(v.as_posix() if isinstance(v, Path) else v) for v in parts)
    wrapper = "#!/bin/sh\n" + MARKER + "\n" + line + "\n"
    if action == "remove":
        require(not target.is_symlink() and not snapshot.is_symlink()
                and target.read_bytes() == wrapper.encode("utf-8")
                and snapshot.read_bytes() == Path(__file__).read_bytes(), "REVIEW_CHANGED_HOOK")
        target.unlink()
        snapshot.unlink()
        return
    require(not any(p.exists() or p.is_symlink() for p in (target, snapshot)), "EXISTING_HOOK")
    check(db.path)
    # Pin trusted locations at installation. The installed snapshot uses only the standard library.
    with snapshot.open("xb") as f:
        f.write(Path(__file__).read_bytes())
    with target.open("x", encoding="utf-8", newline="\n") as f:
        f.write(wrapper)
    target.chmod(0o700)


if __name__ == "__main__":
    try:
        if len(sys.argv) == 4 and sys.argv[1] == "hook":
            GIT = Path(sys.argv[2])
            require(GIT.is_absolute(), "INVALID_GIT_PATH")
            check(Path(sys.argv[3]))
        else:
            require(len(sys.argv) == 2 and sys.argv[1] in ("install", "remove"), "USE_INSTALL_OR_REMOVE")
            GIT = Path(shutil.which("git") or "").resolve()
            require(GIT.is_file() and not GIT.is_relative_to(Path.cwd()), "UNTRUSTED_GIT")
            configure(sys.argv[1])
    except Rejected as e:
        sys.exit("NOMVEX Memory blocked this operation. " + str(e))
    except Exception:
        sys.exit("NOMVEX Memory could not verify the checkout or journal. Inspect both before continuing.")
