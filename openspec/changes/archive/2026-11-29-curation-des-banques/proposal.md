Issue served: constructions-incongrues/family-fraud#57

## Why

L'édition Family Fraud n'a que 5 questions principales et 4 de Fast Money pour 2 048 emplacements : en jeu, les mêmes reviennent sans cesse. Le goulet n'est pas l'outil, c'est le volume de questions jouables, et la relecture de celles que d'autres proposent demande un jugement que `check` n'a pas : `check` vérifie les règles mécaniques (caractères, capitales, six réponses au Fast Money), pas qu'une question marche en jeu.

Les parties jouées le 2026-11-29 ont donné des critères concrets : sur la grille de lettres, taper prend environ une seconde par lettre et le compteur donne 45 secondes ; une réponse longue (« SCRUB FLOORS », « WATCH TV ») fait perdre ; un début de mot (« FORT » pour « FORTUNE TELLER ») n'est pas accepté.

## What Changes

- **Un guide de curation** `banks/GUIDE.md`, lisible sans Claude Code : ce qui fait une question jouable, chaque critère numéroté pour être cité. Il renvoie à `check` pour les règles mécaniques au lieu de les répéter.
- **Une skill Claude Code de curation**, en trois gestes, qui s'appuie sur le guide et sur `check` :
  - **écrire** : l'agent propose des questions, leurs réponses candidates et leurs variantes, en tableau dans la conversation ; la personne donne les points ; la skill écrit la banque et lance `check` ;
  - **relire** : la skill juge une banque sur les critères du guide (jouabilité seulement, pas le ton : chaque banque a le sien), et la compare au jeu d'origine quand `themes/original/` est présent sur la machine ;
  - **accueillir** : relire une pull request de banque par son numéro ; la session du mainteneur publie sur la pull request des demandes de changement qui citent chacune un critère écrit, et le ruleset de `main` empêche la fusion tant qu'elles ne sont pas résolues. Les doublons de sens avec d'autres banques sont signalés sans bloquer.
- **Banques communes** : n'importe quelle banque se modifie par pull request ; `authors` liste toutes les personnes qui y ont écrit, y compris l'agent quand il a rédigé des questions ; `source` continue de dire d'où viennent les points.
- **Licence des banques** : les banques passent sous **CC BY-SA 4.0**, distincte du code (MIT), avec `banks/LICENSE` ; proposer une banque, c'est accepter cette licence.

## Capabilities

### New Capabilities
- `bank-curation` : guide de curation, skill (écrire, relire, accueillir), revue bloquante des banques proposées, licence des banques.

### Modified Capabilities
<!-- Aucune : le format d'une banque et les règles de check (spec question-banks) ne changent pas. -->

## Impact

- Nouveaux fichiers : `banks/GUIDE.md`, `banks/LICENSE`, la skill (son emplacement est une décision du design, cadrée par ADR-0017).
- `.claude/settings.json` : la règle qui interdit `gh pr review` à l'agent est à resserrer pour qu'il puisse demander des changements sans jamais approuver (ADR-0022).
- Ruleset de `main` : ajout de la règle « résoudre les conversations avant fusion ».
- README (section des banques), arc42 (sections 5, 8, 11), deux décisions nouvelles (licence des banques, revue bloquante par l'agent).
- Aucun changement du générateur ni du format des banques ; `banks/fr/family-fraud.json` change de licence (un seul auteur, qui en décide).
