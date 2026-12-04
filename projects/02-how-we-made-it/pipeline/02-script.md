---
stage: 2
id: script
status: done
blocked_by: [1]
gate: script
round: 5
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
- 2026-12-04 · round 1 · fail · hook FAIL (open loop, scene 3 overload, length); fidelity and tone PASS with notes: pipeline/reviews/02-script-r1.md
- 2026-12-04 · round 2 · fail · hook FAIL again (repetition in scenes 4-6, scene 6 answers the loop early): pipeline/reviews/02-script-r2.md
- 2026-12-04 · round 3 · pass · round 3: fidelity, hook and tone PASS with non-blocking notes: pipeline/reviews/02-script-r3.md
- 2026-12-04 · round 4 · fail · round 4: fidelity FAIL (scene 2 'do autor' reads as Prof. Lucas); hook, tone PASS: pipeline/reviews/02-script-r4.md
- 2026-12-04 · round 5 · pass · round 5: fidelity PASS after the scene 2 fix (hook, tone passed r4): pipeline/reviews/02-script-r5.md

## Gate notes

<!-- Mikael's decision at the gate, word for word, and what it reopened -->
- 2026-12-04 · rejected · "Mude as referências de Mikael para "Autor" ou palavra similar para deixar mais abstrato" · reopened: [4, 5, 6, 7, 8, 9]
- 2026-12-04 · approved · "B: aprovado com os ajustes (o autor deste vídeo na cena 4; O resto, quem confere é o autor na cena 5; este laboratório na cena 2; deixar o teste mais exigente)"
