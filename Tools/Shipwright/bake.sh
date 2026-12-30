#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
exec Tools/bake.sh --force OakDoor OakWindow OakPanel OakFloor OakPillar OakStair Gable StonePanel StoneDoor StoneWindow StoneFloor RoundTower SquareTower Battlement OakRail
