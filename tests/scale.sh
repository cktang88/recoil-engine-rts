#!/usr/bin/env bash
# Measure headless simulation only. Compare rates on the same machine.
set -euo pipefail
cd "$(dirname "$0")/.."
./play.sh --install
run=$(mktemp -d "$PWD/.runtime/scale.XXXXXX")
log=$run.log
trap 'cd / && rm -rf -- "$run"' EXIT
echo "Recoil scale log in $log"
base=$PWD/.runtime/engine
game=$run/games/CalderaCommand.sdd
mkdir -p "$run/games" "$run/maps"
cp -R games/CalderaCommand.sdd "$game"
cat tests/scale.lua >>"$game/LuaRules/Gadgets/strategy.lua"
cp -R maps/Caldera.sdd "$run/maps/"
cp -R "$base"/{base,spring-headless,fonts,luaui.lua,LuaUI} "$run/"
sed 's/MapName=[^;]*/MapName=Caldera/;s/autotest=0/autotest=1/;s/HostPort=0/HostPort=0; MaxSpeed=100; MinSpeed=30/' "$game/LuaUI/skirmish.txt" >"$run/scale.txt"
cp settings.cfg "$run/test.cfg"
cd "$run"
timeout -k 5 180 ./spring-headless --isolation --only-local --config "$run/test.cfg" "$run/scale.txt" >"$log" 2>&1 || { tail -25 "$log"; exit 1; }
grep -E 'SCALE |CALDERA TEST' "$log"
if grep -E 'Error:|Fatal:|stack traceback|SCALE FAILURE|CALDERA TEST TIMEOUT' "$log" | grep -vF 'Could not finalize groundFX texture atlas.'; then
    exit 1
fi
grep -Fq 'SCALE PASS' "$log"
grep -Fq 'CALDERA TEST COMPLETE' "$log"
# Time between log markers excludes engine startup, map loading and unit creation.
awk '
function stamp(t,a) {
    split(substr(t,4),a,":")
    return a[1]*3600+a[2]*60+a[3]
}
/SCALE start/ {start=stamp($1); frames=$6+0}
/SCALE finish/ {
    wall=stamp($1)-start
    if (wall<=0 || frames<=0) exit 1
    printf "%d frames in %.2fs, %.1f simulation frames/s (%.2fx realtime)\n",frames,wall,frames/wall,frames/(30*wall)
}
' "$log"
