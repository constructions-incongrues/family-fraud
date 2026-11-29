# 8. Concepts transversaux

## Adresses du jeu

Chaque élément vit à une adresse fixe de la ROM (LoROM : décalage = banque × 0x8000 + adresse − 0x8000). Les constantes portent leur adresse en nom et en commentaire, en tête de leur section ou de leur module.

## Mémoire du jeu

Relevé sur des sauvegardes d'ares (`ffstate.py`, mémoire vive à l'octet `0x28C` de la sauvegarde), en comparant des moments connus d'une partie :

| Adresse | Contenu |
|---|---|
| `$0234`-`$0433` | Copie des 256 couleurs, envoyée à la console à chaque image par la routine `$00:93D7` |
| `$0334` | Rangée de sprites 0 : les familles (peau 1-4, cheveux et vestes 6-9) et les candidats du face-à-face |
| `$03B4` | Rangée de sprites 4, mêmes cases : la famille 2 d'une partie à deux familles (alignement, face-à-face, plateau, Fast Money) |
| `$0828` | Nombre de familles : 1 contre l'ordinateur, 2 à deux joueurs |
| `$0701`, `$070E` | Noms de la famille 1 et de la famille 2, ASCII, 12 octets terminés par 0. Contre l'ordinateur, le jeu recopie en `$070E` le nom qu'il propose en `$06F5` |
| `$08DF` | Famille qui a la main : 0 pour la famille 1, non nul pour la famille 2 (1 ou 2). Vue juste sur les écrans des noms, le face-à-face, le plateau, le vol, les totaux, l'annonce du gagnant et le Fast Money |
| `$043F` | Secondes restantes pour répondre, en décimal codé (`0x45` = 45) |
| `$0AA2`, `$0AA4`, `$0AA6` | Banque de la manche, score de la famille 1, score de la famille 2, en décimal codé sur 16 bits |

Contre l'ordinateur, les deux familles sont dessinées avec la rangée 0 : le programme y met les couleurs de la famille qui a la main. À deux familles, la famille 1 garde la rangée 0 et la famille 2 a la rangée 4 : le programme calcule les deux, chaque image. Les thèmes qui dessinent leurs candidats occupent les rangées 4 et 5 ; la rangée 4 n'est alors pas touchée.

Méthode : prendre une sauvegarde à chaque moment où une seule famille est concernée (écran des noms, réponse, total), puis chercher les octets égaux pour une famille et différents pour l'autre.

## La place de l'original

Un élément remplacé retourne dans la zone qu'occupait l'original. Chaque `patch_*` vérifie qu'il tient et, sinon, s'arrête en disant de combien il dépasse. Les zones vides que le jeu laisse (octets `FF`) servent de réserve là où c'est sûr.

## Accents

Les capitales accentuées des questions sont dessinées dans la police du jeu, à la place de signes que les questions n'emploient pas (`É` → `#`, `È` → `(`, etc.). Les réponses se tapent sur un clavier A-Z et perdent leurs accents.

## Minuscules dans les questions

