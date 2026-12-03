# ADR 0005: a 3-minute vertical explainer built from short-form skills

**Date:** 2026-12-03 · **Status:** proposed (waiting for Mikael at the stage 4 checkpoint)

## Context
The motion-graphics skills in this lab are built for short pieces. `vox-explainer` makes 30–60 s explainers,
`motion-brief-writer` briefs one short looping graphic, and `animated-chart` makes loops. Video 01 is a 9:16 science
explainer of about 3:20, with narration, ten scenes and a recurring character. Mikael asked to follow his original
script, even if the video runs longer.

## Decision
- **One brief per video, one screen per shot.** The brief (`projects/01-metapsi-bia/brief.md`) follows the
  motion-brief-writer format (summary + build prompt). The build prompt covers the whole video as a sequence of kit
  screens, one per shot, listed in `script.md`, instead of one looping graphic.
- **From vox-explainer we keep:**
  - sound is not optional: voice on top, a bed and effects generated in code;
  - cards, not lines;
  - symmetric grids;
  - the promise in the first seconds;
  - every fact sourced;
  - motion on twos;
  - no typewriter, no bouncing;
  - a check frame for every shot.
- **We leave out** its look (torn paper, halftone, condensed type) and its 60 s length. The look comes from MOTION.md
  (GrainBook warm).
- **Timing comes from the voice.** Stage 5 makes the narration and its word timings. Each screen's `at` values are
  anchored to those words, and the scene lengths in `script.md` are only estimates until then.
- **Opening and cover.** By about 8 s the screen shows the title "Como você se sente na escola?" and the theme line, the same words as the
  cover (`art/cover/cover.jpg`).
- **Mood as structure.** Low for the problem (scenes 1–8), bright from "De volta pra Bia" to the end (what helps).
- **Render.** Every scene renders to its own clip with `tools/render.mjs` (frame-exact, `window.seek`). The clips are
  joined and mixed with the audio by ffmpeg, then exported by the reel-export rules. The final file goes to a GitHub
  Release, not to git.

## Consequences
- Many short screens instead of one long timeline: each can be audited, checked and re-rendered alone.
- Some components are new (`icon`, `rulers`, a `rig` inset) and some layers are new (sound). They go into the kit, so
  later videos reuse them.
- The length goes past the usual Reel sweet spot. The first 10 s carry the hook and the title, and scene 3 opens a
  loop ("no final: o que fazer") that scene 9 closes.
