## Context

Le générateur tient en un seul fichier (ADR-0003 des conventions : monolithe). Il lit et écrit le PNG lui-même (`read_png`, `write_png`). Sa seule dépendance d'exécution est pydantic, pour valider les thèmes (ADR-0005). Pour une famille, `family_pictures` ramène cinq portraits à 32×64, puis `quantize` leur fait partager 15 couleurs. `build` refuse une famille qui ne tient pas dans la place du jeu, et nomme maintenant son portrait le plus lourd.

L'essai sur breizh a été fait avec un script hors du dépôt (`build/breizh-try/pixel.py`). Il lisait le JPEG avec `sips`, l'outil d'images de macOS, et appliquait la passe décrite dans la spec `portrait-from-photo`. Ce qui a coûté, ce n'est pas la passe : c'est le repérage de chaque tête. La famille 2 a raté au premier passage parce que ses centres étaient faux de 12 px et ses recadrages trop larges.

Qui s'en servira : le mainteneur, pour les thèmes livrés, et d'autres auteurs avec leurs photos, en passant par la skill `theme-curation`.

## Goals / Non-Goals

**Goals:**
- Une commande `portrait` qui refait la passe de breizh à l'identique, sur JPEG ou PNG, sous macOS, Linux et Windows.
- Un résultat qui sort du premier coup dans la place du jeu pour une photo ordinaire, et qui se corrige en changeant la tête ou le type, jamais en retouchant des pixels.
- Garder la photo source hors du dépôt.

**Non-Goals:**
- Trouver les visages tout seul. La tête reste donnée par l'auteur ou par l'agent, qui sait regarder une image.
- Suivre les bras, les mains ou les objets tenus : la silhouette est un modèle de buste.
- Générer des poses (applaudir) : les poses restent figées (ADR-0008, portrait par personne).
- Changer `build`, `families` ou `contestants`.

## Decisions

### 1. Pillow pour lire la photo, le reste à nous
Pillow ouvre le JPEG et le PNG, applique l'orientation EXIF, passe en RVB, recadre et réduit par moyenne de boîte (`Image.BOX`, ce que faisait le script). Tout ce qui suit est du code du générateur, qui travaille sur des listes de pixels comme le reste du fichier : silhouette, rampes, filtre majoritaire, traits du visage, contour. Il écrit avec `write_png`.

- *Pourquoi* : décoder du JPEG avec la bibliothèque standard n'est pas réaliste, et `sips` ne marche que sur macOS. Le mainteneur a choisi Pillow et l'a admis.
- *Alternatives* : du PNG seulement, l'auteur convertissant lui-même (écarté : cela renvoie le premier obstacle à l'auteur) ; `sips` ou ImageMagick appelés en sous-processus (écarté : dépend du système).
- *Import tardif* : `from PIL import Image` se fait dans `portrait`, pas en tête du fichier. `build`, `check` et `preview` ne chargent pas Pillow.
- *Admission (ADR-0020)* : la distribution s'appelle `pillow`, le module s'importe `PIL`. C'est précisément le piège que décrit ADR-0020. Le nom vient de la documentation du projet (pillow.readthedocs.io, github.com/python-pillow/Pillow). La version ajoutée a au moins trois jours, ce qui est déjà la règle de `exclude-newer` dans `pyproject.toml`. Pillow est publié en roues compilées : rien ne se construit à l'installation. Sa licence (MIT-CMU) est compatible avec MIT.

### 2. Une tête donnée à la main, en trois nombres
`--head X,Y,L` : le centre du visage et la largeur du recadrage, dans la photo d'origine. Le cadre fait L × 2L. Le centre du visage tombe à la colonne 16 et à la ligne 12, ou à la ligne 17 pour `coiffe`. Avec un visage d'environ 11 px de large, L vaut à peu près 2,9 fois la largeur du visage dans la photo. La skill l'indique.

- *Alternative* : un détecteur de visages (écarté : un modèle d'apprentissage à admettre, et il se trompe sur les photos de groupe anciennes, qui sont justement le cas de breizh).

### 3. Quatre silhouettes de buste
`man`, `woman`, `coiffe` et `hat` partagent le visage (une ellipse), le cou et les épaules, qui s'élargissent jusqu'au bord. Ils diffèrent par la coiffure : cheveux courts, cheveux, coiffe haute (le visage descend de 5 lignes), chapeau à bord. On garde exactement les formes de l'essai, qui ont tenu sur dix personnes.

- *Alternative* : un détourage automatique du fond (écarté : il échoue sur les foules en arrière-plan, et c'est le cas de nos deux photos).

### 4. Les rampes
Il y a deux rampes. Les vêtements et les cheveux ont 5 teintes, du bleu nuit au crème, et la teinte se réchauffe en s'éclaircissant. La peau a 3 teintes chaudes. La luminance de la photo, étirée entre ses 5ᵉ et 95ᵉ centiles sur la silhouette, choisit la marche. Le visage a son propre étirement, sur ses 10ᵉ et 90ᵉ centiles.

Une photo en couleurs prend la même rampe qu'une photo en noir et blanc. C'est un choix de cohérence : une famille partage 15 couleurs (`family_pictures`), et cinq rampes de couleurs différentes s'y écraseraient.

- *Alternative* : une rampe par personne, prise dans la teinte de ses vêtements (repoussé, voir Open Questions).

### 5. Ordre de la passe
Recadrer et réduire, poser la silhouette, étirer la luminance, ranger chaque pixel dans sa marche, passer deux fois le filtre majoritaire 3×3 (les vêtements seulement), poser le contour, écrire. C'est l'ordre du script. Le filtre ne touche jamais le visage, pour garder les yeux et la moustache.

### 6. Refus
Les refus suivent la forme de `build` : une ligne, `SystemExit`, aucun fichier écrit. Le recadrage qui sort de la photo est refusé plutôt que complété avec du transparent : une tête au bord de la photo donne de toute façon un buste coupé.

## Risks / Trade-offs

- [Une photo en couleurs perd ses couleurs] → Elle sort dans la rampe bleu nuit et crème. C'est voulu et documenté. Une rampe par personne pourra venir plus tard si un thème la demande.
- [Le JPEG ne décode pas pareil d'une version de Pillow à l'autre] → Les tests partent d'images de synthèse en PNG. Le résultat est le même octet pour octet à version égale, pas garanti d'une version de Pillow à l'autre.
- [Une silhouette fixe coupe les bras et les objets tenus] → On l'accepte : le line-up montre 48 lignes, les mains n'y sont presque pas.
- [Les photos de personnes privées entrent dans un dépôt public] → C'est la règle de la skill : source dans `build/`, accord demandé avant de commiter un portrait.
- [Une dépendance de plus à suivre] → Dependabot la suit (ADR-0018). Pillow ne sert qu'à `portrait`, donc la retirer ne casserait que cette commande.

## Migration Plan

Rien à migrer. Les portraits de breizh restent ceux qui sont déjà dans le dépôt. On peut les refaire avec `portrait` pour vérifier que la commande retrouve ceux du script : c'est une des tâches.

## Open Questions

- Une rampe de vêtements par personne, prise dans la photo, en option (`--ramp photo`) : à décider sur un premier thème fait de photos en couleurs.
- La commande devrait-elle aussi produire directement les cinq portraits d'une famille, à partir d'un fichier de têtes ? À voir après deux ou trois thèmes : pour l'instant, la skill appelle `portrait` cinq fois.
