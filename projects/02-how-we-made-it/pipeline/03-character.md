---
stage: 3
id: character
status: done
blocked_by: [2]
gate: character
round: 1
fails: 0
---
# 03: Character

**Deliver:** Reuse decision or a new character: art script, rig layers and a render sheet at phone size.

**Creator:** illustrator · **Reviewers:** visual-reviewer · **Check:** `python3 tools/stage_check.py character projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] render sheet at phone size
- [ ] expression and pose read as asked, joints visible
- [ ] the rig exports every layer and marks the face guard

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->
- 2026-12-04 · round 1 · pass · round 1: check PASS; visual PASS: pipeline/reviews/03-character-r1.md

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
- 2026-12-04 · approved · "A: reuse Bia as on the sheet; the cover's '428 adolescentes · Paidéia (2022)' card is cropped or covered at stage 6; the elbow 'after' stays at fb2e7c2"
