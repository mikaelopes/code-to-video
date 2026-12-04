---
stage: 6
id: screens
status: done
blocked_by: [3, 5]
gate: none
round: 2
fails: 0
---
# 06: Screens

**Deliver:** motion/scenes_<cut>.js: one kit screen per shot, every entrance on a word of the voice.

**Creator:** scene-director · **Reviewers:** standards-reviewer, fidelity-reviewer, visual-reviewer · **Check:** `python3 tools/stage_check.py screens projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] audit: 0 issues at 3 moments per shot
- [ ] every on-screen number matches facts.md
- [ ] one idea per screen

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->
- 2026-12-04 · round 1 · fail · round 1: standards FAIL (6 type sizes off MOTION §3, s05b off-centre), fidelity FAIL (s05b still shows legible text, Q6 says hard to read), visual FAIL (s03b still reads as a UI card, s04 elbows not visible, s05b): pipeline/reviews/06-screens-r1.md
- 2026-12-04 · round 2 · pass · round 2: standards, fidelity, visual PASS: pipeline/reviews/06-screens-r2.md

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
