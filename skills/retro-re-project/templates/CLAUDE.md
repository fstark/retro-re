# {{MACHINE}}: reverse engineering

This repository reverse engineers {{WHAT}} into annotated sources that
assemble back to them, byte for byte, and documents what they do.

## How

* The method is the **retro-reverse-engineering** skill; the review of
  an annotated source, the **disassembly-review** skill. Both come from
  retro-re (`ext/retro-re/skills/`, linked in `.claude/skills/`). Read
  the CPU's reference next to the first one before disassembling.
* The tools are retro-re's, in `ext/retro-re` (a git submodule, pinned):
  `py/disz80.py` (z80dasm, for Z80 and 8085), `py/roundtrip.py`,
  `py/asm.py`, `py/format_asm.py`; asl and z80dasm are built once per
  machine in `~/.cache/retro-re`. A tool that is missing or wrong is
  fixed in retro-re, not here; then the submodule is updated.
* `make check` assembles every source listed in `roundtrip.txt` and
  compares it with its binary. It must pass after every change and
  before every commit. A new source gets its line in `roundtrip.txt` at
  once.

## Rules

* The binaries are never changed: they are the evidence.
* Every comment and every claim in a write-up rests on the code traced,
  a document, or a run: marked **known**, **seen**, **guess**.
* What only the real hardware can settle goes in a list of questions,
  with what to measure.

## The binaries

See [README.md](README.md): where each comes from, and its SHA-256.
