#!/usr/bin/env python3
"""A Z80 (or 8085) binary disassembled with z80dasm, ready for asl, and
checked: the output assembles back to the binary, byte for byte.

    python3 py/disz80.py BINARY OUT.asm [--origin ADDR] [--blocks FILE]
                         [--symbols FILE] [--cpu z80|8085] [--plain]

--origin    where the binary sits in memory (hex; default 0)
--blocks    z80dasm's blocks file: code and data ranges
--symbols   z80dasm's symbols file: names (their comments carried over)
--cpu 8085  8085 code: asl's `cpu 8085` with `z80syntax exclusive` (the
            8085's SIM, RIM and undocumented opcodes must be data in the
            blocks file: skills/retro-reverse-engineering/cpu-8085.md)
--plain     without z80dasm's address and hex comments (for annotating;
            with them, for analysing)

z80dasm is retro-re's (z80dasm/build.sh, the shared cache), built if
missing. The output starts with the lines asl needs (`cpu`, `include
"z80dasm.inc"`); then roundtrip.py's check runs, and a difference is an
error.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from roundtrip import differences           # noqa: E402

HEADER = {
    "z80": "\tcpu\tz80\n\tinclude\t\"z80dasm.inc\"\n",
    "8085": "\tcpu\t8085\n\tz80syntax\texclusive\n\tinclude\t\"z80dasm.inc\"\n",
}


def z80dasm():
    with open(os.path.join(ROOT, "z80dasm", "VERSION")) as f:
        version = f.read().split()[0]
    cache = os.environ.get("RETRO_RE_CACHE") or os.path.join(
        os.path.expanduser("~"), ".cache", "retro-re")
    exe = os.path.join(cache, "z80dasm-" + version, "bin", "z80dasm")
    if not os.path.exists(exe):
        subprocess.run([os.path.join(ROOT, "z80dasm", "build.sh")],
                       check=True)
    return exe


def disassemble(binary, out, origin=0, blocks=None, symbols=None,
                cpu="z80", plain=False):
    """Write out; return roundtrip's differences ([] when identical)."""
    cmd = [z80dasm(), "-l", "-g", "0x%x" % origin, binary]
    if not plain:
        cmd[1:1] = ["-a", "-t"]
    if blocks:
        cmd[1:1] = ["-b", blocks]
    if symbols:
        cmd[1:1] = ["-S", symbols, "-c"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("z80dasm failed:\n" + r.stderr)
    with open(out, "w") as f:
        f.write(HEADER[cpu] + r.stdout)
    return differences(out, binary, origin)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("binary")
    p.add_argument("out")
    p.add_argument("--origin", default="0")
    p.add_argument("--blocks")
    p.add_argument("--symbols")
    p.add_argument("--cpu", choices=sorted(HEADER), default="z80")
    p.add_argument("--plain", action="store_true")
    a = p.parse_args(argv)
    diff = disassemble(a.binary, a.out, int(a.origin, 16), a.blocks,
                       a.symbols, a.cpu, a.plain)
    if diff:
        for addr, g, w in diff[:10]:
            print("%04X: assembled %s, binary %02X" % (
                addr, "none" if g is None else "%02X" % g, w))
        print("%s: %d bytes differ from %s" % (a.out, len(diff), a.binary))
        return 1
    print("%s: assembles to %s, byte for byte" % (a.out, a.binary))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
