# make check: asl and z80dasm built if needed (their build.sh), then the
# tests.

PY ?= python3

.PHONY: check

check:
	asl/build.sh
	z80dasm/build.sh
	$(PY) py/test_asm.py
