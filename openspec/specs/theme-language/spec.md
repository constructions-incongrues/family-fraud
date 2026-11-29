# theme-language Specification

## Purpose
Laisser un thème déclarer sa langue (français ou anglais), qui décide des lettres accentuées dessinées dans la police du jeu et des banques de questions qu'il peut choisir.

## Requirements

### Requirement: Langue déclarée par le thème
Un thème SHALL pouvoir déclarer `"language": "fr"` ou `"language": "en"`. Sans déclaration, la langue SHALL être `fr`, pour que les thèmes existants se fabriquent comme avant.

#### Scenario: Thème sans langue
- **WHEN** un thème ne déclare pas de langue
- **THEN** il est traité comme `fr`

#### Scenario: Langue inconnue refusée
- **WHEN** un thème déclare `"language": "de"`
- **THEN** `check` le refuse et cite les langues connues

### Requirement: Table d'accents selon la langue
En `fr`, les capitales É È Ê À Ç Ù Â Î Ô Û d'une question SHALL être dessinées dans la police du jeu, comme aujourd'hui. En `en`, aucune lettre accentuée ne SHALL être acceptée dans une question, et la police du jeu SHALL rester celle d'origine.

#### Scenario: Thème anglais sans accents
- **WHEN** un thème `en` fabrique une ROM
- **THEN** la police du jeu est identique à celle d'origine

#### Scenario: Accent dans une banque anglaise
- **WHEN** une banque `en` contient `CAFÉ` dans une question
- **THEN** `check` la refuse

### Requirement: Langue des banques et du thème
Une banque choisie par un thème SHALL avoir la même langue que lui.

#### Scenario: Banque d'une autre langue refusée
- **WHEN** un thème `fr` nomme une banque `en`
- **THEN** `check` et `build` s'arrêtent en nommant la banque et les deux langues
