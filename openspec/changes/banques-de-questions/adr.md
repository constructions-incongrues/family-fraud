# ADR Review Manifest

## ADR Review Completed

- Date: 2026-11-29
- Reviewer: Claude (agent), for Tristan Rivoallan
- Change: banques-de-questions

## In-Force ADR Context Reviewed

- docs/adr/engineering/ADR-0002-localization.md - documentation in French, symbols and comments in English, ADRs in English
- docs/adr/engineering/ADR-0003-architecture.md - monolithic: the bank model lives in `familyfraud.py`
- docs/adr/engineering/ADR-0005-validation.md - pydantic model, JSON Schema derived from it: `bank.schema.json`
- docs/adr/engineering/ADR-0007-tests.md - 90 % line coverage holds for the new code
- docs/adr/engineering/ADR-0010-architecture-documentation.md - arc42 to update (sections 5, 8, 12)
- docs/adr/engineering/ADR-0014-work-tracking.md - `Issue served: none` in the proposal
- docs/adr/engineering/ADR-0022-review-and-merge.md - contributed banks go through the same pull request review
- No repository-level ADR existed before this change; none is superseded.

## Repository-Level ADRs Created

- docs/adr/ADR-0001-question-banks.md - questions live in per-language JSON banks, picked and merged by themes, checked without the ROM; capitals only, `/` variants, 6 answers minimum for Fast Money

## Notes

The rules on capitals and variants come from two in-game trials limited to the Bullseye round.
