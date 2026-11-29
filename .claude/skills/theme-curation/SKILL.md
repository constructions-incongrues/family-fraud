---
name: theme-curation
description: "Family Fraud : créer, relire, essayer en jeu ou accueillir un thème (themes/<nom>/theme.json). À utiliser quand on veut faire un thème à partir d'une idée, juger un thème sur ses critères, le vérifier dans l'émulateur, ou relire une pull request qui ajoute un thème ou une ligne au tableau des thèmes publiés ailleurs."
allowed-tools:
  - Read
  - Glob
  - Grep
  - Edit(themes/**)
  - Edit(banks/**)
  - Bash(uv run --locked generator/familyfraud.py check:*)
  - Bash(uv run --locked generator/familyfraud.py preview:*)
  - Bash(uv run --locked generator/familyfraud.py build:*)
  - Bash(uv run --locked generator/familyfraud.py look:*)
  - Bash(uv run --locked generator/familyfraud.py similar:*)
  - Bash(uv run --locked generator/ffstate.py edit:*)
  - Bash(uv run --locked generator/ffstate.py keys:*)
  - Bash(cp rom/states/*)
  - Bash(gh repo view:*)
  - Bash(gh pr view:*)
  - Bash(gh pr diff:*)
  - Bash(gh pr comment:*)
  - Bash(gh api repos/*/pulls/*/comments:*)
  - Bash(git fetch origin pull/*)
  - Bash(git show:*)
  - Bash(git clone:*)
  - Bash(git -C build/*)
compatibility: Dans le dépôt family-fraud seulement (renvoie à themes/GUIDE.md et au générateur). Demande uv et gh ; l'essai en jeu demande la ROM et l'émulateur ares.
license: MIT
---

# Curation des thèmes

Les critères sont dans [`themes/GUIDE.md`](../../../themes/GUIDE.md), T1 à T6, chacun avec une ancre (`#t1`…). **Lis le guide avant chaque geste.** Cite un critère par un lien : dans la conversation `[T1](themes/GUIDE.md#t1)`, sur GitHub `[T1](https://github.com/<dépôt>/blob/main/themes/GUIDE.md#t1)`. Les règles mécaniques appartiennent à `check`, les questions à la skill `bank-curation` et à [`banks/GUIDE.md`](../../../banks/GUIDE.md).

```bash
uv run --locked generator/familyfraud.py check themes/<nom>
uv run --locked generator/familyfraud.py preview themes/<nom> <dossier hors du dépôt> [rom/Family\ Feud\ \(USA\).sfc]
```

**La ROM ne quitte jamais la machine** : ni la ROM, ni une ROM fabriquée, ni une sauvegarde, ni un aperçu fait avec la ROM n'entrent dans le dépôt, une pull request ou un commentaire. Les sorties vont dans `build/` (ignoré) ou hors du dépôt.

Quatre gestes. Demande lequel si la demande ne le dit pas.

## Créer

1. Pars d'une intention (« un thème pour l'anniversaire de Paul »). Demande la langue et le nom du dossier si besoin.
2. Propose un **plan** élément par élément : banques (existantes, ou à écrire avec `bank-curation`), huit noms de familles (49 lettres en tout), logo et enseigne en **grilles de caractères** (`logo.txt` : `. o + #`, 119×66, où `#` peint la face bleue de la pièce : **un ovale plein derrière les lettres**, sinon la pièce perd sa face et des tuiles parasites s'affichent ; `o` les lettres ; `sign.txt` : `. # +`, 32×8), musique (mélodie en notes `C4 D4 E4:2 R`, ou MIDI), candidats, réglages (`answer_seconds`, options, `family_colours`).
3. **Fais valider chaque élément**, un par un, avec l'outil de question quand il existe : garder, écarter, corriger. N'écris qu'un élément validé.
4. Ce que tu dessines ou composes est crédité `"made": "agent"`, `"author": "Claude"`. Une image d'un modèle externe ne s'utilise qu'après accord sur la dépendance (ADR-0020), créditée `"made": "modèle"` avec le modèle dans `source`. Un air connu se crédite `"made": "domaine public"` seulement s'il l'est.
5. Écris `themes/<nom>/theme.json` (avec `"$schema": "../../theme.schema.json"`), lance `check`, puis `preview`, et montre l'aperçu.

## Relire

1. `check` ; s'il échoue, rapporte et arrête-toi.
2. `preview` sans la ROM, et avec si la machine l'a. Regarde les images.
3. Passe T1 à T6. Pour chaque défaut : le fichier ou la clé, le critère en lien, ce qui ne va pas, une correction. Joins l'aperçu quand il montre le défaut (T1, T4).
4. Les questions des banques du thème se relisent avec `bank-curation`.

## Essayer en jeu

Il faut la ROM et l'émulateur ares. Sans eux, dis-le et arrête-toi.

1. Fabrique la ROM dans `build/` : `uv run --locked generator/familyfraud.py build themes/<nom> rom/Family\ Feud\ \(USA\).sfc build/<nom>.sfc`.
2. **Sauvegardes de référence** : elles sont dans `rom/states/` (ignoré par git), une par moment, prises sur un jeu fabriqué. **Une sauvegarde garde ce qui était déjà dessiné et chargé quand on l'a prise** (images à l'écran, texte de la question en cours) : juge le thème seulement après que le jeu a redessiné, à la question ou à l'écran suivants. Les scores, la famille qui a la main et le nombre de familles, eux, valent pour n'importe quel thème :

   | Fichier | Moment |
   |---|---|
   | `noms-1.bs` | écran des noms, famille 1, contre l'ordinateur |
   | `face-a-face.bs` | face-à-face contre l'ordinateur ; le plateau suit quand une famille gagne la main |
   | `fast-money.bs` | Fast Money, famille 1 |
   | `deux-noms-2.bs` | écran des noms de la famille 2, partie à deux |
   | `deux-face-a-face.bs` | face-à-face, partie à deux |
   | `deux-plateau.bs` | famille 2 au plateau (choix jouer ou passer), partie à deux |
   | `deux-fast-money.bs` | Fast Money de la famille 2, partie à deux |

   Si une sauvegarde manque, prends-la en jouant (**Tools → Save State**) et range-la là ; `ffstate.py` dit ce qu'elle contient (`uv run --locked python -c "import sys; sys.path.insert(0,'generator'); import ffstate as T; print(T.read(open('rom/states/x.bs','rb').read()))"`).

   Copie celle du moment voulu à côté de la ROM fabriquée, sous le nom d'un emplacement d'ares (`build/<nom>.bs1` … `.bs9`), puis charge-la par le menu **Tools → Load State**.
3. **Sauter d'un écran à l'autre** au lieu de jouer : `uv run --locked generator/ffstate.py edit ENTRÉE SORTIE score1=310 time=99 control=2` (scores, secondes pour répondre, famille qui a la main). Le jeu se gagne au bout d'un nombre fixe de manches, pas à 300 points.
4. **Touches d'ares** (disposition AZERTY, noms des touches tels que macOS les envoie) : manette 1, croix `i k j l`, A `z`, B `q`, Start `Return` ; manette 2, croix `h n b c`, A `s`, B `f`, Start `space`. Pour taper une réponse, prends la suite de `uv run --locked generator/ffstate.py keys MOT [2]` (une touche par ligne, Start à la fin) au lieu de la calculer. Laisse au moins 0,4 s entre deux touches ; une touche peut se perdre, vérifie la saisie avant Start. Si le compteur risque de tomber, rends du temps à la sauvegarde (`ffstate.py edit … time=99`).
5. Pour chaque écran, prends une capture et, si besoin, une sauvegarde (**Tools → Save State**), et compare à l'attendu : images à l'aperçu, couleurs des familles à `look` (`ffstate.py` lit les couleurs d'une sauvegarde), textes et musique à l'oreille et à l'œil.
6. Rapporte écran par écran ce qui s'écarte de l'attendu, avec les captures (jamais publiées).

## Accueillir une pull request

Entrée : un numéro de pull request.

1. Lis-la : `gh pr view <n> --json headRefOid,files,author`, `gh pr diff <n>`, `git fetch origin pull/<n>/head`.
   - Un thème du dépôt : relis `themes/<nom>/` à cette version (`git show FETCH_HEAD:…`).
   - Une ligne ajoutée au tableau « Thèmes publiés ailleurs » du README : clone le dépôt indiqué dans `build/`, place-toi au commit de la ligne, et relis le thème là ; refuse une ligne sans commit.
2. Relis comme au geste « Relire » (et essaie en jeu si la personne le demande et que la machine a la ROM).
3. Pour **chaque défaut** (T1 à T6), un commentaire attaché à la ligne en cause de `theme.json` (ou à la ligne du tableau), qui cite le critère en lien :
   ```bash
   gh api repos/<dépôt>/pulls/<n>/comments -f commit_id=<headRefOid> -f path=<fichier> -F line=<ligne> -f side=RIGHT \
     -f body="[T2](https://github.com/<dépôt>/blob/main/themes/GUIDE.md#t2) : <ce qui ne va pas>. Proposition : <correction>."
   ```
4. Un seul commentaire général (`gh pr comment`) pour le résumé.
5. **N'approuve jamais**, et montre à la personne ce que tu vas publier avant de le publier : ces commentaires paraissent sous son compte (ADR-0026).
