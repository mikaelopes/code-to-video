#!/usr/bin/env bash
# Render the 90-second cut: every shot at 15 fps (the drawings change on twos, so 15 fps holds every drawing), join,
# double to 30 fps by repeating frames, lay the narration under it and export by the reel-export rules.
# usage: bash projects/01-metapsi-bia/motion/render_90s.sh [shot ...]   (no args: all shots)
set -euo pipefail
cd "$(dirname "$0")/../../.."
P=projects/01-metapsi-bia; OUT=$P/out/v90; mkdir -p "$OUT"
SHOTS=${*:-$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('$P/motion/timing_90s.json'))['shots']))")}
for s in $SHOTS; do
  node tools/render.mjs --data /$P/motion/scenes_90s.js --screen "$s" --fps 15 --out "$OUT/$s.mp4"
done
ALL=$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('$P/motion/timing_90s.json'))['shots']))")
: > "$OUT/list.txt"; for s in $ALL; do echo "file '$s.mp4'" >> "$OUT/list.txt"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/list.txt" -i $P/audio/v90/lucas_v3.mp3 \
  -map 0:v -map 1:a -af apad -shortest \
  -vf "fps=30,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -profile:v high -preset medium -crf 18 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$OUT/video01_90s_preview.mp4"
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,pix_fmt,color_range,color_space,r_frame_rate:format=duration -of compact "$OUT/video01_90s_preview.mp4"
