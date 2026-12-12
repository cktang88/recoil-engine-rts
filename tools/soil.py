"""Tileable disturbed aggregate. Rebuild with python3 tools/soil.py."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

rng = np.random.default_rng(219)
def layer(sigma):
    grain = gaussian_filter(rng.standard_normal((512, 512)), sigma, mode='wrap')
    return (grain-grain.mean())/grain.std()

stone = layer(1.9)
dust = layer(28)*.12 + layer(7)*.105 + stone*.08 + layer(.5)*.14
dust += np.clip(stone-1.25, 0, 1)*.3 + (np.roll(stone, 1, axis=0)-stone)*.28
rgb = np.array([119,98,75]) * (1+dust[...,None])
Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).save(
    Path(__file__).resolve().parents[1]/'games/CalderaCommand.sdd/ui/soil.png')
