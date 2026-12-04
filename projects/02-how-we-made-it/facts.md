# Video 02 facts

Source: this repository (mikaelopes/code-to-video): docs/journal.md, docs/decisions/, the git log; locations cite a journal section or a commit

**Rule:** no number goes on screen or into the voice unless it is in this file, with its source location and a literal
quote. Values exactly as in the source, never rounded. The "On screen (pt-BR)" column is the wording to use.

Notes on the locations: `journal: <heading>` is the section under that heading (a `##` section includes its `###`
subsections). `commit <sha7>` quotes the commit message. `file <path>` quotes that file as it is now. Video 01 is the
METAPsi video "Como você se sente na escola?" (`projects/01-metapsi-bia`).

## T: timeline and what video 01 is

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| T1 | Work on the lab started on 2026-12-03, in session 1 | começou em 3/12/2026 | "2026-12-03 · Session 1: lab setup, look-dev and the screen kit" | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| T2 | Session 1 ran in a cloud Linux container, in a Claude Code session (the environment line of session 1 only; the work spans many sessions) | a primeira sessão: Claude Code, num computador na nuvem | "cloud Linux container (Claude Code session)" | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| T3 | The first commit set up the repo, the pinned skills and the journal | o primeiro passo: montar o laboratório e um diário | "Setup: estrutura do repo, skills fixadas por commit e diário" | commit a30e2e5 |
| T4 | The journal logs every session: goal, what worked, what broke, the fix and the next step | um diário de cada sessão: o que funcionou, o que quebrou | "One entry per session: date, goal, what worked, what broke (with the error and the fix) and the next step." | file docs/journal.md |
| T5 | Video 01 explains a Brazilian paper on feelings at school and depression symptoms in adolescents | vídeo 01: sentimentos na escola e sintomas de depressão na adolescência | "Sentimentos na escola e sintomas de depressão na adolescência" | file projects/01-metapsi-bia/brief.md |
| T6 | Video 01's title | "Como você se sente na escola?" | "Como você se sente na escola?" | file projects/01-metapsi-bia/brief.md |
| T7 | Video 01 is credited to the paper's author, who posts it | Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi | "Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi" | file projects/01-metapsi-bia/brief.md |
| T8 | The final cut of video 01 lasts 157.6 s | 157,6 segundos | "(157.6 s)" | file projects/01-metapsi-bia/brief.md |
| T9 | Mikael took the 1.2x "Quadro e giz" cut as the final video | O autor escolheu a versão final | "Mikael took out/lucas12_chalk/video01_lucas12_preview.mp4 as the final video" | journal: Clean-up: the 1.2x Quadro cut is final |
| T10 | After the final cut, Mikael approved removing everything it does not use, about 1 GB (old renders, voice tests, intermediate scripts kept in git history, unused skills) | cerca de 1 GB do que não entrou no vídeo final | "approved removing everything it does not use (about 1 GB)" | journal: Clean-up: the 1.2x Quadro cut is final |
| T11 | Commits carry Claude as co-author (this commit is one example; not every commit in the log has the line) | os commits, em coautoria com o Claude | "Co-Authored-By: Claude Opus 5.5" | commit 6903e2d |

## K: tools and skills

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| K1 | The painting library is claude-drawing-skill, MIT-licensed, by cloveric. Credit line only, not narration | créditos: claude-drawing-skill (cloveric) | "claude-drawing-skill … MIT © 2026 cloveric" | file docs/credits.md |
| K2 | motion-graphics-skills installed 15 skills | 15 habilidades de motion graphics | "installed 15 skills into .claude/skills/" | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| K3 | HyperFrames brought 9 skills | 9 habilidades do HyperFrames | "brought 9 skills" | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| K4 | Video is exported by capturing a page frame by frame with a browser and encoding with ffmpeg | cada quadro capturado de uma página e codificado em vídeo | "a page exposing window.seek(t), captured frame by frame with Playwright (30 PNGs) and encoded to H.264 with ffmpeg" | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| K5 | Third-party skills are not copied into the repo; only their pinned commits are | as ferramentas de terceiros ficam de fora, só a "receita" | "Only the "recipe" is versioned" | file docs/decisions/0001-third-party-skills-outside-git.md |
| K6 | In the clean-up, 18 third-party skills that were never used were removed | 18 habilidades nunca usadas | "18 third-party skills that were never used." | journal: Clean-up: the 1.2x Quadro cut is final |

