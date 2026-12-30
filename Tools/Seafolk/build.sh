#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
if [ "$#" = 0 ]; then
    set -- LanternYawl TradeCrate MooringPost SevenTrader CreelPot TideNet BellFloat ReedRod FishBooth
fi
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Seafolk/build.py -- "$@"
Tools/bake.sh --force "$@"
