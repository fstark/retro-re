# retro-re

Tools for reverse engineering retro machines, shared by the projects
that use them (as a git submodule, usually `ext/retro-re`).

The method: a disassembly is annotated until it reads as source, and at
every step it assembles back to the binary it came from, byte for byte.

* [asl/](asl/): the assembler, the Macroassembler AS (asl), for every
  CPU it knows: 8085, Z80, 6502 and many more. `asl/VERSION` pins its
  version; `asl/build.sh` builds it from its upstream sources into a
  cache shared by all projects, `~/.cache/retro-re/asl-<commit>`
  (`RETRO_RE_CACHE` to change it): once per machine and version.
  `asl/compat/`: includes that let asl assemble a disassembler's output
  as it is (z80dasm, da65).
* [z80dasm/](z80dasm/): the Z80 disassembler (Tomaž Šolc's), pinned the
  same way (`z80dasm/VERSION`: version, SHA-256, URL) and built from its
  release into the same cache.
* [py/](py/): Python tools.
  * `asm.py`: assembles a source with asl: its blocks of bytes, at
    their addresses, and its symbols.
  * `roundtrip.py`: a source against the binary it should give, the
    differing bytes listed. `python3 py/roundtrip.py SOURCE.asm BINARY
    [BASE]`.
  * `disz80.py`: a Z80 (or 8085) binary disassembled with z80dasm,
    ready for asl, and checked by the round trip: `python3
    py/disz80.py BINARY OUT.asm [--origin ADDR] [--blocks F] [--symbols F]
    [--cpu 8085] [--plain]`.
  * `dis85.py`: a small 8085 disassembler, whose output asl reassembles.
  * `z80to8085.py`: 8085 code disassembled in Z80 syntax (z80dasm), to
    8085 mnemonics.
  * `format_asm.py`: aligns a source's comments.
  * `check.py`: a project's sources against their binaries, every pair
    its `roundtrip.txt` lists (a project's `make check`).
* [skills/](skills/README.md): instructions for an AI assistant doing
  this work: the method, a reference per CPU, the review, and preparing
  a project (linked in `.claude/skills/`).

`make check` builds asl and z80dasm if needed and runs the tests
(py/test_asm.py).

A project uses it as a submodule, `ext/retro-re`. The
`retro-re-project` skill sets one up: in a session here, "prepare
../PROJECT".
