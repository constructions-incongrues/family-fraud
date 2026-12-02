# 7. Vue de déploiement

Rien n'est déployé (ADR-0012, ADR-0027). L'outil tourne là où on le clone.

Ce schéma est l'export Mermaid de la vue `deploiement` du modèle LikeC4, [`docs/architecture/model/family-fraud.c4`](../model/family-fraud.c4). Pour ouvrir la vue : `npx likec4@1.61.1 start docs/architecture/model`. Il se régénère depuis le modèle ; on ne le modifie pas à la main (ADR-0009 local).

```mermaid
%% Generated from the LikeC4 view: do not edit, regenerate with
%% npx likec4@1.61.1 gen mermaid -o <dir> docs/architecture/model, then drop icon: "fa:user" (no icon pack on GitHub)
graph TB
  subgraph Workstation["`Poste de l'auteur d'un thème`"]
    subgraph Workstation.Python["`uv et Python 3.12+`"]
      Workstation.Python.Generator@{ shape: rectangle, label: "Générateur" }
    end
    Workstation.Game@{ shape: disk, label: "Copie du jeu" }
    Workstation.Emulator@{ shape: rectangle, label: "Émulateur" }
    Workstation.CustomRom@{ shape: disk, label: "ROM personnalisée" }
  end
  subgraph Github["`GitHub, constructions-incongrues/family-fraud`"]
    Github.Ci@{ shape: rectangle, label: "ci" }
    Github.Codeql@{ shape: rectangle, label: "codeql" }
    Github.Release@{ shape: rectangle, label: "release" }
  end
  Workstation.Python.Generator -. "`lit`" .-> Workstation.Game
  Workstation.Python.Generator -. "`écrit (build)`" .-> Workstation.CustomRom
  Workstation.Python.Generator -. "`lit et modifie les
sauvegardes d'ares`" .-> Workstation.Emulator
  Workstation.Emulator -. "`charge`" .-> Workstation.CustomRom
  Workstation -. "`pull request`" .-> Github
  classDef primary fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class Workstation.Python.Generator,Workstation.Game,Workstation.Emulator,Workstation.CustomRom,Github.Ci,Github.Codeql,Github.Release primary
  linkStyle 0,1,2,3,4 stroke:#8D8D8D,stroke-dasharray:8 4
```

| Nœud | Contenu | Remarque |
|---|---|---|
| Poste | Le dépôt cloné, la copie du jeu, `mise` pour les outils de contrôle, les crochets `.githooks`. | Seul endroit où le jeu existe. |
| GitHub Actions | Tests, audit des workflows, recherche de failles, CodeQL, versions. | Jamais de ROM ; `selftest` n'y tourne pas. |
| Versions GitHub | Code source et inventaire CycloneDX. | Jamais de ROM, ni de contenu extrait. |
