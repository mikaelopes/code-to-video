---
stage: 8
id: sound
status: blocked
blocked_by: [6]
gate: none
round: 0
fails: 0
---
# 08: Sound

**Deliver:** audio/sfx_<cut>.json and audio/mix_<cut>.wav (tools/sound_events.mjs, tools/sound.py).

**Creator:** none (scripts) · **Reviewers:** none (check only) · **Check:** `python3 tools/stage_check.py sound projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] -14 LUFS, true peak -1.5 dB
- [ ] no effect while the voice speaks

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
