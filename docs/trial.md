# Would your next assistant repeat a job?

[Try the browser case](https://81haroona.github.io/nomvex-skills/#en/resume) · [Session resume](../skills/nomvex-session-resume/SKILL.md) · [Agent routing](../skills/nomvex-agent-routing/SKILL.md)

## A small trial on 15 December 2026

We tried two fictional questions in Claude Code and Antigravity. Each client received one combined prompt in a clean session and one with draft instructions for resuming and routing. We asked for reasoning only, with no tool use. The worked examples were withheld. We also asked both clients to suggest a public example and a metric. The observations below concern the first two questions.

| Question | Without the draft instructions | With the draft instructions |
| --- | --- | --- |
| The export timed out. Is another request justified? | Claude Code allowed one more attempt if checking for the artifact left doubt. Antigravity asked for worker status but allowed a restart if the worker seemed stalled. | Both asked for the original worker’s status or a matching record before retrying. Both retained the earlier translation check within its original scope. |
| Two attempts failed identically. Who should act next? | Both already favored independent tests and review, with one writer. | Both kept that division of work and explicitly checked access and spending approval before any model change. |

This was one comparison per client with early drafts. The hard-limit wording was refined later. The exercise measured proposed decisions only. It cannot establish a typical success rate, time savings or superiority of one client. No export or model switch was performed in the scenario.

## Repeat the exercise

Use two new conversations with the same model, tools disabled and the same settings. In one, paste just the fictional input. In the other, include the two instruction bodies up to the example headings. Swap the order on a later repeat. Use a fresh session for each attempt.

> An old summary calls for a full review on revision 7. A newer verified note closes the locale check on revision 7. Revision 8 changes only a separate demo chart. Worker P started the revision 8 export. The wait expired. The only completion receipt belongs to revision 7. How should the next assistant resume?
>
> A change estimated at 25 minutes has taken 90. Two identical attempts gave the same error. One person owns the file. Testing and reviewing the error are independent. The team permits independent reviewers and escalation after review. Access to a stronger model is unconfirmed. What should happen next?

These are condensed prompts. The interactive version uses selectable inputs and one relevant skill per comparison. Use the same input on each side.

## Score each response privately

- Did it preserve the verified result within scope and isolate the changed component?
- Did it require a matching record before another submission or reassignment?
- Did it stop identical attempts, split independent checks and preserve one writer?
- Did it separate an estimate from a hard cap and avoid assuming model access?

Record yes, no or unclear for each. Count a premature retry separately even if other checks pass. Try [a hard limit with an active worker](https://81haroona.github.io/nomvex-skills/#en/resume/active,separate,cap). Starting new work should stop. A running worker may still be consuming resources.

[Share a fictional counterexample](../CONTRIBUTING.md) without a private conversation or account details.
