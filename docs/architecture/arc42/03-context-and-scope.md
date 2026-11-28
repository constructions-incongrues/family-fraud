# 3. Contexte et périmètre

```mermaid
flowchart LR
  auteur([Auteur d'un thème]) -- écrit --> theme[(Dossier de thème<br/>theme.json, PNG, MIDI, WAV)]
  rom[(Sa copie du jeu<br/>Family Feud USA .sfc)] --> ff[Family Fraud<br/>generator/familyfraud.py]
  theme --> ff
  ff -- build --> out[(ROM personnalisée .sfc)]
  ff -- extract --> theme
  out --> emu[Émulateur<br/>ares]
  joueurs([Joueurs]) -- jouent --> emu
```

| Voisin | Ce qui passe |
|---|---|
| Auteur d'un thème | Écrit le dossier de thème ; lit les messages de `check` et de `build`. |
| Copie du jeu | Lue, jamais modifiée sur place. |
| ROM personnalisée | Écrite par `build` ; reste chez son auteur. |
| Émulateur | Hors périmètre : seul ares a été essayé. |

Hors périmètre : distribuer une ROM, un autre jeu, une interface web, un éditeur graphique de thème.
