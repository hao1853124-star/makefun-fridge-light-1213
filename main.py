#!/usr/bin/env python3
"""Night-shift witness log for the fridge light at 3 a.m.

The light saw the leftover, heard the excuse, and knows who
gets blamed at breakfast.  This script checks all three beats
plus the closing turn before filing the testimony.
"""

import os
import sys
from pathlib import Path

KITCHEN = Path(__file__).resolve().parent
TESTIMONY = KITCHEN / "entry.txt"
CASE_FILE = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"
MAX_CHARS = 160
BEATS = {
    "witness": "I saw you",
    "leftover": "labelled lasagne",
    "hour": "3 a.m.",
    "excuse": "to check it hadn't gone off",
    "blame": "at breakfast you'll blame the dog",
    "turn": "asleep on your feet",
}


def read_testimony() -> str:
    raw = TESTIMONY.read_bytes()
    if raw[:3] == b"\xef\xbb\xbf":
        raise SystemExit("testimony starts with a BOM, inadmissible")
    if raw[-1:] in (b"\n", b"\r"):
        raise SystemExit("testimony has a trailing newline, trim it")
    return raw.decode("utf-8")


def cross_examine(line: str) -> list[str]:
    gaps = []
    if "\n" in line:
        gaps.append("the light speaks in one line, not a statement")
    if len(line) > MAX_CHARS:
        gaps.append(f"testimony is {len(line)} chars, gate {MAX_CHARS}")
    position = -1
    for beat, phrase in BEATS.items():
        found = line.find(phrase)
        if found < 0:
            gaps.append(f"missing beat ({beat}): {phrase!r}")
        elif found < position:
            gaps.append(f"beat out of order: {beat} must come later")
        else:
            position = found
    # Apostrophes inside sister's / hadn't are not quote marks;
    # only a space-quote opens and a quote-semicolon closes.
    if line.count(" '") != 1 or line.count("';") != 1:
        gaps.append("the quoted excuse is never closed")
    return gaps


def main() -> int:
    line = read_testimony()
    gaps = cross_examine(line)
    if gaps:
        for gap in gaps:
            print(f"witness gap: {gap}", file=sys.stderr)
        return 1
    CASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CASE_FILE.write_text(line, encoding="utf-8")
    print(f"testimony filed: {len(line)}/{MAX_CHARS} chars, "
          "lasagne gone, dog innocent, light saw everything")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
