#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
base="$PWD"
source="${WP_PROJECT:-$base}"
workspace="$base/.local/WebWorkspace"
out="${WP_EXPORT:-$base/build}"
mkdir -p "$workspace/build" "$out/Web" "$base/Logs"
test -s "$source/Assets/Scenes/Lake.unity"
rsync -a --exclude .DS_Store "$source/Assets" "$source/Packages" "$source/ProjectSettings" "$workspace/"
python3 Tools/Web/profile.py
version="$(awk '/^m_EditorVersion:/ {print $2}' "$source/ProjectSettings/ProjectVersion.txt")"
editor="${UNITY_EDITOR:-/Applications/Unity/Hub/Editor/${version}/Unity.app/Contents/MacOS/Unity}"
if [ ! -x "$editor" ]; then
    printf 'Unity Editor %s not found at %s. Set UNITY_EDITOR or install it via Unity Hub.\n' "$version" "$editor" >&2
    exit 1
fi
export DOTNET_PROCESSOR_COUNT=${DOTNET_PROCESSOR_COUNT:-3}
export EMCC_CORES=${EMCC_CORES:-3}
export BINARYEN_CORES=${BINARYEN_CORES:-2}
export WP_PLAYER_STRIP=${WP_PLAYER_STRIP:-1}
"$editor" -batchmode -nographics -quit -job-worker-count 3 -projectPath "$workspace" -buildTarget WebGL -executeMethod Windpost.Editor.Forge.Web -logFile "$base/Logs/Web.log"
rsync -a "$workspace/build/Web/" "$out/Web/"
grep 'WINDPOST_BUILD' Logs/Web.log
Tools/Web/finish.sh
