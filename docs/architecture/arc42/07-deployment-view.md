# 7. Vue de déploiement

Rien n'est déployé (ADR-0012, ADR-0027). L'outil tourne là où on le clone.

Le schéma est la vue `deploiement` du modèle LikeC4, [`docs/architecture/model/family-fraud.c4`](../model/family-fraud.c4). Pour l'afficher : `npx likec4@1.61.1 start docs/architecture/model`. GitHub ne lit pas les fichiers `.c4` (ADR-0009 local).

| Nœud | Contenu | Remarque |
|---|---|---|
| Poste | Le dépôt cloné, la copie du jeu, `mise` pour les outils de contrôle, les crochets `.githooks`. | Seul endroit où le jeu existe. |
| GitHub Actions | Tests, audit des workflows, recherche de failles, CodeQL, versions. | Jamais de ROM ; `selftest` n'y tourne pas. |
| Versions GitHub | Code source et inventaire CycloneDX. | Jamais de ROM, ni de contenu extrait. |
