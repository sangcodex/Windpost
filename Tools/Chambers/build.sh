#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Chambers/studio_set.py -- "$@"
