#!/bin/bash
# Run the two built macOS players with isolated trial saves. Film output is optional.
set -eu
cd "$(dirname "$0")/../.."
stage="${WP_STAGE:-build/Showcase.app}/Contents/MacOS/Windpost"
mkdir -p .local
base="$(mktemp -d "$PWD/.local/starfall-XXXXXX")"
log="$base/studio.log"
printf 'Stage evidence: %s\n' "$base"
if [ "${1:-}" = "--film" ]; then
    set -- --studio-film
    command -v ffmpeg >/dev/null
else
    set --
fi
"$stage" -screen-width 1440 -screen-height 900 -screen-fullscreen 0 -logFile "$log" \
    --windpost-test --studio-proof "$base" "$@"
grep -E '^STARFALL_STUDIO samples=[1-9][0-9]* max_grip=.* OK$' "$log"
grep -E '^STARFALL_POSE poses=[1-9][0-9]* shoulder=.* angle=.* OK$' "$log"
if [ "$#" -gt 0 ]; then
    ffmpeg -hide_banner -loglevel error -framerate 30 -i "$base/Action-%04d.png" \
        -an -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "$base/Combat.mp4"
fi
for route in hunt-starfall hunt-outfits; do
    Tools/verify.sh "$route" 1600 1000
done
grep '^STARFALL_LAKE_OK' .local/hunt-starfall.log
grep '^STARFALL_AWARDS_OK' .local/hunt-outfits.log
grep '^STARFALL_SEATS_OK' .local/hunt-outfits.log
grep '^STARFALL_FITTING_ARMS_OK' .local/hunt-outfits.log
grep '^STARFALL_COAST_OK' .local/hunt-outfits.log
grep '^STARFALL_REUSE_OK' .local/hunt-outfits.log
grep '^STARFALL_WARDROBE_OK' .local/hunt-outfits.log
