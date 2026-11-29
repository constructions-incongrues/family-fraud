# 5. Vue en briques

L'architecture est monolithique (ADR-0003) : un programme et un module par format du jeu.

```mermaid
flowchart TB
  cli["familyfraud.py<br/>commandes build, extract, selftest, check, schema, look, preview, similar<br/>modèle du thème, un patch_* par élément"]
  codec["ffcodec.py<br/>banque de questions"]
  pack["ffpack.py<br/>images compactées"]
  music["ffmusic.py<br/>partitions"]
  sound["ffsound.py<br/>échantillons BRR, WAV"]
  state["ffstate.py<br/>lecture des sauvegardes d'ares"]
  cli --> codec & pack & music & sound
  state --> cli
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
