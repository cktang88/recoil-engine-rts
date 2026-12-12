#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .runtime
tmp=$(mktemp -d "$PWD/.runtime/bundle.XXXXXX")
zip -q -r "$tmp/CalderaCommand.zip" games maps play.sh play.cmd settings.cfg skirmish.txt README.md docs/screenshots
unzip -qt "$tmp/CalderaCommand.zip"
mv "$tmp/CalderaCommand.zip" .runtime/CalderaCommand.zip
rmdir "$tmp"
