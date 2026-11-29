# family-colours Specification

## Purpose
Donner à chaque famille, en jeu, des couleurs tirées de son nom (peau, cheveux, vestes), reproductibles d'une partie à l'autre et calculables par le générateur sans la ROM.

## Requirements

### Requirement: Réglage qui active les couleurs par nom
Un thème SHALL pouvoir écrire `"settings": {"family_colours": "name"}`. Sans ce réglage, la ROM fabriquée SHALL être identique à ce qu'elle est aujourd'hui.

#### Scenario: Réglage absent
- **WHEN** un thème ne règle pas `family_colours`
- **THEN** la ROM fabriquée ne contient ni le programme ajouté ni l'appel détourné

#### Scenario: Valeur inconnue refusée
- **WHEN** un thème écrit `"family_colours": "random"`
- **THEN** `check` le refuse et cite les valeurs admises

### Requirement: Même nom, mêmes couleurs
Les couleurs d'une famille SHALL dépendre seulement des lettres de son nom : deux parties où l'on tape le même nom SHALL montrer la même allure, et deux noms différents SHALL donner en général des allures différentes.

#### Scenario: Nom retapé
- **WHEN** un joueur tape « DUPONT » dans deux parties
- **THEN** sa famille a les mêmes couleurs dans les deux

#### Scenario: Famille de l'ordinateur
- **WHEN** la famille de l'ordinateur s'appelle « ROMEO »
- **THEN** ses couleurs sont celles que donne le nom « ROMEO »

### Requirement: Tirage libre
Les couleurs tirées SHALL pouvoir prendre n'importe quelle valeur de la console, y compris des teintes non réalistes pour la peau et les cheveux. Les dégradés d'une même partie du corps (lumière et ombres de la peau, par exemple) SHALL rester ordonnés du plus clair au plus sombre, pour que les visages restent lisibles.

#### Scenario: Peau lisible
- **WHEN** un nom donne une peau verte
- **THEN** les cases de la peau vont du vert le plus clair au plus sombre, dans l'ordre des cases d'origine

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

### Requirement: Calcul reproductible hors du jeu
Le générateur SHALL calculer, pour un nom donné, exactement les couleurs que le jeu écrira, pour que les tests le vérifient sans la ROM et qu'un auteur puisse voir l'allure d'un nom avant de jouer.

#### Scenario: Calcul et jeu d'accord
- **WHEN** le générateur calcule les couleurs de « QXZJ » et que l'on joue une partie avec ce nom
- **THEN** les couleurs écrites dans la copie en mémoire vive sont celles calculées

### Requirement: Refus d'un jeu inattendu
Le générateur SHALL vérifier, avant de poser le programme, que les octets qu'il détourne et la place qu'il occupe sont ceux attendus, et s'arrêter sinon.

#### Scenario: ROM différente
- **WHEN** l'appel à détourner n'est pas à l'adresse attendue
- **THEN** `build` s'arrête avec un message qui nomme l'adresse
