## Context

Le générateur réécrit des données de la ROM ; une seule fois, il ajoute du code au jeu : le réglage des options détourne un appel du démarrage (`jsl $008149`, fichier `0x30`) vers quelques instructions posées à `0xEE00` (banque 1), qui font l'appel d'origine puis écrivent les options en mémoire. La place libre à partir de `0xEE00` fait 4,5 Ko.

L'investigation du 2026-11-29 sur le jeu d'origine (ticket #50) a établi :

- **Copie des couleurs en mémoire vive** : `$0234` à `$0433`, les 256 couleurs dans l'ordre de la console. Une routine à `$93D7` (fichier `0x13D7`) prépare le transfert de ces 512 octets vers la console ; elle est appelée par le code qui suit l'interruption de fin d'image (`20 D7 93`). Qu'elle tourne à chaque image reste à confirmer en jeu, par un essai qui modifie la copie.
- **Noms en clair** : famille du joueur à `$0701`, famille de l'ordinateur à `$06F5`, en ASCII, 12 octets chacune, terminés par des zéros.
- **Têtes des familles** : sprites de la rangée 0 (copie à `$0334`, couleurs d'origine à `0xEA00`). La peau occupe les cases 1 à 4 (d'origine, un dégradé du plus sombre au plus clair) ; les cheveux des cases plus hautes. Les deux familles utilisent la même rangée et ne sont jamais à l'écran ensemble sur l'écran des noms.
- **Corps et vêtements** : dessinés en décor de fond, colorés par d'autres rangées.

Décisions en vigueur concernées : ADR-0003 (le code reste dans `familyfraud.py`), ADR-0007 (90 % de couverture), ADR-0020 (aucune dépendance nouvelle), ADR-0003 (le code ajouté s'écrit en mnémoniques, assemblé par un mini-assembleur en Python ; il remplace ADR-0002).

## Goals / Non-Goals

**Goals:**
- Recolorer peau et cheveux de la famille affichée d'après son nom, à chaque partie, de façon reproductible.
- Activer cela par un réglage de thème, sans rien changer aux thèmes qui ne le demandent pas.
- Tester le calcul et les octets produits sans la ROM.

**Non-Goals:**
- Un catalogue d'allures composé à la main : le tirage est libre, par choix.
- Changer les couleurs des candidats dessinés par un thème (rangées 4 et 5) ou de l'animateur.
- Un assembleur externe : le programme est court ; il s'écrit en mnémoniques, assemblé par le mini-assembleur du générateur (ADR-0003).

## Decisions

**1. Une graine par nom, un générateur pseudo-aléatoire minimal.** La graine est une somme pondérée des lettres du nom (FNV-1a sur 16 bits, par exemple), puis un générateur à décalage (xorshift 16 bits) produit les couleurs. *Pourquoi* : quelques dizaines d'octets de 65816, sans multiplication, et le même calcul s'écrit en trois lignes de Python pour les tests. *Écarté* : une table de hachage en ROM, plus grosse et sans gain.

**2. Les couleurs gardent l'ordre des dégradés.** Pour chaque partie du corps, le programme tire une teinte et en dérive le dégradé (même teinte, luminosités décroissantes), au lieu de tirer chaque case séparément. *Pourquoi* : en tirage libre, une peau verte reste un visage ; quinze couleurs indépendantes donneraient un bruit illisible.

**3. Écrire dans la copie, à chaque image, juste avant le transfert.** Le programme remplace la première instruction de `$93D7` (`lda #$00 ; sta $4300`, 5 octets) par `jsl $01EE40 ; nop` : il fait son travail, refait l'instruction remplacée et revient. La banque 0 n'a pas de place libre ; ce détour n'en demande pas. *Pourquoi* : la copie est renvoyée juste après, donc nos couleurs ne se perdent pas, même si le jeu recharge la rangée depuis la ROM entre-temps. *Coût* : quelques centaines de cycles par image, dans le temps de fin d'image ; à mesurer.

**4. La famille concernée vient de `$08DF`.** Relevée en jeu (tâche 1.2) : 0 pour la famille 1 (nom en `$0701`), non nul pour la famille 2 (nom en `$06F5`), sur l'écran des noms, pendant une réponse et sur l'écran des totaux ; elle garde sa valeur entre deux tours. La rangée 0 ne colorie rien d'autre sur les écrans vus (titre, animateur, tableau) : le programme écrit sans condition. Au face-à-face, les deux candidats partagent la rangée et prennent les couleurs de la dernière famille qui a eu la main ; les distinguer demanderait de changer la rangée de l'un d'eux, ce que cette proposition ne fait pas.

**5. Le générateur calcule les mêmes couleurs.** Le programme est écrit en mnémoniques avec étiquettes et assemblé par le mini-assembleur (ADR-0003). Une fonction `family_colours(name)` en Python reproduit exactement le programme ; les tests comparent ses sorties à des valeurs fixées, et une commande peut afficher l'allure d'un nom. *Pourquoi* : le pipeline n'a pas le jeu ; ce double calcul est la seule vérification automatique possible.

**6. Les vestes viennent avec les cheveux.** Le dessin des familles donne aux vestes les cases 6 à 9, celles des cheveux : elles changent ensemble, sans étape de plus. Les chemises et cravates (case 13) gardent leur couleur ; aucune rangée du décor n'est touchée.

## Risks / Trade-offs

- [La routine `$93D7` ne tourne pas à chaque image, ou seulement quand une couleur change] → le premier essai en jeu le vérifie ; sinon, le programme pose le drapeau qui demande le transfert, à trouver dans le même code.
- [Le temps de fin d'image est déjà plein] → mesurer en jeu ; le programme ne recalcule les couleurs que quand le nom change, et se contente sinon de recopier 30 octets.
- [La variable de la famille affichée est introuvable] → repli : recolorer uniquement d'après le nom du joueur, sur tous les écrans où la rangée 0 sert aux familles.
- [Les dégradés tirés donnent des contrastes illisibles pour certains noms] → borner la luminosité de la case la plus claire et de la plus sombre.
- [Un thème avec des candidats dessinés recolore aussi ses rangées] → non : le programme n'écrit que la rangée 0 (et, plus tard, des rangées de décor identifiées).

## Open Questions

- `$08DF` n'a été vu ni pendant le Fast Money ni dans une partie à deux joueurs.
- Aucune décision en vigueur n'est à revoir.
