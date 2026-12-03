/* Cover (thumbnail) drafts for video 01: a still, 1080 x 1920. Title and theme line sit inside the 3:4 centre crop
 * the Instagram grid shows (y 240..1680) and inside the reel safe zone. Bia comes from the rig, tired, eyes open.
 * Numbers: 428 (A1). Two title options for Mikael to choose from. */
window.SCREENS = () => {
  const X = 72, WIDE = 864;
  const rig = { type: 'rig', src: '/projects/01-metapsi-bia/art/rig', push: [1.1, 1.1], origin: [540, 0], expr: [[0, 'tired']] };
  const theme = 'O que o aluno sente na escola e os sintomas de depressão na adolescência';
  const meta = 'estudo brasileiro com 428 adolescentes · Paidéia (2022)';   // A1
  const stamp = { type: 'stamp', text: 'caso ilustrativo', box: [690, 1110], size: 40, at: 0 };
  const card = (title) => ({ type: 'card', box: [X, 380, WIDE], title, titleSize: 112, body: theme, meta, at: 0, tilt: 0 });
  return [
    { id: 'cover-a', name: 'cover: É só fase?', duration: 1, layers: [rig, card('É só fase?'), stamp] },
    { id: 'cover-b', name: 'cover: Boa aluna. E exausta.', duration: 1, layers: [rig, card('Boa aluna.\nE exausta.'), stamp] },
  ];
};
