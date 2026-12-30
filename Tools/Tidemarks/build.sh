#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p .local/tidemarks ArtSource/Tidemarks
exec blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Tidemarks/build.py -- "$@"
