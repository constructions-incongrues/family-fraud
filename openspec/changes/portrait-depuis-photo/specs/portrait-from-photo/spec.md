## ADDED Requirements

### Requirement: Commande portrait
Le générateur SHALL offrir `familyfraud.py portrait PHOTO SORTIE --head X,Y,L --kind TYPE`. PHOTO est un fichier JPEG ou PNG. X et Y sont le centre du visage dans la photo, en pixels. L est la largeur du recadrage dans la photo. TYPE est l'un de `man`, `woman`, `coiffe`, `hat`. La commande SHALL écrire dans SORTIE un PNG de 32×64 pixels, transparent hors de la personne, que `check` accepte comme entrée de `families` ou de `contestants`. Elle SHALL écrire sur la sortie la commande à relancer pour regarder le résultat (`preview`).

#### Scenario: Portrait tiré d'un JPEG
- **WHEN** on lance `portrait photo.jpg build/p.png --head 520,510,175 --kind man`
- **THEN** `build/p.png` fait 32×64, ses coins hauts sont transparents, et le centre de son visage est opaque

#### Scenario: Même entrée, même portrait
- **WHEN** on lance deux fois la commande avec les mêmes arguments
- **THEN** les deux PNG sont identiques octet pour octet

### Requirement: Recadrage sur la tête
Le portrait SHALL être un buste : le visage centré horizontalement, assez haut pour laisser la place de la coiffure. Le recadrage SHALL faire L de large et 2 L de haut, et le centre du visage SHALL tomber à la ligne 12 pour `man`, `woman` et `hat`, et à la ligne 17 pour `coiffe`, qui est haute. La silhouette gardée SHALL être celle d'un buste : la tête, sa coiffure selon TYPE (cheveux, coiffe, chapeau), le cou et les épaules jusqu'en bas. Tout le reste SHALL être transparent.

#### Scenario: Coiffe entière
- **WHEN** une femme en coiffe est tirée avec `--kind coiffe`
- **THEN** la coiffe tient dans le cadre au lieu d'être coupée par le haut

#### Scenario: Fond retiré
- **WHEN** la photo montre d'autres personnes à côté de la tête
- **THEN** les pixels hors de la silhouette du buste sont transparents

### Requirement: Aplats, contour, sans trame
Le portrait SHALL n'avoir que des aplats : au plus 5 teintes pour les vêtements et les cheveux, du sombre au clair, avec une teinte qui se réchauffe en s'éclaircissant, au plus 3 teintes de peau, et un contour d'un pixel pris dans la teinte la plus sombre. Il SHALL ne contenir aucune trame : pas de pixel isolé d'une teinte de vêtement entouré d'une autre. Les marques les plus sombres du visage sous les sourcils (yeux, moustache) SHALL rester, dans la teinte la plus sombre ; au-dessus des sourcils, le sombre SHALL compter comme cheveux.

#### Scenario: Peu de couleurs
- **WHEN** un portrait est tiré d'une photo en couleurs
- **THEN** il n'a pas plus de 8 couleurs opaques

#### Scenario: Pas de grain de photo
- **WHEN** la photo a du grain dans un vêtement sombre
- **THEN** le vêtement sort en aplats, sans pixel isolé d'une autre teinte

#### Scenario: Yeux gardés
- **WHEN** la photo montre deux yeux sombres dans un visage clair
- **THEN** le portrait garde deux marques de la teinte la plus sombre à leur place

### Requirement: Refus clairs
La commande SHALL refuser, sur une ligne qui nomme l'argument en faute et sans rien écrire : une photo illisible ; un TYPE inconnu, en citant les types connus ; une tête dont le recadrage sort de la photo, en disant de combien de pixels et de quel côté.

#### Scenario: Recadrage hors de la photo
- **WHEN** `--head 10,10,175` place le recadrage au-delà du bord gauche de la photo
- **THEN** la commande s'arrête en nommant `--head` et le bord gauche, et n'écrit aucun fichier

#### Scenario: Type inconnu
- **WHEN** on passe `--kind casquette`
- **THEN** la commande s'arrête en citant `man`, `woman`, `coiffe` et `hat`
