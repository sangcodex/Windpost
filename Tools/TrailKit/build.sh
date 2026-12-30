#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/TrailKit/build.py -- "$@"
