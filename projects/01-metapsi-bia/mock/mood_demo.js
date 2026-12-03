/* Mood demo (simulation before approval): the problem part ends, the story turns to what helps.
 * 0–6 s: Bia animated (art/rig): tired, blinking, tapping the pen on the desk, bored; the palette turns bright,
 * the tapping stops and she gives a subtle smile. 6 s on: the "what the school can do" screen, already bright.
 * On-screen text in pt-BR; no numbers. */
window.SCREENS = () => {
  const X = 120, WIDE = 840;
  return [
    { id: 'mood-demo', name: 'low → bright', duration: 11.5, mood: [[0, 'low'], [2.6, 'low'], [4.2, 'bright']],
      layers: [
        { type: 'rig', src: '/projects/01-metapsi-bia/art/rig', out: 5.8, push: [1, 1.05],
          expr: [[0, 'tired'], [3.7, 'smile']], blinks: [1.1, 2.9, 4.9], taps: [[0, 2.9]] },
        { type: 'caption', style: 'card', y: 400, out: 5.4, keywords: ['solução.'],
          words: [{ w: 'Mas', t: 0.4 }, { w: 'a', t: 0.65 }, { w: 'escola', t: 0.8 }, { w: 'também', t: 1.2 },
                  { w: 'pode', t: 1.6 }, { w: 'ser', t: 1.85 }, { w: 'parte', t: 2.05 }, { w: 'da', t: 2.4 },
                  { w: 'solução.', t: 2.55 }] },
        { type: 'title', text: 'O que a escola\npode fazer', box: [X, 390, WIDE], size: 88, at: 6.1, mark: ['fazer'] },
        { type: 'stack', box: [X + 30, 610, WIDE - 30], gap: 36, at: 6.8, per: 0.45, items: [
          { n: 1, body: 'Fortalecer a sensação de ser capaz, motivado e de pertencer' },                  // X3
          { n: 2, body: 'Cuidar dos vínculos entre colegas e com professores', nColor: 'accent2' },        // X4
          { n: 3, body: 'Olhar para o contexto da escola, não só para o aluno', nColor: 'highlight' },     // X5
        ] },
        { type: 'source', text: 'Fonte: Dias-Viana & Noronha (2022), Paidéia', at: 8.4 },
      ] },
  ];
};
