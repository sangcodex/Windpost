#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
blender --background --factory-startup --threads 4 --python-exit-code 1 --python Tools/Harborfolk/review.py -- "$@"
