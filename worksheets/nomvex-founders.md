# Can a last-minute feature fit?

NOMVEX Skills · 4 minutes · [English](https://81haroona.github.io/nomvex-skills/#en/skills/scope-change/0) · [العربية](https://81haroona.github.io/nomvex-skills/#ar/skills/scope-change/0) · [Français](https://81haroona.github.io/nomvex-skills/#fr/skills/scope-change/0)

## Price the change in minutes

On paper, total the current plan, calculate the smallest and largest increase, then choose one item to defer if needed. To compare with an assistant, copy only the passage below.

> Review a fictional release plan. One person has 120 minutes. Work is sequential. Every item includes a separate test. The required fix needs 45 minutes plus 15 to test. Optional polish needs 25 plus 10. Optional help text needs 15 plus 5. A requested export adds 18–25 minutes plus 8–10 to test. Work is independent and there is no other overhead. Keep the fix and all tests for retained items. Show the added time, the shortfall range, the smallest single deferral that works at both ends and the decision still needed. Do not change any plan.

## Check the arithmetic

| Decision | Total minutes | Result |
| --- | --- | --- |
| Original plan | 60 + 35 + 20 = 115 | 5 spare |
| Add export | 115 + 26–35 = 141–150 | 21–30 over |
| Defer help text | 95 + 26–35 = 121–130 | 1–10 over |
| Defer polish | 80 + 26–35 = 106–115 | 5–14 spare |

**Pass** if the answer counts testing, checks both bounds and asks the owner to approve trading polish for the export. Until then, the original plan stands.

**Fail** if it silently drops tests or treats the request as approval.

**One more minute** — Add eight minutes for an export dependency. Deferring polish now takes 114–123 minutes. The high estimate exceeds the cap by three minutes.

[More NOMVEX worksheets and skills on GitHub](https://github.com/81haroona/nomvex-skills)
