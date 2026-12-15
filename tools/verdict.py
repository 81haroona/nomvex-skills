"""Check a bounded release claim from a chronological JSON record on stdin."""
import json
import re
import sys

LIMIT = 131072
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")


def require(ok):
    if not ok:
        raise ValueError("invalid input")


def unique_keys(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


def label(value):
    require(isinstance(value, str) and LABEL.fullmatch(value))
    return value


def fields(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()))


def evaluate(data):
    """IDs are opaque. An activation starts a fresh observation window."""
    fields(data, "revision environment action clients events")
    revision, environment, action = (label(data[k]) for k in ("revision", "environment", "action"))
    clients = data["clients"]
    require(isinstance(clients, list) and 1 <= len(clients) <= 32)
    require(len(set(map(label, clients))) == len(clients))
    events = data["events"]
    require(isinstance(events, list) and len(events) <= 500)
    sequence = 0
    active = None
    deployed_at = None
    evidence = {c: [] for c in clients}
    limited = []
    for event in events:
        require(isinstance(event, dict))
        kind = event.get("kind")
        require(kind in ("activate", "observe", "build", "test"))
        keys = "seq kind revision environment"
        fields(event, keys + (" client action result basis" if kind == "observe" else ""))
        require(type(event["seq"]) is int and sequence < event["seq"] <= 2147483647)
        sequence = event["seq"]
        rev, env = label(event["revision"]), label(event["environment"])
        if kind == "activate" and env == environment:
            active, deployed_at = rev, sequence
            evidence = {c: [] for c in clients}
            limited = []
        elif kind == "observe":
            client, seen_action = label(event["client"]), label(event["action"])
            require(event["result"] in ("pass", "fail"))
            require(event["basis"] in ("direct", "synthetic", "stale", "incomplete"))
            if (env == environment and rev == revision and client in evidence
                    and seen_action == action):
                if event["basis"] != "direct":
                    limited.append(sequence)
                else:
                    evidence[client].append((sequence, event["result"]))

    failed = sorted(seq for rows in evidence.values() for seq, result in rows if result == "fail")
    absent = [client for client in clients if not evidence[client]]
    if active is not None and active != revision:
        verdict, reason = "HOLD", "different-active-revision"
    elif failed:
        verdict, reason = "HOLD", "failure-in-window"
    elif active is None:
        verdict, reason = "UNKNOWN", "activation-missing"
    elif absent:
        verdict, reason = "UNKNOWN", "observation-missing"
    else:
        verdict, reason = "SUPPORTED", "all-requested-clients-observed"
    return dict(verdict=verdict, reason=reason, activation=deployed_at,
                missing=absent, failures=failed, limited=limited,
                observations={c: [seq for seq, _ in rows] for c, rows in evidence.items()})


def parse(raw):
    require(len(raw) <= LIMIT)
    return evaluate(json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys))


def main():
    if sys.argv[1:] not in ([], ["--warn-only"]):
        print("Usage: verdict.py [--warn-only]", file=sys.stderr)
        return 2
    try:
        answer = parse(sys.stdin.buffer.read(LIMIT + 1))
    except (ValueError, RecursionError, TypeError):
        print("Invalid evidence. Check the schema, limits and event order.", file=sys.stderr)
        return 2
    print(json.dumps(answer, sort_keys=True))
    return 0 if answer["verdict"] == "SUPPORTED" or "--warn-only" in sys.argv[1:] else 1


if __name__ == "__main__":
    sys.exit(main())
