# ADR Review Manifest

## ADR Review Completed

- Date: 2026-11-29
- Reviewer: Claude
- Change: portrait-depuis-photo

## In-Force ADR Context Reviewed

- docs/adr/ADR-0003-python-mini-assembler.md - unchanged; `portrait` adds no runtime code to the game
- docs/adr/ADR-0006-theme-licence-credits-and-review.md - portraits from photos are credited `agent` with the photo as source
- docs/adr/ADR-0008-one-portrait-per-person.md - `portrait` produces exactly that one portrait per person; poses stay frozen
- docs/adr/ADR-0007-skills-follow-the-agent-skills-specification.md - the theme-curation skill gains a step, its tooling stays in the generator
- docs/adr/engineering/ADR-0003-architecture.md - the command stays in the single generator file
- docs/adr/engineering/ADR-0005-validation.md - command arguments are checked at the boundary, refusals on one line
- docs/adr/engineering/ADR-0018-dependencies.md - Pillow is followed by Dependabot like pydantic
- docs/adr/engineering/ADR-0020-adding-dependencies.md - Pillow admitted: name from its docs, `pillow` not `PIL`, three-day cooldown, maintainer approval

## Repository-Level ADRs Created

- docs/adr/ADR-0009-portraits-from-photos-with-pillow.md - a fixed photo-to-portrait pass in the generator, heads placed by hand, Pillow for reading images, photo sources kept out of the repository

## Notes

- The family portrait ADR was renumbered from 0007 to 0008 (it shared 0007 with the skills ADR); the new ADR takes 0009.
