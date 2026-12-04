---
stage: 9
id: render
status: at-gate
blocked_by: [7, 8]
gate: final
round: 2
fails: 0
---
# 09: Production

**Deliver:** out/main/videoNN_main_preview.mp4 and its frame strip: `PROJECT=projects/02-how-we-made-it CUT=main THEME=<brief's theme> AUDIO=projects/02-how-we-made-it/audio/mix_main.wav bash tools/render_cut.sh` (it prints the duration estimate first; say it to Mikael before a long render), then `python3 tools/frame_strip.py <mp4> projects/02-how-we-made-it/out/main/strip.jpg`.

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
- 2026-12-04 · round 1 · fail · round 1: standards FAIL (empty or caption-only stretches at 14-15, 24-26, 36-38 and 40-42 s; entrance anchors): pipeline/reviews/09-render-r1.md
- 2026-12-04 · round 2 · pass · r2 standards PASS: all 4 dead stretches fixed; notes: 0.15 s caption gap at 14.76 s, lone 166 at 30-32 s

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
