#!/usr/bin/env bash
# Validate outcomes as well as the return status. Run with no other game open.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .runtime
formation=${1:-armada}
case "$formation" in
    patrol) size=10 ;;
    armada) size=22 ;;
    legion) size=42 ;;
    *) echo "Choose patrol, armada or legion" >&2; exit 1 ;;
esac
log=$(mktemp "$PWD/.runtime/skirmish.XXXXXX")
echo "Recoil log: $log"
timeout -k 10 300 ./play.sh --test "$formation" "${2:-needle}" > "$log" 2>&1 || { tail -n 20 "$log"; exit 1; }
grep -Fq "[Caldera Command], Deployed armies, $size, $size" "$log"
grep -Fq '[Caldera Command], Relay,' "$log"
# The full opening must exercise every combat and support class.
if [[ $formation == armada ]]; then
    for class in wisp strider bastion lance mite kiln needle arc mender aegis tempest titan pike jackal lynx locust anvil harrow breaker warden skate osprey; do
        grep -Fq "[Caldera Command], Active, $class" "$log" || { echo "Inactive class $class"; exit 1; }
    done
fi
for team in 0 1; do
    for kind in extractor generator factory; do
        grep -Fq "[Caldera Command], Built, $kind, team, $team," "$log"
    done
    grep -Eq "\[Caldera Command\], Produced, [a-z]+, team, $team, time, [0-9]+, line, 0$" "$log"
    grep -Eq "\[Caldera Command\], Produced, [a-z]+, team, $team, time, [0-9]+, line, [1-9]" "$log"
done
grep -E '\[Caldera Command\], Winner, [01], reason, [12], time, [0-9]+, score, [0-9]+, [0-9]+, kills, [1-9][0-9]*, [1-9]' "$log"
grep -F 'CALDERA TEST COMPLETE' "$log"
# The headless GL stub cannot allocate the ground flash texture atlas.
if grep -E 'Error:|Fatal:|stack traceback|CALDERA TEST TIMEOUT' "$log" | grep -vF 'Could not finalize groundFX texture atlas.'; then
    exit 1
fi
