Issue served: constructions-incongrues/family-fraud#63

## Why

Les skills `bank-curation` et `theme-curation` s'écartent de la [spécification Agent Skills](https://agentskills.io/specification) : `allowed-tools` est une liste à virgules au lieu d'une liste séparée par des espaces, et `compatibility` manque alors qu'elles ne marchent que dans ce dépôt, avec `uv`, `gh`, et la ROM et ares pour l'essai en jeu. Rien ne vérifie leur forme. Et pendant les essais du 2026-11-29, l'agent a réécrit plusieurs fois le même code jetable : la comparaison d'une banque au jeu d'origine (critère C5) et la suite de touches qui tape un mot sur la grille du jeu. Du code improvisé à chaque séance n'est ni testé ni reproductible.

## What Changes

- **Skills conformes** : `allowed-tools` au format de la spécification (règles plus larges, séparées par des espaces) ; un champ `compatibility` qui dit que la skill vit dans ce dépôt et ce qu'elle demande ; les guides `banks/GUIDE.md` et `themes/GUIDE.md` restent hors des skills, comme source unique lisible sans agent, et `compatibility` le dit.
- **Validation** : `skills-ref validate` (paquet `skills-ref`, en dépendance de développement après accord, ADR-0020) vérifie chaque skill de `.claude/skills/` suivie par git, dans les tests donc dans le pipeline.
- **Aides dans le générateur**, testées et couvertes, que les skills appellent au lieu d'improviser :
  - `familyfraud.py similar MOTS…` : nombre de questions du jeu d'origine (`themes/original/questions.json`, sur la machine seulement) qui partagent au moins deux de ces mots, sans jamais en afficher le texte ;
  - `ffstate.py keys TEXTE [2]` : la suite de touches d'ares qui tape ce texte sur la grille, pour la manette 1 ou 2.
- **Agents** : aucun autre agent n'est déclaré (ADR-0017 reste à `claude-code`).

## Capabilities

### New Capabilities
- `skill-conformance` : forme des skills du dépôt selon la spécification Agent Skills, et leur validation.

### Modified Capabilities
- `bank-curation` : la relecture compare au jeu d'origine par `familyfraud.py similar`.
- `theme-curation` : l'essai en jeu tape les réponses avec `ffstate.py keys`.

## Impact

- `.claude/skills/bank-curation/SKILL.md`, `.claude/skills/theme-curation/SKILL.md` : frontmatter et renvois aux commandes.
- `generator/familyfraud.py` (`similar`), `generator/ffstate.py` (`keys`), tests.
- `pyproject.toml` et `uv.lock` : `skills-ref` dans le groupe `dev`.
- arc42 (sections 5 et 8), une décision nouvelle (skills conformes à la spécification, aides dans le générateur).
