#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec Tools/bake.sh BeaconLamp CabinSettle CatchBoard ChartEasel HarborBell KilnBench LampChair LockWindlass PantryHutch PilotStove PortWardrobe ReceiptDesk RegistryShelf SailChest SeaSupper StraitTable TideGlobe TidemarkBed WatchArmor WatchClock
