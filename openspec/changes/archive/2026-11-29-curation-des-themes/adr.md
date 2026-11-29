# ADR Review Manifest

## ADR Review Completed

- Date: 2026-11-29
- Reviewer: Claude (agent), for Tristan Rivoallan
- Change: curation-des-themes

## In-Force ADR Context Reviewed

- docs/adr/ADR-0001-question-banks.md - themes keep naming banks; unchanged
- docs/adr/ADR-0003-python-mini-assembler.md - not concerned
- docs/adr/ADR-0004-question-bank-licence.md - CC BY-SA extended to theme.json and texts
- docs/adr/ADR-0005-bank-review-by-written-criteria.md - the review mechanism reused for themes
- docs/adr/engineering/ADR-0005-validation.md - credits validated by the pydantic model, schema derived
- docs/adr/engineering/ADR-0017-agent-tooling.md - the theme-curation skill lives in .claude/skills, like bank-curation
- docs/adr/engineering/ADR-0020-adding-dependencies.md - an external image model needs approval; out of this change
- docs/adr/engineering/ADR-0022-review-and-merge.md - the agent never approves
- docs/adr/engineering/ADR-0023-license.md - code stays MIT
- docs/adr/engineering/ADR-0026-agent-identity.md - comments posted under the maintainer's account

## Repository-Level ADRs Created

- docs/adr/ADR-0006-theme-licence-credits-and-review.md - optional per-file credits, their form checked by check, CC BY-SA for theme.json and texts, original-game material only as declared exception, review like banks, outside themes listed at a pinned commit

## Notes

ADR-0006 stays `proposed` until the change is applied.
