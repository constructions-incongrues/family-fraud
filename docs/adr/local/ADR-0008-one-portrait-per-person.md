---
adr: ADR-0008
slug: one-portrait-per-person
title: A theme draws its families from one portrait per person
status: accepted
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# A theme draws its families from one portrait per person

## Status

Accepted

## Context

A theme can already replace the two contestants of the face-off (`contestants`). The game also shows its families elsewhere: a line-up of five people seen from the front on the name entry screen, on the play-or-pass screen and on the score screens. These are four families the player picks from with Select. The face-off contestants are members of these families.

Theme authors want their own people on every screen where a family appears. The game draws each person several times: front bust, side profile, hand poses (applause, joined hands, buzzer). Asking authors for every drawing would mean 20 people times several poses.

## Decision

1. **A theme family is five portraits, one per person**, in a `families` key holding 1 to 4 families.
2. **The generator derives every view the game needs from that one portrait**: the bust of the line-up and the profile of the face-off. Authors never supply per-screen or per-pose pictures.
3. **The n-th theme family replaces the n-th family Select offers**; the families the theme does not supply stay as in the original game, byte for byte.
4. **Poses are frozen**: every pose of a theme person shows the same picture, until a later decision adds generated poses (applause first, as it is the only animation that tells the players something).
5. **`contestants` and `families` exclude each other**; `contestants` keeps its meaning.

## Consequences

### Positive

- One drawing per person is enough to see that person everywhere, so a theme of real people stays within reach of one evening's work.
- The theme format stays the same when the generator learns new screens or poses: they are derived from the same portraits.
- Families not supplied keep their original look, so a theme may replace one family only.

### Negative

- The winning family no longer applauds on its score screen.
- Five people or more share 15 to 30 colours per screen, so photos come out flat.
- Portraits must fit the space of the original compressed blocks; too detailed a family is refused at build time.

### Neutral

- `family_colours` leaves theme families alone and still recolours original ones.

## Alternatives Considered

### Separate keys per screen (line-up pictures beside `contestants`)

Rejected: the author would have to keep the same person consistent across two keys by hand, and the game itself treats contestants as family members.

### Author-supplied pictures for every pose

Rejected as the default: it multiplies the drawing work by three or four for one animation. It may come back later as an optional override.

### Always replacing all four families

Rejected: 20 portraits as an entry fee; replacing 1 to 4 costs nothing more to build.

## References

- OpenSpec change `familles-du-theme` (proposal, design, specs `theme-families`, `family-colours`, `theme-preview`)
- [ADR-0003](ADR-0003-python-mini-assembler.md): runtime code in mnemonics with a Python twin, which the `family_colours` change follows
- [ADR-0006](ADR-0006-theme-licence-credits-and-review.md): portraits are theme files and may be credited
