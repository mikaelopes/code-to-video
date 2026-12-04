# 02: Orchestrator skeleton and the ticket state machine

**What to build:**
- `/produzir-video <project>`: reads the project's tickets, shows their status and computes the frontier.
- The state machine of the spec (blocked, ready, in-progress, in-review, at-gate, done, needs-mikael).
- Invalidation downstream on a gate rejection (D10) and the two-round limit (D8).
- `tools/stage_check.py` as the one entry point for mechanical checks; per-stage checks plug in later.

The pilot project `02-como-fizemos` is scaffolded through it.

**Blocked by:** 01

**Status:** done (2026-12-04)

- [x] state transitions live in one small module with tests (frontier, reject-at-gate invalidates exactly the downstream tickets, a 2nd failed review goes to needs-mikael)
- [x] `/produzir-video projects/02-como-fizemos` prints the board: nine tickets, frontier = stage 1
- [x] the skill follows writing-for-agents: steps with completion criteria, pointers instead of copies
- [x] `.gitignore` versions our own skill and still keeps third-party skills out (ADR 0001 still holds)
