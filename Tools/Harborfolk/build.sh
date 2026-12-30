#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Harborfolk/build.py -- "$@"
# Filter on the asset directory. Smith is also a name in the Wayfarers collection.
Tools/bake.sh Harborfolk
