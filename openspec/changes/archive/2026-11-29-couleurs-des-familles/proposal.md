Issue served: constructions-incongrues/family-fraud#50

## Why

Dans une partie, les familles ont toujours la même allure : le nom que les joueurs tapent pour leur famille ne change rien à l'écran. Faire dépendre les couleurs de ce nom donne à chaque famille une tête à elle, retrouvée chaque fois qu'on retape le même nom, et c'est un plaisir de soirée que le jeu d'origine n'offre pas. L'investigation du 2026-11-29 (ticket #50) a montré que le jeu rend cela simple : il garde ses couleurs dans une copie en mémoire vive qu'il renvoie à la console à chaque image, et il garde les noms des familles en clair.

## What Changes

- Un nouveau réglage de thème, `"settings": {"family_colours": "name"}`, désactivé par défaut : le jeu fabriqué recolore alors chaque famille d'après son nom.
- Un petit programme ajouté au jeu, dans la place libre de la ROM, appelé à chaque image : il lit le nom de la famille affichée, en tire une graine, et écrit des couleurs dans la copie en mémoire vive.
- Peau et cheveux (rangée 0 des sprites, les têtes) dans une première étape ; vêtements (rangées du décor) dans une seconde, une fois leurs rangées identifiées.
- Tirage libre : toute teinte est possible, y compris non réaliste ; le même nom donne toujours les mêmes couleurs.
- Le générateur sait calculer les mêmes couleurs que le jeu, pour les tester sans la ROM et pour montrer l'allure d'un nom avant de jouer.

## Capabilities

### New Capabilities
- `family-colours` : couleurs des familles tirées de leur nom en cours de partie, réglage qui l'active, calcul reproductible des couleurs.

### Modified Capabilities
<!-- Aucune spec n'existe encore dans openspec/specs/. -->

## Impact

- `generator/familyfraud.py` : réglage dans `Settings`, calcul des couleurs à partir d'un nom, assemblage du programme ajouté au jeu, accroche dans le code de fin d'image.
- ROM fabriquée : quelques centaines d'octets dans la place libre de la banque 1 (`0xEE00`, 4,5 Ko libres, déjà utilisée par le réglage des options) et un appel détourné.
- Tests : calcul des couleurs, octets du programme, refus d'une ROM inattendue ; l'effet à l'écran se vérifie en jouant.
- Rien ne change pour un thème qui n'active pas le réglage, et `selftest` reste identique.
