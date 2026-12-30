#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p .local
version="$(awk '/^m_EditorVersion:/ {print $2}' ProjectSettings/ProjectVersion.txt)"
editor="${UNITY_EDITOR:-/Applications/Unity/Hub/Editor/${version}/Unity.app/Contents/MacOS/Unity}"
if [ ! -x "$editor" ]; then
    printf 'Unity Editor %s not found at %s. Set UNITY_EDITOR or install it via Unity Hub.\n' "$version" "$editor" >&2
    exit 1
fi
task=${1:-compile}
args=(-batchmode -quit -accept-apiupdate)
if [[ "$task" != Catalogue && "$task" != Studio && "$task" != Overlook && "$task" != Icons ]]; then args+=(-nographics); fi
if [ "$#" -gt 0 ]; then shift; fi
if [ "$task" != compile ]; then args+=(-executeMethod "Windpost.Editor.Forge.$task"); fi
"$editor" -projectPath "$PWD" -logFile "$PWD/.local/$task.log" "${args[@]}" "$@"
