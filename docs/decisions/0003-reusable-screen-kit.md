# ADR 0003: one reusable screen kit, GrainBook as the base style

**Date:** 2026-12-03 · **Status:** accepted

## Context
The lab will make more short science videos. Each needs the same kinds of screens: hook title, character card,
counter, bars, correlations, donut, diagram, numbered list, help card, captions. Building them per video would repeat the
work and drift in style. Two styles were tried for the character (see [styles](../styles.md)); Mikael chose GrainBook
and asked for a base that later videos reuse, with UI that matches the painted art.

## Decision
- A project-agnostic `kit/` at the repo root:
  - `themes/*.json`: tokens (colours, fonts, shape, motion, moods, painting recipe). Three GrainBook palettes:
    `grainbook-warm`, `grainbook-night`, `grainbook-board`.
  - `paint/make_ui_assets.py`: paints UI textures with the same style library as the art. Masks are colour-free
    (coloured by CSS), backgrounds are per theme and mood, and each background's real light/dark range is measured into
    `bg.json`.
  - `components/kit.js` + `kit.css`: components are pure functions of time (`window.seek(t)`), with no clock, randomness
    or CSS transitions, so any renderer can pull any frame.
  - `fonts/`: OFL fonts, local files.
- A video project only supplies **data**: `projects/<id>/…/screens.js` (layout, text, values from its `facts.md`).
- BlueBook is dropped from the kit; its look-dev stays in the repo as a record.
- A style is a plug-in: a mask painter and a background painter in `make_ui_assets.py`, plus theme files.

## Consequences
- A new video starts from themes and components; the effort goes into the script, facts and art.
- Masks painted once per style serve every palette.
- Screens are HTML, so the HyperFrames adapter later is a wrapper around `KIT.mount(...).seek(t)`.
- Absolute asset paths (`/kit/...`) assume the repo root is served (`tools/snap.mjs` does it). The render adapter
  will have to copy or rewrite them.
