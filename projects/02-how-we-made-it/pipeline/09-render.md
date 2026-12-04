---
stage: 9
id: render
status: blocked
blocked_by: [7, 8]
gate: final
round: 0
fails: 0
---
# 09: Production

**Deliver:** out/<cut>/video_<cut>.mp4 and its frame strip.

**Creator:** none (scripts) · **Reviewers:** standards-reviewer · **Check:** `python3 tools/stage_check.py render projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] ffprobe matches the reel spec (H.264 High, yuv420p, tv range, bt709, AAC, faststart)
- [ ] length = voice length
- [ ] frame strip reviewed against MOTION.md

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
