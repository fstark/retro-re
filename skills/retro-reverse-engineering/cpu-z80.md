# Z80

Used on: the Micral P2's and Olympia BOSS's boot ROMs (micral-p2), with
z80asm then. The way below gives the Wordplex 80-3's two Z80 ROMs
(December 2026) from z80dasm 1.2.0 through asl, byte for byte, and the
Portal ROM's annotated z80dasm output too.

## Assembling

asl, `cpu z80`, with retro-re's include for z80dasm's directives:

        cpu     z80
        include "z80dasm.inc"           ; asm.py finds it (RETRO_RE/asl/compat)

asl takes z80dasm's instructions, labels, `equ`, `defb` and `defw` as
they are; the include adds `defm` (a string) and `defs` (zero bytes).

## Disassembling: z80dasm

retro-re builds it (`z80dasm/build.sh`, pinned in `z80dasm/VERSION`),
and `py/disz80.py` runs it, adds the lines asl needs and checks the
round trip:

    python3 RETRO_RE/py/disz80.py FILE.BIN OUT.asm [--origin ADDR]
            [--blocks blocks.def] [--symbols symbols.sym] [--plain]

Its options, for running it by hand (`~/.cache/retro-re/z80dasm-<version>/bin/z80dasm`):

    z80dasm -a -l -g ORIGIN -t [-b blocks.def] [-S symbols.sym -c] FILE.BIN -o OUT.asm

* `-a` addresses and `-t` hex and ASCII in comments: for analysis; strip
  them before annotating (below).
* `-l` labels for jump targets; `-g` the origin (0 for a boot ROM).
* `-b` a blocks file, the code/data ranges:

      ; name: start ADDR end ADDR type TYPE
      reset: start 0x0000 end 0x0038 type code
      msg:   start 0x0400 end 0x0420 type bytedata

  `end` is the address after the block (`last` the last byte, instead);
  types `code`, `bytedata`, `worddata`, `pointers`; `0x` hex. Keyword
  syntax, not columns.
* `-S` a symbols file: `name: equ 0xADDR` (the colon is needed). A
  symbol's comment is the `;` lines just before it, starting the line,
  with no blank line between; `-c` carries them into the output (1.2.0).
  `z80dasm -g 0 -s sample.sym FILE.BIN` writes one to start from.
* Undocumented instructions come out as `defb` with their name in a
  comment (`-u` to have them as instructions).

Before annotating, remove the hex dump comments (`;ADDR<tab>HEX<tab>ASCII`),
keeping any comment after them:

    sed -E 's/;[0-9a-f]{4}\t[0-9a-f ]{2,12}\t.{1,4}(;.*)?$/\1/' in.asm > out.asm

## The CPU

* Restart vectors: RST at 00H, 08H ... 38H; in interrupt mode 1 every
  interrupt is RST 38H; NMI at 66H. Mode 2 takes a vector table at I×256
  plus the device's byte.
* Peripherals often met: Z80 PIO, SIO, CTC (control words in sequence);
  8255 (a mode byte with bit 7 set); floppy controllers (765, 179x).
* `halt` waits for an interrupt; `di`/`ei` pairs mark critical sections;
  `cp` followed by conditional jumps is a dispatcher or state machine.
* Timings and flags from the Zilog manual; `inc`/`dec` of a register
  pair set no flags, `djnz` none.
