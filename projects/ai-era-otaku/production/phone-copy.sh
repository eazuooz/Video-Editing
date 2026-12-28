#!/bin/bash
# 1280x720/30 copy under 30 MiB for a phone (review only, never the upload source).
set -euo pipefail
cd /d/Github/VideoEditing/projects/ai-era-otaku/production/local; mkdir -p review; F=edit/ai-era-otaku-captioned.mp4; OUT=review/ai-era-otaku-phone.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $F); K=$(python -c "print(int(29.0*8388.608/$D-68))"); echo "video ${K} kbps"
for p in 1 2; do ffmpeg -v error -y -i $F -vf fps=30,scale=1280:720:flags=lanczos -c:v libx264 -preset medium -b:v ${K}k -maxrate $((K*3))k -bufsize $((K*6))k -pix_fmt yuv420p -pass $p -passlogfile review/pass $([ $p = 1 ] && echo "-an -f null NUL" || echo "-c:a aac -b:a 64k -movflags +faststart $OUT"); done
ls -l $OUT; sha256sum $F $OUT
