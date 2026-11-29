# bank-curation Specification

## Purpose
Garder les banques de questions jouables : un guide de critères écrits, une skill qui aide à écrire et à relire, une revue des banques proposées qui bloque sur ces critères, et une licence propre aux banques.

## Requirements

### Requirement: Guide de curation
Le dépôt SHALL contenir un guide `banks/GUIDE.md`, lisible sans Claude Code, qui énonce les critères de jouabilité d'une question sous forme numérotée, chaque critère avec un exemple qui le respecte et un exemple qui le viole. Chaque critère SHALL porter une ancre stable (`c1`, `c2`…), et une relecture SHALL citer un critère par un lien vers cette ancre. Le guide SHALL renvoyer à `check` pour les règles mécaniques (caractères, capitales, six réponses au Fast Money) sans les répéter. Il SHALL couvrir au moins : une question de sondage et non de quiz ; des réponses courtes à taper ; des variantes qui couvrent les saisies courantes ; des points décroissants, d'une somme au plus égale à 100, sans réponse écrasante ; rien de repris du jeu d'origine ni de l'émission ; et, en conseil, pas de doublon de sens et pas de réponse qui s'en prend à un groupe de personnes.

#### Scenario: Critère cité par son numéro
- **WHEN** une relecture refuse une question parce que sa meilleure réponse fait 12 lettres sans variante courte
- **THEN** le message cite le critère du guide sur la longueur des réponses par un lien vers sa règle (`banks/GUIDE.md#c2`)

#### Scenario: Règle mécanique non répétée
- **WHEN** on cherche dans le guide la liste des caractères admis
- **THEN** le guide renvoie à `check` et au README au lieu de la recopier

### Requirement: Écrire une banque avec l'agent
La skill SHALL proposer des questions avec leurs réponses candidates et leurs variantes, sous forme de tableau dans la conversation, sans points. La personne SHALL décider des points : elle les donne, ou valide ceux que l'agent propose à sa demande. La skill SHALL ensuite écrire ou compléter la banque, ajouter l'agent à `authors` s'il a rédigé des questions, laisser `source` décrire l'origine des points, et lancer `check` sur la banque.

#### Scenario: Points donnés par la personne
- **WHEN** la skill propose 10 questions sur la cuisine et que la personne donne les points de 7 d'entre elles
- **THEN** la banque reçoit ces 7 questions, avec ces points, et `check` passe sur la banque

#### Scenario: Pas de points sans accord
- **WHEN** la personne ne donne ni ne valide les points d'une question proposée
- **THEN** cette question n'est pas écrite dans la banque

#### Scenario: Points proposés à la demande
- **WHEN** la personne demande à l'agent de proposer les points, puis en corrige une réponse
- **THEN** la banque reçoit les points proposés, avec la correction

### Requirement: Relire une banque
La skill SHALL relire une banque désignée par son chemin, après `check`, et rendre pour chaque question en défaut le critère du guide qu'elle viole et une correction proposée. Elle SHALL juger la jouabilité seulement, pas le ton. Quand `themes/original/questions.json` est présent sur la machine, elle SHALL signaler toute question qui reprend une question du jeu d'origine ; elle ne SHALL jamais recopier ce fichier ni son contenu dans le dépôt, une pull request ou un commentaire.

#### Scenario: Question de quiz signalée
- **WHEN** une banque contient « CITEZ LA CAPITALE DE LA FRANCE »
- **THEN** la relecture la signale avec le critère « question de sondage, pas de quiz »

#### Scenario: Comparaison au jeu d'origine sans le publier
- **WHEN** `themes/original/` est présent et qu'une question de la banque reprend une question du jeu d'origine
- **THEN** la relecture la signale en ne citant que la question de la banque

### Requirement: Accueillir une banque proposée
La skill SHALL relire une pull request qui touche `banks/` à partir de son numéro, sur les seules banques modifiées. Pour chaque défaut qui viole un critère du guide, la session SHALL publier sur la pull request un commentaire attaché à la ligne en cause, qui cite le critère ; la session ne SHALL jamais approuver la pull request. Le ruleset de `main` SHALL exiger que ces commentaires soient résolus avant la fusion. Un doublon de sens avec une autre banque SHALL être signalé dans un commentaire général, qui ne bloque pas.

#### Scenario: Défaut bloquant
- **WHEN** une pull request ajoute une question dont aucune réponse ne tient en 10 lettres
- **THEN** un commentaire sur la ligne cite le critère, et la fusion reste impossible tant qu'il n'est pas résolu

#### Scenario: Doublon de sens non bloquant
- **WHEN** une pull request ajoute « CITEZ UN FRUIT JAUNE » alors qu'une autre banque contient « CITEZ UN FRUIT »
- **THEN** la relecture le signale sans commentaire de ligne, et la fusion n'en dépend pas

#### Scenario: Jamais d'approbation
- **WHEN** la relecture ne trouve aucun défaut
- **THEN** la session l'écrit dans un commentaire et n'approuve pas la pull request

### Requirement: Banques communes sous CC BY-SA 4.0
Les banques de `banks/` SHALL être publiées sous licence CC BY-SA 4.0, dite dans `banks/LICENSE` et dans le guide, distincte de la licence du code. Toute banque SHALL pouvoir être modifiée par pull request, par n'importe qui ; `authors` SHALL lister les personnes qui y ont écrit.

#### Scenario: Contribution à la banque d'un autre
- **WHEN** un contributeur ajoute une variante à une réponse de `banks/fr/family-fraud.json`
- **THEN** sa pull request suit le même chemin qu'une nouvelle banque, et son nom peut s'ajouter à `authors`

#### Scenario: Licence visible
- **WHEN** on ouvre `banks/`
- **THEN** `banks/LICENSE` donne le texte de la CC BY-SA 4.0 et le guide dit que proposer une banque, c'est l'accepter

### Requirement: Comparaison au jeu d'origine par une commande
`familyfraud.py similar MOT [MOT…]` SHALL lire `themes/original/questions.json` et dire combien de questions du jeu d'origine partagent au moins deux des mots donnés (en majuscules, mots vides anglais ignorés), et le plus grand nombre de mots partagés, sans jamais afficher le texte d'une question du jeu. Sans ce fichier, la commande SHALL le dire et s'arrêter. La relecture d'une banque (critère C5) SHALL passer par cette commande, avec les mots anglais qui traduisent chaque question.

#### Scenario: Reprise probable
- **WHEN** on lance `similar DRINK HOT` et que le jeu d'origine a une question qui contient ces deux mots
- **THEN** la commande répond « 1 question(s) share 2+ of these words » sans citer la question

#### Scenario: Jeu absent
- **WHEN** `themes/original/questions.json` n'existe pas
- **THEN** la commande dit d'extraire le jeu d'abord et s'arrête
