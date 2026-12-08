---
name: disassembly-review
description: "Review an annotated disassembly: every comment, header and name checked against the code it describes, wrong ones fixed, the file still assembling to its binary byte for byte; then its structure against a checklist. Use when: auditing a disassembly before trusting or publishing it, after an annotation pass, or when a disassembly's comments may come from an earlier, unchecked analysis."
---

# Disassembly review

An annotated disassembly is only as good as its comments, and the round
trip proves the bytes, never the words. This review checks the words.
It is the last step of [retro-reverse-engineering](../retro-reverse-engineering/SKILL.md),
and stands alone for a disassembly from elsewhere.

Best done by an agent that did not write the annotations: the writer
tends to read what they meant. Brief it with the file, the binary, the
CPU's reference (../retro-reverse-engineering/cpu-*.md), the machine's
hardware docs, and these rules.

## Rules

* **Change only comments**, and names if they mislead: never an
  instruction, operand, value or directive. `py/roundtrip.py SOURCE
  BINARY` must pass after the review exactly as before.
* **Every change justified by the code**: trace the instructions, the
  flags, the registers, the stack, to the fact. Write the justification
  in the report, one sentence each.
* **What the code cannot settle stays, marked**: "probably", "guess",
  with where it comes from ("ports.md"). Do not assert it; do not drop
  it.
* **Correct comments stay as they are**: no rewording for style.
* **Addresses from the assembler's listing** (asl `-L`; asm.py's
  `Image.listing` and `Image.sym`), never counted by hand.

## 1. Comments against code

Line by line, every comment:

* **Instructions**: does the comment match the instruction's effect,
  this CPU's semantics (which flags it sets, which it leaves; what a
  rotate does with carry)? A comment in another CPU's terms (Z80 names
  on 8085 code) is fixed.
* **Routine headers**: the address against the listing; the inputs
  against what the routine reads before writing; the outputs against
  what it leaves on every exit path (early exits, error paths, a
  `pop` some paths skip); "preserves" against every push and pop.
* **Names and `equ` comments**: against every use. A variable called
  "busy flag" that is set only around one delay is something else.
* **Hardware**: a port's comment against the datasheet's register map,
  read in full (a value's fields, bit by bit; times and rates depend on
  a clock: which one?). What the datasheet cannot settle (what a pin
  drives on this board) is a guess unless an emulator or a probe showed
  it.
* **Counts and lengths**: loops run how many times; a block ends where;
  a buffer holds how much. Off by one is the commonest error.
* **"Unreachable", "padding", "unused"**: checked (no reference to it
  anywhere, no computed jump into it) or said as a guess.

Look hardest at what the original annotator could not have checked:
behaviour that needs the hardware, comments that sound like the usual
code of the kind rather than this code, and anything copied from an
earlier write-up.

## 2. Structure

| | Wanted |
|---|---|
| Header | machine, CPU (clock as a guess if not known), binary, memory map, execution flow with addresses, hardware |
| Symbols | RAM variables, ports, commands, masks, record types named; grouped, each with a comment |
| Numbers | hex for bits, addresses, ports, commands; decimal for counts and sizes; character literals for printable characters |
| Labels | none generated (`l0123h`) left; named for what happens there |
| Routines | each with a header: name @ address, what, inputs, outputs |
| Comments | where the code needs them; none restating the opcode |
| Data | typed (`db`, `dw`, strings), each table explained |
| Hygiene | no disassembler dump comments left; aligned (`py/format_asm.py`); round trip passes |

## 3. Report

* Every change: where (label or address), the old comment, the new one,
  the justification from the code.
* What could not be settled from the code: for the write-up's list of
  questions for the hardware (what to measure).
* Bugs found in the code: what they do (in an emulator, if there is
  one); documented, not fixed (the source is the binary).
* The structure's checklist: what is missing, if anything.
