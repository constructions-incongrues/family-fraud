<!-- ontrack:begin -->
## Project instructions (ontrack)

When asked to review, rule on or supersede an ADR, run `npx ontrack review [adr]` and follow its output. When asked to record a new decision, run `npx ontrack decide` and follow its output.

### Record architecture decisions (engineering/ADR-0001-record-architecture-decisions)

```yaml
record-architecture-decisions:
  format: nygard
```

### Localization (engineering/ADR-0002-localization)

```yaml
localization:
  language:
    default: french
    documentation:
    commits:
    code: english
    comments: english
```

- Write documentation, commit messages, code and comments in the language the matching `localization.language` key rules (`localization.language.default` when that key is empty) from the first draft, and never write English first to translate it.

### Software architecture (engineering/ADR-0003-architecture)

```yaml
architecture:
  pattern: monolithic
```

### Languages (engineering/ADR-0004-languages)

```yaml
languages:
  main:
    name: Python
```

### Validation (engineering/ADR-0005-validation)

```yaml
validation:
  boundary: pydantic
  data_files: json-schema
```

### Commits (engineering/ADR-0006-commits)

```yaml
commits:
  scopes: [generator, theme]
  tool: hook
```

### Tests (engineering/ADR-0007-tests)

```yaml
tests:
  coverage_target: 90
```

### Documentation (engineering/ADR-0008-documentation)

```yaml
docs:
  tool: none
  root: docs/
  audience: public
```

### Branching (engineering/ADR-0009-branching)

```yaml
branching:
  model: github-flow
  merge: squash
  prefixes: [feat, fix, docs, chore]
```

### Forge and continuous integration (engineering/ADR-0011-forge-and-ci)

```yaml
forge:
  vendor: github
  gate: blocking
  audit: zizmor
  integration: queue
```

### Delivery (engineering/ADR-0012-delivery)

```yaml
delivery:
  target: none
  environments: []
  release_tool: release-please
  release_notes: highlights
  registry: none
deployment:
  manifests: none
```

### Work tracking (engineering/ADR-0014-work-tracking)

```yaml
tracking:
  tool: github-issues
  project: constructions-incongrues/family-fraud
```

### Secrets (engineering/ADR-0015-secrets)

```yaml
secrets:
  storage: none
  guard: gitleaks
```

### Changes (engineering/ADR-0016-changes)

```yaml
changes:
  framework: openspec
  schema: spec-driven-with-adr
```

### Agent tooling (engineering/ADR-0017-agent-tooling)

```yaml
agent:
  hosts: [claude-code]
```

### Dependencies (engineering/ADR-0018-dependencies)

```yaml
dependencies:
  updater: dependabot
  automerge: patch
```

### Vulnerabilities (engineering/ADR-0019-vulnerabilities)

```yaml
vulnerabilities:
  sbom: cyclonedx
  scanner: grype
  fail_on: critical
```

### Adding a dependency (engineering/ADR-0020-adding-dependencies)

```yaml
admission:
  approver: person
  install_scripts: ignored
```

### Review and merge (engineering/ADR-0022-review-and-merge)

```yaml
review:
  by: agent
  approvals: 0
```

### License (engineering/ADR-0023-license)

```yaml
license:
  spdx: MIT
```

### Code scanning (engineering/ADR-0024-code-scanning)

```yaml
code_scanning:
  tool: codeql
  fail_on: high
```

### Tools outside the package manager (engineering/ADR-0025-tools)

```yaml
tools:
  manager: mise
```

### Agent identity (engineering/ADR-0026-agent-identity)

```yaml
agent:
  identity: maintainer
```

### Writing (engineering/ADR-0028-writing)

```yaml
writing:
  glossary: docs/glossary.md
  loanwords: keep
```

- Write the term of the glossary at `writing.glossary`, never a form from the `avoid <language>` column of the language you are writing, in documentation, code comments, commit messages and pull requests.
- For a technical term the glossary lacks, follow `writing.loanwords`, and propose an entry in a pull request, which a person accepts.

### LikeC4 model for the architecture views (local/ADR-0009-likec4-model)

