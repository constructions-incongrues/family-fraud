## Context

Un thème (`themes/<nom>/theme.json`, modèle `Theme` de `familyfraud.py`) nomme des banques, des textes, des noms de familles, des couleurs, des décors et des planches (PNG), un logo et une enseigne (PNG ou grille de caractères), des candidats (PNG), des sons (WAV), une musique (MIDI ou mélodie en notes) et des réglages. `check` valide sa forme et l'existence des fichiers, sans la ROM ; tout le reste ne se voit qu'avec `build`, donc avec le jeu. Le seul thème est `themes/fraud`, dont le décor `studio.png` est retouché du jeu d'origine.

Le code de réduction existe déjà : `picture_grid` (logo, enseigne), `picture_rgb` et `quantize` (candidats), `sheet_png` (planches), `look` (allure d'une famille, avec la ROM). `ffstate.py` lit les sauvegardes d'ares ; arc42 section 8 relève les adresses utiles (`$043F` minuteur, `$0AA2`-`$0AA6` banque et scores, `$08DF` famille qui a la main, `$0828` nombre de familles).

Décisions en vigueur concernées : ADR-0001 à 0005 du dépôt (banques, code ajouté au jeu, mini-assembleur, licence des banques, revue sur critères écrits) ; ADR-0017 (outillage d'agent), ADR-0020 (une dépendance nouvelle demande l'accord d'une personne), ADR-0022 et 0026 (l'agent n'approuve jamais et agit sous le compte du mainteneur), ADR-0023 (MIT pour le code).

Séance du 2026-11-29 (ticket #61) : aperçu d'abord ; crédits vérifiés ; thèmes du collectif ici, les autres ailleurs et listés dans le README ; revue bloquante ; CC BY-SA plus crédits ; images en pixel art par l'agent ou par un modèle externe (après accord), musique composée par l'agent, créditées ; pas de règle sur les vraies personnes.

## Goals / Non-Goals

**Goals:**
- Qu'un contributeur sans le jeu voie l'essentiel de ce que le jeu fera de ses images.
- Que chaque fichier d'un thème puisse dire qui l'a fait, comment, et sous quelle licence, sous une forme vérifiée par la machine.
- Que l'agent aide à créer un thème entier, sous le contrôle de la personne, et à l'essayer en jeu sans des heures de manipulation.

**Non-Goals:**
- Brancher un modèle d'image externe : il viendra avec son propre accord de dépendance (ADR-0020), dans un autre changement.
- Rendre un écran de jeu complet sans émulateur.
- Héberger les thèmes des autres dans ce dépôt.
- Une règle sur les photos de vraies personnes (choix du mainteneur ; risque consigné).

## Decisions

**1. L'aperçu appelle les fonctions de la fabrication.** `preview` réutilise `picture_rgb` et `quantize` pour les candidats, `load_grid` pour le logo et l'enseigne, `patch_screen` et `sheet_png` sur une copie de la ROM pour les décors et les planches, `look` pour l'allure des familles. Il agrandit le résultat (×4, sans lissage). *Pourquoi* : un aperçu qui calcule autrement que `build` mentirait. *Écarté* : un rendu d'écran complet, qui demanderait de réimplémenter l'affichage de la console.

**2. Avec la ROM, l'aperçu ne publie rien du jeu.** Les images tirées de la ROM ne sont écrites que dans `OUT_DIR`, refusé s'il est suivi par git. *Pourquoi* : la règle du dépôt, ne rien distribuer du jeu, vaut pour les sorties d'outil.

**3. `credits` est une clé facultative du modèle `Theme`.** Un dictionnaire chemin → `{author, licence, source, made}`, `made` dans une liste fermée ; `check` vérifie la forme des entrées données et refuse une entrée orpheline, mais n'en exige aucune. La relecture (T2) juge les droits d'un fichier, crédité ou non, et peut demander un crédit. Le schéma JSON est régénéré depuis le modèle (ADR-0005 engineering). *Écarté* : des crédits obligatoires (choix du mainteneur : un thème personnel n'a pas à tout documenter) ; un `CREDITS.md` libre, que la machine ne vérifie pas.

**4. Budgets mesurables sans la ROM.** Noms de familles : somme des longueurs au plus 49. MIDI : lisible par `midi_voices`. Sons : la taille BRR se calcule depuis le nombre d'échantillons du WAV (9 octets pour 16 échantillons) ; la somme est comparée à la place des échantillons, constante du générateur. *Pourquoi* : ces limites ne dépendent pas du contenu de la ROM, seulement de sa disposition, déjà dans le code.

**5. Thèmes extérieurs dans un tableau du README, épinglés à un commit.** *Pourquoi* : simple, lisible, et le commit empêche qu'un thème listé change sans relecture. *Écarté* : un fichier JSON validé (choix du mainteneur : la machinerie ne vaut pas le nombre de lignes attendu).

**6. Le guide `themes/GUIDE.md` sur le modèle de celui des banques.** Critères T1 à T6 ancrés (`#t1`…), cités en lien ; il renvoie à `banks/GUIDE.md` pour les questions et à `check` pour les règles mécaniques.

**7. Skill `theme-curation` à quatre gestes, suivie par git.** Même emplacement et même lecture d'ADR-0017 que `bank-curation` ; `.gitignore` l'autorise explicitement. Le geste « créer » s'appuie sur `bank-curation` pour les banques, dessine logo et enseigne en grilles de caractères, compose la musique en notes, et fait valider chaque élément. Ce que l'agent produit est crédité `made: "agent"`.

**8. Le kit d'essai.** Des sauvegardes de référence (écran des noms, face-à-face, plateau, Fast Money, partie à deux), gardées **hors du dépôt** parce qu'elles contiennent la mémoire du jeu, et des aides dans `ffstate.py` pour modifier une sauvegarde : écrire un score, rendre du temps, choisir la famille qui a la main. *Pourquoi* : la séance du 2026-11-29 a montré qu'un agent qui joue tout à l'aveugle perd des touches et du temps ; sauter d'un écran à l'autre par la mémoire rend l'essai court et répétable. Les touches d'ares (manettes 1 et 2) sont décrites dans la skill.

**9. Revue bloquante : le mécanisme d'ADR-0005, étendu aux thèmes.** Commentaires de ligne sur `theme.json` (ou sur la ligne du tableau pour un thème extérieur), fils à résoudre. Consigné dans une nouvelle décision avec la licence et les crédits.

## Risks / Trade-offs

- [Un fichier sans crédit dans un thème proposé] → la relecture (T2) demande d'où il vient ; un thème personnel, jamais proposé, n'a rien à déclarer.
- [Un crédit peut mentir] → T2 le juge à la relecture ; la machine ne vérifie que sa présence et sa forme.
- [Des photos de proches publiées sans leur accord] → pas de règle, par choix ; consigné dans les risques d'arc42.
- [Les sauvegardes de référence vieillissent avec la ROM fabriquée] → elles décrivent l'état de la mémoire, qui ne dépend pas du thème ; on les recrée si une adresse change.
- [Un thème extérieur disparaît] → la ligne reste dans l'historique ; on la retire à la première relecture qui ne le trouve plus.

## Migration Plan

1. Aperçu (sans puis avec la ROM).
2. Crédits facultatifs et budgets dans `check` ; crédits du thème Fraud.
3. Guide, licence, tableau des thèmes extérieurs, README.
4. Skill et kit d'essai ; essai sur le thème Fraud.

Chaque étape peut être sa propre pull request ; le change s'archive dans celle qui coche la dernière tâche.

## Essai (2026-11-29)

Thème « Family Breizh » créé avec la skill à partir d'une intention : huit éléments proposés et validés un par un (deux corrigés : le nom, et les candidats redessinés en bigoudène et en homme au chapeau rond), puis relu et essayé en jeu.

- **Le logo validé ne passait pas en jeu.** Les pixels sombres du logo peignent la face bleue de la pièce, pas une ombre : sans ovale plein derrière les lettres, la pièce perdait sa face et des tuiles parasites s'affichaient dans les coins. L'aperçu le cachait en dessinant ces pixels en or. Corrigé : couleurs de l'aperçu, guide (T1), skill, aide du générateur ; le logo de Breizh repose désormais sur un ovale, vérifié en jeu.
- **Une sauvegarde garde l'écran de la ROM qui l'a prise** (images, question en cours) : on juge un thème après que le jeu a redessiné. La skill le dit.
- Les écrans des noms, le face-à-face (candidats du thème, questions de la banque) et les couleurs des familles se sont vérifiés sans jouer, par les sauvegardes de référence.
- La musique n'a pas été écoutée par l'agent ; elle reste à juger à l'oreille.

## Open Questions

- Faut-il un critère T7 pour les vraies personnes, en conseil comme C7 ? Laissé ouvert par choix.
- Le modèle d'image externe : lequel, à quelles conditions ? À trancher dans son propre changement.
