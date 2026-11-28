# 2. Contraintes

| Contrainte | Origine | Conséquence |
|---|---|---|
| Le jeu et sa marque appartiennent à des tiers. | Droit d'auteur | Aucune ROM, d'origine ou fabriquée, ni aucun contenu extrait n'entre dans le dépôt ; `.gitignore` les exclut. Exception choisie : le décor du studio retouché. |
| Une seule ROM est connue : 512 Ko, SHA-1 `3f20c2c8749ccee3a53732b41ae026bf3aaa2158`. | Le jeu | `load` refuse tout autre fichier ; toutes les adresses sont celles de cette version. |
| La ROM ne grandit pas. Chaque élément retourne dans la place de l'original. | Choix de conception (agrandir la ROM est écarté par la stratégie) | Limites dures : environ 24 Ko libres en tout, moins de 1 Ko pour les sons, presque aucune forme nouvelle dans les décors. |
| Le format de chaque élément est propre au jeu et a été décodé à la main. | Le jeu | Rien n'est réutilisable pour un autre jeu (voir l'anti-persona). |
| Python 3.12 ou plus, pydantic seule dépendance à l'exécution. | ADR-0004, ADR-0005 | Le générateur se lance par `uv run`. |
| Le pipeline n'a jamais le jeu. | Droit d'auteur | Les tests unitaires travaillent sur des données fabriquées ; `selftest` se lance à la main. |
| Une seule personne maintient le dépôt. | Organisation | Conventions décidées dans `docs/adr/engineering/`, fusion confiée à l'agent quand les contrôles sont verts (ADR-0022). |
