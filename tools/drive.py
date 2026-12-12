"""Generate the motion effect atlas. Run python tools/drive.py from the root."""
from pathlib import Path

import numpy as np
from PIL import Image

rng = np.random.default_rng(1449)
size = 128
y, x = np.mgrid[-1:1:128j, -1:1:128j]
r = x*x + y*y


def field():
    noise = np.zeros_like(x)
    for dim, weight in [(5,.23), (12,.17), (24,.11), (55,.08), (96,.06)]:
        low = Image.fromarray(rng.normal(0, weight, (dim, dim)).astype('f'))
        noise += np.asarray(low.resize((size,size), Image.Resampling.BICUBIC))
    return noise


def cloud(f):
    # Billows dissolve before the border. Keep RGB white even under the
    # transparent fringe so filtering will not leave a black edge.
    return np.clip(1-r+field()*.23, 0, 1)**f * (.8+field())


tracks = (.28+.54*(np.cos((y+.17*abs(x))*np.pi*5) > 0))
tracks *= np.clip((.985-abs(x)+field()*.12)*6, 0, 1)
tracks *= (.84 + field()*.42)
tracks *= 1-.52*np.exp(-x*x*215)
aura = np.exp(-r*6) * .56 + np.exp(-r*29) * .44
alpha = np.hstack((cloud(1.8), cloud(1.13), tracks, aura))
img = Image.new('RGBA', (4*size,size), 'white')
img.putalpha(Image.fromarray(np.uint8(255*np.clip(alpha,0,1))))
dest = Path('games/CalderaCommand.sdd/ui/drive/particles.png')
dest.parent.mkdir(exist_ok=True)
img.save(dest)
