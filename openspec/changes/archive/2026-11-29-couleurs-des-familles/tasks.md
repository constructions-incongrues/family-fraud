## 1. Finir l'investigation, en jeu

- [x] 1.1 Confirmer que la copie `$0234` est renvoyée à chaque image : ROM d'essai dont le programme écrit une couleur fixe dans la rangée 0 à chaque image, vérifiée sur l'écran des noms
- [x] 1.2 Trouver la variable qui désigne la famille affichée : comparer la mémoire vive des sauvegardes prises sur les écrans des deux familles
- [x] 1.3 Vérifier si la rangée 0 colorie autre chose : ROM de diagnostic, parcourir les écrans de jeu (question, tableau, Fast Money)
- [x] 1.4 Répartir les cases 5 à 15 de la rangée 0 entre cheveux, yeux et contours, sur la ROM de diagnostic aux couleurs franches
- [x] 1.5 Consigner adresses et méthodes dans `docs/architecture/arc42/08-cross-cutting-concepts.md`

  Relevé : la famille concernée est `$08DF` (et non `$0646`, qui vaut 134 à 147 en partie) ; cases 6 à 9 = cheveux et vestes ; case 13 = chemises et cravates.

## 2. Calcul des couleurs, côté générateur

- [x] 2.1 Tests d'abord : même nom, mêmes couleurs ; noms différents, couleurs différentes ; dégradés ordonnés ; bornes de luminosité
- [x] 2.2 Écrire `family_colours(name)` : graine sur les lettres du nom, générateur à décalage 16 bits, dégradés par partie du corps
- [x] 2.3 Commande qui montre l'allure d'un nom (une image PNG des couleurs tirées)

## 3. Programme ajouté au jeu (peau et cheveux)

- [x] 3.0 Mini-assembleur (ADR-0003) : tests d'abord (encodage de chaque instruction et mode d'adressage utilisés, étiquettes, branches hors de portée refusées, instruction inconnue refusée) ; réécrire le code des options en mnémoniques et vérifier qu'il donne les mêmes octets ; comparer une fois, en local, avec la sortie d'asar

  Comparé le 2026-11-29 avec asar 1.91 : mêmes octets pour le code des options (29) et celui des couleurs (212).

- [x] 3.1 Tests : octets du programme, emplacement dans la place libre sans chevaucher le code des options, refus si l'appel à détourner n'est pas `20 D7 93`
- [x] 3.2 Ajouter `family_colours` à `Settings` (valeurs : `name`) et le refuser autrement
- [x] 3.3 Écrire le programme en mnémoniques avec étiquettes : lire le nom de la famille affichée, recalculer les couleurs quand le nom change, écrire la rangée 0 de la copie, sauter à `$93D7`
- [x] 3.4 Détourner l'appel `20 D7 93` vers le programme
- [x] 3.5 Test qui vérifie que, sans le réglage, la ROM fabriquée est identique à celle d'aujourd'hui

## 4. Vérification en jeu

- [x] 4.1 Partie avec le nom « QXZJ » : comparer la rangée 0 de la copie (sauvegarde d'ares) aux couleurs calculées par le générateur
- [x] 4.2 Retaper le même nom dans une autre partie : mêmes couleurs ; en taper un autre : couleurs différentes
- [x] 4.3 Vérifier que l'animateur, le tableau et les candidats dessinés par le thème gardent leurs couleurs

## 5. Vêtements (seconde étape)

- [x] 5.1 Identifier les rangées du décor qui colorent les vêtements et ce qu'elles colorent d'autre
- [x] 5.2 Si elles ne colorent que les familles : étendre le programme et ses tests ; sinon, consigner l'abandon dans le design et le ticket

  Les vestes sont en rangée 0, cases 6 à 9 : elles changent déjà avec les cheveux. Rien d'autre à étendre (design, décision 6).

## 6. Documentation

- [x] 6.1 README : le réglage `family_colours`, ce qu'il change, la commande qui montre l'allure d'un nom
- [x] 6.2 arc42 : briques (section 5), exécution (section 6, le programme à chaque image), risques (section 11)
- [x] 6.3 Couverture au-dessus de 90 % ; `npx ontrack check` sans échec
