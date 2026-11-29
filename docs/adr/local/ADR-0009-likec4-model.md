---
adr: ADR-0009
slug: likec4-model
title: LikeC4 model for the architecture views
status: accepted
date: 2026-11-30
authors: [Tristan Rivoallan]
supersedes: [engineering/ADR-0010]
check: 'test "$(ls docs/architecture/arc42/*.md | wc -l)" -eq 12 && ls docs/architecture/model/*.c4'
traits:
  architecture:
    document: arc42
    model: likec4
    diagrams: mermaid
---

# LikeC4 model for the architecture views

## Status

Accepted

## Context

[Engineering ADR-0010](../engineering/ADR-0010-architecture-documentation.md) adopted arc42 and Mermaid, and departed from its own recommendation with `model: none`, to be revisited if the generator grew separate components.

Nothing observed in this repository calls for the change: the generator still has six Python files, and one Mermaid diagram still holds its structure. The maintainer chose the model.

## Decision

- **`document: arc42`** is kept: `docs/architecture/arc42/`, one file per section, section 9 linking to `docs/adr/`.
- **`model: likec4`** replaces `none`: the model lives in `docs/architecture/model/`, as LikeC4 `.c4` files.
- **`diagrams: mermaid`** is kept, for what the model does not show: runtime (section 6) and cross-cutting concepts (section 8).
- **Sections 3, 5 and 7 show views of the model.** Their hand-drawn Mermaid diagrams are removed once the views exist. Nothing the model holds is redrawn in Mermaid.

LikeC4 is admitted separately, under engineering [ADR-0020](../engineering/ADR-0020-adding-dependencies.md).

**The check is this repository's own command.** The one engineering ADR-0010 ships reads the traits of the imported copy, which still says `model: none`, so it would pass without a model.

## Consequences

### Positive

- Context, building blocks and deployment come from one source, in text an agent can change and a review can diff.

### Negative

- A second tool to install and keep up to date: LikeC4 1.61.1 unpacks to 12.7 MB and requires Node 22.23.3 or later.
- GitHub does not render `.c4` files: the views have to be exported or opened with LikeC4, and a committed export can drift from the model.
- The model still has to be kept true to the code by hand.
- The check fails until the first `.c4` file exists, and it verifies presence only, not that the sections use the model.

### Neutral

- The pipeline does not run `ontrack check`, so a failing check blocks nothing.

## Alternatives Considered

### Keep `model: none`

No tool to install, and one Mermaid diagram is enough for the current structure. This was the state before this record.

### `document: none`

Drop the twelve sections. Rejected: they are kept up to date and changes rely on them.

## References

- [Engineering ADR-0010](../engineering/ADR-0010-architecture-documentation.md): superseded by this record.
- [Engineering ADR-0020](../engineering/ADR-0020-adding-dependencies.md): how LikeC4 is admitted.
- [LikeC4](https://likec4.dev/)
