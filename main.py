"""The Dinner Table Argument Line — Make Fun entry (Akun 1 v2, @walta-exchange).

Writes one line — a single sharp, funny sentence arguing an unpopular
food opinion that could spark an argument at any dinner table — to
<MAKEFUN_OUTPUT_DIR>/entry.txt (default /output/entry.txt).

Gate (from the kit RULES.txt): UTF-8 text, 1 to 180 characters, one line,
one sentence stating an unpopular food opinion. This entry: 106 characters,
22 words.

Pure standard library; no network, no secrets, no input files.
"""

import os

# The entry: one sentence, first person, with the punchline at the end.
ENTRY = (
    "I salt my food before tasting it because trusting the cook is a gamble "
    "and I have never once won that bet."
)

EXPECTED_LENGTH = 106
EXPECTED_WORDS = 22


def validate_line(line):
    """Check the entry against the gate and its known length."""
    if not 1 <= len(line) <= 180:
        raise ValueError("entry must be 1-180 characters")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be one line")
    if line.count(".") != 1:
        raise ValueError("entry must be a single sentence")
    if len(line) != EXPECTED_LENGTH:
        raise ValueError("entry length mismatch")
    if len(line.split()) != EXPECTED_WORDS:
        raise ValueError("entry word count mismatch")


def resolve_output_dir():
    """Output directory from the environment, defaulting to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def write_entry(out_dir, line):
    """Write the line to <out_dir>/entry.txt with a direct write."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Direct write (never atomic mkstemp + os.replace: that leaves mode 0600).
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line)
    os.chmod(path, 0o644)
    return path


def main():
    validate_line(ENTRY)
    write_entry(resolve_output_dir(), ENTRY)


if __name__ == "__main__":
    main()
