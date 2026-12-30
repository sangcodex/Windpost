#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
name=${1:-photos}
width=${2:-1280}
height=${3:-800}
if ! [[ "$name" =~ ^[a-z][a-z0-9-]*$ && "$width" =~ ^[1-9][0-9]*$ && "$height" =~ ^[1-9][0-9]*$ ]]; then
    echo "Usage: Tools/verify.sh route [width height]" >&2
    exit 2
fi
if [[ "$name" = hunt* && -f Assets/Windpost/Review/BayTrial.cs ]] && ! grep -Fq "Has(\"--$name\")" Assets/Windpost/Review/BayTrial.cs; then
    echo "Unknown hunt trial $name" >&2
    exit 2
fi
base="$PWD/.local/$name"
args=("--$name")
if [ "$name" = atlas-fitting ]; then args+=(--atlas-hearth); fi
mkdir -p "$base"
if [ "$name" = hunt-voyages ]; then cp tests/fixtures/hunt-v{1,2,5}.json "$base/"; fi
if [ "$name" = qa-open ]; then base="$PWD/.local/qa-make"; fi
if [ "$name" = qa-legacy ]; then
    if [ -f tests/fixtures/legacy/Imported-2.json ]; then
        cp tests/fixtures/legacy/Imported-{1,2}.json "$base/"
    else
        cp .local/Legacy/Imported-1.json .local/Legacy/round2/Imported-2.json "$base/"
    fi
fi
log="$PWD/.local/$name.log"
"${WP_APP:-build/Windpost.app}/Contents/MacOS/Windpost" -screen-width "$width" -screen-height "$height" -screen-fullscreen 0 -logFile "$log" --windpost-test "${args[@]}" --capture-dir "$base" || {
    grep -E 'PROOF|Exception|Error|[Ff]ailed|[Aa]ssert|[Ii]nvalid|[Mm]issing' "$log" | tail -24
    exit 1
}
grep -E 'PROOF_END errors=0' "$log"
