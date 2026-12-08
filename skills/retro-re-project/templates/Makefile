# make check: retro-re's tools built if needed (ext/retro-re, a
# submodule), then every source in roundtrip.txt against its binary,
# byte for byte. Run it after every change, and before every commit.

PY ?= python3
RETRO_RE = ext/retro-re

.PHONY: check

check:
	$(RETRO_RE)/asl/build.sh
	$(RETRO_RE)/z80dasm/build.sh
	$(PY) $(RETRO_RE)/py/check.py roundtrip.txt
