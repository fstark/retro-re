# Z80

Used on: the Micral P2's and Olympia BOSS's boot ROMs (micral-p2), with
z80asm then. The asl way below assembles the Portal ROM's annotated
z80dasm output (Z80 syntax) to the ROM byte for byte.

## Assembling

asl, `cpu z80`, with retro-re's include for z80dasm's directives:

        cpu     z80
        include "z80dasm.inc"           ; asm.py finds it (RETRO_RE/asl/compat)

asl takes z80dasm's instructions, labels, `equ`, `defb` and `defw` as
they are; the include adds `defm` (a string) and `defs` (zero bytes).

## Disassembling: z80dasm

    z80dasm -a -l -g ORIGIN -t [-b blocks.def] [-S symbols.sym] FILE.BIN -o OUT.asm

* `-a` addresses and `-t` hex and ASCII in comments: for analysis; strip
  them before annotating (below).
* `-l` labels for jump targets; `-g` the origin (0 for a boot ROM).
* `-b` a blocks file, the code/data ranges:

      ; name: start ADDR last ADDR type TYPE
      reset: start 0x0000 last 0x0037 type code
      msg:   start 0x0400 last 0x041f type bytedata

  `start` and `last` inclusive; types `code`, `bytedata`, `worddata`,
  `pointers`; `0x` hex. Keyword syntax, not columns.
* `-S` a symbols file: `name: equ 0xADDR` (the colon is needed).
  `z80dasm -g 0 -s sample.sym FILE.BIN` writes one to start from.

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
