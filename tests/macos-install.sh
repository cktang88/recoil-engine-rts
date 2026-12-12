#!/usr/bin/env bash
# Linux integration test of the Mac installer. Fetch the real pinned archives,
# substitute only the extractor executable, and never run any Mach-O code.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(uname -s) == Linux ]] || { echo "On a Mac run ./play.command --check instead."; exit 1; }
export NATIVE_7Z=$(type -P 7zz || type -P 7z)
export NATIVE_TAR=$(type -P tar)
[[ -n "$NATIVE_7Z" && -n "$NATIVE_TAR" ]]
mkdir -p .runtime
tmp=$(mktemp -d "$PWD/.runtime/test-macos.XXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
game="$tmp/Caldera Command"
mkdir -p "$game/tools" "$tmp/bin"
cp play.sh play.command settings.cfg "$game/"
cp tools/macos.sh "$game/tools/"
ln -s "$PWD/games" "$game/games"
ln -s "$PWD/maps" "$game/maps"
cd "$game"

cat >"$tmp/bin/uname" <<'SH'
#!/bin/bash
case "$1" in
    -s) echo Darwin ;;
    -m) echo "${MAC_ARCH:-arm64}" ;;
    *) exit 1 ;;
esac
SH
printf '%s\n' '#!/bin/bash' 'echo "${MAC_VERSION:-26.0}"' >"$tmp/bin/sw_vers"
cat >"$tmp/bin/tar" <<'SH'
#!/bin/bash
set -eu
"$NATIVE_TAR" "$@"
# tar -xf ARCHIVE -C STAGE 7zz
file "$4/7zz" | grep -q 'Mach-O.*arm64'
# Invoke by the original path so split 7z installations find 7z.so.
printf '%s\n' '#!/bin/bash' 'exec "$NATIVE_7Z" "$@"' >"$4/7zz"
SH
cat >"$tmp/bin/curl" <<'SH'
#!/bin/bash
printf 'tampered' >"${!#}"
SH
chmod +x "$tmp"/bin/*
export PATH="$tmp/bin:$PATH"
reject() {
    if ./play.command --install >install.log 2>&1; then exit 1; fi
    grep -Fq "$1" install.log || { cat install.log; exit 1; }
}
MAC_ARCH=x86_64 reject 'Apple Silicon'
MAC_VERSION=15.7 reject 'macOS 26'
reject 'failed SHA-256 verification'
[[ -z $(ls -A .runtime) ]]
mv "$tmp/bin/curl" "$tmp/curl-disabled"
./play.command --install
engine=.runtime/macos-2026.09.03-test1
for bin in spring spring-headless mesa/lib/libEGL.1.dylib mesa/lib/libvulkan_kosmickrisp.dylib; do
    file "$engine/$bin" | grep -q 'Mach-O.*arm64'
done
for file in games/CalderaCommand.sdd/modinfo.lua maps/{Caldera,NeedlePass,CopperDivide,RimeShelf}.sdd/mapinfo.lua; do
    test -f "$engine/$file"
done
grep -qx 'MacRenderScale = 1' "$engine/caldera.cfg"
grep -qx 'LoadingMT = 0' "$engine/caldera.cfg"
echo '# user preference' >>"$engine/caldera.cfg"
mv "$tmp/curl-disabled" "$tmp/bin/curl"
./play.command --install
grep -qx '# user preference' "$engine/caldera.cfg"
echo "Mac package, checksums, architecture, paths and offline reinstall passed. Metal requires a Mac."
