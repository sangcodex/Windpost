#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec blender -b --factory-startup --threads 3 --python-exit-code 1 -P Tools/Registry/studio_pass.py -- "$@"
