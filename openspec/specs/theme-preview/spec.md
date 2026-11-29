# theme-preview Specification

## Purpose
Montrer, sans fabriquer ni jouer, ce que le jeu fera des images d'un thème, avec les fonctions mêmes de la fabrication ; plus riche quand la ROM est là, sans jamais publier ce qui vient du jeu.

## Requirements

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

### Requirement: Aperçu plus riche avec la ROM
Quand la ROM est donnée (`preview THEME_DIR OUT_DIR ROM`), l'aperçu SHALL ajouter les décors remplacés tels que `build` les redessine, les planches de tuiles du thème et l'allure de la première famille dans les couleurs tirées de son nom quand le thème règle `family_colours`. Il SHALL n'écrire aucune image tirée du jeu d'origine ailleurs que dans `OUT_DIR`, et `OUT_DIR` SHALL être hors du dépôt ou ignoré par git.

#### Scenario: Décor avec la ROM
- **WHEN** le thème remplace le décor `studio` et qu'on lance `preview` avec la ROM
- **THEN** `OUT_DIR` contient le décor tel que le jeu l'affichera

#### Scenario: Dossier de sortie dans le dépôt
- **WHEN** `OUT_DIR` est un dossier suivi par git
- **THEN** `preview` refuse d'y écrire des images tirées de la ROM et le dit
