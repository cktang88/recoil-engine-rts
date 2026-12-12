#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
platform=$(uname -s)
engine="$root/.runtime/engine"
if [[ $platform == Darwin ]]; then
    source "$root/tools/macos.sh"
elif [[ ! -x "$engine/spring" || ! -x "$engine/spring-headless" ]]; then
    if [[ $(uname -sm) != 'Linux x86_64' ]]; then
        echo "Use Linux x86-64 or macOS 26+ on Apple Silicon. See README.md." >&2
        exit 1
    fi
    mkdir -p "$engine"
    archive="$root/.runtime/recoil.7z"
    # The unpacked Linux 7z binary locates 7z.so relative to argv[0].
    if ! extractor=$(type -P 7z || type -P 7zz || type -P 7za); then
        echo "Install 7-Zip (7zip or p7zip-full) first." >&2
        exit 1
    fi
    digest=f4323cce98b522047f38019974ac4d6ee57df4c8ed1ef3a406f7b8a99813a205
    if [[ ! -f "$archive" ]] || ! echo "$digest  $archive" | sha256sum --status -c -; then
        curl -fL --retry 2 https://github.com/beyond-all-reason/RecoilEngine/releases/download/2026.09.03/recoil_2026.09.03_amd64-linux.7z -o "$archive"
    fi
    echo "$digest  $archive" | sha256sum -c -
    "$extractor" x -y "$archive" "-o$engine"
fi
cd "$engine"
for folder in games/CalderaCommand.sdd maps/Caldera.sdd maps/NeedlePass.sdd maps/CopperDivide.sdd maps/RimeShelf.sdd; do
    if [[ ! -e "$folder" || -L "$folder" ]]; then
        ln -sfn "$root/$folder" "$folder"
    fi
done
seed_config() {
    cp "$root/settings.cfg" "$1"
    if [[ $platform == Darwin ]]; then
        printf '\nMacRenderScale = 1\nLoadingMT = 0\n' >> "$1"
    fi
}
if [[ ! -f caldera.cfg ]]; then seed_config caldera.cfg; fi
if [[ ${1:-} == --install ]]; then exit 0; fi
binary=spring
script="$root/games/CalderaCommand.sdd/LuaUI/skirmish.txt"
if [[ ${1:-} == --check ]]; then
    seed_config render-check.cfg
    sed 's/MapName=[^;]*/MapName=Needle Pass/;s/autotest=0/autotest=0; rendercheck=1/' "$script" >render-check.txt
    exec /bin/bash "$root/tools/check-render.sh"
fi
if [[ ${1:-} == --test || ${1:-} == --map ]]; then
    if [[ $1 == --map ]]; then
        map=${2:-copper}
        formation=armada
    else
        map=${3:-needle}
        formation=${2:-armada}
    fi
    case "$formation" in
        patrol|armada|legion|corps|army) ;;
        *) echo "Use --test patrol, armada, legion, corps or army" >&2; exit 1 ;;
    esac
    case "$map" in
        needle) battlefield="Needle Pass" ;;
        caldera) battlefield=Caldera ;;
        copper) battlefield="Copper Divide" ;;
        rime) battlefield="Rime Shelf" ;;
        *) echo "Use needle, caldera, copper or rime" >&2; exit 1 ;;
    esac
    if [[ $1 == --map ]]; then
        sed "s/MapName=[^;]*/MapName=$battlefield/" "$script" >field.txt
        script="$engine/field.txt"
    else
        binary=spring-headless
        script="$engine/test.txt"
        sed "s/MapName=[^;]*/MapName=$battlefield/;s/autotest=0/autotest=1; formation=$formation/;s/HostPort=0/HostPort=0; MaxSpeed=100; MinSpeed=30/" "$root/games/CalderaCommand.sdd/LuaUI/skirmish.txt" > "$script"
    fi
fi
config="$engine/caldera.cfg"
if [[ $binary == spring-headless ]]; then
    config="$engine/test.cfg"
    seed_config "$config"
fi
exec "./$binary" --isolation --only-local --config "$config" "$script"
