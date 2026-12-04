---
stage: 4
id: voice
status: done
blocked_by: [2]
gate: voice
round: 1
fails: 0
---
# 04: Voice

**Deliver:** The narration, its word timings and the Whisper report: `python3 tools/voice_build.py projects/02-how-we-made-it` (default Azure Thalita; writes voice/manifest.json, voice/words.json and voice/whisper_report.md, and logs the length here).

**Creator:** none (scripts) · **Reviewers:** none (check only) · **Check:** `python3 tools/stage_check.py voice projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] Whisper: 0 errors in content words
- [ ] pauses follow min_gap
- [ ] length logged in this ticket

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->
- 2026-12-04 · voice built · length 54.89 s · pt-BR-ThalitaMultilingualNeural +8% · voice/whisper_report.md
- 2026-12-04 · round 1 · pass · check: Whisper 0 content-word errors (cotovelos accepted as Whisper's spelling, pending Mikael's ear), pauses all over min_gap, 54.89 s

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
- 2026-12-04 · approved · "A"
