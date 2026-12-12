#!/usr/bin/env bash
# Run the graphical Recoil client in its own virtual display, without audio
# hardware. Keep logs and optional screenshots for visual review.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .runtime
result=$(mktemp -d "$PWD/.runtime/graphics.XXXXXX")
log="$result/engine.log"
echo "Graphics test artifacts in $result"
for prerequisite in Xvfb xdotool; do
    command -v "$prerequisite" >/dev/null || { echo "Missing $prerequisite"; exit 1; }
done
./play.sh --install
Xvfb -displayfd 3 -screen 0 1440x900x24 -nolisten tcp -noreset 3>"$result/display" >"$result/xserver.log" 2>&1 &
server=$!
game=
cleanup_graphics() {
    if [[ -n "$game" ]]; then
        kill -TERM "$game" 2>/dev/null || true
        wait "$game" 2>/dev/null || true
    fi
    kill -TERM "$server" 2>/dev/null || true
}
trap cleanup_graphics EXIT
for _ in {1..60}; do
    if [[ -s "$result/display" ]]; then break; fi
    sleep .1
done
[[ -s "$result/display" ]] || { cat "$result/xserver.log"; exit 1; }
export DISPLAY=":$(cat "$result/display")" ALSOFT_DRIVERS=null XDG_CACHE_HOME="$PWD/.runtime/cache"
./play.sh --map needle >"$log" 2>&1 &
game=$!
bad='Error:|Fatal:|stack traceback|native shading fallback|terrain light fallback|bloom disabled|screen effects (disabled|unavailable)'
wait_for_graphics() {
    local deadline=$((SECONDS+200))
    until [[ $(grep -Fc "$1" "$log" || true) -ge ${2:-1} ]]; do
        if ! kill -0 "$game" 2>/dev/null || grep -Eq "$bad" "$log" || (( SECONDS>deadline )); then
            echo "Failed waiting for $1"
            tail -n 22 "$log"
            return 1
        fi
        sleep .5
    done
}
snapshot_graphics() {
    if command -v import >/dev/null; then
        import -window root -crop "${w}x${h}+0+0" -quality 96 "$result/$1.jpg"
    fi
}
wait_for_graphics "CALDERA command online"
wait_for_graphics "CALDERA mesh tier, 1,"
wait_for_graphics "CALDERA contours online"
sleep 1
window=$(xdotool getwindowfocus)
read -r w h < <(xdotool getwindowgeometry --shell "$window" | awk -F= '/^WIDTH=/{w=$2} /^HEIGHT=/{print w,$2}')
snapshot_graphics deployment
factoryEvents=1
if [[ ${CALDERA_TUTORIAL:-0} == 1 ]]; then
    factoryEvents=2
    # Run the lesson without skipping any objective, then verify that we
    # can still deploy and play the normal skirmish from the same session.
    [[ "$w" == 1280 && "$h" == 800 ]] || { echo "Tutorial test needs 1280x800"; exit 1; }
    lesson_click() {
        xdotool mousemove --window "$window" "$1" "$2"
        sleep .55
        xdotool click "${3:-1}"
        sleep .75
    }
    lesson_step() {
        wait_for_graphics "CALDERA tutorial, $1,"
        sleep .65
    }
    lesson_click 266 674
    lesson_step 1
    snapshot_graphics tutorial
    lesson_click 640 310
    lesson_step 2
    lesson_click 572 50
    lesson_step 3
    xdotool mousemove --window "$window" 850 440
    sleep .6
    snapshot_graphics relay
    lesson_click 640 400 3
    lesson_step 4
    xdotool key space
    lesson_step 5
    lesson_click 305 610
    snapshot_graphics sites
    lesson_click 299 356
    lesson_step 6
    lesson_click 469 611
    lesson_click 520 356
    lesson_step 7
    lesson_click 621 607
    lesson_click 772 356
    lesson_step 8
    wait_for_graphics "CALDERA factory online"
    sleep 1
    snapshot_graphics factory
    lesson_click 783 559
    lesson_step 9
    lesson_click 922 713
    lesson_step 10
    xdotool key x
    sleep .8
    snapshot_graphics orders
    lesson_click 291 744
    lesson_step 11
    snapshot_graphics complete
    lesson_click 1171 266
    sleep 1
