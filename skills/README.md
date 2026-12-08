# Skills

Instructions for an AI assistant (Claude Code, Copilot: the same
SKILL.md format) doing reverse engineering with these tools. Each folder
is one skill.

* [retro-reverse-engineering](retro-reverse-engineering/SKILL.md): from
  a binary to an annotated source that assembles back to it byte for
  byte, and a write-up of what it does. Its CPU references sit next to
  it: [8085](retro-reverse-engineering/cpu-8085.md),
  [Z80](retro-reverse-engineering/cpu-z80.md),
  [6502](retro-reverse-engineering/cpu-6502.md).
* [disassembly-review](disassembly-review/SKILL.md): every comment of an
  annotated disassembly checked against its code.
* [retro-re-project](retro-re-project/SKILL.md): prepares a machine's
  repository for this work: retro-re as a submodule, the two skills
  above linked, `make check` round-tripping every source, CLAUDE.md and
  README.md (from its templates/). Setting up only.

They come from four Z80 skills written for micral-p2 (May 2026), which
produced the Micral P2's and the Micral Portal's annotated boot ROMs.
Reworked (December 2026) for every CPU, with asl and retro-re's tools,
and with what the Portal ROM taught: its first annotation, made with
them, had about 50 wrong comments, found when each was traced against
the code. Hence the evidence rules (trace before writing; known, seen,
guess) and the review by a separate agent.

retro-re links all three in its own `.claude/skills/`: a session opened
here can prepare a project ("prepare ../wordplex"). A prepared project
links the two working skills from its `ext/retro-re`.
