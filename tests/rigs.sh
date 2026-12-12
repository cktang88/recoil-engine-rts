#!/usr/bin/env bash
# Run an instrumented copy of the real game. Keep test-only gadgets out of
# published games and leave the player's installation and settings alone.
set -euo pipefail
cd "$(dirname "$0")/.."
./play.sh --install
run=$(mktemp -d "$PWD/.runtime/rigs.XXXXXX")
log=$run.log
trap 'cd / && rm -rf -- "$run"' EXIT
echo "Recoil rig log in $log"
base=$PWD/.runtime/engine
game=$run/games/CalderaCommand.sdd
mkdir -p "$run/games"
cp -R games/CalderaCommand.sdd "$game"
cp tests/rigs.lua "$game/LuaRules/Gadgets/strategy.lua"
mkdir "$run/maps"
cp -R maps/Caldera.sdd "$run/maps/"
# Observe the actual primary flash call, independently of the projectile.
sed -i '1i\local emit=EmitSfx\nlocal function EmitSfx(p,fx)\n if fx==1024 then Spring.SetUnitRulesParam(unitID,"testFlash",p) end\n return emit(p,fx)\nend' "$game/scripts/machine.lua"
cp -R "$base"/{base,spring-headless,fonts,luaui.lua,LuaUI} "$run/"
sed 's/MapName=Needle Pass/MapName=Caldera/;s/autotest=0/autotest=1/;s/HostPort=0/HostPort=0; MaxSpeed=100; MinSpeed=30/' "$game/LuaUI/skirmish.txt" >"$run/rigs.txt"
cp settings.cfg "$run/test.cfg"
cd "$run"
timeout -k 5 90 ./spring-headless --isolation --only-local --config "$run/test.cfg" "$run/rigs.txt" >"$log" 2>&1 || { tail -25 "$log"; exit 1; }
grep -E 'RIG |CALDERA TEST' "$log"
if grep -E 'Error:|Fatal:|stack traceback|RIG FAILURE|CALDERA TEST TIMEOUT' "$log" | grep -vF 'Could not finalize groundFX texture atlas.'; then
    exit 1
fi
grep -Fq 'RIG PASS' "$log"
grep -Fq 'CALDERA TEST COMPLETE' "$log"
