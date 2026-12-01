"""One-line food-combo defense for make.fun.

This little script guards a single sentence and delivers it untouched to
``entry.txt``. It checks the sentence first, writes it with no extra
characters, then reads the file back and compares every byte, so the
thing on disk is exactly the thing we meant to enter.
"""

import os
import sys
from pathlib import Path

# The entry itself: one sentence, 179 characters, kept as a single literal
# so nothing can drift apart at a line join.
ENTRY = "Durian with sticky rice and coconut milk needs no apology: the smell is just the bouncer, the custard inside is the VIP, and one spoonful proves mango has a richer, braver cousin."

LIMIT = 200
FILENAME = "entry.txt"


def validate(line):
    """Refuse anything that is not one clean line inside the limit."""
    if not isinstance(line, str) or not line.strip():
        raise ValueError("entry must be a non-empty line of text")
    if line != line.strip():
        raise ValueError("entry must not start or end with whitespace")
    if len(line) > LIMIT:
        raise ValueError(
            "entry is %d characters, over the %d limit" % (len(line), LIMIT)
        )
    for char in line:
        code = ord(char)
        if code < 32 or code == 127:
            raise ValueError("entry must not contain control characters")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must stay on a single line")
    if not line.endswith("."):
        raise ValueError("entry must end with a full stop")
    line.encode("utf-8")
    return line


def destination():
    """Resolve the output folder from the environment, default /output."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(folder)


def save(line, folder):
    """Write the line exactly as bytes, no trailing newline, and report where."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / FILENAME
    target.write_bytes(line.encode("utf-8"))
    return target


def confirm(target, line):
    """Read the file back and demand a byte-for-byte match with the entry."""
    raw = target.read_bytes()
    if raw != line.encode("utf-8"):
        raise ValueError("entry.txt does not match the entry byte for byte")
    decoded = raw.decode("utf-8")
    if decoded != line:
        raise ValueError("entry.txt text does not match the entry")
    return decoded


def describe(line):
    """Count characters, bytes and words for the run summary."""
    return len(line), len(line.encode("utf-8")), len(line.split())


def run():
    """Validate, write, re-read and summarise the entry in that order."""
    validate(ENTRY)
    target = save(ENTRY, destination())
    text = confirm(target, ENTRY)
    chars, nbytes, words = describe(text)
    print("wrote %s: %d characters, %d bytes, %d words" % (target, chars, nbytes, words))
    print("entry: %s" % text)


if __name__ == "__main__":
    try:
        run()
    except (ValueError, OSError, UnicodeError) as problem:
        print("error: %s" % problem, file=sys.stderr)
        raise SystemExit(1)
