#!/usr/bin/env bash
# Video 01's final cut with its own defaults (brief.md, "Video choices"): lucas12 in grainbook-chalk with the
# voice + bed + effects mix, into out/lucas12_chalk. Any of CUT, THEME, AUDIO, OUTDIR can be overridden.
# usage: bash projects/01-metapsi-bia/motion/render_cut.sh [shot ...]
P=projects/01-metapsi-bia
cd "$(dirname "$0")/../../.."
CUT=${CUT:-lucas12}
PROJECT=$P CUT=$CUT THEME=${THEME:-grainbook-chalk} AUDIO=${AUDIO:-$P/audio/mix_lucas12.wav} OUTDIR=${OUTDIR:-${CUT}_chalk} \
  exec bash tools/render_cut.sh "$@"
