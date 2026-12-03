# ADR 0001: third-party skills outside git, pinned by commit

**Date:** 2026-12-03 · **Status:** accepted

## Context
The project uses three skill packages (claude-drawing-skill, motion-graphics-skills, HyperFrames). The requirement was to install them in `.claude/skills/` without copying their code into this repo.

## Decision
- `.claude/skills/` is in `.gitignore`.
- Only the "recipe" is versioned: `skills-lock.json` (written by the `skills` CLI, with each skill's commit) and `tools/install_skills.sh`, which also pins the claude-drawing-skill commit (installed with `git clone`, as its README says).
- Scene scripts *import* the library from `.claude/skills/claude-drawing/lib`; no file is copied.

## Consequences
- The repo only holds my work, and authorship of each part is clear.
- Anyone cloning must run `tools/install_skills.sh` before rendering (stated in the README).
- If an upstream disappears, the build breaks. Acceptable for a lab; pinned commits keep it reproducible while upstream exists.
