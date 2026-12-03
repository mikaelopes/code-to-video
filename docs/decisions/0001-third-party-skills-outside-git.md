# ADR 0001: skills de terceiros fora do git, com commit fixado

**Data:** 2026-12-03 · **Status:** aceita

## Contexto
O projeto usa três pacotes de skills (claude-drawing-skill, motion-graphics-skills, HyperFrames). O pedido era instalá-las em `.claude/skills/` sem copiar o código delas para dentro do meu código.

## Decisão
- `.claude/skills/` fica no `.gitignore`.
- Versiono só a "receita": `skills-lock.json` (gerado pela CLI `skills`, com o commit de cada skill) e `tools/install_skills.sh`, que também fixa o commit da claude-drawing-skill (instalada por `git clone`, como o README dela pede).
- Os scripts das cenas *importam* a biblioteca da skill a partir de `.claude/skills/claude-drawing/lib`; não há cópia de arquivo.

## Consequências
- O repositório mostra só o meu trabalho, e a autoria de cada parte fica clara.
- Quem clonar precisa rodar `tools/install_skills.sh` antes de renderizar. Está no README.
- Se um upstream sumir, o build quebra. Aceitável para um laboratório; o commit fixado deixa o resultado reproduzível enquanto o upstream existir.
