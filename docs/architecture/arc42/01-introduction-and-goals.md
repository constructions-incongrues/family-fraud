# 1. Introduction et objectifs

Family Fraud transforme une copie du jeu Super Nintendo *Family Feud* (1993, version USA) en une version personnalisée, à partir d'un dossier de fichiers ordinaires : le thème. Il sait aussi faire le chemin inverse, du jeu vers un thème modifiable.

## Ce que l'outil doit faire

- Remplacer les questions et leurs réponses (manches principales et Fast Money), les textes d'interface, les noms des familles.
- Remplacer les images (logo, décors, planches de motifs, candidats, animateur), les couleurs, la musique et les sons des instruments.
- Régler la durée de réponse et la position de départ des options.
- Extraire tout cela d'une ROM d'origine en JSON, PNG, MIDI et WAV.
- Vérifier qu'un aller-retour extraction puis fabrication rend le même contenu.

## Objectifs de qualité

| Priorité | Qualité | Ce que cela veut dire ici |
|---|---|---|
| 1 | Exactitude | Une ROM fabriquée démarre et se joue ; ce qu'un thème ne touche pas reste identique au jeu d'origine. |
| 2 | Simplicité d'usage | Un thème est un dossier de fichiers que l'on ouvre avec des outils courants ; une erreur dit quel fichier et quelle clé. |
| 3 | Légalité | Le dépôt ne contient ni ne produit de quoi distribuer le jeu : chacun apporte sa propre copie. |

## Parties prenantes

| Qui | Attente |
|---|---|
| Le mainteneur (Constructions Incongrues) | Faire l'édition Family Fraud, et un outil assez fiable pour être confié. |
| Un bidouilleur rétro du cercle | Fabriquer son propre thème sans apprendre le romhacking. |
