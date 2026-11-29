Issue served: constructions-incongrues/family-fraud#61

## Why

Un thème, ce sont des images, de la musique, des sons, des couleurs, des textes et des réglages, et on ne voit ce qu'il donne qu'avec la ROM. Un contributeur qui n'a pas le jeu écrit à l'aveugle, et la relecture ne doit jamais l'avoir. Les fichiers d'un thème portent aussi des droits bien plus lourds qu'une question : rien ne dit aujourd'hui d'où vient chaque image ou chaque musique, ni comment elle a été faite. Un agent peut maintenant dessiner, composer et écrire des questions, donc presque tout un thème ; cela rend le crédit de chaque fichier indispensable.

Les banques ont reçu leur guide, leur skill et leur revue bloquante (`bank-curation`). Les thèmes suivent le même modèle, avec ce qui leur est propre : l'aperçu, les crédits, les thèmes publiés ailleurs et l'essai en jeu.

## What Changes

- **Aperçu** `familyfraud.py preview THEME_DIR OUT_DIR [ROM]` : une planche qui montre ce que le jeu fera des images du thème, calculée par les fonctions mêmes de la fabrication. Sans la ROM : candidats (32×64, 15 couleurs), logo (119×66), enseigne (32×8). Avec la ROM : aussi les décors, les planches et l'allure des familles.
- **Crédits vérifiés** : une clé `credits` dans `theme.json` qui donne, pour chaque fichier nommé par le thème, auteur, licence, source et fabrication (`personne`, `photo`, `agent`, `modèle`, `domaine public`, `jeu d'origine`). `check` refuse un fichier sans crédit. Le décor `studio.png` de l'édition y devient une exception déclarée (`jeu d'origine`).
- **Budgets sans la ROM dans `check`** : 49 lettres de noms de familles en tout, durée des sons au regard de la place disponible, MIDI lisible.
- **Thèmes extérieurs** : un tableau du README liste les thèmes publiés ailleurs (nom, adresse, commit épinglé, langue, licence).
- **Guide** `themes/GUIDE.md` : critères T1 à T6, ancrés et cités en lien comme ceux des banques.
- **Skill `theme-curation`**, quatre gestes : créer à partir d'une intention (plan validé élément par élément), relire, essayer en jeu (l'agent joue, avec un kit de sauvegardes et d'aides de `ffstate.py`), accueillir une pull request.
- **Revue bloquante des thèmes** : même mécanisme que les banques (commentaires de ligne, fils à résoudre).
- **Licence** : `theme.json` et ses textes sous CC BY-SA 4.0 ; chaque fichier sous la licence de ses crédits.

## Capabilities

### New Capabilities
- `theme-preview` : la commande d'aperçu, sans et avec la ROM.
- `theme-curation` : crédits et budgets vérifiés par `check`, thèmes extérieurs, guide, skill, revue bloquante, licence des thèmes.

### Modified Capabilities
<!-- Aucune : le format existant d'un thème reste valide, la clé credits s'ajoute. -->

## Impact

- `generator/familyfraud.py` : commande `preview`, clé `credits` du modèle `Theme`, budgets dans `read_theme` ; `theme.schema.json` régénéré.
- `generator/ffstate.py` : aides pour modifier une sauvegarde (score, temps, famille qui a la main).
- `themes/fraud/theme.json` : crédits de ses fichiers, dont l'exception déclarée de `studio.png`.
- Nouveaux fichiers : `themes/GUIDE.md`, `.claude/skills/theme-curation/SKILL.md` (suivi par `.gitignore`), sauvegardes de référence hors du dépôt (elles contiennent la mémoire du jeu).
- README (thèmes extérieurs, crédits, aperçu), arc42, une décision nouvelle (licence, crédits et revue des thèmes).
- Rupture : un thème sans `credits` qui nomme des fichiers sera refusé par `check` ; les thèmes du dépôt sont mis à jour dans la même pull request.
