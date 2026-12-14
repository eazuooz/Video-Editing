import unittest
from math import hypot
import slope057 as slope


class SlopeTests(unittest.TestCase):
    def test_project_sign_and_length(self):
        arrow = slope.DEMO[0,0]
        self.assertEqual([slope.projection(arrow,d) for d in ((.5,0),(0,1),(-.5,0),(.5,.75))],
                         [.5,0,-.5,.5])
        for vector in slope.arrows().values():
            self.assertAlmostEqual(hypot(*vector),1)

    def test_single_sample(self):
        s = slope.inside(slope.DEMO,(0,0),.5,.5)
        self.assertEqual(s.dots, (.5,.5,.5,-.5))
        self.assertEqual(s.rows, (.5,0))
        self.assertEqual(s.weights, (.5,.5))
        self.assertEqual(s.value, .25)

    def test_on_the_seam(self):
        left = slope.inside(slope.DEMO,(0,0),1,.5)
        right = slope.inside(slope.DEMO,(1,0),0,.5)
        self.assertEqual((sum(left.dots),sum(right.dots)),(2,-1))
        self.assertEqual((left.value,right.value),(.25,.25))
        for j in range(21):
            y = j/20
            self.assertEqual(slope.inside(slope.DEMO,(0,0),1,y).value,
                             slope.inside(slope.DEMO,(1,0),0,y).value)

    def test_eased_weight(self):
        self.assertEqual(slope.fade(.25),.103515625)
        self.assertEqual(slope.fade(.75),1-slope.fade(.25))
        for y in (-.1,1.01):
            with self.assertRaises(ValueError):
                slope.inside(slope.DEMO,(0,0),.5,y)
        values = [slope.fade(j/100) for j in range(101)]
        self.assertEqual(sorted(values),values)
        for t in (0,1):
            self.assertEqual(30*t*t*(1-t)**2,0)
            self.assertEqual(60*t*(1-t)*(1-2*t),0)

    def test_surface_slopes_match_from_either_side(self):
        grid = slope.arrows()
        delta = .0001
        for side in (True,False):
            for i in range(1,6):
                for j in range(24):
                    x = j/4
                    def at(t):
                        return slope.height(grid,t,x) if side else slope.height(grid,x,t)
                    l,r = (at(i)-at(i-delta))/delta, (at(i+delta)-at(i))/delta
                    self.assertAlmostEqual(l,r,places=5)

    def test_corners_are_not_random_heights(self):
        grid = slope.arrows()
        for i in range(7):
            for j in range(7):
                self.assertEqual(slope.height(grid,i,j),0)
        with self.assertRaises(ValueError):
            slope.surfaces(divisions=1)

    def test_visible_coast_section(self):
        self.assertEqual(slope.readings()['crossings'],[37,5])
        self.assertEqual(slope.shore([-2,2,2,-6]),[.5,2.25])
        self.assertEqual(slope.shore([-2,2,2,-6],1),[.75,2.125])
        for terrain in slope.surfaces():
            line=terrain[slope.PROFILE_ROW]
            for x in slope.shore(line):
                i=int(x)
                self.assertAlmostEqual(slope.blend(line[i],line[i+1],x-i),0)
        with self.assertRaises(ValueError):
            slope.shore([-2,0,2])

    def test_same_grid_and_range(self):
        rough,hills = slope.surfaces()
        self.assertEqual((rough,hills),slope.surfaces())
        self.assertEqual(len(hills),73)
        self.assertTrue(all(len(row)==73 for row in rough+hills))
        for op in (min,max):
            self.assertEqual(op(map(op,rough)), op(map(op,hills)))
        self.assertLess(slope.mean_step(hills),slope.mean_step(rough)/3)
        self.assertNotEqual(hills,slope.surfaces(seed=58)[1])


if __name__=='__main__':
    unittest.main()