## A: the art (Bia)

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| A1 | Bia is a fictional 15-year-old | Bia, 15 anos, personagem fictícia | "Bia (15, fictional) tired, seated at her desk, classroom, 1080×1920" | journal: GrainBook look-dev (6 rounds) |
| A2 | Bia is painted by a Python script with the library's primitives, not drawn by an image generator | a Bia é pintada por código | "The library's child() draws a small child (big head, A-line coat), so the teenager is built from the library's primitives" | journal: GrainBook look-dev (6 rounds) |
| A3 | The GrainBook look-dev took 6 rounds, v1 to v6 | 6 rodadas, da v1 à v6 | "GrainBook look-dev (6 rounds)" | journal: GrainBook look-dev (6 rounds) |
| A4 | In round v4 → v5, Mikael's review fixed chair, desk frame and jeans that were the same blue | O autor notou que cadeira, mesa e calça, no mesmo azul, se misturavam | "Mikael's review:** chair, desk frame and jeans were the same blue and merged" | journal: GrainBook look-dev (6 rounds) |
| A5 | The checklist caught texture problems, but pose and emotion needed a human eye | o checklist pega textura; pose e emoção, só o olho humano | "the checklist catches texture problems, but reading the pose and the emotion needs a human eye" | journal: GrainBook look-dev (6 rounds) |
| A6 | The two biggest fixes came from asking what the picture reads as (the source's question is in English; the on-screen line is a translation, not a quote) | perguntar: isso parece o quê? | "The two biggest fixes (expression in v2, colour separation in v5) came from asking "what does this read as?", not "does it match the checklist?"" | journal: GrainBook look-dev (6 rounds) |
| A7 | A second style (BlueBook) was tried; Mikael found its blue too depressing and dropped it | O autor: "muito depressivo" | "the snow blue was "muito depressivo"" | journal: BlueBook look-dev (4 rounds + mood) |
| A8 | Mikael decided to drop BlueBook and keep the GrainBook Bia | O autor ficou com a Bia GrainBook | "Then he decided to **drop BlueBook** and keep the GrainBook Bia as the base." | journal: BlueBook look-dev (4 rounds + mood) |
| A9 | Bia is animated from exported layers: base per mood, faces per expression, the pen | a Bia é animada em camadas: rosto, expressões, caneta | "reuses the look-dev scene and exports layers" | journal: Animated Bia (rig) |
| A10 | Mikael asked for a subtle smile when the mood turns bright, and for Bia to tap her pen | O autor pediu um sorriso e a caneta batendo | "He also asked for a subtle smile when the mood turns bright, and for Bia to move: tapping the pen, a bit bored." | journal: Animated Bia (rig) |
| A11 | Mikael noticed the elbows were missing; the arms were repainted (his words are in English; the on-screen line is a translation) | O autor notou que os cotovelos não existiam | "Mikael: "her elbows are not existing"" | journal: Animated Bia (rig) |
| A12 | Mikael's reaction: Bia's body read as round; then the torso and thighs were reshaped. Keep "obese" off screen | O autor achou a Bia redonda demais; o tronco e as coxas foram refeitos | "Mikael said she read as round … The torso now narrows from the shoulders … The thighs and knees on the chair are slimmer." | journal: Title chosen; script v4; cover in yellow; Bia's body reshaped |

## S: screens, made in code

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| S1 | The UI textures are painted with the same library as the art | as telas são pintadas com o mesmo pincel da Bia | "UI textures **painted with the same library** as the art" | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| S2 | The first kit had 16 components, all pure functions of time | 16 componentes | "16 components, all pure f(t)" | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| S3 | Components have no clock or randomness, so any frame can be rendered exactly | cada quadro sai sempre igual, quantas vezes for preciso | "with no clock, randomness or CSS transitions, so any renderer can pull any frame" | file docs/decisions/0003-reusable-screen-kit.md |
| S4 | The kit is reusable: a new video only supplies data | o próximo vídeo reaproveita as mesmas telas, só troca o conteúdo | "A video project only supplies **data**" | file docs/decisions/0003-reusable-screen-kit.md |
| S5 | Video 01's full cut has 14 shots | 14 planos | "14 shots, captions on every shot (accessibility, Mikael)" | journal: Full cut in the author's voice (parts 01F–10F), original and sped up |
| S6 | Every entrance on screen is timed to a word of the voice | cada entrada cai numa palavra da voz | "all entrances on the voice's words" | journal: Full cut in the author's voice (parts 01F–10F), original and sped up |
| S7 | Mikael asked for captions on every shot, for accessibility | legendas em todas as telas (pedido do autor) | "captions on every shot (accessibility, Mikael)" | journal: Full cut in the author's voice (parts 01F–10F), original and sped up |

## Q: the accessibility check

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| Q1 | Mikael saw texts overlapping and hard to read, and asked for contrast and collision control | O autor notou textos sobrepostos e difíceis de ler | "some texts overlapped elements and were hard to read, so we need contrast and collision control" | journal: Accessibility gate |
| Q2 | The automatic check went from 166 issues on the first run to 0, but the final 0 came only after the audit was made stricter (Q7) | 166 problemas → 0, depois de deixar o teste mais exigente | "166 issues on the first run → 0" | file docs/decisions/0004-accessibility-gate.md |
| Q3 | It was fixed in the components, not screen by screen | corrigir o componente, não a tela | "Fix the component, not the screen." | journal: Accessibility gate |
| Q4 | A check that passes everything is suspect; known-bad screens test the check itself | um teste que aprova tudo é suspeito | "A check that passes everything is suspect." | journal: Accessibility gate |
| Q5 | The check now guards Bia's face: any text or shape over it fails | nenhum texto sobre o rosto da Bia | "the audit fails any text or shape over it" | journal: Stage 4: script review, brief, ADR 0005 |
| Q6 | Mikael's eye caught what the check passed: a box hard to read over the chalkboard texture | o teste aprovou, o olho do autor não | "Mikael: the see-through box was hard to read over the chalkboard's texture, though the audit passed it." | journal: Stage 4: script review, brief, ADR 0005 |
| Q7 | Run 4 reached 0 with a too-loose audit; run 5 made it stricter, found 9 real issues and fixed them to 0 | o teste foi endurecido e achou mais 9 problemas, corrigidos | "9 → 0 … audit made stricter: text vs text in the same layer, axes, badges. Found real issues … 0 with a too-loose audit: I saw the badge and axis problems by eye, so the audit was wrong, not the screens." | journal: Accessibility gate |

## R: the script

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| R1 | Every number of video 01 was listed in its facts file with the paper's page | cada número com a página do artigo | "todos os números do vídeo com página do artigo" | commit ff2be71 |
| R2 | The AI caught its own mistake while gathering quotes | a IA pegou o próprio erro | "While gathering the quotes I caught my own mistake." | journal: Stage 4: script review, brief, ADR 0005 |
| R3 | The lesson: quote the sentence, not a remembered word | citar a frase, não a palavra lembrada | "Lesson: quote the sentence, not a word you remember from it." | journal: Stage 4: script review, brief, ADR 0005 |
| R4 | Mikael found about 4 minutes too long and aimed for about 2 minutes | O autor achou cerca de 4 minutos longo demais | "Mikael: about 4 minutes is too long." | journal: Stage 4 revisited: a 2-minute cut |
| R5 | Mikael's direction: the video should inform, not accuse | informar, não acusar | "The video should inform, not accuse, bring counterpoints and give the study's details." | journal: Script v3: informative, not accusatory, built back from the paper |
| R6 | For script v3 the paper was re-read in full | o artigo relido do começo ao fim | "The paper was re-read from sources/" | journal: Script v3: informative, not accusatory, built back from the paper |
| R7 | Prof. Lucas chose the title | o título: escolha do Prof. Lucas | "Prof. Lucas chose option A, "Como você se sente na escola?"." | journal: Title chosen; script v4; cover in yellow; Bia's body reshaped |
| R8 | Script v4 measured 3:45, and Mikael accepted that length | roteiro v4: 3:45 | "Measured at 3:45; Mikael accepted that length." | journal: Title chosen; script v4; cover in yellow; Bia's body reshaped |

## V: the voice

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| V1 | Kokoro was tried and dropped by Mikael | Kokoro: testada e descartada | "Kokoro is out: only edge-tts from here." | journal: Stage 5 (part 3): Whisper check, Kokoro dropped, other edge voices |
| V2 | Whisper transcribes each audio and compares it with the script, word by word | outra IA ouve e confere cada palavra | "transcribes each audio with Whisper (small, CPU) and diffs the words against the script" | journal: Stage 5 (part 3): Whisper check, Kokoro dropped, other edge voices |
| V3 | Whisper heard "correlação" as "com relação"; Mikael approved adding "uma" | "correlação" virou "com relação" | "Whisper had heard "com relação"." | journal: Stage 5 (part 4): Thalita, longer pauses, Azure Speech with SSML |
| V4 | Mikael chose Thalita, the most fluid voice | O autor escolheu a voz Thalita | "Mikael chose **Thalita** (pt-BR-ThalitaMultilingualNeural), the most fluid voice" | journal: Stage 5 (part 4): Thalita, longer pauses, Azure Speech with SSML |
| V5 | Azure Thalita was adopted after Mikael chose it by ear | escolhida de ouvido | "accepted (Mikael chose Azure Thalita by ear)" | file docs/decisions/0006-azure-speech-for-narration.md |
| V6 | ElevenLabs was tested with emotion tags (Eleven v3) | teste com ElevenLabs | "ElevenLabs test (Eleven v3, emotion tags)" | journal: ElevenLabs test (Eleven v3, emotion tags) |
| V7 | Video 01's final narration is the author's cloned voice (ElevenLabs), with parts made by Mikael | a voz final: a voz clonada do próprio autor | "the narration became the author's cloned voice (ElevenLabs, parts made by Mikael)" | file docs/decisions/0006-azure-speech-for-narration.md |
| V8 | The joined parts made 3:07 of voice | 3:07 de voz | "(3:07 of voice)" | journal: Full cut in the author's voice (parts 01F–10F), original and sped up |
| V9 | The final cut uses the voice sped to 1.2x | voz acelerada em 1,2x | "joined 0.6 s apart and sped to 1.2x" | file projects/01-metapsi-bia/brief.md |

## P: sound

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| P1 | Mikael missed a music bed and sound effects | O autor sentiu falta de música | "Mikael missed a music bed and sound effects to hold the audience's attention." | journal: Stage 6 sound: music bed and effects generated in code |
| P2 | Music and effects are synthesised in code with numpy, deterministically | a música também é código | "synthesises everything with numpy, deterministically" | journal: Stage 6 sound: music bed and effects generated in code |
| P3 | The full cut has 97 moments to sound | 97 momentos com som | "(97 in the full cut)" | journal: Stage 6 sound: music bed and effects generated in code |
| P4 | The mix is normalised to −14 LUFS | −14 LUFS | "loudnorm to -14 LUFS" | journal: Stage 6 sound: music bed and effects generated in code |

## C: colour

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| C1 | Mikael found the video pale and pastel | O autor achou o vídeo pálido e pastel | "the video read pale and pastel" | journal: Bright everywhere, stronger palette, one type and spacing system |
| C2 | A mood board compared four colour models on real screens, plus the kraft page as a reference | 4 modelos de cor, mais o kraft como referência | "Four models (terracota, céu, quadro, coral) plus the kraft as reference" | journal: Colour mood board |
| C3 | A live picker repaints the real screens on every colour change | um seletor de cores ao vivo | "repaints them on every colour change" | journal: Colour mood board |
| C4 | Mikael sent a frame of the 15 s clip as the tone he wanted, and the tone went back | O autor mandou um quadro do clipe de 15 s: o tom que ele queria | "Mikael sent a frame of the 15 s clip (cream page) as the tone he wants." | journal: Back to the original tone |
| C5 | The final palette "Quadro e giz" is Mikael's pick from the live picker | paleta "Quadro e giz", escolha do autor | "Palette 'Quadro e giz' (Mikael's pick from the live picker)" | journal: Palette 'Quadro e giz' (Mikael's pick from the live picker) |

