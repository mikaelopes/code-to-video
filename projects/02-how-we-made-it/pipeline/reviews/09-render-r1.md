# Stage 9 · round 1 · FAIL (standards) → round 2

Check: PASS (reel spec, faststart, 56.97 s against a 56.93 s timing, frame strip). Render: 3 min 17 s for 855 frames (0.23 s a frame).

## Standards (standards-reviewer): FAIL
1. 24.0–26.0 s, s04 ("o olho humano vê:"): a bare page with only the caption for 2 s; the first image comes on "a Bia não tinha cotovelos". MOTION §4: anchor the "antes" crop (or a label for "o olho humano vê") to the beat's first word, so nothing is empty for longer than an entrance (0.35–0.5 s).
2. 14.0–15.0 s, end of s02 / start of s03a ("A Bia, nossa personagem,"): an empty page with the caption; at 15.2 s the grid is still fading in. Start the grid on "Bia", or let the previous card stay until the cut.
3. 40.0–42.0 s, s06a → s06b: the classroom with only the caption "Mas há 5 paradas..." and an empty board; the card comes at about 42 s. Anchor it to "5" / "paradas", first word on the beat.
4. 36.0–38.0 s, s06a: only a faint "A" for about 2 s while the voice says "A IA pinta". Start the title so its words land with the narration.
- Passes: the mood turn at "paradas" (bright over 1.6 s, with the smile), the opening inside 8 s, still captions, the closing hold, the Never list.
- Notes: sparse green pages at 10–14 s and 30–34 s; three changes of setting (classroom, green pages, classroom).

Fix in motion/scenes_main.js (entrance anchors), then rebuild the effects and the mix (they are read from the screens), re-render and re-strip.
