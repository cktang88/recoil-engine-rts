"""Inspect the actual height grids in the published Spring maps."""
from pathlib import Path
from struct import unpack_from
from collections import deque
from subprocess import check_output
import unittest

import numpy as np

MAPS = Path(__file__).resolve().parents[1] / 'maps'


def sites(width):
    """Exercise the exact anchors used by the synced simulation."""
    probe = "Game={mapSizeX=%d,mapSizeZ=%d}\n" % (width, width) + """
        local cfg = dofile('games/CalderaCommand.sdd/config.lua')
        for side=0,1 do print(unpack(cfg.bases[side])) end
        for _,node in ipairs(cfg.nodes) do print(unpack(node)) end
        for _,p in ipairs(cfg.pads) do print(p.x,p.z) end
    """
    rows = check_output(['lua5.1', '-e', probe], cwd=MAPS.parent, text=True)
    return [tuple(map(int, row.split())) for row in rows.splitlines()]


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
        for name, scale in [('Caldera', 1), ('NeedlePass', 1),
                            ('CopperDivide', 2), ('RimeShelf', 2)]:
            with self.subTest(name=name):
                anchors = sites(6144*scale)
                self.assertEqual(len(anchors), 2 + 5 + 22)
                self.assertEqual(anchors[:2], [(960*scale, 3072*scale),
                                               (5184*scale, 3072*scale)])
                folder = MAPS / (name + '.sdd')
                info = (folder / 'mapinfo.lua').read_text()
                self.assertRegex(info, r'notDeformable\s*=\s*false')
                path = folder / 'maps' / (name.lower() + '.smf')
                data = path.read_bytes()
                self.assertEqual(data[:15], b'spring map file')
                nx, nz, step = unpack_from('<3i', data, 24)
                self.assertEqual((nx, nz, step), (768*scale, 768*scale, 8))
                low, high, offset = unpack_from('<2fi', data, 44)
                h = np.frombuffer(data, '<u2', (nx+1)*(nz+1), offset).reshape(nz+1, nx+1)
                h = low + h.astype(float) * ((high-low)/65535)
                print(f'{name} ground height {h.min():.1f} to {h.max():.1f}')
                self.assertGreater(np.ptp(h), 100)
                x, z = anchors[0]
                access = reachable(h, (x//step, z//step), step)
                for x, z in anchors[:2]:
                    self.assertIn(f'startPos={{x={x},z={z}}}', info)
                for x, z in anchors:
                    i, j = x//step, z//step
                    self.assertTrue(access[j, i], (x, z))
                    self.assertLess(np.ptp(h[j-6:j+7, i-6:i+7]), 1, (x,z))

                # A stale 8x8 texture index or tile atlas can pass all the
                # height checks, but leaves black squares in the game.
                tiles = unpack_from('<I', data, 60)[0]
                expected = (nx//4) * (nz//4)
                files, count, entries = unpack_from('<3I', data, tiles)
                self.assertEqual((files, entries), (1, count))
                if scale == 2:
                    # Large maps reuse low-contrast tiles to keep downloads small.
                    self.assertLess(count, expected)
                    self.assertTrue(np.allclose(h, h[::-1, ::-1], atol=.01))
                    for x, z in anchors[:2]:
                        i, j = x//step, z//step
                        self.assertLess(np.ptp(h[j-87:j+88, i-87:i+88]), 1)
                else:
                    self.assertEqual(count, expected)
                end = data.index(b'\0', tiles + 12)
                self.assertEqual(data[tiles+12:end].decode(), path.with_suffix('.smt').name)
                index = np.frombuffer(data, '<u4', expected, end + 1)
                used = np.unique(index) if scale == 2 else index
                self.assertTrue(np.array_equal(used, np.arange(count)))
                atlas = path.with_suffix('.smt')
                with atlas.open('rb') as f:
                    header = unpack_from('<16s4i', f.read(32))
                self.assertEqual(header, (b'spring tilefile\0', 1, count, 32, 1))
                self.assertEqual(atlas.stat().st_size, 32 + count * 680)


if __name__ == '__main__':
    unittest.main()
