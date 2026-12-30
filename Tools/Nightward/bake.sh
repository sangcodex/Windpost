#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec Tools/bake.sh Nightward
