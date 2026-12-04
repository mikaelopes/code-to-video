# 05: Stage 3: character, up to the character gate

**What to build:**
- Agents: `illustrator` (claude-drawing + rig) and `visual-reviewer`.
- The reuse branch (D11): ask first; on reuse, check which expressions or poses the script needs.
- It runs in parallel with 04 after the script gate (D9).

**Blocked by:** 03

**Status:** ready-for-agent

- [ ] the visual-reviewer reads the renders at phone size and answers "what does this read as?" for expression and pose, joints included
- [ ] rig check: every layer exported, face guard zone present
- [ ] the pilot stops at ⏸ character with a render sheet (or the reuse decision)
