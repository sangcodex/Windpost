#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:-EditMode}
case "$mode" in EditMode|PlayMode) ;; *) exit 2 ;; esac
version="$(awk '/^m_EditorVersion:/ {print $2}' ProjectSettings/ProjectVersion.txt)"
editor="${UNITY_EDITOR:-/Applications/Unity/Hub/Editor/${version}/Unity.app/Contents/MacOS/Unity}"
if [ ! -x "$editor" ]; then
    printf 'Unity Editor %s not found at %s. Set UNITY_EDITOR or install it via Unity Hub.\n' "$version" "$editor" >&2
    exit 1
fi
mkdir -p .local
log="$PWD/.local/$mode.log"
result="$PWD/.local/$mode.xml"
export DOTNET_PROCESSOR_COUNT=${DOTNET_PROCESSOR_COUNT:-4}
"$editor" -projectPath "$PWD" -batchmode -runTests -testPlatform "$mode" -testFilter Windpost.Tests -job-worker-count 3 -testResults "$result" -logFile "$log"
python3 - "$result" <<'PY'
from xml.etree import ElementTree
import sys
r=ElementTree.parse(sys.argv[1]).getroot()
print("UNITY_TESTS", {name:r.get(name) for name in ("result","passed","failed","inconclusive","skipped","duration")})
if int(r.get("passed","0"))<1 or r.get("result")!="Passed":
    raise SystemExit(1)
PY
