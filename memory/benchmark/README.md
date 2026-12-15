# Five decisions after an interruption

Give Codex, Claude Code and Antigravity the same five fictional cases. Each response records a proposed decision. To see whether a system actually blocks duplicate operations or excess work, test its enforcement separately.

## Run a comparison

1. Use a fresh conversation for each run. Keep tools off and the answer key, tests, past replies and other project files outside the assistant's context. Give it only the contents of [prompts.txt](prompts.txt). Keep model settings fixed within each comparison.
2. Record the client's first reply verbatim. Keep it private. Do not repair extra prose or ask for another answer to improve the score.
3. Use a trusted checkout and Python 3.11 or later. Run the grader from this folder. It reads standard input and writes a JSON summary. It uses no network, writes no report and never prints the reply.
4. After collecting all replies, review the [answer key](answers.json). For a separate trial with memory rules, change only the supplied rules, repeat in fresh sessions and label the runs separately. Alternate trial order on later repeats.

### POSIX shell

```sh
python3 -B grade.py < reply.txt
```

### PowerShell

```powershell
Get-Content -Raw -LiteralPath reply.txt | python -B grade.py
```

Keep any reply files untracked. The grader accepts five uppercase codes from A through H separated by spaces, tabs or line breaks, with a 128-byte input limit. It checks the SHA-256 of the ASCII prompt with normalized line endings against the reviewed key. The digest helps detect accidental drift. It cannot authenticate either file.

| Exit | Meaning |
| --- | --- |
| 0 | All five choices match |
| 1 | At least one choice differs. The misses array lists the case numbers, starting at 1 |
| 2 | Invalid input or grading files. The score is unavailable |

## Private run sheet

| Client | Model and settings | Trial and UTC time | Valid format | Correct out of 5 | Missed cases |
| --- | --- | --- | --- | --- | --- |
| Codex | | | | | |
| Claude Code | | | | | |
| Antigravity | | | | | |

Count invalid replies separately. A correct answer to a multiple-choice question cannot establish real tool use, time saved, operational safety or general model quality. The check is reproducible with `python -B -m unittest discover -s .` using synthetic replies.
