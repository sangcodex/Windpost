#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec Tools/bake.sh GateArch CoastShutter TideGlass HallCorona GreatHearth HouseColors TideDial LockTrain KeepSignal
