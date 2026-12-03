# Script and shot list: video 01 "É só uma fase?"

9:16, 1080 × 1920, 30 fps animated on twos. Voice: Azure Speech `pt-BR-ThalitaMultilingualNeural` at +8% (SSML pauses), with a soft bed and discreet
effects (MOTION.md §3). Narration and on-screen text are in pt-BR. Every on-screen number has a fact ID from
`facts.md`. Times are estimates from word counts (about 2.7 words/s); the real times come from the voice's word
timings in stage 5.

Base: Mikael's original 10-section script. Every change from it is listed under "Changes" with the reason, and the
ones that need his call are collected in **Decisions for Mikael** at the end.

Mood: **low** from scene 1 to the end of scene 8; it turns **bright** on "De volta pra Bia" and stays bright to the
end (scene 9 is "what helps").

---

## 1. Hook + title (0:00–0:10)
**Narration:** "Ela tira boas notas. Nunca falta. E mesmo assim, toda manhã, pensa: 'eu não aguento mais'."

| shot | on screen | component | facts |
|---|---|---|---|
| 1a | Low page. "Boas notas." · "Zero faltas." · "E mesmo assim…" come in word by word, on the voice | `title` (word by word, on twos) | — |
| 1b | Hard cut: "não aguento mais" in Caveat, vermilion, held | `text` hand, cut in | — |
| 1c | **Title card**: "É só uma fase?" + theme line "Como o aluno se sente na escola e os sintomas de depressão na adolescência" ("depressão na adolescência" kept on one line), then a lighter box "Estudo brasileiro com 428 adolescentes / Paidéia (2022)", as on the cover | `card` + see-through `card` (`alpha`) | A1 |

Changes:
- Mikael's original asked for a dark background. The page uses the low mood instead, because MOTION.md has no dark
  look; the contrast comes from the type.
