---
adr: ADR-0004
slug: question-bank-licence
title: Question banks under CC BY-SA 4.0
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# Question banks under CC BY-SA 4.0

## Status

Accepted

## Context

[ADR-0023](../engineering/ADR-0023-license.md) put the repository under MIT, which suits the generator. Since [ADR-0001](ADR-0001-question-banks.md), questions live in shared banks under `banks/`, and anyone may change any bank through a pull request. A question with its answers and points is written content, closer to a crossword than to code. The maintainer wants others to reuse the banks freely while keeping banks derived from them free.

Only one bank exists today, written by one author. Changing its licence later, once others have contributed, would need everyone's consent.

## Decision

Everything under **`banks/` is published under Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0)**. The rest of the repository stays under MIT.

- `banks/LICENSE` holds the licence text; the curation guide and the README say that proposing a bank or a change to one means publishing it under this licence.
- `pyproject.toml` keeps declaring MIT: the package is the generator, and the banks are not part of it.
- A bank's `authors` lists everyone who wrote in it, which is the attribution the licence asks for.

## Consequences

### Positive

- Banks can be reused anywhere, with credit, and derived banks stay free.
- The split matches what the files are: code under a code licence, writing under a content licence.

### Negative

- Two licences in one repository: a contributor touching both code and banks contributes under both.
- The question bank that ships with a theme is under a different licence from the generator that reads it.

### Neutral

- Nothing extracted from the original game is in `banks/`, so no third-party rights are involved.

## Alternatives Considered

### MIT for everything

Rejected: MIT is written for software, and it lets a derived bank be closed.

### CC BY 4.0

Free reuse with credit, without the share-alike condition. Rejected by the maintainer, who wants derived banks to stay free.

### CC0

Public domain, no conditions. Rejected: it drops the credit `authors` already records.

## References

- `openspec/changes/curation-des-banques/`: the change this decision comes from.
- [ADR-0023](../engineering/ADR-0023-license.md): the code licence, unchanged.
- [ADR-0001](ADR-0001-question-banks.md): shared question banks.
