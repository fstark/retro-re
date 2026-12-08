; z80dasm's output, assembled by asl: put
;     include "z80dasm.inc"
; after `cpu z80` (or, for 8085 code in Z80 syntax, `cpu 8085` and
; `z80syntax on`). asm.py
; always has this folder on asl's include path. asl takes z80dasm's
; instructions, `defb` and `defw` as they are; these two it does not
; know.

defm    macro                           ; a string, and any bytes after it
        db      ALLARGS
        endm

defs    macro   n                       ; n zero bytes
        db      n dup (0)
        endm
