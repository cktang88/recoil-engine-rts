#!/bin/bash
# Finder starts .command files outside the game directory.
cd "$(dirname "$0")" || exit 1
exec /bin/bash ./play.sh "$@"
