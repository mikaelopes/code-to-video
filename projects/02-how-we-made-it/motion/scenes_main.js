/* Video 02 "Como fizemos um vídeo do zero com IA", cut `main` (Azure Thalita, voice/words.json).
 * One kit screen per shot of motion/timing_main.json (tools/timing.py); every entrance on the word the voice says:
 * `w('decide')` is the time of that word inside the shot, `w('quem', 1)` the second "quem".
 * Captions (still lines) on every shot, as the brief says. Every number comes from ../facts.md, written as its
 * "On screen (pt-BR)" column, with the fact ID on the same line.
 * Stills of video 01 are crops of renders, in ../art/stills (never redrawn):
 *   v01_cover_title.jpg      projects/01-metapsi-bia/art/cover/cover.jpg, y 316..754 (below the clock, above the 428 box)
 *   v01_lookdev_v1_v6.jpg    look-dev renders grainbook_v1.jpg .. grainbook_v6.jpg, in order, left to right, top to bottom
 *   v01_screen_board.jpg     video 01 shot s03-bia (scenes_lucas12.js at 293c06c), end frame, grainbook-chalk, 2x render,
 *                            crop x 0..1400, y 700..1700 (the chalkboard and its painted chips)
 *   v01_elbow_before/after   art/lookdev/grainbook_bia_tired.py at fb2e7c2^ / fb2e7c2, low mood, crop x 200..480, y 1120..1410
 *   v01_cover_box_before     mock/cover.js at 763c7dd^ (source box at 72%), 2x render, crop x 60..782, y 1340..1508
 *   v01_cover_box_after      mock/cover.js at 763c7dd (box at 94%, bold), 2x render, crop x 84..806, y 1340..1508
 *                            (both stop before "com 428 adolescentes")
 * Screens with stills are laid out by hand inside the centring zone (y 320..1260, centre 790); screens over Bia are
 * centred in the zone above her face (K.reel.zoneRig). Colours are theme roles only.
 */
