---
adr: ADR-0005
slug: bank-review-by-written-criteria
title: Proposed banks are reviewed against written criteria, and unresolved findings block the merge
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# Proposed banks are reviewed against written criteria, and unresolved findings block the merge

## Status

Accepted

## Context

`check` blocks a bank that breaks a mechanical rule (characters, capitals, six Fast Money answers). It cannot tell whether a question plays well: a quiz question with one right answer, or answers too long to type on the letter grid in 45 seconds, pass `check` and spoil a round. Judging that takes reading, which an agent can do.

The rules in force constrain how such a review may block:

- [ADR-0022](../engineering/ADR-0022-review-and-merge.md) rules review by the agent with no required approval, and the agent never approves a pull request. `.claude/settings.json` refuses `gh pr review` to the agent.
- [ADR-0026](../engineering/ADR-0026-agent-identity.md) has the agent act under the maintainer's account.
- [ADR-0015](../engineering/ADR-0015-secrets.md) keeps secrets out of the repository and its pipeline, so the pipeline cannot call a model.

## Decision

1. **Criteria are written in `banks/GUIDE.md`, numbered**, each with a passing and a failing example. A review blocks only on a numbered criterion, never on taste or tone. The guide changes through pull requests like any file.
2. **The review runs in the maintainer's Claude Code session**, on demand, by pull request number, not in the pipeline.
3. **A blocking finding is a line comment on the pull request** (`gh api repos/{repo}/pulls/{n}/comments`), citing its criterion. That endpoint cannot approve, so the agent still never approves and the refusal of `gh pr review` stays as it is.
4. **The `main` ruleset requires review threads to be resolved before merging.** A thread closes when the finding is fixed, or when the maintainer judges it moot.
5. **Advice does not block.** Findings the guide marks as advice, such as a question close in meaning to one in another bank, go in a general comment, which opens no thread.

## Consequences

### Positive

- A contributor sees exactly which written rule a finding rests on, and can argue with it in the thread.
- No secret, no pipeline cost, no change to ADR-0022's rule that the agent never approves.
- The same guide serves people writing banks without Claude Code.

### Negative

- The review happens only when the maintainer runs it; a pull request nobody reviews is not blocked by this mechanism.
- Requiring resolved threads applies to every pull request on `main`, not only banks.

### Neutral

- Comments appear under the maintainer's account, as for everything the agent publishes (ADR-0026).

## Alternatives Considered

### A pipeline job that calls a model

Rejected: it needs an API key in the pipeline, against ADR-0015, and costs money on every pull request.

### `gh pr review --request-changes`

Rejected: it requires loosening the refusal of `gh pr review` that enforces ADR-0022, and with no required approval a "changes requested" review does not block the merge on its own.

### Advice only, never blocking

Rejected by the maintainer: shared banks rely on review to keep them playable.

## References

- `openspec/changes/curation-des-banques/`: the change this decision comes from.
- [ADR-0022](../engineering/ADR-0022-review-and-merge.md), [ADR-0026](../engineering/ADR-0026-agent-identity.md), [ADR-0015](../engineering/ADR-0015-secrets.md).
- [ADR-0001](ADR-0001-question-banks.md): question banks.
