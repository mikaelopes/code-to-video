# 0007: Drop the agent pipeline

**Date:** 2026-12-04 · **Status:** accepted

The agent pipeline (orchestrator skill, ten creator and reviewer agents, stage tickets and checks) and its pilot
video (`02-how-we-made-it`) are removed. The reviewer rounds cost too many tokens for what they caught. The lab keeps
video 01 and the plain tools; work goes into making each tool run faster and more reliably.

Kept from that work: the lab-wide `MOTION.md`, `GLOSSARY.md`, the kit audit, `voice_build.py` (Whisper check and
measured pauses), `frame_strip.py`, `sound.py --stems` and the render duration warning. Everything removed is in git
history before this ADR.
