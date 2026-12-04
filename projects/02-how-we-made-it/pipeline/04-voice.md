---
stage: 4
id: voice
status: blocked
blocked_by: [2]
gate: voice
round: 0
fails: 0
---
# 04: Voice

**Deliver:** The narration (default Azure Thalita, tools/voice_azure.py), its word timings and the Whisper report.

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

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
