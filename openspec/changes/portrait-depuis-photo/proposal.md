## Why

Un thème peut donner ses familles (`families`), mais une photo réduite telle quelle à 32×64 donne une tache, et dépasse la place du jeu. L'essai sur Family Breizh l'a montré : la photo brute est refusée, alors qu'une passe « façon Codixel » donne des portraits lisibles qui tiennent (partir d'une référence, retirer le fond, poser des aplats, ajouter un contour, ne pas tramer). Cette passe n'existe aujourd'hui qu'en script hors du dépôt. Les auteurs de thèmes, le mainteneur comme les autres, doivent pouvoir la refaire sur leurs photos.

## What Changes

- Une nouvelle commande `familyfraud.py portrait` fait d'une photo (JPEG ou PNG) un portrait 32×64 prêt pour `families` ou `contestants`. On lui donne la tête (centre et largeur du recadrage) et le type de coiffure (`man`, `woman`, `coiffe`, `hat`). Elle fait la passe éprouvée sur breizh, sans trame, et écrit un PNG.
- **Nouvelle dépendance** : Pillow, pour lire le JPEG et recadrer. Admise selon ADR-0020, avec l'accord du mainteneur.
- La skill `theme-curation` s'en sert quand un thème part de photos. Elle repère chaque tête, lance `portrait`, regarde l'aperçu, et recommence la personne ratée.
- `themes/GUIDE.md` reprend les règles de Codixel utiles au jeu : partir d'une référence, des aplats plutôt qu'une trame, un contour, et regarder chaque étape.
- Une règle sur les photos de personnes privées : la photo source reste dans `build/` ou hors du dépôt, et le portrait d'une personne privée n'entre dans le dépôt qu'avec son accord.

## Capabilities

### New Capabilities
- `portrait-from-photo` : la commande `portrait`, ce qu'elle prend, ce qu'elle produit, et ses refus.

### Modified Capabilities
- `theme-curation` : la skill fait les portraits avec `portrait` quand un thème part de photos, et applique la règle sur les photos de personnes privées ; le guide reprend les règles de Codixel.

## Impact

- `generator/familyfraud.py` : une commande et ses fonctions ; le générateur reste un seul fichier.
- `pyproject.toml` et `uv.lock` : Pillow ajouté aux dépendances d'exécution, à côté de pydantic.
- `.claude/skills/theme-curation/SKILL.md`, `themes/GUIDE.md`, `README.md` : usage et règles.
- Tests : une photo de synthèse dont on connaît la tête et le fond.
- Rien ne change pour `build` ni pour les thèmes existants. Les portraits de breizh restent ceux qui sont déjà dans le dépôt.
