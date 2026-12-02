#!/usr/bin/env python3
"""The Dinner Table Argument Line -- Make Fun entry (Akun 1 v2).

Reviser rewrite: the one-line entry below is unchanged, byte for byte.
Only the program around it was restructured -- a small class carries the
line, its gate checks and its fingerprint, and the runner publishes it,
then reads the file back and re-checks the hash before reporting success.

Output: <MAKEFUN_OUTPUT_DIR>/entry.txt, or /output/entry.txt by default.
Gate: UTF-8, one line, one sentence, 1-180 characters. This line is
106 characters / 22 words. Pure standard library; no network, no
secrets, no input files.
"""

import hashlib
import os
import sys

LINE = "I salt my food before tasting it because trusting the cook is a gamble and I have never once won that bet."

FINGERPRINT = "5d25e64efca5434666dd15a45a17e7f4ca2e0a189bda92acf35d35b3601a0ca5"
CHAR_COUNT = 106
WORD_COUNT = 22


class SingleLine:
    """One dinner-table argument line, plus its gate checks."""

    def __init__(self, text):
        self.text = text

    def problems(self):
        """Return a list of every gate violation; empty means it passes."""
        found = []
        if not 1 <= len(self.text) <= 180:
            found.append("length %d outside 1-180" % len(self.text))
        if len(self.text) != CHAR_COUNT:
            found.append("length %d, expected %d" % (len(self.text), CHAR_COUNT))
        if len(self.text.split()) != WORD_COUNT:
            found.append("word count mismatch")
        for bad in ("\n", "\r"):
            if bad in self.text:
                found.append("must be a single line")
                break
        if self.text.count(".") != 1 or not self.text.endswith("."):
            found.append("must be exactly one sentence")
        if self.text != self.text.strip():
            found.append("leading/trailing whitespace")
        if self.digest() != FINGERPRINT:
            found.append("sha256 mismatch")
        return found

    def digest(self):
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()

    def publish(self, directory):
        """Direct write to <directory>/entry.txt, mode 0644. No temp file."""
        os.makedirs(directory, exist_ok=True)
        target = os.path.join(directory, "entry.txt")
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(self.text)
        os.chmod(target, 0o644)
        return target


def destination():
    wanted = os.environ.get("MAKEFUN_OUTPUT_DIR") or ""
    return wanted.strip() or "/output"


def confirm(target, line):
    """Read the file back and check bytes, mode and hash on disk."""
    with open(target, "rb") as handle:
        raw = handle.read()
    if raw.decode("utf-8") != line.text:
        raise SystemExit("entry.txt content differs from the entry")
    if hashlib.sha256(raw).hexdigest() != FINGERPRINT:
        raise SystemExit("entry.txt sha256 mismatch after write")
    mode = os.stat(target).st_mode & 0o777
    if mode != 0o644:
        raise SystemExit("entry.txt mode %03o, expected 644" % mode)
    return len(raw)


def run():
    line = SingleLine(LINE)
    problems = line.problems()
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    target = line.publish(destination())
    size = confirm(target, line)
    print("wrote %s (%d bytes, sha256 %s)" % (target, size, line.digest()))
    return 0


if __name__ == "__main__":
    sys.exit(run())
