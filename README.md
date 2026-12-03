# code-to-video

A personal learning lab on AI-assisted video production where **every pixel and every sound is code**: illustrations are painted by Python scripts (numpy + Pillow), animation is HTML/JS rendered frame by frame, and narration is TTS. No image or video generators.

The repo is meant to show the *process*, not only the final MP4: decisions, tools tried, what broke and why, style comparisons, before/after.

🚧 Work in progress. The video, GIFs and "what I learned" land here when project 01 is done.

## Projects

| # | Project | Status |
|---|---|---|
| 01 | [METAPsi · Bia](projects/01-metapsi-bia/): a ~3-min vertical (9:16) science explainer, in Brazilian Portuguese, about Dias-Viana & Noronha (2022), *life satisfaction, affects at school and depressive symptoms among adolescents* | look-dev |

## Reproduce

```bash
tools/install_skills.sh     # installs the third-party skills at pinned commits
```

## Layout

- `docs/journal.md`: learning journal, one entry per session
- `docs/decisions/`: short ADRs
- `docs/credits.md`: libraries, licenses and the cited paper
- `projects/01-metapsi-bia/`: brief, script, facts (with page numbers), art, motion and audio for the first video
- `tools/`: reusable scripts
- `sources/`: the paper's PDF

## Language policy

Docs and code are in English. Anything that ends up on screen or in the voice-over stays in the video's language (Brazilian Portuguese). See [ADR 0002](docs/decisions/0002-language-policy.md).
