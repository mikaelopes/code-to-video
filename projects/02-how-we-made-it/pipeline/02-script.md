---
stage: 2
id: script
status: in-progress
blocked_by: [1]
gate: script
round: 0
fails: 0
---
# 02: Script

**Deliver:** script.md: scenes with narration, on-screen text and a shot list, every number with its fact ID; an Azure audio preview for the gate.

**Creator:** scriptwriter · **Reviewers:** fidelity-reviewer, hook-reviewer, tone-reviewer · **Check:** `python3 tools/stage_check.py script projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] every number spoken or on screen has a fact ID and is written as in facts.md
- [ ] the hook passes the 4 opening checks
- [ ] one call to action that blames no one
- [ ] estimated length within the brief's ceiling

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
