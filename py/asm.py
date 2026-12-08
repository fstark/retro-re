"""Assemble with asl, for any CPU it knows (the source says which: `cpu
8085`, `cpu z80`, `cpu 6502`...), into blocks of bytes and symbols.

    from asm import assemble
    img = assemble("rom.asm", ["include/dir"])
    img.blocks      [(address, bytes)], each ORG block at its own address
    img.sym         {NAME: value} (asl writes names in upper case)
    img.binary(0, 0x800)   a flat image, unused bytes FFH

Code comes from asl's .p file, symbols from its map file (-g map). asl
is the one retro-re builds (asl/build.sh) in the shared cache, at the
version asl/VERSION pins; RETRO_RE_ASL names another. retro-re's
asl/compat is always on the include path, last: `include "z80dasm.inc"`
works anywhere.
"""
import os
import shutil
import struct
import subprocess
import tempfile
from dataclasses import dataclass, field

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BUILD = os.path.join(ROOT, "asl", "build.sh")
COMPAT = os.path.join(ROOT, "asl", "compat")   # always on the include path


def _asl():
    if os.environ.get("RETRO_RE_ASL"):
        return os.environ["RETRO_RE_ASL"]
    with open(os.path.join(ROOT, "asl", "VERSION")) as f:
        commit = f.read().split()[0]
    cache = os.environ.get("RETRO_RE_CACHE") or os.path.join(
        os.path.expanduser("~"), ".cache", "retro-re")
    return os.path.join(cache, "asl-" + commit[:12], "bin", "asl")


ASL = _asl()


@dataclass
class Image:
    blocks: list                      # [(address, bytes)]
    sym: dict = field(default_factory=dict)
    entry: int = None
    listing: str = ""

    def load_into(self, cpu):
        for addr, data in self.blocks:
            cpu.load(addr, data)

    def binary(self, start, end):
        """Flat image of [start, end), unused bytes FFH (for a ROM or a loader)."""
        out = bytearray(b"\xFF" * (end - start))
        for addr, data in self.blocks:
            for i, b in enumerate(data):
                if start <= addr + i < end:
                    out[addr + i - start] = b
        return bytes(out)


def parse_p(raw):
    """Code records of an asl .p file: [(address, bytes)], entry point."""
    if struct.unpack_from("<H", raw, 0)[0] != 0x1489:
        raise ValueError("not an asl .p file")
    pos, blocks, entry = 2, [], None
    while pos < len(raw):
        header = raw[pos]
        pos += 1
        if header == 0x00:                      # end; creator string follows
            break
        if header == 0x80:                      # entry point
            entry = struct.unpack_from("<I", raw, pos)[0]
            pos += 4
            continue
        if header == 0x81:                      # extended: CPU, segment, granularity
            pos += 3
        start, length = struct.unpack_from("<IH", raw, pos)
        pos += 6
        blocks.append((start, bytes(raw[pos:pos + length])))
        pos += length
    return blocks, entry


def parse_map(text):
    sym = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] == "Int":
            try:
                sym[parts[0]] = int(parts[2], 16)
            except ValueError:
                pass
    return sym


def assemble(src, include_dirs=()):
    if not os.path.exists(ASL):
        raise RuntimeError(f"{ASL} missing: run {BUILD}")
    src = os.path.abspath(src)
    with tempfile.TemporaryDirectory() as tmp:
        # asl writes the map file next to the source, so assemble a copy in
        # tmp; the source's own directory goes first on the include path.
        # Each folder is a short link in tmp: asl keeps the include path
        # in about 255 characters, which a few deep folders overflow.
        base = os.path.join(tmp, "out")
        shutil.copyfile(src, base + ".asm")
        cmd = [ASL, "-q", "-L", "-g", "map", "-olist", base + ".lst"]
        dirs = (os.path.dirname(src),) + tuple(include_dirs) + (COMPAT,)
        for k, d in enumerate(dirs):
            os.symlink(os.path.abspath(d), os.path.join(tmp, "i%d" % k))
            cmd += ["-i", "i%d" % k]
        r = subprocess.run(cmd + [base + ".asm"], capture_output=True, text=True, cwd=tmp)
        if r.returncode != 0:
            raise RuntimeError(f"asl failed on {src}:\n{r.stdout}{r.stderr}")
        with open(base + ".p", "rb") as f:
            blocks, entry = parse_p(f.read())
        with open(base + ".map") as f:
            sym = parse_map(f.read())
        with open(base + ".lst", errors="replace") as f:
            listing = f.read()
    return Image(blocks, sym, entry, listing)