## M: who decides

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| M1 | A rule of video 02's brief: no installs, spending, sending or publishing without asking Mikael | a regra: instalar, gastar, publicar só com o ok do autor | "No installs, spending, sending or publishing without asking Mikael." | file projects/02-how-we-made-it/brief.md |
| M2 | Mikael allowed the voice service's host (speech.platform.bing.com) in the environment's network settings | O autor liberou o acesso ao serviço de voz | "The environment's network policy does not allow `speech.platform.bing.com`. … Mikael allowed the host in the environment's network settings." | journal: 2026-12-03 · Session 1: lab setup, look-dev and the screen kit |
| M3 | Mikael measured the Reels safe zone with his own phone screenshots | prints do celular do autor | "Mikael's screenshots (Instagram Reels and TikTok on an iPhone, 920 × 2000)" | journal: Scene 6 re-recorded; the real Reels safe zone |
| M4 | Mikael caught the AI breaking the language rule | O autor pegou o deslize | "Mikael caught it: the pipeline work had put Portuguese into names and references, against ADR 0002." | journal: Language policy slip, fixed and guarded |

## X: from one video to a pipeline

| ID | Fact | On screen (pt-BR) | Source says | Where |
|---|---|---|---|---|
| X1 | The process became a pipeline of nine stages | 9 etapas | "the nine stages" | file docs/pipeline/spec.md |
| X2 | The pipeline stops at five gates for Mikael | 5 paradas para o autor decidir | "There are five: script, character, voice, screens + colour, final." | file GLOSSARY.md |
| X3 | At a gate Mikael decides on something he can see or hear | ele decide vendo e ouvindo | "A stop where Mikael decides on something he can see or hear." | file GLOSSARY.md |
| X4 | Two failed reviews in a row stop the flow for Mikael | 2 reprovações seguidas: para tudo | "Two failed reviews in a row stop the flow for Mikael." | journal: Pipeline, ticket 02: the orchestrator and the ticket state machine |
| X5 | This video (02) is the pipeline's pilot | este vídeo é o piloto | "Pilot scaffolded: projects/02-how-we-made-it" | journal: Pipeline, ticket 02: the orchestrator and the ticket state machine |

