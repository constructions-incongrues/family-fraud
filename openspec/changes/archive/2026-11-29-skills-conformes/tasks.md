## 1. Aides dans le générateur

- [x] 1.1 Tests d'abord : `similar` (questions qui partagent 2 mots ou plus, mots vides ignorés, aucun texte du jeu dans la sortie, refus sans `themes/original/questions.json`) sur un fichier de questions synthétique
- [x] 1.2 Écrire `familyfraud.py similar MOT…`
- [x] 1.3 Tests d'abord : `keys` (BAG pour la manette 2, mot à deux lignes, chiffre, espace, caractère refusé)
- [x] 1.4 Écrire `ffstate.py keys TEXTE [MANETTE]`

## 2. Skills conformes

- [x] 2.1 Demander l'accord pour la dépendance `skills-ref` (ADR-0020) ; l'ajouter au groupe `dev` et verrouiller `uv.lock`
- [x] 2.2 Frontmatter des deux skills : `allowed-tools` séparé par des espaces, `compatibility` ; renvois à `similar` (bank-curation, C5) et à `keys` (theme-curation, essai en jeu)
- [x] 2.3 Test qui lance `skills-ref validate` sur chaque skill suivie par git ; vérifier qu'une skill mal nommée le fait échouer

## 3. Documentation et vérifications

- [x] 3.1 arc42 (section 5 : `similar`, `keys` ; section 8 : skills conformes) ; ADR-0007 du dépôt à `accepted`
- [x] 3.2 Couverture au-dessus de 90 % ; `npx ontrack check` sans échec ; spécifications valides ; change archivé
