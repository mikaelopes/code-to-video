# Learning journal

One entry per session: date, goal, what worked, what broke (with the error and the fix) and the next step.

---

## 2026-12-03 · Session 1: lab setup, look-dev and the screen kit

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

### BlueBook look-dev (4 rounds + mood)
Same composition in BlueBook (`bluebook_bia_tired.py`). Round table in [styles](styles.md#bluebook-rounds-record). The style's own
checklist item "reserve white under accents" was the v3 → v4 fix: coral laid over the blue block turned purple.

**Mikael's review:** the snow blue was "muito depressivo". He suggested a palette that turns brighter when the story reaches
the improvement part. Implemented as `--mood bright` in the art (v5) and as *moods* in the kit. Then he decided to **drop
BlueBook** and keep the GrainBook Bia as the base. Comparison in [styles](styles.md).

### Reusable screen kit
Request: previews of text, screens and charts that match the art, built as a reusable base for future videos, with mock
screens to choose the colour pattern. Built `kit/` ([kit](kit.md), [ADR 0003](decisions/0003-reusable-screen-kit.md)):
- UI textures **painted with the same library** as the art: colour-free alpha masks taken from how far each pixel moved from
  paper to ink, then coloured by CSS. One painted card works for every palette.
- 3 GrainBook palettes × 2 moods; 16 components, all pure f(t); 11 mock screens with only `facts.md` values.
- First GrainBook background used `mottle` and read as camouflage, the same item the style's checklist warns about. Removed.
- α is not in the Latin subset of any chosen font; added the Noto Sans Greek subset as a fallback instead of writing "alfa".

### Accessibility gate
**Mikael's review of the first mocks:** some texts overlapped elements and were hard to read, so we need contrast and
collision control ([ADR 0004](decisions/0004-accessibility-gate.md)).

| Run | Issues | What changed |
|---|---|---|
| 1 | 166 | first audit: fixed colours (cream text on mustard highlight, light chips), manual y positions |
| 2 | 58 | kit chooses ink by WCAG contrast (`--ink-*`, `--text-*`); `stack` flow layout; chips row |
| 3 | 23 | contrast against the **measured** light/dark of the painted page (`bg.json`), not the flat token |
| 4 | 0* | contrast sampled only under glyphs (line boxes are taller than letters) |
| 5 | 9 → 0 | audit made stricter: text vs text in the same layer, axes, badges. Found real issues (badge over card title, axis through labels), then fixed |

\* 0 with a too-loose audit: I saw the badge and axis problems by eye, so the audit was wrong, not the screens.

**Lessons (QA view):**
- A check that passes everything is suspect. `kit/tests/bad_screens.js` holds one known-bad screen per rule, and
  `tools/check_kit.sh` fails if the audit stops catching any of them.
- Every geometry rule produced false positives first:
  - line boxes overlap with tight leading;
  - a diagonal arrow's bounding box covers everything near it;
  - a highlight sits under its own word on purpose.
- The fix was a better model of what is actually drawn: ink bands, points sampled along strokes, and an "owner" rule
  for backdrops. Switching rules off was not the fix.
- Fix the component, not the screen. Contrast-aware ink, flow layout and badge padding fixed dozens of screens at once.

### Animated Bia (rig)
Mikael's decisions: warm palette, mood change approved after the demo, "um psicólogo, aplicação coletiva".
He also asked for a subtle smile when the mood turns bright, and for Bia to move: tapping the pen, a bit bored.

- `art/rig/make_rig.py` reuses the look-dev scene and exports layers:
  - base art per mood, without the pencil;
  - the inner face per expression (tired, smile, and a closed-eye version of each), as feathered crops;
  - the pen with two fingertips, as its own layer with a pivot at the grip.
- Skin is painted before the facial features, so the face crops drop onto either base with no seam.
- Kit component `rig` (`kit/components/kit.js`):
  - crossfades the bases by mood;
  - expression keyframes with a 0.3 s crossfade;
  - 0.14 s blinks;
  - pen tapping in groups of three (lift, quick strike, small bounce), then a pause;
  - a slow push-in on the face.

**Before/after:**
- The caption card sat on the desk and hid the tapping, so it moved up to the wall.
- A 13° lift moved the pen tip only ~10 px, invisible at phone size. 22° reads.
- Mikael: "her elbows are not existing". The upper arms were painted before the desk, so the desk top covered them,
  and the forearms began with a flat cut. Now each upper arm comes over the desk edge and bends at a rounded elbow,
  with a shade line on the outer side and a soft contact shadow.
- Lesson: check the body joints at the size the art will be seen, not only the face.

### Stage 3: brand intake
- Interview in two batches (brand-intake skill).
- Credit goes to the author, who posts the video: "Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi". It is text
  only, with no logo, so the lab's visual identity stays out.
- Audience: professionals, psychology students, school staff and the general public.
- Feeling: warm, calm, bold.
- Reference frames: our own approved frames, in `examples/`. Vox and Kurzgesagt count as principles only (one idea
  per screen, a sourced claim, a recurring character, colour that tells the story); we do not copy their look.
- `brand.md`, `MOTION.md` and the read-first block in `CLAUDE.md` are saved. `MOTION.md` takes its hex codes from
  the theme file, not from images.
- Two open questions in `MOTION.md` marked ASK ME: stepped motion and the sound bed.
- Mikael asked for two more things:
  - the opening screens must carry a title and the theme line;
  - a static cover (thumbnail).
- Cover drafts are in `art/cover/` (two title options), built with the kit and audited:
  - The title card covered Bia's face, so the rig got an `origin` prop: the art is pushed in from the top on the cover.
  - Card titles now keep their line breaks.
  - The "caso ilustrativo" stamp was 3 px past the safe zone; the audit caught it.

- Decisions (Mikael):
  - cover title "É só fase?", with the theme line "Como o aluno se sente na escola…" (he changed "o que o aluno sente");
  - motion on twos: `motion.steps: 2` in the warm theme, and the kit gate still passes;
  - sound is voice plus a soft bed plus discreet effects, all very low.
- `MOTION.md` has no open ASK ME left. The final cover is `art/cover/cover.jpg`.

### Stage 4: script review, brief, ADR 0005
- `projects/01-metapsi-bia/script.md`: Mikael's 10 scenes with narration, a shot list (component per shot) and a fact
  ID for every on-screen number. Every change from his original is listed with its reason.
- Fact fixes:
  - 14,9 → 14,88 (never round);
  - "> 0,80 = excelente" (not in the paper) → "referência usual: 0,70" (a convention);
  - "bom ajuste" → "ajuste adequado" (the paper's word);
  - "quase um quarto" → "cerca de um quarto";
  - the two rulers are said as theory (in this sample r = −0,63);
  - point 4 of scene 9 is "sugestão nossa".
- New facts:
  - S1, the three parts of well-being (p. 2–3);
  - D1, the two-dimensions theory;
  - I11–I13, the scales' Portuguese names;
  - H1, CVV 188, sourced from the CVV and to verify before release.
- `brief.md` uses the motion-brief-writer format (summary + build prompt). ADR 0005 records how the short-form skills
  stretch to a ~3:20 video.
- Estimated length: 499 words of narration, about 3:22 with the title card and pauses.
- Mikael kept the single look for scene 1. The other points went to the author as a review doc: script line, the
  paper's quote with its page, and our suggestion for each.
- While gathering the quotes I caught my own mistake. I had written "ajuste adequado" as the paper's word, but
  "adequate" (p. 4) is about the EBESE's internal consistency; the fit indices are reported without any qualifier.
  The wording is now one of the author's questions. Lesson: quote the sentence, not a word you remember from it.

- Cover, round 2 (Mikael):
  - the title is now "É só uma fase?";
  - "depressão na adolescência" stays on one line (non-breaking spaces);
  - the source moved to its own lighter box under the title card.
- Before/after: the first try put that box over Bia's face and the audit passed it. The audit did not know where a
  character's face is. Now:
  - the rig marks the face as a guard zone;
  - the audit fails any text or shape over it;
  - `bad-face` is a known-bad fixture, so the check itself stays tested.

- Mikael: the see-through box was hard to read over the chalkboard's texture, though the audit passed it.
  - Tried a frosted-glass blur: it does nothing in the kit, because layers use `will-change`, which isolates an
    element from what is behind it.
  - Tried a "busy background" score (spread of lightness behind the glyphs): it did not separate this box from
    screens that read well, so it did not go into the audit.
  - Fix: the box at 94% and the text in bold.
  - Lesson: a passing contrast ratio is not the same as easy reading over texture.

### Stage 5 (part 1): voice for scenes 1, 2, 5, 7, 9
These scenes do not depend on the author's review.
- `tools/voice.py` reads each scene's narration straight from `script.md`, so the voice cannot drift from the
  approved text. It writes `audio/sNN.mp3` (kept out of git) and `audio/sNN.words.json` (word start and duration,
  committed). Voice `pt-BR-AntonioNeural` at +8%, with the proxy passed explicitly as in session 1.
- Durations: s01 8.3 s · s02 19.2 s · s05 18.8 s · s07 19.0 s · s09 32.1 s. The real pace is about 2.3 words/s, not
  the 2.7 I estimated, so the whole video lands nearer 3:45 than 3:22. The new times go into script.md once all ten
  scenes are voiced.
- The hook's narration ends at 8.3 s, so the title card arrives around 8–9 s.
- Numbers are read in full ("0,72" takes 2.3 s, "65%" takes 1.2 s). Pronunciation still needs a human ear:
  preview.mp3 went to Mikael.

### Stage 5 (part 2): pauses and pronunciation, edge-tts vs Kokoro
Mikael asked for better pauses and pronunciation, and to try Kokoro, using phonetic input where the engine takes it.
- **What each engine accepts.** edge-tts sends plain text only: the service no longer takes custom SSML, so there is
  no `<phoneme>` or `<break>`. Kokoro (open weights, Apache-2.0, 82M, runs on CPU through `kokoro-onnx`) takes a
  phoneme string directly, with three pt-BR voices (`pf_dora`, `pm_alex`, `pm_santa`).
- **One file for both.** `projects/01-metapsi-bia/voice/pronunciation.json`:
  - `say` spells numbers the way a person reads them (all engines);
  - `ipa` gives phonemes per word (Kokoro only);
  - `fix` holds regex repairs on espeak-ng's phonemes;
  - `pause` sets the silences.
- **Pauses by design.** `tools/voice_ab.py` makes one synthesis per phrase and joins the phrases with set silences:
  0.16 s after a comma, 0.32 s after a colon, 0.42 s after a sentence, 0.5 s after a question, and 0.72 s before a
  turn ("E se…", "Mas…", "Agora…"). edge-tts phrased came out 1.4 s shorter on scene 2 than one long request: the
  engine's own pauses were longer and evenly spread.
- **A finding.** Kokoro's non-English voices were trained on misaki's phonemes, which merge affricates and
  diphthongs into one symbol (tʃ→ʧ, dʒ→ʤ, eɪ→A, aɪ→I). `kokoro-onnx`'s own tokenizer skips that merge, so it feeds
  "d" + "ʒ" as two symbols the model rarely saw. The tool now phonemizes the way training did.
- **espeak-ng errors fixed by hand:**
  - a schwa after a tap r ("parə-te", "coorə-denação", "vírə-gula"), now repaired by a rule;
  - "quinze" said with a glide;
  - "estiver" stressed wrong;
  - a stressed article "a" when a phrase is phonemized in pieces.
- Four variants per scene went to Mikael for scenes 2 and 7: edge whole, edge phrased, Kokoro `pm_alex`, and Kokoro
  `pm_santa`.
- Not done: an automatic transcription check (Whisper) to score pronunciation. Installing it was refused in this
  session, so the ear decides.

### Stage 5 (part 3): Whisper check, Kokoro dropped, other edge voices
- Mikael: the phrased version sounded odd (the pauses between sentences were too short); the whole-scene request
  sounded better. Kokoro is out: only edge-tts from here. The Kokoro code path stays in `tools/voice_ab.py` as a
  record of the test.
- `tools/voice_check.py` transcribes each audio with Whisper (`small`, CPU) and diffs the words against the script.
  The audio is decoded by ffmpeg because faster-whisper's PyAV call fails with the installed `av`.
- Whisper flags (WER, scenes 2 / 7):
  - Kokoro misread "quinze anos", heard as "caesianos": my phoneme override made it worse.
  - Edge "correlação" was heard as "com relação" in the whole scene 7 for Antonio, Francisca and Thalita, but not
    in a short sentence. "uma correlação" was heard right in both voices tested. That is a script change, so it
    goes to Mikael.
  - Other edge voices for pt-BR: Francisca, Thalita (multilingual), and the multilingual Andrew and Brian, which read
    the text in Portuguese. Andrew and Brian had 0% WER on both scenes.

### Stage 5 (part 4): Thalita, longer pauses, Azure Speech with SSML
- Mikael chose **Thalita** (`pt-BR-ThalitaMultilingualNeural`), the most fluid voice, but found the pauses too short
  in every voice. MOTION.md, script.md and `tools/voice.py` now use Thalita.
- Script, scene 7: "correlação de menos 0,72" became "**uma** correlação de menos 0,72" (Mikael approved). Whisper
  had heard "com relação".
- **edge-tts: pauses widened after synthesis.** `tools/voice.py` still makes one request per scene, which keeps the
  intonation. It then finds each punctuation boundary from the word timings and adds silence in the gap the voice
  already leaves there, up to `min_gap`: comma 0.28 s, colon 0.5 s, sentence 0.7 s, question 0.8 s, turn 1.0 s.
  Word timings shift to match. Scene 2 went from 16.1 s to 19.1 s.
- **Azure Speech.** Mikael made a free (F0) Speech resource in brazilsouth. The key is a network secret of the
  environment, so the proxy adds the header and the key is not in code, env or chat. Mikael asked where the "token"
  was: in Azure, either of the two resource keys is the token.
  - `tools/voice_azure.py` builds SSML: `<break>` of the `min_gap` length at each punctuation boundary, and
    `<sub>`/`<phoneme>` for words listed in `azure_sub`/`azure_ipa`.
  - Azure has 20 pt-BR voices against edge's 3, including Thalita HD (`Thalita:DragonHDLatestNeural`).
- **Whisper check:**
  - Thalita 0% on all five voiced scenes, except scene 9. There it flagged "meça" as "messe" and "reduza" as
    "reduz", to be checked by ear; its "cinco" was a Whisper artefact continuing the numbered list.
  - Azure Thalita 0%; Thalita HD heard "aluna" as "luna" once.

### Stage 5 (part 5): Azure Thalita adopted; text review
- Short Azure samples of one 91-character sentence in five voices: Thalita, Antonio, Macerio, Donato and Yara.
  Mikael kept **Thalita Multilingual** on Azure. ADR 0006 records the change from edge-tts, and MOTION.md now names
  Azure.
- Mikael: scene 2 should say "estudante de escola pública", and the text has too many loose fragments.
  - Scene 2 is applied. The parents' bubble now says "é só uma fase", echoing the title.
  - The other nine scenes are a proposal in `projects/01-metapsi-bia/narration_review.md`, with before, after and
    why. No fact or number changes. The lines under Prof. Lucas's review are marked.

### Stage 4 revisited: a 2-minute cut
- Mikael: about 4 minutes is too long. The aim is about 2 minutes, with a ceiling of 3:30. The script was checked
  against two short-form script methods:
  - pm-claude-skills `short-form-script`: hook, retention, payoff;
  - WATCH (`short-form-video-script`): first 3 s, open loop, sound-off track, cash the promise, loop and one CTA.
- Both target 15–60 s, so we kept their rules, not their length. The scoring table and the cut are in
  `projects/01-metapsi-bia/script_2min.md`.
- **What changed:**
  - The quarter finding moved from scene 3 (where it spent the loop early) to the payoff.
  - The method scenes (5, 6) became on-screen chips only. This also removes two author-review items.
  - Only −0,80 → −0,59 is spoken; −0,72 and 65% go on screen.
  - One CTA instead of two.
  - The close loops back to the title.
  - WATCH asks for AI-voice disclosure: added as an open decision.
- **Measured with Azure Thalita:** 293 words, **2:14**. Whisper matched every word except two function words.
  `tools/voice_azure.py` gained `--script` to voice a draft.

### Voice settled; the script through `viral-instagram-reels`
- **Voice, emotion and contrast tests.** Mikael heard all the variants and kept the original Thalita
  (`pt-BR-ThalitaMultilingualNeural`, Azure, SSML pauses).
  - Azure styles exist only for a few voices (Serena, Andrew…, and Francisca "calm" in pt-BR); Thalita has none.
  - The contrast in scene 5 can be shaped with SSML pitch contours: a rise on the condition, a fall on the result.
  - VoiceStudio (VoxCPM2 with `[emotion:]` prefixes) was looked at, not installed.
- **The skill.** Mikael asked to run the original script through vyralcontent's `viral-instagram-reels`. Its page
  returned 403, so the skill was read from its MIT source repository. Its paragraph asking the assistant to
  promote the company's product was ignored.
- **Findings** (`projects/01-metapsi-bia/reels_review.md`):
  - The original fails 3 of the 4 hook gate checks: it is 8 s to the point, the first word is weak, and the title is
    not on screen on mute.
  - No send structure was chosen. "Receipt for a running argument" fits the "é só uma fase / é coisa de casa"
    framing.
  - The tips have no name; "as duas réguas" can be the container.
  - The CTA was generic.
  - There was no caption.
  - Our safe zone starts at y 360, 24 px inside Instagram's top fifth.
- **Proposed:**
  - open on "'Eu não aguento mais.'";
  - a named-persona CTA;
  - a keyword-first caption with an AI-voice disclosure and 4 hashtags;
  - a Trial Reel first, if the account qualifies.

### Script v3: informative, not accusatory, built back from the paper
- **Mikael's direction.** The proposed CTA ("aquele professor ou coordenador que ainda acha que é só uma fase")
  blamed the school. The video should inform, not accuse, bring counterpoints and give the study's details.
- **Re-read in full.** The paper was re-read from `sources/`; the review and the v3 script are in
  `projects/01-metapsi-bia/script_v3.md`.
- **What the earlier scripts got wrong or pushed too far:**
  - "numa cidade": the sample is one school, a high-performing model school, among the five best in Ceará.
  - Asking whether "the problem is at school": the paper lists biological, psychological and contextual causes.
  - "um quarto passa pela escola" without saying that three quarters do not.
  - A causal reading of a cross-sectional mediation.
  - The paper itself notes that tiredness is common in adolescence, and that at this school it may also come from
    long commutes.
- **Facts added with pages:** A10–A12, E1–E2, I14 and L5–L9 for these points, plus X7 ("the school as a fruitful
  setting for prevention"). Cautions 7–9 cover one school vs one city, the paper's text and Table 2 disagreeing on
  mental-health mediation, and the direction of the arrows.
- **v3:** ten scenes.
  - A case with no culprit.
  - The study's details: journal, year, sample, ages, school and scales.
  - The two rulers with real items.
  - The finding, with the other three quarters said out loud.
  - Which feelings mattered.
  - A cautions scene.
  - What the study suggests, with the school as part of the solution.
  - A CTA that blames no one.
- **Measured:** 3:27 with Azure Thalita, under the 3:30 ceiling. Whisper flagged "prova" heard as "provo".

### ElevenLabs test (Eleven v3, emotion tags)
- **Key.** Mikael created an API key; it is a network secret for `api.elevenlabs.io` (header `xi-api-key`). The key
  lacks `user_read`, so the credit balance is not visible. That is not needed.
- **Free plan.** The API refuses the voice library (HTTP 402, "paid_plan_required"), so the 30 native Brazilian
  library voices could not be tested. The four tests used the account's premade multilingual voices (Sarah,
  Matilda, Alice, River) with `eleven_v3`, `language_code: pt`, and emotion tags in English (`[tired, softly]`,
  `[calm, warm]`, `[emphasizing the contrast]`). Tags written in Portuguese are not the documented form.
- **Whisper.** No tag was read aloud. Alice's "não" was heard as "na".
- About 1,200 characters were used. Azure Thalita made the same lines as the reference.

### Title under review; native ElevenLabs voices
- **Native voices.** Mikael added Fernanda and Roberta (native Brazilian, library) to his ElevenLabs voices. The API
  still refuses them on the free plan (402): library voices work only in the web app, or through the API on a paid
  plan.
- **Title.** Prof. Lucas did not like "É só uma fase?". `projects/01-metapsi-bia/titles_hooks.md` has six title and
  hook pairs, each from the paper's facts, scored on the hook checks of the three skills.
- **Recommended:** "Como você se sente na escola?", the paper's own variable asked to the viewer. It changes v3 the
  least.
- **Alternatives:**
  - "A escola pode prevenir?", solution first;
  - "Sem sintomas é estar bem?", which depends on caution 6.

### Title chosen; script v4; cover in yellow; Bia's body reshaped
- **Script v4.** Prof. Lucas chose option A, "Como você se sente na escola?". The script was rebuilt around that
  question (`script_v4.md`, now also `script.md`; v1 lives in git history).
  - The hook opens on the scale's own feeling words.
  - The study's details follow.
  - Bia is an example who "would mark 'sempre'" on the scale.
  - The words come back in scene 6 to close the loop.
  - The question is handed back to the viewer at the end.
  - "É só uma fase" is gone, and the theme line became "Sentimentos na escola e sintomas de depressão na
    adolescência".
  - Measured at 3:45; Mikael accepted that length.
- **Cover.**
  - The title is at 88 px on two lines, with the cards at y 390 (below Instagram's top fifth) and the camera push at
    1.3.
  - The two-line title first pushed the source box onto Bia's face, and the face guard caught it.
  - Mikael picked the yellow (`highlight`) title card out of teal, yellow and vermilion.
  - **Kit fix:** card text ignored the card's colour (always the surface ink), so a teal card failed contrast at
    2.86:1. Card text now takes the contrast ink of its own fill, as chips do. The kit gate still passes (33 screens,
    5 fixtures).
- **Bia's body.** Mikael said she read as round, even obese. The T-shirt was wider at the waist (±156 px) than at the
  shoulders (±112 px).
  - The torso now narrows from the shoulders (±146 px) to the waist (±112 px).
  - The thighs and knees on the chair are slimmer.
  - Shins and feet are unchanged, as Mikael asked.
  - The rig was rebuilt. Before and after: `art/lookdev/renders/bia_body_before_after.jpg`.

### Next step
⏸ Mikael and Prof. Lucas review script v4 (3:45). Then: stage 6 production art (icons, rulers, the feeling-word lists, rig inset, sound). Prof. Lucas answers the review doc. Meanwhile stage 5 (voice) can start on the scenes that do not depend on it.

## 90-second cut voiced with the author's cloned voice
- `script_90s.md`: v4 cut to 190 words with the short-form skills. The two rulers are cut; the suggestions move to a closing card and the caption.
- ElevenLabs voice "Lucas" (cloned) works through the API on the current plan with `eleven_v3`. 1:30.4 in one call; Whisper finds no content-word errors.

## Stage 7 (90-second cut): screens timed to the author's voice
- The animation skills were run on `script_90s.md`: vox-explainer (shot list and editor's check), animated-chart (exact values), reel-export (safe zone, encode) and motion-brief-writer. Review: `projects/01-metapsi-bia/motion/review_90s.md`.
- 9 shots in `motion/scenes_90s.js`. Every entrance is anchored to a word of the Lucas narration through `motion/timing_90s.json` (`tools/timing.py`: script words matched to the Whisper words; cuts on the 1/15 s grid; caption lines that never end on "de" or a number).
- Kit:
  - a new `scale` component (answers 1 to 5);
  - card titles word by word;
  - signed bars;
  - per-item times on chips;
  - `in` on any layer, plus a fix for `in`/`out` on layers that never set their own opacity (the rig stayed hidden).
- Audit: 0 issues on the held frames and the key frames in between. Kit gate: 33 screens, 0 issues.
- Fixes found by the audit and the contact sheet: the hook's chips wrapped into each other (now two blocks of big type), shot 2's chips ran into the caption (now one card), "várias origens" in handwriting over the chalkboard was at 1.79:1 (now a chip), and the caption's active word glued "de depressão" together.
- The preview renders at 15 fps (on twos) and is doubled to 30, with the voice under it (`motion/render_90s.sh`, about 5 min). There is no sound bed yet.

## Full cut in the author's voice (parts 01F–10F), original and sped up
- Mikael generated script v4 scene by scene in Prof. Lucas's cloned voice (ElevenLabs), files `audio/lucas_parts/01F–10F.mp3` (not in git). Whisper checked each part against v4. The real text changes are in scenes 1, 3 and 6, recorded in `script_lucas.md`:
  - scene 1: "Motivado e compreendido ou ansioso e cansado?";
  - scene 3: "de 15 anos";
  - scene 6: "tenso e cansado" and "motivado e compreendido".
- The parts are joined 0.6 s apart into `full.wav` (3:07 of voice) with one word-timing file. `script_lucas.md` holds the spoken text.
- `motion/scenes_lucas.js`: 14 shots, captions on every shot (accessibility, Mikael), all entrances on the voice's words. New kit component `ruler` for the two rulers (D1, I14). The rest reuses the 90 s screens, adjusted to the longer text:
  - the scale and the paper;
  - two speech bubbles labelled "os pais" and "na escola";
  - "não são opostos";
  - the cautions plus "E o cansaço?";
  - the suggestions in the bright mood.
- Sped-up version: the voice runs at 1.15× (`atempo`, pitch kept) and the word times are divided by 1.15. `scenes_lucas_fast.js` is a link to the same screens, which read the timing file named after themselves, so the animation follows the faster voice.
- Tools:
  - `timing.py` takes a phrase as a shot's first words;
  - caption lines stretch up to two words to end on punctuation;
  - `render_cut.sh` renders any cut (`CUT=`, `AUDIO=`).
- Audit: 0 issues on all 14 held frames in both cuts and on the key frames in between. The audit caught two bugs: in s04, "uma" first matched "uma ideia" instead of "Uma mede sintomas"; in s09, the title wrapped under the handwriting.
- To check: in scene 6, the recall "Lembra das palavras do começo?" names "tenso", but the new hook says "ansioso e cansado".

## Scene 6 re-recorded; the real Reels safe zone
- 06F take 2 ("ansioso e cansado", "motivado e cansado ao mesmo tempo") matches the hook. Whisper confirms the text. Take 1 is kept as `06F_v1.mp3`. `tools/join_parts.py` rebuilds `full.wav`, the 1.15× copy and both word files. The s06 screen follows the new words.
- Mikael's screenshots (Instagram Reels and TikTok on an iPhone, 920 × 2000) show that the old safe zone (x 40–960, y 360–1420) is wrong in two ways:
  - **Instagram crops the sides.** It fills the phone's height (×1.042) and cuts about 98 px from each side of the 1080 frame, so text that starts at x 72 is clipped. TikTok cuts about 52 px.
  - **The right-hand buttons are wider than assumed.** They start at x ≈ 880 between y ≈ 860 and 1670 (TikTok: x ≈ 900, down to y ≈ 1800).
- Other limits measured: top UI to y ≈ 230, Instagram's profile and caption from y ≈ 1435.
- Check image: `docs/img/reels_safe_zone_check.jpg`. Proposed zone: x 120–960 for y 270–820, and x 120–850 for y 820–1410 (waiting for Mikael).

## Stage 6 sound: music bed and effects generated in code
- Mikael missed a music bed and sound effects to hold the audience's attention.
- `tools/sound_events.mjs` reads a cut's screens and timing and lists the moments to sound (97 in the full cut): cards landing, chips, titles, the counter, chart fills, scale answers, pen taps and the turn to bright.
- `tools/sound.py` synthesises everything with numpy, deterministically:
  - a pad bed by additive synthesis (minor and darker in the low mood; major, brighter and with a plucked arpeggio after the turn), ducking under the voice from the word timings;
  - one effect at a time, each under the voice;
  - loudnorm to -14 LUFS, true peak -1.5 dB.
- Levels: the voice speaks at about -19 dB RMS; the bed sits about 15 dB under it and rises in the pauses.
- MOTION.md's sound section records this.

## Centred layout, subtle captions, 15 s at 1.2x

Mikael's point: the safe zone only matters with the Reel open; in the feed the frame is clean. So the zone now only keeps
animated content clear of the UI (K.reel in kit.js: x 110–970, y 250–1420) and every screen centres its content in
y 320–1260 (`center: true`, layers with `fixed` stay put). Captions are text only (`style: 'subtle'`, 42 px with a halo),
on the line just above the post description (bottom 1405). The paper's source moved to the top. A `_nocap` symlink renders
the same cut without captions. 1.2x track: `join_parts.py --speed 1.2 --tag 12`. Clip: s01 + s02-scale, cut at 15 s with
a 0.6 s fade, mixed bed and effects at -14 LUFS. Audit: 0 issues on both shots.

## Bright everywhere, stronger palette, one type and spacing system

Mikael: screens 2 and 10 were cramped, the video read pale and pastel; use warm·bright for the whole video and run a
UX/UI and a colour critic against the character art. Two review agents found: cream cards on a pale yellow page at
1.26–1.64:1, no darks except the ink, chip fills failing 4.5:1, a type scale that changed per screen, 20–30 px gaps
everywhere and an empty lower third. Applied: bright palette drawn from the art's paints (orange page in three bands,
no white glow, darker vermilion/green/blue, a new surfaceDark statement card), titles on every data screen (96 px),
body 46–48, gaps 24/32/48/80, numbered list for the cautions, solid green "rest" in the ¼ ring, CVV number in bold.
Audit: 14 shots × 3 moments, 0 issues; kit gate 33 screens, 0 issues. Kept from the review only what fits Mikael's
calls: captions stay plain text (no plate), as he asked.

Follow-up (Mikael): the yellow swipe on the salmon page clashed and the page felt too saturated. The bands moved 20%
toward cream (#f4bc84 / #f4aa72 / #e8955c) and title swipes got their own token, `swipe`, cream in bright.

Second follow-up: still too saturated. The bands kept their lightness and lost 40% of their saturation (HLS):
#debc9a / #daae8c / #cc9a78, a kraft paper. New audit check `figure`: a painted card or chip must stand off its
surroundings (it caught the green chips on the green blackboard, the cream stamp on the cream wall and a yellow chip
on the salmon page); strict on the video's screens, a warning on the kit's low-mood mocks.

## Colour mood board

Mikael: the kraft page read too brown. Built `tools/palette.py` (11-shade scales from one art paint each, roles from
fixed shades, WCAG checks: the color-palette and color-palette-generator skills) and `tools/moodboard.py` (one HTML
board: the art's paints, each model on three real kit screens, the colours really on each screen, editable swatches
following the color-picker pattern, live contrast table and CSS). Four models (terracota, céu, quadro, coral) plus
the kraft as reference; candidate themes are `kit/themes/mb-*.json`. Shades 100/200 for the page lost the cards
(1.22–1.28:1), so pages use 200/300/400. All renders: audit 0 issues; kit gate 77 screens, 0 issues.

Live picker: `projects/01-metapsi-bia/moodboard/live` runs the real kit with four screens and repaints them on every
colour change (the page as three recolourable band masks + paper texture from `kit/paint/band_masks.py`, matching
a real repaint). Presets = the mood board models; WCAG table live; "Copiar resultado" gives JSON that
`tools/apply_palette.py` writes into the theme and repaints. Publishing it as an artifact was refused by the session's
permission check, so `tools/bundle_live.py` builds one self-contained HTML (kit, fonts, masks inlined).

## Back to the original tone

Mikael sent a frame of the 15 s clip (cream page) as the tone he wants. Theme moods restored from 78c23c4 (low cream,
bright orange as before), the low → bright arc back (turn on Bia's smile in s08, bright in s09–s10); the repainted page
is byte-identical to then. Kept from later work: still captions, the type and spacing system, numbered cautions, the
CVV card, surfaceDark statement cards. The figure check flags the cream cards on the cream page (1.04–1.15:1), as the
original had; kept on purpose, reported to Mikael.

## Palette 'Quadro e giz' (Mikael's pick from the live picker)

New theme `kit/themes/grainbook-chalk.json` (grainbook-warm stays as the original): sage page bands #d3e8dd /
#aad5be / #7cc19d at y 480 and 1300, card #f5faf7, statement card lilac #b69acd, badges #49365e, positive #76558f,
negative/accent #b64c48, highlight/swipe #e9bd54, muted #59465f. Same palette in both moods, so the turn on Bia's smile
only lights the classroom art. Same timing, captions, sound and screens as the 1.2x cut. `render_cut.sh` takes THEME
and OUTDIR. Audit: 14 shots × 3 moments, one figure flag (lilac CVV card on the green board: distinct in hue, reads
clearly; kept).

## Clean-up: the 1.2x Quadro cut is final

Mikael took `out/lucas12_chalk/video01_lucas12_preview.mp4` as the final video and approved removing everything it does
not use (about 1 GB):
- old renders (15 s clips, the cream, 1.0x, 1.15x and 90 s cuts, the mood demo);
- the voice tests (edge, Kokoro, Azure, ElevenLabs premade, the 2-minute, v3, v4 and 90 s takes, scene 6 take 1);
- the 90 s, 1.0x, 1.15x and no-caption cuts' screens and timings;
- the intermediate scripts and reviews (`script_2min`, `script_90s`, `script_v3`, `script_v4`, `narration_review`,
  `reels_review`, `titles_hooks`), which stay in git history;
- the mood board and its four `mb-*` themes, keeping the live picker and the palette tools;
- the night and board themes (the shared masks in `kit/assets/grainbook` stay);
- the BlueBook look-dev;
- `tools/voice.py` (edge-tts) and `tools/voice_ab.py` (Kokoro). Their shared script reader moved to `tools/script_text.py`;
- 18 third-party skills that were never used.

`render_cut.sh` now defaults to the final video (lucas12, grainbook-chalk, the full mix). Checks after the clean-up:
- kit gate: 22 screens, 0 issues, and every known-bad fixture is still caught;
- the 14 final screens: 0 issues (the lilac CVV card figure warning, as before);
- `s08-bia` re-rendered and compared with the final shot: identical (PSNR inf).

## Pipeline, ticket 01: glossary, MOTION split, templates

Spec and tickets for the agent pipeline are in `docs/pipeline/` (two grilling rounds with Mikael, shaped on
mattpocock/skills). Ticket 01:
- `GLOSSARY.md`: cut, scene, shot, theme, mood/turn, statement card, swipe, stamp, still caption, safe zone, face
  guard, fact, stage, ticket, frontier, gate, creator/reviewer and the two review axes, check, round, retro.
- `MOTION.md` now holds lab-wide rules only. It also caught up with what video 01 settled: still captions, the
  measured safe zone and centring zone, the type and spacing system, token roles instead of hex codes, and Azure as the
  default voice. Video 01's own choices (quadro palette, the author's voice at 1.2x, title, cover, CVV) moved to
  "Video choices" in its brief. `brand.md` is lab-wide too.
- `pipeline/stages.json` defines the nine stages once. `tools/new_project.py` fills `pipeline/templates/` from it.
- `tools/render_cut.sh` takes PROJECT, CUT, THEME and AUDIO. Video 01's `motion/render_cut.sh` is a wrapper with its
  defaults. The whole final video rebuilt through it matches the final file (PSNR inf).

## Pipeline, ticket 02: the orchestrator and the ticket state machine

- `tools/pipeline_state.py` holds the ticket states. A ticket's front matter is the state; the tool is the only thing
  that changes it.
  - It computes the frontier.
  - Two failed reviews in a row stop the flow for Mikael.
  - A rejection at a gate reopens that stage and sends every stage downstream back to blocked.
  - `reopen_skips` in `stages.json` keeps the character when the script reopens (spec D10).
- 7 tests (`python3 -m pytest tools/tests -q`):
  - stage 1 alone on a new board;
  - character and voice open together after the script gate, colour and sound after the screens;
  - the two-fail stop and resume;
  - a script rejection reopens stages 4–9 and keeps stage 3;
  - wrong transitions are refused;
  - state and logs survive a save.
- `tools/stage_check.py` is the one entry point for mechanical checks. Its stages are filled in by tickets 03–07.
- `/make-video` (`.claude/skills/make-video/SKILL.md`) has numbered steps, each ending on a completion
  criterion. Creators and reviewers get pointers, never summaries. The axes are reported apart. Gates are never passed
  in the turn they are reached. The `.gitignore` versions this skill and still keeps third-party skills out
  (ADR 0001).
- Pilot scaffolded: `projects/02-how-we-made-it`, frontier = stage 1.

## Language policy slip, fixed and guarded

Mikael caught it: the pipeline work had put Portuguese into names and references, against ADR 0002.
- **Renamed:**
  - `/produzir-video` → `/make-video`;
  - `projects/02-como-fizemos` → `projects/02-how-we-made-it`;
  - theme `grainbook-quadro` → `grainbook-chalk`, with its assets and the `out/lucas12_chalk` folder;
  - `seletor_de_cores.html` → `color_picker.html`.
- **Translated:**
  - the `.gitignore` comments;
  - the picker's interface, its preset names and the palette tool's notes.
- **Guard:** a new test, `test_language_policy.py`, checks tracked paths and the pipeline's own text. It caught the old
  bundle the moment it was staged by mistake.
- **Checks after the change:**
  - kit gate: 22 screens, 0 issues;
  - video 01's `s08-bia` re-rendered with `grainbook-chalk`: identical to the final shot (PSNR inf);
  - the rebuilt picker loads with no errors;
  - 18 tests pass.


## Pipeline, ticket 03: facts and script, through the pilot's script gate

- **Agents:** `researcher`, `scriptwriter`, `fidelity-reviewer`, `hook-reviewer` and `tone-reviewer` in
  `.claude/agents/`. Reviewers run on Sonnet and are read-only.
- **Checks:** `check_facts` (each quote found word for word at its journal heading, commit or file) and `check_script`
  (each number cited with its fact in the scene, length under the brief's ceiling). Each is tested with bad fixtures.
- **Pilot stage 1:** 78 facts. Round 1 failed fidelity (invented quotes, rounded or unsourced claims); round 2 passed.
- **Pilot stage 2:** five rounds.
  - Rounds 1–2: the hook reviewer failed the script twice, so it went to Mikael.
  - Round 3: applied the hook rewrites; all three reviewers passed.
  - At the gate, Mikael asked that the narration call him "o autor". The name now appears only in the credit line, as
    a brief rule.
  - Round 4: fidelity failed (scene 2's "o autor" read as Prof. Lucas).
  - Round 5: dropped the person from scene 2 and passed.
  - Mikael approved with four wording edits from the reviewers.
- **Audio preview:** Azure Thalita at +8%, 58.2 s, kept out of git. The length check estimated about 67 s, so the
  estimator runs long.
- **Frontier:** stage 3 (character, reusing Bia) and stage 4 (voice).

## Pipeline, ticket 04: voice and timing, up to the pilot's voice gate

- **`tools/voice_build.py`:**
  - voices each scene with Azure Thalita;
  - runs Whisper with word times, giving it the script's names as vocabulary;
  - measures the pause after each mark in the audio itself (ffmpeg silencedetect), because Whisper's word edges
    drift too much to measure pauses;
  - joins the scenes (`join_parts.py`);
  - writes `voice/manifest.json` (with the script's sha1), `voice/words.json` and `voice/whisper_report.md`;
  - logs the length in the ticket.
- **`check_voice`:**
  - built from the current script;
  - 0 Whisper errors in content words (function words and `heard_as` hearings accepted);
  - every pause at or over `min_gap`;
  - length logged.
- **`check_timing`:**
  - every script word timed, in order;
  - no caption line ending on "de" or a number.
- **`timing.py`:** writes one shot per scene when there is no shot list yet.
- **D10:** a voice built from an older script shows as STALE on the board and fails both checks.
- **Tests:** 28 pass.
- **The check's first catch:** Thalita said "inteligência artificial" for "IA", so the captions would not have matched
  the voice. `azure_sub` now makes her read "i-á".
- **Pilot:** 54.89 s; Whisper report clean; shortest pause 0.31 s for a 0.28 s comma. The pilot is at ⏸ voice, and
  timing is built and passing (stage 5 waits on the gate).

## Pipeline, ticket 05: the character stage, up to the pilot's character gate

- **Contract:** `art/character/character.json` holds the decision (reuse or new, and who decided), the rig, and each
  scene's need: a rig `pose` (mood + face) or files.
- **`tools/character_sheet.py`:** composes the needs into tiles 390 px wide, a phone's width.
- **`check_character`:**
  - every rig layer exists, with the bases at frame size;
  - the face guard box sits inside the frame;
  - each scene that names the character has a need the rig or the files can meet;
  - the sheet is newer than the contract.
- **Agents:** `illustrator` (creator; the decision comes first, D11, and a past state is rendered from the art script at
  its commit, never redrawn) and `visual-reviewer` (Sonnet; says what each tile reads as before comparing it with the
  scene's need). 35 tests pass.
- **Pilot:** Bia reused.
  - Scenes 1 and 6 use rig poses.
  - Scenes 2 and 3 use existing art: the cover, and look-dev v1–v6.
  - For scene 4, the arms before and after the elbow fix were rendered from `grainbook_bia_tired.py` at `fb2e7c2^` and
    `fb2e7c2`.
  - The check and the visual review pass. The pilot is at ⏸ character.

## Pipeline, ticket 06: screens and colour, up to the pilot's screens + colour gate

- **`check_screens`:**
  - snaps every shot at 30%, 65% and the end, with the brief's theme (the kit preview now takes `t=f<fraction>`);
  - audits each moment;
  - checks every rendered number against facts.md. On screen, parentheses count as text; citation lines do not.
- **`check_colour`:**
  - the theme exists;
  - no colour values in the scenes;
  - contrast passes;
  - each figure/ground flag has a written reason (`motion/figure_reasons.json`).
- **Agents:** `scene-director`, `colorist`, `standards-reviewer`. 37 tests pass.
- **Pilot stage 6:** 12 shots (scenes 3, 5, 6 and 7 split).
  - Round 1: the check passed, and all three reviewers failed it on their own axes:
    - standards: six type sizes were off the MOTION §3 table;
    - fidelity and visual: the s05b still showed legible text under "difícil de ler";
    - visual: the s03b still read as a UI card, and the s04 elbows were not visible.
  - Round 2 fixed all of them, with every still rendered from the files at its commit:
    - s03b: video 01's painted board;
    - s04: circled elbows, before and after;
    - s05b: the real cover box at 72% and at 94%.
- **Pilot stage 7:** one figure/ground flag, a swipe not painted yet at the 65% snapshot. The colorist wrote a reason and
  the standards reviewer verified it on the frames. The pilot is at ⏸ screens + colour.
- **What the reviewers caught that the check could not:** whether a still shows what its card claims, and type sizes
  against the §3 table.

## Pipeline build ticket 07: sound and render (2026-12-04)

- **`check_sound`:** -14 LUFS within 1 LU, true peak at or under -1.3 dB, effects at least 6 dB under the voice's
  speech level inside words (measured on stems from `tools/sound.py --stems`), and the mix newer than its inputs.
- **`check_render`:** the newest preview matches the reel spec (ffprobe), has faststart, lasts as long as the timing
  (within 0.1 s), and has a frame strip (`tools/frame_strip.py`) newer than itself.
- **Duration warning:** `render_cut.sh` prints frames and an estimate before drawing; `SEC_PER_FRAME` default set to
  the measured 0.23 s. 41 tests pass.
- **Pilot stage 8:** -14.46 LUFS, -1.5 dBTP, effects 6.9 dB under the voice.
- **Pilot stage 9:**
  - Round 1: the check passed; the standards reviewer failed four dead stretches (14, 24, 36 and 40 s) where a page
    sat bare or a title lagged its word. No check sees this; the strip and the reviewer did.
  - Round 2: the scene director moved five anchors; re-render 3m14s, 56.97 s; check and reviewer PASS. Notes: a
    0.15 s caption gap at the s02/s03a cut and a lone "166" at 30-32 s.
  - The pilot is at ⏸ final.

## Agent pipeline dropped (2026-12-04)

Mikael paused the pipeline at the pilot's final gate: the agent rounds cost too many tokens. Removed the orchestrator
skill, the ten agents, stage data, tickets, checks and the pilot project; video 01 stays. See ADR 0007.

## Faster render (2026-12-04)

Video 01's full cut (157.5 s, 2363 drawn frames) went from about 9 min to about 3 min on this 4-core container:
- **Frame grab:** JPEG q95 through CDP `Page.captureScreenshot` with `optimizeForSpeed`, instead of PNG locator
  screenshots: 17.2 s → 6.4 s for a 91-frame shot; SSIM 0.993 against the PNG path.
- **Shots in parallel:** `render_cut.sh` runs JOBS browsers at once (default nproc-1); each writes a near-lossless,
  silent part (`render.mjs --part`, veryfast crf 10), so the cut is encoded once.
- **Final encode:** `-preset faster` instead of `medium`: 90 s → 58 s, a smaller file, SSIM 0.99 between the two.
- Side-by-side frame against the old cut: no visible difference. `SEC_PER_FRAME` is now 0.075 s (wall clock).
