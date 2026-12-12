#!/usr/bin/env bash
# Measure headless simulation only. Compare rates on the same machine.
set -euo pipefail
cd "$(dirname "$0")/.."
./play.sh --install
run=$(mktemp -d "$PWD/.runtime/frontier.XXXXXX")
log=$run.log
trap 'cd / && rm -rf -- "$run"' EXIT
echo "Recoil frontier log in $log"
base=$PWD/.runtime/engine
game=$run/games/CalderaCommand.sdd
mkdir -p "$run/games" "$run/maps"
cp -R games/CalderaCommand.sdd "$game"
cat tests/frontier_engine.lua >>"$game/LuaRules/Gadgets/strategy.lua"
case "${1:-copper}" in
  copper) map="Copper Divide"; folder=CopperDivide ;;
  rime) map="Rime Shelf"; folder=RimeShelf ;;
  *) exit 1 ;;
esac
case "${2:-corps}" in
  corps|army) formation=${2:-corps} ;;
  *) exit 1 ;;
esac
cp -R "maps/$folder.sdd" "$run/maps/"
cp -R "$base"/{base,spring-headless,fonts,luaui.lua,LuaUI} "$run/"
sed "s/MapName=[^;]*/MapName=$map/;s/autotest=0/autotest=1; formation=$formation/;s/HostPort=0/HostPort=0; MaxSpeed=100; MinSpeed=30/" "$game/LuaUI/skirmish.txt" >"$run/frontier.txt"
cp settings.cfg "$run/test.cfg"
cd "$run"
timeout -k 5 180 ./spring-headless --isolation --only-local --config "$run/test.cfg" "$run/frontier.txt" >"$log" 2>&1 || { tail -25 "$log"; exit 1; }
grep -E 'FRONTIER |CALDERA TEST' "$log"
if grep -E 'Error:|Fatal:|stack traceback|FRONTIER FAILURE|CALDERA TEST TIMEOUT' "$log" | grep -vF 'Could not finalize groundFX texture atlas.'; then
    exit 1
fi
grep -Fq 'FRONTIER PASS' "$log"
grep -Fq 'CALDERA TEST COMPLETE' "$log"
