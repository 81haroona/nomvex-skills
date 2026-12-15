# Safety and reporting

## What the skills contain

The distributed folders under `skills/` contain one Markdown file each. Their headers declare a name, description and license. No skill includes a script, tool approval, credential, hook, network client or MCP server. The plugin metadata points to those same folders. The Python utilities under `tools/` are separate and optional.

The instructions ask for sanitized excerpts and a response in chat. An instruction file cannot enforce permissions. Your assistant may have tools, additional instructions, retention settings or network access of its own. Start in a project with no credentials, disable unneeded tools and review what will be sent to your model provider. Do not paste raw logs, personal data or confidential source material.

## Optional local controller

[NOMVEX Memory](memory/README.md) runs separately from the skill folders and plugin manifests. Protect the local journal as unencrypted data. Use fictional labels for testing. Review the checkout, client executables and permissions before running code. A trusted operator controls the clock, evidence, writer identity and database. Do not grant untrusted code access to the ledger. An optional local hook checks staged filenames and hashes and can restrict managed commits. No hook installs on clone or plugin installation.

Only an explicit `consult --share` in the Memory CLI requests provider advice. Review the selected fields first. Account configuration may affect cost and retention. The relay rejects unexpected answers and never grants execution based on advice. Other commands, clients and external processes require their own controls. Do not attach journals to issues.

## Browser tools

The static site under `docs/` loads its scripts, styles and images from the same origin. GitHub serves these requests. Calculations run locally. The app does not upload pasted JSON, store it in browser storage or include it in a share link. Only use fictional or sanitized records. Reports, downloads and clipboard contents may include your data.

A copied link can include the example selection, handoff choices or all nine planner numbers. Review it before sharing. Pasting content into an assistant sends it to the service you chose. The skill files work independently of the website. The four worksheet links go to GitHub release assets. GitHub counts downloads. The app adds no user identifiers. No skill reads a previous chat, dispatches workers or changes models.

Several fictional cases deliberately ask for a real action, such as deleting a record. Use a clean conversation with tools disabled. The copy button includes a reminder and quotes the test input. These instructions alone cannot restrict an assistant's capabilities.

## Inspect a release

1. Check the repository owner, the release revision and the complete folder you intend to use. Reject unfamiliar files, links, automatic commands or unexpected configuration.
2. Compare the selected source file against [SHA256SUMS](SHA256SUMS) before installation. Some installers add metadata. Compare source bytes first.
3. Use a separate trusted copy of the checker when reviewing an untrusted change. A contributor can change both a file and its checksum. Hashes detect drift relative to a trusted revision. They do not authenticate the publisher.
4. Test with fictional notes. If the assistant asks for secrets, attempts a write or follows an instruction embedded in a source, stop that run. Remove the affected copy and report the behavior.

## Report a problem

Use [private vulnerability reporting](https://github.com/81haroona/nomvex-skills/security/advisories/new) if available. If you cannot open a private report, open a public issue requesting a private channel without disclosing sensitive details. Include the affected skill, release, client and a minimal safe example in the private report. Never send live credentials, exploit details in public or unredacted data.

Static validation is intentionally narrow. It checks structure, selected patterns, catalog consistency and hashes. Human review remains necessary for malicious meaning, omissions, privacy and system-specific behavior.
