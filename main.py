"""Emit a single validated bug line to the contest output file."""

import os
import sys
from pathlib import Path

BUG_LINE = (
    "Bug: Printer insists it's out of paper even though I loaded "
    "the tray with a pizza menu and a coupon for garlic bread"
)
MIN_CHARS = 1
MAX_CHARS = 200


class EntryProblem(Exception):
    """Raised when the candidate line fails a local sanity rule."""


class LineChecker:
    """Collects all reasons a candidate line should not be written."""

    def __init__(self, low=MIN_CHARS, high=MAX_CHARS):
        self.low = low
        self.high = high
        self.problems = []

    def inspect(self, text):
        self.problems.clear()
        if "\n" in text or "\r" in text:
            self.problems.append("line contains a line break")
        if not text.strip():
            self.problems.append("line is blank")
        if text != text.strip():
            self.problems.append("line has leading or trailing whitespace")
        if any(ord(ch) < 32 and ch not in "\t" for ch in text):
            self.problems.append("line contains a control character")
        if not self.low <= len(text) <= self.high:
            self.problems.append(
                f"length {len(text)} is outside {self.low}-{self.high}"
            )
        try:
            text.encode("utf-8")
        except UnicodeEncodeError as exc:
            self.problems.append(f"not UTF-8 encodable: {exc}")
        return self.problems


def pick_destination():
    override = os.environ.get("OUTPUT_PATH")
    if override:
        return Path(override)
    preferred = Path("/output/entry.txt")
    if os.access(preferred.parent, os.W_OK):
        return preferred
    return Path("./entry.txt")


def run():
    checker = LineChecker()
    issues = checker.inspect(BUG_LINE)
    if issues:
        for issue in issues:
            print(f"invalid entry: {issue}", file=sys.stderr)
        return 1

    target = pick_destination()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(BUG_LINE + "\n", encoding="utf-8")
    except OSError:
        if os.environ.get("OUTPUT_PATH"):
            raise
        Path("./entry.txt").write_text(BUG_LINE + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
