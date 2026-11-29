## Context

Aujourd'hui, `theme.json` porte ses questions sous `questions` : en ligne, ou par le nom d'un fichier JSON à côté, au format `{"main": [...], "fast_money": [...]}` ou en simple liste (avec `questions2`, ancien, pour le Fast Money). Le modèle pydantic `Theme` (dans `generator/familyfraud.py`, juste avant `build`) valide ce format, et `read_theme` charge les fichiers nommés. `question_text` met chaque question au format du jeu : capitales, sauf avec `keep_case` ; dix capitales accentuées remplacées par des signes que la police redessine (`ACCENTS`, écrit pour le français) ; accents retirés des réponses.

`keep_case` existe parce qu'`extract` en pose un sur chaque question d'origine qui contient des minuscules : sans lui, `selftest` ne retrouverait pas les mêmes questions. Les essais en jeu du 2026-11-29 ont montré qu'une réponse fabriquée avec une minuscule devient introuvable au clavier, alors que les variantes séparées par `/` fonctionnent.

Décisions en vigueur qui contraignent ce changement : ADR-0003 (un seul programme, le modèle reste dans `familyfraud.py`), ADR-0005 (pydantic à la lecture, schéma JSON tiré du modèle pour les fichiers de données), ADR-0002 (documentation en français), ADR-0007 (90 % de couverture), ADR-0010 (arc42 à tenir à jour). Aucune décision propre au dépôt n'existe encore dans `docs/adr/`.

## Goals / Non-Goals

**Goals:**
- Plusieurs banques partagées, choisies par chaque thème.
- Une banque se propose par pull request et se vérifie sans la ROM, en local comme sur le pipeline.
- Une langue par thème et par banque ; `fr` et `en` seulement.
- Les règles tirées des essais en jeu sont tenues par la machine, pas par la relecture.

