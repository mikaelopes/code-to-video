# Learning journal

One entry per session: date, goal, what worked, what broke (with the error and the fix) and the next step.

---

## 2026-12-03 · Session 1: lab setup and GrainBook look-dev

**Goal:** set up the repo, install the skills (painting and motion), check the whole toolchain, then paint the first look-dev of the character.

**Environment:** cloud Linux container (Claude Code session), 4 CPUs, 15 GB RAM. Python 3.13 · numpy 2.5.3 · Pillow 13.0.0 · Node 22.23.5 · FFmpeg 6.1.1 · Chromium/Playwright preinstalled.

### What worked
- **claude-drawing-skill**: `git clone` into `.claude/skills/claude-drawing`, as its README says. Dependencies (numpy, Pillow) were already there.
- **motion-graphics-skills**: `npx skills add charlie947/motion-graphics-skills -a claude-code -y` installed 15 skills into `.claude/skills/` and wrote `skills-lock.json` with each one's commit.
- **HyperFrames**: `npx skills add heygen-com/hyperframes` brought 9 skills (the main one is `hyperframes-cli`). CLI 0.10.10 runs and `doctor` finds Chrome, FFmpeg and FFprobe. The optional items it lacks (whisper-cpp, Kokoro, MusicGen, Docker) are not used here.
- **Plan-B export** tested: a page exposing `window.seek(t)`, captured frame by frame with Playwright (30 PNGs) and encoded to H.264 with ffmpeg. Worked first try.
- **Skills outside git**: `.claude/skills/` is not versioned; `skills-lock.json` plus `tools/install_skills.sh` are ([ADR 0001](decisions/0001-third-party-skills-outside-git.md)). `npx skills install --dry-run` confirmed the lock restores every skill at the right commit.
- **Repo on GitHub**: created as `mikaelopes/code-to-video`; the local commits were imported into the clone (history kept) and pushed. Docs and code switched to English ([ADR 0002](decisions/0002-language-policy.md)).

### What broke
- **edge-tts cannot get out of this container.**
  1. First try: `ClientConnectorDNSError: Cannot connect to host speech.platform.bing.com:443`. aiohttp (used by edge-tts) does not read `HTTPS_PROXY` by itself, so it tried direct DNS.
  2. With `--proxy http://127.0.0.1:41971`: `403 Forbidden (agent proxy: no rule or network setting allows this host)`. The environment's network policy does not allow `speech.platform.bing.com`.
  3. Even if the host were allowed, edge-tts talks to the service over **WebSocket**, and this environment's proxy does not support WebSocket upgrades.
  - **Lesson:** "free online" TTS depends on the network. In CI or a locked-down container it is the most fragile link of the pipeline. Voice only comes in at step 5; options are generating narration locally and committing only the word-timing `.json`, or opening the environment's network.
  - **Fix (same session):** Mikael allowed the host in the environment's network settings. With the proxy passed explicitly (`--proxy` on the CLI, `proxy=` in `edge_tts.Communicate`), synthesis works, WebSocket included, so my point 3 above was wrong for this proxy. Without the explicit proxy it still fails with the DNS error, because aiohttp ignores `HTTPS_PROXY`.
  - **Word timings:** edge-tts 7 defaults to *sentence* boundaries (the `.srt` has one cue per sentence). Per-word timings need `boundary="WordBoundary"` in the Python API. Test: "Sessenta" at 2.234 s, "cento" at 3.252 s. Offsets come in 100-ns ticks (divide by 1e7).
- **License:** HyperFrames is Apache-2.0, not MIT as first noted. Fixed in `docs/credits.md`.

### Paper details found while reading
- The text (p. 5) says "LS (… Beta = 0.59)" without the sign; Figure 1 and Table 2 show −0.59. We use −0.59 (logged in `facts.md`).
- PeNSE appears as **15.55%** in the paper (p. 3), not 15.5%. Under the "never round" rule, 15,55% goes on screen.
- In Table 2 (p. 7), Model 2 rows repeat the label "Depression Symptoms" though the block is about mental health. A layout error in the paper; values match Figure 3.

### GrainBook look-dev (6 rounds)
Brief: Bia (15, fictional) tired, seated at her desk, classroom, 1080×1920. Script: `projects/01-metapsi-bia/art/lookdev/grainbook_bia_tired.py`. The library's `child()` draws a small child (big head, A-line coat), so the teenager is built from the library's primitives (`fill`, `tube`, `limb`, `hair`, `crayon`).

| Round | Problem seen | Fix |
|---|---|---|
| v1 → v2 | Flat lids with the iris looking forward read as *suspicious*, not tired; clown-red nose; straight legs read as *standing*; the tree spilled out of the window (`round_tree` has no clip); mottle looked like camouflage (a known item on the style's checklist) | Heavy lid that droops to the corners and covers ⅔ of the eye, iris only below it looking down, inner brow raised; nose in `skin_shade`; window painted first, then the wall as `rect − window`; less mottle |
| v2 → v3 | Yellow "sunlight" scumble turned into glitchy sparks; knees as two floating balls (legs painted after the desk) | Removed the sun patch; legs painted *before* the desk so the book rack hides the thighs |
| v3 → v4 | Light seams between sleeve and torso; upper wall streaks read as wood; shirt highlight read as a stain | Arms start under the sleeve; flatter wall; removed the highlight |
| v4 → v5 | **Mikael's review:** chair, desk frame and jeans were the same blue and merged; legs still didn't look bent | Wooden chair, graphite desk frame, jeans the only blue; seat's front edge passes *behind* the knees |
| v5 → v6 | Knees became "knee pads" with a dark band | Crossed ankles (a slumped, tired pose; the asymmetry sells "seated"), softer knee shadow |

**Lesson:** the checklist catches texture problems, but reading the *pose* and the *emotion* needs a human eye. The two biggest fixes (expression in v2, colour separation in v5) came from asking "what does this read as?", not "does it match the checklist?".

### Next step
BlueBook look-dev with the same composition, then the style checkpoint.
