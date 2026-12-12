# Caldera Command on Apple Silicon

**Experimental, single-player.** Use an Apple Silicon Mac running macOS 26 or later. The Mac package and installation logic have been checked from Linux. Caldera's rendering, input and performance on Mac still need hardware validation.

## Running the build

Extract the game to a writable folder. Double-click `play.command`, or open Terminal in that folder and run `bash play.command`. The launcher downloads the pinned ARM64 [7-Zip extractor](https://github.com/ip7z/7zip/releases/tag/26.06) and [community Recoil test build](https://github.com/tomjn/RecoilEngine/releases/tag/macos-2026.09.03-test1), verifies their SHA-256 digests before extraction and keeps the engine in `.runtime/macos-2026.09.03-test1`. After installation the game works offline. No Homebrew, BAR lobby or Xcode installation is required for this route.

The community build lacks Developer ID signing and notarization. macOS may block it. Review the source and publisher before deciding whether to allow it in Privacy & Security. The launcher leaves system security settings and quarantine attributes alone.

Run the following commands separately with other copies closed.

| Command | What it does |
| --- | --- |
| `bash play.command --install` | Install the runtime without starting a game |
| `bash play.command --check` | Run the graphical client, deploy an Armada on Needle Pass, focus the central relay, quit after 40 simulation seconds and check the log |
| `bash play.command --test armada caldera` | Run a headless AI match on Caldera Basin, independent of graphics |
| `bash play.command` | Open the deployment menu |

The check uses a separate configuration. Look for `Graphical skirmish passed.` in Terminal. The runtime folder contains `render-check.log` for the check and `infolog.txt` for the last engine run. A passing log confirms that the rendering paths initialized and the skirmish progressed. Inspect the image as well. A shader can compile and still draw the wrong colors or depth.

Start at `MacRenderScale = 1` and `LoadingMT = 0` in `caldera.cfg`. The former reduces Retina memory pressure. The latter avoids a [loading crash](https://github.com/beyond-all-reason/RecoilEngine/issues/3778). To try sharper text after a stable match, set `MacRenderScale = 1.5` while the game is closed. The upstream BAR benchmark exceeded 11 GiB at scale 2. Caldera has different assets and no Mac benchmark yet.

## Four Mac port options

| Project | Graphics approach | Fit for Caldera Command |
| --- | --- | --- |
| [Recoil macOS integration](https://github.com/beyond-all-reason/RecoilEngine/pull/3271) | Mesa Zink → KosmicKrisp → Metal | **Selected for the experimental launcher.** The [community build](https://github.com/tomjn/RecoilEngine/releases/tag/macos-2026.09.03-test1) matches Recoil 2026.09.03 and preserves our OpenGL rendering path. |
| [RecoilEngine Apple Silicon](https://github.com/benbreen/RecoilEngine-AppleSilicon) | Mesa Zink → KosmicKrisp → Metal | Useful reference for deterministic math and packaging. Its documented engine version predates Caldera's pinned release. |
| [BAR Apple Silicon](https://github.com/yeojuny/bar-lobby-apple-silicon) | Mesa Zink → MoltenVK → Metal | An alternative Vulkan-to-Metal implementation with a BAR-specific launcher and different engine versions. |
| [BAR Metal4](https://github.com/yeojuny/BAR-Metal4) | Direct Metal 4 rendering | Its [rendering adapters](https://github.com/beyond-all-reason/RecoilEngine/issues/3618) target BAR. Caldera's custom shaders and Lua rendering would need separate integration. |

## Why use this port?

Caldera's eight shader files and one inline vertex shader use GLSL 150 compatibility. The HUD and model renderer depend on functions including `gl.BeginEnd`, `gl.UnitPiece`, `gl.CopyToTexture` and `gl.RenderToTexture`. Apple's legacy OpenGL implementation offers core profiles for modern contexts. It cannot supply the compatibility profile these shaders expect. [GLFW's macOS notes](https://www.glfw.org/docs/latest/compat_guide.html#compat_osx) and [Recoil's context setup](https://github.com/beyond-all-reason/RecoilEngine/blob/2026.09.03/rts/Rendering/GlobalRendering.cpp) describe the mismatch.

The [MacEGLBridge integration](https://github.com/beyond-all-reason/RecoilEngine/pull/3271) keeps Recoil and the game's OpenGL calls intact. Mesa EGL creates the context. Zink implements OpenGL over Vulkan, KosmicKrisp maps Vulkan to Metal, and SDL presents through Metal. The package bundles Mesa 26.3.0. Recoil uses its [own driver setup](https://github.com/tomjn/RecoilEngine/blob/40c5c99fc4962e96f90af4c31859c937bb3c22be/rts/Rendering/GL/MacEGLBridge.cpp). The launcher clears conflicting graphics overrides only in the game process.

The [source build guide](https://github.com/tomjn/RecoilEngine/blob/40c5c99fc4962e96f90af4c31859c937bb3c22be/coding-agents/MACOS_BUILD.md) mentions macOS 15. The downloaded `spring`, `spring-headless` and bundled KosmicKrisp dylib all declare a macOS 26.0 deployment target in their Mach-O `LC_BUILD_VERSION` records. This determines the launcher's minimum. Supporting an earlier OS requires a separate build and validation of its entire dependency chain.

Related work includes [upstream packaging](https://github.com/beyond-all-reason/RecoilEngine/pull/3544), [Metal presentation](https://github.com/beyond-all-reason/RecoilEngine/pull/3780) and [Spring's older Mac bundle support](https://github.com/spring/spring). Switching to Spring would require revalidating the Recoil API, game scripts and graphics.

## Effort and release gates

These are planning ranges for one experienced engineer with Mac hardware and access to signing credentials. Each row estimates additional effort. The initial launcher and diagnostic are included in this repository.

| Milestone | Effort | Exit criteria |
| --- | ---: | --- |
| First hardware check | 1–3 days | Install on a clean Apple Silicon Mac. Confirm the headless match, Zink, KosmicKrisp, SDL Metal, visible HUD, terrain, lighting and a clean exit. |
| Playable test build | 3–7 days | Finish both maps, switch maps, test mouse and trackpad controls, Retina scaling, sound, terrain edits, production, restart and relaunch offline. Fix localized issues. |
| Supported distribution | 2–5 weeks | Rebuild and pin dependencies, audit distribution licenses, sign and notarize the app, test a clean install and upgrades, automate regression checks, profile frame times and memory during a Legion match on at least two Apple GPU generations. |
| If the bridge needs engine or driver fixes | 2–6 weeks contingency | Reproduce each failing pass with a minimal scene, patch the appropriate upstream component, and rerun the same two-map suite. |

Budget roughly **3–7 engineer-weeks** for a supported package if the bridge works. Signing enrollment, upstream review time, Intel support and multiplayer are outside the estimate. A direct Metal renderer is a separate project. Allow 1–2 weeks to assess the Metal4 fork against Caldera, then roughly 3–6 engineer-months for a game-specific prototype if its rendering adapters are reusable. A general Recoil backend covering arbitrary Lua shaders, resources, state, terrain, shadows and effects could take 12–24+ engineer-months. The prototype estimate must be revisited after testing the material, terrain-depth and post-processing passes.
