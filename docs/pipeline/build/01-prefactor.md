# 01: Prefactor: glossary, MOTION split, templates, project-agnostic tools

**What to build:** the ground every agent stands on.
- `GLOSSARY.md` with the terms the agents will use.
- `MOTION.md` cut down to lab-wide rules (D13), with video 01's choices moved into its `brief.md`.
- `pipeline/templates/` with a brief, a facts file and one ticket template that `pipeline/stages.json` fills for the nine stages, so each stage is defined in one place.
- `tools/new_project.py` to scaffold a project.
- The render tools take the project as input instead of hard-coding video 01.

**Blocked by:** None (can start immediately).

**Status:** done (2026-12-04)

- [x] GLOSSARY.md defines at least: cut, scene, shot, mood and turn, swipe, stamp, statement card, still caption, safe zone, fato (fact ID), gate, ticket, frontier
- [x] MOTION.md has no value that only video 01 uses; it describes still captions and the measured safe zone (K.reel), not the old ones
- [x] video 01's brief.md holds its palette (grainbook-chalk), voice, title, CVV rule
- [x] `new_project.py 02 slug` creates the folder with brief, facts and nine tickets in their initial states
- [x] video 01 re-renders shot `s08-bia` identically (PSNR inf) with the generic tools
- [x] kit gate: 0 issues
