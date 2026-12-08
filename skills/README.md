# Skills

Instructions for an AI assistant (Copilot, Claude Code: the same
SKILL.md format) doing reverse engineering with these tools. Each folder
is one skill.

These four come from micral-p2 (May 2026), where they produced the Micral
P2's and the Micral Portal's annotated boot ROM disassemblies. They are
as they were there, and need reworking:

* **Z80 only**: z80dasm and z80asm, Z80 syntax; the 8085 got by with
  workarounds (`SIM`, `RIM` as `defb`). Here asl assembles every CPU
  (../py/asm.py), and the round trip is ../py/roundtrip.py.
* **Comments not checked**: the review checklist asks for a comment on
  every instruction and none checks a comment against its code. The
  Portal ROM's disassembly made with them had about 50 wrong comments,
  found when each was traced against the code (portal's roms/, December
  2026). To add: every comment traced against the code it describes;
  what the code cannot settle marked as a guess; runtime evidence (an
  emulator) preferred to inference; no rule to comment every line.
* **One machine's paths** (/usr/local/bin, VS Code settings).

The aim: one general workflow (reverse engineering, annotation, review)
and a short reference per CPU (8085, Z80, 6502): its disassembler, its
quirks, its syntax for asl.
