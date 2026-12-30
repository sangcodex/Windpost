#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
export WP_MODEL_OUTPUT="$PWD/.local/ports/boatyard"
Tools/bake.sh Ports --force --rays 0
exec blender -b --factory-startup --threads 3 --python-exit-code 1 -P Tools/Ports/shade.py
