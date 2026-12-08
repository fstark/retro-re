#!/bin/sh
# Build z80dasm, the Z80 disassembler (Tomaž Šolc, GPL), at the release
# z80dasm/VERSION pins (version, SHA-256 of its tarball, URL), into the
# shared cache: $RETRO_RE_CACHE (default ~/.cache/retro-re)
# /z80dasm-<version>. Nothing happens if it is already built. The tarball
# is checked against the SHA-256 before anything in it runs.
#
# Source: the author's releases, https://www.tablix.org/~avian/z80dasm/.
# To move to a newer release, change z80dasm/VERSION (its SHA-256 too).
set -eu

here=$(cd "$(dirname "$0")" && pwd)
read -r version sha url < "$here/VERSION"
cache=${RETRO_RE_CACHE:-$HOME/.cache/retro-re}
prefix="$cache/z80dasm-$version"

if [ -x "$prefix/bin/z80dasm" ]; then
    exit 0
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
curl -sS -L --fail -o "$work/z80dasm.tar.gz" "$url"
got=$( (sha256sum "$work/z80dasm.tar.gz" 2>/dev/null || shasum -a 256 "$work/z80dasm.tar.gz") | cut -d' ' -f1)
if [ "$got" != "$sha" ]; then
    echo "z80dasm: $url has SHA-256 $got, z80dasm/VERSION says $sha" >&2
    exit 1
fi
tar -xzf "$work/z80dasm.tar.gz" -C "$work"
(cd "$work/z80dasm-$version" && ./configure -q --prefix="$prefix" && make -s && make -s install)

"$prefix/bin/z80dasm" --version 2>/dev/null | head -1 || true
echo "z80dasm installed in $prefix/bin"
