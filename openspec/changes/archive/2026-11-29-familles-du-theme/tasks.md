## 1. Finir le relevé, en jeu (jeu d'origine, sauvegardes dans `rom/states/`)

- [x] 1.1 Prendre une sauvegarde de la saisie du nom pour chacune des quatre familles (Select), et relever quel bloc `lineup_1..4` chacune charge : table « position Select → bloc »
- [x] 1.2 Vérifier l'hypothèse des blocs de scène (bloc n = membre n, personne k = famille k) : jouer plusieurs questions avec deux familles connues et relever, pour chaque face-à-face, le bloc chargé et les poses affichées (`ffstate.py`) ; en tirer la table « famille → personne k »
- [x] 1.3 Relever la composition d'une personne de line-up : tuiles et positions de son buste au repos, tuiles de ses poses de mains, et savoir si les poses viennent d'une table de la ROM ou du code
- [x] 1.4 Relever les rangées et cases de couleurs utilisées par les line-ups et par l'animateur sur ces écrans
- [x] 1.5 Trouver la variable qui désigne la famille affichée (indice Select), sur les sauvegardes de 1.1

  Relevé : `$07A2` ne vaut que pour le curseur de l'écran de saisie. La décision 7 révisée n'a plus besoin de variable, puisque les familles du thème quittent la rangée 0.
- [x] 1.6 Consigner adresses, tables et méthodes dans `docs/architecture/arc42/08-cross-cutting-concepts.md` ; si 1.2 infirme l'hypothèse, reprendre la décision 5 du design avant la suite

## 2. Clé `families` dans le thème

- [x] 2.1 Tests d'abord : 1 à 4 familles de cinq portraits acceptées ; famille de quatre, cinq familles, portrait absent, `contestants` avec `families` refusés, avec des messages qui nomment la famille et la position
- [x] 2.2 Ajouter `families` au modèle `Theme`, les fichiers à la liste des fichiers nommés (vérification d'existence, crédits), le refus croisé avec `contestants`
- [x] 2.3 Régénérer `theme.schema.json` et l'aide de la commande

## 3. Dessin des familles

- [x] 3.1 Tests d'abord, sur une ROM factice comme pour `patch_contestants` : un portrait arrive sur les tuiles de la bonne personne ; toutes ses poses pointent sur ces tuiles ; les tuiles des mains d'origine sont vidées ; un bloc trop chargé est refusé avec le nom de la famille ; sans `families`, la ROM est identique
- [x] 3.2 Écrire la réduction d'un portrait (32×64, 2 × 3 ou 2 × 4 sprites selon la personne) et la quantification commune des cinq personnes d'une famille en 15 couleurs, écrites dans sa rangée
- [x] 3.3 Écrire le remplacement d'une famille dans son bloc `lineup_n` (table de 1.1), recompressé dans sa place
- [x] 3.4 Écrire le remplacement des personnes k des cinq blocs de scène (table de 1.2 : bloc 4 − m pour le membre m), en réutilisant la découpe de `patch_contestants`, calques de la personne éteints ; rangée de la famille (décision 6 : 2, 4, 6, 5 selon la position)
- [x] 3.5 Brancher le tout dans `build`, avec une ligne de compte rendu par famille

## 4. `family_colours` et les familles du thème

- [x] 4.1 Tests d'abord : avec la famille de la position 1, `build` pose le programme sans la rangée 4 ; sinon, programme inchangé
- [x] 4.2 Passer `row4=False` à `patch_family_colours` quand le thème fournit la famille de la position 1 (décision 7)

## 5. Aperçu

- [x] 5.1 Tests d'abord : `preview` sans ROM écrit, pour chaque famille, son line-up et ses cinq candidats, identiques à ce que `build` dessine
- [x] 5.2 Écrire l'aperçu des familles

## 6. Documentation et vérification en jeu

- [x] 6.1 Décrire `families` dans `README.md` et `themes/GUIDE.md` (portraits conseillés : fond uni, cadrage buste, peu de couleurs), dans la langue du dépôt
- [x] 6.2 Thème d'essai hors dépôt avec deux familles ; jouer dans ares : saisie du nom avec Select, plateau, face-à-face avec les deux familles du thème, écran de score gagnant (poses figées, sans débris) ; vérifier que les rangées 2 et 6 ne colorent rien d'autre sur l'écran titre, les options et la fin de partie

  Essai du 2026-11-29 (thème à trois familles) : saisie du nom avec Select, face-à-face entre deux familles du thème sur les cinq blocs, écran de banque bullseye (familles immobiles, sans débris), titre et choix du jeu intacts. Le premier essai a montré les épaules d'origine, dessinées dans le décor : corrigé (`FAMILY_BACKS`). Puis plateau (« Play / Pass » et saisie des réponses) avec chacune des deux familles du thème, fin de partie (écrans perdant et gagnant, atteints en portant le score de l'ordinateur à 299 avec `ffstate.py edit`) et Fast Money : familles du thème propres, sans débris ni couleur parasite. Partie à deux joueurs (manette 2 : Select sur Tab), familles du thème en positions 0 et 2 (rangées 2 et 6) : choix au Select de la manette 2, face-à-face, plateau en miroir, écrans de score perdant et gagnant, tous propres.
- [x] 6.3 Même essai avec `family_colours` : familles du thème non recolorées, familles d'origine recolorées
- [x] 6.4 Couverture ≥ 90 % et suite de tests verte
