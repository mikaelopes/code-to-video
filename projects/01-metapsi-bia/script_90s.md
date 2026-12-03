# Video 01, 90-second cut of script v4

Mikael asked for a cut of about 1:30 from v4 (3:45), checked against the short-form script skills.

**Skills applied:**
- **pm-claude-skills `short-form-script`:**
  - hook, retention, payoff;
  - one takeaway;
  - each beat earns the next;
  - one CTA.
- **WATCH (`short-form-video-script`):**
  - the first 3 s;
  - an open loop;
  - sound-off and sound-on tracks;
  - cash the promise;
  - one CTA;
  - AI disclosure.
- **vyralcontent `viral-instagram-reels`:**
  - the hook gate;
  - a shareable payoff;
  - keyword on screen;
  - a send-prompt CTA.

The tone rules from v3 and v4 hold: informative, no culprit, counterpoints included, every number from facts.md.

**The one takeaway:** how a student feels at school accounts for about a quarter of the link between life
satisfaction and depressive symptoms, so "como você se sente na escola?" is a question worth asking.

## What was cut from v4, and why

| v4 beat | 90 s cut | Reason (skill rule) |
|---|---|---|
| Hook (15 s) | 6 s: the two lists, then "isso tem a ver com sintomas de depressão" | Hook in about 3 s; the lists carry it on mute |
| The study (25 s) | 10 s, one sentence: sample, ages, school, the three measures | Every beat earns the next; journal, year and "five best in Ceará" go to the citation card |
| Bia (32 s) | 12 s, short phrases | Keeps the human example and "não é só nota". The four origins become chips |
| Two rulers (20 s) | **cut** | It sets up nothing the payoff needs. It also drops the theory caveat (D1, caution 6) |
| The finding (31 s) | 18 s: −0,80 → −0,59, ¼ and "o resto, pela vida como um todo" | This is the payoff; ¼ and ¾ both stay, so there is no culprit |
| The words again (21 s) | 9 s | Closes the hook's loop |
| Cautions (28 s) | 6 s: one school, one moment, self-report; association, not cause | Honest framing (WATCH) in the fewest words |
| Back to Bia + suggestions (27 s) | Folded into the close: the question beyond grades | One takeaway; the three suggestions go to the caption |
| Close (21 s) | 14 s: the question, one CTA, CVV | One CTA; CVV is a safety line, not a CTA |

**On screen only** (sound-off track):
- r = −0,72 (R1);
- 65% (R5);
- precision 0,87–0,96 (Q4);
- "entre as 5 melhores do Ceará" (A10);
- Paidéia (2022);
- the three suggestions (X3, X4, X1) as a closing card.

## 1. Hook
**Narration:** "Capaz, motivado, compreendido? Ou tenso, ansioso, cansado? Isso tem a ver com sintomas de depressão."

On screen: the two lists, word by word (I9, I10); the title card "Como você se sente na escola?" with the theme line.

## 2. The study
**Narration:** "Um estudo com 428 estudantes de 12 a 19 anos, de uma escola pública de Fortaleza, mediu como eles se
sentem na escola, a satisfação com a vida e os sintomas de depressão."

On screen: the citation card (Paidéia, 2022); chips A1, A2, A5, A10; three scale icons.

## 3. Bia
**Narration:** "Pensa na Bia, 15 anos. Boas notas, nunca falta. Mas, na escala, marcaria 'sempre' em cansada, tensa
e irritada. Coisa da idade? Algo de casa? Pode ser um pouco de cada."

On screen: Bia (rig), the stamp "caso ilustrativo"; the scale card with "sempre" marked; chips corpo · jeito de ser ·
família · escola (E1).

## 4. The finding
**Narration:** "O resultado: a satisfação com a vida tinha um efeito de menos 0,80 sobre os sintomas. Quando entra na
conta o que o aluno sente na escola, ele cai pra menos 0,59. Cerca de um quarto dessa ligação passa pela escola. O
resto, pela vida como um todo."

On screen: chips r = −0,72 (R1) and 65% (R5); the bar −0,80 → −0,59 (R7, R8); a ring with ¼ for the school and ¾ for
the rest of life (R14, E2).

## 5. The words again
**Narration:** "Pros sintomas, pesaram as negativas: tenso, ansioso, cansado. Pra saúde mental, as positivas: capaz,
motivado, compreendido."

On screen: the hook's lists return, linked to "sintomas" (R9) and "saúde mental" (R12).

## 6. Cautions
**Narration:** "Um cuidado: foi uma escola, num momento, com autorrelato. O estudo mostra associação, não causa."

On screen: chips uma escola · um momento · autorrelato · associação ≠ causa (A10, A8, L3).

## 7. Close
**Narration:** "Então, além de perguntar como estão as notas, pergunte: como você se sente na escola? Compartilhe com
quem convive com adolescentes. E se você precisar, o CVV atende de graça, pelo 188."

On screen: a card with the three suggestions (X4, X3, X1); the title echo; the CVV 188 card (H1); the credit.

## Caption (WATCH: AI disclosure; reels skill: keyword first, 3–5 hashtags)
```
Sentimentos na escola e sintomas de depressão: o que um estudo com 428 adolescentes mostrou.
Cerca de um quarto da ligação entre satisfação com a vida e sintomas passa pelo que o aluno sente na escola. O estudo sugere fortalecer vínculos e ajudar o aluno a se sentir capaz e motivado.
Compartilhe com quem convive com adolescentes.
Narração gerada por IA a partir da voz do autor, com autorização. Fonte: Dias-Viana & Noronha, Paidéia (2022).
#saudementalnaescola #depressaonaadolescencia #psicologiaescolar #educacao
```

## Measured
Voiced with ElevenLabs, voice "Lucas" (the author's cloned voice), model `eleven_v3`, `language_code pt`, the
whole text in one call. Numbers are spelled out from `voice/pronunciation.json`.

- **Length:** 190 words, 1,090 characters. **1:30.4** of voice (`audio/v90/lucas_v3.mp3`, not in git).
- **Whisper:** every content word matches. The diffs are numbers written as digits and "pra" heard as "para".
  Two to check by ear: "em cansada" (heard as one word) and "adolescentes" (heard as "o adolescente").
- **Word timings:** `audio/v90/lucas_v3_words.json`, for the per-scene animation.
