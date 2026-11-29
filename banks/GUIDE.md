# Guide de curation des banques

Ce guide dit ce qui rend une question **jouable**, et ce qu'on évite d'y mettre. Il sert à qui écrit une banque, à qui en relit une, et à l'agent qui relit les pull requests : une relecture ne bloque que sur un critère de ce guide, cité par son numéro. Le ton, lui, est libre : chaque banque a le sien.

Les règles mécaniques (capitales, caractères affichables, six réponses au Fast Money, forme du fichier) ne sont pas répétées ici : `check` les vérifie et le README les décrit, section « Les banques de questions ».

```bash
uv run --locked generator/familyfraud.py check banks/fr/ma-banque.json
```

## Les critères

Chaque critère vient des parties jouées dans ares. Les seuils sont des points de départ : ils changent par pull request sur ce guide.

<a id="c1"></a>

### C1. Une question de sondage, pas de quiz

Une question appelle beaucoup de réponses plausibles, que des gens différents donneraient. Elle ne cherche pas une bonne réponse.

- Bien : `CITEZ UN ANIMAL QUI FOUILLE LES POUBELLES` (rat, chat, chien, goéland, renard, raton laveur…).
- Mal : `CITEZ UNE COULEUR DU DRAPEAU FRANÇAIS` (trois réponses possibles, toutes connues : la manche est jouée d'avance).

<a id="c2"></a>

### C2. Des réponses courtes à taper

Les joueurs tapent leur réponse sur une grille de lettres, à la manette : environ une seconde par lettre, et 45 secondes au compteur. Un début de mot ne suffit pas (`FORT` n'est pas `FORTUNE TELLER`). La meilleure réponse, ou une de ses variantes, tient donc en **10 lettres au plus**, espaces comptées.

- Bien : `TELEVISION/TELE/TV`.
- Mal : `REGARDER LA TELEVISION` seule (22 lettres : le compteur tombe avant la fin).

<a id="c3"></a>

### C3. Des variantes pour ce que les gens tapent

Une réponse accepte, séparées par `/`, les formes qu'on tape vraiment : pluriel, synonyme courant, mot sans article, forme courte.

- Bien : `VOITURE/AUTO`, `BANANE/BANANES`, `CHOCOLAT/CHOCOLAT CHAUD`.
- Mal : `LA VOITURE` seule (personne ne tape l'article), `SAXOPHONE` sans `SAXO`.

<a id="c4"></a>

### C4. Des points qui laissent jouer

Les points vont en décroissant, leur somme fait **100 au plus**, et la meilleure réponse vaut **60 au plus** : au-delà, la manche se joue sur la première réponse.

- Bien : 40, 30, 20, 10.
- Mal : 85, 10, 5 (une seule réponse compte) ; 20, 30, 50 (ordre inversé, le tableau s'affiche à l'envers).

<a id="c5"></a>

### C5. Rien du jeu d'origine ni de l'émission

Pas de question reprise de *Family Feud* (le jeu Super Nintendo, l'émission, ses autres adaptations), même traduite. Les questions s'écrivent pour ce dépôt.

- Bien : une question inventée ou tirée de votre propre sondage.
- Mal : une question recopiée ou traduite d'une partie du jeu, d'un épisode de l'émission ou d'une liste de questions trouvée en ligne.

Qui a extrait le jeu chez soi (`themes/original/`) peut comparer en local ; ce dossier n'est jamais publié, et une relecture n'en cite jamais le contenu.

<a id="c6"></a>

### C6. Pas de doublon de sens (conseil)

Une question ne redit pas, en d'autres mots, une question d'une autre banque du dépôt : le générateur retire les doublons exacts, pas les doublons de sens. Ce critère **conseille et ne bloque pas** : deux questions proches peuvent avoir leur place dans deux éditions.

- À signaler : `CITEZ UN FRUIT JAUNE` quand une autre banque a `CITEZ UN FRUIT`.

<a id="c7"></a>

### C7. Pas de réponse qui s'en prend à un groupe de personnes (conseil)

Une question ou une réponse ne caricature pas un sexe, une origine, une religion, un handicap, un âge ou une orientation. Quand une réponse vise une figure qui a un pendant, on accepte les deux. Ce critère **conseille et ne bloque pas** : il appelle une correction, pas un refus.

- Bien : `BELLE MERE/BEAU PERE`.
- À signaler : `BELLE MERE` seule, comme réponse à « une chose qu'on fait semblant d'aimer ».

## Les points et les auteurs

`source` dit d'où viennent les points : `sondage` si des gens ont vraiment répondu, `inventé` sinon. `authors` liste toutes les personnes qui ont écrit dans la banque ; une banque dont des questions ont été rédigées avec un agent le dit en l'ajoutant à `authors` (par exemple `"Claude"`). Les points, eux, sont donnés par une personne.

## Les banques sont communes

N'importe quelle banque se modifie par pull request : ajouter une variante, corriger une réponse, ajouter ou retirer une question, changer des points. Ajoutez votre nom à `authors` quand vous y écrivez.

## Licence

Les banques de `banks/` sont publiées sous licence [Creative Commons Attribution - Partage dans les mêmes conditions 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr) (CC BY-SA 4.0), texte dans [`LICENSE`](LICENSE). Proposer une banque ou une modification, c'est accepter de la publier sous cette licence. Le code du dépôt reste sous licence MIT.

## Faire relire une banque

Ouvrez une pull request. Le pipeline lance `check` ; le mainteneur fait relire la banque sur les critères ci-dessus. Chaque défaut bloquant devient un commentaire sur la ligne en cause, qui cite son critère ; la pull request se fusionne quand ces commentaires sont résolus. Vous pouvez y répondre : un critère se discute, et ce guide se change.
