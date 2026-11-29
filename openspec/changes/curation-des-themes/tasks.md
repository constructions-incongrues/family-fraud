## 1. Aperçu

- [x] 1.1 Tests d'abord : aperçu des candidats identique pixel à pixel à ce que `patch_contestants` écrit (sur le jeu synthétique des tests) ; logo et enseigne, PNG et grille ; thème sans image
- [x] 1.2 Écrire `preview THEME_DIR OUT_DIR` sans la ROM : candidats, logo, enseigne, agrandis ×4 sans lissage
- [x] 1.3 Ajouter la ROM facultative : décors remplacés, planches, allure des familles si `family_colours` ; refus d'un `OUT_DIR` suivi par git
- [x] 1.4 Essayer sur `themes/fraud` avec et sans la ROM, comparer aux écrans vus en jeu

## 2. Crédits et budgets

- [x] 2.1 Tests d'abord : fichier sans crédit accepté, crédit orphelin refusé, `made: "modèle"` sans modèle, noms de familles à 52 lettres, MIDI illisible, sons trop longs
- [x] 2.2 Clé `credits` dans le modèle `Theme` et vérifications dans `read_theme` ; régénérer `theme.schema.json`
- [x] 2.3 Budgets : 49 lettres de noms, MIDI lisible, taille BRR des sons comparée à la place des échantillons
- [x] 2.4 Créditer les fichiers de `themes/fraud`, dont `studio.png` en `jeu d'origine`

## 3. Guide, licence, thèmes extérieurs

- [x] 3.1 Écrire `themes/GUIDE.md` : T1 à T6 ancrés (`#t1`…), exemples bon et mauvais, renvois à `check` et à `banks/GUIDE.md`, licence des thèmes, crédits
- [x] 3.2 README : aperçu, crédits, licence des thèmes, tableau des thèmes extérieurs (vide pour commencer) et comment y proposer une ligne
- [x] 3.3 Passer ADR-0006 à `accepted`

## 4. Skill et kit d'essai

- [x] 4.1 Aides dans `ffstate.py` pour modifier une sauvegarde (score, temps, famille qui a la main), avec tests sur un état synthétique
- [x] 4.2 Écrire `.claude/skills/theme-curation/SKILL.md` (quatre gestes) et l'autoriser dans `.gitignore` ; vérifier `git ls-files`
- [x] 4.3 Sauvegardes de référence prises en jeu (noms, face-à-face, plateau, Fast Money, deux joueurs), rangées hors du dépôt ; leur emplacement et les touches d'ares décrits dans la skill
- [ ] 4.4 Essai : créer avec la skill un petit thème à partir d'une intention, le relire, l'essayer en jeu ; noter ce qui a marché

## 5. Documentation et vérifications

- [x] 5.1 arc42 : briques (section 5, aperçu, skill), concepts (section 8, crédits et licences), risques (section 11, vraies personnes, crédits déclaratifs)
- [x] 5.2 Couverture au-dessus de 90 % ; `npx ontrack check` sans échec ; spécifications valides
