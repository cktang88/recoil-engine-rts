#!/bin/bash
# Called by play.sh --check from the isolated engine directory.
set -euo pipefail
log="$PWD/render-check.log"
echo "Running a graphical skirmish for 60 simulation seconds. Log in $log"
./spring --isolation --only-local --config "$PWD/render-check.cfg" "$PWD/render-check.txt" >"$log" 2>&1 &
game=$!
trap 'kill -TERM "$game" 2>/dev/null || true' EXIT
while kill -0 "$game" 2>/dev/null; do
    if (( SECONDS > 240 )); then
        echo "Timed out waiting for the graphical skirmish." >&2
        tail -20 "$log"
        exit 1
    fi
    sleep 1
done
trap - EXIT
wait "$game" || { tail -20 "$log"; exit 1; }
if grep -E 'Error:|Fatal:|stack traceback|native shading fallback|terrain light fallback|bloom disabled|screen effects (disabled|unavailable)' "$log"; then
    exit 1
fi
require_log() {
    grep -F "$1" "$log" || { echo "Missing renderer confirmation for $1" >&2; exit 1; }
}
if [[ $(uname -s) == Darwin ]]; then
    require_log 'GALLIUM_DRIVER=zink'
    require_log 'kosmickrisp_mesa_icd'
    require_log 'presenting through SDL renderer "metal"'
fi
require_log 'ProjectileDrawer particles-softening disabled'
for effect in 'materials online' 'optics online' 'bloom online' 'terrain lights online' \
              'contours online' 'dynamic light, launch' 'dynamic light, impact' 'armor contact' 'graphics check complete'; do
    require_log "CALDERA $effect"
done
echo "Graphical skirmish passed."
