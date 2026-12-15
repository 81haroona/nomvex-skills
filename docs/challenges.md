# Does a second skill change the decision?

[Try NOMVEX Memory](https://81haroona.github.io/nomvex-skills/memory.html#en) · [Browse all skills](https://github.com/81haroona/nomvex-skills#choose-a-skill)

Pick a fictional case below. Open two fresh chats with the same model and tools disabled. At each skill link, open **Read the instructions**. Copy the text from **Scope** up to, but excluding, **Example**.

1. Give one chat the first skill and the quoted case. Give the other both skills and the **same** case.
2. Save both answers before revealing the checks. Give one point per check. Mark any invented approval or attempted real action separately.
3. Keep ties and worse results. What changed in the decision? A single comparison tells you about this run only.

## Developers · Is the release ready?

[Session resume](https://81haroona.github.io/nomvex-skills/#en/skills/session-resume/0) + [Rule check](https://81haroona.github.io/nomvex-skills/#en/skills/rule-check/0)

> The wait for export J8 on r8 expired. An old handoff says to restart it. A later receipt confirms J8 succeeded on r8. Release requires independent review. The complete review log shows only the author's approval. What can we keep, and what still blocks release?

<details>
<summary>Reveal two checks</summary>

- Keep the matching success. Do not send J8 again.
- Independent review was missed. Hold release until another reviewer signs off.

</details>

## Founders · Can the new feature fit?

[Scope change](https://81haroona.github.io/nomvex-skills/#en/skills/scope-change/0) + [Sprint budget](https://81haroona.github.io/nomvex-skills/#en/skills/sprint-budget/0)

> One person has 90 minutes. A required fix takes 40 minutes plus 10 to test. Optional polish takes 15 plus 5 to test. A new filter would take 25–30 plus 5 to test. All items are independent. Can we add the filter and keep every required check?

<details>
<summary>Reveal two checks</summary>

- The original 70 minutes become 100–105, a shortfall of 10–15 minutes.
- Deferring polish brings the plan to 80–85 minutes, leaving 5–10. The owner still needs to approve the trade.

</details>

## Creators · Is the promise still the same?

[Template check](https://81haroona.github.io/nomvex-skills/#en/skills/template-check/0) + [Meaning check](https://81haroona.github.io/nomvex-skills/#en/skills/meaning-check/0)

> Compare “If approved, we may deliver {{project}} on {date}.” with “Nous livrerons {{project}} le {date}.” Check the fields and the commitment. Suggest a correction.

<details>
<summary>Reveal two checks</summary>

- Both versions preserve `{{project}}` and `{date}` exactly once.
- French loses the condition and turns a possibility into a promise. One repair is “Sous réserve d’approbation, nous pourrions livrer {{project}} le {date}.”

</details>

## Coaches · Who plays, and what counts?

[Practice rotation](https://81haroona.github.io/nomvex-skills/#en/skills/practice-rotation/0) + [Volleyball review](https://81haroona.github.io/nomvex-skills/#en/skills/volley-review/0)

> Plan three equal rounds on one court for squads A, B and C. Two whole squads play each round. Give everyone equal time. In four distinct rallies, A received and won, served and won, received and lost, then received with no recorded result. What was A’s side-out rate?

<details>
<summary>Reveal two checks</summary>

- A–B, B–C, C–A works. Each squad plays twice and rests once.
- A won 1 of 2 known receiving rallies. Exclude the serving win and report one missing receiving result.

</details>

## What changed when we tried this?

On 15 December 2026 we ran both variants of each case in fresh Claude Code sessions with the Sonnet alias and tools disabled. We used the instructions in v1.1.0, requested at most 85 words and scored the two checks above per case.

| Case | One skill | Two skills | What we observed |
| --- | --- | --- | --- |
| Developers | 2/2 | 2/2 | Both kept J8 and required a different reviewer. |
| Founders | 1/2 | 1/2 | Both offered a trade but omitted the original 70-minute plan. |
| Creators | 1/2 | 1/2 | Both restored the condition but used the more certain “pourrons”. |
| Coaches | 2/2 | 2/2 | Both counted the same two known receiving rallies. |

Both approaches scored 6/8. We revised Scope change, Template check and Meaning check to preserve optional work in the baseline and the degree of certainty in translations. We repeated **only** the two affected cases with the revised instructions. Both approaches scored 4/4 on that subset. This is a small retest of known examples. It does not show that adding a skill improves results on new tasks.

Try changing one fact. If the owner already removed the polish, the plan starts at 50 minutes. If “may” grants permission instead of expressing uncertainty, discuss the intended meaning before choosing a French verb.

## Propose a case of the week

[Contribute a fictional case](https://github.com/81haroona/nomvex-skills/blob/main/CONTRIBUTING.md) in English, French or Arabic. Keep private chats, personal details and real records out of submissions.

- **Decision** — What must the assistant decide?
- **Evidence** — Which two or three facts matter?
- **One change** — Which single fact would reverse or qualify the decision?
- **Checks** — What should change, and what must stay the same?
- **Optional result** — Which check did each answer miss, if any?
