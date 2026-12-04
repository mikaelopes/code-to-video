---
stage: 5
id: timing
status: blocked
blocked_by: [4]
gate: none
round: 0
fails: 0
---
# 05: Timing

**Deliver:** motion/timing_<cut>.json from the voice's words and the script: `python3 tools/timing.py projects/02-how-we-made-it --script script.md --words voice/words.json --shots motion/shots_main.json --out motion/timing_main.json` (no shot list yet: one shot per scene).

**Creator:** none (scripts) · **Reviewers:** none (check only) · **Check:** `python3 tools/stage_check.py timing projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] every script word has a time
- [ ] no caption line ends on 'de' or a number

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