```yaml
architecture:
  document: arc42
  model: likec4
  diagrams: mermaid
```

<!-- ontrack:end -->

<!-- incongru-voix: illich — seuil 0,2 à 1,1 aujourd'hui (6 conventions), 1,2 à 10 si les 26 sont décidées et suivies — c'est l'auteur, seul mainteneur, qui perd le temps -->
## Seuil de l'enrôlement ontrack (calcul du 2026-11-28)

Question posée : à partir de quand l'outillage de conventions coûte-t-il plus de temps qu'il n'en rend à ce dépôt ? Les chiffres sont des ordres de grandeur ; refaites la division avec les vôtres.

**Ce qui est mesuré** (`wc` sur l'arbre de travail) :

| | Lignes | Mots |
|---|---|---|
| Code du générateur (`spike/*.py`) | 1 455 | 13 280 |
| Conventions importées (`docs/adr/engineering/`) | 6 777 | 45 376 |
| Rapport | 4,7 | 3,4 |

Lire une fois les 27 conventions : environ 3 h 45 à 200 mots par minute. `node_modules` : 20 Mo pour un générateur sans dépendance.

**Temps englouti** (attention de l'auteur, pas temps de l'agent) :

| Poste | Estimation |
|---|---|
| Enrôlement et 6 décisions déjà prises | 0 h 45 |
| 20 décisions restantes, 3 à 5 minutes chacune | 1 h à 1 h 40 |
| Douze fichiers arc42 à relire et tenir vrais (ADR-0010) | 1 h à 2 h |
| Schéma OpenSpec à copier, ajuster sur trois points, suivre (ADR-0016) | 0 h 30 à 1 h |
| Re-décider quand une convention change de révision (plusieurs en sont déjà à la 3 ou à la 5) | 0 h 30 à 1 h 30 |
| **Total si tout est décidé et suivi** | **4 h à 7 h** |

**Temps rendu** : ce que l'agent n'a plus à deviner ni l'auteur à répéter, soit 2 à 5 minutes par séance. D'ici le 28 février 2027, 20 à 40 séances : **0 h 40 à 3 h 20**.

**Seuil = englouti / rendu, sur la période :**

| Scénario | Englouti | Rendu | Seuil |
|---|---|---|---|
| S'arrêter aux 6 conventions décidées, sans arc42 ni schéma | 0 h 45 | 0 h 40 à 3 h 20 | 0,2 à 1,1 |
| Les 26 décidées et suivies | 4 h à 7 h | 0 h 40 à 3 h 20 | 1,2 à 10 |

Le second scénario passe au-dessus de 1 sur toute la fourchette. Il ne repasse dessous qu'après 50 à 200 séances, ou si une seconde personne contribue : le temps rendu se compte alors par contributeur, et le coût non.

Onze des vingt conventions ouvertes règlent une machinerie que ce dépôt n'a pas (intégration continue, livraison, mises à jour de dépendances, vulnérabilités, provenance, analyse de code, secrets, outils, revue, branches, identité d'agent). Ontrack dit lui-même qu'aucune n'a à être décidée : le dépôt fonctionne avec des conventions ouvertes.

**Convivialité de l'outil, trois questions :**

| | Réponse |
|---|---|
| L'usager peut-il comprendre comment ça marche ? | Oui : des fichiers Markdown et un bloc dans ce fichier. |
| Peut-il le réparer ? | Oui : l'auteur d'ontrack est le mainteneur de ce dépôt. |
| Peut-il s'en passer ? | Oui : supprimer `docs/adr/`, `package.json` et ce bloc ne touche pas au générateur. |

Trois oui : l'outil reste dans la main de celui qui s'en sert. Ce qui franchit le seuil ici n'est pas l'outil, c'est la dose.

**Règles qui en découlent, à suivre ou à écarter :**

1. Décider une convention quand le dépôt y répond déjà ou quand une décision manque vraiment à un travail en cours ; laisser les autres ouvertes.
2. Recompter à la première contribution d'une seconde personne.
3. Avant de créer les douze fichiers arc42 ou de copier le schéma OpenSpec, vérifier que le travail du mois en a l'usage.
