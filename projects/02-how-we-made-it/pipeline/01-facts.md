---
stage: 1
id: facts
status: in-progress
blocked_by: []
gate: none
round: 0
fails: 0
---
# 01: Topic and facts

**Deliver:** facts.md: every statement the video may use, with ID, source location and a literal quote, plus the source's own cautions.

**Creator:** researcher · **Reviewers:** fidelity-reviewer · **Check:** `python3 tools/stage_check.py facts projects/02-how-we-made-it`

## Pointers

Read these, not a summary: `projects/02-how-we-made-it/brief.md`, `projects/02-how-we-made-it/facts.md`, `projects/02-how-we-made-it/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

- [ ] every fact has an ID, a source location and a literal quote
- [ ] the source's cautions and limits are listed

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
