## 1. Dépendance

- [ ] 1.1 Vérifier le nom de la distribution (`pillow`) et sa dernière version stable sur la documentation du projet et sa page PyPI, qui renvoie au dépôt python-pillow/Pillow
- [ ] 1.2 Ajouter `pillow` aux dépendances de `pyproject.toml` avec `uv add`, en respectant `exclude-newer` (trois jours), et commiter `uv.lock`
- [ ] 1.3 Déclarer l'ajout dans la pull request (nom, version, source, pourquoi la bibliothèque standard ne suffit pas), comme le demande ADR-0020

## 2. La passe

- [ ] 2.1 Écrire `portrait_pixels(photo, head, kind)` : ouvrir avec Pillow en import tardif, appliquer l'orientation EXIF, passer en RVB, recadrer L × 2L autour de la tête (centre du visage en (16, 12), ou (16, 17) pour `coiffe`), réduire à 32×64 par moyenne de boîte
- [ ] 2.2 Les quatre silhouettes (`man`, `woman`, `coiffe`, `hat`) : visage en ellipse, coiffure selon le type, cou et épaules, reprises de l'essai sur breizh
- [ ] 2.3 Les rampes : luminance étirée sur la silhouette (5ᵉ et 95ᵉ centiles) et sur le visage (10ᵉ et 90ᵉ), 5 marches de vêtements, 3 de peau ; au-dessus des sourcils, le sombre est compté comme cheveux, en dessous il devient un trait
- [ ] 2.4 Deux passes de filtre majoritaire 3×3 sur les vêtements seulement, puis le contour d'un pixel dans la teinte la plus sombre ; écriture avec `write_png`
- [ ] 2.5 Ajouter la commande `portrait PHOTO SORTIE --head X,Y,L --kind TYPE` au `__main__` et à l'aide, avec la ligne qui indique comment lancer `preview` ensuite
- [ ] 2.6 Les refus sur une ligne, sans fichier écrit : photo illisible, type inconnu (citer les quatre), `--head` mal formé, recadrage qui sort de la photo (dire le bord et de combien)

## 3. Tests

- [ ] 3.1 Une photo de synthèse en PNG : fond rayé, un visage clair avec deux yeux sombres, un vêtement sombre avec du grain. Vérifier 32×64, les coins hauts transparents, au plus 8 couleurs opaques, les yeux gardés, aucun pixel isolé dans le vêtement, et qu'un second lancement donne les mêmes octets
- [ ] 3.2 `coiffe` garde la coiffe dans le cadre là où `woman` la coupe, sur une photo de synthèse avec une coiffe haute
- [ ] 3.3 Les refus (bord gauche, type inconnu, fichier illisible) et l'absence de fichier écrit
- [ ] 3.4 Un JPEG de synthèse, écrit par Pillow dans le test, se lit comme son PNG
- [ ] 3.5 Une famille de cinq portraits faits par `portrait` passe `check` et tient dans le faux jeu des tests (`patch_families`)
- [ ] 3.6 Couverture au moins 90 % ; `build`, `check` et `preview` passent sans importer Pillow (vérifié par un test qui l'interdit dans `sys.modules`)

## 4. Skill et guide

- [ ] 4.1 `theme-curation` : une étape « Portraits tirés de photos » (repérer chaque tête, lancer `portrait`, regarder l'aperçu, refaire la personne ratée), avec la règle L ≈ 2,9 fois la largeur du visage et la conduite à tenir quand le visage est barré ou la coiffe coupée
- [ ] 4.2 `theme-curation` : la règle sur les photos de personnes privées (photo source dans `build/`, accord de chaque personne avant de commiter son portrait), à côté de la règle sur la ROM ; le crédit `agent` qui nomme la photo source
- [ ] 4.3 `themes/GUIDE.md` sous T1 : les règles reprises de Codixel (partir d'une référence, des aplats plutôt qu'une trame, un contour, regarder après chaque personne), avec Codixel cité ; renvoi à `portrait`
- [ ] 4.4 `README.md`, section « Vos familles » : la commande `portrait`, un exemple, et ce qu'elle ne fait pas (trouver les visages, garder les couleurs)
- [ ] 4.5 Vérifier la skill avec `skills-ref` (ADR-0007 des skills)

## 5. Vérification sur breizh

- [ ] 5.1 Refaire les dix portraits de breizh avec `portrait`, à partir des photos de `build/breizh-sources/` et des têtes de l'essai, puis comparer à ceux du dépôt. Ils doivent être identiques ou meilleurs ; sinon, comprendre l'écart avant de remplacer quoi que ce soit
- [ ] 5.2 Fabriquer breizh et regarder l'aperçu des deux familles
- [ ] 5.3 Passer ADR-0009 à `accepted` une fois la commande essayée et relue par le mainteneur
