"""Check what the demonstrations actually send to the renderer."""
import unittest
from math import sqrt
from score049 import GAME, pose, span, testposes as samples


class VisibilityScenes(unittest.TestCase):
    def test_all_shots_and_endpoints(self):
        trial=list(samples())
        self.assertEqual({s['view'] for s in trial},set(range(1,9)))
        self.assertEqual({s['id'] for s in trial},set(range(1,49))-GAME)
        for i in range(2,49):
            if i in GAME:
                continue
            first,last=span(i)
            ticks={r['tick'] for r in trial if r['id']==i}
            self.assertTrue({first,last}<=ticks)
            with self.assertRaises(ValueError):
                pose(i,last+1)

    def test_swap_only_viewpoint_with_a_hidden_interval(self):
        def visible(s):
            return [i for i,v in enumerate(s['goals']) if v['active']]
        a=pose(46,0)
        coordinates=lambda s:[(p['x'],p['z']) for p in s['goals']]
        values=[]
        for tick in range(97):
            s=pose(46,tick)
            self.assertEqual(s['frontCount'],2)
            self.assertEqual(coordinates(a),coordinates(s))
            if not values or values[-1]!=visible(s):
                values.append(visible(s))
        self.assertEqual(values,[[1],[],[0]])
        self.assertEqual(visible(pose(2,0)),[1])
        self.assertEqual(visible(pose(48,48)),[0])
        self.assertEqual(a['goals'][0]['hz'],2)
        self.assertAlmostEqual(s['goals'][1]['hx'],.5)

    def test_range_and_field_do_not_change_the_result(self):
        eight=pose(15,30)
        two=pose(16,0)
        self.assertEqual([eight['rays'],two['closeCount'],two['frontCount'],two['visibleCount']],[8,5,2,1])
        self.assertEqual(two['rays'],2)
        self.assertEqual([g['active'] for g in eight['goals']],[g['active'] for g in two['goals']])
        self.assertEqual([g['faded'] for g in two['goals']],[False]*2+[True]*6)

    def test_clock_needs_continuous_sight(self):
        self.assertEqual([pose(19,j)['clock'] for j in (29,30,31,32)],[29,30,0,0])
        self.assertEqual(pose(19,31)['visibleCount'],0)
        self.assertEqual([pose(20,j)['clock'] for j in range(61)],list(range(61)))
        self.assertEqual(pose(20,59)['visibleCount'],1)
        self.assertEqual(pose(22,36)['clock'],0)

    def test_wall_and_peak(self):
        wall=pose(29,0)['bars']
        self.assertEqual([x['height']for x in wall if x['show']],[1,.5])
        bent=pose(31,30)
        self.assertAlmostEqual(bent['edge']/bent['middle'],1/sqrt(2))
        self.assertEqual({x['height'] for x in pose(35,48)['bars']},{.5})
        self.assertLess(pose(41,30)['angle'],12)
        self.assertGreater(pose(41,30)['angle'],11)
        peak=pose(43,30)
        self.assertFalse(peak['valid'])
        left,centre,right=peak['heights']
        self.assertEqual(left,right)
        self.assertGreater(centre,left)
