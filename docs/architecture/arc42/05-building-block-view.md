# 5. Vue en briques

L'architecture est monolithique (ADR-0003) : un programme et un module par format du jeu.

Ce schéma est l'export Mermaid de la vue `briques` du modèle LikeC4, [`docs/architecture/model/family-fraud.c4`](../model/family-fraud.c4). Pour ouvrir la vue : `npx likec4@1.61.1 start docs/architecture/model`. Il se régénère depuis le modèle ; on ne le modifie pas à la main (ADR-0009 local).

```mermaid
%% Generated from the LikeC4 view: do not edit, regenerate with
%% npx likec4@1.61.1 gen mermaid -o <dir> docs/architecture/model, then drop icon: "fa:user" (no icon pack on GitHub)
graph TB
  Author@{ shape: rounded, label: "Auteur d'un thème" }
  subgraph FamilyFraud["`Family Fraud`"]
    FamilyFraud.ThemeSkill@{ shape: rectangle, label: "Skill theme-curation" }
    FamilyFraud.BankSkill@{ shape: rectangle, label: "Skill bank-curation" }
    FamilyFraud.GeneratorState@{ shape: rectangle, label: "ffstate.py" }
    FamilyFraud.Guides@{ shape: doc, label: "Guides" }
    FamilyFraud.GeneratorCli@{ shape: rectangle, label: "familyfraud.py" }
    FamilyFraud.Banks@{ shape: disk, label: "Banques de questions" }
    FamilyFraud.Themes@{ shape: disk, label: "Thèmes du dépôt" }
    FamilyFraud.Schemas@{ shape: disk, label: "Schémas JSON" }
    FamilyFraud.GeneratorCodec@{ shape: rectangle, label: "ffcodec.py" }
    FamilyFraud.GeneratorPack@{ shape: rectangle, label: "ffpack.py" }
    FamilyFraud.GeneratorMusic@{ shape: rectangle, label: "ffmusic.py" }
    FamilyFraud.GeneratorSound@{ shape: rectangle, label: "ffsound.py" }
  end
  Emulator@{ shape: rectangle, label: "Émulateur" }
  Game@{ shape: disk, label: "Copie du jeu" }
  ThemeFolder@{ shape: disk, label: "Dossier de thème" }
  CustomRom@{ shape: disk, label: "ROM personnalisée" }
  Author -. "`demande un thème`" .-> FamilyFraud.ThemeSkill
  Author -. "`demande des questions`" .-> FamilyFraud.BankSkill
  FamilyFraud.BankSkill -. "`écrit`" .-> FamilyFraud.Banks
  FamilyFraud.ThemeSkill -. "`écrit`" .-> FamilyFraud.Themes
  FamilyFraud.ThemeSkill -. "`cite T1 à T6`" .-> FamilyFraud.Guides
  FamilyFraud.BankSkill -. "`cite C1 à C6`" .-> FamilyFraud.Guides
  Author -. "`lance check, build,
extract, preview`" .-> FamilyFraud.GeneratorCli
  FamilyFraud.ThemeSkill -. "`lance check, build, preview`" .-> FamilyFraud.GeneratorCli
  FamilyFraud.BankSkill -. "`lance check`" .-> FamilyFraud.GeneratorCli
  FamilyFraud.GeneratorCli -. "`valide, fusionne les questions`" .-> FamilyFraud.Banks
  FamilyFraud.GeneratorCli -. "`valide, fabrique`" .-> FamilyFraud.Themes
  FamilyFraud.GeneratorCli -. "`imprime`" .-> FamilyFraud.Schemas
  FamilyFraud.GeneratorCli -. "`lit`" .-> Game
  FamilyFraud.GeneratorCli -. "`lit (build), écrit (extract)`" .-> ThemeFolder
  FamilyFraud.GeneratorCli -. "`écrit (build)`" .-> CustomRom
  FamilyFraud.GeneratorState -. "`lit et modifie les
