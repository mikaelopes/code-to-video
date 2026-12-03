#!/usr/bin/env bash
# Reinstala as skills de terceiros em .claude/skills/ nos commits registrados em docs/creditos.md.
# Não versionamos o código delas: este script é a "receita".
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .claude/skills

# 1) claude-drawing-skill (MIT) — instalação por git clone, como manda o README do projeto
DRAW_COMMIT=6af36dc717b63d6ddafb54d2eaa120cacd99ab4d
if [ ! -d .claude/skills/claude-drawing ]; then
  git clone https://github.com/cloveric/claude-drawing-skill.git .claude/skills/claude-drawing
fi
git -C .claude/skills/claude-drawing fetch -q origin
git -C .claude/skills/claude-drawing checkout -q "$DRAW_COMMIT"
pip install -q -r .claude/skills/claude-drawing/requirements.txt

# 2) motion-graphics-skills (MIT) e 3) HyperFrames (Apache-2.0) — via CLI "skills",
#    que restaura os commits gravados em skills-lock.json
npx --yes skills install -a claude-code -y

# 4) Ferramentas Python do pipeline
pip install -q edge-tts
