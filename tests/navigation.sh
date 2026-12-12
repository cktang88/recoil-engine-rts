#!/usr/bin/env bash
# Run an instrumented copy of the real game. Keep test-only gadgets out of
# published games and leave the player's installation and settings alone.
set -euo pipefail
cd "$(dirname "$0")/.."
case ${1:-navigation} in
    navigation) suite=navigation; tag=NAV ;;
    coordination) suite=coordination; tag=COORD ;;
    *) echo "Choose navigation or coordination" >&2; exit 1 ;;
esac
./play.sh --install
run=$(mktemp -d "$PWD/.runtime/navigation.XXXXXX")
log=$run.log
trap 'cd / && rm -rf -- "$run"' EXIT
echo "Recoil navigation log in $log"
base=$PWD/.runtime/engine
game=$run/games/CalderaCommand.sdd
mkdir -p "$run/games"
cp -R games/CalderaCommand.sdd "$game"
cat "tests/$suite.lua" >>"$game/LuaRules/Gadgets/strategy.lua"
mkdir "$run/maps"
cp -R maps/Caldera.sdd "$run/maps/"
cp -R "$base"/{base,spring-headless,fonts,luaui.lua,LuaUI} "$run/"
sed 's/MapName=Needle Pass/MapName=Caldera/;s/autotest=0/autotest=1/;s/HostPort=0/HostPort=0; MaxSpeed=100; MinSpeed=30/' "$game/LuaUI/skirmish.txt" >"$run/navigation.txt"
cp settings.cfg "$run/test.cfg"
cd "$run"
timeout -k 5 90 ./spring-headless --isolation --only-local --config "$run/test.cfg" "$run/navigation.txt" >"$log" 2>&1 || { tail -25 "$log"; exit 1; }
grep -E "$tag |CALDERA TEST" "$log"
if grep -E "Error:|Fatal:|stack traceback|$tag FAILURE|CALDERA TEST TIMEOUT" "$log" | grep -vF 'Could not finalize groundFX texture atlas.'; then
    exit 1
fi
grep -Fq "$tag PASS" "$log"
grep -Fq 'CALDERA TEST COMPLETE' "$log"
