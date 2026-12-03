/* Video 01, 90-second cut (script_90s.md): one kit screen per shot, timed to the narration.
 * Voice: ElevenLabs "Lucas" (the author's cloned voice), audio/v90/lucas_v3.mp3. Word times come from
 * motion/timing_90s.json (tools/timing.py), so every entrance lands on the word the voice says; `w('428')` is the
 * time of that word inside the shot. Every number comes from ../facts.md (IDs in comments), written as its
 * "On screen (pt-BR)" column. Layout: content in y 390..1150, captions from 1190 (1250 over Bia), source at 1412.
 */
window.SCREENS = () => {
  const x = new XMLHttpRequest(); x.open('GET', '/projects/01-metapsi-bia/motion/timing_90s.json', false); x.send();
  const T = JSON.parse(x.responseText);
  const X = 72, WIDE = 864;
  const SRC = 'Fonte: Dias-Viana & Noronha (2022), Paidéia';
  const RIG = '/projects/01-metapsi-bia/art/rig';
  const clean = (s) => s.toLowerCase().replace(/[.,!?:;'"]/g, '');
  const shot = (id) => {
    const s = T.shots.find((o) => o.id === id);
    const w = (word, nth = 0) => {
      const hit = s.words.filter((o) => clean(o.w) === clean(word))[nth];
      if (!hit) throw new Error(`${id}: no word "${word}"`);
      return hit.t;
    };
    // burned captions, one chunk at a time, word by word with the voice
    const caps = (y = 1190, keywords = []) => s.captions.map((c) => ({ type: 'caption', style: 'card', y, keywords,
      words: c.words, ...(c.out != null ? { out: c.out } : {}) }));
    return { s, w, caps, duration: s.duration };
  };
  const theme = 'Sentimentos na escola e sintomas de depressão na adolescência';   // same as the cover
  const screens = [];

  // 1. Hook: the two lists of feelings on the voice, then the cover's own composition (title, theme line, Bia)
  { const { w, duration } = shot('s01-hook');
    const off = w('Isso') - 0.45;
    screens.push({ id: 's01-hook', name: 'hook + title', duration, layers: [
      // two lists of the scale's words (I9 positive, I10 negative), big, one word on each word of the voice
      { type: 'title', text: 'Capaz?\nMotivado?\nCompreendido?', box: [X, 420, WIDE], size: 100, color: 'positive',   // I9
        at: w('Capaz') - 0.05, per: (w('compreendido') - w('Capaz')) / 2, out: off },
      { type: 'text', text: 'ou', font: 'hand', size: 70, align: 'center', box: [X, 745, WIDE], at: w('Ou') - 0.05, color: 'muted', out: off },
      { type: 'title', text: 'Tenso?\nAnsioso?\nCansado?', box: [X, 845, WIDE], size: 100, color: 'negative', align: 'right',  // I10
        at: w('tenso') - 0.05, per: (w('cansado') - w('tenso')) / 2, out: off },
      { type: 'rig', src: RIG, in: off + 0.1, push: [1.3, 1.32], origin: [540, 0], expr: [[0, 'tired']], blinks: [7.6] },
      { type: 'stack', box: [X, 390, WIDE], gap: 20, items: [
        { type: 'card', title: 'Como você se sente na escola?', titleSize: 88, color: 'highlight', tilt: 0,
          at: off + 0.2, per: 0.12, body: theme, bodySize: 42, bodyAt: w('sintomas') - 0.2 },
        { type: 'card', box: [X, 0, 620], body: 'Estudo brasileiro com 428 adolescentes\nPaidéia (2022)',   // A1
          bodySize: 36, bodyWeight: 700, alpha: 0.94, tilt: 0, at: w('depressão') - 0.1 } ] },
      { type: 'stamp', text: 'caso ilustrativo', box: [690, 1110], size: 40, at: w('depressão') + 0.2 },
    ] });
  }

  // 2. Who took part
  { const { w, caps, duration } = shot('s02-sample');
    screens.push({ id: 's02-sample', name: 'counter: who took part', duration, layers: [
      { type: 'chip', text: 'quem participou', box: [X, 400], at: 0.1, color: 'accent2' },
      { type: 'counter', value: '428', label: 'estudantes', box: [X, 480, WIDE], at: w('428') - 0.5, dur: 1.2 },   // A1
      { type: 'card', box: [X, 860, WIDE], title: '12 a 19 anos', titleSize: 56, tilt: 0, at: w('12') - 0.2,   // A2
        body: 'escola pública estadual · Fortaleza (CE)', bodySize: 42, meta: 'uma escola, entre as 5 melhores do Ceará' },   // A5, A10
      ...caps(),
      { type: 'source', text: SRC, at: 0.4 },
    ] });
  }

  // 3. What they answered: the three measures
  { const { w, caps, duration } = shot('s03-measures');
    screens.push({ id: 's03-measures', name: 'three measures', duration, layers: [
      { type: 'chip', text: 'o que eles responderam', box: [X, 400], at: 0.1, color: 'accent2' },
      { type: 'stack', box: [X + 30, 520, WIDE - 30], gap: 30, items: [
        { n: 1, body: 'como se sentem na escola', meta: 'EBESE · afetos na escola', at: w('sentem') - 0.3 },                    // I6
        { n: 2, body: 'satisfação com a vida', meta: 'EGSV-A', nColor: 'accent2', at: w('satisfação') - 0.3 },               // I1
        { n: 3, body: 'sintomas de depressão', meta: 'EBADEP-IJ', nColor: 'highlight', at: w('sintomas') - 0.3 } ] },        // I3
      ...caps(),
      { type: 'source', text: SRC, at: 0.4 },
    ] });
  }

  // 4. Bia, the illustrative case: grades fine, the scale says otherwise; two guesses; many origins
  { const { w, caps, duration } = shot('s04-bia');
    const scaleOut = w('Coisa') - 0.35, bubbleOut = w('Pode') - 0.35;
    screens.push({ id: 's04-bia', name: 'Bia: the scale', duration, layers: [
      { type: 'rig', src: RIG, push: [1.15, 1.2], origin: [540, 0], expr: [[0, 'tired']],
        blinks: [1.4, 5.2, 9.6, 13.1], taps: [[w('Mas'), w('Coisa')]] },
      { type: 'stamp', text: 'caso ilustrativo', box: [X, 400], size: 44, at: w('Bia') },
      { type: 'chips', box: [X, 540, WIDE], color: 'surface', size: 52, out: w('Mas') - 0.35, items: [
        { text: 'boas notas', at: w('Boas') }, { text: 'nunca falta', at: w('nunca') }] },
      { type: 'scale', box: [X, 500, WIDE], ends: ['nunca', 'sempre'], at: w('escala') - 0.2, out: scaleOut,   // I7
        items: [{ text: 'cansada', mark: 5, at: w('cansada') }, { text: 'tensa', mark: 5, at: w('tensa') },
                { text: 'irritada', mark: 5, at: w('irritada') }] },
      { type: 'bubble', text: 'coisa da idade?', box: [X, 520, 500], at: w('Coisa'), tail: 'left', out: bubbleOut },
      { type: 'bubble', text: 'algo de casa?', box: [470, 700, 440], at: w('Algo'), tail: 'right', out: bubbleOut },
      { type: 'chip', text: 'várias origens', box: [X, 510], color: 'highlight', size: 46, at: w('Pode') - 0.1 },  // E1
      { type: 'chips', box: [X, 620, WIDE], color: 'surface', size: 50, at: w('Pode') + 0.2, per: 0.18,                // E1
        items: ['corpo', 'jeito de ser', 'família', 'escola'] },
      ...caps(1250),
    ] });
  }

  // 5. The finding: the effect of life satisfaction on symptoms, alone and with the feelings at school
  { const { w, caps, duration } = shot('s05-effect');
    screens.push({ id: 's05-effect', name: 'bars: −0,80 → −0,59', duration, layers: [
      { type: 'title', text: 'O resultado', box: [X, 400, WIDE], size: 92, at: 0.1, mark: ['resultado'] },
      { type: 'text', text: 'efeito da satisfação com a vida sobre os sintomas', size: 40, box: [X, 530, WIDE],
        at: w('efeito') - 0.4, color: 'muted' },
      { type: 'bars', box: [X, 660, WIDE], max: 1, rowH: 250, barH: 90, items: [
        { label: 'sozinha', value: '−0,80', at: w('0,80') - 0.7 },                                         // R7
        { label: 'contando os sentimentos na escola', value: '−0,59', at: w('cai') - 0.2, labelAt: w('escola') - 0.6 } ] },  // R8
      ...caps(),
      { type: 'source', text: SRC + ' · coeficientes padronizados', at: 0.4 },
    ] });
  }

  // 6. About a quarter goes through school; the rest through life as a whole
  { const { w, caps, duration } = shot('s06-quarter');
    screens.push({ id: 's06-quarter', name: 'ring: cerca de ¼', duration, layers: [
      { type: 'donut', box: [300, 420, 480], fraction: 0.25, value: '¼', size: 190, color: 'highlight',    // R14
        at: w('quarto') - 0.7, dur: 1.0 },
      { type: 'text', text: 'escola', font: 'hand', size: 60, box: [790, 470, 160], at: w('escola') - 0.2 },
      { type: 'text', text: 'o resto: a vida como um todo', font: 'hand', size: 54, align: 'center',         // E2
        box: [X, 950, WIDE], at: w('resto') - 0.1 },
      { type: 'text', text: 'família · amizades · lazer · escola', size: 38, align: 'center', color: 'muted',  // E2
        box: [X, 1030, WIDE], at: w('todo') - 0.3 },
      ...caps(1190, ['¼']),
      { type: 'source', text: SRC + ' · cerca de ¼ do efeito', at: 0.4 },
    ] });
  }

  // 7. Back to the words of the hook: which feelings weighed on which side
  { const { w, duration } = shot('s07-words');
    screens.push({ id: 's07-words', name: 'the words again', duration, layers: [
      { type: 'title', text: 'sintomas', box: [X, 410, WIDE], size: 84, at: w('sintomas') - 0.2, mark: ['sintomas'] },
      { type: 'chips', box: [X, 540, WIDE], color: 'negative', size: 56, items: [                               // R9, I10
        { text: 'tenso', at: w('tenso') }, { text: 'ansioso', at: w('ansioso') }, { text: 'cansado', at: w('cansado') }] },
      { type: 'title', text: 'saúde mental', box: [X, 780, WIDE], size: 84, at: w('saúde') - 0.2, mark: ['mental'] },
      { type: 'chips', box: [X, 910, WIDE], color: 'positive', size: 56, items: [                               // R12, I9
        { text: 'capaz', at: w('capaz') }, { text: 'motivado', at: w('motivado') }, { text: 'compreendido', at: w('compreendido') }] },
      { type: 'text', text: 'pesaram mais', font: 'hand', size: 48, box: [X + 8, 680, WIDE], at: w('pesaram'), color: 'muted' },
      { type: 'source', text: SRC, at: 0.4 },
    ] });
  }

  // 8. Cautions
  { const { w, caps, duration } = shot('s08-cautions');
    screens.push({ id: 's08-cautions', name: 'cautions', duration, layers: [
      { type: 'title', text: 'Um cuidado', box: [X, 400, WIDE], size: 92, at: 0.1, mark: ['cuidado'] },
      { type: 'chips', box: [X, 560, WIDE], color: 'surface', size: 50, items: [
        { text: 'uma escola', at: w('escola') - 0.3 },                                      // A10
        { text: 'um momento', at: w('momento') - 0.3 },                                     // A8
        { text: 'autorrelato', at: w('autorrelato') - 0.3 } ] },                            // L3
      { type: 'card', box: [X, 820, WIDE], title: 'associação, não causa', titleSize: 64, color: 'accent2', tilt: 0,
        at: w('associação') - 0.2 },
      ...caps(),
      { type: 'source', text: SRC, at: 0.4 },
    ] });
  }

  // 9. Close: the turn to bright, Bia's smile, the question beyond grades, CVV, credit
  { const { w, caps, duration } = shot('s09-close');
    const turn = w('além');
    screens.push({ id: 's09-close', name: 'close: the question + CVV', duration,
      mood: [[0, 'low'], [turn, 'low'], [turn + 1.6, 'bright']], layers: [
      { type: 'rig', src: RIG, push: [1.15, 1.2], origin: [540, 0], expr: [[0, 'tired'], [w('Como'), 'smile']],
        blinks: [0.9, w('Como') + 1.3, w('E') + 1.2, duration - 1.5], taps: [[0, turn]] },
      { type: 'chip', text: 'como estão as notas?', box: [X, 420], color: 'surface', size: 52, at: w('notas') - 0.6,
        out: w('Como') - 0.4 },
      { type: 'card', box: [X, 420, WIDE], title: 'Como você se sente na escola?', titleSize: 88, color: 'highlight',
        tilt: 0, at: w('Como') - 0.3, per: (w('escola') - w('Como')) / 5, out: w('E') - 0.35 },
      { type: 'card', box: [X, 420, WIDE], title: 'Precisa conversar?', titleSize: 80, tilt: 0,
        body: 'CVV · ligue 188 · gratuito, 24 h', at: w('E') },                                              // H1
      { type: 'card', box: [X, 760, WIDE], body: 'Prof. Dr. João Lucas Dias Viana · Laboratório METAPsi',
        meta: 'narração: voz do autor gerada por IA', bodySize: 36, alpha: 0.94, tilt: 0, at: w('188') + 0.6 },
      ...caps(1250),
    ] });
  }
  return screens;
};
