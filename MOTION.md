# MOTION.md

Read this in full before designing, painting or animating anything for the lab's videos. These are the **lab-wide**
rules. Each video's own choices (theme and palette, voice, title, cover text, topic rules such as the CVV card) are in
its `projects/NN-slug/brief.md`, under "Video choices". Words in *italics* are defined in `GLOSSARY.md`. Where a value is
not settled, it says **ASK ME**.

Format: 1080 × 1920 (9:16), 30 fps, animated on twos.

## 1. Layout

- **Safe zone** (measured on Instagram Reels and TikTok, iPhone, `K.reel` in `kit/components/kit.js`):
  x 110–970, y 250–1420. It keeps animated content clear of the opened Reel's UI. In the feed the frame is clean, so
  the zone is for animated content, not for the art.
- **Centring:** every screen centres its content vertically in y 320–1260 (`center: true`); over the character, in
  y 300–930. Layers marked `fixed` stay where they are put.
- **Captions** sit on the line just above the post's description (bottom 1405), x 120 to 880. The source line sits
  at the top (y 262).
- **Spacing:** 24 inside a group, 32 between stacked cards, 48 from header to content, 80 between groups.
- One idea per screen.

## 2. Colours

Colours come from the video's kit theme (`kit/themes/<id>.json`), named in its brief. Every theme fills the same
roles:

| token | what it is for |
|---|---|
| bg | the page (painted paper bands under it) |
| surface | cards and chips |
| surfaceDark | the one *statement card* per screen: conclusions, the paper, help lines |
| swipe | the painted *swipe* behind a marked title word |
| onBg / onSurface | main text |
| muted | meta lines, axis notes, sources |
| accent | the one word that matters, negative values, the *stamp* |
| accent2 | number badges, the "rest" of a whole |
| highlight | a chip that must stand out |
| positive / negative | the two directions of a value |
| neutral | inactive parts of charts |
| line | arrows, axes |
| shadow | painted card shadow |

- A theme has two *moods*, **low** and **bright**. A screen can sit in one or cross from one to the other (the
  *turn*, about 1.6 s, ease in-out). Every colour is interpolated and text inks are recomputed each frame.
