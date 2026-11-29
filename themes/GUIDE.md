# Guide de curation des thèmes

Ce guide dit ce qui rend un thème **réussi en jeu** et **publiable**. Il sert à qui crée un thème, à qui en relit un, et à l'agent qui relit les pull requests : une relecture ne bloque que sur un critère de ce guide, cité par son lien.

Il ne répète pas ce que la machine vérifie déjà :

- les règles mécaniques (forme de `theme.json`, fichiers présents, dimensions, 49 lettres de noms de familles, MIDI lisible, place des sons, forme des crédits) : `check` ;
- les questions : le [guide de curation des banques](../banks/GUIDE.md).

```bash
uv run --locked generator/familyfraud.py check themes/mon-theme
uv run --locked generator/familyfraud.py preview themes/mon-theme /tmp/apercu
```

L'aperçu montre ce que le jeu fera des images : candidats réduits à 32×64 en 15 couleurs, familles du thème (cinq portraits qui partagent 15 couleurs), logo à 119×66, enseigne à 32×8. Donnez-lui la ROM (`… /tmp/apercu "Family Feud (USA).sfc"`) pour voir aussi les décors, les planches et l'allure des familles ; il refuse alors d'écrire dans un dossier suivi par git.

## Les critères

<a id="t1"></a>

### T1. Lisible à l'échelle du jeu

Une image se juge **dans l'aperçu**, pas à sa taille d'origine. Un candidat garde un visage reconnaissable et une silhouette nette en 32×64 et 15 couleurs ; dans une famille (`families`), les cinq personnes se distinguent l'une de l'autre avec 15 couleurs pour elles cinq, et le haut du portrait (tête et épaules) suffit à les reconnaître dans la rangée ; un portrait se lit aussi bien retourné, car la famille de droite est montrée en miroir ; le logo se lit en 119×66 ; l'enseigne en 32×8.

- Bien : un personnage aux formes simples, de grands aplats, un fort contraste visage/fond.
- Mal : une photo de groupe réduite à 32×64 (une tache), cinq photos à fonds différents qui se disputent 15 couleurs, un mot sur un tee-shirt qui se lira à l'envers, un logo à lettres fines qui disparaissent.

Le logo est la face de la pièce qui tourne au titre : ses pixels sombres (`#` dans une grille) peignent **la face bleue de la pièce**. Dessinez un ovale plein derrière les lettres, comme le logo de Fraud ; sans lui, la pièce perd sa face et des morceaux d'image s'affichent dans les coins de l'écran (essai en jeu du 2026-11-29).

<a id="t2"></a>

### T2. Des droits qui tiennent debout

Chaque fichier doit pouvoir être publié. La clé `credits` est facultative, mais un fichier d'un thème proposé dont l'origine n'est pas claire appelle un crédit. Un crédit doit être plausible : une licence libre pour une chanson du commerce ou un personnage connu ne l'est pas.

- Bien : `{"author": "Claude", "licence": "CC-BY-SA-4.0", "source": "dessiné pour l'édition", "made": "agent"}`.
- Mal : une musique de film créditée `CC0`, une photo trouvée en ligne sans source.

<a id="t3"></a>

### T3. Rien du jeu d'origine sans exception déclarée

Un fichier tiré ou retouché du jeu d'origine (décor, planche, son) n'entre qu'avec un crédit `"made": "jeu d'origine"` qui le dit, et la relecture juge si l'exception se justifie. Le décor `themes/fraud/screens/studio.png` en est l'exemple.

- Bien : un décor redessiné, ou un décor retouché crédité `jeu d'origine`.
- Mal : un décor extrait par `extract` et à peine modifié, sans crédit.

<a id="t4"></a>

### T4. Des couleurs qui laissent lire

Les couleurs qui portent du texte (questions, réponses, tableau, menus) gardent un contraste franc avec leur fond. Vérifiez dans l'aperçu avec la ROM, puis en jeu.

- Bien : texte clair sur fond sombre, ou l'inverse.
- Mal : jaune sur blanc, rouge sur violet.

<a id="t5"></a>

### T5. Une musique qui joue bien

Le générateur répartit les voix d'un MIDI sur les instruments de la chanson, de la plus haute à la plus basse, et ignore les percussions. La mélodie est donc la voix la plus haute, et rien d'important ne repose sur la batterie. Une chanson qui tourne en boucle retombe sur ses pieds.

- Bien : une mélodie claire en voix haute, un accompagnement simple, une boucle sans à-coup.
- Mal : une mélodie cachée sous un accompagnement plus aigu, un morceau qui ne vit que par sa batterie.

<a id="t6"></a>

### T6. Un thème cohérent

La langue du thème (`language`), de ses banques et de ses textes est la même ; les noms de familles, le logo, l'enseigne, la musique et les questions racontent la même chose.

- Bien : une édition bretonne avec des banques bretonnes, des noms de familles bretons et un air traditionnel.
- Mal : un thème `en` avec des textes d'interface en français.

## Crédits

La clé `credits` de `theme.json` associe à un fichier nommé par le thème :

| Champ | Contenu |
|---|---|
| `author` | qui l'a fait |
| `licence` | un identifiant SPDX (`CC-BY-SA-4.0`, `CC0-1.0`…) ou un texte court |
| `source` | d'où il vient ; le nom du modèle s'il a été généré |
| `made` | `personne`, `photo`, `agent`, `modèle`, `domaine public`, `jeu d'origine` |

Les crédits sont facultatifs. `check` vérifie seulement leur forme, et refuse un crédit pour un fichier que le thème ne nomme pas.

## Licence

`theme.json` et les textes d'un thème de ce dépôt sont publiés sous licence [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr) ; chaque fichier l'est sous la licence que donne son crédit. Le code du dépôt reste sous licence MIT.

## Proposer un thème

- **Un thème du collectif** : ajoutez `themes/<nom>/` par pull request.
- **Un thème publié ailleurs** : ajoutez une ligne au tableau « Thèmes publiés ailleurs » du README, avec l'adresse de votre dépôt et le commit à relire.

Dans les deux cas, le pipeline lance `check` (pour un thème du dépôt) et le mainteneur fait relire le thème sur les critères ci-dessus. Chaque défaut bloquant devient un commentaire de ligne qui cite son critère ; la pull request se fusionne quand ils sont résolus.
