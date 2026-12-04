# 04: Stages 4–5: voice and timing, up to the voice gate

**What to build:**
- After the script gate, the orchestrator voices the script with Azure Thalita (`voice_azure.py`).
- It runs the Whisper check and builds the word timing (`timing.py`).
- It stops at ⏸ voice.

**Blocked by:** 03

**Status:** done (2026-12-04; the pilot is at ⏸ voice)

- [x] stage_check voice: 0 errors in content words, min_gap respected, length logged in the ticket
- [x] stage_check timing: every script word has a time, no caption line ends on "de" or a number
- [x] a script change after this point sends voice and timing back to blocked (D10), shown on the board
- [x] the pilot stops at ⏸ voice with the mp3 and the Whisper report