sauvegardes d'ares`" .-> Emulator
  FamilyFraud.GeneratorCli -. "`questions`" .-> FamilyFraud.GeneratorCodec
  FamilyFraud.GeneratorCli -. "`images`" .-> FamilyFraud.GeneratorPack
  FamilyFraud.GeneratorCli -. "`partitions`" .-> FamilyFraud.GeneratorMusic
  FamilyFraud.GeneratorCli -. "`échantillons`" .-> FamilyFraud.GeneratorSound
  FamilyFraud.GeneratorState -. "`lit les images et les couleurs`" .-> FamilyFraud.GeneratorCli
  FamilyFraud.GeneratorState -. "`décompacte`" .-> FamilyFraud.GeneratorPack
  Author -. "`écrit`" .-> ThemeFolder
  classDef primary fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class FamilyFraud.ThemeSkill,FamilyFraud.BankSkill,FamilyFraud.GeneratorState,FamilyFraud.Guides,Emulator,FamilyFraud.GeneratorCli,FamilyFraud.Banks,FamilyFraud.Themes,FamilyFraud.Schemas,Game,ThemeFolder,CustomRom,FamilyFraud.GeneratorCodec,FamilyFraud.GeneratorPack,FamilyFraud.GeneratorMusic,FamilyFraud.GeneratorSound primary
  linkStyle 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22 stroke:#8D8D8D,stroke-dasharray:8 4
```

| Brique | Rôle | Interface |
|---|---|---|
| `familyfraud.py` | Lit un thème, applique chaque élément, extrait un jeu, vérifie l'aller-retour. Deux tiers du code. | Ligne de commande ; `read_theme`, `build`, `extract`, `selftest`. |
| `banks/<langue>/*.json` | Les banques de questions, partagées entre thèmes ; validées par le modèle `Bank` de `familyfraud.py`, sans la ROM. Sous licence CC BY-SA 4.0 (ADR-0004 du dépôt). | Format décrit par `bank.schema.json`. |
| `banks/GUIDE.md` | Les critères de jouabilité d'une question, numérotés C1 à C6 ; ce qu'une relecture cite. | Lu par les personnes et par la skill. |
| `themes/GUIDE.md` | Les critères d'un thème réussi et publiable, T1 à T6, et la forme des crédits. | Lu par les personnes et par la skill. |
| `.claude/skills/theme-curation/` | Skill Claude Code : créer un thème à partir d'une idée (élément par élément), le relire, l'essayer en jeu avec des sauvegardes de référence (`rom/states/`, hors du dépôt), relire une pull request de thème. | Gestes décrits dans son `SKILL.md`. |
| `.claude/skills/bank-curation/` | Skill Claude Code : écrire des questions (l'agent propose, la personne donne les points), relire une banque, relire une pull request de banque. Ne touche pas au générateur. | Gestes décrits dans son `SKILL.md`. |
| `ffcodec.py` | Encode et décode une question, ajuste la table de jetons, calcule la somme de contrôle. | `decode`, `encode`, `best_tokens`, `write_tables`, `entry_offset`, `fix_checksum`. |
| `ffpack.py` | Décompacte et compacte un bloc d'images. | `unpack`, `pack`, `find_blocks`. |
| `ffmusic.py` | Lit la table des chansons et leurs motifs. | `songs`, `parse_song`, `parse_pattern`. |
| `ffsound.py` | Codec BRR, WAV, réimplantation des échantillons. | `decode`, `encode`, `read_wav`, `write_wav`, `rebuild`. |
| `ffstate.py` | Outil d'étude : lit la mémoire vidéo, les sprites et les couleurs d'une sauvegarde d'ares, et modifie une sauvegarde (scores, temps de réponse, famille qui a la main) pour sauter à un moment de la partie ; donne les touches d'ares qui tapent un mot sur la grille. Ne sert pas à fabriquer. | `read`, `edit`, `keys`, et `ffstate.py edit`, `ffstate.py keys`. |

| Code ajouté au jeu | Deux courts programmes 65816 écrits en mnémoniques dans `familyfraud.py` et assemblés par son mini-assembleur (`assemble`, ADR-0003) : les options au démarrage, les couleurs des familles à chaque image. Chacun a son double en Python (`option_code`, `family_colours`) que les tests comparent. | `assemble(lignes, adresse)`, `patch_settings`, `patch_family_colours`. |

Les modules de format n'importent pas `familyfraud.py`, sauf `ffstate.py`.
