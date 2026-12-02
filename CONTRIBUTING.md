# Contribuer à Family Fraud

Ce guide s'adresse à qui modifie le générateur, ses tests ou l'outillage du dépôt. Pour écrire un thème ou une banque de questions, le [README](README.md) suffit.

## Installer

Il faut [uv](https://docs.astral.sh/uv/), comme pour fabriquer un jeu, et [mise](https://mise.jdx.dev), qui installe les outils de contrôle aux versions et empreintes fixées dans `mise.toml` et `mise.lock` :

```bash
mise install --locked
```

Les hooks git du dépôt vérifient chaque commit avant qu'il existe : format du message, et absence de secret (gitleaks). Ils ne s'activent pas au clonage ; une fois par clone :

```bash
git config core.hooksPath .githooks
```

## Écrire un commit

Un message de commit suit [Conventional Commits](https://www.conventionalcommits.org/fr/), en français, avec la portée `generator` (le code qui fabrique une ROM), `theme` (l'édition Family Fraud) ou aucune : `feat(generator): accents dans les réponses`.

Le code et ses commentaires sont en anglais ; la documentation et les messages de commit, en français, écrits en français dès le premier jet ([ADR-0002](docs/adr/engineering/ADR-0002-localization.md)). Les mots du dépôt sont dans le [glossaire](docs/glossary.md) : le pipeline refuse un texte qui emploie une forme que le glossaire écarte.

## Tester

Les tests n'ont pas besoin du jeu : ils travaillent sur des données fabriquées pour eux. uv installe aussi pytest et coverage :

```bash
uv run --locked coverage run -m pytest && uv run --locked coverage report
```

Avec votre copie du jeu, `selftest` vérifie l'aller-retour complet : il extrait le jeu, le refabrique et compare. Les questions, textes, musiques, sons, décors, images et couleurs doivent revenir identiques.

```bash
uv run --locked generator/familyfraud.py selftest "Family Feud (USA).sfc"
```

## Publier une version

Les versions sont faites par release-please, à partir des messages de commit : après chaque fusion sur `main`, il tient à jour une pull request de version (numéro et `CHANGELOG.md`). La fusionner publie la version sur GitHub. Une version n'est finie qu'avec ses nouveautés : quelques lignes pour qui écrit des thèmes, ajoutées en tête de la version publiée (`gh release edit`). Elle ne porte jamais de ROM, ni rien d'extrait du jeu.

## Travailler avec Claude Code

Le dépôt déclare ses plugins dans `.claude/settings.json`, depuis son propre catalogue `marketplace/`, chacun fixé à un commit : superpowers et arc42-toolkit. Claude Code ne les installe pas seul ; une fois par plugin, après avoir accepté de faire confiance au dossier :

```bash
claude plugin install superpowers@family-fraud-tools --scope project
```

```bash
claude plugin install arc42-toolkit@family-fraud-tools --scope project
```

## Où sont les décisions

- `AGENTS.md` résume les conventions décidées, pour les agents comme pour les personnes.
- `docs/adr/engineering/` : les conventions proposées par ontrack-engineering et leur arbitrage, en anglais, la langue dans laquelle elles arrivent.
- `docs/adr/local/` : les décisions propres au dépôt (banques de questions, code ajouté au jeu, portraits des familles…).
- `docs/architecture/` : l'architecture, en arc42.
- `docs/glossary.md` : le vocabulaire, vérifié par Vale.
