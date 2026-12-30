#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Keepers/create.py -- "$@"
# Match the directory only. Another Runner belongs to Harborfolk.
exec Tools/bake.sh Keepers
