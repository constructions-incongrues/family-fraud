## Context

Deux skills sont suivies par git : `.claude/skills/bank-curation/` et `.claude/skills/theme-curation/` (ADR-0017 engineering les place là). Leur frontmatter porte `name`, `description`, `allowed-tools` en liste à virgules et `license` ; leurs critères vivent dans `banks/GUIDE.md` et `themes/GUIDE.md`. La spécification Agent Skills (agentskills.io) demande `name` égal au dossier, `description` ≤ 1 024 caractères, `allowed-tools` (expérimental) en liste séparée par des espaces, `compatibility` (≤ 500 caractères) quand il y a des prérequis, des renvois en chemins relatifs, et fournit `skills-ref validate` (paquet PyPI `skills-ref` 0.1.1, Python ≥ 3.11, dépendances `click` et `strictyaml`).

Pendant les essais du 2026-11-29, l'agent a improvisé en Python la comparaison au jeu d'origine (mots anglais communs, sans afficher le texte) et les suites de touches pour la grille (manettes 1 et 2, avec la grille linéaire où « gauche » depuis A mène à END).

Décisions en vigueur : ADR-0017 (outillage d'agent, `hosts: [claude-code]`), ADR-0020 (une dépendance nouvelle demande l'accord d'une personne), ADR-0007 (90 % de couverture sur `generator`), ADR-0004 à 0006 du dépôt (banques, revue, thèmes).

## Goals / Non-Goals

**Goals:**
- Des skills qui passent `skills-ref validate`, vérifié par le pipeline.
- Plus de code improvisé pour C5 et pour la grille : des commandes testées.

**Non-Goals:**
- Déclarer d'autres agents (choix du mainteneur : quand un contributeur en utilisera un).
- Rendre les skills utilisables hors de ce dépôt.
- Recopier les guides dans les skills.

## Decisions

**1. `allowed-tools` au format de la spécification, règles plus larges.** `Read Glob Grep Edit(banks/**) Bash(uv:*) Bash(gh:*) Bash(git:*)` et, pour les thèmes, `Edit(themes/**)`. *Pourquoi* : une liste séparée par des espaces ne peut pas porter `Bash(uv run --locked generator/familyfraud.py:*)` ; des préfixes d'outil restent lisibles par tous les agents qui lisent le champ. *Coût* : les permissions sont plus larges qu'avant ; Claude Code demande toujours l'accord pour ce qui n'est pas listé, et les refus de `.claude/settings.json` (dont `gh pr review`) l'emportent.

**2. `compatibility` dit le dépôt et les prérequis.** Exemple : « Dans le dépôt family-fraud seulement (renvoie à banks/GUIDE.md et au générateur) ; demande uv et gh ; l'essai en jeu demande la ROM et l'émulateur ares. »

**3. `skills-ref` en dépendance de développement, lancé par un test.** Ajouté au groupe `dev` de `pyproject.toml` (verrouillé par `uv.lock`) après l'accord ADR-0020 ; un test pytest lance `skills-ref validate` sur chaque dossier de skill suivi par git (`git ls-files .claude/skills`). *Écarté* : un test maison des règles (choix du mainteneur : l'outil de référence suit la spécification).

**4. `familyfraud.py similar MOT…`.** Lit `themes/original/questions.json`, retire des mots vides anglais (NAME, SOMETHING, A, THE, YOU…), compte les questions qui partagent au moins deux mots donnés, et le maximum partagé. Il ne lit ni n'écrit rien d'autre et n'affiche jamais le texte du jeu. La traduction des mots français en anglais reste au jugement de l'agent, qui la donne en arguments. *Pourquoi* : c'est exactement ce que l'agent a refait trois fois ; le texte du jeu reste sur la machine.

**5. `ffstate.py keys TEXTE [MANETTE]`.** La grille fait trois rangées (`A`–`M`, `N`–`Z`, `0`–`9 _ END`), parcourue sans passer par les bords (pas d'enroulement) ; une touche par ligne, puis Start. Touches : manette 1 `i k j l z Return`, manette 2 `h n b c s space`, comme dans la skill. *Pourquoi dans `ffstate.py`* : c'est l'outil d'essai en jeu, déjà couvert.

## Risks / Trade-offs

- [`skills-ref` change ses règles] → version verrouillée par `uv.lock` ; mise à jour par Dependabot, relue comme une autre.
- [`allowed-tools` plus large] → le champ est une commodité, pas une barrière : les refus de `.claude/settings.json` restent la barrière.
- [`similar` rate une reprise traduite librement] → c'est une aide au jugement de C5, pas une preuve ; la relecture garde le dernier mot.

## Migration Plan

Une seule pull request : commandes et tests, frontmatter des skills, dépendance après accord, test de validation, documentation.

## Open Questions

- Aucune.
