---
adr: ADR-0006
slug: theme-licence-credits-and-review
title: Themes are credited file by file, licensed CC BY-SA, and reviewed like banks
status: proposed
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# Themes are credited file by file, licensed CC BY-SA, and reviewed like banks

## Status

Proposed

## Context

[ADR-0004](ADR-0004-question-bank-licence.md) put question banks under CC BY-SA 4.0 and [ADR-0005](ADR-0005-bank-review-by-written-criteria.md) made proposed banks reviewable against written criteria, with unresolved findings blocking the merge. Themes were left out of both.

A theme carries pictures, music and sounds, which belong to someone far more often than questions do. An agent can now draw, compose and write questions, so most of a theme may be machine-made. Nothing records where a theme's files come from or how they were made. The reference edition itself ships a background retouched from the original game (`themes/fraud/screens/studio.png`), an exception nobody declared.

Themes by people outside the collective will live in their own repositories, listed in this one.

## Decision

1. **Every file a theme names is credited** in a `credits` key of `theme.json`: author, licence, source, and how it was made (`personne`, `photo`, `agent`, `modèle`, `domaine public`, `jeu d'origine`). A model-made file names its model. `check` refuses a named file without a credit, and a credit for no file.
2. **Licences:** `theme.json` and a theme's texts are under CC BY-SA 4.0, like the banks; each file is under the licence its credit states.
3. **Material from the original game** is allowed only as a declared exception (`made: "jeu d'origine"`), which the review judges.
4. **Review:** proposed themes, and additions to the README's table of outside themes, are reviewed against numbered criteria in `themes/GUIDE.md`, by the same mechanism as banks (ADR-0005): line comments citing a criterion, resolved threads required, no approval by the agent.
5. **Outside themes** stay in their own repositories, listed in the README with a pinned commit; a new commit means a new review.

## Consequences

### Positive

- Anyone downloading a theme knows who made each file, how, and under which terms.
- The reference edition's exception becomes visible instead of tacit.
- One review mechanism for banks and themes.

### Negative

- Themes that name files without credits stop passing `check`: a breaking change for theme authors.
- Credits record a claim, not a fact; a false credit is caught only by review.

### Neutral

- No rule is made about photos of private persons; each author answers for their theme.

## Alternatives Considered

### A free-form CREDITS.md

Rejected: the machine cannot check it, so a missing credit would go unnoticed.

### Forbidding anything from the original game, without exception

Rejected by the maintainer: the edition's studio background would have to be redrawn; declaring the exception keeps it honest.

### Hosting every theme in this repository

Rejected: pictures and sounds by many people would weigh on the repository forever, and their rights would rest on it.

## References

- `openspec/changes/curation-des-themes/`: the change this decision comes from.
- [ADR-0004](ADR-0004-question-bank-licence.md), [ADR-0005](ADR-0005-bank-review-by-written-criteria.md).
- [ADR-0020](engineering/ADR-0020-adding-dependencies.md): an external image model is a dependency that needs approval.
