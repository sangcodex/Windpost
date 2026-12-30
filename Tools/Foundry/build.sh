#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p ArtSource/Foundry .local/foundry
exec blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Foundry/build.py -- "$@"
