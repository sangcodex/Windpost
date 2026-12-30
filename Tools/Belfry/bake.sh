#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec Tools/bake.sh Seamap CellGate CrownBell TideClock RepairShaft HouseCrest SeventhLight
