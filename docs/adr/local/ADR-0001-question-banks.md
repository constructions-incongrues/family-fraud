---
adr: ADR-0001
slug: question-banks
title: Question banks
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# Question banks

## Status

Accepted

## Context

A theme carried one list of questions, inline in `theme.json` or in a file beside it. The Family Fraud edition has to hold several games, other people are to contribute questions, and editions in other languages are wanted, starting with English. Questions could not be shared between themes, proposed without editing a theme, or tell where their points come from.

Two in-game trials on 2026-11-29 (Bullseye round, trial ROMs built from the user's copy) showed that an answer written with a lower-case letter cannot be found from the keyboard, and that variants separated by `/` are accepted.

## Decision

Questions are kept in **banks**, one JSON file per bank at `banks/<language>/<name>.json`, carrying `language`, `title`, `authors`, `source` (`sondage` or `inventé`), and a `main` and/or a `fast_money` list. A theme declares its `language` (`fr` by default, or `en`) and picks banks with `"questions": {"banks": [...]}`; the generator merges them in order, drops repeated questions and keeps the first 1,536 main and 512 Fast Money questions.

Bank content follows rules the machine checks without the ROM, locally with `check` and on every pull request:

- answers are written in capitals; banks have no `keep_case`;
- accepted spellings are variants separated by `/`;
- a Fast Money question has at least 6 answers;
- only characters the game can show in the bank's language; `en` has no accented letters;
- a bank's language matches its theme's.

Banks are contributed by pull request. Nothing taken from the original game ever goes into a bank.

## Consequences

### Positive

- One question can serve several themes and editions, and a contributor needs neither the game nor a theme.
- Each bank says whether its points come from a survey or were invented.
- The rules learnt in play are enforced by the pipeline, not by memory.

### Negative

- The existing Fast Money questions of the Family Fraud edition have 3 or 4 answers and must be completed.
- Choosing whole files only: a theme cannot take half a bank.
- Two formats for questions coexist: banks, and the inline form kept for themes extracted from the original game.

### Neutral

- English costs no generator work: the original game is in English.
- How the game draws questions among its slots is still unknown; merge order may matter later.

## Alternatives Considered

### Tags inside banks

Pick questions by tag (`cuisine`, `grivois`) rather than by file. More flexible, one more rule to learn; deferred until there are enough banks to need it.

### A spreadsheet that the maintainer imports

A gentler entry point for non-technical contributors, at the cost of an import step and a second format. Set aside: contributors are expected to open pull requests.

### Keeping `keep_case` in banks

It preserves the original game's mixed-case answers, but answers written that way by the generator cannot be found in play.

## References

- `openspec/changes/banques-de-questions/`: the change this decision comes from.
- [ADR-0005](../engineering/ADR-0005-validation.md): pydantic model and derived JSON Schema.
- [ADR-0002](../engineering/ADR-0002-localization.md): documentation in French, ADRs in English.
