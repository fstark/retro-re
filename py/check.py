#!/usr/bin/env python3
"""A project's sources against their binaries: every pair listed in its
round-trip file, byte for byte (roundtrip.py's check).

    python3 ext/retro-re/py/check.py [roundtrip.txt]

The file, at the project's root: one pair a line, paths from the root,
then the binary's base address (hex) if not 0; `#` starts a comment.

    # source            binary                    base
    roms/ipl.asm        roms/IPL_ROM_2163.BIN
    roms/monitor.asm    roms/MONITOR.BIN          f800

Every binary of the project should have a line, once its source exists.
Exits 1 if a source differs from its binary, or a file is missing.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roundtrip import differences           # noqa: E402


def pairs(path):
    with open(path) as f:
        for n, line in enumerate(f, 1):
            words = line.split("#", 1)[0].split()
            if not words:
                continue
            if len(words) not in (2, 3):
                raise SystemExit("%s:%d: want SOURCE BINARY [BASE]" % (path, n))
            yield words[0], words[1], int(words[2], 16) if len(words) == 3 else 0


def main(argv):
    path = argv[0] if argv else "roundtrip.txt"
    root = os.path.dirname(os.path.abspath(path))
    bad = total = 0
    for source, binary, base in pairs(path):
        total += 1
        src, bin_ = os.path.join(root, source), os.path.join(root, binary)
        missing = [p for p in (source, binary)
                   if not os.path.exists(os.path.join(root, p))]
        if missing:
            bad += 1
            print("FAIL %s: missing %s" % (source, ", ".join(missing)))
            continue
        diff = differences(src, bin_, base)
        if diff:
            bad += 1
            addr, got, want = diff[0]
            print("FAIL %s: %d bytes differ from %s, first at %04X "
                  "(assembled %s, binary %02X)" % (
                      source, len(diff), binary, addr,
                      "none" if got is None else "%02X" % got, want))
        else:
            print("ok   %s = %s" % (source, binary))
    print("%d sources, %d differ" % (total, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
