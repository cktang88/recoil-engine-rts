"""Validate all shipped articulated S3O detail levels without a GPU or engine."""
from pathlib import Path
from struct import unpack_from
import unittest

import numpy as np


MODELS = Path(__file__).resolve().parents[1] / 'games/CalderaCommand.sdd/objects3d'
MOBILE = ('wisp', 'strider', 'bastion', 'lance', 'mite', 'kiln', 'needle', 'arc',
          'mender', 'aegis', 'tempest', 'titan',
          'pike', 'jackal', 'lynx', 'locust', 'anvil', 'harrow', 'breaker', 'warden', 'skate', 'osprey')


class Geometry(unittest.TestCase):
    def read_model(self, name):
        data = (MODELS / f'{name}.s3o').read_bytes()
        self.assertEqual(data[:12], b'Spring unit\0')
        pieces = {}

        def walk(ptr, parent=None):
            n, children, table, nv, vs, _, primitive, ni, ix, _, x, y, z = unpack_from('<10i3f', data, ptr)
            label = data[n:data.index(b'\0', n)].decode()
            self.assertNotIn(label, pieces)
            self.assertEqual(primitive, 0)
            vertices = np.frombuffer(data, '<f4', count=nv*8, offset=vs).reshape(-1, 8)
            faces = np.frombuffer(data, '<u4', count=ni, offset=ix).reshape(-1, 3)
            self.assertTrue(np.isfinite(vertices).all())
            self.assertTrue((faces < nv).all())
            self.assertTrue(np.allclose(np.linalg.norm(vertices[:, 3:6], axis=1), 1, atol=1e-4))
            self.assertTrue(((vertices[:, 6:] >= 0) & (vertices[:, 6:] <= 1)).all())
            stripe = np.floor(vertices[faces, 6]*16)
            self.assertTrue((stripe == stripe[:, :1]).all(), label)
            pieces[label] = parent, (x, y, z), vertices[:, :3], len(faces)
            for child in unpack_from(f'<{children}i', data, table):
                walk(child, label)

        walk(unpack_from('<i', data, 36)[0])
        return pieces

    def test_script_rigs(self):
        """The unit script requires the same named pivots at every distance."""
        legs = dict(strider=2, bastion=6, titan=2, mite=4, kiln=4, lynx=2, locust=4, harrow=4)
        extras = {
            'wisp': ('fan1', 'fan2', 'pod1', 'pod2'),
            'mender': ('gyro', 'arm1', 'arm2'),
            'aegis': ('halo', *(f'wheel{i}' for i in range(1, 7))),
            'tempest': tuple(f'wheel{i}' for i in range(1, 7)),
            'needle': tuple(f'wheel{i}' for i in range(1, 5)),
            'arc': ('coil',),
            'harrow': ('shield1', 'shield2', 'edge1', 'edge2'),
            'warden': tuple(f'wheel{i}' for i in range(1, 9)),
            'jackal': tuple(f'wheel{i}' for i in range(1, 5)),
            'skate': ('fan1','fan2'), 'osprey': ('fan1','fan2'),
        }
        for model in MOBILE:
            with self.subTest(model=model):
                pieces = self.read_model(model)
                self.assertEqual(pieces['turret'][0], 'root')
                self.assertEqual(pieces['pitch'][0], 'turret')
                self.assertIn('muzzle', pieces)
                for i in range(1, legs.get(model, 0) + 1):
                    self.assertEqual(pieces[f'shin{i}'][0], f'thigh{i}')
                    self.assertEqual(pieces[f'foot{i}'][0], f'shin{i}')
                if model == 'tempest':
                    wheels = [pieces[f'wheel{i}'] for i in range(1, 7)]
                    for parent, (x, y, z), verts, _ in wheels:
                        self.assertEqual(parent, 'root')
                        self.assertEqual(abs(x), 23)
                        self.assertAlmostEqual(y, 9.7, places=4)
                        self.assertLess(abs(y + verts[:, 1].min()), .12)
                    self.assertEqual(len({p[1][2] for p in wheels}), 3)
                for name in extras.get(model, ()):
                    self.assertIn(name, pieces)
                self.assertTrue((MODELS.parent / 'ui' / f'{model}.png').is_file())

    def test_braced_clearance(self):
        """Check the actual skirt surface, including all simplified copies."""
        pieces = self.read_model('harrow')
        for i, side in ((1, -1), (2, 1)):
            shield = f'shield{i}'
            self.assertEqual(pieces[shield][0], 'root')
            self.assertEqual(pieces[f'edge{i}'][0], shield)
            hinge = pieces[shield][1][1]
            for tier in ('', 'mid_', 'far_'):
                points = pieces[tier + shield][2]
                for fraction in np.linspace(0, 1, 11):
                    angle = .44 * fraction
                    y = points[:, 1]*np.cos(angle) - side*points[:, 0]*np.sin(angle)
                    self.assertGreater(hinge + y.min() - fraction*3.6, .25, tier + shield)

    def assert_rim(self, vertices, port, radius, name):
        # A named piece can be attached correctly yet sit between two barrels.
        # Find the foremost ring of the local mesh and measure its center.
        delta = vertices - port
        near = delta[np.linalg.norm(delta[:, :2], axis=1) < radius]
        self.assertGreater(len(near), 0, name)
        tip = near[:, 2].max()
        self.assertTrue(-.3 < tip <= 0, (name, tip))
        rim = near[near[:, 2] > tip - .002, :2]
        self.assertGreaterEqual(len(rim), 4)
        center = (rim.max(axis=0) + rim.min(axis=0)) / 2
        self.assertLess(np.linalg.norm(center), .02, name)

    def test_muzzle_alignment(self):
        # Maximum travel and mount order in muzzle numbering order.
        slides = {'titan': (5.5, ('port', 'starboard')),
                  'bastion': (3.4, ('starboard', 'port')),
                  'lance': (5, ('pitch',)), 'citadel': (1.5, ('pitch',))}
        for unit, stroke in dict(pike=1, jackal=.7, lynx=.8, locust=.9, anvil=4, harrow=3.5,
                                 breaker=6, warden=1.5, skate=.6, osprey=1.4).items():
            slides[unit] = (stroke, ('pitch',))
        counts = dict(wisp=2, strider=2, bastion=2, kiln=2, tempest=12, titan=2)
        for model in MOBILE + ('citadel',):
            if model in ('mender', 'aegis'):
                continue
            with self.subTest(model=model):
                parts = self.read_model(model)
                self.assertEqual(parts['turret'][0], 'root')
                self.assertEqual(parts['pitch'][0], 'turret')
                count = counts.get(model, 1)
                names = ['muzzle'] + [f'muzzle{i}' for i in range(2, count + 1)]
                self.assertCountEqual(names, [n for n in parts if n.startswith('muzzle')])
                self.assertEqual(len({parts[n][:2] for n in names}), count)
                radius = {'wisp': .79, 'tempest': 2.96}.get(model, 4)
                swivels = model in ('strider', 'kiln', 'bastion', 'titan')
                if swivels:
                    self.assertEqual(parts['port'][1][0], -parts['starboard'][1][0])
                    self.assertLess(parts['port'][1][0], 0)
                    for mount in ('port', 'starboard'):
                        self.assertEqual(parts[mount][0], 'pitch')
                if model not in slides:
                    expected = {'port', 'starboard'} if swivels else {'pitch'}
                    self.assertEqual({parts[n][0] for n in names}, expected)
                for i, name in enumerate(names):
                    parent, port, _, triangles = parts[name]
                    self.assertEqual(triangles, 0)
                    if swivels or model in slides:
                        self.assertTrue(np.allclose(port[:2], 0))
                    if model not in slides:
                        self.assert_rim(parts[parent][2], port, radius, name)
                        continue
                    stroke, mounts = slides[model]
                    self.assertEqual(parent, 'slide' if i == 0 else 'slide2')
                    self.assertEqual(parts[parent][:2], (mounts[i], (0, 0, 0)))
                    for prefix in ('', 'mid_', 'far_'):
                        moving = parts[prefix + parent][2]
                        fixed = parts[prefix + mounts[i]][2]
                        self.assert_rim(moving, port, radius, prefix + parent)
                        # Connected at rest and still visible at full travel.
                        front = fixed[:, 2].max()
                        self.assertLess(moving[:, 2].min(), front)
                        self.assertGreater(moving[:, 2].max() - stroke, front)

    def test_industry_rigs(self):
        for name, joints in {'generator': ('rotor',), 'extractor': ('rotor',),
                             'factory': ('gantry', 'fan')}.items():
            with self.subTest(model=name):
                pieces = self.read_model(name)
                for joint in joints:
                    self.assertEqual(pieces[joint][0], 'root')
                self.assertTrue((MODELS.parent / 'ui' / f'{name}.png').is_file())

    def test_articulated_meshes(self):
        for model in MOBILE + ('citadel', 'relay', 'extractor', 'generator', 'factory'):
            with self.subTest(model=model):
                pieces = self.read_model(model)
                totals = np.zeros(3, dtype=int)
                for joint, (_, _, original, count) in pieces.items():
                    if joint.startswith(('mid_', 'far_')) or not count:
                        continue
                    totals[0] += count
                    extent = np.ptp(original, axis=0).max()
                    for i, prefix in enumerate(('mid_', 'far_'), 1):
                        parent, offset, verts, n = pieces[prefix + joint]
                        self.assertEqual(parent, joint)
                        self.assertEqual(offset, (0, 0, 0))
                        self.assertGreater(n, 0)
                        totals[i] += n
                        # Catch a lost leg tip or mast even when the rest of
                        # the unit is large enough to hide it in global bounds.
                        for op in (np.min, np.max):
                            drift = np.abs(op(original, axis=0) - op(verts, axis=0)).max()
                            self.assertLessEqual(drift / extent, .04 if i == 1 else .065, prefix + joint)
                close, mid, far = totals
                print(f'{model:8}   {close:5}  {mid:5}  {far:5} triangles')
                self.assertGreater(close, 0)
                self.assertLess(mid / close, .36)
                self.assertLess(far / close, .10 if model in MOBILE else .13)


if __name__ == '__main__':
    unittest.main()
