# Styles: look-dev comparison

Same brief, same composition, same geometry (Bia, 15, fictional, tired at her desk, 1080 × 1920), painted in two
styles of [claude-drawing-skill](https://github.com/cloveric/claude-drawing-skill). Scripts are in
`projects/01-metapsi-bia/art/lookdev/`; every round is kept in `renders/`.

![GrainBook v6 vs BlueBook v4 (low) vs BlueBook v5 (bright)](img/lookdev/styles.jpg)

| | GrainBook | BlueBook |
|---|---|---|
| Look | mid-century picture book: big flat shapes, dry chalky brush, warm paper | crayon blocks of three blues, ink line, one coral accent |
| Rounds | 6 (v1 → v6) | 4 (v1 → v4) + a bright-mood variant (v5) |
| Render time | ~10 s | ~7 s |
| Bia's colours | free palette: coral shirt, brown hair, jeans | brown hair is outside the palette (uses the style's `freckle` brown) |
| Reads as | warm, school, friendly | quiet, melancholic: "snow blue" |
| Decision | **chosen** as the base for this and future videos | dropped (kept here as a record) |

## Why GrainBook

Mikael's review of BlueBook: the blue was "muito depressivo". He proposed a palette that brightens when the story turns to
improvement, which became the kit's *mood* system ([kit](kit.md#moods)). After that he chose to drop BlueBook and keep only
the GrainBook character as the base. Reasons in [ADR 0003](decisions/0003-reusable-screen-kit.md).

## GrainBook: before and after (v1 → v4)

![face v1 vs v4](img/lookdev/grainbook_face_v1_v4.jpg)

v1's flat lids and forward look read as *suspicious*; v4's heavy drooping lids, eyes down and raised inner brows read as
*tired*. Full round-by-round table in the [journal](journal.md).

## BlueBook rounds (record)

| Round | Problem | Fix |
|---|---|---|
| v1 → v2 | back hair filled under the chin like a beard; chair and desk ink lines crossed over Bia | back hair only at the sides below the ears; furniture ink clipped by Bia's mask (`clip=`) |
| v2 → v3 | torso outlines showed as seams inside the sleeves; shoulder shading hatched over the arms | outlines and hatching clipped to the shirt minus sleeves/forearms |
| v3 → v4 | coral shirt and hair painted *over* the powder-blue block turned muddy and purple | paper reserved (`avoid`) under every warm accent, as the style's checklist says |
| v4 → v5 | "too depressing" (Mikael) | `--mood bright`: butter wall, saturated blue wainscot, sun in the window, green tree |
