import unittest
from math import exp,nan
from mist089 import Room,spreading,mask,density,transmittance


class Vapour(unittest.TestCase):
    def test_around_gate(self):
        sealed=dict(spreading(Room()))
        self.assertEqual(len(sealed),12*13*5)
        self.assertTrue(all(x<0 for x,y,z in sealed))
        room=Room(opened=True)
        order=spreading(room)
        costs=dict(order)
        self.assertEqual(len(costs),1566)
        self.assertEqual(len(costs),len(order))
        self.assertTrue(all(room.clear(c) for c in costs))
        self.assertEqual([v for _,v in order],sorted(costs.values()))
        self.assertEqual(costs[(1,1,2)],14)
        self.assertEqual(costs[(1,1,-2)],22)
        for c in costs:
            if costs[c]>0:
                self.assertEqual(costs[c],min(costs[k]+w for k,w in room.neighbours(c)))

    def test_fixed_budget(self):
        def extents(layout):
            limited=[c for c,v in spreading(Room(layout),(0,1,0))[:240]]
            self.assertEqual(len(set(limited)),240)
            return max(abs(x) for x,y,z in limited),max(abs(z)for x,y,z in limited)
        self.assertEqual(extents('aisle'),(10,1))
        self.assertEqual(extents('hall'),(6,6))

    def test_emitter_and_vents(self):
        with self.assertRaises(ValueError):
            spreading(Room(),(0,0,0))
        cells=dict(spreading(Room('hall'),(0,1,0)))
        self.assertEqual(len(mask(cells,(0,1,0),1)),7)
        self.assertEqual(len(mask(cells,(0,1,0),1,True)),125)

    def test_interpolation(self):
        values={(0,0,0):1}
        self.assertEqual(density(values,(0,0,0)),1)
        self.assertEqual(density(values,(-.5,.5,.5)),.125)
        self.assertEqual(density(values,(-1,0,0)),0)
        self.assertEqual(density(values,(.25,0,0)),.75)

    def test_steps(self):
        for n in (2,4,16,64):
            self.assertAlmostEqual(transmittance([1]*n,4/n),exp(-2))
        self.assertEqual(transmittance([0]*4,1),1)
        self.assertRaises(ValueError,transmittance,[nan],1)
