Issue served: constructions-incongrues/family-fraud#65

## Why

Un thème peut aujourd'hui dessiner les candidats du face-à-face (`contestants`), mais nulle part ailleurs. Sur l'écran de saisie du nom, sur le plateau et sur les écrans de score, le jeu montre toujours les quatre familles américaines de 1993. Un thème de soirée comme Breizh présente donc une bigoudène pendant la question, puis cinq inconnus sur le plateau. Ce que veulent les auteurs de thème, c'est l'identité : voir leurs gens, les mêmes, sur tous les écrans où une famille apparaît.

Le relevé du 2026-11-29 (sauvegardes de `rom/states/`, puis une partie jouée dans ares sur le jeu d'origine) a délimité le besoin :

- les familles apparaissent sous deux formes : un line-up de cinq personnes de face (saisie du nom, plateau, écran de score) et deux candidats de profil dans la fenêtre du face-à-face ;
- les candidats du face-à-face sont des membres des familles en jeu, et ils changent d'une question à l'autre ;
- le joueur choisit sa famille parmi quatre avec Select ;
- une seule animation porte une information : sur l'écran de score, la famille qui gagne la manche ou la banque bullseye applaudit en boucle.

## What Changes

- Nouvelle clé de thème `families` : 1 à 4 familles, chacune décrite par cinq portraits (un fichier par personne). Chaque famille fournie remplace une des quatre familles du jeu, dans l'ordre où Select les propose ; les familles non fournies restent celles d'origine.
- Chaque portrait sert à tous les écrans où la personne apparaît : de face dans le line-up, de profil comme candidat du face-à-face. L'auteur fournit une image par personne ; le générateur en tire toutes les vues.
- Première mise : les poses animées des familles remplacées sont figées. Les applaudissements de l'écran de score montrent la famille immobile. C'est une limite connue, à lever dans une mise suivante.
- `family_colours` ne recolore plus une famille fournie par le thème ; il continue de recolorer les familles d'origine.
- `contestants` reste tel quel pour les thèmes qui l'utilisent. Un thème ne peut pas donner à la fois `contestants` et `families` : `check` le refuse. Les thèmes `fraud` et `breizh` ne changent pas.
- `check` vérifie la forme de `families` (1 à 4 familles, cinq portraits chacune, fichiers présents). `build` s'arrête avec un message clair quand des portraits ne tiennent pas dans la place du jeu.
- `preview` montre chaque famille du thème telle que le jeu la dessinera.

## Capabilities

### New Capabilities
- `theme-families` : familles dessinées par le thème, de leurs portraits jusqu'à chaque écran où elles apparaissent ; ordre de remplacement, contrôles et limites (poses figées, place).

### Modified Capabilities
- `family-colours` : l'exigence « Ce qui change » exclut désormais les familles fournies par le thème.
- `theme-preview` : l'aperçu montre aussi les familles du thème.

## Impact

- `generator/familyfraud.py` :
  - modèle `Theme` : clé `families`, refus de `contestants` avec `families` ;
  - écriture des line-ups (blocs `lineup_1` à `lineup_4`) et des personnes des cinq blocs de scène ;
  - `family_colour_code` : sauter une famille remplacée ;
  - `preview`.
- ROM fabriquée : les quatre blocs de line-up et les cinq blocs de scène, recompressés dans leur place d'origine ; des rangées de couleurs des sprites.
- `theme.schema.json` régénéré ; `README.md` et `themes/GUIDE.md` décrivent la clé.
- Tests : modèle, découpe des portraits, refus quand la place manque, octets du code de couleurs. L'effet à l'écran se vérifie en jouant.
- Rien ne change pour un thème sans `families`, et `selftest` reste identique.
