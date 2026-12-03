#!/usr/bin/env bash
# Reinstalls the third-party skills into .claude/skills/ at the commits listed in docs/credits.md.
# Their code is not versioned here: this script is the recipe (see docs/decisions/0001).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .claude/skills

# 1) claude-drawing-skill (MIT): installed with git clone, as its README says
DRAW_COMMIT=6af36dc717b63d6ddafb54d2eaa120cacd99ab4d
if [ ! -d .claude/skills/claude-drawing ]; then
  git clone https://github.com/cloveric/claude-drawing-skill.git .claude/skills/claude-drawing
fi
git -C .claude/skills/claude-drawing fetch -q origin
git -C .claude/skills/claude-drawing checkout -q "$DRAW_COMMIT"
pip install -q -r .claude/skills/claude-drawing/requirements.txt

# 2) motion-graphics-skills (MIT) and 3) HyperFrames (Apache-2.0): through the "skills" CLI,
#    which restores the commits recorded in skills-lock.json
npx --yes skills install -a claude-code -y

# 4) Python tools used by the pipeline
pip install -q edge-tts
