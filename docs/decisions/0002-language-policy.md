# ADR 0002: English for docs and code, video language for on-screen text

**Date:** 2026-12-03 · **Status:** accepted

## Context
The repo is a portfolio piece read by recruiters and peers outside Brazil, while the first video targets a Brazilian audience. Sessions 1 and the GrainBook look-dev were first written in Portuguese.

## Decision
- **English:** README, everything in `docs/`, project docs (`brief.md`, `script.md`, `facts.md`), file names, code identifiers, comments, docstrings, commit messages.
- **Video language (pt-BR for project 01):** narration, captions, on-screen labels and chips, anything quoted as it will appear in the video. In English docs these strings stay in Portuguese, usually with a short English gloss.
- The paper's numbers are written as in the source (`0.96`) in docs; on screen they follow pt-BR formatting (`0,96`).

## Consequences
- Existing files were renamed (`diario.md` → `journal.md`, `creditos.md` → `credits.md`, `decisoes/` → `decisions/`, `fatos.md` → `facts.md`) and translated in one commit, so history keeps the move.
- `facts.md` carries two columns where it matters: the fact in English and the exact pt-BR wording for the screen.