## Cautions from the source

- **The voice is AI-generated.** Video 01's final narration is "the author's cloned voice (ElevenLabs, parts made by
   Mikael)" (file docs/decisions/0006-azure-speech-for-narration.md). Images and video are painted and rendered in code,
   but the voice is not; "sem gerar imagem nem vídeo por IA" holds, "sem IA na voz" does not (V7).
- **The painting library is third-party.** The art is code written in the session, but on a library by another author:
   claude-drawing-skill, "MIT © 2026 cloveric" (file docs/credits.md). Motion skills are by Charlie Hills (same file).
- **Checks miss what a person sees.** "the checklist catches texture problems, but reading the pose and the emotion
   needs a human eye" (journal: GrainBook look-dev (6 rounds)); "0 with a too-loose audit: I saw the badge and axis
   problems by eye, so the audit was wrong, not the screens" (journal: Accessibility gate); "a passing contrast ratio is
   not the same as easy reading over texture" (journal: Stage 4: script review, brief, ADR 0005); the box over Bia's
   face passed the audit first (same section).
- **The audit checks end states only.** "Only end states are checked; transient overlaps during entrances are not."
   (file docs/decisions/0004-accessibility-gate.md).
- **The AI made mistakes, logged in the journal.** Wrong about the proxy and WebSocket ("so my point 3 above was wrong
   for this proxy", journal: 2026-12-03 · Session 1…); a wrong license ("HyperFrames is Apache-2.0, not MIT as first
   noted", same section); a misremembered word of the paper ("ajuste adequado", journal: Stage 4: script review, brief,
   ADR 0005); earlier scripts that "got wrong or pushed too far" the paper (journal: Script v3: informative, not
   accusatory, built back from the paper); the language-policy slip (journal: Language policy slip, fixed and guarded).
