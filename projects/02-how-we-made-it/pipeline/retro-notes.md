# Notes for the retro (ticket 08)

- 2026-12-04, stage 2: the hook-reviewer failed the script twice while fidelity and tone passed. Mikael: check whether
  its rules are calibrated for a 60 s video (decision at needs-mikael: round 3 applies the hook reviewer's rewrites).
- Stage 2: the scriptwriter does not make the Azure audio preview for the gate; the orchestrator does. Say so in the
  skill and the stage data.
- Custom agents in .claude/agents/ were not registered as subagent types in a session that created them; the
  orchestrator dispatched general-purpose agents pointed at the agent file. Check after a restart.
- Length estimate runs long: check_script said about 65 s for round 3; the Azure Thalita preview (rate +8%, 0.4 s between scenes) is 57.3 s. Calibrate words/2.3 + pauses against real previews.
