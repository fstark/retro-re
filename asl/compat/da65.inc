; da65's output (cc65's 6502 disassembler), assembled by asl: put
;     include "da65.inc"
; after `cpu 6502` (or 65C02...). asm.py always has this folder on
; asl's include path. asl takes the instructions, `$` numbers and `:=`
; assignments as they are; these directives it does not know. Three
; operand forms need a translation instead (the 6502 reference in
; skills/retro-reverse-engineering/cpu-6502.md). Checked against
; hand-written lines in da65's style, not yet against da65 itself: the
; first project using it confirms or completes this.

.org    macro   a
        org     a
        endm

.byte   macro
        db      ALLARGS
        endm

.word   macro
        dw      ALLARGS
        endm

.addr   macro
        dw      ALLARGS
        endm

.res    macro   n
        db      n dup (0)
        endm

.setcpu macro   name                    ; the CPU is asl's `cpu`
        endm

.segment macro  name                    ; one flat image: ignored
        endm
