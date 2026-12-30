#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec blender --background --factory-startup --threads 3 --python-exit-code 1 --python Tools/Spire/build_spire.py -- "$@"
