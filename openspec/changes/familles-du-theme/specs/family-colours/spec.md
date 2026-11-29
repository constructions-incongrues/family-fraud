## MODIFIED Requirements

### Requirement: Ce qui change
SHALL changer : la peau, les cheveux et les vestes des familles (rangée 0 des sprites, et rangée 4 pour la famille 2 d'une partie à deux familles quand le thème ne dessine pas ses candidats, où le dessin du jeu donne la même couleur aux cheveux et aux vestes), sans changer la couleur d'aucun autre élément de l'écran. Contre l'ordinateur, au face-à-face, les deux candidats partagent la rangée 0 et portent les couleurs de la dernière famille qui a eu la main ; à deux joueurs, chaque famille a ses couleurs. Une famille dessinée par le thème (clé `families`) SHALL garder les couleurs de ses portraits : le réglage ne la recolore sur aucun écran, et il continue de recolorer les familles d'origine du même thème.

#### Scenario: Le reste de l'écran intact
- **WHEN** une famille est recolorée d'après son nom
- **THEN** l'animateur, le tableau des réponses et les candidats dessinés par le thème gardent leurs couleurs

#### Scenario: Famille du thème non recolorée
- **WHEN** un thème règle `family_colours` et fournit une famille, et qu'un joueur choisit cette famille
- **THEN** ses personnes gardent les couleurs de leurs portraits sur la saisie du nom, le plateau, l'écran de score et au face-à-face

#### Scenario: Famille d'origine du même thème
- **WHEN** ce thème ne fournit qu'une famille et qu'un joueur choisit une famille d'origine
- **THEN** cette famille est recolorée d'après son nom, comme avant
