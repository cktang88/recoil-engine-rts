# Sourced by play.sh on macOS. Compatible with the system Bash 3.2.
# Use the exact Recoil release with the community MacEGLBridge patches.
if [[ $(uname -m) != arm64 ]]; then
    if [[ $(sysctl -n sysctl.proc_translated 2>/dev/null || true) == 1 ]]; then
        exec /usr/bin/arch -arm64 /bin/bash "$root/play.sh" "$@"
    fi
    echo "The experimental Mac engine requires an Apple Silicon Mac." >&2
    exit 1
fi
mac_version=$(sw_vers -productVersion)
if (( ${mac_version%%.*} < 26 )); then
    echo "This Recoil binary requires macOS 26 or later. Found $mac_version." >&2
    exit 1
fi

# Keep older engines and user preferences intact when changing builds.
release=macos-2026.09.03-test1
engine="$root/.runtime/$release"
mkdir -p "$root/.runtime"

fetch_verified() {
    local url=$1 output=$2 digest=$3
    curl --proto '=https' --proto-redir '=https' -fL --retry 2 "$url" -o "$output"
    if ! printf '%s  %s\n' "$digest" "$output" | shasum -a 256 -c -; then
        echo "Download failed SHA-256 verification. Installation stopped." >&2
        exit 1
    fi
}

check_mac_files() {
    local dir=$1 file
    for file in spring spring-headless base/springcontent.sdz mesa/lib/libEGL.1.dylib \
        lib/libSDL3.dylib mesa/lib/libgallium-26.3.0.dylib \
        mesa/lib/libvulkan_kosmickrisp.dylib mesa/share/vulkan/icd.d/kosmickrisp_mesa_icd.aarch64.json; do
        if [[ ! -s "$dir/$file" ]]; then
            echo "Incomplete Mac runtime in $dir (missing $file)." >&2
            return 1
        fi
    done
}

if [[ ! -d "$engine" ]]; then
    echo "Installing the experimental Apple Silicon build from tomjn/RecoilEngine ($release)."
    stage=$(mktemp -d "$root/.runtime/mac-install.XXXXXX")
    trap 'rm -rf -- "$stage"' EXIT
    # The ARM64 compression filter requires a recent 7-Zip. Use a pinned
    # standalone extractor, without Homebrew or changes outside .runtime.
    fetch_verified https://github.com/ip7z/7zip/releases/download/26.06/7z2606-mac.tar.xz \
        "$stage/7zip.tar.xz" b6f17920b4240940461dac8ef4009891881ac44d2a5ead625ede2ec8472185dd
    tar -xf "$stage/7zip.tar.xz" -C "$stage" 7zz
    fetch_verified "https://github.com/tomjn/RecoilEngine/releases/download/$release/recoil_2026.09.03_arm64-macos.7z" \
        "$stage/recoil.7z" e12524f5e54092b0817d31bb16a66410ab46130f740d6e58d2668c05a7f1859f
    "$stage/7zz" x -y "$stage/recoil.7z" "-o$stage/engine"
    check_mac_files "$stage/engine"
    chmod +x "$stage/engine/spring" "$stage/engine/spring-headless"
    mv "$stage/engine" "$engine"
    rm -rf -- "$stage"
    trap - EXIT
else
    check_mac_files "$engine"
fi
# MacEGLBridge supplies its own Mesa settings and Vulkan driver manifest.
# Do not inherit a separately installed Vulkan SDK or OpenGL override.
unset GALLIUM_DRIVER VK_DRIVER_FILES VK_ICD_FILENAMES MESA_GL_VERSION_OVERRIDE MESA_GLSL_VERSION_OVERRIDE
