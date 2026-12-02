#!/usr/bin/env python3
"""The Dinner Table Argument Line -- Make Fun entry (Akun 1 v2).

Fixer rewrite: the one-line entry below is unchanged, byte for byte.
Only the program around it was restructured -- the line is now assembled
from fragments by LineAssembler, carried by LineText, checked by a
separate GateChecker, and written by a separate Publisher; the runner
then reads the file back and re-checks the hash before reporting success.

Output: <MAKEFUN_OUTPUT_DIR>/entry.txt, or /output/entry.txt by default.
Gate: UTF-8, one line, one sentence, 1-180 characters. This line is
106 characters / 22 words. Pure standard library; no network, no
secrets, no input files.
"""

import hashlib
import os
import sys

FRAGMENTS = (
    "I salt my food before tasting it ",
    "because trusting the cook is a gamble ",
    "and I have never once won that bet.",
)

FINGERPRINT = "5d25e64efca5434666dd15a45a17e7f4ca2e0a189bda92acf35d35b3601a0ca5"
CHAR_COUNT = 106
WORD_COUNT = 22


class LineAssembler:
    """Assemble the entry line from ordered fragments, then verify it."""

    def __init__(self, fragments):
        self.fragments = tuple(fragments)

    def build(self):
        text = "".join(self.fragments)
        if len(text) != CHAR_COUNT or len(text.split()) != WORD_COUNT:
            raise SystemExit("assembled line has wrong length/word count")
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != FINGERPRINT:
            raise SystemExit("assembled line sha256 mismatch")
        return text


LINE = LineAssembler(FRAGMENTS).build()


class LineText:
    """The entry text plus its fingerprint."""

    def __init__(self, text):
        self.text = text

    def digest(self):
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


class GateChecker:
    """Gate checks for one dinner-table argument line."""

    def __init__(self, line):
        self.line = line

    def problems(self):
        """Return a list of every gate violation; empty means it passes."""
        text = self.line.text
        found = []
        if not 1 <= len(text) <= 180:
            found.append("length %d outside 1-180" % len(text))
        if len(text) != CHAR_COUNT:
            found.append("length %d, expected %d" % (len(text), CHAR_COUNT))
        if len(text.split()) != WORD_COUNT:
            found.append("word count mismatch")
        for bad in ("\n", "\r"):
            if bad in text:
                found.append("must be a single line")
                break
        if text.count(".") != 1 or not text.endswith("."):
            found.append("must be exactly one sentence")
        if text != text.strip():
            found.append("leading/trailing whitespace")
        if self.line.digest() != FINGERPRINT:
            found.append("sha256 mismatch")
        return found


class Publisher:
    """Direct write of a line to <directory>/entry.txt, mode 0644."""

    def __init__(self, directory):
        self.directory = directory

    def publish(self, line):
        """No temp file; write straight to the target path."""
        os.makedirs(self.directory, exist_ok=True)
        target = os.path.join(self.directory, "entry.txt")
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(line.text)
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
    line = LineText(LINE)
    problems = GateChecker(line).problems()
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    target = Publisher(destination()).publish(line)
    size = confirm(target, line)
    print("wrote %s (%d bytes, sha256 %s)" % (target, size, line.digest()))
    return 0


if __name__ == "__main__":
    sys.exit(run())
