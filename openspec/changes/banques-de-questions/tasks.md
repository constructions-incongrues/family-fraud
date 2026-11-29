## 1. Modèle d'une banque

- [ ] 1.1 Écrire les tests d'abord (`tests/test_banks.py`) : banque complète acceptée, clé inconnue et `keep_case` refusés, banque sans liste refusée, Fast Money à 5 réponses refusé, `Ñ` refusé en `fr`, accent refusé en `en`
- [ ] 1.2 Ajouter `BankQuestion` (sans `keep_case`) et `Bank` dans `generator/familyfraud.py`, à côté de `Theme`
- [ ] 1.3 Valider les caractères selon la langue (alphabet de `ffcodec.ENTRY`, plus les capitales accentuées en `fr`) et le minimum de 6 réponses en `fast_money`

## 2. Langue du thème

- [ ] 2.1 Tests : thème sans langue traité en `fr` ; `de` refusé ; thème `en` qui laisse la police d'origine intacte ; banque `en` refusée par un thème `fr`
- [ ] 2.2 Ajouter `language` à `Theme` (`fr` par défaut) ; passer la langue à `question_text` ; en `en`, ne pas appeler `patch_accent_glyphs`

## 3. Choix et fusion des banques

- [ ] 3.1 Tests : deux banques fusionnées dans l'ordre, doublon retiré à sa première place, coupe à 1 536 et 512, pas de Fast Money → série principale reprise, banque introuvable nommée
- [ ] 3.2 Accepter `"questions": {"banks": [...]}` dans `Theme` ; résoudre chaque chemin depuis le dossier du thème, puis depuis la racine du dépôt
- [ ] 3.3 Dans `read_theme`, charger et valider chaque banque, vérifier sa langue, fusionner, et remplacer `banks` par `main` et `fast_money`
- [ ] 3.4 Faire dire à `build` combien de questions viennent de chaque banque et combien de doublons ont été retirés

## 4. Vérification sans la ROM

- [ ] 4.1 `check` : un fichier `.json` est validé comme une banque, un dossier comme un thème
- [ ] 4.2 Test qui valide chaque fichier de `banks/**/*.json` (il tourne dans le job `test` existant)
- [ ] 4.3 `schema bank` écrit `bank.schema.json` ; test qui refuse qu'il diverge du modèle ; régénérer `theme.schema.json`

## 5. Migration de l'édition Family Fraud

- [ ] 5.1 Créer `banks/fr/family-fraud.json` (`source: inventé`) avec les 4 questions principales et les 5 de Fast Money, en capitales, avec `$schema` vers `bank.schema.json`
- [ ] 5.2 Compléter chaque question de Fast Money jusqu'à 6 réponses au moins (contenu à écrire par l'auteur), ou la déplacer en manche principale
- [ ] 5.3 Faire choisir cette banque par `themes/fraud/theme.json` (`"language": "fr"`, `"questions": {"banks": [...]}`)
- [ ] 5.4 Sur la vraie ROM, en local : fabriquer l'édition, vérifier que ses questions sont celles de la banque, et lancer `selftest` (le format en ligne avec `keep_case` doit toujours refabriquer le jeu d'origine)

## 6. Documentation

- [ ] 6.1 README : écrire une banque, ses règles (capitales, variantes par `/`, 6 réponses au Fast Money, caractères), la vérifier avec `check`, la proposer par pull request
- [ ] 6.2 arc42 : briques (section 5), concept « banques et langue » (section 8), glossaire (section 12)
- [ ] 6.3 Couverture toujours au-dessus de 90 % ; `npx ontrack check` sans échec
