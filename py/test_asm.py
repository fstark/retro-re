"""retro-re's Python tools. Run: python3 py/test_asm.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import assemble                    # noqa: E402
from dis85 import dis                       # noqa: E402
from roundtrip import differences           # noqa: E402


def source(text):
    """A temporary .asm file holding text; the caller removes it."""
    f = tempfile.NamedTemporaryFile("w", suffix=".asm", delete=False)
    f.write(text)
    f.close()
    return f.name


def assembled(text):
    path = source(text)
    try:
        return assemble(path)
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


if __name__ == "__main__":
    unittest.main()
