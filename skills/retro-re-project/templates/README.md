# {{MACHINE}}

{{ONE_PARAGRAPH: the machine, what these binaries are.}}

## Binaries

| File | What | From | SHA-256 |
|---|---|---|---|
{{ROWS: one per binary: | `path` | what it is (as far as known) | source URL or who dumped it | sha256 |}}

They are not changed: the sources must assemble back to them
(`make check`).

## Work

The method and the tools are retro-re's ([ext/retro-re](ext/retro-re),
a submodule: clone with `--recursive`). Sources and write-ups will sit
next to their binaries.
