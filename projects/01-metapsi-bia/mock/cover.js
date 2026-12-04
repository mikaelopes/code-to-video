/* Cover (thumbnail) drafts for video 01: a still, 1080 x 1920. Title and theme line sit inside the 3:4 centre crop
 * the Instagram grid shows (y 240..1680) and inside the reel safe zone. Bia comes from the rig, tired, eyes open.
 * Numbers: 428 (A1). Title chosen by Prof. Lucas: "Como você se sente na escola?" (option A, see docs/journal.md).
 * The card starts at y 390, below Instagram's top fifth (y < 384), where the account name sits. */
window.SCREENS = () => {
  const X = 120, WIDE = 840;
  const rig = { type: 'rig', src: '/projects/01-metapsi-bia/art/rig', push: [1.3, 1.3], origin: [540, 0], expr: [[0, 'tired']] };
  const theme = 'Sentimentos na escola e sintomas de depressão\u00a0na\u00a0adolescência';   // the title already asks how one feels, so the theme line names the topic; "depressão na adolescência" stays on one line
  const source = 'Estudo brasileiro com 428 adolescentes\nPaidéia (2022)';   // A1
  const stamp = { type: 'stamp', text: 'caso ilustrativo', box: [690, 1110], size: 40, at: 0 };
  const card = (title) => ({ type: 'card', box: [X, 390, WIDE], title, titleSize: 88, color: 'highlight', body: theme, bodySize: 42, at: 0, tilt: 0 });
  // the source sits in its own, more see-through box under the title card (Mikael)
  const src = { type: 'card', box: [X, 0, 620], body: source, bodySize: 36, bodyWeight: 700, alpha: 0.94, at: 0, tilt: 0, id: 'cover-source' };
  return [
    { id: 'cover', name: 'cover: Como você se sente na escola?', duration: 1, layers: [rig,
      { type: 'stack', box: [X, 390, WIDE], gap: 20, at: 0, items: [card('Como você se sente na escola?'), src] }, stamp] },
  ];
};
