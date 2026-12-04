# 07: Stages 8–9: sound and production, up to the final gate

**What to build:**
- Sound from the screens (`sound_events.mjs`, `sound.py`) and the render at 15 fps doubled to 30.
- The reel export, then the final checks.
- A `standards-reviewer` reads the frame strip against MOTION.md.
- It stops at ⏸ final.

**Blocked by:** 06

**Status:** ready-for-agent

- [ ] stage_check sound: -14 LUFS, true peak -1.5 dB, no effect while the voice speaks
- [ ] stage_check render: ffprobe matches the reel spec, length = voice length, frame strip written
- [ ] a duration warning before the render (CLAUDE.md rule)
- [ ] the pilot stops at ⏸ final with the mp4 and the strip
