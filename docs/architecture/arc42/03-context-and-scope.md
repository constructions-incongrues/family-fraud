# 3. Contexte et périmètre

Le schéma est la vue `contexte` du modèle LikeC4, [`docs/architecture/model/family-fraud.c4`](../model/family-fraud.c4). Pour l'afficher : `npx likec4@1.61.1 start docs/architecture/model`. GitHub ne lit pas les fichiers `.c4` (ADR-0009 local).

| Voisin | Ce qui passe |
|---|---|
| Auteur d'un thème | Écrit le dossier de thème ; lit les messages de `check` et de `build`. |
| Copie du jeu | Lue, jamais modifiée sur place. |
| ROM personnalisée | Écrite par `build` ; reste chez son auteur. |
| Émulateur | Hors périmètre : seul ares a été essayé. |

Hors périmètre : distribuer une ROM, un autre jeu, une interface web, un éditeur graphique de thème.
