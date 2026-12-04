# 01: Prefactor: glossary, MOTION split, templates, project-agnostic tools

**What to build:** the ground every agent stands on.
- `GLOSSARY.md` with the terms the agents will use.
- `MOTION.md` cut down to lab-wide rules (D13), with video 01's choices moved into its `brief.md`.
- `pipeline/templates/` with a brief, a facts file and the nine ticket templates.
- `tools/new_project.py` to scaffold a project.
- The render tools take the project as input instead of hard-coding video 01.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] GLOSSARY.md defines at least: cena, tela (shot), corte (cut), mood, virada (turn), marca-texto (swipe), carimbo (stamp), cartão de afirmação (statement card), legenda parada, zona segura, fato (fact ID), gate, ticket, frontier
- [ ] MOTION.md has no value that only video 01 uses; it describes still captions and the measured safe zone (K.reel), not the old ones
- [ ] video 01's brief.md holds its palette (grainbook-quadro), voice, title, CVV rule
- [ ] `new_project.py 02 slug` creates the folder with brief, facts and nine tickets in their initial states
- [ ] video 01 re-renders shot `s08-bia` identically (PSNR inf) with the generic tools
- [ ] kit gate: 0 issues
