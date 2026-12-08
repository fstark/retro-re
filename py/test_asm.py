"""retro-re's Python tools. Run: python3 py/test_asm.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import assemble                    # noqa: E402
from dis85 import dis                       # noqa: E402
from roundtrip import differences           # noqa: E402
from format_asm import format_text          # noqa: E402
import z80to8085                            # noqa: E402


def source(text):
    """A temporary .asm file holding text; the caller removes it."""
    f = tempfile.NamedTemporaryFile("w", suffix=".asm", delete=False)
    f.write(text)
    f.close()
    return f.name


def assembled(text, include_dirs=()):
    path = source(text)
    try:
        return assemble(path, include_dirs)
    finally:
        os.unlink(path)


class Cpus(unittest.TestCase):
    """asl assembles each CPU retro-re is used for."""

    def test_8085(self):
        img = assembled("""
        cpu     8085undoc
        org     100h
start:  lxi     h,1234h
        sim
        rim
        dsub
        jmp     start
""")
        self.assertEqual(img.blocks, [(0x100, bytes(
            [0x21, 0x34, 0x12, 0x30, 0x20, 0x08, 0xC3, 0x00, 0x01]))])
        self.assertEqual(img.sym["START"], 0x100)

    def test_z80(self):
        img = assembled("""
        cpu     z80
        org     0
        ld      ix,1234h
        djnz    $
        ex      af,af'
""")
        self.assertEqual(img.blocks, [(0, bytes(
            [0xDD, 0x21, 0x34, 0x12, 0x10, 0xFE, 0x08]))])

    def test_6502(self):
        img = assembled("""
        cpu     6502
        org     $c000
        lda     #$12
        sta     $d020
        jmp     $c000
""")
        self.assertEqual(img.blocks, [(0xC000, bytes(
            [0xA9, 0x12, 0x8D, 0x20, 0xD0, 0x4C, 0x00, 0xC0]))])

    def test_8085_z80syntax(self):
        # 8085 code in Z80 syntax, the 8085's own instructions too
        img = assembled("""
        cpu     8085
        z80syntax on
        org     0
        ld      hl,(1234h)
        sim
        jp      nz,0
""")
        self.assertEqual(img.blocks, [(0, bytes(
            [0x2A, 0x34, 0x12, 0x30, 0xC2, 0x00, 0x00]))])

    def test_phase(self):
        # code placed at one address, assembled for another (a ROM
        # copying itself to RAM)
        img = assembled("""
        cpu     8085
        org     0
        jmp     there
        phase   0f800h
there:  jmp     there
        dephase
""")
        self.assertEqual(img.binary(0, 6),
                         bytes([0xC3, 0x00, 0xF8, 0xC3, 0x00, 0xF8]))


class RoundTrip(unittest.TestCase):
    SRC = """
        cpu     8085
        org     0
        mvi     a,'G'
        db      12h, 34h
"""

    def setUp(self):
        self.src = source(self.SRC)
        self.bin = self.src + ".bin"

    def tearDown(self):
        os.unlink(self.src)
        os.unlink(self.bin)

    def write(self, data):
        with open(self.bin, "wb") as f:
            f.write(bytes(data))

    def test_identical(self):
        self.write([0x3E, 0x47, 0x12, 0x34])
        self.assertEqual(differences(self.src, self.bin), [])

    def test_one_byte(self):
        self.write([0x3E, 0x67, 0x12, 0x34])
        self.assertEqual(differences(self.src, self.bin), [(1, 0x47, 0x67)])

    def test_missing(self):
        self.write([0x3E, 0x47, 0x12, 0x34, 0x00])
        self.assertEqual(differences(self.src, self.bin), [(4, None, 0x00)])


class Dis85(unittest.TestCase):
    def test_reassembles(self):
        # every opcode, undocumented ones too, disassembled then
        # assembled again with asl: the same bytes
        code = bytes(b for op in range(256)
                     for b in (op, 0x34, 0x12))
        lines, mem = [], bytearray(code) + bytes(3)
        for addr, size, text in dis(mem, 0, len(code)):
            if addr >= len(code):
                break
            lines.append("        " + text)
        img = assembled("        cpu     8085undoc\n        org     0\n"
                        + "\n".join(lines) + "\n")
        got = img.binary(0, len(code))
        self.assertEqual(got[:len(code)], code[:len(got)])


class Compat(unittest.TestCase):
    """asl/compat: disassemblers' output assembled as it is."""

    def test_z80dasm(self):
        img = assembled("""
        cpu     z80
        include "z80dasm.inc"
        org     0
        defb    1
        defw    1234h
        defm    "AB",0
        defs    2
""")
        self.assertEqual(img.binary(0, 9), bytes(
            [1, 0x34, 0x12, 0x41, 0x42, 0, 0, 0, 0xFF]))

    def test_da65(self):
        img = assembled("""
        cpu     6502
        include "da65.inc"
        .setcpu "6502"
        .segment "CODE"
L1234   := $1234
        .org    $c000
        lda     L1234
        .byte   $01,"A"
        .word   $5678
        .addr   L1234
        .res    1
""")
        self.assertEqual(img.binary(0xC000, 0xC00B), bytes(
            [0xAD, 0x34, 0x12, 1, 0x41, 0x78, 0x56, 0x34, 0x12, 0, 0xFF]))


class Z80to8085(unittest.TestCase):
    Z80 = """
        org     100h
        ld      a,'G'                   ; a key
        ld      (hl),a
        ld      hl,(0f000h)
        add     hl,de
        jp      nz,there
        defb    030h                    ; SIM
there:  ex      de,hl
        cp      3
        out     (10h),a
        ret     c
"""

    def test_same_bytes(self):
        z80 = assembled("        cpu     z80\n" + self.Z80)
        i8085 = assembled("        cpu     8085\n"
                          + z80to8085.translate(self.Z80))
        self.assertEqual(i8085.blocks, z80.blocks)

    def test_text(self):
        out = z80to8085.translate(self.Z80)
        for want in ("mvi\ta,'G'", "mov\tm,a", "lhld\t0f000h", "dad\td",
                     "jnz\tthere", "sim", "xchg", "cpi\t3", "out\t10h",
                     "rc"):
            self.assertIn(want, out)
        self.assertIn("; a key", out)

    def test_z80_only(self):
        with self.assertRaises(SystemExit):
            z80to8085.translate("        djnz    loop\n")


class Format(unittest.TestCase):
    def test_bytes_unchanged(self):
        text = """        cpu     8085
        org     0
start:  mvi a,';'   ; a semicolon
        db "a;b"  ; text
        jmp start      ; again
"""
        formatted = format_text(text)
        self.assertEqual(assembled(formatted).blocks,
                         assembled(text).blocks)
        self.assertIn("db \"a;b\"", formatted)


if __name__ == "__main__":
    unittest.main()
