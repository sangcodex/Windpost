#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
unset WP_MODEL_OUTPUT
Tools/bake.sh Registry --force
exec blender -b --factory-startup --threads 3 --python-exit-code 1 -P Tools/Registry/packed.py
