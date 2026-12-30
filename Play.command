#!/bin/bash
set -eu
cd "$(dirname "$0")"
app="$PWD/build/Windpost.app"
if [ ! -x "$app/Contents/MacOS/Windpost" ]; then
    printf '%s\n' "Build Windpost for Apple Silicon with Tools/unity.sh Mac."
    exit 1
fi
exec open "$app"