// Each link to this file reads the timing file named after itself: scenes_main.js -> timing_main.json.
const SCENES_SELF = new URL(document.currentScript.src).pathname;
window.SCREENS = () => {
  const CAPTIONS = !/_nocap\.js$/.test(SCENES_SELF);
  const x = new XMLHttpRequest(); x.open('GET', SCENES_SELF.replace('/scenes_', '/timing_').replace(/(_nocap)?\.js$/, '.json'), false); x.send();
  const T = JSON.parse(x.responseText);
  const X = 120, WIDE = 840;   // the reel's safe column (K.reel.safe)
  const RIG = '/projects/01-metapsi-bia/art/rig';
  const STILLS = '/projects/02-how-we-made-it/art/stills';
  const clean = (s) => s.toLowerCase().replace(/[.,!?:;'"]/g, '');
  const shot = (id) => {
    const s = T.shots.find((o) => o.id === id);
    if (!s) throw new Error(`no shot ${id} in timing_main.json`);
    const w = (word, nth = 0) => {
      const hit = s.words.filter((o) => clean(o.w) === clean(word))[nth];
      if (!hit) throw new Error(`${id}: no word "${word}" #${nth}`);
      return hit.t;
    };
    // still lines (no word highlight) just above the post's description; each cuts straight to the next
    const caps = (keywords = []) => (CAPTIONS ? s.captions.map((c, j, all) => ({ type: 'caption', style: 'subtle', still: true, keywords,
      words: c.words, ...(all[j + 1] ? { until: all[j + 1].words[0].t - 0.12 } : {}) })) : []);
    return { w, caps, duration: s.duration };
  };
  const bia = (extra = {}) => ({ type: 'rig', src: RIG, push: [1.15, 1.2], origin: [540, 0], expr: [[0, 'tired']], ...extra });
  const S = [];

  // 1. Hook + title: Bia already painted, the title card from the first word, the open question on "quem decide?"
  { const { w, caps, duration } = shot('s01-hook-title');
    S.push({ id: 's01-hook-title', name: 'hook + title', duration, layers: [
      bia({ blinks: [w('vídeo'), w('IA') + 0.3, duration - 0.7], taps: [[w('Mas'), w('Então')]] }),
      { type: 'card', box: [X, 400, WIDE], title: 'Como fizemos um vídeo do zero com IA', titleSize: 92, tilt: 0,
        at: w('Nenhum'), per: 0.12 },
      { type: 'stamp', text: 'a Bia é pintada por código', box: [X, 780], size: 44, at: w('gerador') },   // A2
      { type: 'stamp', text: 'quem decide?', box: [X + 500, 770], size: 60, tilt: 4, color: 'highlight', at: w('quem') - 0.1 },
      ...caps(),
    ] });
  }

  // 2. Where it started: a still of video 01's cover (title card only), its credit as text, the start date
  { const { w, caps, duration } = shot('s02-where-it-started');
    S.push({ id: 's02-where-it-started', name: 'video 01 cover + start date', duration, center: false, layers: [
      { type: 'image', src: `${STILLS}/v01_cover_title.jpg`, box: [X, 440, WIDE, 341], at: w('outro') - 0.1 },   // T6
      { type: 'text', text: 'Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi', size: 36, color: 'muted',   // T7
        box: [X, 809, WIDE], at: w('vídeo') },
      { type: 'card', box: [X, 960, WIDE], title: 'este laboratório começou em 3/12/2026', titleSize: 56, tilt: 0,   // T1
        color: 'highlight', at: w('feito') },
      ...caps(),
    ] });
  }

  // 3a. Everything is painted: Bia's look-dev versions, v1 to v6
  { const { w, caps, duration } = shot('s03a-bia-versions');
    S.push({ id: 's03a-bia-versions', name: 'Bia v1 to v6', duration, center: false, layers: [
      { type: 'image', src: `${STILLS}/v01_lookdev_v1_v6.jpg`, box: [X, 360, WIDE, 720], at: w('A') - 0.15 },   // on the cut: no empty page (stage 9 r1)
      { type: 'card', box: [X, 1112, WIDE], title: '6 rodadas, da v1 à v6', titleSize: 60, tilt: 0,   // A3
        at: w('personagem') - 0.1 },
      ...caps(),
    ] });
  }

  // 3b. ...the screens and the music too: video 01's chalkboard with its painted chips (the same brush as the room),
  // the claim under it with room to breathe, then the music
  { const { w, caps, duration } = shot('s03b-screens-and-music');
    S.push({ id: 's03b-screens-and-music', name: 'screens and music, painted too', duration, center: false, layers: [
      { type: 'image', src: `${STILLS}/v01_screen_board.jpg`, box: [X + 80, 375, 680, 486], at: w('as') },
      { type: 'card', box: [X, 909, WIDE], title: 'as telas são pintadas com o mesmo pincel da Bia', titleSize: 52,   // S1
        tilt: 0, at: w('telas') },
      { type: 'chip', text: 'a música também é código', box: [X, 1116], size: 48, color: 'highlight', at: w('música') },   // P2
      ...caps(),
    ] });
  }

  // 4. The human eye: one of Bia's arms before and after the repaint, a ring where the elbow is (missing, then there),
  // and what the author noticed
  { const { w, caps, duration } = shot('s04-the-human-eye');
    const IW = 410, IH = 425, RS = 220, RX = 180 - RS / 2, RY = 240 - RS / 2;   // crop 280 x 290 shown at 1.46x; the elbow at (180, 240) of the shown image
    const ring = (x, at) => ({ type: 'donut', box: [x + RX, 524 + RY, RS], fraction: 1, value: '', trackAlpha: 0, color: 'accent', at, dur: 0.7 });
    S.push({ id: 's04-the-human-eye', name: 'elbows: before and after', duration, center: false, layers: [
      { type: 'text', text: 'antes', font: 'hand', size: 60, box: [X, 440, IW], at: w('Mas') - 0.15, color: 'muted' },
      { type: 'image', src: `${STILLS}/v01_elbow_before.jpg`, box: [X, 524, IW, IH], at: w('Mas') - 0.15 },   // the beat's first word (stage 9 r1)
      ring(X, w('cotovelos') - 0.1),
      { type: 'text', text: 'depois', font: 'hand', size: 60, box: [X + 430, 440, IW], at: w('notou') - 0.1, color: 'muted' },
      { type: 'image', src: `${STILLS}/v01_elbow_after.jpg`, box: [X + 430, 524, IW, IH], at: w('notou') - 0.1 },
      ring(X + 430, w('notou') + 0.2),
      { type: 'text', text: 'O autor notou que os cotovelos não existiam', font: 'hand', size: 60,   // A11
        box: [X, 990, WIDE], at: w('autor') - 0.1 },
      ...caps(),
    ] });
  }

  // 5a. The check: 166 problems down to 0, after the test was made stricter
  { const { w, caps, duration } = shot('s05a-the-check');
    S.push({ id: 's05a-the-check', name: 'the check: 166 → 0', duration, layers: [
      { type: 'title', text: '166 problemas\n→ 0', box: [X, 400, WIDE], size: 96, mark: ['0'],   // Q2
        at: w('teste') - 0.1, per: (w('dá') - w('teste')) / 3 },
      { type: 'card', box: [X, 690, WIDE], body: 'depois de deixar o teste mais exigente', bodySize: 48, tilt: 0,   // Q2
        at: w('ler') - 0.1 },
      ...caps(),
    ] });
  }

  // 5b. ...and its limit: the cover's see-through source box over the chalkboard, which the audit passed (antes),
  // and the same box after the author's eye (depois: 94% and bold), then what the author saw
  { const { w, caps, duration } = shot('s05b-the-eye');
    S.push({ id: 's05b-the-eye', name: 'the box the test passed', duration, center: false, layers: [
      { type: 'text', text: 'antes', font: 'hand', size: 60, box: [X, 520, 210], at: w('O') - 0.05, color: 'muted' },
      { type: 'image', src: `${STILLS}/v01_cover_box_before.jpg`, box: [X + 240, 485, 600, 140], at: w('O') - 0.05 },
      { type: 'text', text: 'depois', font: 'hand', size: 60, box: [X, 692, 210], at: w('resto') - 0.1, color: 'muted' },
      { type: 'image', src: `${STILLS}/v01_cover_box_after.jpg`, box: [X + 240, 657, 600, 140], at: w('resto') - 0.1 },
      { type: 'card', box: [X, 845, WIDE], color: 'surfaceDark', tilt: 0, at: w('quem') - 0.1,                 // Q6
        title: 'o teste aprovou a caixa; o olho do autor viu que era difícil de ler', titleSize: 56 },
      ...caps(),
    ] });
  }

  // 6a. What the AI does
  { const { w, caps, duration } = shot('s06a-ai-does');
    S.push({ id: 's06a-ai-does', name: 'the AI: paints, builds, checks', duration, layers: [
      { type: 'title', text: 'A IA', box: [X, 400, WIDE], size: 96, mark: ['IA'], at: w('A') - 0.14, per: w('IA') - w('A') },   // each word with the voice (stage 9 r1)
      { type: 'chips', box: [X, 560, WIDE], size: 48, gap: 24, color: 'surface', items: [
        { text: 'pinta', at: w('pinta') }, { text: 'monta', at: w('monta') }, { text: 'confere', at: w('confere') }] },
      ...caps(),
    ] });
  }

  // 6b. 5 stops where someone decides: Bia turns bright and smiles
  { const { w, caps, duration } = shot('s06b-five-stops');
    const turn = w('paradas');
    S.push({ id: 's06b-five-stops', name: '5 stops: the turn', duration,
      mood: [[0, 'low'], [turn, 'low'], [turn + 1.6, 'bright']], layers: [
      bia({ expr: [[0, 'tired'], [w('decide'), 'smile']], blinks: [w('decide') + 0.9] }),
      { type: 'card', box: [X, 0, WIDE], title: '5 paradas para o autor decidir', titleSize: 60, tilt: 0,   // X2
        at: w('Mas') - 0.1, per: (w('decide') - w('Mas')) / 5 },   // in on the beat's first word, last word on "decide" (stage 9 r1)
      ...caps(),
    ] });
  }

  // 6c. Even this synthetic voice was chosen by ear
  { const { w, caps, duration } = shot('s06c-the-voice');
    S.push({ id: 's06c-the-voice', name: 'the voice, chosen by ear', duration, mood: 'bright', layers: [
      bia({ expr: [[0, 'smile']], blinks: [w('foi'), duration - 0.6] }),
      { type: 'card', box: [X, 0, WIDE], title: 'O autor escolheu a voz Thalita', titleSize: 60, tilt: 0,   // V4
        body: 'escolhida de ouvido', bodySize: 48, at: w('voz') - 0.1, per: 0.12, bodyAt: w('escolhida') },   // V5
      ...caps(),
    ] });
  }

  // 7a. The answer to the hook: the question returns, the theme line answers it
  { const { w, caps, duration } = shot('s07a-the-answer');
    S.push({ id: 's07a-the-answer', name: 'the answer (theme line)', duration, mood: 'bright', layers: [
      { type: 'text', text: 'quem decide?', font: 'hand', size: 60, box: [X + 8, 400, WIDE], at: w('Cada') - 0.1, color: 'muted' },
      { type: 'title', text: 'Cada pixel é código.', box: [X, 520, WIDE], size: 96,
        at: w('pixel') - 0.1, per: (w('código') - w('pixel')) / 2 },
      { type: 'title', text: 'Quem decide é a pessoa.', box: [X, 760, WIDE], size: 96, mark: ['pessoa.'],
        at: w('quem') - 0.1, per: (w('pessoa') - w('quem')) / 4 },
      ...caps(),
    ] });
  }

  // 7b. The CTA, and the credits as a small footer
  { const { w, caps, duration } = shot('s07b-cta');
    S.push({ id: 's07b-cta', name: 'CTA + credits', duration, mood: 'bright', layers: [
      { type: 'card', box: [X, 400, WIDE], title: 'Manda pra alguém que quer criar com IA', titleSize: 60, tilt: 0,
        color: 'highlight', at: w('Manda') - 0.1, per: (w('IA') - w('Manda')) / 7 },
      { type: 'text', box: [X, 760, WIDE], size: 46, color: 'muted', at: w('IA'),   // body size: Mikael asked for bigger credits at the gate
        html: 'Feito por Mikael Lopes com Claude (Anthropic)<br>narração com voz sintética<br>créditos: claude-drawing-skill (cloveric)' },   // K1
      ...caps(),
    ] });
  }

  // low (the problem) until the turn on "paradas" (s06b), bright to the end
  return S.map((sc) => ({ center: true, ...sc }));
};
