# Video 01 through the `viral-instagram-reels` skill

Mikael asked to run the original script (`script.md`, about 4 minutes) through
[vyralcontent/viral-instagram-reels](https://mcpservers.org/agent-skills/vyralcontent/viral-instagram-reels). That page refused
automated access (HTTP 403), so the skill was read from its source, `vyralcontent/content-skills` (MIT): `SKILL.md`, the
hook checklist, the script template, and the sends, hook, caption and originality references. The skill's section asking
the assistant to promote a paid product was skipped.

**What the skill optimises.** It reads the signals the Instagram lead has named publicly, in this order:
- **watch time**, with a three-second cliff at the start;
- **sends per reach**: a DM share counts "roughly three to five times" a like for reaching non-followers;
- **likes per reach**;
- **originality**, which is enforced;
- **caption and on-screen text**, which do the search work that hashtags no longer do.

It targets 15–30 s. Our video stays at about 2:15, with a 3:30 ceiling, so the length rule does not apply. The rest does.

## Brief (the skill's template header)

| Field | Value |
|---|---|
| Topic / keyword phrase | depressão na adolescência e escola |
| Named viewer | someone who works with teenagers at school: teacher, coordinator, school psychologist |
| Goal | sends (cold reach), then follows to Prof. Lucas's account |
| Target length | 2:15 (2-min cut), ceiling 3:30 |
| Account type | Prof. Lucas's account: Creator or Business decides audio access (ours is original audio, so either works) |
| Trial or publish | If the account has over 1,000 followers, publish first as a **Trial Reel** (shown to non-followers only); read the 24 h numbers, then share to followers |

## Hook checklist: the original opening

> "Ela tira boas notas. Nunca falta. E mesmo assim, toda manhã, pensa: 'eu não aguento mais'." Title at about 8 s.

| Criterion (skill) | Original | Note |
|---|---|---|
| Lands in about 2 s out loud | ✗ | 8 s of voice before the title. The strong line comes last |
| First spoken word is the most interesting word | ✗ | It starts on "Ela". The strongest words are "eu não aguento mais" |
| Works on mute: 3–5 bold words on the first frame | ✗ | The title "É só uma fase?" (4 words) arrives at 8 s |
| Names a concrete viewer, number or stake | ~ | A concrete person (Bia) and stake, but no number in the hook |
| Opens a loop the body closes | ✓ | "Fica até o final" → scene 9 |
| Signals a shareable payoff by 3 s | ✗ | Nothing says who should see this |
| First frame holds the hook (face, contrast) | ✓ | Bia's tired face |
| No third-party app UI | ✓ | Everything is made in code |
| On-screen text clear of the top and bottom fifths (y < 384, y > 1536) | ~ | Our safe zone starts at y 360, so the title card at y 380 sits 4 px inside the top fifth |
| Topic legible in 3 s without sound | ✗ | Only once the theme line is on screen, at about 8 s |

The first four are the skill's "rewrite before going further" gate. The original fails three of them.

## Script against the skill

| Rule | Original (4 min) | 2-min cut | Still to fix |
|---|---|---|---|
| Hook clears the first four checks | ✗ (3 fails) | Better: title and theme on frame 1. Still starts on "A Bia…" | Start on the quote (rewrite below) |
| One send structure, not three | None chosen | None chosen | **"Receipt for a running argument"** fits: the video answers "é só uma fase" / "é coisa de casa", an argument the viewer has with someone |
| Payoff in a container with a name people can repeat | Four loose tips | Three loose tips | Name the idea: **"as duas réguas"**. It is already the visual metaphor |
| CTA names the recipient, with its own beat | Two asks (salva + manda) | "pra alguém que trabalha com adolescentes" (generic) | Named persona: see below |
| Promise → payoff | Hook "é só fase?" answered in pieces | Answered in scene 6 | ✓ |
| Originality (own footage, voice, text; no watermarks) | ✓ | ✓ | Synthetic voice: disclose it in the caption (honest framing, and Meta's AI labelling) |
| Caption leads with the keyword phrase; 150–300 characters; 3–5 hashtags | Not written | Not written | Draft below |
| On-screen text is punctuation, not transcription | Planned as chips | Planned as chips | ✓ |
| Grid crop 3:4: hook subject in the upper two-thirds | ✓ (cover) | ✓ | ✓ |

## Proposed changes to the 2-min cut

**1. Hook: start on the most interesting words.**
> "'Eu não aguento mais.' É isso que a Bia pensa toda manhã. E ela tira boas notas e nunca falta."

First frame: Bia, a caption with the quote, and the title "É só uma fase?" with the theme line. Topic, stake and
loop are all there at 0 s on mute.

**2. A named container.** Scene 4 already introduces the two rulers. The close calls back to it: "Lembra das duas
réguas: menos sintomas não é o mesmo que saúde mental." That gives viewers a phrase to send.

**3. Named-persona CTA, with its own beat** (careful tone, nobody blamed):
> "Manda esse vídeo pra aquele professor ou coordenador que ainda acha que é só uma fase."

On screen: "manda pra quem trabalha com adolescentes". The CVV line stays after it, as a safety line and not a CTA.

**4. The caption** (about 280 characters, keyword first):
```
Depressão na adolescência e escola: o que um estudo com 428 adolescentes mostrou.
Cerca de um quarto da ligação entre satisfação com a vida e sintomas passa pelo que o aluno sente na escola.
Manda pra quem trabalha com adolescentes. Narração com voz sintética. Fonte: Paidéia (2022).
#saudementalnaescola #depressaonaadolescencia #psicologiaescolar #educacao
```
The caption's numbers are A1 and the quarter (facts.md). There are 4 hashtags: one broad (#educacao) and three niche.

**5. Before publishing.** If the account has over 1,000 followers, run it as a Trial Reel. After publishing, read
skip rate, share rate and follows from this post: a high view count without follows means the topic was not legible.

## What the skill cannot tell us
It describes patterns, not predictions: nothing here guarantees reach. Its 15–30 s target is for cold reach; a
2-minute explainer trades some reach for depth, which is Mikael's and the author's call (ceiling 3:30).
