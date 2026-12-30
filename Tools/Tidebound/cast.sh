#!/bin/bash
# Capture the live bodies separately from the reusable in-game cards.
set -euo pipefail
cd "$(dirname "$0")/../.."
app="${WP_APP:-build/Tidebound/Windpost.app}/Contents/MacOS/Windpost"
test -x "$app"
out="${1:?Use Tools/Tidebound/cast.sh new-output-directory}"
mkdir "$out"
out=$(cd "$out" && pwd)
capture() {
    local mode=$1 width=$2 height=$3 count=$4
    shift 4
    local folder="$out/$mode"
    mkdir "$folder"
    "$app" -screen-width "$width" -screen-height "$height" -screen-fullscreen 0 \
        -logFile "$folder/player.log" --windpost-test --hunt-cast --capture-dir "$folder" "$@"
    grep '^TIDE_CAST_OK looks=12 ' "$folder/player.log"
    grep '^PROOF_END errors=0' "$folder/player.log"
    python3 - "$folder" "$width" "$height" "$count" <<'PY'
from pathlib import Path
from struct import unpack
import sys

directory, size_x, size_y, count = sys.argv[1:]
frames = list(Path(directory).glob("*.png"))
if len(frames) != int(count):
    raise SystemExit(f"Wrong number of images in {directory}")
for path in frames:
    with path.open("rb") as image:
        header = image.read(24)
    if unpack(">II", header[16:24]) != (int(size_x), int(size_y)):
        raise SystemExit(f"Unexpected player size in {path}")
PY
}
capture Cards 512 512 12 --cards
capture Crew 1600 900 36
