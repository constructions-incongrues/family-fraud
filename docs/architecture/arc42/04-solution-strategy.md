# 4. Stratégie de solution

- **Décoder chaque format du jeu, puis le réécrire en place.** Questions (code de Huffman à 65 jetons), images compactées (dix opérations et un dictionnaire), partitions, échantillons BRR, palettes, cartes d'écran. Chaque format a son lecteur et son écrivain, dans un module par format.
- **Partir de la ROM d'origine et ne toucher que ce que le thème nomme.** `build` copie la ROM puis applique, clé par clé, ce que `theme.json` demande ; une clé absente laisse l'original.
- **Valider avant d'écrire.** Le modèle du thème (`read_theme`) refuse une clé inconnue, une valeur hors limites ou un fichier introuvable avant toute modification (ADR-0005).
- **Se relire soi-même.** Après fabrication, `build` relit le logo, chaque chanson et chaque question avec les lecteurs indépendants ; `selftest` fait l'aller-retour complet sur le vrai jeu.
- **Rester dans la place de l'original.** Quand un élément ne tient pas, l'outil le dit avec la taille en trop plutôt que de déplacer des blocs.
