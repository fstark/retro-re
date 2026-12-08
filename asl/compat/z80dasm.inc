; z80dasm's output, assembled by asl: put
;     include "z80dasm.inc"
; after `cpu z80` (or, for 8085 code in Z80 syntax, `cpu 8085` and
; `z80syntax exclusive`). asm.py
; always has this folder on asl's include path. asl takes z80dasm's
; instructions, `defb` and `defw` as they are in Z80 mode; `defm` and
; `defs` it does not know. In 8085 mode (with `z80syntax`), `defb`
; and `defw` are unknown too: defined here for any CPU but the Z80.

defm    macro                           ; a string, and any bytes after it
        db      ALLARGS
        endm

defs    macro   n                       ; n zero bytes
        db      n dup (0)
        endm

        if      MOMCPUNAME<>"Z80"
defb    macro                           ; bytes (asl's Z80 mode has its own)
        db      ALLARGS
        endm

defw    macro                           ; words
        dw      ALLARGS
        endm
        endif
