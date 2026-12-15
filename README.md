<p><img src="assets/nomvex.svg" width="72" height="72" alt="NOMVEX"></p>

# NOMVEX Skills

[العربية](docs/ar.md) · [Français](docs/fr.md) · [43 worked examples](https://81haroona.github.io/nomvex-skills/examples-en.html) · [Safety](SECURITY.md) · [Contribute](CONTRIBUTING.md)

**A deployment passed. Can a customer actually download the receipt?**

Ten portable [Agent Skills](https://agentskills.io/specification) for developers and teams who want to check a claim before acting on it. Each skill fits in one readable Markdown file and asks for sanitized excerpts. No shell commands, credentials, hooks, tracking code or runtime dependencies inside the skills.

**[Try the release check](https://81haroona.github.io/nomvex-skills/#en/release)** · [Plan four tasks](https://81haroona.github.io/nomvex-skills/#en/plan) · [Browse 10 skills and 43 examples](https://81haroona.github.io/nomvex-skills/#en/skills)

No account or installation needed. Change the phone result from “Only the menu opened” to “Correct file downloaded” and watch the verdict change. [Try a case where a retry hides a failure.](https://81haroona.github.io/nomvex-skills/#en/release/live,pass,retry)

[![NOMVEX release check showing a missing mobile download test](assets/try-release.png)](https://81haroona.github.io/nomvex-skills/#en/release)

If a skill helped you catch a mistake, star the repository to find it again or [contribute a case](CONTRIBUTING.md) to help the next person.

## Try it in a minute

Read [Release verdict](skills/nomvex-release-verdict/SKILL.md). Give your assistant that instruction file and the example below, or select the skill in your client. No repository access is needed.

> Can we say receipt downloads work on desktop and mobile in production?
> A. The build for r42 passed.
> B. Production activated r42.
> C. A desktop running r42 downloaded the correct receipt.
> D. A phone running r42 opened the menu.

**Expected answer — UNKNOWN.** The desktop result supports one device. The phone opened a menu. Ask for the receipt download on the phone running r42.

| Change one observation | Expected result |
| --- | --- |
| The phone downloads the correct file on r42 | SUPPORTED for the two observed clients |
| A retry works after a corrupt file in the same window | HOLD until the conflict is resolved |
| The phone used a cached r41 bundle | UNKNOWN for mobile on r42 |
| Production rolls back to r41 | HOLD for the claim that r42 is live |

Prefer a reproducible check? The optional [offline checker](docs/checker.md) evaluates a small JSON record with Python's standard library. The skills never launch it.

```sh
python3 -B tools/verdict.py --warn-only < examples/release.json
```

## Choose a skill

| Skill | Question it answers |
| --- | --- |
| [Release verdict](skills/nomvex-release-verdict/SKILL.md) | Which parts of a release claim have direct evidence? |
| [Reproduction matrix](skills/nomvex-repro-matrix/SKILL.md) | Which single change separates two possible causes? |
| [Handoff review](skills/nomvex-review-handoff/SKILL.md) | What did a second reviewer actually verify? |
| [Sprint budget](skills/nomvex-sprint-budget/SKILL.md) | Which fixes fit once verification time is included? |
| [Constrained selection](skills/nomvex-constraint-pick/SKILL.md) | Which subset of up to four options wins, and where does the choice change? |
| [Source check](skills/nomvex-source-check/SKILL.md) | Do three articles repeat one claim, or offer independent evidence? |
| [Meaning check](skills/nomvex-meaning-check/SKILL.md) | Did a translation between Arabic, French and English turn “might” into “will”? |
| [Project brief](skills/nomvex-project-brief/SKILL.md) | Which target dates have actually been approved? |
| [Content test](skills/nomvex-content-test/SKILL.md) | Which campaign metric is comparable across two versions? |
| [Volleyball review](skills/nomvex-volley-review/SKILL.md) | Which receiving rallies count toward side-out? |

## Install only what you need

Already use the [skills CLI](https://skills.sh/docs/cli)? List the ten skills without installing them. This runs the external CLI and fetches the public repository. Set `DISABLE_TELEMETRY=1` in your environment to opt out of CLI telemetry.

```sh
npx skills@1.11.0 add 81haroona/nomvex-skills --list
```

To select one skill, replace `--list` with `--skill nomvex-meaning-check` and review the proposed destinations. Pick only one installation method.

For a project-scoped manual install, inspect the chosen release, then copy one folder from `skills/` into the location below. Keep its folder name. If that path already exists, compare versions before replacing anything.

| Client | Example destination |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/nomvex-release-verdict/SKILL.md` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) and [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/nomvex-release-verdict/SKILL.md` |

With a recent [GitHub CLI](https://cli.github.com/manual/gh_skill_install), preview one version before installing it. Run the install command in the intended project. Use a reviewed full commit ID in place of the tag for an immutable reference.

```sh
gh skill preview 81haroona/nomvex-skills nomvex-release-verdict@v1.0.0
gh skill install 81haroona/nomvex-skills nomvex-release-verdict@v1.0.0 --agent claude-code --scope project
```

For another supported client, change the agent flag to `codex`, `antigravity-cli`, `github-copilot` or `cursor`. Check the installed files and use the client's skill selector. Avoid installing the same skill through multiple methods. For manual removal, remove only the folder you added.

### Install the full collection in Claude Code

If you want all ten skills, inspect the [NOMVEX marketplace manifest](.claude-plugin/marketplace.json) first. In a compatible Claude Code session, the following command adds the publisher's GitHub marketplace and installs the collection.

```text
/plugin install nomvex-skills --marketplace 81haroona/nomvex-skills
```

The three plugin manifests share the same skills. Store listing, authentication and policy review are separate from local validation. Your assistant controls permissions, model processing, data retention and any usage charges. Give it only redacted material.

## Make the next example better

Find a case that a confident assistant gets wrong. Start with the [review cases](examples/cases.json). Send the smallest fictional input, what the answer missed and how to recognize a corrected answer. Contributions in English, French and Arabic are welcome.

[Apache 2.0](LICENSE) · [Attribution](NOTICE) · [Report a concern](SECURITY.md)
