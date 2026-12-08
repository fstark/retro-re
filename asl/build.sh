#!/bin/sh
# Build the Macroassembler AS (asl, p2bin, plist) at the commit asl/VERSION
# pins, into the shared cache: $RETRO_RE_CACHE (default ~/.cache/retro-re)
# /asl-<first 12 hex digits of the commit>. Every project using retro-re
# finds it there (py/asm.py), so a version is built once per machine.
# Nothing happens if it is already built.
#
# Source: the upstream-release branch of the GitHub mirror of Alfred
# Arnold's distribution. To move to a newer release, change asl/VERSION.
set -eu

here=$(cd "$(dirname "$0")" && pwd)
ASL_REPO=https://github.com/Macroassembler-AS/asl-releases.git
ASL_COMMIT=$(cut -d' ' -f1 "$here/VERSION")
cache=${RETRO_RE_CACHE:-$HOME/.cache/retro-re}
prefix="$cache/asl-$(echo "$ASL_COMMIT" | cut -c1-12)"
src="$prefix/src"

if [ -x "$prefix/bin/asl" ]; then
    exit 0
fi

if [ ! -d "$src/.git" ]; then
    rm -rf "$src"
    mkdir -p "$src"
    git -C "$src" init -q
    git -C "$src" remote add origin "$ASL_REPO"
fi
git -C "$src" fetch -q --depth 1 origin "$ASL_COMMIT"
git -C "$src" checkout -q --force "$ASL_COMMIT"

case "$(uname -s)-$(uname -m)" in
    Darwin-arm64)  sample=Makefile.def-arm-osx ;;
    Darwin-x86_64) sample=Makefile.def-x86_64-osx ;;
    Linux-x86_64)  sample=Makefile.def-x86_64-unknown-linux ;;
    *)             sample=Makefile.def-unknown-linux ;;
esac
sed -e "s|^CC = gcc|CC = cc|" -e "s|^LD = gcc|LD = cc|" \
    -e "s|^INSTROOT.*|INSTROOT:=$prefix|" \
    "$src/Makefile.def-samples/$sample" > "$src/Makefile.def"

jobs=$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null || echo 2)
make -C "$src" -j"$jobs" binaries
# Not "make install": it depends on "all", which builds the PDF manuals
# and needs LaTeX. Install binaries, includes and man pages, no docs.
(cd "$src" && INSTROOT="$prefix" ./install.sh bin include/asl man "" "")

"$prefix/bin/asl" -version 2>/dev/null | head -1 || true
echo "asl installed in $prefix/bin"
