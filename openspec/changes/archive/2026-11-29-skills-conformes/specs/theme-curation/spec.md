## ADDED Requirements

### Requirement: Touches pour taper sur la grille
`ffstate.py keys TEXTE [MANETTE]` SHALL écrire la suite de touches d'ares qui tape `TEXTE` sur la grille de lettres du jeu (lettres, chiffres, espace), en partant de la case A, pour la manette 1 (par défaut) ou 2, une touche par ligne, et finir par la touche Start de cette manette. Elle SHALL refuser un caractère que la grille n'a pas. L'essai en jeu de la skill `theme-curation` SHALL taper les réponses avec cette suite.

#### Scenario: Mot tapé par la manette 2
- **WHEN** on lance `keys BAG 2`
- **THEN** la sortie est `c`, `s`, `b`, `s`, puis six fois `c`, puis `s` et `space`

#### Scenario: Caractère absent
- **WHEN** on lance `keys L'ANANAS`
- **THEN** la commande refuse l'apostrophe et le dit
