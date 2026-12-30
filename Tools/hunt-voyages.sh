#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
Tools/verify.sh hunt-voyages 1920 1080
grep '^RUNE_UPGRADE_OK' .local/hunt-voyages.log
grep '^RUNE_VOYAGES_OK' .local/hunt-voyages.log
mkdir -p .local/hunt-owner
: >.local/hunt-owner.log
rm -f .local/hunt-owner/release
Tools/verify.sh hunt-owner 1280 800 > .local/hunt-owner.stdout 2>&1 &
owner=$!
trap 'touch .local/hunt-owner/release' EXIT
for ((i=0;i<240;i++));do
    if grep -q '^RUNE_LEASE_ACTIVE' .local/hunt-owner.log; then break; fi
    if ! kill -0 "$owner" 2>/dev/null;then break;fi
    sleep .1
done
grep '^RUNE_LEASE_ACTIVE' .local/hunt-owner.log
Tools/verify.sh hunt-contender 1280 800
grep '^RUNE_LEASE_REJECTED' .local/hunt-contender.log
touch .local/hunt-owner/release
wait "$owner"
grep '^RUNE_LEASE_OK' .local/hunt-owner.log
