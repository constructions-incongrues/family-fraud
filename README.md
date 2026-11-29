# Family Fraud

Un générateur qui transforme votre propre copie du jeu Super Nintendo *Family Feud* (1993, version USA) en une version personnalisée : questions, textes, noms des familles, images, couleurs, musiques, sons et réglages. Tout se décrit dans un dossier de fichiers ordinaires (JSON, PNG, MIDI, WAV), le « thème ».

Le dépôt contient aussi un premier thème, `themes/fraud/`, en français.

**Le jeu n'est pas fourni et ne doit pas l'être.** Le jeu et sa marque appartiennent à des tiers. Vous apportez votre propre fichier ; ne publiez ni la ROM d'origine, ni une ROM fabriquée, ni un dossier extrait du jeu.

## Ce qu'il faut

- [uv](https://docs.astral.sh/uv/), qui installe Python 3.12 ou plus et la seule dépendance du générateur, pydantic, aux versions du verrou `uv.lock`.
- Votre copie du jeu : 512 Ko, SHA-1 `3f20c2c8749ccee3a53732b41ae026bf3aaa2158`. Vous pouvez la ranger dans `rom/` : git ignore tout fichier `.sfc`.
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

Le plus simple est de copier `themes/fraud/` et de choisir d'autres banques de questions (voir plus bas). Son `theme.json` commence par `"$schema": "../../theme.schema.json"` : un éditeur qui lit les schémas JSON (VS Code, par exemple) signale alors une clé inconnue ou une valeur hors limites pendant la frappe. Gardez cette ligne, en ajustant le chemin si votre thème est ailleurs.

Pour vérifier un thème sans fabriquer de jeu ni avoir la ROM sous la main :

```bash
uv run --locked generator/familyfraud.py check themes/mon-theme
```

Chaque problème sort sur une ligne qui nomme le fichier et la clé : une clé inconnue, une valeur hors limites, un fichier introuvable, un budget dépassé (49 lettres de noms de familles, place des sons, MIDI illisible).

Pour voir ce que le jeu fera de vos images avant de fabriquer :

```bash
uv run --locked generator/familyfraud.py preview themes/mon-theme /tmp/apercu
```

Sans la ROM, l'aperçu montre les candidats réduits à 32×64 en 15 couleurs, les familles du thème, le logo et l'enseigne. Avec la ROM en troisième argument, il ajoute les décors, les planches et l'allure des familles, et refuse d'écrire dans un dossier suivi par git.

Un thème peut dire d'où vient chacun de ses fichiers avec la clé facultative `credits` (auteur, licence, source, et comment il a été fait). Le [guide de curation des thèmes](themes/GUIDE.md) décrit les crédits et les critères d'un thème réussi et publiable. Avec Claude Code, la skill `theme-curation` du dépôt aide à créer un thème à partir d'une idée, à le relire et à l'essayer en jeu.

`theme.json` et les textes d'un thème de ce dépôt sont sous licence CC BY-SA 4.0 ; chaque fichier, sous la licence que donne son crédit.

### Thèmes publiés ailleurs

Les thèmes du collectif vivent dans `themes/`. Les autres restent dans leur dépôt ; ils sont listés ici, chacun au commit relu. Pour en ajouter un, ouvrez une pull request qui ajoute une ligne ; un thème qui change de commit repasse en relecture.

| Thème | Dépôt | Commit | Langue | Licence |
|---|---|---|---|---|
| — | — | — | — | — |

## Les banques de questions

Les questions ne sont pas écrites dans les thèmes mais dans des **banques**, une par fichier, rangées par langue : `banks/fr/`, `banks/en/`. Un thème déclare sa langue et choisit ses banques :

```json
"language": "fr",
"questions": {"banks": ["banks/fr/family-fraud.json", "banks/fr/une-autre.json"]}
```

Le générateur réunit leurs questions dans l'ordre donné, retire une question déjà vue, et garde les 1 536 premières pour les manches principales et les 512 premières pour le Fast Money. Sans question de Fast Money, le Fast Money reprend les manches principales. Un chemin se cherche d'abord à côté de `theme.json`, puis à la racine du dépôt.

Une banque ressemble à ceci :

```json
{
 "$schema": "../../bank.schema.json",
 "language": "fr",
 "title": "Cuisine",
 "authors": ["Votre nom"],
 "source": "sondage",
 "main": [{"q": "CITEZ UN FROMAGE QUI SENT FORT", "answers": [["MUNSTER", 45], ["MAROILLES", 25]]}],
 "fast_money": [{"q": "CITEZ UNE BOISSON CHAUDE", "answers": [["CAFE", 45], ["THE", 25], ["CHOCOLAT", 12], ["TISANE/INFUSION", 10], ["LAIT", 5], ["SOUPE", 3]]}]
}
```

`source` dit d'où viennent les points : `sondage` si vous avez vraiment posé les questions à des gens, `inventé` sinon.

**Les règles d'une banque**, vérifiées par `check` et par le pipeline :

- **Réponses en capitales, lettres, chiffres et espaces seulement.** Les joueurs tapent leur réponse sur une grille sans ponctuation, et une réponse qui contient une minuscule devient introuvable (essai en jeu). Les accents des réponses sont retirés.
- **Une réponse acceptée sous plusieurs formes s'écrit avec `/`** : `BANANE/BANANES`, `BUS/AUTOBUS`.
- **Au moins 6 réponses par question de Fast Money** : au Fast Money, une saisie non prévue rapporte zéro.
- **Questions en français** : capitales, accents É È Ê À Ç Ù Â Î Ô Û, et la ponctuation `, . ' " ? & ! $ -`. Les signes `# ( ) + / ; = [ ] ^` sont pris par les accents.
- **Questions en anglais** : pas d'accents, mais toute la ponctuation ci-dessus.
- **Rien de tiré du jeu d'origine.**

Pour vérifier une banque sans la ROM :

```bash
uv run --locked generator/familyfraud.py check banks/fr/ma-banque.json
```

Pour proposer une banque, ou modifier une banque existante (elles sont communes) : ajoutez ou changez le fichier dans `banks/<langue>/` et ouvrez une pull request. Le pipeline vérifie chaque banque du dépôt ; une banque fautive bloque la fusion, avec un message qui nomme le fichier et la question. Le mainteneur fait ensuite relire la banque sur les critères de jouabilité du [guide de curation](banks/GUIDE.md) : chaque défaut devient un commentaire sur la ligne en cause, et la pull request se fusionne quand ils sont résolus.

Avec Claude Code, la skill `bank-curation` du dépôt aide à écrire des questions (elle propose questions et réponses, vous donnez les points) et à relire une banque ou une pull request.

Les banques sont publiées sous licence CC BY-SA 4.0 (`banks/LICENSE`), le code sous licence MIT : proposer une banque, c'est accepter de la publier sous cette licence.

## Vos familles

Le joueur choisit sa famille parmi quatre, avec Select, sur l'écran où il tape son nom. Un thème peut remplacer une à quatre de ces familles par les siennes, avec la clé `families` :

```json
"families": [
  ["mamie.png", "papy.png", "tonton.png", "tata.png", "cousin.png"]
]
```

Chaque famille compte cinq portraits, un par personne, de gauche à droite. La première famille du thème remplace celle que Select propose d'abord, la deuxième la suivante, et ainsi de suite ; les familles que le thème ne donne pas restent celles du jeu. Chaque portrait sert partout où la personne apparaît : dans la rangée de la famille (saisie du nom, plateau, écrans de score) et comme candidat au face-à-face, réduit à 32×64.

Ce qu'il faut savoir :

- **Les cinq personnes d'une famille partagent 15 couleurs.** Un fond uni, un cadrage en buste et des aplats passent mieux qu'une photo chargée. `preview` montre chaque famille telle que le jeu la dessinera.
- **Dans la rangée, une personne n'est montrée que du haut**, sur 32 ou 48 lignes selon sa place : elle se tient derrière le pupitre, qui cache le reste. `preview` écrit pour chaque famille sa rangée (`family-N-line-up.png`) et ses candidats (`family-N-face-off.png`).
- **La famille de droite est montrée en miroir**, comme dans le jeu d'origine : rangée inversée, portraits retournés, et candidat de droite retourné au face-à-face. Évitez le texte sur les portraits.
- **Les familles ne bougent pas.** Les gestes du jeu (applaudir quand la famille gagne la manche, le buzzer) montrent la personne immobile.
- **La place est comptée.** Si des portraits trop détaillés ne tiennent pas dans la place du jeu, `build` s'arrête en nommant la famille et le portrait le plus lourd. Des aplats de couleur prennent peu de place ; une trame ou le grain d'une photo en prennent beaucoup.
- **Pas avec `contestants`**, ni avec une planche `tiles` de la famille remplacée (`lineup_3`, `lineup_1`, `lineup_2`, `lineup_4` pour les familles 1 à 4) : `families` dessine déjà ces personnes.

## Les couleurs des familles

Avec le réglage `"settings": {"family_colours": "name"}`, chaque famille prend des couleurs tirées de son nom, à chaque partie : la peau d'un côté, les cheveux et les vestes de l'autre. Le tirage est libre (une peau verte est permise) ; un même nom donne toujours la même allure, d'une partie à l'autre. Le jeu calcule ces couleurs lui-même, à partir du nom tapé ; sans le réglage, rien ne change.

Pour voir l'allure d'un nom avant de jouer :

```bash
uv run --locked generator/familyfraud.py look DUPONT "Family Feud (USA).sfc" dupont.png
```

L'image montre les planches de la première famille dans les couleurs que le jeu donnera à « DUPONT ».

Contre l'ordinateur, les deux familles partagent une même rangée de couleurs : au face-à-face, les deux candidats portent celles de la dernière famille qui a eu la main. À deux joueurs, chaque famille a les siennes, partout. Si le thème dessine ses propres candidats (`contestants`), la famille 2 d'une partie à deux joueurs garde ses couleurs d'origine. Les familles du thème gardent toujours les couleurs de leurs portraits ; si le thème donne au moins deux familles, la famille 2 d'une partie à deux joueurs garde aussi ses couleurs d'origine.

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

Le code et le thème Family Fraud sont sous licence MIT (voir `LICENSE`), © Constructions Incongrues. Les banques de questions (`banks/`) sont sous licence CC BY-SA 4.0 (voir `banks/LICENSE`). Les thèmes de `themes/` le sont aussi pour `theme.json` et leurs textes ; chaque fichier, sous la licence de son crédit. Cette licence ne couvre ni le jeu d'origine ni ce qui en est tiré, dont le décor `themes/fraud/screens/studio.png`.

## Limites connues

- Les accents passent dans les questions françaises (É È Ê À Ç Ù Â Î Ô Û), pas dans les réponses ni dans les menus.
- Les règles des réponses viennent d'essais en jeu limités à la manche Bullseye ; on ne sait pas encore si le jeu tire ses questions au hasard ou dans l'ordre.
- La place est celle du jeu d'origine : les décors n'acceptent presque aucune forme nouvelle, les sons ont moins de 1 Ko de marge.
- Non réglables : les montants de la manche Bullseye, les minuteurs du Fast Money, les percussions d'un MIDI quelconque.
- Le générateur a été écrit vite et n'a été essayé que sur une seule machine et un seul émulateur.
