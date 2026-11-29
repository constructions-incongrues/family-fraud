# 11. Risques et dette technique

| Risque ou dette | Effet | Suite |
|---|---|---|
| Les tests tournent sur un jeu synthétique, pas sur le vrai : ils vérifient la logique de chaque élément, pas que le jeu d'origine est lu correctement. | Une adresse fausse ou un format mal compris ne se voit qu'avec `selftest` ou en jouant. | Lancer `selftest` à la main avant une version. |
| Essayé sur un seul poste et un seul émulateur (ares). | Fragilité ailleurs, crainte nommée par le mainteneur. | Objectif « faire tenir l'outil ailleurs ». |
| Place très comptée dans la ROM. | Certains thèmes ne tiendront pas. | Limites annoncées dans le README ; agrandir la ROM est écarté. |
| Éléments réglables jamais vus en jeu : fond de l'écran des familles, logo de l'éditeur, MIDI extrait puis réinjecté. | Un défaut peut passer inaperçu. | Objectif « lever les limites restantes ». |
| Dans une partie à deux familles, la famille 2 est dessinée avec la rangée de sprites 4, que les thèmes à candidats dessinés occupent aussi. | Avec un tel thème, la famille 2 garde des couleurs qui ne sont pas les siennes. | Chercher une rangée libre pour les candidats dessinés. |
| La pull request de version, ouverte par le jeton du workflow, ne déclenche pas les contrôles. | Elle ne peut pas être fusionnée sans geste manuel. | Fermer et rouvrir, ou un jeton d'application (revoir ADR-0015). |
| La relecture des banques dépend d'une session du mainteneur, et ses seuils (10 lettres, 60 points) viennent de quelques parties. | Une pull request de banque non relue n'est pas bloquée par la relecture ; un seuil mal réglé bloque de bonnes questions. | Le ruleset bloque sur les fils ouverts ; les seuils se changent dans `banks/GUIDE.md` après l'essai d'écriture. |
| Les crédits d'un thème sont déclaratifs et facultatifs ; aucune règle ne vise les photos de vraies personnes. | Un fichier mal crédité ou le visage d'un proche publié sans son accord passent si la relecture ne les voit pas. | Critère T2 du guide des thèmes ; chacun répond de son thème, par choix du mainteneur. |
| Les sauvegardes de référence de l'essai en jeu vivent hors du dépôt (`rom/states/`). | Elles ne se partagent pas : chaque machine doit les reprendre en jouant. | La skill dit comment les prendre et `ffstate.py` comment les lire. |
