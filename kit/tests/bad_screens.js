/* Known-bad screens: each one breaks exactly one audit rule. tools/check_kit.sh expects the audit to flag
 * every rule listed in EXPECT; if it stops flagging one, the audit itself is broken. */
window.SCREENS = () => [
  { id: 'bad-contrast', duration: 1, layers: [
    { type: 'text', text: 'texto quase invisível', color: '#e9d8b8', size: 48, box: [72, 600, 800] } ] },
  { id: 'bad-collision', duration: 1, layers: [
    { type: 'card', box: [72, 600, 800], title: 'card', body: 'um card qualquer' },
    { type: 'text', text: 'texto por cima do card', size: 48, box: [100, 640, 800] } ] },
  { id: 'bad-size', duration: 1, layers: [
    { type: 'text', text: 'letra pequena demais', size: 22, box: [72, 600, 800] } ] },
  { id: 'bad-safe', duration: 1, layers: [
    { type: 'text', text: 'fora da área segura', size: 48, box: [72, 1500, 800] } ] },
  { id: 'bad-face', duration: 1, layers: [            // a card over the character's face (the rig's guard zone)
    { type: 'rig', src: '/projects/01-metapsi-bia/art/rig', push: [1, 1] },
    { type: 'card', box: [300, 820, 480], body: 'cobre o rosto' } ] },
];
