# Check a release claim offline

The optional [checker](../tools/verdict.py) evaluates one narrow question. For an ordered activation history and one action, did every required client directly demonstrate the expected result on the active revision? It reads JSON from standard input. It never contacts a service, executes a submitted command or opens a path from the record.

## Run the example

Use Python 3.11 or newer. From a reviewed checkout, run on macOS or Linux:

```sh
python3 -B tools/verdict.py --warn-only < examples/release.json
```

In PowerShell:

```powershell
Get-Content -Raw -LiteralPath examples/release.json | python -B tools/verdict.py --warn-only
```

The [sample](../examples/release.json) yields **UNKNOWN**. Event 3 covers desktop. Event 4 covers only the menu on mobile. In a copy of the input, change the fourth action to `download-receipt`. Both clients now have direct evidence and the result becomes **SUPPORTED**. Change the fourth result to `fail` and it becomes **HOLD**.

## Record format

Use opaque labels such as `r42` and `mobile`. Each label must start with an ASCII letter or digit and may contain letters, digits, underscores, dots or hyphens, up to 80 characters. Do not include names, account IDs, raw logs or secrets. Labels are compared exactly.

| Field | Meaning |
| --- | --- |
| `revision`, `environment`, `action` | One release claim. Use a unique revision label and an action that names the expected user outcome. |
| `clients` | One to 32 unique labels for the required clients. |
| `events` | At most 500 records in known chronological order. Each has a strictly increasing positive integer `seq` up to 2147483647, a `kind`, a `revision` and an `environment`. |
| `build`, `test` | Context events only. They never establish activation or a user outcome. |
| `activate` | The named revision became active. Represent a rollback by activating the previous revision. A fresh activation in the target environment resets all observations, even for the same revision. |
| `observe` | Also requires `client`, `action`, `result` (pass or fail) and `basis` (direct, synthetic, stale or incomplete). |

Only mark a record direct if the client actually ran the named revision and the full result is visible. Preserve failed attempts even when a retry succeeds. For hidden retries or redacted outcomes, use incomplete. Synthetic, stale and incomplete events provide no positive coverage and are reported by sequence in `limited` when their labels match. An observation in the wrong environment, for a different action, client or revision supplies no coverage.

## How to read the result

- **HOLD** takes precedence for a different active revision or a direct failure within the current window.
- **UNKNOWN** means there is no recorded activation or a required client lacks direct evidence.
- **SUPPORTED** means every required client has a matching direct success and there are no matching direct failures in the current window.

Normal exit codes are 0 for supported, 1 for hold or unknown and 2 for invalid input. The optional `--warn-only` flag keeps the verdict and returns 0 for a valid record. Invalid input still returns 2. The parser rejects unknown fields, duplicate keys, invalid order and inputs larger than 128 KiB.

This checks the supplied record. It cannot certify log authenticity, compute traffic allocation, infer chronology, discover missing events or identify a mislabeled cached build. Separate simultaneous rollout cohorts into independent records. Keep any deployment decision under human review.
