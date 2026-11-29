# 6. Vue d'exécution

## Fabriquer un jeu

```mermaid
sequenceDiagram
  actor A as Auteur
  participant G as familyfraud.py build
  participant T as read_theme
  participant P as patch_* (un par élément)
  participant R as lecteurs indépendants
  A->>G: dossier de thème, ROM d'origine, sortie
  G->>T: theme.json et fichiers nommés
  T-->>G: thème validé, ou arrêt avec une ligne par problème
  G->>G: load : vérifie l'en-tête et la taille de la ROM
  loop chaque clé présente
    G->>P: copie de la ROM, ROM d'origine, valeur
    P-->>G: zone réécrite, ou arrêt si elle ne tient pas
  end
  G->>G: fix_checksum
  G->>R: relire logo, chansons, 2 048 questions
  G-->>A: ROM écrite et liste de ce qui a changé
```

## Les couleurs des familles, dans le jeu

Avec `family_colours`, le programme ajouté s'exécute à chaque image, juste avant que le jeu envoie ses couleurs à la console.

```mermaid
sequenceDiagram
  participant N as fin d'image du jeu
  participant C as programme ajouté ($01:EE40)
  participant M as copie des couleurs ($0234)
  N->>C: jsl, à la place de « lda #$00 ; sta $4300 » ($00:93D7)
  C->>C: $0828 dit combien de familles jouent
  C->>C: une famille : $08DF dit laquelle a la main (nom en $0701 ou $070E)
  C->>C: graine sur les lettres du nom, xorshift 16 bits
  C->>M: rangée de sprites 0, cases 1-4 (peau) et 6-9 (cheveux, vestes)
  C->>M: deux familles : famille 1 en rangée 0, famille 2 en rangée 4 (sauf thème à candidats dessinés)
  C-->>N: refait l'instruction remplacée, rtl
  N->>N: transfert des 512 octets vers la console
```

Le calcul est refait à chaque image : il coûte quelques milliers de cycles, sans effet visible en jeu (60 images par seconde dans ares).

## Vérifier l'aller-retour (`selftest`)

`extract` écrit le jeu en thème dans un dossier temporaire, `build` le refabrique, puis la commande compare questions, textes, noms, décors, couleurs, planches, sons et instruments, images compactées et chansons. Les octets de disposition peuvent différer ; le contenu, non.
