#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
editor="${UNITY_EDITOR:-/Applications/Unity/Hub/Editor/6000.7.1f1/Unity.app/Contents/MacOS/Unity}"
export DOTNET_PROCESSOR_COUNT=${DOTNET_PROCESSOR_COUNT:-3}
mkdir -p .local
export WP_INSPECT_SCENE="$PWD/Assets"
"$editor" -projectPath "$PWD" -force-gfx-mt -job-worker-count 2 -executeMethod Windpost.Editor.FrameStudy.Run -logFile "$PWD/.local/FrameGameView.log"
grep -E '^INSPECTOR' .local/FrameGameView.log
grep -E '^INSPECTOR events=[1-9]' .local/FrameGameView.log