fi
xdotool key g
wait_for_graphics "CALDERA mesh tier, 3,"
sleep 1
snapshot_graphics unit-scale
xdotool key v
sleep .8
snapshot_graphics silhouettes
if [[ ${CALDERA_ROSTER:-0} == 1 ]]; then
    # Number row opens a live machine from the overview, resetting the orbit.
    index=0
    for key in 1 2 3 4 5 6 7 8 9 0 minus equal shift+1 shift+2 shift+3 shift+4 shift+5 shift+6 shift+7 shift+8 shift+9 shift+0; do
        index=$((index+1))
        xdotool key "$key"
        sleep 3
        snapshot_graphics "$(printf 'unit-%02d' "$index")"
    done
else
    xdotool key g
fi
xdotool key v
sleep .6
xdotool key Return
sleep 2
# Focus the middle relay at the default resolution, see combat without HUD.
if [[ "$w" == 1280 && "$h" == 800 ]]; then
    # Reserve alloy for terrain and construction. Allow the opening
    # squad to clear the site before placing the factory.
    click_hud() {
        xdotool mousemove --window "$window" "$1" "$2"
        sleep .6
        xdotool click 1
        sleep .6
    }
    click_map() {
        # World coordinates of the northern base sites on the 12 × 12 map.
        local px py
        read -r px py < <(awk -v x="$1" -v z="$2" 'BEGIN {
            s=1280/1360
            print int((24+x*206/6144)*s+0.5),int(800-(24+(1-z/6144)*206)*s+0.5)
        }')
        click_hud "$px" "$py"
    }
    sleep 2
    click_hud 1199 642
    click_hud 290 561
    click_hud 516 323
    wait_for_graphics "CALDERA terrain order, RAISE    /    WORK STARTED"
    wait_for_graphics "CALDERA dynamic light, launch"
    click_hud 634 606
    click_map 1428 2220
    click_hud 303 608
    click_map 1020 2220
    click_map 1212 2220
    xdotool mousemove --window "$window" 640 400
    xdotool click --repeat 5 --delay 480 4
    wait_for_graphics "CALDERA factory online" "$factoryEvents"
    click_hud 818 562
    wait_for_graphics "CALDERA factory selected" "$factoryEvents"
    xdotool mousemove --window "$window" 640 400
    sleep .7
    snapshot_graphics industry
    xdotool mousemove --window "$window" 640 51
    sleep .4
    xdotool click 3
    sleep .4
    xdotool click 1
    sleep .7
    xdotool mousemove --window "$window" 640 400
    xdotool click --repeat 2 --delay 400 4
fi
xdotool key v
wait_for_graphics "CALDERA dynamic light, rupture"
snapshot_graphics battle
xdotool key v
sleep .6
xdotool key t
wait_for_graphics "Speed set to 0.2"
xdotool key t
wait_for_graphics "Speed set to 1.0"
snapshot_graphics interface
# Exercise the actual right-drag layout before committing an order.
xdotool key ctrl+a
sleep .5
xdotool mousemove --window "$window" "$((w*3/8))" "$((h*3/8))" mousedown 3
sleep .4
xdotool mousemove --window "$window" "$((w*5/8))" "$((h/2))"
sleep .8
snapshot_graphics formation
xdotool mouseup 3
sleep .4
xdotool key Tab
sleep .8
snapshot_graphics overview
# Quit from the pause panel. Recoil must finish releasing the GL context
# before the virtual display shuts down. Inspect the log after it exits.
quit_y=$(awk -v w="$w" -v h="$h" 'BEGIN {s=w/1360; if (h/810<s) s=h/810; print int(h/2+149*s)}')
xdotool key Escape
sleep 1
xdotool mousemove --window "$window" "$((w/2))" "$quit_y"
sleep .5
xdotool click 1
wait_for_graphics "[SpringApp::Kill][9]"
wait "$game"
game=
for effect in "materials online" "optics online" "bloom online" "terrain lights online" \
              "mesh tier, 2," "dynamic light, launch" "dynamic light, impact"; do
    grep -F "CALDERA $effect" "$log"
done
if grep -E "$bad" "$log"; then exit 1; fi
echo "Graphical skirmish passed"
