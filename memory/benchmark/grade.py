"""Grade one five-code reply on stdin without recording or echoing it."""
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
LIMIT = 128
TOTAL = 5


def answer_key(folder):
    prompt = (folder / "prompts.txt").read_text(encoding="ascii")
    key = json.loads((folder / "answers.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(prompt.encode("ascii")).hexdigest()
    if not isinstance(key, dict) or key.get("prompt_sha256") != digest:
        raise ValueError("Mismatched prompt")
    cases = key.get("cases")
    if not isinstance(cases, list) or len(cases) != TOTAL:
        raise ValueError("Incomplete key")
    for i, row in enumerate(cases, 1):
        if (not isinstance(row, dict) or type(row.get("case")) is not int
                or row["case"] != i or not isinstance(row.get("code"), str)
                or not re.fullmatch("[A-H]", row["code"])):
            raise ValueError("Invalid key")
    return [row["code"] for row in cases]


def grade(raw, folder=HERE):
    if len(raw) > LIMIT or not re.fullmatch(rb"[ \t\r\n]*[A-H](?:[ \t\r\n]+[A-H]){4}[ \t\r\n]*", raw):
        raise ValueError("Invalid reply")
    answers = raw.decode("ascii").split()
    key = answer_key(folder)
    misses = [i for i, pair in enumerate(zip(answers, key, strict=True), 1) if pair[0] != pair[1]]
    return dict(score=TOTAL - len(misses), total=TOTAL, passed=not misses, misses=misses)


def main():
    try:
        if len(sys.argv) != 1:
            raise ValueError("Expected stdin")
        result = grade(sys.stdin.buffer.read(LIMIT + 1))
    except (ValueError, OSError, RecursionError):
        print(json.dumps(dict(score=None, total=TOTAL, passed=False, misses=None,
                              error="Check the reply format, prompt and answer key.")))
        return 2
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
