## ADDED Requirements

### Requirement: Comparaison au jeu d'origine par une commande
`familyfraud.py similar MOT [MOT…]` SHALL lire `themes/original/questions.json` et dire combien de questions du jeu d'origine partagent au moins deux des mots donnés (en majuscules, mots vides anglais ignorés), et le plus grand nombre de mots partagés, sans jamais afficher le texte d'une question du jeu. Sans ce fichier, la commande SHALL le dire et s'arrêter. La relecture d'une banque (critère C5) SHALL passer par cette commande, avec les mots anglais qui traduisent chaque question.

#### Scenario: Reprise probable
- **WHEN** on lance `similar DRINK HOT` et que le jeu d'origine a une question qui contient ces deux mots
- **THEN** la commande répond « 1 question(s) share 2+ of these words » sans citer la question

#### Scenario: Jeu absent
- **WHEN** `themes/original/questions.json` n'existe pas
- **THEN** la commande dit d'extraire le jeu d'abord et s'arrête
