# ADR Review Manifest

## ADR Review Completed

- Date: 2026-11-29
- Reviewer: Claude (agent), for Tristan Rivoallan
- Change: familles-du-theme

## In-Force ADR Context Reviewed

- docs/adr/ADR-0001-question-banks.md - unrelated; no conflict
- docs/adr/ADR-0003-python-mini-assembler.md - supersedes ADR-0002; the `family_colours` change is written in mnemonics with its Python twin
- docs/adr/ADR-0004-question-bank-licence.md - unrelated
- docs/adr/ADR-0005-bank-review-by-written-criteria.md - unrelated
- docs/adr/ADR-0006-theme-licence-credits-and-review.md - portraits are theme files: creditable, reviewed with the theme
- docs/adr/engineering/ADR-0003-architecture.md - monolithic: everything stays in `familyfraud.py`
- docs/adr/engineering/ADR-0005-validation.md - `families` is validated by pydantic; `theme.schema.json` is regenerated
- docs/adr/engineering/ADR-0007-tests.md - 90 % coverage
- docs/adr/engineering/ADR-0014-work-tracking.md - the change serves constructions-incongrues/family-fraud#65
- docs/adr/engineering/ADR-0020-adding-dependencies.md - no new dependency

## Repository-Level ADRs Created

- docs/adr/ADR-0007-one-portrait-per-person.md - a theme family is five portraits; the generator derives every view; Select order decides which family is replaced; poses frozen; `contestants` and `families` exclusive

## Notes

The scene-block mapping (block n = member n, person k = family k) is a hypothesis to confirm in play before any code; the ADR does not depend on it.