- **Text never takes a fixed colour:** the kit picks the ink with the best contrast on what is really behind it.
- A painted card or chip must stand off what is around it (the audit's figure/ground check). A flag that stays needs a
  written reason in the review log.
- New palettes are tried in the live picker (`projects/01-metapsi-bia/moodboard/live`) and written into a theme with
  `tools/apply_palette.py`.
- The art is painted with its own paints in its art script and graded per mood; the theme does not repaint it.

## 3. Type

| role | font | size in the 1080 frame |
|---|---|---|
| hook / opening title | Fraunces 900, line height 1.02 | 88–112 px |
| scene title | Fraunces 900 | 96 (84 when long) at y 400 |
| big number (counter) | Fraunces 900 + Nunito 54 px label | 260 px |
| chart values | Fraunces 900, tabular figures | 56 px |
| card title | Fraunces 900 | 48–60 px (72 on a help-line card) |
| body, chips | Nunito 800 | 46–48 px |
| captions | Nunito 800, text only with a halo of the page colour | 42 px |
| card meta | Nunito | 34 px |
| sources | Nunito | 30 px (the minimum for any text) |
| handwritten notes | Caveat 700 | 44–60 px |

On-screen text and voice are in the video's language (pt-BR so far), sentence case. Numbers are written exactly as in
the video's `facts.md`, never rounded.

## 4. Timing

- **In:** 0.35–0.5 s. Titles come in word by word, 0.12 s per word. A marked word gets its swipe 0.1 s after the last
  word, over 0.45 s. Chips arrive 0.15 s apart, stacked cards 0.3–0.45 s apart.
- **Data:** counters 1.4 s, bars 0.35 s apart, donut 1.5 s. Every animation lands on the exact value.
- **Hold:** as long as the narration needs. Every entrance is anchored to a word of the voice (`timing_<cut>.json`),
  not to a fixed beat.
- **Captions:** *still captions*. A line shows whole from its first word and is cut straight to the next line, with no
  gap and no word highlight.
- **Out:** a 0.35 s fade, or a cut on a sentence boundary.
- **Character:** expression changes crossfade over 0.3 s, blinks last 0.14 s, idle actions come in groups with a
  pause, and there is a slow 1.00 → 1.05 push-in on the face.
- **Pace:** the promise lands in the first 3–5 s.
- **Opening:** the hook, then the title and the theme line on a surface card, all in the first 8 s. They use the
  same words as the cover.
- **Stepped motion: on twos.** The animation updates every 2 frames (`motion.steps: 2` in the theme), so a shot is
  rendered at 15 fps and doubled to 30.

## 5. How things move

- Every frame is a pure function of time (`window.seek(t)`): no clock, no randomness, no CSS transitions.
- Easing:
  - entrances use "back", a small overshoot that settles once;
  - counts and fills use cubic ease-out;
  - mood changes use ease in-out.
- Entrances rise 60 px, pop from 0.82 scale or drop with a 6° tilt, and they settle. Nothing loops in place.
- What makes it feel handmade:
  - painted masks for cards, swipes and badges;
  - hand-drawn arrows with a rough edge;
  - paper grain;
  - a character that idles (blinks, small actions, the push-in) instead of standing still.

## 6. Sound

Voice on top, then a soft music bed and discreet effects, all generated in code.
- **Voice:** the narrator named in the brief. Default: Azure Speech `pt-BR-ThalitaMultilingualNeural` with SSML pauses
  (`tools/voice_azure.py`, ADR 0006). Pause lengths are in the project's `voice/pronunciation.json` (`min_gap`).
  Every take is checked with Whisper against the script (`tools/voice_check.py`).
- **Bed** (`tools/sound.py`): a calm pad. In the low mood it is darker, with minor chords; from the turn it opens,
  with major chords and a soft plucked arpeggio. It sits about 15 dB under the voice and ducks while the voice speaks.
- **Effects** come from the screens themselves (`tools/sound_events.mjs`), one at a time and under the voice:
  - a paper tap when a card lands, a soft pop for chips, a short whoosh for titles;
  - ticks while a number counts, a small bell when it lands;
  - a rising tone while a chart fills;
  - a chime on the turn.
- **Final mix:** -14 LUFS, true peak -1.5 dB (loudnorm).

## 7. Texture, finish and export

- GrainBook: paper grain, crayon and brush strokes, painted flat colour, no outlines on the art.
- UI shapes are painted alpha masks coloured by the theme (`kit/assets/grainbook/masks`). No CSS gradients, glass or
  drop shadows.
- **Export:** H.264 High, yuv420p, limited range, bt709 tags, AAC 48 kHz, faststart. Check with ffprobe. The MP4 goes
  to a GitHub Release, never to git.

### Cover (thumbnail)
- A still, 1080 × 1920, built with the kit and saved as JPG. It passes the same audit as any screen.
- The title, the theme line and the source sit inside the 3:4 centre crop the Instagram grid shows (y 240–1680), with
  the cards below Instagram's top fifth (y ≥ 390).
- The character comes from its rig, pushed in so the face stays clear of the cards.

## 8. Never

1. Never show a number that is not in the video's `facts.md` with its source location; never round one.
2. Never leave text on top of another element or below contrast (4.5:1, or 3:1 for large text). The audit
   (`tools/audit_screens.py`, `tools/check_kit.sh`) must pass with 0 issues.
3. Never put text or a shape on a character's face. The rig marks the face as a guard zone.
4. Never use typewriter text, bouncing loops or wiggles that keep going. Things arrive, settle and hold.
5. Never dramatise distress: no tears, no harm imagery, no alarm colours on a character. A video on mental health
   closes with a help-line card (the brief names it).
6. Never copy someone else's look: not the lab's or a client's visual identity, and not Vox's or Kurzgesagt's.

## 9. Example, done right: the mood turn (11.5 s, `examples/06`–`08`)

1. **0.0–2.6 s, low.** Bia at her desk, tired, the art graded down. She blinks at 1.1 s and taps the pen in groups of
   three.
2. **2.6–4.2 s, the turn.** The pen goes still. The page and the art crossfade to bright: the sun appears in the window
   and warm light falls on the floor.
3. **3.7 s.** Her face crossfades (0.3 s) into a subtle smile. She blinks again, smiling, at 4.9 s. The push-in is
   still going.
4. **5.4–5.8 s.** The caption, then the art, fade out.
5. **6.1 s.** The title comes in word by word, and its last word gets the swipe.
6. **6.8 s.** Three numbered cards stack in, 0.45 s apart.
7. **8.4 s.** The source line. Hold to the end.

## References

Vox and Kurzgesagt are references for principles only:
- one idea per screen;
- the claim on screen with its source;
- a recurring character who carries the viewer through the data;
- colour that tells the story (low → bright).

We do not copy their frames, typography, characters or textures.
