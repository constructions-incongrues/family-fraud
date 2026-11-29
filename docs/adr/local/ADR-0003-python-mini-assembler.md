---
adr: ADR-0003
slug: python-mini-assembler
title: Python mini-assembler for runtime code
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: [ADR-0002]
---

# Python mini-assembler for runtime code

## Status

Accepted

## Context

[ADR-0002](ADR-0002-runtime-code-in-the-game.md) allowed the generator to add code that runs during play and required it to be written as commented bytes, with no assembler. The first piece that needs it, colouring each family from its name, is about 200 bytes of 65816 code: as raw bytes, it is hard to write, review and change. The maintainer asked to reconsider the assembler question.

The 65816 assemblers available on 2026-11-29 were asar 1.91 (the reference for patching SNES ROMs, with Python bindings to its library), ca65 2.19, 64tass and WLA-DX 10.8. None is in the mise registry; asar publishes Windows builds only, so Linux would have to compile it. Three ways to use one were weighed: the generator calls an assembler at build time; `.asm` sources and their assembled bytes are committed and checked by the pipeline; or a small assembler is written in Python.

## Decision

Runtime code is written in **65816 mnemonics with labels, assembled by a small assembler in `familyfraud.py`**, which knows only the instructions and addressing modes the added code uses and refuses anything else.

The other rules of ADR-0002 stand unchanged:

- **Opt-in**: each piece is enabled by a theme setting and absent otherwise.
- **One place**: the code lives in bank 1 free space from `0xEE00`, laid out by the generator without overlaps.
- **Checked hooks**: a diverted call is replaced only after checking its original bytes; `build` stops otherwise.
- **A Python twin**: whatever the code computes, the generator computes too, so tests check it without the ROM; the effect on screen is checked by playing.
- **Recorded addresses**: every memory address or routine the code relies on is named with how it was found.

The mini-assembler has its own tests: each instruction it knows is checked against its expected encoding, and the bytes it produces for each routine are compared once, locally, with asar's output for the same source. The existing option-defaults code is rewritten in mnemonics, and must assemble to the same bytes.

**Revisit when** the added code grows past about 1 KB or a handful of routines: then `.asm` sources assembled by asar at development time, with the assembled bytes committed and checked by the pipeline.

## Consequences

### Positive

- Added code reads as code: mnemonics, labels, comments, reviewable in a pull request.
- No new tool for theme authors, the maintainer or the pipeline; ADR-0020 and ADR-0025 are untouched.
- Labels replace hand-computed branch offsets, the most error-prone part of raw bytes.

### Negative

- An assembler of our own to keep correct; a wrong opcode in its table breaks the game at run time.
- Only the instructions in its table can be used; each new one is added with its test.

### Neutral

- Theme authors see no difference: the generator still writes bytes into the ROM.

## Alternatives Considered

### Commented bytes (ADR-0002)

No code of our own, but branch offsets and operand sizes computed by hand, and code that only its author can read.

### An assembler at build time

Readable `.asm` sources, but every theme author would have to install a romhacking tool beside uv.

### `.asm` sources assembled at development time

The cleanest once the code grows, at the cost of building asar in the pipeline outside mise. Kept as the path to take when the revisit condition is met.

## References

- [ADR-0002](ADR-0002-runtime-code-in-the-game.md): superseded by this record.
- `openspec/changes/couleurs-des-familles/`: the first change to use it.
- [ADR-0020](../engineering/ADR-0020-adding-dependencies.md) and [ADR-0025](../engineering/ADR-0025-tools.md): why no assembler is installed.
- asar: https://github.com/RPGHacker/asar
