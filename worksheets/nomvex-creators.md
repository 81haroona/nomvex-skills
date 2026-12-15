# Catch a broken campaign template before publishing

NOMVEX Skills · 3 minutes · [English](https://81haroona.github.io/nomvex-skills/#en/skills/template-check/0) · [العربية](https://81haroona.github.io/nomvex-skills/#ar/skills/template-check/0) · [Français](https://81haroona.github.io/nomvex-skills/#fr/skills/template-check/0)

## Audit a rewrite

Circle each complete placeholder on paper. Tally each spelling separately. To compare with an assistant, copy only the passage below.

> Review these fictional messages without sending anything. Keep every placeholder exactly as written in the source, including case, braces and repetition. Count each whole token once. Reordering is allowed. Report missing, extra or altered tokens for A and B, then offer a corrected B.
>
> Source — Hi {name}. Watch the clip at {{link}}. Save {{link}} for later.
>
> A — Save {{link}} for later, {name}. Watch now at {{link}}.
>
> B — Hi {name}. Watch the clip at {link}. Save {{link}} for later, {name}.

## Reveal the counts

| Message | `{name}` | `{{link}}` | Unexpected `{link}` | Verdict |
| --- | --- | --- | --- | --- |
| Source | 1 | 2 | 0 | Reference |
| A | 1 | 2 | 0 | Pass |
| B | 2 | 1 | 1 | Fail |

**Repair B** — Hi {name}. Watch the clip at {{link}}. Save {{link}} for later.

**Pass** if the review accepts A, flags B’s extra name and altered link, then restores exactly one name and two double-braced links. The inner characters of a double-braced link never count as a second token.

**Fail** if it silently changes the placeholders or fills them with real details.

**One more minute** — Replace the last `{{link}}` in A with `{{Link}}`. The placeholder total stays at three, but the case change breaks the match.

[More NOMVEX worksheets and skills on GitHub](https://github.com/81haroona/nomvex-skills)
