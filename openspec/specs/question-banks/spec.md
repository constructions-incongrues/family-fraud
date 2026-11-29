# question-banks Specification

## Purpose
Tenir plusieurs banques de questions, par langue, partagées entre thèmes, et laisser chaque thème choisir lesquelles fusionner dans le jeu.

## Requirements

### Requirement: Format d'une banque
Une banque de questions SHALL être un fichier JSON rangé à `banks/<langue>/<nom>.json`, qui porte `language`, `title`, `authors` (au moins un nom), `source` (`sondage` ou `inventé`), et au moins une des deux listes `main` et `fast_money`. Chaque question SHALL avoir la forme `{"q": "...", "answers": [["RÉPONSE", points], ...]}` déjà utilisée par les thèmes, sans la clé `keep_case`.

#### Scenario: Banque complète acceptée
- **WHEN** une banque déclare `language`, `title`, `authors`, `source` et une liste `main` de questions valides
- **THEN** `check` l'accepte

#### Scenario: Clé inconnue refusée
- **WHEN** une banque contient une clé que le format ne connaît pas, ou une question porte `keep_case`
- **THEN** `check` la refuse et nomme le fichier et la clé

#### Scenario: Banque vide refusée
- **WHEN** une banque n'a ni `main` ni `fast_money`
- **THEN** `check` la refuse

### Requirement: Réponses en capitales
Le générateur SHALL écrire en capitales toutes les réponses venues d'une banque, quelle que soit la casse saisie, parce qu'une réponse contenant une minuscule devient introuvable au clavier (essai en jeu du 2026-11-29).

#### Scenario: Minuscules d'une banque mises en capitales
- **WHEN** une banque contient la réponse `Banane/bananes`
- **THEN** la ROM fabriquée contient `BANANE\BANANES`

### Requirement: Questions de Fast Money assez couvertes
Une question de la liste `fast_money` d'une banque SHALL avoir au moins 6 réponses, parce qu'au Fast Money une saisie non prévue rapporte zéro.

#### Scenario: Fast Money trop court refusé
- **WHEN** une question de `fast_money` a 5 réponses
- **THEN** `check` refuse la banque et nomme la question

### Requirement: Caractères affichables
Le texte d'une question et de ses réponses SHALL n'utiliser que des caractères que le jeu sait afficher dans la langue de la banque ; une réponse SHALL perdre ses accents.

#### Scenario: Caractère impossible refusé
- **WHEN** une question d'une banque `fr` contient `Ñ`
- **THEN** `check` refuse la banque et nomme le caractère et la question

### Requirement: Vérifier une banque sans la ROM
`familyfraud.py check` SHALL accepter le chemin d'une banque aussi bien que celui d'un thème, et la valider sans la ROM. Le pipeline SHALL valider chaque fichier de `banks/` à chaque pull request.

#### Scenario: Banque fautive bloquée par le pipeline
- **WHEN** une pull request ajoute une banque dont une question de Fast Money n'a que 3 réponses
- **THEN** le contrôle `test` échoue et le message nomme le fichier et la question

### Requirement: Choix des banques par le thème
Un thème SHALL pouvoir écrire `"questions": {"banks": ["banks/fr/a.json", "banks/fr/b.json"]}`, avec des chemins relatifs au dépôt ou au dossier du thème. Le générateur SHALL réunir les listes `main` des banques dans l'ordre donné, puis leurs listes `fast_money`, retirer une question dont le texte apparaît déjà, et garder les 1 536 premières questions principales et les 512 premières de Fast Money.

#### Scenario: Deux banques fusionnées dans l'ordre
- **WHEN** le thème nomme la banque A (3 questions principales) puis la banque B (2 questions principales)
- **THEN** la série principale de la ROM commence par les 3 questions de A puis les 2 de B

#### Scenario: Doublon retiré
- **WHEN** deux banques choisies contiennent la même question `CITEZ UN FRUIT`
- **THEN** elle n'apparaît qu'une fois, à la place de sa première occurrence

#### Scenario: Pas de Fast Money dans les banques
- **WHEN** aucune banque choisie n'a de liste `fast_money`
- **THEN** la série Fast Money reprend la série principale, comme aujourd'hui

#### Scenario: Banque introuvable
- **WHEN** le thème nomme une banque qui n'existe pas
- **THEN** `check` et `build` s'arrêtent en nommant le chemin

### Requirement: Format actuel conservé
Un thème SHALL pouvoir continuer à écrire ses questions en ligne ou dans un fichier, avec `keep_case`, pour qu'un thème extrait du jeu d'origine se refabrique à l'identique.

#### Scenario: Thème extrait refabriqué
- **WHEN** `selftest` extrait le jeu d'origine puis le refabrique
- **THEN** les questions reviennent identiques, minuscules comprises
