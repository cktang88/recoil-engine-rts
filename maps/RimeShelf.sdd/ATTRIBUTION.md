# Rime Shelf

Rime Shelf adapts the elevation grid from [KOTH Icy Run](https://github.com/Petronous/KOTH-on-Icy-Run-v2/tree/df8710cdeee54a8ba07e9748dec81d8ba6c68595) by Perrold (Petronous), a Spring adaptation of Icy Run v2. The source repository distributes the map under [the Unlicense](LICENSE).

The only input is the 769 × 257 grid in [KOTH Icy Run.smf](https://github.com/Petronous/KOTH-on-Icy-Run-v2/blob/df8710cdeee54a8ba07e9748dec81d8ba6c68595/maps/KOTH%20Icy%20Run.smf). The original texture, scripts and features are excluded. The adaptation expands the map to a square 24 × 24 field, balances the approaches by half-turn symmetry, cuts a saddle through the central peak and adds level building areas, glacial ice, fractured rock, winter lighting and scenery.

Run `python tools/terrain/frontiers.py rimeshelf` at the root of the source repository to rebuild the map with NumPy, Pillow and SciPy. The input `tools/terrain/icy-run-height.png` is included. To extract it again, run the following from the same directory with the linked SMF file.

```python
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import numpy as np
from PIL import Image

data = Path('KOTH Icy Run.smf').read_bytes()
assert sha256(data).hexdigest() == 'ec7de9684825161353e531407ccd34ff862a3519a1040217b73e6a37d0d632dd'
offset = unpack_from('<I', data, 52)[0]
grid = np.frombuffer(data, '<u2', 257*769, offset).reshape(257, 769)
Image.fromarray(grid).save('tools/terrain/icy-run-height.png')
```
