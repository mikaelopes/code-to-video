# 03: Stages 1–2: facts and script, up to the script gate

**What to build:**
- Agents: `researcher`, `scriptwriter`, `fidelity-reviewer`, `hook-reviewer` and `tone-reviewer`.
- Checks: `check_facts` and `check_script` in `stage_check.py`.
- An Azure audio preview of the script.

The orchestrator dispatches them, runs the reviews side by side on both axes, and stops at ⏸ script. The pilot gets its
`facts.md`, taken from the journal, ADRs and commits, and its ~60 s script.

**Blocked by:** 02

**Status:** done (2026-12-04; pilot script approved at its gate after 5 rounds)

- [x] every pilot fact cites a journal section or commit and quotes it literally; check_facts fails a fact without one (tested with a bad fixture)
- [x] check_script fails a number with no fact ID (bad fixture)
- [x] the reviewers start with a fresh context and get only pointers; their reports are kept in the ticket's review log
- [x] a failing review sends the ticket back to the creator, round counter visible
- [x] the pilot stops at ⏸ script with script.md and a preview mp3 for Mikael
