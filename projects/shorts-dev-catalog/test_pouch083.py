"""Integrity of the four library props, including the open top used by the capture."""
from collections import Counter
import hashlib
import json
import math
import unittest

from series import P, R, read, sha
from pouch083 import pouch
from snackmesh078 import body


class Props083(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.props = read(P/'trials/083-props.json')['props']
        cls.bag = R/cls.props[-1]['path']
        cls.mesh = pouch(cls.bag)

    def test_pinned_geometry(self):
        self.assertEqual([ (R/p['path']).name for p in self.props ],
                         ['Treasure Chest Open.fbx','Gem.fbx','Coin.fbx','Bag_3.fbx'])
        for p in self.props:
            f = R/p['path']
            self.assertEqual(sha(f), p['sha256'])
            self.assertEqual(sha(f.with_suffix('.fbx.meta')), p['meta'])
            mesh = self.mesh if f == self.bag else body(f)
            self.assertEqual(hashlib.sha256(json.dumps(mesh,separators=(',',':')).encode()).hexdigest(), p['mesh'])
            self.assertEqual(sorted(set(mesh['slots'])), p['slots'])
            self.assertEqual(len(mesh['slots']), p['triangles'])
            self.assertEqual(len(mesh['xyz']), 3*p['vertices'])
            self.assertEqual(set(mesh['indices']), set(range(p['vertices'])))

    def test_oriented_and_closed(self):
        triangles = list(zip(*[iter(self.mesh['indices'])]*3, strict=True))
        self.assertEqual(len(triangles), 286)
        directed = Counter((t[i-1], t[i]) for t in triangles for i in range(3))
        self.assertTrue(all(a!=b and n==1 and directed[b,a]==1 for (a,b),n in directed.items()))
        self.assertEqual(Counter(self.mesh['slots']), {1:178,2:72,0:36})
        self.assertEqual(self.mesh['slots'][:154], [1]*154)

    def test_rim_and_lining(self):
        points = list(zip(*[iter(self.mesh['xyz'])]*3, strict=True))
        top = Counter(round(math.hypot(x-.5,z-.5),5) for x,y,z in points if y==1)
        self.assertEqual(top, {.33:12,.27:12})
        self.assertIn((.5,.65,.5), points)
        self.assertFalse(any(math.hypot(x-.5,z-.5)<.21 and y>.66 for x,y,z in points))
        with self.assertRaises(ValueError):
            pouch(R/self.props[1]['path'])
