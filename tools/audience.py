"""Compare GitHub release asset downloads, not unique people or installations.

Save the REST release object for v1.1.0, v1.2.0 or v1.2.1 at each observation. Capture times
separately. Do not infer the measurement window from asset timestamps.
"""
import json
from pathlib import Path
import sys

TAGS = ("v1.1.0", "v1.2.0", "v1.2.1")
TRACKS = ("developers", "founders", "creators", "coaches")
NAMES = {f"nomvex-{track}.md": track for track in TRACKS}
LIMIT = 4 * 1024 * 1024
MAX_SAFE = 2**53 - 1
USAGE = "Usage: python tools/audience.py [--baseline PREVIOUS.json] < CURRENT.json"


def require(condition):
    if not condition:
        raise ValueError("Invalid snapshot")


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def integer(value, minimum=1):
    require(type(value) is int and minimum <= value <= MAX_SAFE)
    return value


def invalid_constant(_):
    raise ValueError("Non-standard JSON")


def snapshot(stream):
    raw = stream.read(LIMIT + 1)
    require(len(raw) <= LIMIT)
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields,
                      parse_constant=invalid_constant)
    require(isinstance(data, dict) and data.get("tag_name") in TAGS)
    require(data.get("draft", False) is False)
    release_id = integer(data.get("id"))
    require(isinstance(data.get("assets"), list))
    tracks, names, ids = {}, set(), set()
    for asset in data["assets"]:
        require(isinstance(asset, dict))
        name = asset.get("name")
        require(isinstance(name, str) and name and name == name.strip())
        asset_id = integer(asset.get("id"))
        require(name.casefold() not in names and asset_id not in ids)
        names.add(name.casefold())
        ids.add(asset_id)
        if name not in NAMES:
            continue
        require(asset.get("state") == "uploaded")
        key = (data["tag_name"], release_id, asset_id, integer(asset.get("size")))
        tracks[NAMES[name]] = (key, integer(asset.get("download_count"), 0))
    require(len(tracks) == len(TRACKS))
    return tracks


def summarize(current, baseline=None):
    """Only matching release ID, asset ID and size permit a count difference."""
    report = {}
    for track in TRACKS:
        key, count = current[track]
        status, delta = "no-baseline", None
        if baseline is not None:
            old_key, old_count = baseline[track]
            if key != old_key:
                status = "replaced"
            elif count < old_count:
                status = "unknown"
            else:
                status, delta = "comparable", count - old_count
        report[track] = {"downloads": count, "delta": delta, "status": status}
    return report


def main(args):
    if args in (["--help"], ["-h"]):
        print(__doc__, USAGE, sep="\n")
        return 0
    if args and (len(args) != 2 or args[0] != "--baseline"):
        print(USAGE, file=sys.stderr)
        return 2
    try:
        baseline = None
        if args:
            path = Path(args[1])
            require(not args[1].replace("\\", "/").startswith("//") and path.is_file())
            with path.open("rb") as stream:
                baseline = snapshot(stream)
        current = snapshot(sys.stdin.buffer)
    except (ValueError, RecursionError, OSError, OverflowError):
        print("Invalid or unreadable release snapshot. Check the four uploaded assets.",
              file=sys.stderr)
        return 2
    print(json.dumps(summarize(current, baseline), separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
