#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
unset WP_MODEL_OUTPUT
exec Tools/bake.sh Trades --force
