/* Mood demo (simulation before approval): the problem part ends, the story turns to what helps.
 * 0–4.6 s: Bia's room, art and palette shift from low to bright; 4.6 s on: the "what the school can do" screen,
 * already bright. On-screen text in pt-BR; no numbers. */
window.SCREENS = () => {
  const R = '/projects/01-metapsi-bia/art/lookdev/renders/';
  const X = 72, WIDE = 864;
  return [
    { id: 'mood-demo', name: 'low → bright', duration: 10, mood: [[0, 'low'], [2.2, 'low'], [4.0, 'bright']],
      background: { photo: R + 'grainbook_v6.jpg', photoBright: R + 'grainbook_v7_bright.jpg', photoOut: 4.6 },
      layers: [
        { type: 'caption', style: 'card', y: 1250, out: 4.4, keywords: ['solução.'],
          words: [{ w: 'Mas', t: 0.4 }, { w: 'a', t: 0.65 }, { w: 'escola', t: 0.8 }, { w: 'também', t: 1.2 },
                  { w: 'pode', t: 1.6 }, { w: 'ser', t: 1.85 }, { w: 'parte', t: 2.05 }, { w: 'da', t: 2.4 },
                  { w: 'solução.', t: 2.55 }] },
        { type: 'title', text: 'O que a escola\npode fazer', box: [X, 390, WIDE], size: 88, at: 4.9, mark: ['fazer'] },
        { type: 'stack', box: [X + 30, 610, WIDE - 30], gap: 36, at: 5.6, per: 0.45, items: [
          { n: 1, body: 'Fortalecer a sensação de ser capaz, motivado e de pertencer' },                  // X3
          { n: 2, body: 'Cuidar dos vínculos entre colegas e com professores', nColor: 'accent2' },        // X4
          { n: 3, body: 'Olhar para o contexto da escola, não só para o aluno', nColor: 'highlight' },     // X5
        ] },
        { type: 'source', text: 'Fonte: Dias-Viana & Noronha (2022), Paidéia', at: 7.2 },
      ] },
  ];
};
