## Context

Les banques existent depuis la 0.3.0 (`banks/<langue>/*.json`, spec `question-banks`, ADR-0001) : `check` valide leur forme et le pipeline bloque une banque fautive. Il n'y a qu'une banque, `banks/fr/family-fraud.json` (5 questions principales, 4 de Fast Money), d'un seul auteur.

Décisions en vigueur concernées :
- **ADR-0017 (engineering), outillage d'agent** : Claude Code est l'hôte déclaré ; les plugins passent par la marketplace du dépôt, épinglés à un commit ; une skill qu'aucune marketplace ne publie se copie dans `.claude/skills/<nom>/` et se relit comme du code.
- **ADR-0022 (engineering), revue et fusion** : `review.by: agent`, 0 approbation ; l'agent n'approuve jamais une pull request, sous aucun compte. `.claude/settings.json` l'applique en refusant `gh pr review`.
- **ADR-0026 (engineering), identité de l'agent** : `maintainer` ; ce que l'agent publie l'est sous le compte du mainteneur.
- **ADR-0015 (engineering), secrets** : aucun secret dans le dépôt ni dans le pipeline.
- **ADR-0023 (engineering), licence** : MIT, déclarée dans `pyproject.toml` et `LICENSE`.

Ce qui a été tranché pendant la séance du 2026-11-29 (ticket #57) : l'agent propose, la personne donne les points ; pas de ton imposé ; banques communes ; revue bloquante publiée par la session du mainteneur ; doublons de sens en conseil ; licence CC BY-SA 4.0.

## Goals / Non-Goals

**Goals:**
- Faire passer une banque de quelques questions à quelques centaines, avec la personne qui garde la main sur les points.
- Un seul endroit où les critères de jouabilité sont écrits, lisible par un humain et cité par l'agent.
- Une relecture des banques proposées qui bloque sur des critères écrits, jamais sur un goût.

**Non-Goals:**
- Changer le format d'une banque ou les règles de `check`.
- Faire tourner un modèle dans le pipeline (il faudrait un secret, contre ADR-0015).
- Imposer un ton ou un style aux banques.
- Générer des points : l'agent n'en propose aucun.
- Comparer au jeu d'origine ailleurs que sur une machine qui a le jeu extrait (`themes/original/`, ignoré par git).

## Decisions

**1. Le guide est la source, la skill y renvoie.** `banks/GUIDE.md` énonce les critères, numérotés (C1, C2…), chacun avec un exemple bon et un mauvais. La skill le lit au lieu de les recopier, et `check` reste la seule source des règles mécaniques. *Pourquoi* : un contributeur sans Claude Code lit la même chose que l'agent, et une relecture cite un numéro qu'on peut ouvrir. *Écarté* : des critères écrits dans la skill seule, illisibles hors de Claude Code et qui dériveraient du guide.

**2. Critères de départ, tirés des parties jouées.** C1 sondage, pas quiz (beaucoup de réponses plausibles) ; C2 réponses courtes : la meilleure réponse, ou une de ses variantes, tient en 10 lettres, parce que la grille coûte environ une seconde par lettre et que le compteur donne 45 secondes ; C3 variantes : pluriel, synonyme courant, mot sans article, saisie sans accent ; C4 points décroissants, somme au plus 100, meilleure réponse au plus 60 ; C5 rien du jeu d'origine ni de l'émission ; C6 (conseil) pas de doublon de sens avec une autre banque du dépôt ; C7 (conseil, ajouté pendant l'essai d'écriture) pas de réponse qui s'en prend à un groupe de personnes. *Pourquoi ces seuils* : 10 lettres tient en une dizaine de secondes avec les déplacements, 60 laisse de la place aux autres réponses ; ce sont des points de départ que le guide pourra changer par pull request.

**3. La skill vit dans `.claude/skills/bank-curation/`.** Écrite dans ce dépôt, relue comme du code, chargée sans installation par quiconque ouvre le dépôt avec Claude Code. *Écarté* : un plugin de la marketplace du dépôt, qui demanderait `claude plugin install` à chaque contributeur et un épinglage à un commit qui n'a pas de sens pour un fichier du même dépôt. *Lecture d'ADR-0017* : sa règle 3 vise les skills copiées d'ailleurs ; une skill écrite ici n'a ni tag ni empreinte à vérifier, la relecture de sa pull request en tient lieu.

**4. Écrire : tableau dans la conversation, points donnés par la personne.** La skill propose un lot de questions (réponses candidates et variantes, sans points) ; la personne répond avec les points, question par question, ou écarte une question ; la skill écrit dans la banque choisie les seules questions qui ont reçu leurs points, ajoute « Claude » à `authors` s'il manque, puis lance `check`. *Écarté* : un fichier brouillon à compléter, un format de plus à maintenir.

**5. Accueillir : des commentaires de ligne, jamais une approbation.** Pour un défaut bloquant (C1 à C5), la session publie un commentaire attaché à la ligne de la banque, par `gh api repos/{dépôt}/pulls/{n}/comments`, qui cite le critère et propose une correction. Ce point d'accès ne sait pas approuver, ce qui tient la règle d'ADR-0022 sans toucher au refus de `gh pr review` dans `.claude/settings.json`. Le ruleset de `main` ajoute `required_review_thread_resolution` à sa règle `pull_request` : un fil ouvert empêche la fusion, et il se ferme quand le défaut est corrigé ou quand le mainteneur le juge sans objet. Les doublons de sens (C6) vont dans un commentaire général (`gh pr comment`), qui ne crée pas de fil. *Écarté* : `gh pr review --request-changes`, qui demanderait d'assouplir le refus de `gh pr review` et ne bloque pas avec 0 approbation exigée ; un job du pipeline qui appelle un modèle (secret, coût par pull request).

**6. Comparer au jeu d'origine, localement et sans rien publier.** La skill lit `themes/original/questions.json` s'il existe, cherche les questions de la banque qui en reprennent une (même texte une fois les mots vides retirés, ou même sens), et ne cite jamais que la question de la banque. Sans ce fichier, elle le dit et passe le critère C5 à la personne.

**7. Licence CC BY-SA 4.0 pour `banks/`, MIT pour le reste.** `banks/LICENSE` porte le texte de la licence ; le guide et le README le disent. Le code reste sous MIT et `pyproject.toml` continue de déclarer MIT : le paquet, c'est le générateur. *Pourquoi* : une question est une œuvre, pas du code ; CC BY-SA garde les banques dérivées libres. Décision durable, consignée dans un ADR du dépôt.

## Risks / Trade-offs

- [Un critère mal réglé (10 lettres, 60 points) bloque de bonnes questions] → les seuils sont dans le guide, qui se change par pull request ; le mainteneur peut résoudre un fil qu'il juge sans objet.
- [L'agent se trompe et bloque à tort] → il ne bloque que sur un critère écrit, cité dans le commentaire ; le contributeur peut répondre dans le fil, et le mainteneur trancher.
- [La règle « résoudre les conversations » s'applique à toutes les pull requests, pas seulement aux banques] → les autres pull requests n'ont pas de fil aujourd'hui (revue par l'agent, aucun commentaire de ligne) ; si cela gêne, le blocage se reporte sur une étiquette.
- [Les banques communes perdent leur voix d'origine] → c'est le choix fait ; la revue tient la jouabilité, pas le ton.
- [Relicencier une banque après des contributions extérieures demanderait l'accord de tous] → la licence change maintenant, tant que `family-fraud.json` n'a qu'un auteur.

## Migration Plan

1. Écrire `banks/GUIDE.md` et `banks/LICENSE` ; changer la licence de `family-fraud.json` (même auteur) ; mettre le README à jour.
2. Écrire la skill ; l'essayer en écrivant 30 questions pour la banque Family Fraud, compter celles que l'auteur garde.
3. Activer `required_review_thread_resolution` sur le ruleset de `main` ; essayer la relecture sur une pull request de banque.

Retour arrière : désactiver la règle du ruleset ; retirer la skill ; la licence, elle, ne se retire pas pour ce qui a déjà été publié.

## Essai d'écriture (2026-11-29)

30 questions proposées en trois lots, 26 gardées, une corrigée. Ce qu'il a appris :

- **Les points** : l'auteur a demandé à l'agent de les proposer et les a validés ; la skill le permet désormais, sans jamais écrire un point non validé.
- **La validation** se fait mieux question par question (garder, écarter, corriger) que sur un tableau entier.
- **C5** écarte avant proposition environ un brouillon sur trois : beaucoup de questions évidentes existent déjà dans le jeu d'origine.
- **C2 et C4** n'ont rien bloqué : les seuils (10 lettres, 60 points) restent.
- **Une correction de contenu** (`BELLE MERE` seule) a donné le critère C7, en conseil.

## Open Questions
- Faut-il garder le blocage par fils pour toutes les pull requests, ou le réserver aux banques par une étiquette ? À revoir à la première gêne.
