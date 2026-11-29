## 1. Finir le relevé, en jeu (jeu d'origine, sauvegardes dans `rom/states/`)

- [ ] 1.1 Prendre une sauvegarde de la saisie du nom pour chacune des quatre familles (Select), et relever quel bloc `lineup_1..4` chacune charge : table « position Select → bloc »
- [ ] 1.2 Vérifier l'hypothèse des blocs de scène (bloc n = membre n, personne k = famille k) : jouer plusieurs questions avec deux familles connues et relever, pour chaque face-à-face, le bloc chargé et les poses affichées (`ffstate.py`) ; en tirer la table « famille → personne k »
- [ ] 1.3 Relever la composition d'une personne de line-up : tuiles et positions de son buste au repos, tuiles de ses poses de mains, et savoir si les poses viennent d'une table de la ROM ou du code
- [ ] 1.4 Relever les rangées et cases de couleurs utilisées par les line-ups et par l'animateur sur ces écrans
- [ ] 1.5 Trouver la variable qui désigne la famille affichée (indice Select), sur les sauvegardes de 1.1
- [ ] 1.6 Consigner adresses, tables et méthodes dans `docs/architecture/arc42/08-cross-cutting-concepts.md` ; si 1.2 infirme l'hypothèse, reprendre la décision 5 du design avant la suite

## 2. Clé `families` dans le thème

- [ ] 2.1 Tests d'abord : 1 à 4 familles de cinq portraits acceptées ; famille de quatre, cinq familles, portrait absent, `contestants` avec `families` refusés, avec des messages qui nomment la famille et la position
- [ ] 2.2 Ajouter `families` au modèle `Theme`, les fichiers à la liste des fichiers nommés (vérification d'existence, crédits), le refus croisé avec `contestants`
- [ ] 2.3 Régénérer `theme.schema.json` et l'aide de la commande

## 3. Dessin des familles

- [ ] 3.1 Tests d'abord, sur une ROM factice comme pour `patch_contestants` : un portrait arrive sur les tuiles de la bonne personne ; toutes ses poses pointent sur ces tuiles ; les tuiles des mains d'origine sont vidées ; un bloc trop chargé est refusé avec le nom de la famille ; sans `families`, la ROM est identique
- [ ] 3.2 Écrire la réduction d'un portrait en buste de line-up (taille relevée en 1.3) et la quantification commune des cinq personnes sur les cases relevées en 1.4
- [ ] 3.3 Écrire le remplacement d'une famille dans son bloc `lineup_n` (table de 1.1), recompressé dans sa place
- [ ] 3.4 Écrire le remplacement des personnes k des cinq blocs de scène (table de 1.2), en réutilisant la découpe de `patch_contestants` ; quantification commune de toutes les familles du thème sur les rangées 4 et 5
- [ ] 3.5 Brancher le tout dans `build`, avec une ligne de compte rendu par famille

## 4. `family_colours` et les familles du thème

- [ ] 4.1 Tests d'abord : octets du programme avec et sans familles du thème ; jumeau Python ; ROM identique pour un thème sans `families`
- [ ] 4.2 Écrire en mnémoniques le saut d'une famille du thème (variable de 1.5) ; à défaut de variable, appliquer le repli du design et le signaler dans `check`

## 5. Aperçu

- [ ] 5.1 Tests d'abord : `preview` sans ROM écrit, pour chaque famille, son line-up et ses cinq candidats, identiques à ce que `build` dessine
- [ ] 5.2 Écrire l'aperçu des familles

## 6. Documentation et vérification en jeu

- [ ] 6.1 Décrire `families` dans `README.md` et `themes/GUIDE.md` (portraits conseillés : fond uni, cadrage buste, peu de couleurs), dans la langue du dépôt
- [ ] 6.2 Thème d'essai hors dépôt avec deux familles ; jouer dans ares : saisie du nom avec Select, plateau, face-à-face avec les deux familles du thème, écran de score gagnant (poses figées, sans débris)
- [ ] 6.3 Même essai avec `family_colours` : familles du thème non recolorées, familles d'origine recolorées
- [ ] 6.4 Couverture ≥ 90 % et suite de tests verte
