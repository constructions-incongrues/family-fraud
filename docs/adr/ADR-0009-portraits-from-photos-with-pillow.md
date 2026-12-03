---
adr: ADR-0009
slug: portraits-from-photos-with-pillow
title: Portraits are made from photos by a fixed pass in the generator, reading images with Pillow
status: proposed
date: 2026-11-29
authors: [Tristan Rivoallan]
supersedes: []
---

# Portraits are made from photos by a fixed pass in the generator, reading images with Pillow

## Status

Proposed

## Context

A theme supplies its families as one portrait per person ([ADR-0008](ADR-0008-one-portrait-per-person.md)). Authors want those people to be their own, usually from photos. A photo shrunk as is to 32×64 is a smear, and it overflows the space the game leaves for each family.

A trial on the Family Breizh theme, using a script outside the repository, showed what works, on ten people from two black-and-white photos of the same event, on macOS only. The pass: crop on the head, keep a bust silhouette and drop the background, flatten into a few hue-shifted bands, keep the dark facial marks, draw an outline, no dithering. These principles come from the Codixel skill. What took the time was locating each head, not the pass itself.

The generator had read and written PNG itself, with pydantic as its only runtime dependency. The script read JPEG through `sips`, which exists only on macOS. The maintainer chose to accept JPEG directly.

## Decision

1. **The generator offers a `portrait` command** that turns a photo into a 32×64 portrait through one fixed pass. It is the same pass for every theme, with no per-pixel options.
2. **The person locating the head gives it by hand**: face centre and crop width, plus a headwear kind (`man`, `woman`, `coiffe`, `hat`). There is no automatic face detection.
3. **Pillow reads the photo**: decoding, EXIF orientation, cropping and box downscaling. Everything after that is the generator's own code. Pillow is imported inside `portrait` only, so `build`, `check` and `preview` do not load it.
4. **Pillow is admitted under ADR-0020** (engineering): the distribution is `pillow`, the module `PIL`. The name comes from the project's own documentation. The version is at least three days old, and the maintainer approved it.
5. **Photo sources stay out of the repository**, and a portrait of a private person enters it only with that person's consent; the theme-curation skill enforces this.

## Consequences

### Positive

- An author with photos gets portraits that fit the game, and fixes a miss by changing three numbers and a kind, never by retouching pixels.
- The pass is the same for every theme, so portraits from different authors read alike, and the review criterion T1 has a tool to point to.
- JPEG straight from a phone works, on every system.

### Negative

- A second runtime dependency, with native code, which Dependabot must follow ([ADR-0018](engineering/ADR-0018-dependencies.md)).
- Colour photos come out in the shared navy-to-cream band, losing their clothing colours.
- Someone still has to look at the photo and place each head.

### Neutral

- `build` and the theme format do not change; `portrait` only produces PNG files that a theme names as before.

## Alternatives Considered

### PNG only, standard library

Rejected by the maintainer: the author would have to convert every photo first, which is the first step where a non-technical author gives up.

### Calling `sips` or ImageMagick

Rejected: depends on the system, and `sips` is macOS only.

### Automatic face detection

Rejected: a learning model to admit as a dependency, and unreliable on old group photos.

### Leaving the pass to the agent each time

Rejected: the pass took one script and several corrections during the trial, and each theme would pay that again with a different result. A fixed pass is reproducible and testable.

## References

- OpenSpec change `portrait-depuis-photo` (proposal, design, specs `portrait-from-photo`, `theme-curation`)
- [ADR-0008](ADR-0008-one-portrait-per-person.md): one portrait per person
- ADR-0020 (engineering): adding a dependency
- Codixel, a Claude Code pixel art skill (MIT): github.com/mankidev/codixel
