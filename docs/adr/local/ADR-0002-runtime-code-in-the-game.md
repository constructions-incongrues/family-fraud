---
adr: ADR-0002
slug: runtime-code-in-the-game
title: Runtime code in the game
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# Runtime code in the game

## Status

Accepted

## Context

The generator rewrites data in the ROM: questions, pictures, colours, music. Once, it also added code: the option defaults run a few instructions from bank 1 free space (`0xEE00`) through a diverted start-up call. Colouring each family from its name (`openspec/changes/couleurs-des-familles`) needs code that runs during play, every frame, and reads the game's working memory at addresses found by inspecting save states. That is a new kind of commitment: the generator now depends on how the game behaves at run time, not only on where its data sits.

## Decision

The generator may add code that runs during play, under these rules:

- **Opt-in**: each piece is enabled by a theme setting and is absent otherwise, so a theme that does not ask for it builds the same ROM as before.
- **One place**: the code lives in the free space of bank 1 from `0xEE00`, laid out by the generator; each piece checks it does not overlap another.
- **Checked hooks**: a diverted call is replaced only after checking that the original bytes are the expected ones; `build` stops otherwise.
- **Bytes, not an assembler**: the code is written as commented bytes in `familyfraud.py`, with no assembler dependency (ADR-0020).
- **A Python twin**: whatever the code computes, the generator can compute too, so tests check it without the ROM. The effect on screen is checked by playing.
- **Recorded addresses**: every memory address or routine the code relies on is named in the code with how it was found.

## Consequences

### Positive

- Behaviour the original game does not have becomes possible, while themes that do not use it stay byte-identical.
- The tests still cover what can be covered without the game.

### Negative

- A wrong address or a full frame budget breaks the game at run time, which no automated check sees.
- Hand-written 65816 bytes are harder to review than data.

### Neutral

- The option defaults already follow these rules.

## Alternatives Considered

### An assembler (asar, ca65)

Readable sources and labels, at the cost of a new tool to admit and pin, and of a build step the generator does not have.

### Data changes only

Keeps the generator simple, and rules out any behaviour the original game does not have.

## References

- `openspec/changes/couleurs-des-familles/`: the change this decision comes from.
- [ADR-0020](../engineering/ADR-0020-adding-dependencies.md): admitting dependencies.
- [ADR-0007](../engineering/ADR-0007-tests.md): coverage of what can be tested without the game.
