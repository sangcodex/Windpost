#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
"${BLENDER:-blender}" --background --factory-startup --disable-autoexec --python-exit-code 1 --python Tools/Starfall/weave.py -- "$@"
