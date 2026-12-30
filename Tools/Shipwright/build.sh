#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p .local/shipwright ArtSource/Shipwright
exec blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Shipwright/build.py -- "$@"
