#!/usr/bin/env bash
# Fast offline suite. The separate engine tests download Recoil if needed.
set -euo pipefail
cd "$(dirname "$0")/.."
for suite in units impacts gait multigait industry orders lesson earthworks formation volleys tactics strategic frontier; do
    lua5.1 "tests/$suite.lua"
done
(cd games/CalderaCommand.sdd && lua5.1 ../../tests/roster_ui.lua)
python3 tests/geometry.py
python3 tests/terrain.py
