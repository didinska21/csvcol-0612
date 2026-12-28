#!/usr/bin/env python3
"""CSV column count by the brief's scanner, byte-exact.

Scanner (taken to the letter): a double-quote (0x22) toggles the
inside-quotes flag, EXCEPT a double-quote immediately followed by
another double-quote while inside quotes consumes both as one literal
quote and leaves the flag on. A comma (0x2C) while the flag is off ends
the current field. A line's field count is its outside-quote commas + 1
(an empty line therefore has 1 field).

Why splitting on the double-quote is the same scanner: the flag after
any prefix of a line is on exactly when an odd number of double-quotes
has been seen. A plain toggle flips that parity; the doubled-quote
exception consumes two double-quotes at once, which preserves parity
and has no comma between them that could be misread. So the flag state
at every comma equals the parity of the double-quotes before it, and
the pieces a line splits into at its double-quotes alternate
outside, inside, outside, ... Counting commas in the even-indexed
pieces (0, 2, 4, ...) and adding 1 is exactly the scanner's count,
including unclosed quotes (the last piece stays "inside") and doubled
quotes inside or outside a quoted section.

Only bytes 0x2C and 0x22 mean anything, so the input is processed as
raw bytes: no decoding, no splitlines (lines end at LF only), no
trimming. BOM, NUL, emoji, other scripts' commas/quotes and control
characters are inert bytes that never match 0x2C/0x22 inside a UTF-8
multibyte sequence either (continuation/lead bytes are all >= 0xC2 or
0x80-0xBF, never 0x22/0x2C).
"""

import os

QUOTE = b'"'
COMMA = b","


def count_fields(line):
    """Field count of one line (bytes, without its LF)."""
    if QUOTE not in line:
        return line.count(COMMA) + 1
    pieces = line.split(QUOTE)
    # Even-indexed pieces lie outside quotes; odd ones inside.
    outside_commas = 0
    for piece in pieces[::2]:
        outside_commas += piece.count(COMMA)
    return outside_commas + 1


def solve(data):
    """Whole input file bytes -> whole output file bytes."""
    if not data:
        return b""
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        # The final LF terminates the last line; the empty piece after
        # it is not a line. An empty last line ends in two LFs, and
        # dropping only this one piece keeps that empty line.
        lines.pop()
    out = []
    append = out.append
    for line in lines:
        append(str(count_fields(line)))
    return ("\n".join(out) + "\n").encode("ascii")


def main():
    names = os.listdir("/input")
    name = names[0]
    with open(os.path.join("/input", name), "rb") as f:
        data = f.read()
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", stem + ".out"), "wb") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
