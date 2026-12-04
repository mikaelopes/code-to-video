---
stage: 7
id: colour
status: done
blocked_by: [6]
gate: screens-colour
round: 1
fails: 0
---
# 07: Colour

**Deliver:** The theme named in the brief, applied; for the gate, the contact sheet of every screen and the live picker.

**Creator:** colorist · **Reviewers:** standards-reviewer · **Check:** `python3 tools/stage_check.py colour projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] text contrast 4.5:1 (3:1 large)
- [ ] figure/ground passes or each flag has a reason
- [ ] the palette lives in the theme file

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->
- 2026-12-04 · round 1 · pass · round 1: check PASS; standards PASS; figure/ground reason for s05a recorded: pipeline/reviews/07-colour-r1.md

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
- 2026-12-04 · approved · "B: aprovado com os créditos maiores na s07b (34 → 46 px, o tamanho de corpo); checagens de telas e cor passam de novo"
