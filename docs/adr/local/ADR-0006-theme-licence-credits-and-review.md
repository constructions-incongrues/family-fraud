---
adr: ADR-0006
slug: theme-licence-credits-and-review
title: Themes may credit their files, are licensed CC BY-SA, and are reviewed like banks
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# Themes may credit their files, are licensed CC BY-SA, and are reviewed like banks

## Status

Accepted

## Context

[ADR-0004](ADR-0004-question-bank-licence.md) put question banks under CC BY-SA 4.0 and [ADR-0005](ADR-0005-bank-review-by-written-criteria.md) made proposed banks reviewable against written criteria, with unresolved findings blocking the merge. Themes were left out of both.

A theme carries pictures, music and sounds, which belong to someone far more often than questions do. An agent can now draw, compose and write questions, so most of a theme may be machine-made. Nothing records where a theme's files come from or how they were made. The reference edition itself ships a background retouched from the original game (`themes/fraud/screens/studio.png`), an exception nobody declared.

Themes by people outside the collective will live in their own repositories, listed in this one.

## Decision

1. **A theme may credit the files it names** in an optional `credits` key of `theme.json`: author, licence, source, and how it was made (`personne`, `photo`, `agent`, `modèle`, `domaine public`, `jeu d'origine`). A model-made file names its model. `check` checks the form of the credits given and refuses a credit for no file; it requires none. Review judges the rights of every file, credited or not.
2. **Licences:** `theme.json` and a theme's texts are under CC BY-SA 4.0, like the banks; each file is under the licence its credit states.
3. **Material from the original game** is allowed only as a declared exception (`made: "jeu d'origine"`), which the review judges.
4. **Review:** proposed themes, and additions to the README's table of outside themes, are reviewed against numbered criteria in `themes/GUIDE.md`, by the same mechanism as banks (ADR-0005): line comments citing a criterion, resolved threads required, no approval by the agent.
5. **Outside themes** stay in their own repositories, listed in the README with a pinned commit; a new commit means a new review.

## Consequences

### Positive

- A theme can tell anyone downloading it who made each file, how, and under which terms, in a form the machine checks.
- The reference edition's exception becomes visible instead of tacit.
- One review mechanism for banks and themes.

### Negative

- An uncredited file says nothing about its origin; only review asks.
- Credits record a claim, not a fact; a false credit is caught only by review.

### Neutral

- No rule is made about photos of private persons; each author answers for their theme.

## Alternatives Considered

### Mandatory credits

Rejected by the maintainer: a personal theme should not have to document every file, and existing themes would break.

### A free-form CREDITS.md

Rejected: the machine cannot check it, so a missing credit would go unnoticed.

### Forbidding anything from the original game, without exception

Rejected by the maintainer: the edition's studio background would have to be redrawn; declaring the exception keeps it honest.

### Hosting every theme in this repository

Rejected: pictures and sounds by many people would weigh on the repository forever, and their rights would rest on it.

## References

- `openspec/changes/curation-des-themes/`: the change this decision comes from.
- [ADR-0004](ADR-0004-question-bank-licence.md), [ADR-0005](ADR-0005-bank-review-by-written-criteria.md).
- [ADR-0020](../engineering/ADR-0020-adding-dependencies.md): an external image model is a dependency that needs approval.
