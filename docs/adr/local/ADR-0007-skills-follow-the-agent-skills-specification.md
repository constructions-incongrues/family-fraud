---
adr: ADR-0007
slug: skills-follow-the-agent-skills-specification
title: The repository's skills follow the Agent Skills specification, and their tooling lives in the generator
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# The repository's skills follow the Agent Skills specification, and their tooling lives in the generator

## Status

Accepted

## Context

The repository carries two Claude Code skills, `bank-curation` and `theme-curation`, under `.claude/skills/` ([ADR-0017](../engineering/ADR-0017-agent-tooling.md)). The [Agent Skills specification](https://agentskills.io/specification) describes a skill format that several agents read, with a reference validator, `skills-ref`. The skills diverged from it (`allowed-tools` comma-separated, no `compatibility`), and nothing checked their form.

During the trials of 2026-11-29 the agent rewrote the same throwaway Python several times: comparing a bank with the original game without printing its text, and turning a word into emulator key presses. Throwaway code is neither tested nor repeatable.

## Decision

1. **Skills follow the Agent Skills specification**: `name` matching the folder, `description` within its limit, `allowed-tools` as a YAML list of exact rules, one per item, each naming the command or folder the skill needs and nothing more (least privilege), and a `compatibility` field stating that the skill works in this repository and what it needs.
2. **The reference validator (`skills-ref`, command `agentskills validate`) checks every tracked skill** in the test suite, so the pipeline refuses a non-conforming skill. `skills-ref` is a development dependency, admitted under [ADR-0020](../engineering/ADR-0020-adding-dependencies.md).
3. **Curation criteria stay outside the skills**, in `banks/GUIDE.md` and `themes/GUIDE.md`, the single source that people read without an agent; skills point to them.
4. **Code a skill runs lives in the generator** (`familyfraud.py`, `ffstate.py`), tested and covered like the rest (engineering [ADR-0007](../engineering/ADR-0007-tests.md), tests), not in a skill's `scripts/` folder.
5. **No other agent is declared** for now; ADR-0017's host list stays `claude-code`.

## Consequences

### Positive

- The skills can be read by any agent that implements the specification, the day a contributor uses one.
- What the agent used to improvise is now a tested command.

### Negative

- One more development dependency to keep up to date.
- `allowed-tools` as a YAML list departs from the letter of the specification, which describes a space-separated string; a space-separated string cannot carry exact rules such as `Bash(gh pr view:*)`. The reference validator accepts the list, and the field is marked experimental.

### Neutral

- Skills are not self-contained: they only work inside this repository, and say so.

## Alternatives Considered

### Copying the guides into each skill's references/

Rejected: two copies of the criteria would drift apart.

### A home-made test of the specification's rules

Rejected by the maintainer in favour of the reference validator, which follows the specification as it evolves.

### Helper code in scripts/

Rejected: it would escape the tests and the coverage target.

## References

- `openspec/changes/skills-conformes/`: the change this decision comes from.
- Engineering [ADR-0017](../engineering/ADR-0017-agent-tooling.md), [ADR-0020](../engineering/ADR-0020-adding-dependencies.md), [ADR-0007](../engineering/ADR-0007-tests.md).
