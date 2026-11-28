# 10. Exigences de qualité

| Scénario | Mesure | Comment c'est vérifié |
|---|---|---|
| Un auteur se trompe de clé ou de valeur dans `theme.json`. | L'outil s'arrête avant d'écrire, une ligne par problème avec le fichier et la clé. | `tests/test_theme.py`, sur le pipeline. |
| On modifie un codec. | Au moins 90 % des lignes des quatre codecs restent couvertes, sans le jeu. | `coverage report`, job `test`. |
| On refabrique le jeu d'origine depuis son extraction. | Même contenu : questions, textes, musiques, sons, décors, images, couleurs. | `selftest`, à la main, sur le poste. |
| Une question de thème comporte des minuscules. | Elle s'affiche entière en jeu. | `test_a_lower_case_space_is_not_written_as_the_end_marker`. |
| Un thème dépasse la place d'un élément. | Arrêt avec l'élément et le dépassement, aucune ROM écrite. | Assertions des `patch_*` ; pas encore de test. |
