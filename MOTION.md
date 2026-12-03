# MOTION.md

Read this in full before designing, painting or animating anything for these videos. Values come from
`kit/themes/grainbook-warm.json`, `kit/components/` and the frames in `examples/`. Where a value is not settled yet it
says **ASK ME**.

Format: 1080 × 1920 (9:16), 30 fps. Text stays inside the reel safe zone: y 360–1420, x 40–960.

## 1. Colours

One master look: **GrainBook warm** (cream paper, teal and vermilion, mid-century picture book). Two moods: **low** for
the problem part, **bright** for "what helps". The mood crossfades over about 1.6 s; every colour is interpolated and
text inks are recomputed each frame, so contrast holds during the change.

| token | low | bright | what it is for |
|---|---|---|---|
| bg | #f1e2c6 | #daae8c | page (painted bands: #debc9a / #daae8c / #cc9a78 at y 480 and 1300, no glow; kraft, not salmon) |
| swipe | = highlight | #fff6e0 | the painted swipe behind a marked title word (cream on the orange page) |
| surface | #fbf0d6 | #fff6e0 | cards and chips for reading text |
| surfaceDark | #1f4f63 | same | the one statement card per screen (cream text): conclusions, CVV, the paper |
| onBg / onSurface | #241812 | same | main text |
| muted | #6e3f24 | #6b3a20 | meta lines, axis notes, sources |
| accent | #ec3415 | #d8331a | the one word that matters, negative values, "caso ilustrativo" |
| accent2 | #0f6c8a | #2f6a3c | number badges, the "rest" of a whole (blackboard green) |
| highlight | #eaaa38 | #f6c445 | swipe behind a marked word, "¼" |
| positive | #0763bd | #1767c4 | positive correlations and affects |
| negative | #ec3415 | #d8331a | negative correlations and affects |
| neutral | #c9b48f | #b89d78 | inactive parts of charts |
| line | #241812 | same | arrows, axes |
| shadow | #d2a56c | #b4693a | painted card shadow |

Video 01 runs in the bright mood from start to end (Mikael: the low mood read as pale and pastel). The bright
values come from the classroom art's own paints (floor orange, blackboard green, teal dado, sun yellow, sky blue);
a UX and a colour review set them (`docs/journal.md`).

Usage: cream cards for reading, one surfaceDark card for the statement of a screen; one saturated accent family per
screen (the paired positive/negative chips are the exception); badges in accent2; no red next to Bia.

Spacing and type (1080 x 1920): scene title Fraunces 96 (84 when long) at y 400; body and chips 46–48; meta 34;
caption 42; source 30. Gaps: 24 inside a group, 32 between stacked cards, 48 header to content, 80 between groups.

- Text never takes a fixed colour: the kit picks the ink with the best contrast on what is really behind it.
- The art (Bia, classroom) is painted with its own paints in the art script. In the low mood it is graded to
  saturate 0.7 and brightness 0.94; in the bright mood the sky, sun and floor light change and the grade lifts.

## 2. Type

| role | font | size in the 1080 frame |
|---|---|---|
| hook / scene title | Fraunces 900, line height 1.02 | 78–108 px |
| big number (counter) | Fraunces 900 + Nunito 54 px label | 260 px |
| chart values | Fraunces 900, tabular figures | 56 px |
| card title | Fraunces 900 | 48–58 px (80 on the CVV card) |
| body, chips | Nunito 800 | 40–52 px |
| burned captions | Nunito 900 | 52 px |
| card meta | Nunito | 34 px |
| sources | Nunito | 30 px (the minimum for any text) |
| handwritten notes | Caveat 700 | 44–60 px |

Text is pt-BR, sentence case. Numbers are written exactly as in facts.md ("−0,72", "14,88"), never rounded.

## 3. Timing

- **In:** 0.35–0.5 s. Titles come in word by word, 0.12 s per word. A marked word gets its painted swipe 0.1 s
  after the last word, over 0.45 s. Chips arrive 0.15 s apart, stacked cards 0.3–0.45 s apart.
- **Data:** counters 1.4 s, bars 0.35 s apart, donut 1.5 s. Every animation lands on the exact value.
- **Hold:** as long as the narration needs. Every screen is anchored to the voice's word timings (stage 5), not to
  a fixed beat. Captions light up word by word with the voice.
- **Out:** a 0.35 s fade, or a cut on a sentence boundary.
- **Character:** expression changes crossfade over 0.3 s, blinks last 0.14 s, the bored pen tapping comes in
  groups of three with a pause, and there is a slow 1.00 → 1.05 push-in on her face.
- **Pace:** the promise lands in the first 3–5 s. One idea per screen.
- **Stepped motion: on twos.** The animation updates every 2 frames, so 15 drawings per second in a 30 fps file.
  The kit does this for every layer through `motion.steps: 2` in the theme.
