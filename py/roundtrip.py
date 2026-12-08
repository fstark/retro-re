#!/usr/bin/env python3
"""A disassembly is the binary it came from: assembled, byte for byte.

    python3 py/roundtrip.py SOURCE.asm BINARY [BASE]   (BASE hex, default 0)

    from roundtrip import differences
    differences("rom.asm", "rom.bin")   [] when identical, else a list of
                                        (address, assembled, original)

The source is assembled with asl (asm.py); the binary is compared with
the bytes at BASE up to its own length; a byte the source does not
produce counts as different. Run after every change to an annotated
disassembly: comments, names and layout change nothing in the bytes.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import assemble                    # noqa: E402


def differences(source, binary, base=0, include_dirs=()):
    with open(binary, "rb") as f:
        want = f.read()
    got = [None] * len(want)
    for addr, data in assemble(source, include_dirs).blocks:
        for i, b in enumerate(data):
            if 0 <= addr + i - base < len(want):
                got[addr + i - base] = b
    return [(base + i, g, w) for i, (g, w) in enumerate(zip(got, want))
            if g != w]


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__.split("\n\n")[1])
        return 2
    base = int(argv[2], 16) if len(argv) == 3 else 0
    diff = differences(argv[0], argv[1], base)
    if not diff:
        print("%s: identical to %s" % (argv[0], argv[1]))
        return 0
    for addr, g, w in diff[:10]:
        print("%04X: assembled %s, binary %02X" % (
            addr, "none" if g is None else "%02X" % g, w))
    print("%d bytes differ" % len(diff))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
