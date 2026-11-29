## ADDED Requirements

### Requirement: Portraits tirés de photos
Quand un thème part de photos, la skill `theme-curation` SHALL faire chaque portrait avec `portrait`, et non en dessinant de rien ni en réduisant la photo telle quelle. Elle SHALL repérer pour chaque personne le centre du visage, la largeur du recadrage et le type de coiffure, lancer `portrait`, puis regarder l'aperçu de la famille. Elle SHALL refaire la personne ratée (visage barré, coiffe coupée, tête décentrée) avant de passer à la suite. Un portrait ainsi fait SHALL être crédité `"made": "agent"`, avec la photo source dans `source`.

#### Scenario: Personne ratée refaite
- **WHEN** l'aperçu montre un visage barré par une bande sombre
- **THEN** la skill corrige le centre ou le type de cette personne et relance `portrait` pour elle seule

#### Scenario: Crédit d'après une photo
- **WHEN** un portrait est tiré d'une photo du domaine public
- **THEN** son crédit nomme le photographe ou l'agence et la source de la photo, avec `"made": "agent"`

### Requirement: Photos de personnes privées
Une photo source SHALL rester dans `build/` ou hors du dépôt, et ne jamais entrer dans un commit, une pull request ou un commentaire. Le portrait d'une personne privée (ni personnage public, ni photo du domaine public) SHALL n'entrer dans le dépôt qu'avec l'accord de cette personne, que la skill demande à l'auteur du thème de confirmer. Sans cet accord, le thème reste hors du dépôt ou dans `build/`.

#### Scenario: Thème d'anniversaire
- **WHEN** un auteur fait un thème avec des photos de sa famille et demande à l'ajouter au dépôt
- **THEN** la skill demande si chaque personne représentée est d'accord, et laisse le thème hors du dépôt tant que la réponse n'est pas oui

#### Scenario: Photo source jamais commitée
- **WHEN** des portraits sont faits à partir de `build/photos/paul.jpg`
- **THEN** seuls les portraits peuvent entrer dans le thème, jamais la photo

### Requirement: Règles de pixel art du guide
`themes/GUIDE.md` SHALL dire, sous le critère T1, comment un portrait se lit à l'échelle du jeu : partir d'une photo ou d'une image de référence plutôt que dessiner de rien ; des aplats plutôt qu'une trame, qui coûte aussi de la place dans la ROM ; un contour pris dans la couleur la plus sombre ; regarder l'aperçu après chaque personne. Il SHALL citer Codixel comme source de ces règles.

#### Scenario: Relecture d'un portrait tramé
- **WHEN** une relecture trouve un portrait tramé qui ne tient pas dans la place du jeu
- **THEN** elle cite T1 par un lien et renvoie à la commande `portrait`
