Issue served: constructions-incongrues/family-fraud#48

## Why

L'édition Family Fraud doit tenir plusieurs parties, et d'autres personnes doivent pouvoir y apporter des questions, y compris pour des éditions dans d'autres langues. Aujourd'hui, un thème porte une seule liste de questions, écrite dans son `theme.json` ou dans un fichier à côté : on ne peut ni partager des questions entre thèmes, ni proposer des questions sans toucher à un thème, ni dire d'où viennent leurs points.

Deux essais en jeu, le 2026-11-29, fixent aussi des règles que le format actuel ne protège pas : une réponse qui contient une minuscule devient introuvable au clavier, et les variantes séparées par « / » sont la manière d'accepter plusieurs saisies.

## What Changes

- **Banques de questions** : un fichier `banks/<langue>/<nom>.json` par banque, avec sa langue, son titre, ses auteurs, la source de ses points (sondage ou inventés), et deux listes, `main` et `fast_money`.
- **Choix des banques par le thème** : `theme.json` nomme les banques à injecter. Le générateur fusionne leurs questions dans l'ordre donné, retire les doublons et coupe à 1 536 questions principales et 512 de Fast Money.
- **Langue du thème** : `theme.json` déclare sa langue (`fr` ou `en`). Le français garde la table de dix capitales accentuées ; l'anglais n'en utilise pas. Une banque d'une autre langue que celle du thème est refusée.
- **Vérification sans la ROM** : `check` valide aussi une banque, et le pipeline valide toutes les banques du dépôt à chaque pull request.
- **Règles de contenu des banques**, tirées des essais en jeu : pas d'option `keep_case` (les réponses sont écrites en capitales) ; au moins 6 réponses par question de Fast Money ; caractères que le jeu sait afficher.
- Le format actuel (`questions` en ligne ou dans un fichier) reste accepté, avec `keep_case`, pour qu'un thème extrait du jeu d'origine se refabrique à l'identique.

## Capabilities

### New Capabilities
- `question-banks` : format d'une banque de questions, sa validation sans la ROM, et la manière dont un thème choisit et fusionne des banques.
- `theme-language` : langue déclarée par un thème, table d'accents qui en découle, et refus d'une banque d'une autre langue.

### Modified Capabilities
<!-- Aucune spec n'existe encore dans openspec/specs/. -->

## Impact

- `generator/familyfraud.py` : modèle du thème (`Theme`, nouveaux modèles `Bank` et `QuestionsFromBanks`), `read_theme` (chargement et validation des banques), `build` (fusion), commande `check` (banque seule), `question_text` (table d'accents selon la langue).
- `theme.schema.json` : régénéré ; un schéma de banque, `bank.schema.json`, s'y ajoute.
- `themes/fraud/` : ses questions migrent dans `banks/fr/`, et son `theme.json` choisit ces banques.
- `tests/` : tests du format de banque, de la fusion, de la langue ; un test valide chaque banque du dépôt.
- README : comment écrire une banque et la proposer par pull request.
- Aucune dépendance nouvelle. Le jeu d'origine n'entre jamais dans une banque.
