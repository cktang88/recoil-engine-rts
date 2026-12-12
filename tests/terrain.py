"""Inspect the actual height grids in the two published Spring maps."""
from pathlib import Path
from struct import unpack_from
from collections import deque
import unittest

import numpy as np

MAPS = Path(__file__).resolve().parents[1] / 'maps'
BASES = [(640, 2048), (3456, 2048)]
RELAYS = [(1184, 1248), (2912, 1248), (2048, 2048), (1184, 2848), (2912, 2848)]


def reachable(h, start, step):
    # A conservative check for continuous gentle ground. Recoil tests
    # separately account for footprints, map features and other units.
    dz, dx = np.gradient(h, step)
    gentle = np.hypot(dx, dz) < .6
    queue = deque([start])
    reached = np.zeros_like(gentle)
    while queue:
        x, z = queue.popleft()
        if not 0 <= z < h.shape[0] or not 0 <= x < h.shape[1]:
            continue
        if reached[z, x] or not gentle[z, x]:
            continue
        reached[z, x] = True
        queue.extend(((x-1, z), (x+1, z), (x, z-1), (x, z+1)))
    return reached


class Terrain(unittest.TestCase):
    def test_access(self):
        for name in ('Caldera', 'NeedlePass'):
            with self.subTest(name=name):
                folder = MAPS / (name + '.sdd')
                info = (folder / 'mapinfo.lua').read_text()
                self.assertRegex(info, r'notDeformable\s*=\s*false')
                path = folder / 'maps' / (name.lower() + '.smf')
                data = path.read_bytes()
                self.assertEqual(data[:15], b'spring map file')
                nx, nz, step = unpack_from('<3i', data, 24)
                self.assertEqual((nx, nz, step), (512, 512, 8))
                low, high, offset = unpack_from('<2fi', data, 44)
                h = np.frombuffer(data, '<u2', (nx+1)*(nz+1), offset).reshape(nz+1, nx+1)
                h = low + h.astype(float) * ((high-low)/65535)
                print(f'{name} ground height {h.min():.1f} to {h.max():.1f}')
                self.assertGreater(np.ptp(h), 100)
                x, z = BASES[0]
                access = reachable(h, (x//step, z//step), step)
                for x, z in BASES + RELAYS:
                    i, j = x//step, z//step
                    self.assertTrue(access[j, i], (x, z))
                    self.assertLess(np.ptp(h[j-4:j+5, i-4:i+5]), 1)


if __name__ == '__main__':
    unittest.main()
