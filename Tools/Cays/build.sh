#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Cays/build.py -- "$@"
Tools/bake.sh Cays