Le jeu marque une minuscule par un jeton SHIFT (le caractère suivant) ou LOCK (jusqu'au prochain LOCK). Le jeton de fin d'entrée n'est jamais employé en minuscule : le décodeur du jeu s'arrête dessus.

## Images

Une image de thème est réduite à la taille de l'élément, puis réduite à ses couleurs : le fond est la transparence du PNG ou, à défaut, la couleur du coin supérieur gauche.

```mermaid
flowchart LR
  png[PNG du thème] --> grille[grille de caractères] --> motifs[motifs 2 ou 4 bits par pixel] --> place{tient dans<br/>la place ?}
  place -- oui --> rom[(ROM)]
  place -- non --> arret[arrêt : motifs en trop]
```

## Familles

Relevé sur le jeu d'origine le 2026-11-29 : les sauvegardes `select-1..4` (une par famille) et `fam4-q1..3` (face-à-face) ont été lues avec `ffstate.py`.

Le jeu a quatre familles de cinq personnes. Le joueur choisit la sienne avec Select sur l'écran de saisie du nom.

| Position Select | Line-up (sprites compressés) | Table de poses | Personne k des scènes | Rangée de sprites |
|---|---|---|---|---|
| 0 | `lineup_3`, `0x3A710` | `0x6BEBA` | 0 | 0 |
| 1 | `lineup_1`, `0x13B00` | `0x6C0B0` | 2 | 4 |
| 2 | `lineup_2`, `0x1CFC0` | `0x6C292` | 1 | 0 |
| 3 | `lineup_4`, `0x5D78B` | `0x6C484` | 3 | 5 |

**Line-up** (saisie du nom, plateau, écran de score) :
- la table de poses a le format des tables de scène ;
- la pose 4 + p est la personne p au repos, 2 sprites 16×16 de large sur 3 ou 4 de haut ;
- les poses 9 + p, 14 + p, 19 + p et 24 + p sont ses gestes : la famille gagnante applaudit sur son écran de score, les têtes restent et seuls les corps changent ;
- la famille de droite est affichée en miroir ;
- hauteur des personnes au repos, en sprites, de gauche à droite : (3, 4, 3, 4, 4), (3, 4, 3, 4, 3), (3, 4, 3, 4, 3), (3, 4, 3, 2, 3) pour les positions 0 à 3 (`LINEUP_HEIGHTS`, que l'aperçu utilise sans la ROM). Le jeu dessine la quatrième rangée par-dessus le pupitre : une famille du thème s'arrête à trois rangées (`ABOVE_DESK`), et les tuiles de la quatrième sont effacées. Le pupitre est à la même hauteur sur l'écran des noms, le plateau et les écrans de score.
- les bras et le bord des vestes sont dessinés dans la couche de décor 1, avec un jeu de tuiles propre à chaque famille et copié tel quel : `0x3CFC7` (308 tuiles), `0x64680` (376), `0x22C00` (351), `0x690C0` (367). Les tuiles `0x00` à `0x4E` (cadres, grille de lettres) sont communes, les suivantes ne sont que corps.

**Face-à-face** : le bloc de scène n porte le membre 4 − n de chaque famille (compté de gauche à droite dans le line-up), et la personne k une famille. Les calques de la personne k sont en rangée 1, l'animateur en rangée 3. Les rangées 2 et 6 ne servent à aucun sprite sur les écrans relevés.

## Banques de questions et langue

Les questions vivent dans des banques (`banks/<langue>/<nom>.json`, ADR-0001 du dépôt), qu'un thème choisit et que `read_theme` fusionne avant tout le reste : `build` ne voit qu'une liste de questions, comme avant. La langue du thème (`fr` par défaut, ou `en`) décide des accents : en français, les dix capitales accentuées sont dessinées à la place de signes que les questions françaises n'emploient donc pas ; en anglais, la police reste celle d'origine et ces signes restent disponibles. Les réponses se tapent sur une grille de lettres et de chiffres : elles n'ont ni ponctuation, ni minuscules.

## Curation des banques

Deux niveaux de règles. Les règles mécaniques (forme, caractères, capitales, six réponses au Fast Money) sont dans le modèle `Bank` : `check` et le pipeline les appliquent et bloquent. Les critères de jouabilité (question de sondage, réponses courtes à taper, variantes, points, rien du jeu d'origine, doublons de sens, réponses qui visent un groupe de personnes) sont écrits dans `banks/GUIDE.md` et jugés par une relecture : celle de la skill `bank-curation`, lancée par le mainteneur. Un défaut devient un commentaire de ligne qui cite son critère ; le ruleset de `main` exige que ces fils soient résolus avant la fusion, et l'agent n'approuve jamais (ADR-0005 du dépôt). Les doublons de sens et les réponses qui visent un groupe conseillent sans bloquer. La comparaison avec le jeu d'origine ne se fait que sur une machine qui l'a extrait, et n'en cite jamais le texte.

Les banques sont communes et publiées sous CC BY-SA 4.0 ; le code reste sous MIT (ADR-0004 du dépôt). `source` dit d'où viennent les points, `authors` qui a écrit, agent compris.

## Aperçu et crédits des thèmes

`preview` montre ce que le jeu fera des images d'un thème en appelant les fonctions mêmes de `build` (`quantize`, `load_grid`, `patch_screen`, `look`) : un aperçu qui calculerait autrement mentirait. Sans la ROM, il couvre les candidats, le logo et l'enseigne ; avec, les décors, les planches et l'allure des familles, et il refuse alors un dossier suivi par git, parce que ces images viennent du jeu.

La clé facultative `credits` d'un thème dit, fichier par fichier, qui l'a fait, sous quelle licence, d'où il vient et comment (personne, photo, agent, modèle, domaine public, jeu d'origine). `check` vérifie la forme et refuse un crédit orphelin ; la relecture juge les droits (ADR-0006 du dépôt). `theme.json` et les textes d'un thème sont sous CC BY-SA 4.0, chaque fichier sous la licence de son crédit. Les thèmes publiés ailleurs sont listés dans le README à un commit épinglé.

## Skills du dépôt

Les skills suivies par git (`.claude/skills/bank-curation`, `.claude/skills/theme-curation`) suivent la [spécification Agent Skills](https://agentskills.io/specification) : `name` égal au dossier, `allowed-tools` en liste YAML de règles exactes (moindre privilège : chaque commande nommée, aucune règle du type `Bash(gh:*)`), `compatibility` qui dit qu'elles ne marchent que dans ce dépôt et ce qu'elles demandent. Un test les fait passer par le validateur de référence (`skills-ref`, commande `agentskills validate`). Les critères restent dans `banks/GUIDE.md` et `themes/GUIDE.md`, et le code qu'une skill lance vit dans le générateur, testé : `familyfraud.py similar` (comparaison au jeu d'origine sans en afficher le texte), `ffstate.py keys` et `ffstate.py edit` (ADR-0007 du dépôt).

## Erreurs

Une erreur de thème sort sur une ligne qui nomme le fichier et la clé, avant toute écriture. Une erreur de place sort avec le nom de l'élément et le dépassement.
