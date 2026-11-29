## 1. Guide et licence

- [x] 1.1 Écrire `banks/GUIDE.md` : critères C1 à C6 numérotés (design, décision 2), chacun avec un exemple bon et un mauvais ; renvoi à `check` et au README pour les règles mécaniques ; ce que veut dire « banques communes » ; la licence
- [x] 1.2 Ajouter `banks/LICENSE` avec le texte de la CC BY-SA 4.0
- [x] 1.3 README, section des banques : licence des banques, lien vers le guide, comment demander une relecture
- [x] 1.4 Passer ADR-0004 et ADR-0005 de `proposed` à `accepted`

## 2. Skill de curation

- [x] 2.1 Écrire `.claude/skills/bank-curation/SKILL.md` : description qui déclenche sur l'écriture, la relecture ou l'accueil d'une banque ; `allowed-tools` limité à la lecture, à l'écriture sous `banks/`, à `uv run --locked generator/familyfraud.py check`, à `gh pr view`, `gh pr diff`, `gh pr comment` et `gh api repos/*/pulls/*/comments`
- [x] 2.2 Geste « écrire » : lot de questions en tableau sans points ; n'écrire que les questions qui ont reçu leurs points ; ajouter « Claude » à `authors` ; lancer `check`
- [x] 2.3 Geste « relire » : `check` d'abord, puis C1 à C6 du guide, une correction proposée par défaut ; comparaison avec `themes/original/questions.json` quand il existe, sans jamais en citer le contenu
- [x] 2.4 Geste « accueillir » : lire le diff des banques d'une pull request ; un commentaire de ligne par défaut bloquant, qui cite son critère ; un commentaire général pour les conseils ; jamais d'approbation
- [x] 2.5 Vérifier que `.claude/settings.json` refuse toujours `gh pr review` et que la skill n'en a pas besoin

## 3. Revue bloquante

- [ ] 3.1 Ajouter `required_review_thread_resolution: true` à la règle `pull_request` du ruleset de `main` (identifiant 28300155), après accord du mainteneur
- [ ] 3.2 Essai : une pull request de banque avec une question de quiz et une réponse de 14 lettres ; vérifier les deux commentaires de ligne, la fusion bloquée, puis débloquée une fois les fils résolus

## 4. Essai d'écriture

- [ ] 4.1 Écrire 30 questions pour `banks/fr/family-fraud.json` avec la skill ; noter combien l'auteur en garde et quels critères ont posé problème ; ajuster les seuils de C2 et C4 dans le guide si besoin

## 5. Documentation

- [x] 5.1 arc42 : briques (section 5, la skill et le guide), concepts (section 8, la curation et la licence des banques), risques (section 11, la revue qui dépend d'une session)
- [x] 5.2 `npx ontrack check` sans échec ; spécifications valides
