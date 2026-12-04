---
stage: 8
id: sound
status: done
blocked_by: [6]
gate: none
round: 1
fails: 0
---
# 08: Sound

**Deliver:** audio/sfx_<cut>.json, audio/mix_<cut>.wav and its stems: `node tools/sound_events.mjs --data /projects/02-how-we-made-it/motion/scenes_main.js --timing projects/02-how-we-made-it/motion/timing_main.json --out projects/02-how-we-made-it/audio/sfx_main.json`, then `python3 tools/sound.py --voice projects/02-how-we-made-it/audio/voice/full.wav --words projects/02-how-we-made-it/voice/words.json --events projects/02-how-we-made-it/audio/sfx_main.json --out projects/02-how-we-made-it/audio/mix_main.wav --stems projects/02-how-we-made-it/audio/stems_main`.

**Creator:** none (scripts) · **Reviewers:** none (check only) · **Check:** `python3 tools/stage_check.py sound projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] -14 LUFS, true peak -1.5 dB
- [ ] effects stay under the voice: 6 dB below its speech level while it speaks (MOTION §6)

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->
- 2026-12-04 · round 1 · pass · check: -14.46 LUFS, -1.5 dBTP; effects 6.9 dB under the speech level; 37 events from the screens

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
