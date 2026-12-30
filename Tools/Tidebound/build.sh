#!/bin/bash
# Separate Mac destination keeps earlier builds in place.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p build/Tidebound
WP_PLAYER_STRIP=1 Tools/unity.sh TideboundMac
grep 'WINDPOST_BUILD StandaloneOSX Succeeded 0 errors' .local/TideboundMac.log
for mode in Play Director Title; do
    case $mode in
        Play) flag="" ;;
        Director) flag="--tide-director" ;;
        Title) flag="--tide-director --tide-title" ;;
    esac
    launcher="build/Tidebound/$mode.command"
    printf '%s\n' '#!/bin/bash' 'set -eu' 'cd "$(dirname "$0")"' \
        'exec ./Windpost.app/Contents/MacOS/Windpost -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 '"$flag"' "$@"' > "$launcher"
    chmod +x "$launcher"
done
