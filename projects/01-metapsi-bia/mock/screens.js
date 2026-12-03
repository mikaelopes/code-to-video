/* Mock screens for video 01 (METAPsi · Bia), used to choose the palette and the screen patterns.
 * Only data: layout, on-screen text (pt-BR) and values. Every number comes from ../facts.md (IDs in comments),
 * written exactly as its "On screen (pt-BR)" column. Components live in kit/components/kit.js.
 * Frame 1080 x 1920; text kept inside the reel safe zone (y 360..1420, x < 960).
 */
window.SCREENS = (theme) => {
  const ART = '/projects/01-metapsi-bia/art/lookdev/renders/grainbook_v6.jpg';
  const SRC = 'Fonte: Dias-Viana & Noronha (2022), Paidéia';
  const X = 120, WIDE = 840;          // content column: x 120..960 (K.reel.safe)
  return [
    { id: 's01', name: 'hook', duration: 4.5, layers: [
      { type: 'chip', text: 'pesquisa brasileira', box: [X, 400], at: 0.1, color: 'accent' },
      { type: 'title', text: 'Como você se\nsente na escola\npesa na sua\nsaúde mental?', box: [X, 520, WIDE], size: 108,
        at: 0.35, per: 0.1, mark: ['escola'] },
      { type: 'caption', text: 'Como você se sente na escola pesa na sua saúde mental?', at: 0.4, wps: 3.2, y: 1250,
        keywords: ['escola'] },
    ] },

    { id: 's02', name: 'case + character', duration: 4.5, background: { photo: ART }, layers: [
      { type: 'stamp', text: 'caso ilustrativo', box: [X, 380], at: 0.3, size: 52 },
      { type: 'bubble', text: 'tô tão cansada…', box: [560, 620, 380], at: 0.9, tail: 'left', size: 60 },
      { type: 'chips', items: ['tensa', 'ansiosa', { text: 'cansada', color: 'accent' }], box: [X, 1120, WIDE],   // I10
        at: 1.5, color: 'surface', size: 44 },
      { type: 'caption', text: 'A Bia é uma personagem, mas o que ela sente é comum.', at: 0.5, wps: 3, y: 1270,
        style: 'card', keywords: ['personagem'] },
    ] },

    { id: 's03', name: 'counter (sample)', duration: 3.5, layers: [
      { type: 'chip', text: 'quem participou', box: [X, 400], at: 0.1 },
      { type: 'counter', value: '428', label: 'adolescentes', box: [X, 540, WIDE], at: 0.3, dur: 1.4 },          // A1
      { type: 'card', box: [X, 980, WIDE], title: '12 a 19 anos', body: 'escola pública estadual · Fortaleza (CE)',   // A2, A5
        meta: 'coleta: out/2018 · aplicação coletiva por um psicólogo', at: 1.6 },                                                     // A6, A7
      { type: 'source', text: SRC, at: 2 },
    ] },

    { id: 's04', name: 'instrument cards', duration: 3.5, layers: [
      { type: 'chip', text: 'as três escalas', box: [X, 400], at: 0.1 },
      { type: 'stack', box: [X + 30, 520, WIDE - 30], gap: 40, at: 0.3, items: [
        { n: 1, title: 'EGSV-A', body: 'satisfação com a vida', meta: '10 itens', titleSize: 48 },                                   // I1
        { n: 2, title: 'EBADEP-IJ', body: 'depressão: sintomas × sinais de saúde mental', meta: '27 itens', titleSize: 48, nColor: 'accent2' },  // I3, I4
        { n: 3, title: 'EBESE', body: 'afetos na escola', meta: '10 + 10 itens', titleSize: 48, nColor: 'highlight' },               // I6
      ] },
      { type: 'source', text: SRC, at: 1.2 },
    ] },

    { id: 's05', name: 'item chips', duration: 3.5, layers: [
      { type: 'title', text: 'Afetos na escola', box: [X, 400, WIDE], size: 92, at: 0.1, mark: ['escola'] },
      { type: 'text', text: 'positivos', font: 'hand', size: 60, box: [X, 600, WIDE], at: 0.4, color: 'positive' },
      { type: 'chips', items: ['capaz', 'motivado', 'compreendido'], box: [X, 690, WIDE], at: 0.6, color: 'positive', size: 48 },   // I9
      { type: 'text', text: 'negativos', font: 'hand', size: 60, box: [X, 940, WIDE], at: 1.2, color: 'negative' },
      { type: 'chips', items: ['tenso', 'ansioso', 'cansado'], box: [X, 1030, WIDE], at: 1.4, color: 'negative', size: 48 },   // I10
      { type: 'text', text: 'de 1 (nunca) a 5 (sempre)', size: 42, box: [X, 1200, WIDE], at: 2, color: 'muted' },                  // I7
      { type: 'source', text: SRC, at: 2 },
    ] },

    { id: 's06', name: 'bars + reference line', duration: 4, layers: [
      { type: 'title', text: 'As escalas\nmedem bem?', box: [X, 390, WIDE], size: 88, at: 0.1, mark: ['bem?'] },
      { type: 'text', text: 'precisão (α de Cronbach)', size: 42, box: [X, 590, WIDE], at: 0.3, color: 'muted' },
      { type: 'bars', box: [X, 660, WIDE], max: 1, at: 0.5, stagger: 0.3, rowH: 138, items: [
        { label: 'satisfação com a vida', value: '0,96' },                     // I2
        { label: 'depressão', value: '0,92' },                                 // I5
        { label: 'afetos positivos', value: '0,87' },                          // I8
        { label: 'afetos negativos', value: '0,88' },                          // I8
      ], ref: { value: '0,70', label: 'referência usual' } },                  // Q5 (convention, not the paper)
      { type: 'source', text: SRC + ' · 0,70: convenção', at: 2.5 },
    ] },

    { id: 's07', name: 'diverging bars (correlations)', duration: 5.5, layers: [
      { type: 'title', text: 'O que anda junto', box: [X, 400, WIDE], size: 88, at: 0.1, mark: ['junto'] },
      { type: 'text', text: 'correlação (r), de −1 a +1', size: 42, box: [X, 510, WIDE], at: 0.3, color: 'muted' },
      { type: 'diverging', box: [X, 600, WIDE], at: 0.6, rowH: 175, items: [
        { label: 'satisfação com a vida × sintomas', value: '−0,72' },          // R1
        { label: 'afetos negativos × sintomas', value: '+0,54' },               // R4
        { label: 'afetos positivos × saúde mental', value: '+0,68' },           // R3
      ] },
      { type: 'caption', text: 'Correlação não é causa, mas mostra o que anda junto.', at: 2.2, wps: 3.4, y: 1210, keywords: ['não'] },
      { type: 'source', text: SRC, at: 2 },
    ] },

    { id: 's08', name: 'donut (share explained)', duration: 4, layers: [
      { type: 'title', text: 'Quanto dá pra explicar?', box: [X, 400, WIDE], size: 84, at: 0.1, mark: ['explicar?'] },
      { type: 'donut', box: [270, 640, 540], fraction: 0.65, value: '65%', at: 0.5, dur: 1.6, size: 170 },              // R5
      { type: 'text', text: 'da variação dos sintomas', size: 52, align: 'center', box: [X, 1205, WIDE], at: 1.6 },
      { type: 'text', text: 'R² ajustado = 0,65', size: 42, align: 'center', box: [X, 1280, WIDE], at: 1.9, color: 'muted' },   // R5
      { type: 'source', text: SRC, at: 2 },
    ] },

    { id: 's09', name: 'mediation diagram', duration: 5, layers: [
      { type: 'title', text: 'Parte do efeito\npassa pela escola', box: [X, 390, WIDE], size: 78, at: 0.1, mark: ['escola'] },
      { type: 'diagram', box: [X, 570, WIDE, 700], at: 0.3,
        nodes: {
          ls: { x: 0, y: 470, w: 300, h: 150, text: 'satisfação com a vida', at: 0.4 },
          dep: { x: 564, y: 470, w: 300, h: 150, text: 'sintomas de depressão', at: 0.5 },
          neg: { x: 282, y: 40, w: 300, h: 130, text: 'afetos negativos', at: 1.4, color: 'negative', size: 42 },
        },
        edges: [
          { from: 'ls', to: 'dep', label: '−0,80', label2: '−0,59', at: 0.8, at2: 2.6, lx: 432, ly: 600, size: 80 },   // R7 -> R8
          { from: 'ls', to: 'neg', at: 1.7, bend: 0.0, label: '', size: 40 },
          { from: 'neg', to: 'dep', at: 2.0, label: 'indireto\n−0,17', lx: 730, ly: 100, size: 52, labelColor: 'negative' },  // R9
        ] },
      { type: 'chip', text: 'cerca de ¼ do efeito', box: [X + 230, 1250], at: 3.4, color: 'highlight' },   // R14
      { type: 'source', text: SRC + ' · coeficientes padronizados', at: 3 },
    ] },

    { id: 's10', name: 'numbered cards (bright mood)', duration: 4.5, mood: [[0, 'low'], [1.2, 'bright']], layers: [
      { type: 'title', text: 'O que a escola\npode fazer', box: [X, 390, WIDE], size: 88, at: 0.1, mark: ['fazer'] },
      { type: 'stack', box: [X + 30, 610, WIDE - 30], gap: 36, at: 0.6, items: [
        { n: 1, body: 'Fortalecer a sensação de ser capaz, motivado e de pertencer' },                  // X3
        { n: 2, body: 'Cuidar dos vínculos entre colegas e com professores', nColor: 'accent2' },        // X4
        { n: 3, body: 'Olhar para o contexto da escola, não só para o aluno', nColor: 'highlight' },     // X5
        { type: 'text', text: 'dica de medição (nossa sugestão): aplicar as escalas antes e depois', font: 'hand', size: 46, at: 1.8 },   // X6
      ] },
      { type: 'source', text: SRC, at: 2 },
    ] },

    { id: 's11', name: 'help card (CVV)', duration: 3, mood: 'bright', layers: [
      { type: 'card', box: [X, 560, WIDE], title: 'Precisa conversar?', titleSize: 80,
        body: 'CVV · ligue 188 · ligação gratuita, a qualquer hora · cvv.org.br', at: 0.2, tilt: 0 },
      { type: 'text', text: 'Você não precisa passar por isso sozinho.', size: 48, align: 'center', box: [X, 1000, WIDE], at: 0.8 },
    ] },
  ];
};
