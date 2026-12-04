# Build brief: video 01 "Como você se sente na escola?"

Written with the motion-brief-writer skill, adapted to a long video (ADR 0005). It covers stage 7 (animation per
scene) and stage 8 (render), and it is used after the voice (stage 5) and the production art (stage 6) exist.

## Video choices (as rendered in the final cut)

The final cut is `out/lucas12_quadro/video01_lucas12_preview.mp4` (157.6 s), rendered by
`projects/01-metapsi-bia/motion/render_cut.sh` with its defaults. These choices are this video's own; the lab-wide rules
are in MOTION.md.

| Choice | Value |
|---|---|
| Theme | `grainbook-quadro` ("Quadro e giz", Mikael's pick in the live picker) |
| Palette | page bands #d3e8dd / #aad5be / #7cc19d (y 480, 1300) · card #f5faf7 · statement card #b69acd · badges #49365e · positive #76558f · accent/negative #b64c48 · highlight/swipe #e9bd54 · muted #59465f · text #241812 |
| Moods | Same palette in both. The turn on Bia's smile (s08) only lights the classroom art; s09–s10 stay bright. |
| Voice | Prof. Lucas's cloned voice (ElevenLabs), parts 01F–10F made by Mikael, joined 0.6 s apart and sped to 1.2x (`tools/join_parts.py --speed 1.2 --tag 12`). Spoken text: `script_lucas.md`. |
| Captions | On, still captions (`style: 'subtle'`, `still: true`). |
| Sound | Bed and effects from `tools/sound.py` (`audio/mix_lucas12.wav`, `audio/sfx_lucas12.json`), -14 LUFS. |
| Title / theme line | "Como você se sente na escola?" / "Sentimentos na escola e sintomas de depressão na adolescência" (Prof. Lucas) |
| Cover | `art/cover/cover.jpg`: title card in `highlight`, 88 px on two lines; source box "Estudo brasileiro com 428 adolescentes / Paidéia (2022)" at 94% |
| Character | Bia, 15, fictional, with the "caso ilustrativo" stamp on her first appearance |
| Topic rules | Sensitive theme: the CVV card closes the video ("Precisa conversar?", "CVV · ligue 188", "gratuito, 24 h", fact H1, to verify on cvv.org.br before release) |
| Audience | Professionals, psychology students, school staff and the general public who care about teenagers; no statistics background assumed |
| Credit | "Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi" (the author posts the video). The lab's visual identity is not used. |
| Link and CTA | The article, https://www.scielo.br/j/paideia/a/MDGQybXck9Pf6rmq7KZCqcg/?lang=en. CTA: save the video and send it to someone who works with teenagers. |

The build prompt below is the original one, from before the voice, the palette and the length changed. Where it
disagrees with this table, the table wins.

## Part 1: summary

A 9:16 science explainer of about 3:20, in pt-BR. It follows Bia, a fictional 15-year-old ("caso ilustrativo"),
through ten scenes that explain Dias-Viana & Noronha (2022): two rulers for mental health, how the study measured,
whether the scales are trustworthy, what the numbers showed and the "about ¼" that goes through how students feel at
school. It ends bright, with four things a school can do, the study's cautions, the credit to the author and the
CVV 188 card. Every number comes from facts.md with its page, and the look, timing and sound come from MOTION.md.

## Part 2: build prompt

```
Read CLAUDE.md, MOTION.md, brand.md, projects/01-metapsi-bia/script.md and projects/01-metapsi-bia/facts.md in full
before you start.

FORMAT
- 1080 x 1920, 30 fps, animated on twos (theme grainbook-warm, motion.steps 2). Total about 3:20; the real length
  comes from the narration's word timings (projects/01-metapsi-bia/audio/, stage 5).
- One kit screen per shot in script.md, in projects/01-metapsi-bia/motion/scenes.js. Each screen is data for
  kit/components (window.seek(t), no clock, no randomness).
- Four states per screen: start (empty page or the previous shot's held frame), change (elements come in on the
  voice's words), hold (until the next shot's first word), return (a 0.35 s fade or a cut). Scene 1 starts and scene 10
  ends on a held frame.

FIXED TEXT AND NUMBERS (do not change, round or re-word)
- Narration and on-screen text: exactly as in script.md.
- Numbers: only those with a fact ID in script.md, written as in facts.md's "On screen (pt-BR)" column:
  428 · 12 a 19 anos · idade média 14,88 · out/2018 · 10 itens · 27 itens · 10 + 10 itens · α 0,96 · 0,92 · 0,87 ·
  0,88 · referência usual: 0,70 · RMSEA 0,05–0,06 · CFI 0,92–0,99 · −0,72 · +0,54 · +0,68 · 65% · 55% · −0,80 ·
  −0,59 · −0,17 · 0,20 · cerca de ¼ · 188.
- "caso ilustrativo" on Bia's first appearance (scene 2). "sugestão nossa" on point 4 of scene 9.
- Credit: "Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi". Reference: "Dias-Viana, J. L., & Noronha, A. P. P.
  (2022). Paidéia, 32, e3203."
- Cover and title card: "Como você se sente na escola?" / "Sentimentos na escola e sintomas de depressão na adolescência". (Before the author's review: "É só uma fase?".)

COLOURS, TYPE, ASSETS
- Everything from MOTION.md: grainbook-warm hex codes, low mood for scenes 1–8, bright from "De volta pra Bia".
- Fraunces 900, Nunito 800/900, Caveat 700 (kit/fonts).
- Assets: Bia rig (art/rig/rig.json and its layers), painted icons and masks (stage 6), the voice and its word
  timings (stage 5). No logo files.

SOUND
- Voice on top. A soft pad bed and discreet effects, all generated in code, very low, never more than one effect at a
  time.

AFTER THE BUILD
- For every shot, capture the mid-shot frame and the held frame. Run tools/audit_screens.py: 0 issues for contrast,
  collisions, size and safe zone.
- Compare every number on screen with facts.md. Check the reel safe zone and that no text is cut off.
- Fix what is real and keep the earlier version of a fixed frame in the journal (before/after).

LIMITS
- No installs, spending, sending or publishing without asking Mikael.
- Before any render longer than a minute, say how long it will take.

EXPORT
- tools/render.mjs per scene -> ffmpeg concat + audio mix -> reel-export rules (H.264 High, yuv420p, tv range, bt709,
  AAC, faststart). Check with ffprobe. The MP4 goes to a GitHub Release, never to git.
```
