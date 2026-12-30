#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [ ! -f build/serve.py ] || [ ! -f build/Web/index.html ]; then
    printf '%s\n' "Build Windpost for WebGL with Tools/web.sh."
    exit 1
fi
exec python3 build/serve.py "$@"
