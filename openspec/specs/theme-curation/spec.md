# theme-curation Specification

## Purpose
Garder les thèmes réussis et publiables : crédits facultatifs et budgets vérifiés sans la ROM, thèmes publiés ailleurs listés à un commit, guide de critères, skill qui crée, relit, essaie en jeu et accueille, revue bloquante, licence des thèmes.

## Requirements

### Requirement: Crédits facultatifs des fichiers
Un thème SHALL pouvoir porter une clé `credits`, facultative, qui associe à un fichier qu'il nomme (images, planches, décors, sons, MIDI) : `author`, `licence` (identifiant SPDX ou texte court), `source` (adresse ou description) et `made` parmi `personne`, `photo`, `agent`, `modèle`, `domaine public`, `jeu d'origine`. Quand `made` vaut `modèle`, `source` SHALL nommer le modèle. `check` SHALL accepter un fichier sans crédit, et refuser une entrée de crédit mal formée ou qui ne correspond à aucun fichier nommé.

#### Scenario: Fichier sans crédit accepté
- **WHEN** un thème nomme `logo.png` sans entrée `credits` pour ce fichier
- **THEN** `check` accepte le thème

#### Scenario: Crédit orphelin refusé
- **WHEN** une entrée de `credits` nomme `ancien.png`, que le thème ne nomme pas
- **THEN** `check` refuse le thème et nomme l'entrée

#### Scenario: Exception déclarée
- **WHEN** le thème Fraud crédite `screens/studio.png` avec `made: "jeu d'origine"`
- **THEN** `check` l'accepte, et le crédit dit d'où vient le décor

#### Scenario: Image générée par un modèle
- **WHEN** une entrée porte `made: "modèle"` sans nommer le modèle dans `source`
- **THEN** `check` la refuse

### Requirement: Budgets vérifiés sans la ROM
`check` SHALL refuser, sans la ROM, un thème dont les huit noms de familles dépassent 49 lettres en tout, un fichier MIDI illisible, et un ensemble de sons dont la durée dépasse ce que la place des échantillons du jeu peut tenir, en nommant la limite et le dépassement.

#### Scenario: Noms trop longs
- **WHEN** les huit noms de familles font 52 lettres
- **THEN** `check` refuse le thème et dit qu'il dépasse de 3 lettres

#### Scenario: MIDI illisible
- **WHEN** un thème nomme un fichier `.mid` qui n'est pas un MIDI
- **THEN** `check` le refuse et nomme le fichier

### Requirement: Licence des thèmes
`theme.json` et les textes d'un thème du dépôt SHALL être publiés sous CC BY-SA 4.0 ; chaque fichier SHALL l'être sous la licence que donnent ses crédits. Le guide et le README SHALL le dire.

#### Scenario: Musique du domaine public
- **WHEN** un thème crédite une mélodie avec `made: "domaine public"`
- **THEN** la mélodie n'est pas placée sous CC BY-SA, et `theme.json` l'est

### Requirement: Thèmes publiés ailleurs
Le README SHALL lister les thèmes publiés hors du dépôt dans un tableau : nom, adresse du dépôt, commit épinglé, langue, licence. Une ligne SHALL n'être ajoutée qu'après relecture du thème à ce commit ; un thème qui change de commit SHALL repasser en relecture.

#### Scenario: Thème extérieur ajouté
- **WHEN** une pull request ajoute une ligne au tableau
- **THEN** la relecture porte sur le thème à ce commit, et la ligne donne ce commit

### Requirement: Guide de curation des thèmes
Le dépôt SHALL contenir `themes/GUIDE.md`, qui énonce les critères T1 à T6, chacun avec une ancre stable (`t1`…) et un exemple bon et un mauvais : T1 lisible à l'échelle du jeu ; T2 droits crédibles (le crédit tient debout) ; T3 rien du jeu d'origine sans exception déclarée ; T4 contraste des couleurs qui portent du texte ; T5 musique qui joue bien (la voix haute porte la mélodie, les percussions ne comptent pas) ; T6 cohérence (langue des textes et des banques). Il SHALL renvoyer à `check` pour les règles mécaniques et à `banks/GUIDE.md` pour les questions.

#### Scenario: Critère cité en lien
- **WHEN** une relecture signale un candidat illisible une fois réduit
- **THEN** elle cite T1 par un lien vers `themes/GUIDE.md#t1` et joint l'aperçu

### Requirement: Skill de curation des thèmes
Une skill `theme-curation`, suivie par git, SHALL offrir quatre gestes. **Créer** : à partir d'une intention, proposer un plan (banques, noms, logo et enseigne en grilles, musique, candidats, réglages) et faire valider chaque élément par la personne avant de l'écrire ; ce que l'agent dessine ou compose est crédité `agent`. **Relire** : `check`, puis l'aperçu, puis T1 à T6. **Essayer en jeu** : fabriquer la ROM, parcourir en jeu les écrans d'une liste (titre, studio, noms, face-à-face, plateau, Fast Money, partie à deux) à l'aide de sauvegardes de référence et d'aides qui modifient une sauvegarde, et rapporter ce qui s'écarte de l'attendu. **Accueillir** : relire une pull request de thème, ou d'ajout au tableau des thèmes extérieurs, avec des commentaires de ligne qui citent un critère en lien, sans jamais approuver.

#### Scenario: Plan validé élément par élément
- **WHEN** la personne demande « un thème pour l'anniversaire de Paul »
- **THEN** la skill propose un plan, et n'écrit un élément qu'après que la personne l'a gardé ou corrigé

#### Scenario: Essai qui saute au Fast Money
- **WHEN** l'essai en jeu doit vérifier l'écran du Fast Money
- **THEN** la skill part d'une sauvegarde de référence et la modifie (score, temps) au lieu de jouer toutes les manches

### Requirement: Revue bloquante des thèmes
Les défauts d'un thème proposé qui violent T1 à T6 SHALL bloquer la fusion par le même mécanisme que les banques : un commentaire de ligne par défaut, et le ruleset de `main` qui exige des fils résolus.

#### Scenario: Défaut de droits bloquant
- **WHEN** une pull request ajoute un thème dont une musique est créditée `CC0` alors qu'elle reprend une chanson du commerce
- **THEN** un commentaire de ligne cite T2 et la fusion attend que le fil soit résolu

### Requirement: Touches pour taper sur la grille
`ffstate.py keys TEXTE [MANETTE]` SHALL écrire la suite de touches d'ares qui tape `TEXTE` sur la grille de lettres du jeu (lettres, chiffres, espace), en partant de la case A, pour la manette 1 (par défaut) ou 2, une touche par ligne, et finir par la touche Start de cette manette. Elle SHALL refuser un caractère que la grille n'a pas. L'essai en jeu de la skill `theme-curation` SHALL taper les réponses avec cette suite.

#### Scenario: Mot tapé par la manette 2
- **WHEN** on lance `keys BAG 2`
- **THEN** la sortie est `c`, `s`, `b`, `s`, puis six fois `c`, puis `s` et `space`

#### Scenario: Caractère absent
- **WHEN** on lance `keys L'ANANAS`
- **THEN** la commande refuse l'apostrophe et le dit
