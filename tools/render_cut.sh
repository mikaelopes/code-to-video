#!/usr/bin/env bash
# Render a cut of any video: every shot at 15 fps (drawings change on twos, so 15 fps holds every drawing), join,
# double to 30 fps by repeating frames, lay the audio under it and export by the reel rules in MOTION.md.
# usage: PROJECT=projects/NN-slug CUT=<cut> THEME=<kit theme> AUDIO=<mix or voice> [OUTDIR=<out subfolder>] \
#        [JOBS=3] bash tools/render_cut.sh [shot ...]
#   shots render in parallel (JOBS browsers, default nproc-1) as near-lossless parts; the cut is encoded once
#   shots default to every shot in motion/timing_<cut>.json; the mp4 is out/<OUTDIR or cut>/videoNN_<cut>_preview.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
: "${PROJECT:?set PROJECT=projects/NN-slug}" "${CUT:?set CUT}" "${THEME:?set THEME}" "${AUDIO:?set AUDIO}"
P=${PROJECT%/}; NN=$(basename "$P" | cut -d- -f1)
OUT=$P/out/${OUTDIR:-$CUT}; mkdir -p "$OUT"
TIMING=$P/motion/timing_${CUT%_nocap}.json   # a _nocap cut shares its timing with the captioned one
ALL=$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('$TIMING'))['shots']))")
# duration warning (CLAUDE.md): frames to draw, and a rough time at SEC_PER_FRAME (measured on this container)
python3 -c "import json;T=json.load(open('$TIMING'));d=T['shots'][-1]['end'];n=round(d*15);s=float('${SEC_PER_FRAME:-0.075}');print(f'render: {d:.1f} s of video, {n} frames at 15 fps, about {n*s/60:.0f} min at {s} s a frame')"
JOBS=${JOBS:-$(( $(nproc) > 1 ? $(nproc) - 1 : 1 ))}
printf '%s\n' ${*:-$ALL} | xargs -P "$JOBS" -I{} \
  node tools/render.mjs --data /$P/motion/scenes_$CUT.js --theme "$THEME" --screen {} --fps 15 --part --out "$OUT/{}.mp4"
: > "$OUT/list.txt"; for s in $ALL; do echo "file '$s.mp4'" >> "$OUT/list.txt"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/list.txt" -i "$AUDIO" \
  -map 0:v -map 1:a -af apad -shortest \
  -vf "fps=30,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -profile:v high -preset faster -crf 18 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$OUT/video${NN}_${CUT}_preview.mp4"
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,pix_fmt,color_range,color_space,r_frame_rate:format=duration -of compact "$OUT/video${NN}_${CUT}_preview.mp4"
