---
adr: ADR-0023
slug: license
title: License
status: accepted
revision: 1
date: 2026-11-28
authors: [Tristan Rivoallan]
supersedes: []
check: npx --no-install ontrack-engineering-check ADR-0023
traits:
  license:
    spdx: MIT
---

# License

## Status

Accepted

> **What is this file?** A convention ontrack-engineering proposes to your
> repository, with the values it recommends. While it says
> `status: proposed`, you may edit it freely. `revision:` dates the
> convention, not the file: you do not fill it, and it only moves when the
> convention changes. `rejected` is a full ruling: when the convention
> does not apply here, rule `rejected`, remove the whole `traits:` block,
> and say what stands in for it.
> [ADR-0001](ADR-0001-record-architecture-decisions.md) explains the
> mechanics.

## Context

**A repository with no licence may not be reused.** Without one, copyright
law applies by default: whoever reads the code on GitHub may view and fork
it there, but has no right to copy, change or distribute it. This holds
whether or not the repository publishes a package, so the convention does not
wait for [ADR-0012](ADR-0012-delivery.md)'s `delivery.target`.

While this key is empty, an agent creating `package.json` or
`pyproject.toml` does not know **which licence to declare**. The tools do
not decide for it: measured on 2026-11-15, `npm init -y` (npm 12.2.2) and
`uv init` write no licence field at all. The agent writes MIT out of habit,
or nothing. On a published package, either one is a decision nobody made.

**The licence is an SPDX expression.** SPDX gives each licence a short
identifier (`MIT`, `Apache-2.0`), and expressions combine them
(`MIT OR Apache-2.0`). npm's `license` field takes one. So does
`[project] license` in `pyproject.toml` since PEP 639. npm also reserves
`UNLICENSED` for a package nobody may reuse.

**Not concerned:** the licences of the dependencies and whether they are
compatible with yours. That is licence compliance, which
[ADR-0019](ADR-0019-vulnerabilities.md) leaves out. Nor are SPDX headers
in source files.

## Decision

**What ontrack-engineering recommends, and why.**

| Key | Recommended value | Reason |
| --- | --- | --- |
| `license.spdx` | `MIT` | short, read the same way everywhere, and the most common licence on npm: whoever installs the package knows what it allows. `Apache-2.0` when an explicit patent grant matters to those who use the code |

Any SPDX expression is a value. Use `UNLICENSED` for a private
repository that nobody outside may reuse.

**Why ontrack-engineering itself is under MIT-0, not MIT.** ontrack-engineering's ADRs are
copied into other repositories and rewritten there. MIT requires keeping its
copyright notice in every copy, which would mean a notice in each imported
ADR. MIT-0 drops that condition. A package someone installs has no such
problem: the notice stays in its `LICENSE`, and MIT costs nothing.

**What ontrack-engineering fixes, whatever you rule:**

1. **The root manifest declares the value**: `"license"` in
   `package.json`, `license` under `[project]` in `pyproject.toml`, as the
   same SPDX expression.
2. **A licence file is committed at the root**, named `LICENSE`,
   `LICENSE.md`, `LICENSE.txt` or `COPYING`, with the licence's full text.
   `UNLICENSED` needs none.
3. **The copyright holder is the organisation that owns the repository**,
   or else the people named in this ADR's `authors:`. The agent writes it in
   the licence file's copyright line and nowhere else. It is not a key: it
   is needed once, to write the file, and read from it afterwards.

**Ruling.** The recommendation is adopted as is: `MIT`, with Constructions Incongrues, the organisation that owns the repository, as copyright holder. The licence covers the generator and the Family Fraud theme. It does not cover the original game or anything taken from it, including the studio backdrop `themes/fraud/screens/studio.png`, which is the game's own picture, retouched.

## Consequences

### Positive

- Anyone may reuse and modify the generator and the theme, keeping the notice.
- An agent writing a manifest knows which licence to declare.

### Negative

- One tracked file, the studio backdrop, is not ours to license; the README has to keep saying so.

### Neutral

- The game itself is never in the repository, so its rights are untouched by this ruling.

## Alternatives Considered

### `Apache-2.0`

As permissive as MIT, with an explicit patent grant and a clause that ends
it for whoever sues over a patent. It is longer to read, and it asks for a
`NOTICE` file to be kept when there is one. It is worth it when the code
touches an area where patents are filed.

### `MIT-0`

MIT without the obligation to keep the notice. It suits text meant to be
copied and rewritten, as ontrack-engineering's ADRs are. For a package, the
notice costs nothing, and MIT is the identifier people already know.

### A copyleft licence (`GPL-3.0-or-later`)

Whoever distributes a modified version must publish its source under the
same licence. It protects the code from closed reuse. Many companies refuse
it in their dependencies, so it costs a package most of its potential
users.

### `UNLICENSED`

Nobody may reuse the code. It is the right value for a private repository,
and the wrong one for a public repository that expects contributions or
reuse.

### A key in ADR-0012

A licence accompanies a package, but it also applies to a public repository
that publishes nothing. Putting it in ADR-0012 would tie it to
`delivery.target`, and would make every repository that ruled ADR-0012
rule on it again for a convention that is not ADR-0012's.

## References

- Original to ontrack-engineering.
- [ADR-0001](ADR-0001-record-architecture-decisions.md): how ontrack-engineering ADRs are ruled on.
- [ADR-0012](ADR-0012-delivery.md): what accompanies a version.
- [ADR-0019](ADR-0019-vulnerabilities.md): leaves dependency licence compliance out.
- GitHub: [licensing a repository](https://docs.github.com/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository). [choosealicense.com: no license](https://choosealicense.com/no-permission/). npm: [`license` in package.json](https://docs.npmjs.com/cli/v11/configuring-npm/package-json#license). Python: [PEP 639](https://peps.python.org/pep-0639/), [writing `pyproject.toml`: license](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#license). [SPDX license list](https://spdx.org/licenses/). Read on 2026-11-15.

**The key.**

| Key | What it holds | Allowed values |
| --- | --- | --- |
| `license.spdx` | the licence others may use the repository under | an SPDX license expression, or `UNLICENSED` |

**An empty key is not a value.** The value is written in this file and
nowhere else; whoever needs it links here. See ADR-0001 for the check
command.
