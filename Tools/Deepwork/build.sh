#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p ArtSource/Deepwork .local/Wilds/Deepwork
exec blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Deepwork/build.py -- "$@"
