"""Check merged paths, turning clearance, the exact gameplay-independent schedule and wheel motion."""
import itertools
import math
import unittest
from pathlib import Path
import numpy as np
from field086 import GOAL, GATE, field, Yard
from cart086 import cart
from parade086 import turns, counts, step, facing, convoy

LIB = Path(__file__).resolve().parents[2] / 'unity/VideoEditing/Assets/ThirdParty/YamyamAssetLibrary'
SCALE = .15


def closest(a,b,c,d):
    # Both carts interpolate with the same fraction. Minimise their squared separation exactly.
    offset = (a[0]-c[0], a[1]-c[1])
    v = (b[0]-d[0]-offset[0], b[1]-d[1]-offset[1])
    length = sum(x*x for x in v)
    t = min(1, max(0,-sum(x*y for x,y in zip(offset,v))/length)) if length else 0
    return math.hypot(*(x+y*t for x,y in zip(offset,v)))


class ConvoyTest(unittest.TestCase):
    def test_convergence(self):
        history = turns()
        d, arrows, _ = field(Yard())
        self.assertEqual(history[0],dict(enumerate(convoy())))
        self.assertEqual(history[-1],{})
        self.assertEqual(counts(history), (sum(d[p] for p in convoy()), 120))
        for i in history[0]:
            route = [r[i] for r in history if i in r]
            self.assertIn(GATE,route)
            self.assertEqual(route[-1],GOAL)
            self.assertTrue(all(x==y or arrows[x]==y for x,y in zip(route,route[1:])))

    def test_clearance(self):
        history = turns()
        m = cart(LIB)
        xyz = np.array(m['xyz']).reshape(-1,3)
        bound = max(np.linalg.norm(xyz[:,[0,2]],axis=1))*SCALE
        self.assertLess(bound,.5)
        for before,after in zip(history,history[1:]):
            self.assertEqual(len(after),len(set(after.values())))
            for i,j in itertools.combinations(after,2):
                self.assertGreater(closest(before[i],after[i],before[j],after[j]),2*bound)

    def test_wheels(self):
        m = cart(LIB)
        self.assertEqual([m['slots'].count(i) for i in range(3)],[544,278,276])
        xyz = np.array(m['xyz']).reshape(-1,3)
        self.assertEqual(set(m['indices']),set(range(len(xyz))))
        a,b,c = xyz[np.array(m['indices']).reshape(-1,3)].transpose(1,0,2)
        self.assertTrue(np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>0))
        radius = m['radius']*SCALE
        p,q = (1,2),(2,2)
        self.assertAlmostEqual(step(p,q,0,.22,0,radius)[2],90)
        self.assertEqual(step(p,q,0,.22,0,radius)[:2],p)
        self.assertAlmostEqual(step(p,q,0,.61,0,radius)[0],1.5)
        self.assertAlmostEqual(step(p,q,0,1.,0,radius)[3],math.degrees(1/radius)%360)
        self.assertEqual(step(p,p,0,1.,0,radius),(1,2,0,0))

    def test_guard(self):
        with self.assertRaises(ValueError):
            facing((0,0),(1,1))
        with self.assertRaises(ValueError):
            step((0,0),(0,1),0,.5,0,0)
