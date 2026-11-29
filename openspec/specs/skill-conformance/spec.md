# skill-conformance Specification

## Purpose
Garder les skills du dépôt conformes à la spécification Agent Skills, vérifiées par le validateur de référence, avec leurs critères dans les guides et leur code dans le générateur.

## Requirements

### Requirement: Skills conformes à la spécification Agent Skills
Chaque skill suivie par git dans `.claude/skills/` SHALL respecter la spécification Agent Skills : `name` égal au nom de son dossier, en minuscules, chiffres et tirets ; `description` d'au plus 1 024 caractères ; `allowed-tools`, s'il est présent, en liste YAML de règles exactes, une par élément, qui nomment chacune la commande ou le dossier dont la skill a besoin et rien de plus (moindre privilège) ; un champ `compatibility` qui dit que la skill vit dans ce dépôt et ce qu'elle demande (outils, ROM, émulateur).

#### Scenario: Skill conforme
- **WHEN** on lance `agentskills validate .claude/skills/bank-curation` (paquet `skills-ref`)
- **THEN** la validation passe

#### Scenario: Prérequis dits
- **WHEN** on lit le frontmatter de `theme-curation`
- **THEN** `compatibility` nomme ce dépôt, `uv`, `gh`, et la ROM et ares pour l'essai en jeu

### Requirement: Validation dans les tests
Les tests SHALL passer chaque skill suivie par git, au validateur de référence (paquet `skills-ref`), pour que le pipeline refuse une skill non conforme.

#### Scenario: Skill non conforme refusée
- **WHEN** une pull request ajoute une skill dont `name` ne correspond pas à son dossier
- **THEN** le contrôle `test` échoue et nomme la skill

### Requirement: Guides hors des skills
Les critères de curation SHALL rester dans `banks/GUIDE.md` et `themes/GUIDE.md`, source unique lisible sans agent ; une skill SHALL y renvoyer par leur chemin depuis la racine du dépôt, sans les recopier.

#### Scenario: Critère changé une seule fois
- **WHEN** un seuil change dans `banks/GUIDE.md`
- **THEN** aucune skill n'a à être modifiée
