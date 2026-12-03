# Credits, licenses and sources

No third-party code is versioned in this repo. Skills live in `.claude/skills/` (git-ignored) and are reinstalled by `tools/install_skills.sh` at the commits below.

## Skills and tools

| What | Source | Commit used | License | How it was installed |
|---|---|---|---|---|
| claude-drawing-skill (Python painting: GrainBook, BlueBook…) | https://github.com/cloveric/claude-drawing-skill | `6af36dc717b63d6ddafb54d2eaa120cacd99ab4d` (2026-11-08) | MIT © 2026 cloveric | `git clone` into `.claude/skills/claude-drawing` (per its README) |
| motion-graphics-skills (brand-intake, motion-brief-writer, vox-explainer, animated-chart, motion-effects, reel-export…) | https://github.com/charlie947/motion-graphics-skills | `229022ebca76972e119e36ada23a1648d51665ab` (2026-10-11) | MIT © 2026 Charlie Hills | `npx skills add charlie947/motion-graphics-skills` (per its README) |
| HyperFrames (skills + HTML → MP4 render CLI) | https://github.com/heygen-com/hyperframes | `15fdd4225cb30f691b3289c6daf729fe6f20f7c6`; CLI 0.10.10 | **Apache-2.0** (not MIT) | `npx skills add heygen-com/hyperframes` (recommended by the motion-graphics-skills README) |
| edge-tts (narration) | https://github.com/rany2/edge-tts | 7.4.2 (PyPI) | LGPL-3.0 (`srt.py` is MIT) | `pip install edge-tts` |
| Playwright + Chromium | preinstalled in the environment | — | Apache-2.0 | — |
| FFmpeg | system (6.1.1) | — | LGPL/GPL | — |

Exact commits for every `npx skills` skill are in `skills-lock.json`.

## Fonts (in `kit/fonts/`, files from Fontsource 5.3.0 via npm)

| Font | Use | License |
|---|---|---|
| Fraunces (700, 900) | display titles, numbers | SIL OFL 1.1 |
| Nunito (400–900) | body, captions | SIL OFL 1.1 |
| Caveat (400, 700) | handwritten notes | SIL OFL 1.1 |
| Noto Sans, Greek subset (400, 700) | fallback for α (no other kit font has Greek) | SIL OFL 1.1 |

OFL fonts may be bundled and redistributed with software; they are not sold on their own.

## Cited paper

Dias-Viana, J. L., & Noronha, A. P. P. (2022). Life satisfaction, affects at school and depressive symptoms among adolescents. *Paidéia (Ribeirão Preto), 32*, e3203. https://doi.org/10.1590/1982-4327e3203

PDF in `sources/`. Published open access by Paidéia (SciELO). Every number in the video comes from it; see `projects/01-metapsi-bia/facts.md`.

Secondary sources cited *by the paper* (not consulted directly):
- World Health Organization (2017). *Depression and other common mental disorders: Global health estimates.*
- IBGE (2016). *Pesquisa Nacional de Saúde do Escolar: 2015.*
