## Context

**Ce que le jeu dessine** (relevé du 2026-11-29 : rendus des sauvegardes de `rom/states/`, partie jouée dans ares sur le jeu d'origine) :

- **Line-ups** : quatre blocs de sprites compressés, `PACKED['lineup_1'..'lineup_4']` (`0x13B00`, `0x1CFC0`, `0x3A710`, `0x5D78B`). Chaque bloc fait 472 à 512 tuiles une fois décompressé. Il contient une famille de cinq personnes en buste, vues de face, et leurs poses de mains (applaudissements, mains jointes), plus quelques pièces communes (buzzer, cadres, animateur au pupitre). Le jeu charge le bloc de la famille affichée à partir de `0x0000` de la mémoire vidéo. Sur l'écran de saisie du nom, Select fait passer d'un bloc à l'autre.
- **Face-à-face** : cinq blocs de scène, `SCENES` (`0x20000`, `0x30609`, `0x31D69`, `0x3316E`, `0x34784`). Chacun porte une table de 20 poses : l'animateur, puis quatre personnes de profil en deux poses chacune (`PERSON_POSES`), plus huit calques (`OVERLAY_POSES`). Les 20 personnes de profil sont toutes différentes. *Hypothèse forte* : bloc de scène n = membre n de chaque famille, et personne k du bloc = famille k. C'est ce que suggèrent 5 × 4 = 4 × 5 et les candidats vus en jeu, qui changent à chaque question en restant des membres des familles choisies. `patch_contestants` suppose au contraire que la personne 0 est « la famille de gauche » et les personnes 1 à 3 « la famille de droite », ce qu'il qualifie lui-même d'« inféré ».
- **Couleurs** : les candidats remplacés utilisent les rangées de sprites 4 et 5, que seuls eux utilisaient. Les line-ups sont dessinés avec les rangées 0 et 3 (relevé sur `noms-1` et `bullseye-applaudit`). La rangée 3 sert aussi à l'animateur (`PACKED['host']`). `family_colours` réécrit la rangée 0, et la rangée 4 à deux joueurs, à chaque image.
- **Animation** : seules la famille gagnante sur l'écran de score (manche, banque bullseye) et le candidat qui buzze changent de pose. Bonne réponse, croix et plateau laissent les familles immobiles.

**Ce que le générateur sait déjà faire** :

- réduire une image et la quantifier en 15 couleurs (`picture_rgb`, `quantize`) ;
- répartir des sprites sur toutes les poses d'une scène en éteignant les calques (`patch_contestants`) ;
- réécrire et recompresser un bloc dans sa place d'origine, avec refus clair s'il déborde (`patch_packed`, `K.pack`).

**Décisions en vigueur concernées** :

- ADR-0003 engineering : le code reste dans `familyfraud.py`.
- ADR-0005 engineering : le thème est validé par pydantic, et `theme.schema.json` est régénéré.
- ADR-0007 engineering : 90 % de couverture.
- ADR-0020 engineering : aucune dépendance nouvelle.
- ADR-0002, remplacé par ADR-0003 du dépôt : le code ajouté au jeu s'écrit en mnémoniques avec un jumeau Python.
- ADR-0006 du dépôt : les portraits se créditent comme tout fichier de thème.

## Goals / Non-Goals

**Goals:**
- Un portrait par personne ; le générateur en tire le buste du line-up et le candidat du face-à-face.
- 1 à 4 familles remplacées, les autres intactes à l'octet près.
- Erreurs à la fabrication plutôt qu'à l'écran : forme vérifiée par `check`, place vérifiée par `build`.
- Aperçu exact sans la ROM.

**Non-Goals:**
- Animer les familles du thème : poses figées, les applaudissements viendront dans une mise suivante.
- Remplacer l'animateur, ou dessiner des poses fournies par l'auteur.
- Changer `contestants` ou migrer les thèmes `fraud` et `breizh`.
- Choisir les familles par leur nom, ou relier une famille du thème à un nom tapé.

## Decisions

**1. Une clé `families` : liste de 1 à 4 listes de cinq fichiers.**
- *Pourquoi* : c'est la forme la plus courte qui dise « ces gens forment une famille, dans cet ordre ». Elle n'impose rien d'autre (nom de famille, couleurs) dont le jeu n'a pas l'usage.
- *Écarté* : une liste d'objets (`{"name", "portraits"}`), sans besoin aujourd'hui. Elle pourra s'ajouter sans casser la forme courte.

**2. `contestants` et `families` s'excluent ; `contestants` ne bouge pas.**
- *Pourquoi* : les deux clés écrivent les mêmes personnes des blocs de scène. Les combiner obligerait à dire qui gagne. Garder `contestants` intact évite de casser les deux thèmes du dépôt et ceux d'ailleurs.
- *Écarté* : faire de `contestants` un raccourci de `families` (une image répétée cinq fois), parce que le sens actuel de gauche et de droite ne correspond peut-être pas aux familles (voir l'hypothèse sur les blocs de scène). On le décidera une fois l'hypothèse vérifiée.

**3. Ordre de remplacement : celui de Select.**
- La famille n du thème remplace le line-up affiché en n-ième position sur l'écran de saisie du nom.
- La correspondance entre position et bloc (`lineup_1..4`) et entre famille et personne k des blocs de scène est relevée en jeu : c'est la première tâche. Elle devient ensuite une table dans le générateur.

**4. Line-up : un buste par personne, collé sur les sprites de la personne d'origine.**
- Le générateur relève, sur les sauvegardes, quelles tuiles composent chaque personne au repos (position et taille de son buste à l'écran). Il y dessine le portrait réduit, puis redirige toutes les poses de cette personne vers ces tuiles, comme `patch_contestants` le fait pour les scènes.
- Les tuiles propres aux poses de mains sont vidées, pour qu'aucun morceau d'origine ne reste.
- *Pourquoi* : c'est le même schéma que les candidats, déjà testé. Les poses figées n'ont besoin d'aucune nouvelle image.
- *Inconnue* : où vivent les poses du line-up (table de poses comme les scènes, ou listes de sprites écrites dans le code). Si c'est dans le code, on redirige les tuiles plutôt que les poses : la pose « applaudit » pointe alors sur les tuiles du buste au repos.

**5. Face-à-face : la personne k de chaque bloc de scène.**
- Pour la famille du thème placée en k, le membre n est dessiné à la place de la personne k du bloc de scène n. On reprend la découpe de `patch_contestants` : 32×64, image retournée selon le côté où le jeu la montre, calques éteints.
- *Pourquoi* : on réutilise le code existant, en changeant seulement la correspondance entre personne et image.

**6. Couleurs : une palette commune par écran, partagée par les familles du thème.**
- *Face-à-face* : toutes les personnes des familles du thème sont quantifiées ensemble sur les rangées 4 et 5 (30 couleurs). Chaque personne prend la rangée qui la rend le mieux. Ainsi, deux familles du thème face à face ont toujours des couleurs justes, quelles qu'elles soient.
- *Line-up* : une seule famille est à l'écran, et ses cinq personnes partagent ce que la famille d'origine utilisait en rangée 0, sauf les cases de l'animateur. Les rangées utilisables sont mesurées en jeu (tâche 1).
- *Écarté* : une rangée par famille. Il n'y a pas quatre rangées libres.

**7. `family_colours` saute une famille du thème.**
- Le programme ajouté au jeu lit quelle famille est affichée, une variable à relever en jeu à côté de `$08DF`. Si c'est une famille du thème, il n'écrit pas la rangée. Le jumeau Python et les tests suivent (ADR-0003).
- Si la variable est introuvable, on se replie sur une règle plus simple : un thème qui fournit `families` n'active pas le code sur les rangées que ces familles utilisent. Ce repli devra être signalé à l'auteur dans `check`.

## Risks / Trade-offs

- [L'hypothèse sur les blocs de scène est fausse] → C'est la première tâche, vérifiée en jeu avant tout code. Si elle tombe, la décision 5 se reprend, sans toucher aux décisions 1 à 3.
- [Les photos se compressent mal ; les blocs ont une place fixe] → Réduction et quantification avant compression, puis message qui nomme la famille. L'aperçu montre le résultat. Un auteur peut simplifier (fonds unis, moins de couleurs).
- [Partager 15 ou 30 couleurs entre cinq personnes et plus rend les photos plates] → Accepté : c'est la contrainte du jeu. L'aperçu la rend visible avant de jouer.
- [Poses figées : l'écran de victoire perd sa fête] → Limite assumée et écrite dans la spec. Le texte « TOTAL… » dit toujours qui gagne.
- [Les poses du line-up sont codées en dur] → Redirection au niveau des tuiles (décision 4) ; le coût monte un peu, l'approche reste la même.
- [Les familles 2 et 4 n'apparaissent dans aucune sauvegarde ancienne] → La partie jouée le 2026-11-29 les a vues sur la saisie du nom. Prendre des sauvegardes de chacune fait partie de la tâche 1.

## Migration Plan

Aucune migration : la clé est nouvelle et facultative. Un thème sans `families` donne la même ROM qu'avant, et un test le vérifie. On revient en arrière en retirant la clé du thème.

## Open Questions

- Correspondance entre l'ordre de Select et les blocs `lineup_1..4`, puis entre famille et personne k des blocs de scène.
- Composition d'une personne de line-up (tuiles, poses) et lieu où vivent les poses : table ou code.
- Rangées de couleurs utilisables sur les écrans de line-up sans toucher à l'animateur.
- Variable de la famille affichée, pour `family_colours`.
- Sort de `contestants` une fois l'hypothèse vérifiée : la garder telle quelle, ou la redéfinir comme raccourci de `families`. Aucune ADR en vigueur n'est à revoir.
