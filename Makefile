# make check: asl built if needed (asl/build.sh), then the tests.

PY ?= python3

.PHONY: check

check:
	asl/build.sh
	$(PY) py/test_asm.py
