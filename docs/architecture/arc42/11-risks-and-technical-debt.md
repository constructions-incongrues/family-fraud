# 11. Risques et dette technique

| Risque ou dette | Effet | Suite |
|---|---|---|
| Les tests tournent sur un jeu synthétique, pas sur le vrai : ils vérifient la logique de chaque élément, pas que le jeu d'origine est lu correctement. | Une adresse fausse ou un format mal compris ne se voit qu'avec `selftest` ou en jouant. | Lancer `selftest` à la main avant une version. |
| Essayé sur un seul poste et un seul émulateur (ares). | Fragilité ailleurs, crainte nommée par le mainteneur. | Objectif « faire tenir l'outil ailleurs ». |
| Place très comptée dans la ROM. | Certains thèmes ne tiendront pas. | Limites annoncées dans le README ; agrandir la ROM est écarté. |
| Éléments réglables jamais vus en jeu : fond de l'écran des familles, logo de l'éditeur, MIDI extrait puis réinjecté. | Un défaut peut passer inaperçu. | Objectif « lever les limites restantes ». |
| Le programme des couleurs des familles s'exécute à chaque image et lit des variables du jeu relevées sur quelques sauvegardes. | Un écran jamais vu (Fast Money, partie à deux joueurs) pourrait prendre les couleurs de l'autre famille. | Le réglage est désactivé par défaut ; ajouter les écrans à la table de la section 8 quand on les voit. |
| La pull request de version, ouverte par le jeton du workflow, ne déclenche pas les contrôles. | Elle ne peut pas être fusionnée sans geste manuel. | Fermer et rouvrir, ou un jeton d'application (revoir ADR-0015). |
