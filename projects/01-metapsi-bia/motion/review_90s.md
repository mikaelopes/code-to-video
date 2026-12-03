# Video 01, 90-second cut: animation review

This is the stage 7 pass for `script_90s.md`, voiced by ElevenLabs "Lucas" (`audio/v90/lucas_v3.mp3`, 1:30.4). The
animation skills were run against the new script:
- `vox-explainer`: shot list, review rules and the editor's check;
- `animated-chart`: exact values and four states per chart;
- `reel-export`: safe zone and the encode check;
- `motion-brief-writer`: the brief, as in `brief.md`.

**Files:**
- `motion/scenes_90s.js` holds the screens.
- `motion/timing_90s.json` holds the word timings per shot, made by `tools/timing.py`.
- `motion/render_90s.sh` renders the preview.

## Shot list (times from the voice)

| # | Shot | Time | What it proves | Shot type (vox) | Kit |
|---|---|---|---|---|---|
| 1 | Hook + title | 0.0–8.6 | The question, in the scale's own words | Kinetic statement, then the cover | `title` ×2 (new layout), cover stack + rig |
| 2 | Who took part | 8.6–15.9 | The sample is real and specific | Counter | `counter`, `card` |
| 3 | What they answered | 15.9–21.4 | The three measures | Paper cards | `stack` |
| 4 | Bia | 21.4–36.1 | Grades fine, the scale says otherwise; many origins | Label call-out on the character | rig, **`scale` (new)**, `bubble`, `chips` |
| 5 | The result | 36.1–49.0 | The effect falls from −0,80 to −0,59 | Before / after | `bars` (now signed) |
| 6 | About a quarter | 49.0–56.6 | ¼ through school, the rest through life as a whole | Counter (ring) | `donut` |
| 7 | The words again | 56.6–68.0 | Which feelings weighed on each side; closes the hook | Kinetic statement | `title`, `chips` |
| 8 | A caution | 68.0–75.9 | One school, one moment, self-report; association, not cause | Paper cards | `chips`, `card` |
| 9 | Close | 75.9–93.1 | The question beyond grades; CVV; credit | Character + cards | rig (bright, smile), `card` ×3 |

The total is 93.1 s: 90.4 s of voice, plus 2.7 s holding on the CVV card and the credit.

## Checks from the skills

| Rule (skill) | Result |
|---|---|
| The first 3 s show the question (vox, WATCH) | ✓ "Capaz? Motivado? Compreendido?" in big type, one word on each spoken word |
| Title and theme line within 8 s, matching the cover (MOTION) | ✓ At 5.6 s the cover's own composition comes in: title card, theme line, source box, Bia, stamp |
| Every shot answers the line before it (vox) | ✓ 9 shots, inside the skill's 8–14 |
| Cards and objects, not single lines (vox) | ✓ The only bars are the before/after pair, with exact labels |
| Symmetric grids (vox) | ✓ Equal cards in shot 3; chip rows in 4 and 8 |
| Every number from facts.md, never rounded (animated-chart, MOTION) | ✓ See the table below |
| Each chart lands on the exact value (animated-chart) | ✓ The counter lands on 428, the bars on −0,80 and −0,59, the ring on ¼ |
| Motion on twos, no clock, no typewriter (MOTION, vox) | ✓ Kit `seek(t)`, `steps: 2` |
| Safe zone y 360–1420, x < 960 (reel-export) | ✓ Content in y 390–1150; captions from y 1190 (y 1250 over Bia) |
| Accessibility audit: contrast, collisions, face guard | ✓ **0 issues** on all 9 held frames and on the key frames in between (`tools/audit_screens.py`) |
| Sound: voice on top, bed and effects (vox: "sound is not optional") | ⚠ The preview has the voice only. The bed and effects are still to do (stage 6) |
| Export: H.264 High, yuv420p, tv range, bt709, AAC, faststart (reel-export) | ✓ `render_90s.sh` (ffprobe at the end) |

**Numbers on screen:**
- 428 (A1);
- 12 a 19 anos (A2);
- "escola pública estadual · Fortaleza (CE)" (A5);
- "uma escola, entre as 5 melhores do Ceará" (A10);
- −0,80 (R7) and −0,59 (R8);
- ¼ (R14);
- 188 (H1).

## Changes made in this pass
- **Hook:** the two lists became two blocks of big type, in blue and in vermilion, one word per spoken word. As
  chips they wrapped and collided.
- **Shot 2:** the three chips became one card. They wrapped into the caption. The detail "uma das 5 melhores do
  Ceará" (A10) moved into the card.
- **Shot 4:** "várias origens" became a chip. As handwriting over the chalkboard its contrast was 1.79:1.
- **Captions:** a little more space between words. The active word's lift glued "de depressão" together.

**Kit changes, reusable in later videos:**
- **`scale`:** an answer card, 1 (nunca) to 5 (sempre), that marks each answer when the voice reaches it.
- **`card`:**
  - `per` makes the title come in word by word, for title cards;
  - `bodyAt` sets when the body comes in.
- **`bars`:**
  - negative values: the length shows the size and the label keeps the sign;
  - each row can take its own time.
- **`chips`:** each chip can take its own time, to land on its word.
- **Any layer** can take `in`, a fade-in, as well as `out`. Fix: a layer that never sets its own opacity, like the
  rig, stayed hidden after an `in` or `out`.

**New tools:**
- **`tools/timing.py`:**
  - matches the script's words to the Whisper words;
  - cuts the shots on the drawing grid;
  - splits the captions. A line never ends on "de", "com" or a number.
- **`motion/render_90s.sh`:**
  - renders each shot at 15 fps (on twos, so nothing is lost);
  - joins them and doubles to 30 fps;
  - lays the narration under the picture and exports.

## Decisions for Mikael (⏸)
1. **The opening title size.** MOTION.md asks for 112 px or more. The opening reuses the cover (88 px) so the
   thumbnail and the first seconds match. At 112 px the card would cover Bia's face. Suggestion: write the
   exception into MOTION.md (88 px when the title sits over Bia).
2. **Captions.** Captions run on every shot except 1 and 7, where the screen already shows the spoken words. Keep
   them throughout, or only on key lines?
3. **What was dropped from the screen to keep one idea per shot.** Each of these is a short extra shot or a caption
   line if you want it back:
   - r = −0,72 (R1);
   - 65% (R5);
   - precision 0,87–0,96 (Q4);
   - the three suggestions (X3, X4, X1), which are in the caption text.
4. **The voice in MOTION.md.** It still names Azure Thalita. For the 90 s cut it is the author's cloned voice
   (ElevenLabs `eleven_v3`). Update it once you approve the voice.
5. **On-screen disclosure.** The credit card says "narração: voz do autor gerada por IA". Prof. Lucas should
   approve this wording.

## Still to do (after approval)
- Stage 6 sound: a pad bed and soft effects (card landing, pen), generated in code and mixed under the voice.
- An ear check of "em cansada" and "adolescentes".
- Verify CVV 188 on cvv.org.br.
- The final render, then a GitHub Release.
