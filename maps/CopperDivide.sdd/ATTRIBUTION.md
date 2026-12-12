# Copper Divide

Copper Divide uses the terrain height reference in [Springen](https://github.com/FIGHTORDER/Springen/tree/82ca18711fef556dd896f5b65c9317361d4a0de3), a map generator for Zero-K. Copyright © 2026 Springen contributors. The upstream [MIT license](LICENSE) accompanies the map.

The input in `tools/terrain/springen-height.png` is an exact copy of [bake_height_769_16bit.png](https://github.com/FIGHTORDER/Springen/blob/82ca18711fef556dd896f5b65c9317361d4a0de3/golden/bake_height_769_16bit.png). Its SHA-256 is `e2471a1e04465e4d690b303afee13957655333cd14cdf1a769090bb198aa5700`.

Caldera Command expands that height grid to 24 × 24 map units, smooths the central discontinuity, terraces the upper ridges, cuts five approaches from each side and grades land for deployment and construction. The color layers, lighting, scenery layout, paths and minimap are generated for this adaptation. No Springen code, fonts or materials are bundled.

Run `python tools/terrain/frontiers.py copperdivide` at the root of the source repository to rebuild the map with NumPy, Pillow and SciPy.
