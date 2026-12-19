#!/bin/sh
# ./build.sh <nama-proyek> <file-audio> ["Judul Output"]
# contoh: ./build.sh al-baqarah-155-157 audio/al-baqarah-155-157.m4a "Sabar Al-Baqarah 155-157"
set -e
cd "$(dirname "$0")"
P="$1"; A="$2"; NAME="${3:-$1}"
[ -f "proyek/$P/index.html" ] && [ -f "$A" ] || { echo "pakai: ./build.sh <nama-proyek> <file-audio> [judul]"; exit 1; }
node tools/render.mjs video "$P" 6
# audio selalu di-encode ulang ke AAC-LC 48 kHz (HE-AAC dari IG terdengar rusak di QuickTime)
ffmpeg -nostdin -v error -y -framerate 30 -i "proyek/$P/frames/%05d.jpg" -i "$A" -map 0:v -map 1:a \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -profile:a aac_low -ar 48000 -b:a 192k \
  -shortest -movflags +faststart "proyek/$P/$NAME.mp4"
rm -rf "proyek/$P/frames"
echo "selesai -> proyek/$P/$NAME.mp4"
