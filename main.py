#!/usr/bin/env python3
"""Emit the one-line Yelp review a game character writes about the player.

The review itself is kept in entry.txt beside this script. Running the
script validates that file against the bounty rules, copies the line
into the output directory the harness points at, and echoes it to
stdout so the run log shows exactly what was submitted.

Design notes:

* Keeping the wording in a plain text file, separate from the code,
  means the submitted line can be inspected, diffed, or hashed without
  opening Python at all. Editing the joke can never break the runner,
  and editing the runner can never quietly alter the joke.
* The source file is located from this script's own path instead of
  the current working directory. A harness is free to launch the
  script from any directory, and the entry should still be found.
* Every rule the bounty states is checked before any output is
  written: the entry must exist, contain something, fit on a single
  line, and stay within 199 characters. A bad entry should stop the
  run with a clear message rather than produce an artifact the scorer
  would throw out.
* Only line-ending characters are trimmed from the file contents.
  Spaces are part of the authored line, so they are counted and
  emitted exactly as written.
* The destination comes from MAKEFUN_OUTPUT_DIR and falls back to
  /output. The directory is created when missing, which keeps a
  local dry run and the real harness run behaving identically.
* Output is written with a single trailing newline and mode 0644,
  and the same line goes to stdout, so the file on disk and the log
  always agree byte for byte.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 199
ENTRY_NAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"


def fail(message: str) -> int:
    """Report a problem on stderr and hand back the failure exit code."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def validate(raw: str) -> str:
    """Return the clean entry line, or raise ValueError with the reason.

    The checks run cheapest-first and each message names the rule that
    was broken, so a failing run says what to fix instead of just
    saying no.
    """
    line = raw.rstrip("\r\n")
    if not line.strip():
        raise ValueError("entry.txt is empty; it must hold the one-line review")
    if line != line.strip():
        raise ValueError(
            "entry.txt has leading or trailing whitespace; "
            "the review line should start and end with visible text"
        )
    if "\n" in line or "\r" in line:
        raise ValueError(
            "entry.txt must contain exactly one line; "
            "found a line break inside the text"
        )
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} characters long, "
            f"which exceeds the {MAX_CHARS}-character limit"
        )
    return line


def write_output(line: str) -> Path:
    """Write the validated line to the harness output directory.

    Returns the path written. Raises OSError if the directory cannot
    be created or the file cannot be written.
    """
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / ENTRY_NAME
    out_path.write_text(line + "\n", encoding="utf-8")
    os.chmod(out_path, 0o644)
    return out_path


def main() -> int:
    source = Path(__file__).resolve().parent / ENTRY_NAME
    try:
        raw = source.read_text(encoding="utf-8")
    except OSError as exc:
        return fail(f"cannot read the entry file at {source}: {exc}")

    try:
        line = validate(raw)
    except ValueError as exc:
        return fail(str(exc))

    try:
        write_output(line)
    except OSError as exc:
        return fail(f"cannot write the output entry: {exc}")

    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
