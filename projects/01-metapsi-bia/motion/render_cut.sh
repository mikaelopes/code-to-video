#!/usr/bin/env bash
# Render a cut of video 01 (CUT=lucas12, the final 1.2x cut): every shot at 15 fps (the drawings change on twos, so 15 fps holds every drawing), join,
# double to 30 fps by repeating frames, lay the narration under it and export by the reel-export rules.
# usage: [CUT=lucas12 AUDIO=<mix> THEME=<kit theme> OUTDIR=<out subfolder>] bash projects/01-metapsi-bia/motion/render_cut.sh [shot ...]
#        (defaults: the final video, lucas12 in grainbook-quadro with the voice + bed + effects mix, into out/lucas12_quadro)
set -euo pipefail
cd "$(dirname "$0")/../../.."
P=projects/01-metapsi-bia; CUT=${CUT:-lucas12}; OUT=$P/out/${OUTDIR:-${CUT}_quadro}; mkdir -p "$OUT"
TIMING=$P/motion/timing_${CUT%_nocap}.json   # a _nocap cut shares its timing with the captioned one
AUDIO=${AUDIO:-$P/audio/mix_lucas12.wav}
SHOTS=${*:-$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('$TIMING'))['shots']))")}
for s in $SHOTS; do
  node tools/render.mjs --data /$P/motion/scenes_$CUT.js --theme "${THEME:-grainbook-quadro}" --screen "$s" --fps 15 --out "$OUT/$s.mp4"
done
ALL=$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('$TIMING'))['shots']))")
: > "$OUT/list.txt"; for s in $ALL; do echo "file '$s.mp4'" >> "$OUT/list.txt"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/list.txt" -i "$AUDIO" \
  -map 0:v -map 1:a -af apad -shortest \
  -vf "fps=30,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -profile:v high -preset medium -crf 18 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$OUT/video01_${CUT}_preview.mp4"
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,pix_fmt,color_range,color_space,r_frame_rate:format=duration -of compact "$OUT/video01_${CUT}_preview.mp4"
