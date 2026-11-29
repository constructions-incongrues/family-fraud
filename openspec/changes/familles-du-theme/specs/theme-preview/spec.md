## MODIFIED Requirements

### Requirement: Aperçu sans la ROM
`familyfraud.py preview THEME_DIR OUT_DIR` SHALL écrire dans `OUT_DIR` des images PNG qui montrent ce que le jeu fera des images du thème, sans la ROM : chaque image de `contestants` réduite à 32×64 en 15 couleurs, chaque famille de `families` telle que le jeu la dessinera (son line-up, chaque personne coupée à la hauteur de la personne d'origine, et ses cinq candidats du face-à-face, à la taille et dans les couleurs du jeu), le `logo` réduit à 119×66 avec ses deux encres, l'enseigne (`sign`) réduite à 32×8 avec son ombre. Ces images SHALL être calculées par les fonctions mêmes que `build` utilise, agrandies sans lissage pour être lisibles.

#### Scenario: Candidat réduit comme en jeu
- **WHEN** un thème nomme `family-left.png` dans `contestants` et qu'on lance `preview` sans ROM
- **THEN** `OUT_DIR` contient l'image réduite à 32×64 en 15 couleurs au plus, identique pixel à pixel à ce que `build` écrirait

#### Scenario: Famille du thème
- **WHEN** un thème fournit deux familles dans `families` et qu'on lance `preview` sans ROM
- **THEN** `OUT_DIR` contient, pour chaque famille, son line-up et ses cinq candidats, identiques pixel à pixel à ce que `build` écrirait

#### Scenario: Logo en grille de caractères
- **WHEN** le logo du thème est un fichier `.txt` de caractères
- **THEN** l'aperçu le dessine avec les deux encres du jeu

#### Scenario: Rien à montrer
- **WHEN** un thème ne nomme aucune image
- **THEN** `preview` le dit et n'écrit rien
