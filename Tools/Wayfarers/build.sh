#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p ArtSource/Wayfarers .local/Wilds/Wayfarers
exec blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Wayfarers/build.py -- "$@"
