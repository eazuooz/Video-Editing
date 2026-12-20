import math
import unittest
from recovery106 import STATES, ACTIONS, WIDTH, advance, pose, train, play, reached


class Trial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables={name:train(name)[0] for name in ('level','height','both')}

    def test_every_start(self):
        for name,table in self.tables.items():
            before=table.copy()
            for s in STATES:
                trace=play(table,s)
                self.assertTrue(reached(trace[-1],name))
                self.assertEqual(len(trace),len(set(trace)))
                for a,b in zip(trace,trace[1:]):
                    self.assertIn(tuple(v-u for u,v in zip(a,b)),ACTIONS)
                if name=='both':
                    self.assertEqual(trace[-1],(6,6))
                    self.assertLessEqual(len(trace)-1,6)
            self.assertEqual(table,before)

    def test_only_goal_differs(self):
        start=(2,6)
        end={g:pose(play(t,start)[-1]) for g,t in self.tables.items()}
        self.assertEqual((end['level']['height'],end['level']['tilt']),(30,0.))
        self.assertEqual(end['height']['height'],40)
        self.assertAlmostEqual(end['height']['tilt'],18.434949,places=5)
        self.assertEqual((end['both']['height'],end['both']['tilt']),(40,0.))
        self.assertEqual(play(self.tables['level'],(0,0)),[(0,0)])

    def test_replay_and_feedback_with_one_changed_start(self):
        table=self.tables['both']
        nominal=play(table,(2,6))
        left=nominal[1][0]-2
        state=left,nominal[1][1]
        fixed=state
        for step in nominal[1:-1]:
            fixed=advance(fixed,table[step])
        self.assertEqual(fixed,(4,6))
        self.assertEqual(play(table,state)[-1],(6,6))

    def test_limits_and_rail_geometry(self):
        for state in STATES:
            v=pose(state)
            self.assertAlmostEqual(math.tan(math.radians(v['tilt']))*WIDTH,v['right']-v['left'])
            self.assertAlmostEqual(v['height'],.5*(v['right']+v['left']))
            for action in ACTIONS:self.assertIn(advance(state,action),STATES)
        with self.assertRaises(ValueError):pose((-1,1))
        with self.assertRaises(ValueError):advance((0,0),(0,2))
        with self.assertRaises(ValueError):train('speed')


if __name__=='__main__':
    unittest.main()