- **Speed-ups were tried and failed.** Kokoro was dropped, edge-tts phrased "sounded odd" (journal: Stage 5 (part 3)…);
   the ElevenLabs library voices were refused on the free plan, "HTTP 402, "paid_plan_required"" (journal: ElevenLabs
   test (Eleven v3, emotion tags)).
- **Things the session could not do.** Installing Whisper "was refused in this session" at first (journal: Stage 5
   (part 2): pauses and pronunciation, edge-tts vs Kokoro); "Publishing it as an artifact was refused by the session's
   permission check" (journal: Colour mood board); edge-tts at first could not get out of the container (journal:
   2026-12-03 · Session 1…).
- **Paid accounts and keys are Mikael's.** Azure "Mikael made a free (F0) Speech resource"; the key is "a network
   secret of the environment" (journal: Stage 5 (part 4)…); "Mikael created an API key" for ElevenLabs (journal:
   ElevenLabs test…). The lab "now depends on an Azure account" (file docs/decisions/0006-azure-speech-for-narration.md).
- **Reproducibility depends on upstream.** "If an upstream disappears, the build breaks." (file
   docs/decisions/0001-third-party-skills-outside-git.md).
- **Video 01 went past the short-form sweet spot.** "The length goes past the usual Reel sweet spot." (file
  docs/decisions/0005-long-vertical-explainer.md). ADR 0005 is still "proposed (waiting for Mikael at the stage 4
  checkpoint)".
