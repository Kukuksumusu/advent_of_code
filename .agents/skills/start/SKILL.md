---
name: start
description: Start an Advent of Code puzzle with /start YEAR DAY PART. Run the repository's just commands to set up the day and select the requested part, then add its official examples.
---

# Start an Advent of Code puzzle

Use `/start YEAR DAY PART` from Codex chat, for example `/start 2026 3 2`. Resolve all three arguments before running setup. The part must be `1` or `2`.

## Set up the selected part

Run `just start YEAR DAY` from the repository root. This scaffolds missing files, selects Part 1, and fetches the real input if needed. For Part 2, follow it with `just part 2`. If `just start` reports a fetch failure, check `.aoc/current.json` to confirm that the target day was selected before changing parts. Continue with example setup when the target day was scaffolded, and report any input-fetch issue.

## Read the official examples

For Part 1, read the public puzzle linked from `years/YYYY/dayNN/README.md`. For Part 2, use the harness's saved session with this command from the repo root. Pass the requested part. The output includes Part 1 when reading Part 2, so references to earlier examples can be resolved.

```sh
uv run --locked python -B - YEAR DAY PART <<'PY'
import re
import sys

from scripts.fetch_day import FetchError, _get, session_token

year, day, part = map(int, sys.argv[1:])
try:
    page = _get(f"/{year}/day/{day}", session_token(), "text/html")
except (FetchError, OSError) as error:
    raise SystemExit(str(error)) from None
articles = re.findall(rb'<article class="day-desc">.*?</article>', page or b"", re.DOTALL)
if not articles:
    raise SystemExit("No released puzzle statement found.")
print("\n\n".join(article.decode("utf-8") for article in articles[:part]))
if len(articles) < part:
    print("Part 2 is still locked for the saved account.", file=sys.stderr)
PY
```

Prepare examples for the requested part. If its statement is unavailable or locked, report that and preserve any existing examples. Use the prose surrounding each example to identify complete inputs and their answers. Preserve formatting when extracting code blocks, including blank lines and leading spaces. Add complete inputs from inline examples when the statement gives them. Use official expected answers or derive them independently from the rules if they are unambiguous. For a known example whose answer remains unclear, omit `expected` and report it as unchecked.

## Register and check the cases

Add input files under the day's `examples/` directory and `[[part1]]` or `[[part2]]` entries to `examples.toml`. Each entry has `input` as a filename and an optional integer or string `expected`. Reuse an identical input file when another part uses the same example. Use the first available `sample.txt`, `sample-2.txt`, etc. for Part 1, or `part2-sample.txt`, `part2-sample-2.txt`, etc. for distinct Part 2 inputs. Replace empty scaffold placeholders for the requested part and preserve existing cases and their expected answers unless a correction was requested. Preserve existing solution code and keep the requested part selected.

Run `just sample YEAR DAY PART` if that part has an implementation. For a solution stub, verify the registered filenames and readable inputs with `aoc.examples_for` and `aoc.read_input`, and independently check the expected answers where feasible. Report the selected part, the examples added, and how they were verified.
