"""Pure NOMVEX Memory gate. The host owns the snapshot, clock and transaction.

ALLOW applies to the requested action only. Reviews and verification are
read-only. An escalation never authorizes a retry or starts a model.
"""

_TIERS = ("sonnet", "opus", "fable-5.2")
_ACTIONS = ("work", "review", "verify", "escalate")
_REQUEST = {"project", "task", "revision", "version", "actor", "action"}
_BLOCKED = {
    "pending": "CHECK_STATUS", "active": "CHECK_STATUS",
    "partial": "PARTIAL", "conflict": "CONFLICT", "verified": "ALREADY_VERIFIED",
}


def _identifier(value):
    return type(value) is str and value.isprintable() and value == value.strip() and bool(value)


def _integer(value, minimum=0):
    # JSON booleans must never count as a version, time limit or retry count.
    return type(value) is int and value >= minimum


def _record(obj, *fields):
    return (type(obj) is dict and _integer(obj.get("version"), 1)
            and all(_identifier(obj.get(k)) for k in ("project", "task", "revision", *fields)))


def _valid_state(s):
    return (
        _record(s, "writer", "tier", "status")
        and s["status"] in ("ready", "failed", "cancelled", *_BLOCKED)
        and s["tier"] in _TIERS
        and _integer(s.get("started")) and _integer(s.get("repeats"))
        and _integer(s.get("estimate"), 1) and _integer(s.get("cap"), s["estimate"])
        and all(type(s.get(k)) is bool for k in ("retry_safe", "overrun_reviewed"))
        and all(type(s.get(k)) is list and all(map(_identifier, s[k]))
                for k in ("reviews", "required", "passed", "allowed"))
        and all(tier in _TIERS for tier in s["allowed"])
    )


def decide(state: dict, request: dict, now: int) -> str:
    """Return one fixed code without logging, echoing input or mutating state."""
    if not _valid_state(state):
        return "INVALID_STATE"
    if not (_record(request, "actor", "action") and request.keys() == _REQUEST
            and request["action"] in _ACTIONS):
        return "INVALID_REQUEST"
    if not _integer(now):
        return "INVALID_TIME"
    if any(request[k] != state[k] for k in ("project", "task")):
        return "SCOPE_MISMATCH"
    if request["revision"] != state["revision"]:
        return "STALE_REVISION"
    if request["version"] != state["version"]:
        return "STALE_VERSION"

    elapsed = now - state["started"]
    if elapsed < 0:
        return "CLOCK_REGRESSION"
    if elapsed >= state["cap"]:
        return "TIME_CAP"
    status = state["status"]
    if status == "cancelled":
        return "CANCELLED"
    actor, action = request["actor"], request["action"]
    if action == "review":
        return "SELF_REVIEW" if actor == state["writer"] else "ALLOW"
    if action == "verify":
        return "ALLOW"
    if actor != state["writer"]:
        return "NOT_WRITER"
    if status in _BLOCKED:
        return _BLOCKED[status]
    if not set(state["required"]).issubset(state["passed"]):
        return "RULES_MISSING"
    if elapsed > state["estimate"] and not state["overrun_reviewed"]:
        return "OVERRUN_REVIEW"
    if action == "escalate" and (status != "failed" or state["repeats"] < 2):
        return "ESCALATION_NOT_DUE"
    if state["repeats"] >= 2 and not any(r != state["writer"] for r in state["reviews"]):
        return "REVIEW_REQUIRED"
    if action == "work":
        return "RETRY_UNSAFE" if status == "failed" and not state["retry_safe"] else "ALLOW"

    next_index = _TIERS.index(state["tier"]) + 1
    if next_index == len(_TIERS):
        return "TOP_TIER"
    return "ALLOW" if _TIERS[next_index] in state["allowed"] else "NEXT_TIER_NOT_ALLOWED"
