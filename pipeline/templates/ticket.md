---
stage: {n}
id: {id}
status: {status}
blocked_by: {blocked_by}
gate: {gate}
round: 0
fails: 0
---
# {nn}: {title}

**Deliver:** {deliver}

**Creator:** {creator} · **Reviewers:** {reviewers} · **Check:** `python3 tools/stage_check.py {id} {project}`

## Pointers

Read these, not a summary: `{project}/brief.md`, `{project}/facts.md`, `{project}/script.md` (from stage 2 on),
`MOTION.md`, `GLOSSARY.md`, `docs/pipeline/spec.md`.

## Acceptance criteria

{criteria}

## Review log

<!-- one entry per round: date, round, check result, each reviewer's verdict with its axis, what changed -->

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
