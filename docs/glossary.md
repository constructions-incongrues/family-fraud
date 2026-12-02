# Glossaire

Les mots du dépôt, et ceux qu'on n'écrit pas ([ADR-0028](adr/engineering/ADR-0028-writing.md)). Vale refuse en CI toute forme de la colonne `avoid french`. Après chaque modification, régénérer les styles :

```sh
npx --no-install ontrack-engineering-glossary docs/glossary.md
```

| english | french | avoid french | definition |
| --- | --- | --- | --- |
| ROM | ROM | | le fichier `.sfc`, copie de la cartouche du jeu |
| theme | thème | | dossier de fichiers (`theme.json`, PNG, MIDI, WAV) qui décrit une version personnalisée |
| edition | édition | | un thème fini et jouable ; Family Fraud est la première |
| series A | série A | | les questions des manches principales (1 536 places) |
| series B | série B | | les questions du Fast Money (512 places) |
| token | jeton | | morceau de texte (une lettre, un groupe de lettres, SHIFT, LOCK, la fin d'entrée) que le jeu code en 3 à 8 bits |
| SHIFT | SHIFT | | jeton qui met en minuscule le caractère suivant |
| LOCK | LOCK | | jeton qui met tout en minuscule jusqu'au prochain LOCK |
| packed block | bloc compacté | | images stockées compressées, que `ffpack` décompacte |
| BRR | BRR | | format des échantillons sonores de la console : blocs de 9 octets pour 16 échantillons |
| sheet | planche | | image PNG de tous les motifs d'un jeu de tuiles, pour les modifier |
| bank | banque | | fichier JSON de questions, dans une langue, que les thèmes choisissent et fusionnent |
| variant | variante | | autre forme acceptée d'une réponse, séparée par `/` : `BANANE/BANANES` |
| LoROM | LoROM | | organisation de la mémoire de la cartouche : banques de 32 Ko |
| commit | commit | | un changement enregistré dans l'historique |
| epic | epic | épopée, épopées | un groupe de tickets qui partagent un but |
| fork | fork | bifurcation, bifurcations | une copie d'un dépôt chez un autre propriétaire |
| gate | gate | contrôle d'approbation, contrôles d'approbation, contrôle de déploiement | une vérification obligatoire qu'un changement passe avant d'aller plus loin |
| merge request | merge request | requête de fusion, requêtes de fusion, demande de fusion, demandes de fusion | la pull request de GitLab |
| push | push | poussée, poussées | l'envoi de commits vers un dépôt distant |
| snippet | snippet | extrait de code, extraits de code | un morceau de code partagé seul |
| webhook | webhook | crochet Web, crochets Web | un appel que la forge fait quand un événement survient |
| address an issue | résoudre un problème | adresser un problème | |
| make sense | avoir du sens | faire du sens | |
| put the emphasis on | mettre l'accent sur | mettre l'emphase sur, mettre l’emphase sur | |
| focus on | se concentrer sur | mettre le focus sur | |
| assume that | présumer que | assumer que | |
| capitalize on | tirer parti de | capitaliser sur | |
| be in charge of | être chargé de | être en charge de, est en charge de, sont en charge de | |
| update | mettre à jour | mettre à date, mis à date | |
| to date | jusqu'à présent | jusqu'à date, jusqu’à date | |
| align with | aligner sur | aligner avec, aligné avec | |
| legacy code | code hérité | code legacy | |
