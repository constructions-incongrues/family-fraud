# ADR Review Manifest

## ADR Review Completed

- Date: 2026-11-29
- Reviewer: Claude (agent), for Tristan Rivoallan
- Change: couleurs-des-familles

## In-Force ADR Context Reviewed

- docs/adr/ADR-0001-question-banks.md - unrelated to colours; no conflict
- docs/adr/engineering/ADR-0003-architecture.md - monolithic: the runtime code is built in `familyfraud.py`
- docs/adr/engineering/ADR-0007-tests.md - 90 % coverage: the Python twin and the byte layout are tested
- docs/adr/engineering/ADR-0014-work-tracking.md - the change serves constructions-incongrues/family-fraud#50
- docs/adr/engineering/ADR-0020-adding-dependencies.md - no assembler is admitted
- docs/adr/ADR-0003-python-mini-assembler.md - added 2026-11-29 after this review: runtime code is written in mnemonics and assembled in Python; supersedes ADR-0002

## Repository-Level ADRs Created

- docs/adr/ADR-0002-runtime-code-in-the-game.md - the generator may add opt-in code that runs during play, in bank 1 free space, behind checked hooks, with a Python twin of what it computes

## Notes

ADR-0002 was created by this change, then superseded the same day by ADR-0003 at the maintainer's request, after the assembler options were weighed.

The investigation's addresses come from save states of the original game; one of them (the per-frame transfer) is still to be confirmed in play.
