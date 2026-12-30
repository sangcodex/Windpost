#!/bin/bash
# Run serially. The two seats in hunt-pair run concurrently and share a dedicated host proof save.
set -euo pipefail
cd "$(dirname "$0")/.."
run_route() {
    local route="$1"
    shift
    Tools/verify.sh "$route" 1920 1080
    local log=".local/$route.log"
    for marker in "$@"; do
        if ! grep -q "^$marker" "$log"; then
            echo "Missing $marker in $log" >&2
            exit 1
        fi
    done
    if grep -E 'Exception:|PROOF STOP|Shader error|Move called on inactive|Hunt link reset' "$log"; then
        exit 1
    fi
    echo "PASS $route"
}
run_route hunt HUNT_COMBAT_TIMING HUNT_COMBAT_PLAYER HUNT_COMBAT_SHORE RUNE_TIDE_AUDIT RUNE_COMBAT RUNE_SAIL RUNE_HELD RUNE_BREACH RUNE_EBB RUNE_FARM RUNE_HARBOR_OK
run_route hunt-reload RUNE_RESUME RUNE_STORY_END RUNE_HOME_OK
run_route hunt-tools RUNE_TOOLS_OK RUNE_RECOVER_OK
run_route hunt-coast RUNE_SLIDE RUNE_TORTOISE
run_route hunt-outfits RUNE_OUTFITS_OK
run_route hunt-gear RUNE_GEAR_OK
run_route hunt-motion RUNE_MOTION_OK
run_route hunt-threat THREAT_OK
run_route hunt-porters RUNE_PORTERS_OK
run_route hunt-berths RUNE_BERTHS_OK
run_route hunt-stormtide RUNE_STORMTIDE_OK
run_route hunt-roads RUNE_ROADS_OK
run_route hunt-guilds RUNE_GUILDS_OK
run_route hunt-wayback RUNE_WAYBACK_OK
run_route hunt-strike STRIKE_OK
run_route hunt-spindles RUNE_SPINDLES_OK
run_route hunt-rigback RUNE_RIGBACK_OK
run_route hunt-dockfix RUNE_DOCKFIX_OK
run_route hunt-spire RUNE_SPIRE_OK
run_route hunt-lookout RUNE_LOOKOUT_OK
run_route hunt-keepcheck RUNE_KEEP_CHECK_OK
run_route hunt-keepback RUNE_KEEP_BACK_OK
run_route hunt-table RUNE_TABLE_OK
run_route hunt-nightcaps RUNE_NIGHTCAPS_OK
run_route hunt-quarters RUNE_QUARTERS_OK
run_route hunt-floodcheck RUNE_FLOOD_OK
run_route hunt-sluice RUNE_SLUICE_OK
run_route hunt-counter RUNE_COUNTER_OK
run_route hunt-anvil RUNE_ANVIL_OK
run_route hunt-kitchen RUNE_KITCHEN_OK
run_route hunt-survey RUNE_CHART_OK
run_route hunt-daywatch RUNE_DAYWATCH_OK
run_route hunt-sky RUNE_SKY_OK
run_route hunt-seal RUNE_SEAL_OK
run_route hunt-lamps RUNE_LAMPS_OK
run_route hunt-trade RUNE_TRADE_OK
run_route hunt-rod RUNE_ROD_OK
run_route hunt-sailing RUNE_YAWL_OK
run_route hunt-locks RUNE_LOCKS_OK
run_route hunt-estate RUNE_ESTATE_OK
run_route hunt-album RUNE_ALBUM_OK
run_route hunt-foundry RUNE_FOUNDRY_OK
run_route hunt-craft RUNE_CRAFT_OK
run_route hunt-house RUNE_HOUSE_OK
run_route hunt-gesture RUNE_GESTURE_OK
run_route hunt-knot RUNE_KNOT_OK
run_route hunt-marsh RUNE_MARSH_OK
run_route hunt-wilds RUNE_WILDS_OK
run_route hunt-land RUNE_LAND_OK
run_route hunt-tempo RUNE_TEMPO_OK
Tools/hunt-voyages.sh
Tools/hunt-crew.sh
Tools/hunt-pair.sh
Tools/hunt-pair.sh forge
Tools/hunt-pair.sh threat
Tools/hunt-pair.sh roads
Tools/hunt-pair.sh stormtide
Tools/hunt-pair.sh strike
Tools/hunt-pair.sh spire
Tools/hunt-pair.sh dockfix
Tools/hunt-pair.sh aisle
Tools/hunt-pair.sh keepcheck
Tools/hunt-pair.sh quarters
Tools/hunt-pair.sh sluice
Tools/hunt-pair.sh flood
Tools/hunt-pair.sh nightmeal
Tools/hunt-pair.sh survey
Tools/hunt-pair.sh lamps
Tools/hunt-pair.sh market
Tools/hunt-pair.sh netters
Tools/hunt-pair.sh voyagers
Tools/hunt-pair.sh housing
for role in host guest; do
    grep -q '^PAIR_FLOORS' ".local/hunt-$role-reload.log"
    if grep -E 'Exception:|PROOF STOP|Move called on inactive|Hunt link reset' ".local/hunt-$role"{,-reload}.log; then
        exit 1
    fi
done
run_route qa-make QA_CREATED
run_route qa-open QA_RELOADED
run_route measure 'METER tag=overview' 'METER tag=low'
run_route hunt-meter 'HUNT_METER name=quay' 'HUNT_METER name=rain-low'
echo HUNT_CHECK_OK
