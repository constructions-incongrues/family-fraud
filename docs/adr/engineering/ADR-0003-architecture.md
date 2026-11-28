---
adr: ADR-0003
slug: architecture
title: Software architecture
status: accepted
revision: 1
date: 2026-11-28
authors: [Tristan Rivoallan]
supersedes: []
traits:
  architecture:
    pattern: monolithic
---

# Software architecture

## Status

Accepted

> **What is this file?** A convention ontrack-engineering proposes to your
> repository, with the values it recommends. While it says
> `status: proposed`, you may edit it freely. `revision:` dates the
> convention, not the file: you do not fill it, and it only moves when the
> convention changes. `rejected` is a full ruling: when the convention
> does not apply here, rule `rejected`, remove the whole `traits:` block,
> and say what stands in for it.
> [ADR-0001](ADR-0001-record-architecture-decisions.md) explains the
> mechanics.

## Context

While this key is empty, an agent adding a module to this repository
invents a structure, and invents a different one each time, because it
infers from whichever file it has open. Once the value is written, it knows
where code goes and what may depend on what.

The convention comes early because it is expensive to undo: a directory
layout and dependency boundaries change one module at a time, long after
anyone stopped thinking about them.

Where the architecture is *documented* is a separate convention, proposed by
[ADR-0010](ADR-0010-architecture-documentation.md).

## Decision

**What ontrack-engineering recommends, and why.**

| Key | Recommended value | Reason |
| --- | --- | --- |
| `architecture.pattern` | `hexagonal` | **it suits agentic work**: the domain depends on no I/O, so an agent writes and tests it without a running environment, and changes an adapter without touching the domain |

The reason deserves unpacking, because it is not the usual one. A hexagonal
pattern bounds what an agent has to hold in mind to change a rule: the
domain alone, with no database, no network, no framework. It is also what
makes a change checkable without standing up an environment, so an agent
knows whether it broke something instead of assuming it did not.

**This recommendation does not bind your repository.** It holds for an
application service of moderate size. Under about 500 lines, or for a
repository that is not a service, `monolithic` is often the honest value;
and if the convention has no object here, rule `rejected`.

**Ruling. Departure from the recommendation: `monolithic` instead of `hexagonal`.** This repository is not a service: it is one command-line program of about 1,450 lines. The layout, as it stands in `spike/`: `familyfraud.py` holds the commands and everything a theme can change; one module per format of the game sits beside it (`ffcodec` for questions, `ffpack` for packed graphics, `ffmusic` for scores, `ffsound` for samples) and `ffstate` reads emulator save states for testing. The format modules do not import `familyfraud`, except `ffstate`.

## Consequences

### Positive

- An agent adds a theme key in `familyfraud.py` and a format in its own module, without a structure to invent.
- Nothing to wire: the whole program is read in one sitting.

### Negative

- File formats of the game and file formats of the theme (PNG, MIDI, WAV, JSON) are mixed in the same functions, so a codec cannot be tested without files on disk.
- `familyfraud.py` is two thirds of the code and keeps growing with each covered element.

### Neutral

- The code is to leave `spike/` before it is handed to someone else; the pattern does not change with the directory name.

## Alternatives Considered

### `hexagonal`

Ports and adapters: the domain depends on no I/O.

### `layered`

Classic layers, each knowing only the next one down.

### `microservices`

Services deployed separately.

### `monolithic`

One deployable, without strong internal boundaries.

### `event-driven`

Components communicate through events.

### `soa`

Shared services, coupled through contracts.

## References

- Suggested skills: `architecture` and `system-design` from `engineering@knowledge-work-plugins`.
- [ADR-0001](ADR-0001-record-architecture-decisions.md): how ontrack-engineering ADRs are ruled on.

**The key.**

| Key | What it holds | Allowed values |
| --- | --- | --- |
| `architecture.pattern` | the pattern that structures this repository's code | `event-driven`, `hexagonal`, `layered`, `microservices`, `monolithic`, `soa` |

**One key, on purpose.** ontrack-engineering does not carry your directory layout,
package names or dependency rules: they are decided in your repository and
written in this ADR's body. The trait carries only what an agent must read
without interpreting.

**An empty key is not a value**: this one is required. The value is
written in this file and nowhere else; whoever needs it links here. See
ADR-0001 for the check command.
