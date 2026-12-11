#!/usr/bin/env python3
"""Dinner by the Door -- one-line joke entry.

Writes the joke, as a single line, to the entry file the grader reads.
An optional first argument overrides the destination, which keeps the
program easy to exercise locally without touching the real output path.
"""

import os
import sys
import tempfile

TITLE = "Dinner by the Door"
JOKE = (
    "My robot dog feeder weighs out his kibble, logs his meals, "
    "and now leaves my dinner by the door too."
)
DEFAULT_DESTINATION = "/output/entry.txt"


def destination_from(argv):
    if len(argv) > 1 and argv[1].strip():
        return argv[1]
    return DEFAULT_DESTINATION


def checked_payload(text):
    """Return the exact bytes to ship, refusing anything off-spec.

    The gate wants UTF-8 text of 1 to 240 characters that is not only
    white space; the brief wants one single line. Check both here so a
    bad edit to the joke fails loudly instead of scoring zero.
    """
    if not text.strip():
        raise ValueError("entry text is blank")
    if "\n" in text or "\r" in text:
        raise ValueError("entry text must be a single line")
    if not 1 <= len(text) <= 240:
        raise ValueError("entry text must be 1 to 240 characters")
    return (text + "\n").encode("utf-8")


def write_atomically(destination, payload):
    """Replace the destination in one rename, never half-written."""
    parent = os.path.dirname(os.path.abspath(destination))
    os.makedirs(parent, exist_ok=True)
    fd, staging = tempfile.mkstemp(dir=parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(staging, destination)
    except BaseException:
        try:
            os.unlink(staging)
        except OSError:
            pass
        raise


def main(argv=None):
    argv = sys.argv if argv is None else argv
    write_atomically(destination_from(argv), checked_payload(JOKE))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
