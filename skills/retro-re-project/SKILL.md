---
name: retro-re-project
description: "Prepare a git repository to reverse engineer binaries (ROMs, programs) with retro-re: retro-re as a submodule, its skills visible to Claude Code, make check round-tripping every source against its binary, CLAUDE.md and README.md. Use when: asked to prepare, set up or initialise a reverse-engineering project, from retro-re or from the project. Sets up only: no disassembly."
---

# Preparing a reverse-engineering project

A project is a machine's repository (its ROMs, programs, later its
sources and write-ups), using retro-re for the tools, the method and the
checks. This skill prepares it, and stops there: the reverse engineering
itself is done afterwards, in the project, with the
[retro-reverse-engineering](../retro-reverse-engineering/SKILL.md) skill.
**Do not disassemble or analyse the binaries here**, beyond what is
needed to describe them (their size, their checksum).

The templates are in [templates/](templates/), next to this file.

## 1. What to know first

Ask for what is not given:

* The project's path (usually a git repository the user created, next
  to retro-re, possibly with the binaries already in it).
* The machine, and what the binaries are, as far as known.
* Each binary's source: a URL, or who dumped it and how.

Then look at the repository as it is: `git status`, `git log`, its
files. Change nothing the user put there; never change a binary. If a
file the templates would write already exists, show it and ask.

## 2. retro-re as a submodule

    git submodule add https://github.com/fstark/retro-re.git ext/retro-re

The https address, so anonymous clones work. It pins the current
retro-re; `git submodule update --remote ext/retro-re` moves it later,
in a commit of its own.

## 3. The skills, for Claude Code

Link the working skills into the project's `.claude/skills/`, so the
version pinned is the version used:

    mkdir -p .claude/skills
    ln -s ../../ext/retro-re/skills/retro-reverse-engineering .claude/skills/
    ln -s ../../ext/retro-re/skills/disassembly-review .claude/skills/

(Not this one: it is for setting up, not working.) If Claude Code does
not find skills through a link on this system, copy the folders instead,
and say in CLAUDE.md that they are copies of retro-re's at a commit.

## 4. The files

From the templates, filling the `{{...}}` parts with what step 1 gave:

| Template | Becomes |
|---|---|
| `Makefile` | `Makefile` |
| `roundtrip.txt` | `roundtrip.txt`: empty of pairs until a source exists |
| `CLAUDE.md` | `CLAUDE.md`: the machine, what is reverse engineered |
| `README.md` | `README.md`: a paragraph on the machine, a row per binary with its path, what it is, its source and its SHA-256 (`shasum -a 256 FILE`) |
| `gitignore` | `.gitignore` |
| `check.yml` | `.github/workflows/check.yml` |

Leave the binaries where the user put them (often `roms/`). What is not
known yet (what a binary does) is said as such, not guessed at.

## 5. Check, commit

* `make check`: builds retro-re's tools if needed (asl, z80dasm, in the
  shared cache), then the round trip: with no pairs yet, it passes.
* `git status`: only the files above, the submodule and `.gitmodules`.
* One commit, "retro-re project set up", naming the retro-re commit
  pinned. Do not push unless asked; the user's remote may be SSH, while
  the submodule's is https.

## 6. Report

What was set up, and what comes next: open the project's own workspace
(its skills are visible from there) and start the
retro-reverse-engineering skill's first step on a binary; each new
source gets its line in `roundtrip.txt`.
