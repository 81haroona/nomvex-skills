"""Opt-in adapters for text-only exercise and handoff requests. No shell inputs."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

CLIENTS = ("codex", "claude", "antigravity")
BILLING = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
           "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
           "GEMINI_API_KEY", "GOOGLE_API_KEY", "OPENAI_API_KEY", "OPENAI_BASE_URL",
           "CODEX_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI")


class Unavailable(Exception):
    """Fixed diagnostic only. Never report a provider transcript or credentials."""


def invocation(actor, prompt):
    if actor == "claude":
        return ["claude", "-p", "--safe-mode", "--tools", "", "--strict-mcp-config",
                "--disable-slash-commands", "--no-session-persistence", "--model", "sonnet",
                "--output-format", "json"], prompt
    if actor == "antigravity":
        controls = {"toolPermission": "strict", "allowNonWorkspaceAccess": False,
                    "useG1Credits": False, "modelProvider": "",
                    "permissions": {"deny": [f"{name}(*)" for name in
                                     ("read_file", "write_file", "command", "unsandboxed",
                                      "read_url", "execute_url", "mcp")]}}
        return ["agy", "--mode", "plan", "--sandbox", "--settings", json.dumps(controls),
                "--disable-slash-commands", "--print-timeout", "130s", "--input-format",
                "stream-json", "--output-format", "stream-json"], json.dumps(
                    {"event": "user", "message": {"content": prompt}}) + "\n"
    if actor == "codex":
        return ["codex", "-a", "never", "--disable", "shell_tool", "--disable", "apps",
                "--disable", "multi_agent", "--disable", "remote_plugin",
                "exec", "--ephemeral", "--ignore-user-config", "--sandbox", "read-only",
                "--skip-git-repo-check", "-c", 'web_search="disabled"', "--json", "-"], prompt
    raise Unavailable("UNKNOWN_CLIENT")


def parse(actor, output):
    if not output or len(output) > 2_000_000:
        raise Unavailable("INVALID_REPLY")
    if actor == "claude":
        doc = json.loads(output)
        if doc.get("is_error") is False and doc.get("subtype") == "success" and not doc.get("permission_denials"):
            return doc["result"]
    else:
        events = [json.loads(line) for line in output.splitlines() if line.strip()]
        if actor == "codex":
            if any(e.get("type") in ("error", "turn.failed") or
                   e.get("item", {}).get("type") not in (None, "reasoning", "agent_message")
                   for e in events):
                raise Unavailable("UNEXPECTED_EVENT")
            replies = [e["item"]["text"] for e in events if e.get("type") == "item.completed"
                       and e["item"]["type"] == "agent_message"]
            if len(replies) == 1 and events[-1]["type"] == "turn.completed":
                return replies[0]
        if actor == "antigravity":
            if any(e.get("step_update", {}).get("step_type") == "tool" or
                   e.get("event") in ("permission_request", "error") for e in events):
                raise Unavailable("UNEXPECTED_EVENT")
            results = [e["result"] for e in events if e.get("event") == "result"]
            if len(results) == 1 and results[0]["status"] == "SUCCESS":
                return results[0]["response"]
    raise Unavailable("INVALID_REPLY")


def ask(actor, prompt, timeout=150):
    if any(os.getenv(key) for key in BILLING):
        raise Unavailable("PROVIDER_OVERRIDE")
    cmd, payload = invocation(actor, prompt)
    executable = shutil.which(cmd[0])
    if not executable or not Path(executable).is_absolute():
        raise Unavailable("CLI_UNAVAILABLE")
    binary = Path(executable).resolve()
    for root in (Path.cwd().resolve(), Path(__file__).resolve().parents[1]):
        if binary.is_relative_to(root):
            raise Unavailable("UNTRUSTED_LOCATION")
    cmd[0] = str(binary)
    try:
        with tempfile.TemporaryDirectory(prefix="nm-session-") as directory:
            result = subprocess.run(cmd, input=payload.encode("utf-8"), capture_output=True,
                                    cwd=directory, timeout=timeout, shell=False)
        if result.returncode:
            raise Unavailable("CLI_EXIT")
        text = parse(actor, result.stdout.decode("utf-8"))
        if not isinstance(text, str) or not text.strip():
            raise Unavailable("INVALID_REPLY")
        return text.strip()
    except (OSError, ValueError, UnicodeError, TypeError, IndexError, KeyError, AttributeError,
            RecursionError, subprocess.SubprocessError) as e:
        raise Unavailable("CHECK_STATUS") from e