- **The pipeline is new.** Video 02 is its pilot (X5); video 01 was made before the pipeline existed, in sessions, not
  through the nine stages.
- **Video 01's own open item.** The CVV number is "to verify on cvv.org.br before release" (file
  projects/01-metapsi-bia/brief.md). Not a topic of video 02, but a still frame of the CVV card would carry it.
- **No quotable count of commits or days.** The git log has dated commits but no line states a total; the journal has
  one dated heading (2026-12-03). A commit or day count needs a quotable line before it goes on screen.
- **Not every commit names Claude as co-author.** T11 quotes one commit; the git log shows the "Co-Authored-By" line
  on some commits and not on others, and no line states a share. Say "os commits" in general, never "todos".
- **Mikael's words are mostly paraphrased in the journal.** Only A7 ("muito depressivo") is his literal Portuguese;
  A11 is his English words, translated. Other reviews (A4, A12, C1, C4, Q1, R4) are the journal's English summaries:
  on screen they go without quotation marks, as what he noticed, not as his words.
- **Bia's body.** The source says "round, even obese" (journal: Title chosen; script v4; cover in yellow; Bia's body
  reshaped); only "round" goes on screen.
- **No pointing at the code (brief rule).** K1 is a credit line only; "Python", scripts, components and file names stay
  off screen and out of the voice. "cada pixel é código" may be said (brief).
