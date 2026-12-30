#!/bin/bash
# Synchronize both hunters' outfit variants on their actual sampled strike frames.
set -eu
cd "$(dirname "$0")/../.."
source=${1:-media/Starfall/CoastCombat.mp4}
target=${2:-media/Starfall/Fittings.mp4}
# Matches StudioReview. Each fighter has four 37-frame attacks and 23 guard frames.
span=$((4*37+23))
total=$((6*span+2*37+23))
frames="$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$source")"
if [ "$frames" != "$total" ]; then
    echo "Unexpected frame count $frames, expected $total. Check the order in StudioReview." >&2
    exit 1
fi
graph='[0:v]scale=960:600:flags=lanczos,split=6[a0][a1][a2][a3][a4][a5];'
for slot in 0 1 2 3 4 5; do
    start=$((slot*span))
    end=$((start+span))
    graph+="[a$slot]trim=start_frame=$start:end_frame=$end,setpts=PTS-STARTPTS[b$slot];"
done
graph+='[b0][b1][b2]hstack=inputs=3[e];[b3][b4][b5]hstack=inputs=3[k];[e][k]vstack=inputs=2[out]'
ffmpeg -hide_banner -nostdin -loglevel error -y -i "$source" -filter_complex "$graph" \
    -map '[out]' -frames:v "$span" -an -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart "$target"
