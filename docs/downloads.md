# Count worksheet downloads

Each [release worksheet](https://github.com/81haroona/nomvex-skills/releases/tag/v1.2.1) is a separate file. Its [GitHub download count](https://docs.github.com/en/rest/releases/assets#get-a-release-asset) is an interest signal for that topic. It can include repeat downloads and bots. Reading a source file in the repository is a different action. There is no measure of a reader's identity, occupation, installation, success or reason for starring the repository.

## Compare two observations

If you use GitHub CLI, these optional commands read public release metadata. Run them in a trusted checkout using a POSIX shell and fresh local filenames. Keep the two observation times in UTC and the snapshots outside the repository.

```sh
gh api repos/81haroona/nomvex-skills/releases/tags/v1.2.1 > ../first.json
python3 -B tools/audience.py < ../first.json
```

Later, record another observation of the same version.

```sh
gh api repos/81haroona/nomvex-skills/releases/tags/v1.2.1 > ../later.json
python3 -B tools/audience.py --baseline ../first.json < ../later.json
```

The Python tool reads local JSON only. It compares all four worksheets by release ID, asset ID and size. A replaced asset, a falling counter or a missing baseline makes the difference unavailable. Invalid snapshots fail validation. A zero difference means the counter stayed the same during the observation window.

For feedback on usefulness, ask for a fictional example, the expected result and one decision the reader changed. Review it separately from download totals.
