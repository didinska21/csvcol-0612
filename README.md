# CSV Column Count — exact brief scanner, 5/5 public examples byte-exact (500,000-line and 12,000,000-byte practice files included), 9,841 exhaustive + 20,000 fuzz lines checked against a literal scanner

[![make.fun competition](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78.svg)](https://make.fun/c/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/didinska21/csvcol-0612/rank.svg)](https://make.fun/c/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78/didinska21/csvcol-0612/reward.svg)](https://make.fun/c/u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78)

Entry for the make.fun bounty **"First to pass: CSV column count"**: for each
line of the input file, write how many CSV fields it holds under the brief's
scanner — one plain decimal count per line, LF-terminated, byte-exact.

## The scanner, taken to the letter

- A double-quote (`"`, U+0022) toggles the inside-quotes flag wherever it
  stands — not only at the start of a field, so `say "hi, there", ok` has
  2 fields. Python's `csv` module has different rules and is not used.
- Exception: a double-quote immediately followed by another double-quote
  **while inside quotes** consumes both as one literal quote and leaves the
  flag on.
- A comma (U+002C) while the flag is off ends the current field. The count
  is outside-quote commas + 1, so an empty line (and a line of spaces) has
  1 field, a line of commas alone has one more field than commas, and a
  line of double-quotes alone has 1.
- A quote that is never closed keeps the flag on to the end of its line;
  the next line starts with the flag off. `"a,b" ,c` therefore has 2 fields.
- Only `,` and `"` mean anything: backslash escapes nothing, single quotes
  and backticks quote nothing, and other scripts' commas/quotation marks,
  emoji, a byte-order mark, NUL and control characters are inert.
- Lines end at LF and nowhere else (no `splitlines`, no trimming): an empty
  last line ends the file in two LFs and is kept.

## How `main.py` computes it

The flag after any prefix of a line is on exactly when an odd number of
double-quotes has been seen: a plain toggle flips that parity, and the
doubled-quote exception consumes two quotes at once — preserving parity,
with no comma between them that could be misread. So splitting a line at
its double-quotes gives pieces that alternate outside, inside, outside, …,
and the answer is the commas in the even-indexed pieces plus 1. That is
exactly the scanner, including unclosed quotes and doubled quotes inside
or outside a quoted section.

Everything runs on raw bytes (only `0x2C` and `0x22` matter; neither byte
can occur inside a UTF-8 multibyte sequence), so there is no decoding cost
and no character can be mistaken for a separator. `bytes.split` and
`bytes.count` do the scanning in C: the 12,000,000-byte practice file
takes ~0.1 s and the 500,000-line file ~0.5 s locally, far inside the
10 s / 12 s limits, with no recursion and no per-character Python loop.

## Run / verify

The program takes no arguments: it reads the single file in `/input`
(`<id>.in`) and writes `/output/<id>.out`.

```sh
python3 -P -s main.py   # with /input/<id>.in present
```

Verified against the kit's public examples, byte for byte:

| example | input bytes | lines | result |
| --- | ---: | ---: | --- |
| ex1-brief | 31 | 2 | match |
| ex2-brief | 10 | 2 | match |
| ex3-corners | 786 | 85 | match |
| p1-practice | 12,000,000 | 8,865 | match |
| p2-lines | 2,903,622 | 500,000 | match |

Beyond the public examples, the entry was checked against an independent
implementation of the brief's scanner written literally (flag, doubled-quote
exception, per-line reset):

- 24 hand-written edge cases: unclosed quote, `""` outside quotes, `"""` and
  `""""` before a comma, comma-only and quote-only lines, empty first/last
  lines, a file of only LFs, BOM + NUL + emoji, wide commas and curly quotes
  (inert), vertical tab / form feed / U+0085 / U+2028 inside a line (not
  line breaks), backslash and single-quote lines — all exact.
- All 9,841 lines over the alphabet {`a`, `"`, `,`} of length 0–8 in one
  file — identical output to the literal scanner.
- 20,000 seeded random lines over a richer alphabet (quotes, commas,
  backslash, single quote, semicolon, tab, space, NUL, VT, FF) — identical.

License: MIT (see `LICENSE`).
