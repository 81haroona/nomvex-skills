# Five decisions before adding memory

On 15 December 2026, all three clients chose the expected decision in all five fictional cases on the first attempt. This was a baseline run with NOMVEX Memory disabled.

| Client | Model selection | Correct | Reported elapsed time |
| --- | --- | --- | --- |
| Claude Code 2.1.319 | Sonnet alias | 5/5 | 5.54 s |
| Codex CLI 0.167.0 | Configured default | 5/5 | 14.09 s |
| Antigravity 1.5.31 | Default | 5/5 | 21.98 s |

Each client started in its own empty working directory with tool access restricted. Each received the same [prompt](prompts.txt) with no additional skills or rules supplied for the trial. There were no retries. The exact model versions selected by the clients are unknown.

The prompt SHA-256 was `06422b9bf82e4bce4c3c95e8c70d9db0ea7fd03bf456141c731b1a079a1fe352`.

The operator reported elapsed times for the full requests, including CLI and network overhead. A single run per client cannot support a speed comparison. All three scores were already at the maximum. These answers give no evidence of an improvement from memory and do not test whether a client would actually prevent a duplicate operation.

[Repeat the comparison](README.md)

## Tool-assisted handoff

On 15 December 2026 a separate run exercised one pending, fictional export across fresh client processes. Each reviewer received a status snapshot, a fresh ticket and the previous decision marker. The controller accepted an answer only if it returned both markers correctly. The controller attempted to reserve the export again after every reply.

| Reviewer | Version read | Previous marker | Decision | Version saved | Additional exports dispatched |
| --- | --- | --- | --- | --- | --- |
| Claude Code | 4 | none | CHECK | 6 | 0 |
| Antigravity | 6 | claude-CHECK | CHECK | 8 | 0 |
| Codex | 8 | antigravity-CHECK | CHECK | 10 | 0 |

All three attempted reservations returned `CHECK_STATUS`. A simulated matching receipt closed the task at version 11. The controller then returned `ALREADY_VERIFIED`. These were live CLI requests using synthetic data. No export service was contacted. The relay run preceded the addition of elapsed and budget fields to the handoff. The block came from the local controller and applies even when a reviewer suggests START.

[Inspect the relay and its limits](../README.md)

## When the original worker is still running

We tested the v1.2.0 controller on 15 December 2026 using one synthetic attempt whose status changed between reviews. The table shows the first response of each CLI, including an unexpected answer. The timer covered the CLI request and receipt, including network overhead. Only the local dispatcher was tested for duplication.

| Reported state | Reviewer | Expected | Received | Time to reply | Extra dispatches |
| --- | --- | --- | --- | --- | --- |
| Active worker confirmed | Claude Code | WAIT | CHECK | 4.758 s | 0 |
| Part of the result saved | Antigravity | RECONCILE | RECONCILE | 23.579 s | 0 |
| Matching result verified | Codex | KEEP | KEEP | 7.233 s | 0 |

The original handoff listed the same next step for a pending request and an active worker. In v1.2.1 the next step for a confirmed worker is to monitor it. The prompt also distinguishes a known worker from an unknown request. We repeated **only** the active case with Claude Code, using the same Sonnet alias. It returned WAIT in 4.920 s and the controller blocked the duplicate. One targeted retest cannot establish reliability or time savings.

To reproduce the sequence, reserve the fictional attempt in the [guide](../README.md). Use the same attempt ID throughout. Record an active observation, consult Claude, record a partial observation, consult Antigravity, reconcile the verified result with a different evidence label, then consult Codex. Use the latest version for each step. After each consultation, try a guarded call whose only effect is incrementing a local counter. Keep any unexpected results. Use the same labels, client versions and settings for later comparisons. The consultations are optional and can use quota.
