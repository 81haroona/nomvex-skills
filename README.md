<p><img src="assets/nomvex.svg" width="72" height="72" alt="NOMVEX"></p>

# NOMVEX Skills

[العربية](docs/ar.md) · [Français](docs/fr.md) · [71 worked examples](https://81haroona.github.io/nomvex-skills/examples-en.html) · [Safety](SECURITY.md) · [Contribute](CONTRIBUTING.md)

**New in 1.2** · [Try seven Memory challenges](https://81haroona.github.io/nomvex-skills/memory.html#en) · [Run the local controller](memory/README.md) · [See the three-client trial](memory/benchmark/trial.md) · [Compare one skill with two](docs/challenges.md)

**Your AI assistant timed out. Should the next one run the job again?**

An export started on revision 8. The only receipt belongs to revision 7. A second request could duplicate the first. [Try the handoff](https://81haroona.github.io/nomvex-skills/resume-en.html) and change the export status. See what to keep, what to check and when to pause.

[![NOMVEX handoff showing why the original export needs a status check](assets/try-resume.png)](https://81haroona.github.io/nomvex-skills/resume-en.html)

**17 portable [Agent Skills](https://agentskills.io/specification)** with 71 fictional examples in English, French and Arabic. Each skill is one readable Markdown file. The examples work in your browser without an account or installation.

[Compare two answers](docs/trial.md) · [Check a release](https://81haroona.github.io/nomvex-skills/#en/release) · [Plan four tasks](https://81haroona.github.io/nomvex-skills/#en/plan) · [Browse all skills](https://81haroona.github.io/nomvex-skills/#en/skills)

Give your assistant only sanitized notes. The skills can propose a checkpoint or a review plan. They have no persistent memory, background monitoring, model switching or permission controls. Your client decides what it can do.

If this helps you catch a mistake, star the repository to find it again or [contribute a fictional case](CONTRIBUTING.md).

## Pick a challenge

Try one of these examples or download a short English worksheet with an answer key.

| For | Try in the browser | Worksheet |
| --- | --- | --- |
| Developers | [Resume without repeating a verified test](https://81haroona.github.io/nomvex-skills/developers-en.html) | [An interrupted export](https://github.com/81haroona/nomvex-skills/releases/download/v1.2.1/nomvex-developers.md) |
| Founders | [Fit a late request into 90 minutes](https://81haroona.github.io/nomvex-skills/founders-en.html) | [A change of scope](https://github.com/81haroona/nomvex-skills/releases/download/v1.2.1/nomvex-founders.md) |
| Creators | [Check a translated email](https://81haroona.github.io/nomvex-skills/creators-en.html) | [Missing template fields](https://github.com/81haroona/nomvex-skills/releases/download/v1.2.1/nomvex-creators.md) |
| Coaches | [Allocate equal time to three squads](https://81haroona.github.io/nomvex-skills/coaches-en.html) | [A five-squad rotation](https://github.com/81haroona/nomvex-skills/releases/download/v1.2.1/nomvex-coaches.md) |

GitHub counts [worksheet downloads](docs/downloads.md). Read the [source files](worksheets) here if you prefer.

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
| [Session resume](skills/nomvex-session-resume/SKILL.md) | Which verified checks still count, and could a retry duplicate the work? |
| [Agent routing](skills/nomvex-agent-routing/SKILL.md) | Who can review in parallel, and when should the owner stop or escalate? |
| [Rule check](skills/nomvex-rule-check/SKILL.md) | Which project instructions apply to this change, and what supports compliance? |
| [Device handoff](skills/nomvex-device-handoff/SKILL.md) | Did a form appear automatically on the device that held control? |
| [Scope change](skills/nomvex-scope-change/SKILL.md) | What has to move if a new request enters a fixed budget? |
| [Template check](skills/nomvex-template-check/SKILL.md) | Did a translated message keep the original fields and braces? |
| [Practice rotation](skills/nomvex-practice-rotation/SKILL.md) | Can all groups get equal playing time within the available rounds? |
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

Already use the [skills CLI](https://skills.sh/docs/cli)? List all 17 skills without installing them. This runs the external CLI and fetches the public repository. Set `DISABLE_TELEMETRY=1` in your environment to opt out of CLI telemetry.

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
gh skill preview 81haroona/nomvex-skills nomvex-session-resume@v1.2.1
gh skill install 81haroona/nomvex-skills nomvex-session-resume@v1.2.1 --agent claude-code --scope project
```

For another supported client, change the agent flag to `codex`, `antigravity-cli`, `github-copilot` or `cursor`. Check the installed files and use the client's skill selector. Avoid installing the same skill through multiple methods. For manual removal, remove only the folder you added.

### Install the full collection in Claude Code

If you want all 17 skills, inspect the [NOMVEX marketplace manifest](.claude-plugin/marketplace.json) first. In a compatible Claude Code session, the following command adds the publisher's GitHub marketplace and installs the collection.

```text
/plugin install nomvex-skills --marketplace 81haroona/nomvex-skills
```

The three plugin manifests share the same skills. Store listing, authentication and policy review are separate from local validation. Your assistant controls permissions, model processing, data retention and any usage charges. Give it only redacted material.

## Make the next example better

Find a case that a confident assistant gets wrong. Start with the [review cases](examples/cases.json). Send the smallest fictional input, what the answer missed and how to recognize a corrected answer. Contributions in English, French and Arabic are welcome.

[Apache 2.0](LICENSE) · [Attribution](NOTICE) · [Report a concern](SECURITY.md)
