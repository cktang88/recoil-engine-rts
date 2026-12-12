#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .runtime
tmp=$(mktemp -d "$PWD/.runtime/bundle.XXXXXX")
zip -q -r "$tmp/CalderaCommand.zip" games maps play.sh play.cmd play.command tools/macos.sh tools/check-render.sh settings.cfg README.md docs/macos.md docs/screenshots docs/concepts
unzip -qt "$tmp/CalderaCommand.zip"
mv "$tmp/CalderaCommand.zip" .runtime/CalderaCommand.zip
rmdir "$tmp"
