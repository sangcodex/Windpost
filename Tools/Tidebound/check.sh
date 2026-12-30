#!/bin/bash
# All gameplay checks select isolated profiles. Only one run of this suite at a time.
set -euo pipefail
cd "$(dirname "$0")/../.."
app=${WP_APP:-build/Tidebound/Windpost.app}
root="$PWD/.local/tide-qa"
mkdir -p "$root"
test -x "$app/Contents/MacOS/Windpost"
check() {
    local route=$1 tag=$2 expected=$3
    shift 3
    local base="$root/$tag"
    mkdir -p "$base"
    "$app/Contents/MacOS/Windpost" -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 \
        -logFile "$base/game.log" --windpost-test --capture-dir "$base" "--$route" "$@" >"$base/stdout" 2>&1 || {
        grep -E 'PROOF STOP|Exception|PROOF_END' "$base/game.log" | tail -8
        exit 1
    }
    grep "^$expected" "$base/game.log"
    grep '^PROOF_END errors=0' "$base/game.log"
}
check tide-proof speed TIDE_TIMING_OK --measure
check tide-proof harbour TIDE_FLOW_OK
check tide-proof resume TIDE_RESUME_OK --tide-resume
check tide-proof ident TIDE_TITLE_OK --tide-title
check tide-proof settings TIDE_PREFERENCES_WRITTEN --tide-settings
check tide-proof saved TIDE_PREFERENCES_OK --tide-settings --verify-saved
check tide-proof reset TIDE_DEFAULTS_OK --tide-settings --verify-defaults
check hunt-tidepad controller TIDE_PAD_OK
check hunt-portraits portraits TIDE_PORTRAITS_OK
check hunt-director camera TIDE_DIRECTOR_OK
for signal in TIDE_CHART_OK TIDE_STORY_OK TIDE_DIRECTOR_FOCUS_OK; do
    grep "^$signal" "$root/camera/game.log"
done
