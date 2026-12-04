# Stage 6 · round 1 · FAIL (standards, fidelity, visual) → round 2

Check: PASS (12 screens, audit 0 issues at 30%, 65% and the end, every number in facts.md).

## Standards (standards-reviewer): FAIL
1. s05a title "166 problemas → 0" size 104: MOTION §3 scene title is 96 (84 when long); 104–112 is for the opening title only. → 96.
2. s06a title "A IA" size 104 → 96.
3. s06a chips pinta/monta/confere size 56: §3 body and chips 46–48 → 48.
4. s06b card "5 paradas para o autor decidir" titleSize 72: §3 card title 48–60 (72 is for a help-line card) → 60.
5. s07b CTA card titleSize 72 → 60; re-wrap if needed.
6. s07a handwritten "quem decide?" size 76: §3 handwritten 44–60 → 60.
7. s05b not centred: content spans y 480–965 (centre about 722); §1 centres in y 320–1260 (about 790). Shift it down about 65 px, or let the kit centre it.
- Notes: the s01 stamp at 64 exceeds the handwritten maximum if it is Caveat; s04 and s02 are close to off-centre.

## Fidelity (fidelity-reviewer): FAIL
1. s05b: the still `v01_cover_box_before.jpg` shows clearly legible "Estudo brasileiro" in an opaque-looking box. Q6 says the see-through box was hard to read over the chalkboard texture. The image contradicts its card. It is also upscaled about 2.3x (soft), and "brasileiro" touches the crop edge. Use a native-resolution crop where the text visibly sits on the chalk streaks with low contrast.
- Everything else matches facts.md and the brief (numbers, credit, "o autor", the 428 card cropped out).
- Notes: a black fragment (the clock's bottom) at the top edge of `v01_cover_title.jpg`; state which renders the v1–v6 grid uses, in order.

## Visual (visual-reviewer): FAIL
1. s03b: the still reads as a UI text card ("sintomas / ansioso / ..."), not a painted screen. Its red and purple chips pull the eye off the claim "as telas são pintadas com o mesmo pincel da Bia". Use a frame that shows the brush texture (the chalkboard, painted cards), with space between it and the text.
2. s04: before and after differ only subtly at phone size, and no elbow reads as a joint. Crop tighter on the elbows and mark them (circle or arrow); the "antes"/"depois" labels are too small → enlarge them.
3. s05b: same as fidelity: the still shows legible text, so the difficulty is invisible. Show the hard-to-read frame, or a before/after pair.
- Passes: s01, s02, s03a (the tiles look alike; the "6 rodadas" card carries it), s05a, s06a, s06b, s06c, s07a, s07b.
- Note: the s07b credits footer is small → enlarge it. The reviewer's "20 px at phone scale" is a phone-scale reading: the audit's 30 px minimum is in the 1080 frame and passed.
