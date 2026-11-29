## Context

**Ce que le jeu dessine** (relevé du 2026-11-29 : rendus des sauvegardes de `rom/states/`, partie jouée dans ares sur le jeu d'origine) :

- **Line-ups** : quatre blocs de sprites compressés, `PACKED['lineup_1'..'lineup_4']` (`0x13B00`, `0x1CFC0`, `0x3A710`, `0x5D78B`). Chaque bloc fait 472 à 512 tuiles une fois décompressé. Il contient une famille de cinq personnes en buste, vues de face, et leurs poses de mains (applaudissements, mains jointes), plus quelques pièces communes (buzzer, cadres, animateur au pupitre). Le jeu charge le bloc de la famille affichée à partir de `0x0000` de la mémoire vidéo. Sur l'écran de saisie du nom, Select fait passer d'un bloc à l'autre.
- **Face-à-face** : cinq blocs de scène, `SCENES` (`0x20000`, `0x30609`, `0x31D69`, `0x3316E`, `0x34784`). Chacun porte une table de 20 poses : l'animateur, puis quatre personnes de profil en deux poses chacune (`PERSON_POSES`), plus huit calques (`OVERLAY_POSES`). Les 20 personnes de profil sont toutes différentes. Vérifié en jeu : chaque bloc porte un membre de chacune des quatre familles (personne k = une famille, voir décision 3), et les cinq blocs portent les cinq membres. `patch_contestants` suppose au contraire que la personne 0 est « la famille de gauche » et les personnes 1 à 3 « la famille de droite », ce qu'il qualifie lui-même d'« inféré » : c'est faux.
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

**3. Ordre de remplacement : celui de Select.** La famille n du thème remplace le line-up proposé en n-ième position sur l'écran de saisie du nom. Relevé du 2026-11-29 (sauvegardes `select-1..4`, `fam4-q1..3`) :

| Position Select | Bloc de line-up | Table de poses | Personne k des blocs de scène | Rangée d'origine |
|---|---|---|---|---|
| 0 | `lineup_3` (`0x3A710`) | `0x6BEBA` | 0 | 0 |
| 1 | `lineup_1` (`0x13B00`) | `0x6C0B0` | 2 | 4 |
| 2 | `lineup_2` (`0x1CFC0`) | `0x6C292` | 1 | 0 |
| 3 | `lineup_4` (`0x5D78B`) | `0x6C484` | 3 | 5 |

Les tables de poses sont rangées dans l'ordre de Select, juste avant celles des scènes. Une famille placée à droite de l'écran (la famille 2) est affichée en miroir.

**4. Line-up : un buste par personne, toutes ses poses pointées sur lui.** Une table de line-up a le format des tables de scène (29 poses). Les poses 0 à 3 sont des pièces communes (buzzer, cadres) ; la pose 4 + p est la personne p (de gauche à droite) au repos ; les poses 9 + p, 14 + p, 19 + p et 24 + p sont ses gestes. Une personne au repos fait 2 colonnes de sprites 16×16 sur 3 ou 4 rangées, soit au plus 32×64, la taille même des candidats. Le générateur dessine le portrait réduit sur les tuiles de la pose de repos, réécrit les quatre poses de gestes pour qu'elles pointent sur ces tuiles, vide les tuiles des gestes, et recompresse le bloc. C'est le schéma de `patch_contestants`, appliqué à une autre table. Chaque famille dessine aussi ses bras et le bord de ses vestes dans la couche de décor 1, à partir de son propre jeu de tuiles copié tel quel (`0x3CFC7`, `0x64680`, `0x22C00`, `0x690C0` selon la position). Les tuiles `0x00` à `0x4E` (cadres, grille de lettres) sont communes, le reste n'est que corps, au repos et en train d'applaudir. Pour une famille du thème, ce reste est effacé, sinon les vestes d'origine dépassent derrière les portraits (vu au premier essai en jeu).

**5. Face-à-face : la personne k de chaque bloc de scène.** Le bloc de scène n porte le membre 4 − n de chaque famille, compté de gauche à droite dans le line-up. Le membre m d'une famille du thème en position Select s est donc dessiné à la place de la personne k(s) du bloc 4 − m. Les calques (rangée 1) de cette personne sont éteints : 8 et 9 pour la personne 0, 12 et 13 pour la 1, 10 et 11 pour la 2, 14 et 15 pour la 3. L'image n'est pas retournée d'avance, car une personne peut se trouver à gauche ou à droite et le jeu la retourne lui-même à droite.

**6. Couleurs : une rangée par famille du thème, la même au line-up et au face-à-face.** Une famille du thème est quantifiée sur 15 couleurs, communes à ses cinq personnes, et écrites dans sa rangée : 4 pour la position 1, 5 pour la position 3 (leurs rangées d'origine), 2 pour la position 0 et 6 pour la position 2. Les rangées 2 et 6 ne servent à aucun sprite sur les écrans relevés (saisie du nom, plateau, score, face-à-face, Fast Money). Elles évitent que le remplacement de la famille 0 ne change les couleurs de la famille d'origine 2, avec qui elle partage la rangée 0. Les mots des poses et des blocs de scène prennent la nouvelle rangée.
- *Écarté* : partager la rangée 0 entre les positions 0 et 2. Remplacer l'une obligerait à toucher l'autre.
- *Écarté* : quantifier toutes les familles ensemble sur les rangées 4 et 5. Ces rangées appartiennent aux familles d'origine 1 et 3.

**7. `family_colours` ne touche pas les familles du thème, sans code ajouté.** Le programme écrit la rangée 0, et la rangée 4 à deux joueurs. Une famille du thème n'est jamais en rangée 0. Quand le thème fournit la famille de la position 1 (rangée 4), `build` passe `row4=False`, comme il le fait déjà pour `contestants`. Aucune variable de jeu n'est nécessaire, et le programme reste celui d'aujourd'hui.

## Risks / Trade-offs

- [Les rangées 2 et 6 servent sur un écran non relevé (titre, fin de partie)] → Vérifier en jeu sur ces écrans (tâche 6.2) ; à défaut, une famille du thème en position 0 ou 2 prend la rangée 0 et l'aperçu le signale.
- [À deux joueurs, avec la famille 1 du thème, la famille 2 d'origine n'est plus recolorée en rangée 4] → Même limite que `contestants` aujourd'hui ; écrite dans le guide.
- [Les photos se compressent mal ; les blocs ont une place fixe] → Réduction et quantification avant compression, puis message qui nomme la famille. L'aperçu montre le résultat. Un auteur peut simplifier (fonds unis, moins de couleurs).
- [Partager 15 ou 30 couleurs entre cinq personnes et plus rend les photos plates] → Accepté : c'est la contrainte du jeu. L'aperçu la rend visible avant de jouer.
- [Poses figées : l'écran de victoire perd sa fête] → Limite assumée et écrite dans la spec. Le texte « TOTAL… » dit toujours qui gagne.

## Migration Plan

Aucune migration : la clé est nouvelle et facultative. Un thème sans `families` donne la même ROM qu'avant, et un test le vérifie. On revient en arrière en retirant la clé du thème.

## Open Questions

- Rangées 2 et 6 sur les écrans non relevés (titre, options, fin de partie).
- Sort de `contestants` maintenant que les blocs de scène sont compris : sa lecture « personne 0 = gauche, 1 à 3 = droite » est fausse (personne k = famille), et la garder telle quelle ou la redéfinir comme raccourci de `families` reste à décider. Aucune ADR en vigueur n'est à revoir.
