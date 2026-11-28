# 7. Vue de déploiement

Rien n'est déployé (ADR-0012, ADR-0027). L'outil tourne là où on le clone.

```mermaid
flowchart LR
  subgraph poste["Poste de l'auteur d'un thème"]
    uv[uv et Python 3.12+] --> ff[familyfraud.py]
    jeu[(Sa copie du jeu)] --> ff
    ff --> sfc[(ROM fabriquée)] --> ares[Émulateur]
  end
  subgraph github["GitHub, constructions-incongrues/family-fraud"]
    ci[ci : test, audit, scan]
    codeql[codeql]
    release[release : release-please, inventaire CycloneDX]
  end
  poste -- pull request --> github
```

| Nœud | Contenu | Remarque |
|---|---|---|
| Poste | Le dépôt cloné, la copie du jeu, `mise` pour les outils de contrôle, les crochets `.githooks`. | Seul endroit où le jeu existe. |
| GitHub Actions | Tests, audit des workflows, recherche de failles, CodeQL, versions. | Jamais de ROM ; `selftest` n'y tourne pas. |
| Versions GitHub | Code source et inventaire CycloneDX. | Jamais de ROM, ni de contenu extrait. |
