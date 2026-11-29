---
name: bank-curation
description: "Family Fraud : écrire, relire ou accueillir une banque de questions (banks/<langue>/*.json). À utiliser quand on veut rédiger des questions pour une banque, relire une banque sur ses critères de jouabilité, ou relire une pull request qui touche banks/ par son numéro."
allowed-tools:
  - Read
  - Glob
  - Grep
  - Edit(banks/**)
  - Bash(uv run --locked generator/familyfraud.py check:*)
  - Bash(uv run --locked generator/familyfraud.py similar:*)
  - Bash(gh repo view:*)
  - Bash(gh pr view:*)
  - Bash(gh pr diff:*)
  - Bash(gh pr comment:*)
  - Bash(gh api repos/*/pulls/*/comments:*)
  - Bash(git fetch origin pull/*)
  - Bash(git show:*)
compatibility: Dans le dépôt family-fraud seulement (renvoie à banks/GUIDE.md et au générateur). Demande uv et gh ; la comparaison au jeu d'origine demande le jeu extrait dans themes/original.
license: MIT
---

# Curation des banques de questions

Les critères de jouabilité sont dans [`banks/GUIDE.md`](../../../banks/GUIDE.md), numérotés C1 à C7. **Lis le guide avant chaque geste** et cite ses critères par leur numéro ; ne les recopie pas ici, ne les invente pas.

**Chaque critère cité est un lien vers sa règle** : dans la conversation, `[C2](banks/GUIDE.md#c2)` ; sur GitHub (commentaires de pull request), `[C2](https://github.com/<dépôt>/blob/main/banks/GUIDE.md#c2)`, où `<dépôt>` vient de `gh repo view`. Chaque critère du guide porte une ancre `c1` à `c7`. Les règles mécaniques (capitales, caractères, six réponses au Fast Money, forme du fichier) appartiennent à `check` :

```bash
uv run --locked generator/familyfraud.py check banks/<langue>/<nom>.json
```

Tu juges la **jouabilité**, jamais le ton : chaque banque a le sien.

Trois gestes. Demande lequel si la demande ne le dit pas.

## Écrire

1. Demande la banque visée (existante ou nouvelle, sa langue) et le thème ou l'angle du lot, si la personne ne l'a pas dit.
2. Propose un lot (10 par défaut) sous forme de tableau : numéro, question, réponses candidates avec leurs variantes (`VOITURE/AUTO`), **sans points**. Chaque question respecte C1 à C5 ; pour le Fast Money, au moins six réponses.
3. **Fais valider question par question**, avec l'outil de question quand il existe : garder, écarter, ou corriger en texte libre. Un tableau entier à valider d'un coup se lit mal.
   **Les points sont décidés par la personne.** Elle les donne question par question (« 3 : 40 25 15 10 10 »), ou écarte une question. Si elle te demande de les proposer, propose-les (C4 respecté) et attends qu'elle les valide ou les corrige. N'écris jamais un point qu'elle n'a pas donné ou validé.
4. N'écris dans la banque que les questions dont les points sont donnés ou validés, dans l'ordre des points décroissants. Une nouvelle banque porte `"$schema"`, `language`, `title`, `authors`, `source` (`inventé` si la personne invente les points, `sondage` si elle les tient d'un vrai sondage).
5. Ajoute `"Claude"` à `authors` s'il n'y est pas déjà, puisque tu as rédigé des questions.
6. Lance `check` sur la banque et corrige ce qu'il refuse avant de rendre la main.

## Relire

1. Lance `check` sur la banque. S'il échoue, rapporte ses messages et arrête-toi là.
2. Passe chaque question sur C1 à C7. Pour chaque défaut : la question, le critère en lien (`[C2](banks/GUIDE.md#c2)`), ce qui ne va pas, une correction proposée.
3. **Jeu d'origine (C5)** : traduis chaque question en deux à quatre mots anglais clés (sans NAME ni SOMETHING) et lance `uv run --locked generator/familyfraud.py similar MOT MOT…`. Une question du jeu qui partage tous tes mots, sans autre mot autour, est une reprise probable : examine-la. Ne cite **que la question de la banque**, jamais le texte du jeu d'origine, nulle part : ni dans la conversation, ni dans un fichier, ni dans un commentaire. Si la commande dit que le jeu n'est pas extrait, dis que C5 n'a pas pu être vérifié contre le jeu.
4. **Doublons de sens (C6)** : compare aux questions des autres banques de `banks/` et signale les questions proches, comme conseil.
5. Rends la liste, défauts bloquants (C1 à C5) d'abord, conseils (C6, C7) ensuite. Ne modifie la banque que si la personne le demande.

## Accueillir une pull request

Entrée : un numéro de pull request.

1. Lis la pull request et les banques qu'elle touche :
   ```bash
   gh repo view --json nameWithOwner -q .nameWithOwner
   gh pr view <n> --json headRefOid,files,author
   gh pr diff <n>
   git fetch origin pull/<n>/head
   git show FETCH_HEAD:banks/<langue>/<nom>.json
   ```
   Ne relis que les questions ajoutées ou modifiées par la pull request.
2. Relis-les comme au geste « Relire » (C1 à C7, C5 contre le jeu d'origine si ta machine l'a).
3. Pour **chaque défaut bloquant (C1 à C5)**, publie un commentaire attaché à la ligne `"q"` de la question, dans la version de la pull request :
   ```bash
   gh api repos/<dépôt>/pulls/<n>/comments \
     -f commit_id=<headRefOid> -f path=banks/<langue>/<nom>.json \
     -F line=<ligne> -f side=RIGHT \
     -f body="[C2](https://github.com/<dépôt>/blob/main/banks/GUIDE.md#c2) : <ce qui ne va pas>. Proposition : <correction>."
   ```
   Chaque commentaire ouvre un fil ; le ruleset de `main` empêche la fusion tant qu'un fil reste ouvert.
4. Rassemble les **conseils (C6, C7)** et le résumé dans **un seul** commentaire général, qui n'ouvre pas de fil :
   ```bash
   gh pr comment <n> --body "<résumé : nombre de questions relues, défauts bloquants publiés, conseils ; chaque critère en lien>"
   ```
   S'il n'y a aucun défaut, ce commentaire le dit.
5. **N'approuve jamais une pull request** et ne demande pas de changements par une revue : `gh pr review` est refusé à l'agent (ADR-0022), et tu n'en as pas besoin.
6. Montre à la personne ce que tu vas publier **avant** de le publier, et attends son accord : ces commentaires paraissent sous son compte (ADR-0026).
