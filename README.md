# Caldera Command

**Frontier** is a single-player industrial RTS built on the [Recoil Engine](https://github.com/beyond-all-reason/RecoilEngine). Send a detachment to secure a valley, site factories along the new front and switch every production line to siege units. Destroy the opposing Citadel to win.

[**Download Alpha 9 · ZIP**](https://github.com/cktang88/recoil-engine-rts/archive/refs/heads/builds/alpha-9.zip) · [Launch](#launch) · [First match](#your-first-match) · [Controls](#field-controls) · [Videos](#gameplay-videos) · [Mac setup](docs/macos.md)

[![Breaker on the deployment screen with all 22 unit portraits](docs/screenshots/roster/inspect.jpg)][machines]

[**Watch the ten redesigns in Recoil · MP4**][machines] · [Compare all 22 classes](#the-22-classes) · [Design references and credits](#credits-and-visual-research)

[machines]: https://github.com/cktang88/recoil-engine-rts/raw/refs/heads/main/docs/videos/machines.mp4

**Alpha 9** brings ten machines close to the scale of their Zero-K counterparts, with our own armor plates, worn enamel and dark metal joints. Anvil alternates two barrels. Breaker lowers its three-barrel mount into the deck when moving. [Preview a terrain edit](#terrain) to see exactly where a ridge or ramp will go.

Choose **Armada** to field one of every class immediately. Click the lower row of portraits or hold **Shift** and press **1–0** to inspect the redesigned units. **V** hides the interface, dragging rotates the camera and the wheel zooms.

| Pike · fast pursuit tank | Jackal · short-range thermal car |
| --- | --- |
| ![Pike](docs/screenshots/roster/pike.jpg) | ![Jackal](docs/screenshots/roster/jackal.jpg) |
| **Lynx · bipedal raider** | **Locust · six-legged EMP platform** |
| ![Lynx](docs/screenshots/roster/lynx.jpg) | ![Locust](docs/screenshots/roster/locust.jpg) |
| **Anvil · heavy assault tank** | **Harrow · braced riot spider** |
| ![Anvil](docs/screenshots/roster/anvil.jpg) | ![Harrow](docs/screenshots/roster/harrow.jpg) |
| **Breaker · five-round siege barrage** | **Warden · tracked flak carrier** |
| ![Breaker](docs/screenshots/roster/breaker.jpg) | ![Warden](docs/screenshots/roster/warden.jpg) |
| **Skate · surface skimmer** | **Osprey · four-rotor gunship** |
| ![Skate](docs/screenshots/roster/skate.jpg) | ![Osprey](docs/screenshots/roster/osprey.jpg) |

The screenshots and [17-second reel][machines] show the models running in Recoil. The reel uses a scripted inspection camera, fixed-rate playback and music from the game. In a match, order Harrow to **Hold**. After two seconds its chassis kneels and the side plates swing down. Send it forward to see the plates open again.

### Paint and proportions

Anvil, Breaker and Harrow in Recoil. Alpha 8 is on the top row and Alpha 9 is below. Each inspection camera fits its subject to the frame. Press **G** in deployment to see the relative sizes.

![Anvil, Breaker and Harrow before and after the scale changes](docs/screenshots/roster/finish.jpg)

### Reading the silhouettes

![The ten distant meshes in Alpha 8 and Alpha 9 from the same angle](docs/screenshots/roster/profiles.png)

These distant meshes share the same viewing angle. Each outline fills its box. The dimensions below use Recoil world units, independent of camera zoom.

| Machine | Zero-K reference | Reference W × H × L | Caldera W × H × L | Footprint in both games |
| --- | --- | --- | --- | --- |
| Anvil | Minotaur (formerly Reaper) | 43.9 × 24.6 × 53.1 | 44.6 × 25.3 × 53.7 | 4 × 4 |
| Breaker | Tremor, stowed | 44.8 × 21.6 × 59.5 | 45.1 × 22.0 × 59.2 | 4 × 4 |
| Harrow | Crab, unbraced | 63.5 × 47.9 × 61.5 | 63.6 × 47.8 × 61.6 | 4 × 4 |
| Pike | Blitz | 32.0 × 12.5 × 30.7 | 32.4 × 12.8 × 31.4 | 3 × 3 |
| Jackal | Scorcher | 30.2 × 16.4 × 40.9 | 30.2 × 16.7 × 41.4 | 2 × 2 |
| Lynx | Glaive | 19.5 × 28.8 × 10.2 | 19.5 × 28.8 × 10.2 | 2 × 2 |
| Locust | Venom | 48.8 × 21.6 × 43.8 | 48.8 × 21.7 × 43.8 | 3 × 3 |
| Warden | Ettin | 39.0 × 41.2 × 53.3 | 39.8 × 41.8 × 52.8 | 3 × 3 |
| Skate | Scalpel | 32.5 × 22.8 × 43.6 | 32.4 × 22.7 × 43.5 | 3 × 3 |
| Osprey | Nimbus | 48.8 × 24.4 × 75.5 | 49.8 × 24.4 × 75.3 | 3 × 3 |

The measurements use visible mesh bounds in aligned poses, with Lynx’s arm lowered. A stride, turret turn or raised mount changes those bounds. The reference models come from [Zero-K at 23e1d82](https://github.com/ZeroK-RTS/Zero-K/tree/23e1d82b3912c599d72509a5fa63b11b0b060023/Objects3d). The game ships original geometry. Caldera keeps its own weapon stats and collision volumes.

| Unit scale on Copper Divide | All 22 classes in the strategic view |
| --- | --- |
| ![All 22 mobile units parked at the western Citadel](docs/screenshots/roster/scale.jpg) | ![Class selectors, armor production and map overview](docs/screenshots/roster/armor.jpg) |

**For a thousand-unit battle**, choose **Frontier → Army → Deploy Fleet**. Press **Tab** to switch between the whole battlefield and your previous camera. Click a blue group to select its units, roll the wheel over a flank to zoom in, or press **F** to follow a machine.

| Alpha 5 army at deployment | Strategic view just after production starts |
| --- | --- |
| ![Five hundred friendly machines deployed around the Citadel](docs/screenshots/frontier-army.jpg) | ![Grouped icons and class totals for both armies, each at 501](docs/screenshots/frontier-strategic.jpg) |

## Gameplay videos

The following combat clips and Relay War gallery were recorded in earlier builds.

[![Titan firing its second round as the first strikes Bastion on Needle Pass](docs/screenshots/contact.jpg)][contact]

[**Watch the close-ups · 14 s · MP4**][contact] — Staged duels recorded in Recoil and slowed down to show the barrel slides, muzzle plumes and armor hits. The clip uses a separate mix of the game's sound effects.

[contact]: https://github.com/cktang88/recoil-engine-rts/raw/refs/heads/main/docs/videos/contact.mp4

[![The second wave of fire after a Bastion is destroyed](docs/screenshots/fire.jpg)][fire]

[**Explosion effects · 8 s · MP4**][fire] — See the opening flash, rising flames and cooling debris at two camera distances. This staged Recoil capture runs at two-thirds speed with the game's effects mixed into the clip.

[fire]: https://github.com/cktang88/recoil-engine-rts/raw/refs/heads/main/docs/videos/fire.mp4

| Battle for the central relay | Units in motion |
| --- | --- |
| [![Two Legion armies trading fire around the central relay in Caldera Basin](docs/screenshots/legion.webp)][legion] | [![Titan and Strider turning to fire, followed by a Tempest rocket salvo](docs/screenshots/motion.webp)][motion] |
| [**Legion skirmish · 29 s · MP4**][legion] | [**Turrets, salvos and walking cycles · 17 s · MP4**][motion] |

[legion]: https://github.com/cktang88/recoil-engine-rts/raw/refs/heads/main/docs/videos/legion.mp4
[motion]: https://github.com/cktang88/recoil-engine-rts/raw/refs/heads/main/docs/videos/motion.mp4

## Alpha 5 screenshots

| Titan · raised bridge and broad upper deck | Strider · forward sensor housing and articulated legs |
| --- | --- |
| ![Titan](docs/screenshots/frontier-titan.jpg) | ![Strider](docs/screenshots/frontier-strider.jpg) |
| **Needle · split nose and low chassis** | **Lance · forked crawler** |
| ![Needle](docs/screenshots/frontier-needle.jpg) | ![Lance](docs/screenshots/frontier-lance.jpg) |
| **Tempest · six-wheel carrier** | **Industrial expansion on Copper Divide** |
| ![Tempest](docs/screenshots/frontier-tempest.jpg) | ![Forward factories and power generators](docs/screenshots/frontier-factories.jpg) |

These five designs debuted in Alpha 5. The [generated concept study](docs/concepts/frontier.png) shows the early shape and material ideas. All images above are captured during play or deployment.

### Relay War gallery

| Choose a starting force | Original twelve-unit lineup |
| --- | --- |
| [![Deployment screen with the Titan selected](docs/screenshots/deployment.jpg)](docs/screenshots/deployment.jpg) | [![The twelve unit classes arranged around the Citadel at their in-game scale](docs/screenshots/unit-scale.jpg)](docs/screenshots/unit-scale.jpg) |
| **Power a production line** | **Reinforce a captured relay** |
| [![An extractor and a newly opened factory with its own unit queue](docs/screenshots/industry.jpg)](docs/screenshots/industry.jpg) | [![A forward factory producing reinforcements at Relay A with a rally point to the east](docs/screenshots/forward-factory.jpg)](docs/screenshots/forward-factory.jpg) |
| **Fight through Needle Pass** | **Grade a ramp** |
| [![A battle along the ridges of Needle Pass](docs/screenshots/needle-pass.jpg)](docs/screenshots/needle-pass.jpg) | [![Dragging from raised ground to the road with the Ramp tool](docs/screenshots/earthworks.jpg)](docs/screenshots/earthworks.jpg) |

## Launch

Extract the entire ZIP into a writable directory, or use the repository directly. Use a desktop with an OpenGL graphics driver. The Linux and Windows launchers download the pinned [Recoil 2026.09.03 release](https://github.com/beyond-all-reason/RecoilEngine/releases/tag/2026.09.03) from GitHub on first launch, verify its SHA-256, and install it under `.runtime`. After that you can play offline. No BAR installation, lobby or account is required.

- **Apple Silicon, macOS 26+ (experimental)** — double-click `play.command` or run `bash play.command` from the extracted folder. This downloads a checksum-pinned [community engine build](https://github.com/tomjn/RecoilEngine/releases/tag/macos-2026.09.03-test1) that runs OpenGL through Mesa and Metal. It lacks Developer ID signing and notarization. Mac hardware testing is pending. Run `bash play.command --check` for a 60-second graphical test. See the [Mac setup guide](docs/macos.md) or [compare the four Mac port options](docs/macos.md#four-mac-port-options).
- **Linux x86-64** needs Bash, curl, sha256sum and 7-Zip (`7z`, `7zz` or `7za`). On Debian or Ubuntu, install `curl` and `7zip` or `p7zip-full`. Run `./play.sh` in this folder. If an extractor dropped the executable bit, use `bash play.sh`. Use `./play.sh --install` to prepare the engine without opening a window.
- **Windows x64** needs curl.exe, Windows PowerShell and [7-Zip](https://www.7-zip.org/). Double-click `play.cmd`. The Windows engine archive has been verified. The launcher was developed on Linux and still needs a test on Windows.

The default window is 1280 × 800. To change it, close the game and adjust `XResolutionWindowed`, `YResolutionWindowed` or `Fullscreen` in `.runtime/engine/caldera.cfg` on Linux, `.runtime/windows/caldera.cfg` on Windows or `.runtime/macos-2026.09.03-test1/caldera.cfg` on Mac. The first run seeds this file from `settings.cfg`. Launching uses Recoil's isolation and local-only options. The engine log is `infolog.txt` in that same runtime directory.

## Play the tutorial

Click **Play Tutorial** under Deploy Fleet or press **J** at deployment. The lesson teaches Relay War on the current map with 1,200 alloy, manual production and a stationary rival. The clock, damage and scoring stay off. Capture, income and construction still work.

| Select the highlighted Wisp | Switch to factory production |
| --- | --- |
| [![Tutorial with the Wisp highlighted by gold brackets](docs/screenshots/tutorial.jpg)](docs/screenshots/tutorial.jpg) | [![The tutorial highlights the production selector](docs/screenshots/tutorial-factory.jpg)](docs/screenshots/tutorial-factory.jpg) |

1. **Select and move.** Left-click the Wisp in the gold brackets. Click **A** at the top of the screen to see the relay. Right-click inside its circle to send the Wisp there. The badge turns blue when you take control.
2. **Build a base.** Press **Space** to go home. Click **Extractor**, then a gold **+**. Repeat with **Generator** and **Factory**. When construction finishes, click the factory label or the **Citadel** bar above the unit cards to switch queues.
3. **Give orders.** Click a unit card to start training. Press **X** to clear your selection, then **1** to give the entire fleet the Secure order.

**Show Me** moves the camera back to the task. **Skip** advances one step. **End Lesson** returns to deployment. After the last step you can keep practicing or choose **Deployment** to set up a fresh match. Press **H** for the field guide.

## Your first match

**Copper Divide** and **Rime Shelf** open in Frontier. Each is 24 × 24 in Spring map units, or 12,288 world units per edge. That gives you four times the area of **Needle Pass** and **Caldera Basin**, the two 12 × 12 maps that open in Relay War. Both modes are available on every map. Travel speed and weapon range stay the same.

Use **Change Map** to cycle through all four maps. The game reloads at the deployment screen. Click a portrait and drag the scene to inspect any of the 22 units. Use **1–0**, **−** and **=** for the first row and **Shift + 1–0** for the second. The left and right arrows cycle through every class. Use the wheel to zoom. Press **V** to hide the menu and center the camera on the machine.

**Press G for Unit Scale.** The deployment camera pulls back to show all 22 machines on their starting pads. Drag to orbit, use the wheel to zoom and click a machine or its name to inspect it. **V** hides the names and controls. **G** returns to the menu. This view always shows the full roster before you deploy, including reserve classes in Patrol.

### Frontier

Start with **Armada** (22 per side), **Corps** (120, the default) or **Army** (500). Pick Cadet, Standard or Veteran and press **Enter**. Your blue Vanguard starts on **Secure** with automatic unit production. The orange Sovereign builds its own mines, power grid and factories.

1. **Choose a mining district.** Press **Tab** and select **Extractor**. Click a gold deposit to mine it or drag a box over several deposits on the terrain or minimap. Copper Divide has 116 deposits and Rime Shelf has 112. The letters A–E are navigation and priority markers. They award no points.
2. **Extend your reach.** Cyan deposits are pending surveys. Up to five nearby eligible ground units on Secure move to the first remote site. Other sites can start as soon as they have funds and support. Give a squad **1** if nobody is on Secure. Click a pending site with Extractor to cancel it or use **Surveys / Clear**. A stalled request moves to the back after 75 seconds.
3. **Power a forward base.** Click **Generator** or **Factory**, then click clear, level ground within 720 units of a friendly ground force, Citadel or completed building. Cyan means the footprint fits. Keep the site clear of ore, units and nearby enemies. Hold **Shift** to place more. **Auto Build** delegates expansion, generators and factories. It starts off and respects your surveys.
4. **Plan the offensive.** Ctrl-click the plan name above the unit cards to change every line and set the plan for future factories. Use **2** to defend outposts. Select a force and press **3** to strike the enemy Citadel. With nothing selected, the order also applies to reinforcements. Your Citadel must survive.

| Box-select a district on Rime Shelf | 15 pending surveys after release |
| --- | --- |
| ![Gold ore and minimap selection](docs/screenshots/frontier-ore.jpg) | ![Cyan ore marks the queued sites](docs/screenshots/frontier-surveys.jpg) |

![A cyan factory footprint marks a clear building site on Copper Divide](docs/screenshots/frontier-placement.jpg)

### Relay War

Both sides start with the same force. **Patrol** fields ten units and leaves the gunships, radar carriers, rocket carriers and Titans for production. **Armada** starts with one of each class. **Legion** deploys 42 units per side, including a screen of nine Mites. Choose **Cadet**, **Standard** or **Veteran** and press **Enter**. Your blue Vanguard fleet starts with **Secure** and automatic production. The orange Sovereign fleet's build plan, mobilization delay, income and willingness to attack your base depend on difficulty.

1. **Take three relays.** Keep an unstunned ground unit in the marked circle. Up to three units accelerate capture. Opposing forces inside the circle freeze progress. Enemy ownership breaks at neutral before a takeover.
2. **Select a priority.** Right-click a relay diamond in the top bar. A cyan line marks it. Autonomous squads weight this sector more heavily, then release excess units to other fronts. Right-click it again to clear. Left-click to jump there.
3. **Build your economy.** Click **Extractor** above the fleet orders, then click a gold site in the world or on the minimap. Build a second extractor, a generator and a factory as funds allow. The Citadel trains reinforcements while you build.
4. **Win by territory or by destroying the enemy Citadel.** Holding 3, 4 or 5 relays earns 1, 2 or 3 points per second. First to 480 wins. Choose New Skirmish after the result to play again.

## Industry and production

Frontier starts with **1,150 alloy**, **3 power** and **24 alloy per second**. A fully powered mine adds 12 per second. Mobile units train in half the times listed in the class table. The limit is **600 mobile units per side**, including queued units.

In Relay War, you start with **420 alloy** and **3 power**. Your Citadel earns 7 alloy per second, and each relay adds 2 per second. The limit is **52 per side**.

Construction spends alloy when a building starts. Pending surveys cost nothing. Escape or right-click cancels placement.

| Structure | Alloy | Time | Grid | Function |
| --- | ---: | ---: | --- | --- |
| Extractor | 80 | 7 s | Uses 1 | Produces 12 alloy/s in Frontier or 6 in Relay War at full power |
| Generator | 110 | 9 s | Adds 6 | Restores output or supports expansion |
| Factory | 210 | 14 s | Uses 3 | Trains any of the 22 classes in parallel with your other lines |

In Relay War, each base has two sites of each type. Each relay unlocks an additional extractor and factory site while you hold it. Losing the relay leaves existing construction and buildings in your hands. The enemy can destroy them, including during construction. The current relay owner can rebuild on a cleared site.

The power readout shows demand divided by capacity. If demand exceeds supply, extractors and factories run at the available fraction. For instance, one extractor and one factory on the initial grid run at 75%. The combined extractor income rounds down to whole alloy. The Citadel has independent power. A disabled building temporarily stops working and drops off the grid.

**Manage a line** by clicking its building or label. Click the name above the production cards to cycle between the Citadel and finished factories. Right-click that name to move the camera there. Use **Set Rally** and click terrain or the minimap to route new units through a waypoint before they follow fleet orders. **Clear** removes the waypoint for future units.

In a skirmish, each line starts on Auto. Click the plan name to cycle through Balanced, Raiding, Siege, Titan, Air Wing and Armored. Changing plan enables Auto. It spends only when that line is empty and keeps 90 alloy in reserve. Toggle Auto off for manual control. Use the tabs, **B** or **Shift+B** to browse classes, click a portrait to buy a unit or click a queue slot for a full refund. Losing a factory refunds its outstanding unit orders. Each line holds eight orders. A completed unit waits if all exits are blocked.

## Terrain

To build your first embankment, click **Raise** above the building cards and move the pointer over open ground near your Citadel. The grid shows the proposed surface. **Cyan adds soil, amber cuts it away and red means you can’t build there.** Check the height change at the top of the screen, then click to start. A timer marks the work until the ground settles.

| Before | Raise preview |
| --- | --- |
| ![Flat ground at Caldera Basin](docs/screenshots/terrain/before.jpg) | ![Cyan wireframe over proposed ridge](docs/screenshots/terrain/preview.jpg) |
| **Completed embankment** | **Ramp preview** |
| ![The same ground after raising it by 32 units](docs/screenshots/terrain/after.jpg) | ![Ramp joins the crest to the surrounding ground](docs/screenshots/terrain/ramp.jpg) |

- **Raise** and **Lower** change the ground by up to 32 units per order. The brush has a 128-unit radius with a smooth edge.
- **Level** grades the area toward the height you click. Pick a point on the surface you want to extend.
- **Ramp** joins two elevations. Drag from the crest to the low ground and release when the preview looks right. The HUD shows length and endpoint heights. Valid lengths are 96 to 512 units.
- **Shift** keeps a tool active for another order. **Right-click** or **Esc** cancels the preview. Each accepted order costs **60 alloy** and takes **four seconds**. Start within 450 world units of a friendly ground unit or structure.

The tools change Recoil's heightmap in eight steps. Existing foundations stay protected, and overlapping projects must wait. Brush edits stop at 64 units above or below the starting surface. Slope limits and the per-order height cap can leave a steep cliff impassable. Heavy impacts can also leave craters. A new skirmish resets the terrain.

## The 22 classes

Build times are for Relay War at full power. In Frontier, a Strider takes 3 seconds and a Titan takes 13.5 seconds.

| Unit | Class and use | HP | Speed | Alloy | Build | Full / medium / distant triangles |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Mite | Micro raider. Run past heavy units to take undefended relays. | 155 | 176 | 24 | 2 s | 19,090 / 5,970 / 1,602 |
| Wisp | Twin-fan skirmisher. Chase vulnerable targets and intercept gunships. | 350 | 132 | 50 | 4 s | 20,876 / 6,248 / 1,654 |
| Strider | Bipedal line mech. Three-round bursts against ground and air. | 880 | 90 | 95 | 6 s | 42,692 / 12,944 / 3,520 |
| Kiln | Riot walker. Clear clustered ground units at close range. | 1,240 | 78 | 110 | 7 s | 48,884 / 14,649 / 3,853 |
| Needle | Wheeled sharpshooter. Fires a single high-damage beam, then reloads for 5.5 seconds. | 405 | 98 | 130 | 8 s | 31,408 / 9,524 / 2,596 |
| Arc | EMP gunship. Disables lighter units in groups without dealing hull damage. Cannot capture. | 460 | 156 | 125 | 8 s | 21,788 / 6,532 / 1,736 |
| Mender | Field repair drone. Restores up to 65 HP per second to one nearby ally. | 405 | 103 | 80 | 5 s | 20,900 / 6,240 / 1,656 |
| Aegis | Wheeled defense radar. Reduces incoming damage to other nearby units by 35%. | 1,560 | 65 | 210 | 12 s | 33,872 / 10,724 / 2,912 |
| Bastion | Armored six-legged assault walker. Anchors an advance. | 2,450 | 54 | 190 | 11 s | 46,880 / 14,636 / 3,998 |
| Lance | Siege crawler. Indirect area fire from behind the line. | 530 | 62 | 145 | 9 s | 43,132 / 12,976 / 3,452 |
| Tempest | Six-wheel rocket carrier. Six guided rockets per salvo, with the longest reach in the fleet. | 1,420 | 54 | 260 | 15 s | 48,556 / 14,566 / 3,884 |
| Titan | Superheavy walking platform. Slow twin volleys and a crewed bridge. | 6,800 | 42 | 560 | 27 s | 62,132 / 18,732 / 5,022 |
| Pike | Pursuit tank. Chase damaged armor with a quick beam. | 510 | 141 | 72 | 5 s | 26,976 / 8,104 / 2,164 |
| Jackal | Thermal car. Close to short range for four heat pulses. | 395 | 164 | 55 | 4 s | 22,448 / 7,202 / 1,826 |
| Lynx | Light raider mech. Harass mines in fast groups. | 275 | 152 | 39 | 3 s | 30,328 / 9,218 / 2,530 |
| Locust | Shock spider. Disable a cluster with EMP. | 650 | 111 | 90 | 6 s | 42,464 / 12,850 / 3,405 |
| Anvil | Assault tank. Push into a defended lane. | 3,450 | 49 | 255 | 14 s | 30,636 / 9,188 / 2,436 |
| Harrow | Riot spider. Brace on Hold and lob shells into crowds. | 2,910 | 45 | 295 | 17 s | 55,816 / 16,827 / 4,486 |
| Breaker | Tracked artillery. Fire a five-round barrage out to 850 units. | 1,870 | 36 | 405 | 22 s | 37,340 / 11,222 / 2,984 |
| Warden | Flak carrier. Escort armor against Arc and Osprey. | 1,040 | 82 | 140 | 8 s | 30,212 / 9,170 / 2,524 |
| Skate | Hover skirmisher. Fire a tracking rocket and pull back. | 435 | 127 | 118 | 7 s | 27,844 / 8,410 / 2,268 |
| Osprey | Heavy gunship. Fly over obstructions and fire sustained bursts. | 1,740 | 113 | 305 | 17 s | 39,732 / 11,918 / 3,140 |

**Recon, Armor and Flight** appear after Reinforcements in every factory. Aircraft can attack ground targets but cannot take relays, survey or supply construction. Skate hovers at ground level and can do all three. Warden favors aircraft and deals four times its normal damage against them. Harrow gains 30% damage reduction after two seconds stationary on Hold. The stronger Aegis protection takes precedence while available.

Right-click a production card to select every deployed unit of that type. For example, select the Mites and right-drag across a flank to screen the slower platforms. Select the Tempests and tell them to hold the high ground. With no selection, right-click a relay badge to send autonomous reinforcements.

Menders and Aegis carriers escort nearby valuable ground units on autonomous orders. Select one to see its operating radius. Both still work when parked. Overlapping defense fields never stack. The EMP label marks disabled machines and DEF marks an interception.

## Field controls

With an empty selection, a standing order applies to all units and future reinforcements. With a squad selected it applies just to that squad. Direct movement and targeting override the current units' standing orders. Press **1** to return them to autonomy. Units below 28% health withdraw to repair at the Citadel and resume their assignment at 95%.

| Input | Effect |
| --- | --- |
| 1 · Secure | Scout deposits and escort survey parties in Frontier, or contest relays in Relay War |
| 2 · Guard | Protect mines and factories or owned relays, keeping a reserve at home |
| 3 · Strike | Make a coordinated push on the opposing Citadel |
| 4 · Recall | Regroup and repair at home |
| 5 · Hold | Stop and engage nearby targets |
| B, right-click a build card | Cycle production tabs, select all deployed units of that type |
| Left-click or drag, Shift to add | Select a unit or squad |
| Ctrl+A, X or click empty terrain | Select all, or clear the selection |
| Ctrl+6 through Ctrl+9, then 6–9 | Save or recall a group |
| Right-click terrain or an enemy | Move or focus the selected force |
| Right-drag | Preview a formation and release to move. Short fronts fold into ranks |
| Minimap left / right click | Move the camera / order movement |
| WASD, Q/E, middle drag, wheel | Pan, rotate, orbit or tilt, zoom |
| F | Follow the first selected unit. Press again or pan to release |
| V | Hide or restore the HUD. On the deployment screen this centers the model. In battle you can move the camera without giving accidental orders. Escape restores the interface |
| T | Toggle quarter speed in battle, including while the HUD is hidden |
| Space, Tab | Jump home, toggle strategic overview and previous view |
| Ctrl-click the plan name | Cycle the production plan across all lines |
| Extractor, then left-drag | Request every available deposit in the box in Frontier |
| H, Escape | Field guide or pause menu with music, withdrawal and quit |

## Squad tactics

Try selecting a Titan, a Bastion and a Wisp. **Right-click open ground** to send them together. Nearby ground units match arrival times, then regain full speed on contact, at the destination or when you change orders. A detour lets a lagging unit speed up. Aircraft fly independently. **Right-drag** to set the width of the front. The circles show each hull's destination. Leave more space for heavy walkers and use a short drag to stack ranks. If a slot lands on a structure or steep slope, the squad looks for nearby clear ground.

![A right-drag preview on Needle Pass shows 15 cyan circles sized for the hulls in the formation](docs/screenshots/formation.jpg)

- **Secure and Guard** let Needle, Lance, Tempest and Wisp back away from a shorter-ranged opponent during reload or when it closes fast. They check for room to move and a clear shot from the new position. **Hold** keeps them in place. Direct moves also take priority over kiting.
- **Strike** groups ground units for the approach to the opposing Citadel. On contact each unit closes to its own range. **Recall** breaks the march immediately.
- **Right-click an enemy** to concentrate fire. Ground-only units keep their previous order if you choose an aircraft. Ground units with an obstructed shot look for a reachable side angle and resume the attack when the mount can fire. Press **1** to return to autonomous play.

When choosing their own targets, units account for teammates already lining up shots, projectiles in flight and nearby Aegis protection. Arc and Locust track EMP separately. A squad can finish several weak opponents in one volley. Direct focus fire overrides damage sharing. Estimates can be wrong when shots miss, splash hits several targets or an escort moves. Terrain searches are local and bounded, so a sealed ridge or a crowded pass can still call for a manual waypoint.

## Rendering

The armor materials use baked occlusion at joints and panel recesses. The S3O assets contain independent meshes for moving parts. The model generator sweeps curved shells around cross sections and builds inset panels, joints, vanes and tread shoes. It uses meshoptimizer's attribute-aware quadric simplification offline. It accounts for normals and texture coordinates, separates paint regions, reconstructs faceted normals and locks selected supports and silhouette points. Very small details still disappear at a distance.

During play, the renderer uses each unit's projected diameter and the camera field of view. On approach it upgrades at about 48 and 148 pixels. On retreat it downgrades at 127 and 40 pixels. This gap prevents rapid switching at the boundaries. All three meshes inherit the same joint transforms. Recoil casts shadows with the medium geometry. Native shading with medium meshes is the compatibility fallback.

### Reading the battlefield

As hulls shrink on screen, the armor shader lifts the brightness of upward-facing plates and emphasizes blue or orange paint. The shader keeps exposed steel, tires and deeply recessed parts distinct. A second pass compares depth immediately before and after drawing the hulls. It adds a thin edge on the visible silhouette that fades at close range. The effect works with the HUD hidden. The deployment camera and combat camera share the same materials and level-of-detail thresholds.

### Light and motion

The armor shader combines metallic and roughness maps, a GGX specular response, matte paint, sharp-edged paint patches, fine surface relief, an analytic sky, smoked optical glass and small warning lamps. Wear stays attached to the moving pieces, with dust concentrated near ground level. Each visible hull takes up to four local lights, selected by their estimated contribution. Projectiles, impacts, tower cores and running lights also illuminate terrain. A separate pass reconstructs the terrain position from depth to draw light falloff and pressure fronts. Relay lighting changes with ownership.

The scene pass extracts bright sources at half resolution before generating a mip chain. It combines narrow highlights, wider halos and horizontal streaks with depth-based ambient occlusion, edge smoothing, haze and deployment depth of field. The interface is drawn afterwards. The material and terrain passes use ordinary Recoil Lua rendering hooks. The engine needs no patches.

All 20 armed mobile units and the Citadel have rotating mounts with independent elevation. Titan, Strider, Kiln, Warden and Bastion also angle their paired guns inward according to target distance, within the limits of the joints. Each round and its flash use the same muzzle. Tempest cycles through twelve launcher ports. Recoil skips rounds when a burst swings outside its firing arc.

Titan, Bastion, Anvil, Pike, Warden and Breaker recoil one barrel at a time. Lance, the Citadel and the other newer machines have independent recoil slides. Each tube snaps back on its own axis, then slows as it reaches its resting position. Strider and Kiln absorb the movement through the firing arm. The muzzle flash, smoke and tracer follow the active port.

A hit throws cooling sparks from the struck side and briefly heats the plating. A mobile unit shudders away from the contact while its feet stay anchored. EMP hits use a blue flash. These reactions follow damage events and leave aiming, pathfinding and collision unchanged. A ground strike kicks up dust and only shakes nearby units that take splash damage.

Mite, Kiln and Harrow walk in diagonal pairs. Locust and Bastion alternate tripods. Lynx, Strider and Titan use two-link inverse kinematics with opposite knee bends. Their stance follows travel distance and their bodies settle as a foot lands. Walkers kick up dust as individual feet touch down. Tracked units and wheeled carriers leave paired ground marks. Wisp's exhaust follows the animated fans. Badly damaged units vent smoke and throw sparks. Hits, launches, projectile wakes and multi-stage ruptures use original sprites, including 16-frame smoke and fire animations. Rocket smoke drifts with the wind. Destruction briefly lights nearby armor and terrain. A white flash gives way to rising gold and orange flames, with a second burst six frames later. Backlit smoke darkens as the fire cools. Destruction displaces the background for a moment. Debris bounces, cools and leaves a charred patch. The renderer retains up to 40 wreck sites for 25 seconds each, and up to 64 projectile trails.

For a close-up, select a unit and press **F**, then **V**. Orbit with the middle mouse button and press **T** to see an individual volley. Both armies continue to fight.

## Development

All playable assets are included. The source repository also contains the generators and tests. Work from its root with Python 3.12, a C++ compiler, FFmpeg and Blender 4.3 for full regeneration. Each asset family can be rebuilt independently. Render the portraits after rebuilding models.

```sh
CC=gcc CXX=g++ python3 -m pip install numpy 'Pillow>=11.3' scipy meshoptimizer==0.2.30a0
python3 tools/models.py
blender -b -t 2 --factory-startup -P tools/portraits.py
blender -b -t 2 --factory-startup -P tools/lineup.py -- /tmp/Scale.png
python3 tools/caldera.py
python3 tools/caldera.py --needle
python3 tools/terrain/frontiers.py
python3 tools/audio.py
python3 tools/particles.py
python3 tools/drive.py
```

- `./tests/check.sh` runs the offline suite with Lua 5.1, Python and NumPy. It checks all four maps for relief and connected low-slope routes, plus level ground and spacing at all 176 starting positions. It also covers order handling, capture, victory, terrain edits, unit definitions, effects, economy, locomotion and meshes.
- The offline suite also runs `tests/roster_ui.lua` against the real HUD with simulated input. It exercises both portrait rows, every production tab and class selection at six screen sizes. It also checks the four terrain tools, invalid placements, cancellation and repeat orders.
- `./tests/frontier.sh copper corps` and `./tests/frontier.sh rime army` deploy real armies in headless Recoil, issue large selection orders and run 40 simulated seconds. They verify starting counts, both economies, parallel production and zero capture score. The test then destroys one Citadel and checks that the other side wins.
- `./tests/scale.sh` starts 600 against 600 on a flattened test field, checks a 600-unit order and measures 900 simulation frames as units move, fight and die. One Linux headless run took 24.40 seconds after setup with the Alpha 6 roster (36.9 simulation frames/s). 1,189 units moved and 664 survived. Rendering and map loading are excluded. This result does not predict display frame rate or a full Frontier match.
- `./tests/navigation.sh` checks Titan and Bastion in headless Recoil against an L-shaped corner, a blocked destination, a wall and an elevated target. The firing tests require actual damage after a change of angle.
- `./tests/navigation.sh coordination` checks first-volley target splitting, reload movement against a Hold control, mixed-speed group arrival, independent aircraft, Strike and Recall. The offline suite also checks hull spacing, shields, EMP, command priority, reservation expiry and recycled IDs.
- `./tests/rigs.sh` runs an instrumented, temporary copy of the game in headless Recoil on Linux. It checks independent barrel travel and recovery, measures muzzle, flash and projectile alignment across side and rear targets, tests foot contact through 80 frames of straight travel on level ground, checks Breaker in transit and deployed, and measures a barrage crater, a terrain edit and a reset. Walking tests do not establish adaptive foot placement on slopes.
- `python3 tools/silhouettes.py outlines.png` draws the ten distant meshes at 40° elevation and 54° azimuth using NumPy and Pillow. For the comparison sheet, pass a directory of the Alpha 8 S3Os as the last argument. The script reports intersection over union of the filled silhouettes.
- `python3 tests/geometry.py` uses NumPy to inspect all 27 articulated models. It checks all ten reference dimensions, per-piece bounds, paint boundaries, normals, indices, parent joints, muzzle markers against visible barrel rims, Harrow skirt clearance and triangle budgets.
- `lua5.1 tests/industry.lua` exercises the synced economy and order handler with a stationary test world. It checks site ownership, construction damage, income, shortages, rally orders, refunds, blocked exits, fleet capacity and restart.
- `lua5.1 tests/gait.lua` checks biped foot height, planted foot angles, stance speed and settling at rest on level ground.
- `./tests/skirmish.sh` runs an accelerated Linux match in the actual headless engine with both armies automated. Close other copies first. It requires deployment, all three structures and both Citadel and factory output on each side, capture, combat and a winner within 30 simulated minutes. The standard Armada test checks combat activity for all 22 classes. A short match can end before a fragile unit deals damage, which fails the coverage check even when a side wins. Run `./tests/skirmish.sh patrol` and `./tests/skirmish.sh legion` for the other openings. The default map is Needle Pass. Use `./tests/skirmish.sh armada caldera` to test Caldera Basin. The test tolerates Recoil's known headless groundFX atlas diagnostic. The graphical run is a separate check.
- `./tests/macos-install.sh` checks the Mac installer on Linux with the real downloads and a local 7-Zip extractor. It needs `curl`, `shasum`, `tar`, `file` and a recent `7zz` or `7z`. It does not execute the Mac binaries.
- `./tests/graphics.sh` runs the graphical Linux build in a private Xvfb display. Install Xvfb and xdotool and close any other game in this checkout first. At the default resolution it also raises terrain and builds and selects a factory. It checks the renderer, Unit Scale view, contour pass, three mesh tiers, launch and impact lighting, destruction, speed changes and clean exit. ImageMagick's `import` lets it save screenshots alongside the log under `.runtime/graphics.*`. Run `CALDERA_TUTORIAL=1 ./tests/graphics.sh` at 1280 × 800 to play all ten tutorial steps before the normal skirmish. Run `CALDERA_ROSTER=1 ./tests/graphics.sh` to also capture all 22 live machines from the deployment menu.
- `./tools/package.sh` creates and verifies `.runtime/CalderaCommand.zip` with Info-ZIP. It excludes engine binaries, caches, development tools and tests.
- `games/CalderaCommand.sdd/LuaRules/Gadgets/strategy.lua` owns the simulation. `config.lua` and `units/fleet.lua` under the game directory contain costs, objectives and unit properties. `LuaUI/main.lua` owns the camera, overlays and input. The four map folders under `maps/` contain SMF/SMT terrain.

This release covers four local skirmish maps, two modes, one shared roster and an AI opponent. It has no network lobby, multiplayer mode, campaign or save system. Graphics tests used software OpenGL on Linux. Hardware performance and audio playback on physical speakers remain unverified.

## Credits and visual research

The ten redesigned chassis, articulated parts, hull textures and portraits are original. We reviewed [Zero-K’s Steam screenshots and gameplay trailers](https://store.steampowered.com/app/334920/ZeroK/) and viewed its models in a separate Recoil test scene. For moving parts we checked the [dual mount](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/scripts/tankassault.lua), [Tremor deployment](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/scripts/tankheavyarty.lua) and [Crab bracing](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/scripts/spidercrabe.lua).

 The [Zero-K roster](https://zero-k.info/mediawiki/Units) and [CRD’s BAR unit guide](https://www.crdhq.com/articles/bar-unit-guide) helped distinguish raiders, assault vehicles, skirmishers and their escorts. See [Mechabellum’s gameplay clips](https://store.steampowered.com/app/669330/Mechabellum/) for the comparison of large and small machines in formation. [Zero-K gameplay images](https://github.com/ZeroK-RTS/Zero-K-Artwork/tree/master/Steam/screens) and [BAR website footage](https://github.com/beyond-all-reason/Website-Assets/blob/45b6740cc09031ce73682cd9336e9c667e6e11e7/a_guide-mex2sharp.webm) provided in-engine scale references.

| Machine | Role reference | What to look for in Caldera |
| --- | --- | --- |
| Pike | Zero-K · [Blitz](https://zero-k.info/mediawiki/Blitz) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/tankheavyraid.lua) | A compact, low deck with twin beam emitters between the tracks. |
| Jackal | Zero-K · [Scorcher](https://zero-k.info/mediawiki/Scorcher) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/vehraid.lua) | Four exposed wheels and an offset thermal projector. |
| Lynx | Zero-K · [Glaive](https://zero-k.info/mediawiki/Glaive) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/cloakraid.lua) | A narrow runner carrying its firing arm low between bursts. |
| Locust | Zero-K · [Venom](https://zero-k.info/mediawiki/Venom) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/spideremp.lua) | A tall emitter above a light six-legged frame. |
| Anvil | Zero-K · [Minotaur](https://zero-k.info/mediawiki/Minotaur) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/tankassault.lua) | Two parallel barrels on a compact rear turret above sloped armor. |
| Harrow | Zero-K · [Crab](https://zero-k.info/mediawiki/Crab) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/spidercrabe.lua) | Four armored legs and folding side plates under a raised turret. |
| Breaker | Zero-K · [Tremor](https://zero-k.info/mediawiki/Tremor) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/tankheavyarty.lua) | Three retractable barrels above a recessed deck between split tracks. |
| Warden | Zero-K · [Ettin](https://zero-k.info/mediawiki/Ettin) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/tankaa.lua) | Two flak pods on a high rotating mount over wide tracks. |
| Skate | Zero-K · [Scalpel](https://zero-k.info/mediawiki/Scalpel) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/hoverskirm.lua) | A raised rack behind an open prow. |
| Osprey | Zero-K · [Nimbus](https://zero-k.info/mediawiki/Nimbus) · [source](https://github.com/ZeroK-RTS/Zero-K/blob/23e1d82b3912c599d72509a5fa63b11b0b060023/units/gunshipheavyskirm.lua) | Four lift ducts on a long central fuselage. |

The armor shader uses [BAR’s public-domain BRDF lookup texture](https://github.com/beyond-all-reason/Beyond-All-Reason/blob/fe6f4c6fe53936eb96d0a42d4f16b678690e6a75/modelmaterials_gl4/brdf_0.png) to compute how rough surfaces reflect the environment. [The file manifest](https://github.com/beyond-all-reason/Beyond-All-Reason/blob/fe6f4c6fe53936eb96d0a42d4f16b678690e6a75/.github/file-license-assignments.json) identifies this file as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Recoil also uses six [CC0 ground scar textures from BAR](https://github.com/beyond-all-reason/Beyond-All-Reason/tree/fe6f4c6fe53936eb96d0a42d4f16b678690e6a75/bitmaps/scars), copied unchanged as `bitmaps/scars/scar1.bmp` through `scar6.bmp`. There are no Zero-K or BAR unit meshes in this build.

[Copper Divide](maps/CopperDivide.sdd/ATTRIBUTION.md) adapts the MIT-licensed Springen heightfield. [Rime Shelf](maps/RimeShelf.sdd/ATTRIBUTION.md) reworks the KOTH Icy Run height grid under the Unlicense. The attribution files describe how to rebuild each map and link to the original data.

The Frontier model studies also used [Zero-K gameplay stills](https://github.com/ZeroK-RTS/Zero-K-Infrastructure/tree/master/presskit/images) and [in-game scenes](https://github.com/ZeroK-RTS/Zero-K/tree/master/bitmaps/loadpictures) to compare stance, weapon placement and readable shapes at a distance.

**Needle Pass** adapts the heightfield and ground texture of *Worm-Ridden Desert Needle Small 4.1* by qray and eronoobos under CC BY 3.0. See the [original source, license and changes](maps/NeedlePass.sdd/ATTRIBUTION.md). The extracted inputs are in `tools/terrain`. To extract them again, run `python3 tools/terrain/extract.py DIRECTORY` with the original SMF and SMT directory.

The squad logic draws on Zero-K's [tactical AI](https://github.com/ZeroK-RTS/Zero-K/blob/master/LuaRules/Gadgets/unit_tactical_ai.lua), [target priority](https://github.com/ZeroK-RTS/Zero-K/blob/master/LuaRules/Gadgets/unit_target_priority.lua) and [overkill prevention](https://github.com/ZeroK-RTS/Zero-K/blob/master/LuaRules/Gadgets/unit_overkill_prevention.lua). Caldera's formation, navigation, tactics and volley modules are original implementations for this roster.

[Zero-K's terraforming gadget](https://github.com/ZeroK-RTS/Zero-K/blob/master/LuaRules/Gadgets/unit_terraform.lua) informed the terrain tools. Caldera Command uses its own implementation in `LuaRules/earthworks.lua` with alloy costs and timed jobs. The movement configuration draws on [Beyond All Reason](https://github.com/beyond-all-reason/Beyond-All-Reason/blob/master/gamedata/modrules.lua) and [Zero-K](https://github.com/ZeroK-RTS/Zero-K/blob/master/gamedata/modrules.lua). New installations enable advanced map shading, 8× terrain anisotropy and 4096-pixel shadows. The game disables particle depth softening because it hid muzzle flashes, debris and smoke in the Linux software OpenGL test.

The combat effects study used [Mechabellum footage](https://github.com/niinja2/mechabellum-vision/blob/main/demo/glavni_demo.mp4), [BAR gameplay screenshots](https://github.com/beyond-all-reason/Beyond-All-Reason/blob/be63c5d9cbc9ee9513f9b0d2c6622f5009b56af8/singleplayer/scenarios/scenario011.jpg) and BAR's [launch](https://github.com/beyond-all-reason/Beyond-All-Reason/blob/be63c5d9cbc9ee9513f9b0d2c6622f5009b56af8/effects/cannons.lua) and [impact](https://github.com/beyond-all-reason/Beyond-All-Reason/blob/be63c5d9cbc9ee9513f9b0d2c6622f5009b56af8/effects/genericshellexplosion.lua) definitions. The new particles and shader effects are original. See BAR's [texture license manifest](https://github.com/beyond-all-reason/Beyond-All-Reason/blob/be63c5d9cbc9ee9513f9b0d2c6622f5009b56af8/bitmaps/LICENSE_MANIFEST.md) for the different reuse terms on its assets.

The models, unit textures, Caldera Basin, portraits, synthesized soundtrack and effects were created for Caldera Command. The launchers obtain Recoil separately under its [upstream terms](https://github.com/beyond-all-reason/RecoilEngine). Rajdhani by Indian Type Foundry is bundled under the [SIL Open Font License](games/CalderaCommand.sdd/ui/OFL.txt). [meshoptimizer](https://github.com/zeux/meshoptimizer) is a build dependency.

The field visibility and silhouette pass used [Mechabellum deployment screenshots](https://github.com/LC1332/mechabellum-simulator/blob/main/data/screenshots/pic4.jpg) and [recorded play](https://github.com/niinja2/mechabellum-vision/blob/main/demo/glavni_demo.mp4) for unit spacing, team contrast and shapes at playing distance. Check design changes in Recoil at both deployment and combat zoom. UI portraits use separate studio lighting.

Earlier reference studies covered silhouettes and readable unit roles in [Mechabellum gameplay](https://github.com/niinja2/mechabellum-vision/blob/main/demo/glavni_demo.mp4), [Ashes of the Singularity II screenshots](https://github.com/Fenghuang-huoyan/ashes-of-the-singularity-ii-guide/tree/main/public/images/official/steam), [Beyond All Reason](https://github.com/beyond-all-reason/Beyond-All-Reason) and [Zero-K](https://github.com/ZeroK-RTS/Zero-K), plus Blender comparisons of Quaternius's CC0 [Animated Mech Pack](https://quaternius.com/packs/animatedmech.html) and [Ultimate Space Kit](https://quaternius.com/packs/ultimatespacekit.html). Additional studies included [Mechabellum combat timing](https://github.com/mathiasKorte/ebm/blob/master/show.gif), [Zero-K class definitions](https://github.com/ZeroK-RTS/Zero-K/tree/master/units), [Armored Core VI assembly art](https://github.com/ErickLGonzalez/ArmoredCore6Garage/tree/main/garage-ui-assets), [MechAssault hangar views](https://github.com/CaiusCodes/MechAssault-Xbox-PC-Recomp/tree/main/docs/screenshots) and [MechCommander 2 reference images](https://github.com/ThranduilsRing/mc2-vulkan-remastered). No models, screenshots, footage, textures or sounds from those references are included in the game.
