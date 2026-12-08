---
name: retro-reverse-engineering
description: "Reverse engineer a binary of a retro machine (a ROM, a program, a disk's file) into an annotated assembly source that assembles back to it byte for byte, and document what it does. Use when: disassembling a dump, separating code from data, naming routines and variables, annotating, or writing up what a ROM or program does. 8085, Z80, 6502 (cpu-*.md); other CPUs asl knows the same way."
---

# Retro reverse engineering

From a binary to an annotated source that is the binary: at every step
the source assembles back to it, byte for byte. Then what it does,
written up, with each claim's evidence.

`RETRO_RE` below is where retro-re is: in a project, usually
`ext/retro-re`. Its tools:

* `asl/build.sh`: builds the assembler (asl) if needed, in a shared
  cache. asl assembles every CPU here.
* `py/asm.py`: assembles a source (blocks, symbols, listing).
* `py/roundtrip.py SOURCE.asm BINARY [BASE]`: the source against the
  binary, the differing bytes listed. **Run it after every change.**
* `py/format_asm.py IN OUT`: aligns comments.
* `asl/compat/`: includes that let asl take a disassembler's output.
* The CPU's reference, next to this file: [cpu-8085.md](cpu-8085.md),
  [cpu-z80.md](cpu-z80.md), [cpu-6502.md](cpu-6502.md). Read it first.

## Evidence

Every statement in the comments and the write-up rests on something,
and says what when it is not the code itself:

* **known**: the code (traced), a datasheet, a manual.
* **seen**: running it: an emulator, a probe on the real machine.
* **guess**: inferred, plausible, not checked. Say so.

The failures this method is built against, all met on a real ROM whose
first annotation had about 50 wrong comments:

* A comment saying what the code *should* do, or what similar code
  usually does, instead of what this code does: "clears the keyboard
  latch" on a write to what is probably a motor port; "skips the word"
  on a loop that advances one byte; "recalibrates" in a routine that
  only marks the track unknown.
* Flags and registers misread: which instruction sets Z; what a routine
  leaves in a register its caller relies on; an early exit that skips a
  `pop`.
* Off by one: lengths, counts, the last byte of a block, "up to 9
  digits" that are 8.
* Two tables of one datasheet mixed (times at one clock, others at
  another), a clock taken as fact from a note.
* Data called "padding" or "unreachable" with nothing to show it.
* An earlier analysis's claims copied without checking: a write-up is
  checked like the comments, claim by claim.

So: **trace before you write**. Follow the instructions, the flags, the
registers, the stack, to the effect you describe. When the code cannot
settle it (what a port drives, a clock, a chip's behaviour), mark it a
guess, or check it: an emulator, a datasheet, a measurement on the real
machine (then it goes in the findings, below). Addresses in comments
come from asl's listing, never from counting by hand.

## 1. Set up

* The binary, untouched, and where it lives in memory (load address;
  a ROM that copies itself elsewhere runs at two addresses).
* What is known of the machine: its docs, the chips' datasheets, an
  emulator if there is one (the best evidence there is: what the code
  does when run).
* In the project, next to the binary: the disassembler's control files
  (blocks, symbols, or an info file: cpu-*.md), the source (`NAME.asm`),
  its write-up (`README.md`), and later the hardware questions.

## 2. Disassemble, separate code from data

With the CPU's disassembler (cpu-*.md), then again and again as its
control file improves. Data shows as:

* text: printable bytes, a terminator or a length before them;
* tables of addresses (jump tables), of fixed-size records;
* runs of 00H or FFH (unprogrammed ROM);
* "instructions" after an unconditional jump or return with no label
  reaching them, or decoding to nonsense (operands that are ASCII, jumps
  into the middle of instructions).

Declare each data range in the control file and disassemble again.

## 3. The skeleton

* **Entry points**: the reset address, the interrupt vectors (cpu-*.md),
  what a loader jumps to. A ROM that copies itself: the copy loop gives
  source, destination and length.
* **I/O**: every `in`/`out` (or memory-mapped access), with the values
  written. Match them with the chips: datasheets give the registers and
  the bit meanings; a value's meaning comes from the datasheet's table,
  read in full (modes, clocks), not from its name.
* **Routines**: every `call` target; what each one takes and leaves.
* **Orphans**: labels nothing references: dead code, entry points for
  another program, vectors.

Name them in the control file and disassemble again.

## 4. The source

Once the skeleton is there, turn the disassembler's output into the
source, asl's syntax (cpu-*.md says how: an include, or a translation),
and check it with `roundtrip.py`. From now on the `.asm` is the source:
the disassembler is not run again; everything is edited in the `.asm`,
and checked with `roundtrip.py` after each batch.

Code that runs where it is not stored (a ROM copied to RAM) is
assembled for its run address under `phase`, placed where it is stored:

        org     0
        ...                             ; the copy loop
        phase   0f800h
        ...                             ; the code, as it runs
        dephase

## 5. Annotate

In this order, each step a batch, `roundtrip.py` after each:

1. **Header**: the machine, the CPU, the binary (file, size, addresses),
   the memory map, the execution flow with addresses, the hardware it
   touches. What is a guess (a clock, a chip's role) says so.
2. **Names for addresses**: RAM variables, then I/O ports, as `equ`s
   grouped by kind, each with a short comment; then replace the raw
   numbers in the code. Longer names first when replacing in bulk.
3. **Names for values**: commands, masks, record types, sizes. Hex for
   bit patterns, addresses, ports and commands; decimal for counts,
   sizes, dimensions; character literals for printable characters
   (`'G'`); names for control characters (`CR`). A value that happens to
   equal a constant but means something else keeps its number.
4. **Labels**: every branch target named for what happens there:
   `wait_*` for polling loops, `*_loop` for iterations, `*_done`,
   `*_next` for exits, `*_fail`, `*_error` for errors, `retry_*`. Short,
   snake_case, the routine's name as prefix when it only makes sense
   there.
5. **Routine headers**: `; name @ ADDR — what it does`, then what it
   takes, what it leaves (registers, flags, memory), what it changes,
   who calls it. The address from the listing.
6. **Comments**: where the code needs them, not on every line. What a
   block achieves and why; what a port access makes the hardware do;
   loop invariants, exit conditions; the state a routine keeps. Never
   the opcode restated (`; load 20h into A`). Every one traced (above).
7. **Format**: `py/format_asm.py`, then `roundtrip.py`.

## 6. Review

The [disassembly-review](../disassembly-review/SKILL.md) skill: every
comment against its code. Best done by another agent than the one who
annotated, reading the code fresh: the annotator tends to confirm what
they wrote.

## 7. Write up

Next to the source:

* `README.md`: what the binary does, for a reader who will not read the
  assembly: its layout, what it does from start to end, its commands or
  interface, its data formats, the RAM it uses, what is notable. Each
  claim marked known, seen or guess; nothing the source's comments do
  not support.
* What only the real machine can settle (a clock, what a port drives,
  a bug's effect on real hardware): a file of its own, each question
  with what to measure and what each answer would be (compute it:
  T-states times the clock, a datasheet's table). Not a copy of the
  comments: only what needs the hardware.

Bugs found in the binary are documented as such, with what they do
(run it in an emulator when one exists), not fixed in the source: the
source is the binary.
