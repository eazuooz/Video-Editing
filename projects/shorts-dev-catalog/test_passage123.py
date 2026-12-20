from itertools import product
import unittest
import passage123 as lab


class Gallery(unittest.TestCase):
    def test_grid_and_mesh(self):
        gr,mesh=lab.grid(),lab.corridor(0)
        self.assertEqual(len(gr['tiles']),92)
        self.assertEqual(len(mesh['rects']),5)
        self.assertEqual(sum((r-l)*(t-b) for l,b,r,t in mesh['rects']),9200)
        for x,y in gr['tiles']:
            self.assertEqual(sum(l<x<r and b<y<t for l,b,r,t in mesh['rects']),1)
        self.assertEqual(len(gr['lookedAt']),65)
        self.assertEqual(len(mesh['lookedAt']),5)
        self.assertEqual(lab.metrics(gr['via']),dict(metres=22,turns=5,angle=450))
        self.assertGreaterEqual(lab.clearance(gr['via']),lab.RADIUS)

    def test_point_hits_wall_robot_clears(self):
        data=lab.report()
        self.assertEqual(data['point']['minCm'],0)
        self.assertEqual(data['robot']['minCm'],40)
        self.assertEqual(data['radiusCm'],30)
        self.assertAlmostEqual(data['robot']['metrics']['metres'],17.642506,places=5)
        self.assertAlmostEqual(data['robot']['metrics']['angle'],239.633617,places=5)
        self.assertEqual(data['robot']['metrics']['turns'],4)
        self.assertLess(data['point']['metrics']['metres'],data['robot']['metrics']['metres'])

    def test_slope_intersection(self):
        self.assertEqual(lab.string_path((0,0),[(1,0,3),(2,1,7)],(3,3))[0],[(0,0),(3,3)])
        self.assertEqual(lab.string_path((0,0),[(1,3,5),(3,-3,1)],(5,5))[0],
                         [(0,0),(1,3),(3,1),(5,5)])

    def test_against_enumeration(self):
        for gates in (lab.corridor(0)['gates'],lab.corridor(4)['gates'],
                      [(45,24,35),(70,0,16),(100,15,50)]):
            path,_=lab.string_path(lab.START,gates,lab.END)
            best=float('inf')
            # A taut string can turn only at a gate endpoint.
            for choices in product((None,1,2),repeat=len(gates)):
                p=[lab.START]+[(gate[0],gate[side]) for gate,side in zip(gates,choices) if side]+[lab.END]
                if all(any(x1<=x<=x2 and low*(x2-x1)<=y1*(x2-x)+(x-x1)*y2<=high*(x2-x1)
                           for (x1,y1),(x2,y2) in zip(p,p[1:])) for x,low,high in gates):
                    best=min(best,lab.metrics(p)['metres'])
            self.assertAlmostEqual(lab.metrics(path)['metres'],best)

    def test_broken_or_unsafe_connections(self):
        self.assertEqual(lab.clearance([(15,15),(125,65)]),0)
        self.assertEqual(lab.clearance([(25,4),(25,53)]),4)
        for gates in ([(20,2,3),(20,2,7)],[(2,4,3)],[(1,1,2)]):
            with self.assertRaises(ValueError):
                lab.string_path((1,1),gates,(80,10))
        with self.assertRaises(ValueError):
            lab.corridor(15)
        with self.assertRaises(ValueError):
            lab.astar({1:[],2:[]},1,2,lambda a,b:abs(b-a))
