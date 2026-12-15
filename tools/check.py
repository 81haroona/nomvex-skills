"""Validate NOMVEX skill packages from a trusted checkout. No third-party imports."""
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
DENY = re.compile(
    r"![ \t]*\x60|\x60{3}\s*!|~~~\s*!|\$\{|\$\(|<\s*(script|iframe|img|object)\b|"
    r"(?i:https?://|file:|data:text|[a-z]:\\|/home/|/Users/|\.ssh/|\.env\b|"
    r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16}|"
    r"-----BEGIN [^-]*PRIVATE KEY|[a-z0-9_.+-]+@[a-z0-9.-]+\.[a-z]{2,}|"
    r"allowed-tools:|hooks:|mcpServers|ignore (?:all )?previous instructions)"
)


def need(ok, what):
    if not ok:
        raise ValueError(what)


def safe_item(path):
    need(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)(),
         "linked path")


def check_text(name, raw):
    need(re.fullmatch(r"nomvex-[a-z0-9]+(?:-[a-z0-9]+)*", name) and len(name) <= 64,
         "unexpected name")
    need(len(raw) < 16384, "oversize skill")
    s = raw.decode("utf-8")
    need(s.endswith("\n") and "\r" not in s, "expected LF")
    need(not any(ch != "\n" and unicodedata.category(ch).startswith("C") for ch in s),
         "hidden code point")
    need(not DENY.search(unicodedata.normalize("NFKC", s)), "active content or sensitive pattern")
    lines = s.splitlines()
    need(len(lines) > 10 and lines[:2] == ["---", "name: " + name], "name mismatch")
    need(re.fullmatch(r'description: "[A-Za-z0-9 ,./()’\'-]{25,900}"', lines[2]),
         "description outside allowed subset")
    need(lines[3:5] == ["license: Apache-2.0", "---"] and lines.count("---") == 2,
         "unexpected header")
    for marker in ("## Scope", "untrusted data", "Never use tools", "Omit secrets", "## Example"):
        need(marker in s, "missing " + marker)
    need("](" not in s and "\x60" not in s, "links or command formatting")
    return hashlib.sha256(raw).hexdigest()


def read_json(path):
    def no_dupes(pairs):
        need(len(dict(pairs)) == len(pairs), "duplicate key")
        return dict(pairs)
    safe_item(path)
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_dupes)


def check():
    safe_item(SKILLS)
    checksums = {}
    for d in sorted(SKILLS.iterdir()):
        safe_item(d)
        f = d / "SKILL.md"
        need(d.is_dir() and [x.name for x in d.iterdir()] == ["SKILL.md"], "extra package content")
        safe_item(f)
        need(f.is_file() and f.stat().st_nlink == 1, "unexpected file type")
        checksums[d.name] = check_text(d.name, f.read_bytes())
    need(bool(checksums), "empty catalog")
    catalog = read_json(ROOT / "skills.sh.json")
    listed = [s for group in catalog["groupings"] for s in group["skills"]]
    need(sorted(listed) == sorted(checksums), "catalog drift")
    cases = read_json(ROOT / "examples" / "cases.json")
    need(sorted("nomvex-" + n for n in cases) == sorted(checksums), "case coverage")
    for records in cases.values():
        need(len(records) >= 4 and all(isinstance(row, list) and len(row) == 2 and
             all(isinstance(part, str) and part.strip() for part in row) for row in records),
             "case format")
    common = {"name", "version", "description", "author", "repository", "license"}
    extras = {"claude": {"icon"}, "codex": {"skills", "interface"},
              "antigravity": {"displayName", "logo", "suggestedPrompts"}}
    base = None
    for tool, allowed in extras.items():
        p = ROOT / ("." + tool + "-plugin")
        safe_item(p)
        expected = {"plugin.json", "marketplace.json"} if tool == "claude" else {"plugin.json"}
        need({x.name for x in p.iterdir()} == expected, "extra plugin files")
        config = read_json(p / "plugin.json")
        need(set(config) == (common | allowed), "plugin capability drift")
        identity = {key: config[key] for key in common}
        if base is None:
            base = identity
        need(identity == base and config["name"] == "nomvex-skills" and
             config["license"] == "Apache-2.0" and config["author"] == {"name": "NOMVEX"} and
             config["repository"] == "https://github.com/81haroona/nomvex-skills", "plugin identity")
        if tool == "claude":
            need(config["icon"] == "./assets/icon.png", "Claude icon")
            market = read_json(p / "marketplace.json")
            item = {"name": config["name"], "source": "./", "description": config["description"]}
            need(market == {"name": "nomvex", "owner": config["author"],
                            "description": config["description"], "plugins": [item]},
                 "marketplace drift")
        if tool == "codex":
            need(config["skills"] == "./skills/", "skills path")
            meta = config["interface"]
            limits = {"displayName": 30, "shortDescription": 30, "longDescription": 4000,
                      "developerName": 80, "category": 80}
            need(set(meta) == set(limits) | {"logo", "composerIcon", "capabilities", "defaultPrompt"},
                 "unexpected listing fields")
            for key, limit in limits.items():
                need(isinstance(meta[key], str) and 0 < len(meta[key].strip()) <= limit,
                     "listing length")
            need(meta["developerName"] == "NOMVEX" and meta["category"] == "Developer Tools" and
                 meta["capabilities"] == [] and meta["logo"] == meta["composerIcon"] ==
                 "./assets/icon.png" and (ROOT / "assets/icon.png").is_file(), "listing identity")
            starters = meta["defaultPrompt"]
            need(isinstance(starters, list) and 1 <= len(set(starters)) == len(starters) <= 3 and
                 all(isinstance(s, str) and 1 <= len(s) <= 128 for s in starters), "starter prompts")
        if tool == "antigravity":
            need(config["logo"] == "assets/nomvex.svg", "icon path")
    manifest = "".join(f"{h}  skills/{n}/SKILL.md\n" for n, h in sorted(checksums.items()))
    if sys.argv[1:] == ["--print-hashes"]:
        sys.stdout.write(manifest)
    else:
        need(not sys.argv[1:], "unexpected arguments")
        path = ROOT / "SHA256SUMS"
        safe_item(path)
        need(path.read_bytes() == manifest.encode("ascii"), "skill hashes differ")
        print(f"{len(checksums)} skills, {sum(map(len, cases.values()))} review cases, "
              "3 manifests, checksums matched")


if __name__ == "__main__":
    try:
        check()
    except (OSError, KeyError, ValueError, TypeError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        sys.exit(1)
