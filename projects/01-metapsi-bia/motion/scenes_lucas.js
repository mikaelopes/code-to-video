/* Video 01, full cut in the author's voice (script_lucas.md, parts audio/lucas_parts/01F–10F, about 3:09).
 * Also rendered with the voice sped up (scenes_lucas_fast.js links here). One kit screen per shot, every entrance on the word the voice says: motion/timing_lucas.json (tools/timing.py),
 * `w('428')` is the time of that word inside the shot, `w('na', 1)` the second "na".
 * Captions follow the narration on every shot (accessibility). Every number comes from ../facts.md (IDs in
 * comments), as its "On screen (pt-BR)" column.
 * Layout: content in y 390..1150 and captions from 1190 on the page; over Bia (rig pushed 1.15 -> 1.2 from the top)
 * content in y 390..940 and captions from 1250, below her face. Source line at 1412.
 */
// The same screens serve two cuts: scenes_lucas.js (original speed) and scenes_lucas_fast.js (a link to this file,
// voice sped up): each reads the timing file named after itself, timing_lucas.json or timing_lucas_fast.json.
// A name ending in _nocap renders the same cut without captions (timing_<cut>.json, no "_nocap").
const SCENES_SELF = new URL(document.currentScript.src).pathname;
window.SCREENS = () => {
  const CAPTIONS = !/_nocap\.js$/.test(SCENES_SELF);
  const x = new XMLHttpRequest(); x.open('GET', SCENES_SELF.replace('/scenes_', '/timing_').replace(/(_nocap)?\.js$/, '.json'), false); x.send();
  const T = JSON.parse(x.responseText);
  const X = 120, WIDE = 840;   // the reel's safe column (K.reel.safe); every screen is centred vertically
  const SRC = 'Fonte: Dias-Viana & Noronha (2022), Paidéia';
  const RIG = '/projects/01-metapsi-bia/art/rig';
  const clean = (s) => s.toLowerCase().replace(/[.,!?:;'"]/g, '');
  const shot = (id) => {
    const s = T.shots.find((o) => o.id === id);
    const w = (word, nth = 0) => {
      const hit = s.words.filter((o) => clean(o.w) === clean(word))[nth];
      if (!hit) throw new Error(`${id}: no word "${word}" #${nth}`);
      return hit.t;
    };
    // subtle captions (text only) on the line just above the post's description; none in a _nocap cut
    // still lines (no word highlight): each one cuts straight to the next, and the last stays to the end of the shot
    const caps = (y, keywords = []) => (CAPTIONS ? s.captions.map((c, j, all) => ({ type: 'caption', style: 'subtle', still: true, keywords,
      words: c.words, ...(all[j + 1] ? { until: all[j + 1].words[0].t - 0.12 } : {}) })) : []);
    return { w, caps, duration: s.duration };
  };
  const bia = (extra = {}) => ({ type: 'rig', src: RIG, push: [1.15, 1.2], origin: [540, 0], expr: [[0, 'tired']], ...extra });
  const theme = 'Sentimentos na escola e sintomas de depressão na adolescência';   // same as the cover
  const S = [];

  // 1. Hook: two words on each side, on the voice, then the cover's composition (title, theme line, Bia)
  { const { w, caps, duration } = shot('s01-hook');
    const off = w('Um') - 0.4;
    S.push({ id: 's01-hook', name: 'hook + title', duration, layers: [
      { type: 'title', text: 'Motivado?\nCompreendido?', box: [X, 440, WIDE], size: 100, color: 'positive',      // I9
        at: w('Motivado') - 0.05, per: w('compreendido') - w('Motivado'), out: off - 0.35 },
      { type: 'text', text: 'ou', font: 'hand', size: 70, align: 'center', box: [X, 665, WIDE], at: w('ou') - 0.05, color: 'muted', out: off - 0.35 },
      { type: 'title', text: 'Ansioso?\nCansado?', box: [X, 770, WIDE], size: 100, color: 'negative', align: 'right',   // I10
        at: w('ansioso') - 0.05, per: w('cansado') - w('ansioso'), out: off - 0.35 },
      bia({ in: off, blinks: [off + 2.5, duration - 1.6] }),
      { type: 'stack', box: [X, 390, WIDE], gap: 20, fixed: true, items: [   // sits on the rig's wall, not centred
        { type: 'card', title: 'Como você se sente na escola?', titleSize: 88, color: 'highlight', tilt: 0,
          at: off + 0.2, per: 0.12, body: theme, bodySize: 46, bodyAt: w('escola') - 0.3 },
        { type: 'card', box: [X, 0, 620], body: 'Estudo brasileiro com 428 adolescentes\nPaidéia (2022)',   // A1
          bodySize: 38, bodyWeight: 700, tilt: 0, at: w('428') - 0.3 } ] },
      { type: 'stamp', text: 'caso ilustrativo', box: [700, 1080], size: 40, color: 'surfaceDark', at: w('sintomas'), fixed: true },   // off the cream wall
      ...caps(1250, ['428']),
    ] });
  }

  // 2a. The scale and the paper
  { const { w, caps, duration } = shot('s02-scale');
    S.push({ id: 's02-scale', name: 'the scale and the paper', duration, layers: [
      { type: 'title', text: 'A escala', box: [X, 400, WIDE], size: 96, at: 0.1, mark: ['escala'] },
      { type: 'chips', box: [X, 548, WIDE], size: 48, gap: 24, items: [                                       // I9, I10
        { text: 'motivado', color: 'positive', at: 0.2 }, { text: 'compreendido', color: 'positive', at: 0.35 },
        { text: 'ansioso', color: 'negative', at: 0.5 }, { text: 'cansado', color: 'negative', at: 0.65 }] },
      { type: 'card', box: [X, 820, WIDE], title: 'EBESE', body: 'afetos na escola', tilt: 0,               // I6
        meta: '10 + 10 itens · de 1 (nunca) a 5 (sempre)', at: w('escala') - 0.3 },                      // I6, I7
      { type: 'card', box: [X, 1100, WIDE], title: 'Paidéia (2022)', color: 'surfaceDark', tilt: 0,
        body: 'Dias-Viana, J. L., & Noronha, A. P. P.', at: w('publicado') - 0.2 },
      ...caps(),
      { type: 'source', top: true, text: 'Paidéia, 32, e3203', at: 0.4 },
    ] });
  }

  // 2b. Who took part
  { const { w, caps, duration } = shot('s02-sample');
    S.push({ id: 's02-sample', name: 'counter: who took part', duration, layers: [
      { type: 'chip', text: 'quem participou', box: [X, 400], at: 0.1, color: 'accent2' },
      { type: 'counter', value: '428', label: 'estudantes', box: [X, 490, WIDE], at: 0.1, dur: 1.3 },        // A1
      { type: 'card', box: [X, 880, WIDE], title: '12 a 19 anos', titleSize: 60, tilt: 0, at: w('12') - 0.2,   // A2
        body: 'escola pública estadual · Fortaleza (CE)', bodySize: 46, bodyAt: w('escola') - 0.2 },            // A5
      { type: 'chip', text: 'entre as 5 melhores do Ceará', box: [X, 1130], color: 'surfaceDark', size: 46,       // A10
        at: w('cinco') - 0.2 },
      ...caps(),
      { type: 'source', top: true, text: SRC, at: 0.4 },
    ] });
  }

  // 2c. What they answered: the three measures
  { const { w, caps, duration } = shot('s02-measures');
    S.push({ id: 's02-measures', name: 'three measures', duration, layers: [
      { type: 'title', text: 'O que responderam', box: [X, 400, WIDE], size: 84, at: 0.1, mark: ['responderam'] },
      { type: 'stack', box: [X + 30, 540, WIDE - 30], gap: 32, items: [
        { n: 1, body: 'como se sentem na escola', bodySize: 48, meta: 'EBESE · afetos na escola', nColor: 'accent2', at: w('sentimentos') - 0.3 },    // I6
        { n: 2, body: 'satisfação com a vida', bodySize: 48, meta: 'EGSV-A', nColor: 'accent2', at: w('satisfação') - 0.3 },      // I1
        { n: 3, body: 'sintomas de depressão', bodySize: 48, meta: 'EBADEP-IJ', nColor: 'accent2', at: w('sintomas') - 0.3 } ] },  // I3
      ...caps(),
      { type: 'source', top: true, text: SRC, at: 0.4 },
    ] });
  }

  // 3. Bia: grades fine, the scale says otherwise; the parents' and the school's guesses; many origins
  { const { w, caps, duration } = shot('s03-bia');
    const scaleOut = w('pais') - 0.6, bubbleOut = w('sintomas') - 0.35;
    S.push({ id: 's03-bia', name: 'Bia: the scale, two guesses, many origins', duration, layers: [
      bia({ blinks: [2.1, 6.4, 11.8, 16.2, 20.5, 24.9], taps: [[w('Mas'), w('pais')]] }),
      { type: 'stamp', text: 'caso ilustrativo', box: [X, 400], size: 44, at: w('Bia') },
      { type: 'chips', box: [X, 540, WIDE], color: 'surface', size: 52, out: w('Mas') - 0.35, items: [
        { text: 'boas notas', at: w('boas') }, { text: 'nunca falta', at: w('nunca') }] },
      { type: 'scale', box: [X, 500, WIDE], ends: ['nunca', 'sempre'], at: w('escala') - 0.2, out: scaleOut,   // I7
        items: [{ text: 'cansada', mark: 5, at: w('cansada') }, { text: 'tensa', mark: 5, at: w('tensa') },
                { text: 'irritada', mark: 5, at: w('irritada') }] },
      { type: 'chip', text: 'os pais', box: [X, 500], color: 'highlight', size: 40, at: w('pais') - 0.2, out: bubbleOut },
      { type: 'bubble', text: 'é coisa da idade', box: [X, 580, 520], at: w('coisa'), tail: 'left', out: bubbleOut },
      { type: 'chip', text: 'na escola', box: [560, 700], color: 'highlight', size: 40, at: w('na', 1) - 0.2, out: bubbleOut },
      { type: 'bubble', text: 'pode ser algo de casa', box: [380, 800, 540], at: w('algo'), tail: 'right', out: bubbleOut },
      { type: 'chip', text: 'várias origens', box: [X, 510], color: 'highlight', size: 46, at: w('origens') - 0.5 },   // E1
      { type: 'chips', box: [X, 620, 640], color: 'surface', size: 50, items: [                                   // E1   (clear of the window)
        { text: 'corpo', at: w('corpo') }, { text: 'jeito de ser', at: w('jeito') },
        { text: 'família', at: w('família') }, { text: 'escola', at: w('escola', 1) }] },
      ...caps(1250),
    ] });
  }

  // 4. Two rulers (a theory the study uses, D1; not a finding of this sample)
  { const { w, caps, duration } = shot('s04-rulers');
    S.push({ id: 's04-rulers', name: 'two rulers', duration, layers: [
      { type: 'card', box: [X, 430, WIDE], tilt: 0, at: 0.3, out: w('São') - 0.4,                              // D1
        title: 'Saúde mental não é só ausência de sintomas', titleSize: 64, meta: 'nos modelos que o estudo usa' },
      { type: 'title', text: 'Duas réguas', box: [X, 400, WIDE], size: 92, at: w('São') - 0.1, mark: ['réguas'] },
      { type: 'ruler', box: [X, 540, WIDE], title: 'sintomas', color: 'negative', value: 0.62,                   // I14
        example: '“me sinto sem energia”', at: w('Uma', 1) - 0.2, exampleAt: w('sem') - 0.3 },
      { type: 'ruler', box: [X, 900, WIDE], title: 'saúde mental', color: 'positive', value: 0.7,                 // I14
        example: '“meus dias têm sido bons”', at: w('outra') - 0.2, exampleAt: w('dias') - 0.3 },
      ...caps(),
      { type: 'source', top: true, text: SRC + ' · modelo teórico usado no estudo', at: 0.4 },
    ] });
  }

  // 5a. The result: the effect of life satisfaction on symptoms, alone and with the feelings at school
  { const { w, caps, duration } = shot('s05-effect');
    S.push({ id: 's05-effect', name: 'bars: −0,80 → −0,59', duration, layers: [
      { type: 'title', text: 'O resultado', box: [X, 400, WIDE], size: 92, at: 0.1, mark: ['resultado'] },
      { type: 'text', text: 'mais satisfeito com a vida, menos sintomas', size: 46, box: [X, 540, WIDE],
        at: w('quanto') - 0.2 },
      { type: 'bars', box: [X, 690, WIDE], max: 1, rowH: 240, barH: 90, items: [
        { label: 'só a satisfação com a vida', value: '−0,80', at: w('0,80') - 0.7, labelAt: w('Sozinha') - 0.2 },  // R7
        { label: 'contando os sentimentos na escola', value: '−0,59', at: w('cai') - 0.2, labelAt: w('Quando') - 0.2 } ] },  // R8
      ...caps(),
      { type: 'source', top: true, text: SRC + ' · efeito sobre os sintomas, coeficientes padronizados', at: 0.4 },
    ] });
  }

  // 5b. About a quarter goes through the feelings at school; the rest stays with life as a whole
  { const { w, caps, duration } = shot('s05-quarter');
    S.push({ id: 's05-quarter', name: 'ring: cerca de ¼', duration, layers: [
      { type: 'donut', box: [X, 420, 580], fraction: 0.25, value: '¼', size: 220, color: 'highlight', track: 'accent2', trackAlpha: 1,    // R14
        at: w('quarto') - 0.7, dur: 1.0 },
      { type: 'text', text: 'sentimentos\nna escola', font: 'hand', size: 46, box: [720, 420, 250], at: w('sentimentos') - 0.2 },
      { type: 'text', text: 'o resto: a vida como um todo', font: 'hand', size: 54, align: 'center',         // E2
        box: [X, 1060, WIDE], at: w('outros') - 0.1, color: 'accent2' },
      { type: 'text', text: 'família · amizades · lazer', size: 46, align: 'center', color: 'muted',          // E2
        box: [X, 1150, WIDE], at: w('família') - 0.2 },
      ...caps(1190, ['quarto']),
      { type: 'source', top: true, text: SRC + ' · cerca de ¼ do efeito', at: 0.4 },
    ] });
  }

  // 6. Back to the words of the hook: which feelings weighed on which side; not opposites
  { const { w, caps, duration } = shot('s06-words');
    S.push({ id: 's06-words', name: 'the words again', duration, layers: [
      { type: 'title', text: 'sintomas', box: [X, 400, WIDE], size: 96, at: w('sintomas') - 0.2, mark: ['sintomas'] },
      { type: 'chips', box: [X, 530, WIDE], color: 'negative', size: 56, items: [                                // R9, I10
        { text: 'ansioso', at: w('ansioso') }, { text: 'cansado', at: w('cansado') }] },
      { type: 'title', text: 'saúde mental', box: [X, 700, WIDE], size: 96, at: w('saúde') - 0.2, mark: ['mental'] },
      { type: 'chips', box: [X, 830, WIDE], color: 'positive', size: 56, items: [                                // R12, I9
        { text: 'motivado', at: w('motivado') }, { text: 'compreendido', at: w('compreendido') }] },
      { type: 'card', box: [X, 1010, WIDE], tilt: 0, color: 'surfaceDark', at: w('opostas') - 0.3,                   // X1
        title: 'não são opostos', titleSize: 56, body: 'dá pra se sentir motivado e cansado ao mesmo tempo', bodySize: 44,
        bodyAt: w('motivado', 1) - 0.2, per: 0.12 },
      ...caps(),
      { type: 'source', top: true, text: SRC, at: 0.4 },
    ] });
  }

  // 7a. The cautions
  { const { w, caps, duration } = shot('s07-cautions');
    S.push({ id: 's07-cautions', name: 'cautions', duration, layers: [
      { type: 'title', text: 'Os cuidados', box: [X, 400, WIDE], size: 92, at: 0.1, mark: ['cuidados'] },
      { type: 'stack', box: [X + 30, 560, WIDE - 30], gap: 24, items: [
        { n: 1, body: 'uma escola', bodySize: 46, nColor: 'accent2', at: w('única') - 0.2 },                     // A10
        { n: 2, body: 'um momento', bodySize: 46, nColor: 'accent2', at: w('momento') - 0.2 },                   // A8
        { n: 3, body: 'autorrelato', bodySize: 46, nColor: 'accent2', at: w('questionários') - 0.1 },            // L3
        { n: 4, body: 'mede sintomas, não diagnóstico', bodySize: 46, nColor: 'accent2', at: w('diagnóstico') - 0.5 } ] },   // L9
      { type: 'card', box: [X, 1180, WIDE], title: 'associação, não causa', titleSize: 64, color: 'surfaceDark', tilt: 0,
        at: w('associações') - 0.2 },
      ...caps(),
      { type: 'source', top: true, text: SRC, at: 0.4 },
    ] });
  }

  // 7b. Tiredness has other explanations too
  { const { w, caps, duration } = shot('s07-tired');
    S.push({ id: 's07-tired', name: 'tiredness: other explanations', duration, layers: [
      { type: 'title', text: 'E o cansaço?', box: [X, 400, WIDE], size: 92, at: 0.1, mark: ['cansaço?'] },
      { type: 'text', text: 'outras explicações, segundo os autores', font: 'hand', size: 52, box: [X + 8, 530, WIDE],
        at: w('explicações') - 0.4, color: 'muted' },
      { type: 'stack', box: [X + 30, 660, WIDE - 30], gap: 48, items: [
        { n: 1, body: 'cansaço é comum na adolescência', bodySize: 48, nColor: 'accent2', at: w('comum') - 0.3 },     // L6
        { n: 2, body: 'muitos alunos faziam um longo trajeto até a escola', bodySize: 48, nColor: 'accent2', at: w('trajeto') - 0.6 } ] },  // L6
      ...caps(),
      { type: 'source', top: true, text: SRC, at: 0.4 },
    ] });
  }

  // 8. Back to Bia: the turn to bright, her smile, the question beyond grades
  { const { w, caps, duration } = shot('s08-bia');
    const turn = w('pergunta');
    S.push({ id: 's08-bia', name: 'Bia: the question', duration,
      mood: [[0, 'low'], [turn, 'low'], [turn + 1.6, 'bright']], layers: [
      bia({ expr: [[0, 'tired'], [w('como', 1), 'smile']], blinks: [1.0, w('como', 1) + 1.2], taps: [[0, turn]] }),
      { type: 'chip', text: 'como estão as notas?', box: [X, 430], color: 'surface', size: 52, at: w('como') - 0.2,
        out: w('É') - 0.3 },
      { type: 'card', box: [X, 430, WIDE], title: 'Como você se sente na escola?', titleSize: 88, color: 'highlight',
        tilt: 0, at: w('como', 1) - 0.3, per: (w('escola') - w('como', 1)) / 5 },
      ...caps(1250),
    ] });
  }

  // 9. What the study suggests (bright)
  { const { w, caps, duration } = shot('s09-suggests');
    S.push({ id: 's09-suggests', name: 'what the study suggests', duration, mood: 'bright', layers: [
      { type: 'title', text: 'O estudo sugere', box: [X, 400, WIDE], size: 88, at: 0.1, mark: ['sugere'] },
      { type: 'text', text: 'a escola como lugar de prevenção', font: 'hand', size: 50, box: [X + 8, 545, WIDE],   // X7
        at: w('prevenir') - 0.4 },
      { type: 'stack', box: [X + 30, 660, WIDE - 30], gap: 32, items: [
        { n: 1, body: 'fortalecer os vínculos entre colegas e com professores', bodySize: 46, nColor: 'accent2', at: w('fortalecendo') - 0.2 },   // X4
        { n: 2, body: 'ajudar o aluno a se sentir capaz e motivado', bodySize: 46, nColor: 'accent2', at: w('ajudando') - 0.2 },  // X3
        { n: 3, body: 'olhar os dois lados: o que vai bem e o que vai mal', bodySize: 46, nColor: 'accent2', at: w('olhando') - 0.2 } ] },  // X1
      ...caps(),
      { type: 'source', top: true, text: SRC, at: 0.4 },
    ] });
  }

  // 10. Close: school, family and the young person; the question again; CVV; credit
  { const { w, caps, duration } = shot('s10-close');
    S.push({ id: 's10-close', name: 'close: CVV + credit', duration, mood: 'bright', layers: [
      bia({ expr: [[0, 'smile']], blinks: [1.6, 7.2, w('e', 1) + 1.2, duration - 1.2] }),
      { type: 'chips', box: [X, 430, WIDE], color: 'surface', size: 54, out: w('faça') - 0.4, items: [
        { text: 'escola', at: w('Escola') }, { text: 'família', at: w('família') }, { text: 'o próprio jovem', at: w('jovem') - 0.2 }] },
      { type: 'card', box: [X, 430, WIDE], title: 'Como você se sente na escola?', titleSize: 88, color: 'highlight',
        tilt: 0, at: w('como') - 0.3, per: (w('escola', 1) - w('como')) / 5, out: w('e', 1) - 0.35 },
      { type: 'card', box: [X, 430, WIDE], title: 'Precisa conversar?', titleSize: 72, tilt: 0, color: 'surfaceDark',
        body: 'CVV · ligue 188', bodySize: 60, bodyWeight: 900, meta: 'gratuito, 24 h', at: w('e', 1) },                 // H1
      { type: 'card', box: [X, 780, WIDE], body: 'Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi',
        meta: 'narração: voz do autor gerada por IA', bodySize: 40, tilt: 0, at: w('188') + 0.6 },
      ...caps(1250),
    ] });
  }
  // low (cream paper) for the problem, the turn to bright on Bia's smile (s08), bright to the end: Mikael went back
  // to this tone after trying bright everywhere, a stronger palette and a kraft page
  return S.map((sc) => ({ center: true, ...sc }));
};
