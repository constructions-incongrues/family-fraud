# Family Fraud

Un générateur qui transforme votre propre copie du jeu Super Nintendo *Family Feud* (1993, version USA) en une version personnalisée : questions, textes, noms des familles, images, couleurs, musiques, sons et réglages. Tout se décrit dans un dossier de fichiers ordinaires (JSON, PNG, MIDI, WAV), le « thème ».

Le dépôt contient aussi un premier thème, `themes/fraud/`, en français.

**Le jeu n'est pas fourni et ne doit pas l'être.** Le jeu et sa marque appartiennent à des tiers. Vous apportez votre propre fichier ; ne publiez ni la ROM d'origine, ni une ROM fabriquée, ni un dossier extrait du jeu.

## Ce qu'il faut

- [uv](https://docs.astral.sh/uv/), qui installe Python 3.12 ou plus et la seule dépendance du générateur, pydantic, aux versions du verrou `uv.lock`.
- Votre copie du jeu : 512 Ko, SHA-1 `3f20c2c8749ccee3a53732b41ae026bf3aaa2158`.
- Un émulateur. Seul [ares](https://ares-emu.net) a été essayé.

## Fabriquer un jeu

```bash
uv run --locked generator/familyfraud.py build themes/fraud "Family Feud (USA).sfc" build/family-fraud.sfc
```

Le décor du studio du thème (`themes/fraud/screens/studio.png`) est celui du jeu d'origine, retouché pour porter l'enseigne FRAUD.

## Partir du jeu d'origine

```bash
uv run --locked generator/familyfraud.py extract "Family Feud (USA).sfc" themes/original
```

Cette commande écrit tout le contenu du jeu en fichiers modifiables : questions, textes, couleurs, décors, planches d'images, musiques en MIDI, sons en WAV. Copiez ce qui vous intéresse dans votre propre thème et modifiez-le. Ce dossier contient les textes et les images du jeu : gardez-le pour vous.

## Écrire un thème

Un thème est un dossier avec un fichier `theme.json`. Toutes les clés sont facultatives ; ce qui n'est pas précisé reste comme dans le jeu d'origine. La liste complète des clés s'affiche en lançant l'outil sans argument :

```bash
uv run --locked generator/familyfraud.py
```

Le plus simple est de copier `themes/fraud/` et de changer les questions. Son `theme.json` commence par `"$schema": "../../theme.schema.json"` : un éditeur qui lit les schémas JSON (VS Code, par exemple) signale alors une clé inconnue ou une valeur hors limites pendant la frappe. Gardez cette ligne, en ajustant le chemin si votre thème est ailleurs.

Pour vérifier un thème sans fabriquer de jeu ni avoir la ROM sous la main :

```bash
uv run --locked generator/familyfraud.py check themes/mon-theme
```

Chaque problème sort sur une ligne qui nomme le fichier et la clé : une clé inconnue, une valeur hors limites, un fichier introuvable.

## Vérifier l'outil

```bash
uv run --locked generator/familyfraud.py selftest "Family Feud (USA).sfc"
```

Extrait le jeu, le refabrique et compare : les questions, textes, musiques, sons, décors, images et couleurs doivent revenir identiques.

## Contribuer

Travailler sur le dépôt demande aussi [mise](https://mise.jdx.dev), qui installe les outils de contrôle aux versions et empreintes fixées dans `mise.toml` et `mise.lock` :

```bash
mise install --locked
```

Les crochets git du dépôt vérifient chaque commit avant qu'il existe : format du message, et absence de secret (gitleaks). Ils ne s'activent pas au clonage ; une fois par clone :

```bash
git config core.hooksPath .githooks
```

Un message de commit suit [Conventional Commits](https://www.conventionalcommits.org/fr/), en français, avec la portée `generator` (le code qui fabrique une ROM), `theme` (l'édition Family Fraud) ou aucune : `feat(generator): accents dans les réponses`.

Les tests n'ont pas besoin du jeu : ils travaillent sur des données fabriquées pour eux. [uv](https://docs.astral.sh/uv/) installe aussi pytest et coverage :

```bash
uv run --locked coverage run -m pytest && uv run --locked coverage report
```

`selftest`, plus haut, reste la vérification de l'aller-retour complet sur le vrai jeu.

Les versions sont faites par release-please, à partir des messages de commit : après chaque fusion sur `main`, il tient à jour une pull request de version (numéro et `CHANGELOG.md`). La fusionner publie la version sur GitHub. Une version n'est finie qu'avec ses nouveautés : quelques lignes pour qui écrit des thèmes, ajoutées en tête de la version publiée (`gh release edit`). Elle ne porte jamais de ROM, ni rien d'extrait du jeu.

Avec Claude Code, le dépôt déclare ses plugins dans `.claude/settings.json`, depuis son propre catalogue `marketplace/`, chacun fixé à un commit : superpowers et arc42-toolkit. Claude Code ne les installe pas seul ; une fois par plugin, après avoir accepté de faire confiance au dossier :

```bash
claude plugin install superpowers@family-fraud-tools --scope project
```

```bash
claude plugin install arc42-toolkit@family-fraud-tools --scope project
```

Les conventions du dépôt sont décidées dans `docs/adr/engineering/` ; `AGENTS.md` en donne le résumé.

## Licence

Le code et le thème Family Fraud sont sous licence MIT (voir `LICENSE`), © Constructions Incongrues. Cette licence ne couvre ni le jeu d'origine ni ce qui en est tiré, dont le décor `themes/fraud/screens/studio.png`.

## Limites connues

- Les accents passent dans les questions (É È Ê À Ç Ù Â Î Ô Û), pas dans les réponses ni dans les menus.
- La place est celle du jeu d'origine : les décors n'acceptent presque aucune forme nouvelle, les sons ont moins de 1 Ko de marge.
- Non réglables : les montants de la manche Bullseye, les minuteurs du Fast Money, les percussions d'un MIDI quelconque.
- Le générateur a été écrit vite et n'a été essayé que sur une seule machine et un seul émulateur.