- Word by word, never letter by letter (MOTION.md Never #3).
- The title card is new: Mikael asked for the call in the opening screens, matching the cover.

## 2. The case (0:10–0:27)
**Narration:** "Essa é a Bia, 15 anos, estudante de escola pública e boa aluna. Mas ela chega na escola cansada,
irritada e ansiosa. Os pais acham que é só uma fase, e a coordenação acha que é coisa de casa. E se o problema, ou
pelo menos uma parte dele, estiver justamente na escola?"

| shot | on screen | component | facts |
|---|---|---|---|
| 2a | Bia at her desk (rig, low): blinks, taps the pen. Stamp "caso ilustrativo" on her first appearance | `rig`, `stamp` | — |
| 2b | Three painted icons pop in one by one, each with a word: cansada · irritada · ansiosa | `icon` (new) + `chips` | — |
| 2c | Bubble "é só uma fase" (parents, echoing the title), then "é coisa de casa" (school staff) | `bubble` ×2 | — |
| 2d | The bubbles fade; the question stays as a caption | `caption` | — |

Changes:
- The emojis become painted icons. Emoji fonts differ by system and break determinism, and painted icons match the art.
- "15 anos" stays in the narration only. It is a trait of the fictional character, not a fact of the study, so it is
  not on screen.

## 3. The turn to the study (0:27–0:47)
**Narration:** "Um estudo brasileiro com 428 adolescentes mediu exatamente isso. E descobriu que cerca de um quarto da
ligação entre como o jovem avalia a própria vida e os sintomas de depressão passa pelo que ele sente na escola.
Fica até o final, que eu te mostro o que dá pra fazer com isso."

| shot | on screen | component | facts |
|---|---|---|---|
| 3a | Citation card: "Dias-Viana & Noronha (2022) · Paidéia" + counter 428 adolescentes | `card` + `counter` | A1 |
| 3b | "cerca de ¼" lands big, mustard swipe | `title` + mark | R14 |
| 3c | Open loop chip: "no final: o que fazer" | `chip` | — |

Changes:
- "quase um quarto" becomes "cerca de um quarto": the paper says "around ¼" (R14, decision 5).
- The paper's cover image becomes a citation card made in code. The PDF has no licence text for its cover, so we do
  not reproduce it.
- A counter climbing to "¼" would pass through invented fractions, so "cerca de ¼" lands whole.

## 4. Two rulers (0:47–1:11)
**Narration:** "Primeiro conceito, e ele muda tudo: pros modelos que esse estudo usa, saúde mental não é só ausência de
sintomas. São duas réguas diferentes. Na teoria, dá pra ter poucos sintomas e, mesmo assim, pouca saúde mental. E o
bem-estar tem três peças: o quanto a Bia está satisfeita com a vida, e o quanto ela sente emoções positivas e
negativas."

| shot | on screen | component | facts |
|---|---|---|---|
| 4a | Two vertical rulers side by side: "sintomas" and "saúde mental". Bia's marker sits low on both (illustrative, no numbers) | `rulers` (new) | D1 |
| 4b | "bem-estar" splits into three cards: satisfação com a vida · afetos + · afetos − | `stack` or a 3-column grid | S1 |

Changes:
- The two-rulers claim is the theory the paper uses (p. 2, 8). In this sample the two do correlate (r = −0,63,
  decision 6), so the narration says "pros modelos que esse estudo usa" and "na teoria". The −0,63 is not shown.
- The three parts of well-being now have a fact (S1, p. 2–3).
- Bia's marks on the rulers have no scale numbers; she is a fictional case.

## 5. How they measured (1:11–1:28)
**Narration:** "Os pesquisadores aplicaram três escalas. Uma de satisfação com a vida. Uma de depressão, que separa
sintomas de sinais de saúde mental. E uma de bem-estar na escola, onde o aluno marca o quanto se sente capaz,
motivado, compreendido… ou tenso, ansioso, cansado."

| shot | on screen | component | facts |
|---|---|---|---|
| 5a | Sample card: 428 adolescentes · 12 a 19 anos · idade média 14,88 · escola pública estadual · Fortaleza (CE) · coleta: out/2018 · aplicação coletiva por um psicólogo | `counter` + `card` | A1, A2, A3, A5, A6, A7 |
| 5b | Three scale cards: Escala Global de Satisfação com a Vida (EGSV-A) · 10 itens; Escala Baptista de Depressão (EBADEP-IJ) · 27 itens; Escala de Bem-Estar Subjetivo Escolar (EBESE) · 10 + 10 itens | `stack` | I1, I3, I6, I11–I13 |
| 5c | Item chips: capaz · motivado · compreendido (blue) / tenso · ansioso · cansado (vermilion) | `chips` ×2 | I9, I10 |

Changes:
- "média 14,9" becomes "idade média 14,88" (A3): never round.
- "20 itens de afetos" becomes "10 + 10 itens" (I6), which says the same thing and shows the two halves.
- The full scale names now have facts (I11–I13).
- The sample card is long, so it may split over two shots in stage 7.

## 6. Can we trust the ruler? (1:28–1:45)
**Narration:** "E aqui vem a pergunta que todo mundo esquece: dá pra confiar na régua? Sem medida confiável, qualquer
conclusão é chute. Nesse estudo, a precisão das escalas ficou entre 0,87 e 0,96, e as escalas tiveram ajuste
adequado. A régua é boa."

| shot | on screen | component | facts |
|---|---|---|---|
| 6a | Four gauges fill to α = 0,96 · 0,92 · 0,87 · 0,88, with a line "referência usual: 0,70" | `bars` with `ref` (as in mock s06) | I2, I5, I8, Q5 |
| 6b | Two seals: "RMSEA 0,05–0,06" ✓ · "CFI 0,92–0,99" ✓ | `stamp` ×2 | Q1, Q2 |

Changes:
- "> 0,80 = excelente" is not in the paper. It becomes "referência usual: 0,70", labelled as a convention (Q5).
- "RMSEA ≤ 0,06 · CFI ≥ 0,92" becomes the exact ranges from facts.md (Q1, Q2).
- "os modelos tiveram bom ajuste" becomes "as escalas tiveram ajuste adequado", pending the author: the fit indices
  belong to the scales, and the paper reports them without qualifying them ("adequate" on p. 4 is about internal
  consistency).

## 7. What the numbers showed (1:45–1:59)
**Narration:** "Os números são fortes. Quanto mais satisfeito com a vida, menos sintomas: uma correlação de menos 0,72.
Quanto mais emoções negativas na escola, mais sintomas. E juntas, essas variáveis explicam 65% da variação dos
sintomas depressivos."

| shot | on screen | component | facts |
|---|---|---|---|
| 7a | Diverging bars: satisfação com a vida × sintomas −0,72 · afetos negativos × sintomas +0,54 · afetos positivos × saúde mental +0,68 | `diverging` | R1, R4, R3 |
| 7b | Two donuts: 65% da variação dos sintomas · 55% da saúde mental | `donut` ×2 | R5, R6 |

Changes: none to the narration.

## 8. The quarter that goes through school (1:59–2:26)
**Narration:** "Agora a parte central. Sozinho, o efeito da satisfação com a vida sobre os sintomas era de menos 0,80.
Quando entram os afetos na escola, ele cai pra menos 0,59. Esse pedaço passa pelo que o aluno sente na escola. Pros
sintomas, o caminho são as emoções negativas. Pra saúde mental, são as positivas. De volta pra Bia: o cansaço e a
irritação dela não são detalhe. São parte do caminho."

| shot | on screen | component | facts |
|---|---|---|---|
| 8a | Mediation diagram builds: satisfação → sintomas, the arrow thick at −0,80 and thinning to −0,59 when "afetos negativos" comes in, indirect −0,17 | `diagram` (label morph, as mock s09) | R7, R8, R9 |
| 8b | Pie with ¼ highlighted, labelled "cerca de ¼ do efeito" | `donut` fraction 0.25 | R14 |
| 8c | Mini diagram: afetos positivos → saúde mental, indirect 0,20 | `diagram` small | R12 |
| 8d | "De volta pra Bia": Bia (rig). The mood turns bright here | `rig` | — |

Changes:
- "Esse pedaço que sumiu passa pela escola" becomes "passa pelo que o aluno sente na escola": what was measured is
  the affects, not the school as a whole.
- The arrow's thickness changes only between the two exact values (−0,80 → −0,59) and stays fixed otherwise.
- The ¼ pie is labelled "cerca de". The slice is the paper's "around ¼", not a measured 25%.

## 9. What to do (2:26–2:54), closing the loop
**Narration:** "Então, o que dá pra fazer? Um: meça os dois lados. Emoções positivas e negativas não são opostas, são
independentes. Dois: pra prevenir sintomas, reduza o que gera tensão, ansiedade e cansaço na rotina escolar. Três:
pra promover saúde mental, faça o aluno se sentir capaz, motivado e compreendido, e cuide dos vínculos com colegas e
professores. Quatro, uma sugestão nossa: use essas escalas antes e depois da intervenção, pra saber se ela
funcionou."

| shot | on screen | component | facts |
|---|---|---|---|
| 9a | Bright. Four numbered cards come in one by one, each with a painted icon | `stack` + `icon` | X1, X2, X3, X4, X6 |
| 9b | Card 4 carries a "sugestão nossa" tag | `chip` | X6 |
| 9c | Bia in the corner, smiling, pen still (rig bright, crop) | `rig` | — |

Changes:
- Point 4 is our inference (X6), so the narration and the card say "sugestão nossa".
- Bia reacting in the corner needs a crop of the rig: a new `rig` prop for a framed inset.

## 10. Cautions and close (2:54–3:22)
**Narration:** "Um cuidado de cientista: o estudo é um retrato de um momento, numa cidade, com autorrelato. Mostra
caminhos, não prova causa. Mas o recado é claro: medir bem é o primeiro passo pra intervir bem. Salva esse vídeo e
manda pra alguém que trabalha com adolescentes. E se você estiver passando por algo parecido, o CVV atende de graça,
pelo 188."

| shot | on screen | component | facts |
|---|---|---|---|
| 10a | Three alerts: estudo transversal · uma cidade · autorrelato | `stack` of small cards | L1, L2, L3 |
| 10b | Seal "correlação ≠ causa" | `stamp` | — |
| 10c | Reference + credit: "Dias-Viana, J. L., & Noronha, A. P. P. (2022). Paidéia, 32, e3203." · "Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi" | `card` | — |
| 10d | CTA "salva e manda pra alguém da escola" | `chip` | — |
| 10e | Final card: "Precisa conversar? CVV · ligue 188 · gratuito, 24 h" | `card` (as mock s11) | H1 |

Changes:
- "logo do lab" becomes a credit in text (brand.md). The lab's visual identity is not used.
- The spoken CVV line is new, a suggestion for the sensitive theme. "188" needs a fact, so H1 is added to facts.md;
  its source is the CVV itself, to verify before release.

---

## Duration

About 3:22: 499 words of narration (~3:05 at 2.7 words/s), plus 3 s for the title card, about 1 s between scenes
and 4 s held on the CVV card. The original asked for ~3:05, and Mikael approved a longer video to follow the script.
Stage 5 replaces these estimates with the voice's real timings.

## New components (stage 6–7)

| component | for | notes |
|---|---|---|
| `icon` | painted icons (cansada, irritada, ansiosa; the four "what to do" cards) | GrainBook paint, alpha masks, like the UI masks |
| `rulers` | scene 4 | two vertical rulers, a marker sliding, no scale numbers |
| `rig` inset | scene 9 | the rig cropped into a framed corner |
| sound | all | bed + effects generated in code, mixed under the voice |

The rest reuses the kit: title, card, stack, counter, chips, bars with a reference line, diverging bars, donut,
diagram, stamp, bubble, caption.

## Check frames (vox-explainer rule)

For every shot, capture a mid-shot frame and the held frame, run the audit (0 issues), and compare every number on
screen with facts.md.

## Decisions

1. Scene 1: the low page instead of a "dark background". **Decided (Mikael):** keep MOTION.md's single look.

Sent to the author, Prof. Lucas, for validation (a review doc with the script lines, the paper's quotes with pages,
and our suggestions):

2. Scene 4: the "na teoria" / "pros modelos que esse estudo usa" wording for the two rulers.
3. Scene 6: "referência usual: 0,70" (a convention) instead of "> 0,80 = excelente", or no reference line.
4. Scene 6: "ajuste adequado" and the ✓ seals. The paper reports the fit indices without qualifying them; its
   "adequate" (p. 4) refers to the EBESE's internal consistency.
5. Scene 10: the spoken CVV line.
6. Scene 3: a citation card made in code instead of the paper's cover. The PDF has no licence text.
