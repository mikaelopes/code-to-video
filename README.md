# code-to-video

A personal learning lab on AI-assisted video production where **every pixel and every sound is code**: illustrations are painted by Python scripts (numpy + Pillow), animation is HTML/JS rendered frame by frame, and narration is TTS. No image or video generators.

The repo is meant to show the *process*, not only the final MP4: decisions, tools tried, what broke and why, style comparisons, before/after.

🚧 Work in progress. The video, GIFs and "what I learned" land here when project 01 is done.

## Projects

| # | Project | Status |
|---|---|---|
| 01 | [METAPsi · Bia](projects/01-metapsi-bia/): a ~3-min vertical (9:16) science explainer, in Brazilian Portuguese, about Dias-Viana & Noronha (2022), *life satisfaction, affects at school and depressive symptoms among adolescents* | final cut rendered (1.2x, captioned, palette Quadro e giz) · pipeline with agents in design |

## Reusable screen kit

Every video shares one base: painted UI textures that match the art, deterministic HTML components (`window.seek(t)`),
two GrainBook palettes (warm, and quadro used by video 01) with a *low → bright* mood, and an automatic accessibility gate (contrast on real pixels,
collisions, type size, reel safe zone). See [docs/kit.md](docs/kit.md).

![mock screens, warm palette](docs/img/kit/grainbook-warm.jpg)

## Reproduce

```bash
tools/install_skills.sh     # installs the third-party skills at pinned commits
```

```bash
tools/check_kit.sh          # renders every mock screen in every theme and runs the accessibility audit
```

## Layout

- `GLOSSARY.md`: the words agents and people use for the videos
- `docs/pipeline/`: the agent pipeline's spec and build tickets
- `pipeline/`: the nine stages and the project templates (`tools/new_project.py` scaffolds a video)
- `docs/journal.md`: learning journal, one entry per session
- `docs/decisions/`: short ADRs
- `docs/credits.md`: libraries, fonts, licenses and the cited paper
- `docs/styles.md`: look-dev comparison (GrainBook vs BlueBook)
- `docs/kit.md`: the reusable screen kit
- `kit/`: themes, painted UI assets, components, fonts, preview
- `projects/01-metapsi-bia/`: brief, script, facts (with page numbers), art, motion and audio for the first video
- `tools/`: reusable scripts (skills install, snapshots, audit, contact sheets)
- `sources/`: the paper's PDF

## Language policy

Docs and code are in English. Anything that ends up on screen or in the voice-over stays in the video's language (Brazilian Portuguese). See [ADR 0002](docs/decisions/0002-language-policy.md).
