#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .local/hunt-crew
clear_invitation() {
    rm -f .local/hunt-crew/{first,transfer,next}
}
clear_invitation
trap clear_invitation EXIT
Tools/verify.sh hunt-crew 1440 900 >.local/hunt-crew.stdout 2>&1 &
owner=$!
Tools/verify.sh hunt-successor 1440 900 >.local/hunt-successor.stdout 2>&1 &
guest=$!
code=0
wait "$owner" || code=1
wait "$guest" || code=1
for who in crew successor;do
    log=".local/hunt-$who.log"
    grep -E '^CREW_OK|^PROOF_END|^PROOF STOP|Exception:' "$log" || true
    grep -q '^CREW_OK' "$log" && grep -q '^PROOF_END errors=0' "$log" || code=1
done
exit "$code"
