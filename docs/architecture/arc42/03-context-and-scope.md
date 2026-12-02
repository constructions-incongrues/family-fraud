# 3. Contexte et périmètre

Ce schéma est l'export Mermaid de la vue `contexte` du modèle LikeC4, [`docs/architecture/model/family-fraud.c4`](../model/family-fraud.c4). Pour ouvrir la vue : `npx likec4@1.61.1 start docs/architecture/model`. Il se régénère depuis le modèle ; on ne le modifie pas à la main (ADR-0009 local).

```mermaid
%% Generated from the LikeC4 view: do not edit, regenerate with
%% npx likec4@1.61.1 gen mermaid -o <dir> docs/architecture/model, then drop icon: "fa:user" (no icon pack on GitHub)
graph TB
  Author@{ shape: rounded, label: "Auteur d'un thème" }
  Players@{ shape: rounded, label: "Joueurs" }
  FamilyFraud@{ shape: rectangle, label: "Family Fraud" }
  Game@{ shape: disk, label: "Copie du jeu" }
  ThemeFolder@{ shape: disk, label: "Dossier de thème" }
  Emulator@{ shape: rectangle, label: "Émulateur" }
  CustomRom@{ shape: disk, label: "ROM personnalisée" }
  Author -. "`écrit`" .-> ThemeFolder
  Players -. "`jouent`" .-> Emulator
  Emulator -. "`charge`" .-> CustomRom
  Author -. "`[...]`" .-> FamilyFraud
  FamilyFraud -. "`lit`" .-> Game
  FamilyFraud -. "`lit (build), écrit (extract)`" .-> ThemeFolder
  FamilyFraud -. "`écrit (build)`" .-> CustomRom
  FamilyFraud -. "`lit et modifie les
sauvegardes d'ares`" .-> Emulator
  classDef primary fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class FamilyFraud,Game,ThemeFolder,Emulator,CustomRom primary
  linkStyle 0,1,2,3,4,5,6,7 stroke:#8D8D8D,stroke-dasharray:8 4
```

| Voisin | Ce qui passe |
|---|---|
| Auteur d'un thème | Écrit le dossier de thème ; lit les messages de `check` et de `build`. |
| Copie du jeu | Lue, jamais modifiée sur place. |
| ROM personnalisée | Écrite par `build` ; reste chez son auteur. |
| Émulateur | Hors périmètre : seul ares a été essayé. |

Hors périmètre : distribuer une ROM, un autre jeu, une interface web, un éditeur graphique de thème.