**Non-Goals:**
- Des étiquettes (`tags`) pour choisir des questions à l'intérieur d'une banque : le choix se fait par fichier entier tant qu'il y a peu de banques.
- Une table d'accents pour une autre langue que le français : elle se fera quand quelqu'un apportera une banque dans cette langue.
- Un mélange aléatoire des questions : on ne sait pas encore comment le jeu tire ses questions (au hasard ou dans l'ordre).
- Un tableur ou un formulaire pour contribuer : la porte d'entrée est la pull request.
- Comprendre pourquoi les minuscules d'origine sont acceptées par le jeu et pas les nôtres.

## Decisions

**1. Une banque est un fichier JSON, validé par un modèle pydantic `Bank`.** Champs : `language` (`fr` ou `en`), `title`, `authors` (liste non vide), `source` (`sondage` ou `inventé`), `main` et `fast_money` (listes facultatives, au moins une présente). Les questions réutilisent un modèle `BankQuestion` sans `keep_case`, distinct de `Question`. *Pourquoi* : `extra='forbid'` refuse déjà les clés inconnues ; un modèle distinct garde `keep_case` pour les thèmes extraits sans l'ouvrir aux banques. *Écarté* : YAML ou CSV, plus doux à écrire mais un second format à valider ; le JSON est déjà celui des thèmes, et le schéma JSON (ADR-0005) le rend lisible dans l'éditeur.

**2. Le thème choisit ses banques par `"questions": {"banks": [...]}`.** Un troisième cas du champ `questions`, à côté du nom de fichier et du format en ligne. Les chemins se résolvent d'abord depuis le dossier du thème, puis depuis la racine du dépôt (le dossier parent de `generator/`). *Pourquoi* : `themes/fraud/` et `banks/` sont voisins, et un thème hors du dépôt peut garder ses banques à côté de lui. *Écarté* : un champ `banks` séparé de `questions`, qui laisserait écrire les deux à la fois.

**3. Fusion dans `read_theme`, pas dans `build`.** `read_theme` charge chaque banque, vérifie sa langue contre celle du thème, puis remplace `{"banks": [...]}` par `{"main": [...], "fast_money": [...]}` : concaténation dans l'ordre, doublons retirés sur le texte de la question normalisé (`question_text` sans les réponses), coupe à 1 536 et 512. *Pourquoi* : `build` et `check` voient alors le même thème, déjà fusionné, et `build` ne change pas. Une liste `fast_money` vide après fusion devient absente, ce qui garde la règle actuelle (le Fast Money reprend la série principale).

**4. La langue fixe la table d'accents.** `Theme.language` vaut `fr` par défaut. `question_text` reçoit la langue : en `fr`, rien ne change ; en `en`, une lettre accentuée dans une question est une erreur, et `patch_accent_glyphs` n'est pas appelée. *Pourquoi* : le jeu d'origine est anglais, sa police suffit ; dessiner des accents en anglais modifierait la police pour rien.

**5. Validation des caractères au niveau du modèle.** Un validateur de `Bank` vérifie chaque question contre les caractères que le jeu affiche dans sa langue (l'alphabet de `ffcodec.ENTRY`, plus les accents de la table en `fr`), et chaque question de `fast_money` contre le minimum de 6 réponses. *Pourquoi* : une seule source pour `check`, `build` et le pipeline ; le message pydantic nomme déjà la question (`fast_money.3.answers`).

*Précisé à l'implémentation* : en `fr`, une question n'admet pas les signes `# ( ) + / ; = [ ] ^`, parce que les capitales accentuées sont dessinées à leur place (un « ( » s'afficherait « È ») ; en `en`, ils restent permis. Une réponse n'admet que lettres, chiffres, espaces et `/`, après mise en capitales et retrait des accents, parce qu'elle se tape sur une grille sans ponctuation. Les messages nomment la question par sa série, son rang et son texte (`fast_money 1 « CITEZ UN ANIMAL »`).

**6. `check` accepte une banque.** Si le chemin donné est un fichier `.json`, `check` le valide comme une banque ; si c'est un dossier, comme un thème (y compris ses banques). Un test parcourt `banks/**/*.json` et appelle cette validation : le job `test` existant couvre le pipeline, sans nouveau workflow. *Écarté* : un job dédié, qui dupliquerait l'installation de Python.

**7. Schémas tirés des modèles.** `familyfraud.py schema` écrit `theme.schema.json` ; il apprend `schema bank` pour `bank.schema.json`. Un test refuse que l'un ou l'autre diverge de son modèle, comme aujourd'hui pour le thème.

**8. Migration du thème Family Fraud.** Ses 4 questions principales et 5 de Fast Money vont dans `banks/fr/family-fraud.json`, `source: inventé`, et son `theme.json` les choisit. Les questions de Fast Money actuelles ont 3 ou 4 réponses : elles devront être complétées jusqu'à 6, ou passer en manche principale.

## Risks / Trade-offs

- [Le Fast Money actuel ne passe pas la règle des 6 réponses] → la migration complète ces questions dans le même changement ; c'est du contenu, à écrire par l'auteur.
- [Retirer les doublons sur le seul texte de la question peut fusionner deux questions voulues différentes par leurs réponses] → la première gagne et `build` le signale dans son compte rendu.
- [Le dossier `banks/` devient public et ouvert aux contributions] → les tickets et le dépôt sont publics (ADR-0008, `audience: public`) ; la relecture d'une pull request reste celle d'ADR-0022.
- [Les règles viennent de deux essais limités à la manche Bullseye] → elles sont prudentes (capitales partout) ; une variante non vérifiée en manche principale ou au Fast Money reste un risque, noté dans le README.
- [La résolution des chemins de banque depuis le dépôt suppose que `generator/` y est rangé] → vrai depuis la sortie de `spike/` ; un test le fixe.

## Open Questions

- Comment le jeu tire-t-il ses questions parmi les 1 536 places ? Si c'est dans l'ordre, la première banque sort toujours en premier, et un mélange deviendra nécessaire.
- Le jeu accepte-t-il un début de mot (« BANAN » pour « BANANE ») ? Si oui, les variantes peuvent être plus courtes.
- Aucune décision en vigueur n'est à revoir.