- **Sound:** voice on top, then a soft music bed and discreet sound effects, all generated in code.
  - Voice: Azure Speech `pt-BR-ThalitaMultilingualNeural` at +8%, with SSML pauses (`tools/voice_azure.py`, ADR 0006).
    Pause lengths live in each project's `voice/pronunciation.json` (`min_gap`).
  - Bed: a calm pad, generated in code (`tools/sound.py`). In the low mood it is darker, with minor chords; from
    the turn to bright it opens up, with major chords and a soft plucked arpeggio. It sits about 15 dB under the
    voice and ducks while the voice speaks.
  - Effects come from the screens themselves (`tools/sound_events.mjs`), one at a time and under the voice:
    - a paper tap when a card lands, a soft pop for chips, a short whoosh for titles;
    - ticks while a number counts, then a small bell when it lands;
    - a rising tone while a chart fills;
    - a pen tick on a scale answer, and the pencil on the desk;
    - a chime on the turn to bright.
  - Final mix: -14 LUFS, true peak -1.5 dB (loudnorm).

- **Opening:** the first screens carry the video's call: the hook, then a **title** (Fraunces 900, 112 px or more)
  with the **theme line** under it (Nunito, about 44 px), on a surface card, all within the first 8 s. The title and
  theme line are the same words as the cover, so the feed thumbnail and the first seconds match.

## 4. How things move

- 30 fps, animated on twos. Every frame is a pure function of time (`window.seek(t)`): no clock, no randomness, no CSS transitions.
- Easing:
  - entrances use "back", a small overshoot that settles once;
  - counts and fills use cubic ease-out;
  - mood changes use ease in-out.
- Entrances rise 60 px, pop from 0.82 scale or drop with a 6° tilt, and they settle. Nothing loops in place.
- What makes it feel handmade:
  - painted masks for cards, swipes and badges;
  - hand-drawn arrows with a rough edge;
  - paper grain;
  - a character that idles (blinks, taps the pen, breathes in the push-in) instead of standing still.

## 5. Texture and finish

- GrainBook: paper grain, crayon and brush strokes, painted flat colour, no outlines on the art.
- UI shapes are painted alpha masks coloured by the theme, never CSS gradients, glass or drop shadows.
- Backgrounds are painted per mood (`kit/assets/grainbook-warm/`).
- Export: H.264 High, yuv420p, limited range, bt709 tags, AAC track, faststart.

### Cover (thumbnail)
- A still, 1080 × 1920, built with the kit (`projects/01-metapsi-bia/mock/cover.js`) and saved as JPG.
- The title, the theme line and the source line all sit inside the 3:4 centre crop the Instagram grid shows
  (y 240–1680) and inside the safe zone. The cover passes the same accessibility audit as any screen.
- Bia comes from the rig, tired, with her eyes open. The camera is pushed in from the top so her face stays
  clear of the card. The "caso ilustrativo" stamp sits next to her.
- Title: "Como você se sente na escola?" (Fraunces 900, 88 px, two lines), chosen by Prof. Lucas. The title card is
  painted in `highlight` (yellow, Mikael) so the title stands out from the cream source box; the kit picks the text
  ink from the card's own colour. Theme line: "Sentimentos na escola e sintomas de depressão na adolescência"
  (Nunito 42 px, "depressão na adolescência" kept together on one line).
- The cards start at y 390, below Instagram's top fifth (y < 384), where the account name sits.
- The source goes in its own lighter box under the title card (94% opaque, Nunito 700, 36 px; at 72% the chalk
  texture showed through and hurt reading):
  "Estudo brasileiro com 428 adolescentes / Paidéia (2022)".
- No text and no shape on a character's face. The rig marks the face as a guard zone, and the audit fails any screen
  that covers it.

## 6. Never

1. Never show a number that is not in `facts.md` with its page; never round one.
2. Never leave text on top of another element or below contrast (4.5:1, or 3:1 for large text). The audit
   (`tools/check_kit.sh`) must pass with 0 issues.
3. Never use typewriter text, bouncing loops or wiggles that keep going. Things arrive, settle and hold.
4. Never dramatise distress: no tears, no harm imagery, no alarm colours on Bia. The CVV 188 card closes every
   video on this theme.
5. Never copy someone else's look: not the lab's visual identity, and not Vox's or Kurzgesagt's (see References).

## 7. Example, done right: the mood turn (11.5 s, `examples/06`–`08`)

1. **0.0–2.6 s, low.** Bia at her desk, tired, the art graded down. She blinks at 1.1 s and taps the pen in groups of
   three. The caption plate on the wall lights "Mas a escola também pode ser parte da solução." word by word, with
   "solução." in vermilion.
2. **2.6–4.2 s, the turn.** The pen goes still. The page and the art crossfade to bright: the sun appears in the window
   and warm light falls on the floor.
3. **3.7 s.** Her face crossfades (0.3 s) into a subtle smile. She blinks again, smiling, at 4.9 s. The push-in is
   still going.
4. **5.4–5.8 s.** The caption, then the art, fade out.
5. **6.1 s.** "O que a escola pode fazer" comes in word by word; "fazer" gets its mustard swipe.
6. **6.8 s.** Three numbered cards stack in, 0.45 s apart (vermilion, green, mustard badges).
7. **8.4 s.** The source line. Hold to the end.

## References

Vox and Kurzgesagt are references for principles only:
- one idea per screen;
- the claim on screen with its source;
- a recurring character who carries the viewer through the data;
- colour that tells the story (here, low → bright).

We do not copy their frames, typography, characters or textures.
