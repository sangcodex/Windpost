#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .local
run_pair() {
    local suffix="$1" marker="$2" code=0
    rm -f ".local/hunt-host$suffix/invitation"
    Tools/verify.sh "hunt-host$suffix" 1920 1080 >".local/hunt-host$suffix.stdout" 2>&1 &
    local host=$!
    sleep 1
    Tools/verify.sh "hunt-guest$suffix" 1920 1080 >".local/hunt-guest$suffix.stdout" 2>&1 &
    local guest=$!
    wait "$host" || code=1
    wait "$guest" || code=1
    rm -f ".local/hunt-host$suffix/invitation"
    for role in host guest; do
        file=".local/hunt-$role$suffix.log"
        grep -E '^PAIR_|^HUNT_|^PROOF|Exception:|link reset|ERROR:' "$file" || true
        grep -q "^$marker" "$file" && grep -q '^PROOF_END errors=0' "$file" || code=1
    done
    return "$code"
}
case "${1:-voyage}" in
    voyage)
        run_pair "" PAIR_OK
        run_pair "-reload" PAIR_RELOAD_OK ;;
    housing) run_pair "-housing" PAIR_HOUSING_OK ;;
    voyagers) run_pair "-voyagers" PAIR_SAILING_OK ;;
    netters) run_pair "-netters" PAIR_NURSERY_OK ;;
    market) run_pair "-market" PAIR_MARKET_OK ;;
    lamps) run_pair "-lamps" PAIR_LAMPS_OK ;;
    survey) run_pair "-survey" PAIR_CHART_OK ;;
    nightmeal) run_pair "-nightmeal" PAIR_KITCHEN_OK ;;
    flood) run_pair "-flood" PAIR_FLOOD_OK ;;
    sluice) run_pair "-sluice" PAIR_SLUICE_OK ;;
    quarters) run_pair "-quarters" PAIR_QUARTERS_OK ;;
    keepcheck) run_pair "-keepcheck" PAIR_KEEP_CHECK_OK ;;
    aisle) run_pair "-aisle" PAIR_AISLE_OK ;;
    dockfix) run_pair "-dockfix" PAIR_DOCKFIX_OK ;;
    spire) run_pair "-spire" PAIR_SPIRE_OK ;;
    strike) run_pair "-strike" PAIR_STRIKE_OK ;;
    stormtide) run_pair "-stormtide" PAIR_STORMTIDE_OK ;;
    roads) run_pair "-roads" PAIR_ROADS_OK ;;
    threat) run_pair "-threat" PAIR_THREAT_OK ;;
    forge) run_pair "-forge" FORGE_PAIR_OK ;;
    *) printf 'Unknown pair test %s\n' "$1" >&2; exit 2 ;;
esac
