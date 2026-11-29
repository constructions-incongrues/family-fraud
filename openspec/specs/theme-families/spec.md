# theme-families Specification

## Purpose
Laisser un thème remplacer une à quatre familles du jeu par ses propres gens, à partir d'un portrait par personne, sur tous les écrans où une famille apparaît : saisie du nom, plateau, écrans de score et face-à-face.

## Requirements

### Requirement: Un thème décrit ses familles par des portraits
Un thème SHALL pouvoir écrire `"families": [[...], ...]`, une liste de 1 à 4 familles, chaque famille étant une liste d'exactement cinq noms de fichiers d'image placés à côté de `theme.json`, un par personne, dans l'ordre où les personnes se tiennent dans le line-up, de gauche à droite. `check` SHALL refuser toute autre forme et nommer la famille et la position en faute.

#### Scenario: Famille complète acceptée
- **WHEN** un thème écrit une famille de cinq portraits qui existent
- **THEN** `check` accepte le thème

#### Scenario: Famille incomplète refusée
- **WHEN** un thème écrit une famille de quatre portraits
- **THEN** `check` le refuse et dit qu'une famille compte cinq portraits

#### Scenario: Trop de familles refusées
- **WHEN** un thème écrit cinq familles
- **THEN** `check` le refuse et dit que le jeu en tient quatre

#### Scenario: Portrait introuvable
- **WHEN** un portrait nommé n'existe pas
- **THEN** `check` le refuse en nommant le fichier

### Requirement: Familles et candidats ne se mélangent pas
Un thème SHALL pouvoir donner `contestants` ou `families`, pas les deux. `check` SHALL refuser un thème qui donne les deux.

#### Scenario: Les deux clés
- **WHEN** un thème écrit `contestants` et `families`
- **THEN** `check` le refuse et explique que `families` dessine déjà les candidats

#### Scenario: Thème existant inchangé
- **WHEN** un thème n'écrit que `contestants`
- **THEN** la ROM fabriquée est la même qu'avant ce changement

### Requirement: Chaque famille fournie remplace une famille du jeu
La n-ième famille du thème SHALL remplacer la n-ième famille que Select propose sur l'écran de saisie du nom, en partant de celle affichée d'abord. Les familles que le thème ne fournit pas SHALL rester celles du jeu d'origine, à l'identique.

#### Scenario: Une seule famille
- **WHEN** un thème fournit une famille et qu'un joueur arrive sur la saisie du nom
- **THEN** la famille du thème est affichée d'abord, et Select fait défiler ensuite les trois familles d'origine restantes

#### Scenario: Quatre familles
- **WHEN** un thème fournit quatre familles
- **THEN** Select ne propose que les familles du thème

### Requirement: Mêmes personnes sur tous les écrans
Les personnes d'une famille du thème SHALL apparaître, tirées de leur portrait, partout où le jeu d'origine montre cette famille : dans le line-up de l'écran de saisie du nom, du plateau et des écrans de score, et comme candidats dans la fenêtre du face-à-face. Une personne SHALL être la même sur tous ces écrans : son portrait de face dans le line-up, le même portrait comme candidat de profil.

#### Scenario: Line-up du plateau
- **WHEN** la famille du joueur est une famille du thème et que le plateau s'affiche
- **THEN** les cinq personnes du line-up sont celles de ses portraits, dans l'ordre donné

#### Scenario: Candidat du face-à-face
- **WHEN** un membre de cette famille vient au face-à-face
- **THEN** la fenêtre de la question montre son portrait, pas un personnage d'origine

### Requirement: Poses figées
Dans cette version, une personne d'une famille du thème SHALL garder la même image dans toutes les poses du jeu : buste immobile dans le line-up, y compris quand le jeu fait applaudir la famille gagnante sur l'écran de score, et même image au face-à-face, buzzer compris. Rien d'autre à l'écran ne SHALL être cassé par ces poses figées : ni morceaux d'images d'origine, ni tuiles parasites.

#### Scenario: Famille gagnante
- **WHEN** une famille du thème gagne une manche et que son écran de score s'affiche
- **THEN** ses cinq personnes restent immobiles, sans débris des mains d'origine

### Requirement: Couleurs propres à chaque famille du thème
Les personnes d'une famille du thème SHALL être dessinées avec des couleurs tirées de leurs portraits, et ces couleurs SHALL rester justes quand deux familles du thème sont à l'écran ensemble au face-à-face, quelles que soient les deux familles choisies.

#### Scenario: Deux familles du thème face à face
- **WHEN** les deux familles en jeu sont des familles du thème
- **THEN** chaque candidat a les couleurs de son portrait

### Requirement: Derrière le pupitre
Dans le line-up, une personne d'une famille du thème SHALL se tenir derrière le pupitre : rien de son portrait ne SHALL être dessiné par-dessus, sur l'écran des noms, le plateau et les écrans de score. Le face-à-face SHALL garder le portrait entier.

#### Scenario: Personne haute du line-up
- **WHEN** une personne occupe une place de quatre rangées de sprites dans le line-up
- **THEN** seules les trois rangées au-dessus du pupitre sont dessinées, et la quatrième n'apparaît pas

### Requirement: Place limitée, refus clair
Le générateur SHALL réduire les portraits à la taille et au nombre de couleurs que le jeu permet, puis recompresser chaque bloc dans sa place d'origine. Quand un bloc ne tient pas, `build` SHALL s'arrêter avec un message qui nomme la famille et le portrait qui coûte le plus de place, et dit de lui donner des couleurs plus franches et sans trame, sans écrire de ROM.

#### Scenario: Portraits trop détaillés
- **WHEN** les portraits d'une famille ne tiennent pas dans la place de son line-up
- **THEN** `build` s'arrête, nomme la famille et son portrait le plus lourd, et n'écrit aucun fichier
