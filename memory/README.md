# NOMVEX Memory

An assistant asks for an export and times out. A second assistant opens the project. Which fact would justify a second request?

[Try seven decisions in your browser](https://81haroona.github.io/nomvex-skills/memory.html#en) · [Français](https://81haroona.github.io/nomvex-skills/memory.html#fr) · [العربية](https://81haroona.github.io/nomvex-skills/memory.html#ar) · [Trial results](benchmark/trial.md)

This optional Python controller gives a **single trusted operator** a durable task journal across Claude Code, Antigravity and Codex sessions. It can block a duplicate action **before** a participating host dispatches it. The 17 Markdown skills work separately. Installing them does not run this controller.

## Try it offline

From a reviewed checkout with Python 3.11 or newer, run the following command. No packages, credentials or provider requests are needed.

```sh
python -B -m memory demo
```

Look for one local dispatch. The demo blocks a missing rule, blocks a different writer, reserves once, then opens the journal again. It refuses to dispatch pending work and refuses to repeat a verified result. The demo uses a temporary directory.

## Resume in a fresh session

Use fictional, non-sensitive labels. The following example creates a durable record. Run it once per task. Both limits are in seconds from creation, including time away.

```sh
python -B -m memory init example chart r8 --goal check-export --writer codex --rule revision --rule review --estimate 1200 --cap 1800
python -B -m memory board example
python -B -m memory attest example chart r8 1 revision sample-r8
python -B -m memory attest example chart r8 2 review sample-review
python -B -m memory reserve example chart r8 3 codex
python -B -m memory show example chart
python -B -m memory handoff example chart
```

The example reserves an attempt at version 4 without running an export. Keep the attempt ID. In another terminal under the same OS account, inspect `board` and `show`. Trying to reserve again at version 4 returns `CHECK_STATUS`. Version 3 returns `STALE_VERSION`. When the **fictional** matching receipt arrives, substitute the returned ID for ATTEMPT in the following command.

```sh
python -B -m memory observe example chart r8 4 ATTEMPT verified sample-receipt-r8
python -B -m memory history example chart
```

Each accepted change increments the version. Read the new version before the next change. Use `advance` only after verification, with a different revision and a reason. The task clock continues, and required evidence must be supplied again. Give a new, separately authorized task a fresh ID.

The board shows seconds to the first recorded evidence (including a rule attestation) and seconds to a verified result from task creation. A finished task stops accumulating elapsed time. The work decision still reflects the current clock. An expired budget cannot authorize a new action. Compare elapsed times only for similar tasks under the same conditions. A confirmed active worker should be monitored. A pending attempt with unknown status needs a status check.

## Share one checkpoint on purpose

Inspect `handoff` **before** sharing it. For the pending example at version 4, the next command sends one request to the selected CLI. Use the actual version if it changed.

```sh
python -B -m memory consult example chart r8 4 claude --share
```

A successful round trip records a ticket at version 5 and advice at 6. To consult another reviewer, inspect the new handoff, use its version and select `antigravity` or `codex`. Advice includes the previous reviewer's decision marker. The next reviewer must echo that marker and the new ticket. Even a valid START reply cannot authorize any action.

This optional step requires the selected, authenticated CLI and can consume plan quota or money. Check client settings and authorization first. Only the handoff fields, decision instructions and a receipt challenge are passed to the CLI. They include task labels, attempt, timing and prior advice. No proof contents or chat transcripts are requested. Provider configuration, retention and background behavior remain under the client's control. Review [the adapters](clients.py) before use. They reject known API overrides and request limited tools. These checks do not guarantee isolation or free use.

On an uncertain request, inspect `show` and the provider's status. Do not send another request to find out what happened. When the ticket is accounted for, record `abandon PROJECT TASK REV VERSION TICKET EVIDENCE` with that ticket and a local proof label. This clears only the consultation.

## What the controller enforces

| Situation | Decision |
| --- | --- |
| Missing rule, old revision, old version or wrong writer | Block the reservation. Every required rule must have a distinct entry. |
| A second process wants the same project and resource | Serialize the check and write. An unresolved attempt blocks that resource across task IDs. |
| No receipt or still active | Keep the original attempt ID and investigate it. A timeout is inconclusive. |
| Partial or conflicting effects | Require `reconcile` with new evidence before another attempt. |
| Confirmed failure | Require a different change and evidence of no effect or external deduplication via `retry`. |
| Same failure twice | Require a different reviewer. After three failures require a design review before more work. |
| Estimate exceeded | Require a time-limited `replan` before starting more work. The hard cap prevents new work. |
| Stop or time cap | Keep outstanding work visible. Allow recording of late observations. A stop cannot kill an external process. |

For failed observations, give the same underlying fault a stable label with `--failure-id`. Each attempt can then have a different proof ID. Without that option the evidence label doubles as the fault label.

The escalation policy records Sonnet → Opus → Fable 5.2 as operator-defined levels. Two matching failures, independent review and explicit permission for the next level are required. Switching levels consumes the approval. Availability, billing and actual model changes require separate verification. The Claude consultation adapter requests Sonnet. There is no automatic paid escalation.

## Connect a trusted host

Use `python -B -m memory --help` and each subcommand's help for arguments. `preflight` and `board` report eligibility. Only a successful reservation checks resource exclusivity and commits an attempt. A host should wrap the actual operation once.

```python
from memory.bridge import guarded
from memory.ledger import Ledger, scope

def run_once(dispatch):
    db = Ledger()
    state = db.get("example", "chart")
    reserved, result = guarded(db, scope(state), "codex", dispatch)
    return reserved["attempt"], result
```

The host supplies a trusted function taking an attempt ID and seconds remaining until the next applicable checkpoint or hard cap. The host must honor that timeout. The fixed bundle check passes it directly to the subprocess. Use that ID as the downstream idempotency key if supported. Validate the response against the original request before recording `observe`. A crash after reservation leaves the operation pending. External services can have additional failure modes. The journal cannot guarantee exactly-once effects.

For a real read-only job in a clean, trusted NOMVEX Skills checkout, initialize project `nomvex-skills`, task `verify-bundle` (or `verify-bundle-RELEASE` with a lowercase suffix) and revision equal to the full Git commit. Verify and attest the rules. Run `python -B -m memory verify-bundle PROJECT TASK REV VERSION codex`. It checks the revision and working tree, guards a fixed invocation of `tools/check.py`, checks the checkout again and records an output digest. It does not publish.

## Optional local Git check

Only in a trusted clone of this repository, review [git_gate.py](git_gate.py), then use `python -B -m memory.git_gate install`. It refuses an existing pre-commit hook or configured hooks directory. It installs a private snapshot for that checkout only. It checks staged filenames, file types, skill contents against the staged manifest, and whitespace. It does not scan every secret or authenticate a checksum published alongside changed files.

To protect a specific commit, stage the reviewed files, capture `git write-tree`, then initialize a unique task for `nomvex-skills` with that tree ID as revision, `--resource git-index --goal commit-index --rule tests --rule review`. Record the two actual checks, reserve, commit, compare the resulting tree with the reserved tree, then record the commit ID as evidence. An unfinished task blocks a different tree or an unreserved commit. Without such a task only the staged-file checks run. An expired or stopped attempt still needs reconciliation. If no commit occurred, confirm that fact before recording failure and stopping the task.

Use `python -B -m memory.git_gate remove` from the same reviewed version and environment to remove an unchanged installation. Remove before upgrading the snapshot. A local Git hook can be bypassed and does not apply to GitHub's web interface or other clones.

## Privacy and trust

The default database is `%LOCALAPPDATA%\NOMVEX\Memory\journal.sqlite3` on Windows, or `$XDG_STATE_HOME/nomvex-memory/journal.sqlite3` (default `~/.local/state/nomvex-memory/`) elsewhere. For CLI tasks, use `--home` before the command to select a private absolute directory outside Git. Keep it on a local disk under one protected OS account. The hook uses the default location. There is no cloud sync, encryption, or identity verification by the controller. A process with write access to the database can alter it.

The journal retains history. Use short opaque IDs of 1–63 lowercase letters, digits, periods, underscores and hyphens, beginning with a letter or digit. Never enter private names, contents, paths, credentials or personal information. Rule and reviewer labels are operator attestations. Keep original proof separately and verify it. Use [the safety guide](../SECURITY.md) for reporting.

[Run the evaluation](benchmark/README.md) · [Try four paired skill comparisons](../docs/challenges.md)
