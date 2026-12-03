# Créditos, licenças e fontes

Nenhum código de terceiros está versionado neste repositório. As skills ficam em `.claude/skills/` (ignorada pelo git) e são reinstaladas por `tools/install_skills.sh`, nos commits abaixo.

## Skills e ferramentas

| O quê | Origem | Commit usado | Licença | Como foi instalado |
|---|---|---|---|---|
| claude-drawing-skill (pintura em Python: GrainBook, BlueBook…) | https://github.com/cloveric/claude-drawing-skill | `6af36dc717b63d6ddafb54d2eaa120cacd99ab4d` (2026-11-08) | MIT © 2026 cloveric | `git clone` em `.claude/skills/claude-drawing` (README do projeto) |
| motion-graphics-skills (brand-intake, motion-brief-writer, vox-explainer, animated-chart, motion-effects, reel-export…) | https://github.com/charlie947/motion-graphics-skills | `229022ebca76972e119e36ada23a1648d51665ab` (2026-10-11) | MIT © 2026 Charlie Hills | `npx skills add charlie947/motion-graphics-skills` (README do projeto) |
| HyperFrames (skills + CLI de render HTML → MP4) | https://github.com/heygen-com/hyperframes | `15fdd4225cb30f691b3289c6daf729fe6f20f7c6`; CLI 0.10.10 | **Apache-2.0** (não MIT, atenção) | `npx skills add heygen-com/hyperframes` (indicado no README do motion-graphics-skills) |
| edge-tts (narração) | https://github.com/rany2/edge-tts | 7.4.2 (PyPI) | LGPL-3.0 (`srt.py` em MIT) | `pip install edge-tts` |
| Playwright + Chromium | pré-instalados no ambiente | — | Apache-2.0 | — |
| FFmpeg | sistema (6.1.1) | — | LGPL/GPL | — |

Os commits exatos de cada skill do `npx skills` estão em `skills-lock.json`.

## Artigo citado

Dias-Viana, J. L., & Noronha, A. P. P. (2022). Life satisfaction, affects at school and depressive symptoms among adolescents. *Paidéia (Ribeirão Preto), 32*, e3203. https://doi.org/10.1590/1982-4327e3203

PDF em `sources/`. Publicado pela Paidéia em acesso aberto (SciELO). Todos os números do vídeo saem dele; ver `projects/01-metapsi-bia/fatos.md`.

Fontes secundárias citadas *pelo artigo* (não consultadas diretamente):
- World Health Organization (2017). *Depression and other common mental disorders: Global health estimates.*
- IBGE (2016). *Pesquisa Nacional de Saúde do Escolar: 2015.*
