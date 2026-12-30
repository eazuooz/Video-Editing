"""Pure clock and trace fixtures, no project output, Unity or media."""
import unittest

import state_map119 as sm
from state_map119 import prep, score


START = dict(carry=5, stairs=34, levelBalls=32)


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames = [dict(pose=r, physicsTick=score.resolve(r, START)) for r in score.pilot()]
        cls.grid = sm.cover(START, cls.frames)
        cls.dense = sm.cover(START, cls.frames, True)

    def source(self, item, dense=False):
        source, n = item
        self.assertIn(source, ('pilot', 'new'))
        if source == 'pilot':
            return self.frames[n]['pose']
        return (self.dense if dense else self.grid)['poses'][n]

    def test_every_lesson_position_uses_the_correct_native_state(self):
        self.assertEqual(self.grid['counts'], dict(requests=3660, pilotFrames=208, pilotStates=116,
            exactPilots=195, pilotRequests=1777, gridNew=1169, new=1169, states=1285, extraNew=0))
        self.assertEqual(self.grid['scoreSha'], '95b0003b48b028edb7c77d9deab252b21664162ccbfd06cefa99600acf14d792')
        used = set()
        for cue in score.VIEWS:
            self.assertEqual(len(self.grid['route'][str(cue)]), 61)
            for k, source in enumerate(self.grid['route'][str(cue)]):
                requested, t = prep.scheduled(cue, k, START)
                actual = self.source(source)
                self.assertEqual(sm.physics_tick(actual, START), t)
                self.assertEqual(sm.visual_key(actual,t), sm.visual_key(requested,t))
                if source[0] == 'new':
                    used.add(source[1])
        self.assertEqual(used,set(range(1169)))

    def test_dense_replay_fills_each_intermediate_tick_without_changing_grid(self):
        self.assertEqual(self.grid['route'], self.dense['route'])
        self.assertEqual(self.grid['poses'], self.dense['poses'][:1169])
        self.assertEqual(self.dense['counts']['new'],2026)
        for cue, ticks in self.dense['ticks'].items():
            sampled = set(ticks)
            for item in self.dense['bridges'].get(cue,[]):
                t, after = item['physicsTick'], item['after']
                self.assertTrue(ticks[after] < t < ticks[after+1])
                pose = self.source(item['source'], True)
                self.assertEqual(sm.physics_tick(pose,START), t)
                self.assertEqual(sm.visual_key(pose,t),sm.visual_key(score.pose(int(cue),after),t))
                sampled.add(t)
            self.assertEqual(sampled,set(range(ticks[0],ticks[-1]+1)))

    def test_four_missing_landmarks_and_physical_reuse(self):
        missing = {}
        for cue, (_, events) in prep.EVENTS.items():
            for t in events:
                k = self.grid['ticks'][str(cue)].index(t)
                source = self.grid['route'][str(cue)][k]
                if source[0] == 'new':
                    missing[cue,t] = source[1]
        self.assertEqual(missing, {(9,6):86, (34,33):576, (41,48):631, (41,55):637})
        self.assertEqual(self.grid['route']['39'][60], ('pilot',124))
        self.assertEqual(self.frames[124]['pose']['id'],40)
        self.assertEqual(self.grid['route']['34'][60], self.grid['route']['35'][0])
        self.assertNotEqual(self.grid['route']['34'][60], ('pilot',102))

    def test_peel_reference_frozen_side_and_changed_trial(self):
        key = lambda i,k: sm.visual_key(*prep.scheduled(i,k,START))
        self.assertNotEqual(key(12,29),key(12,30))
        self.assertEqual(key(12,30),key(55,60))
        self.assertEqual(key(22,60)[2:4],(0,155))
        self.assertEqual(key(47,60)[2:4],(0,104))
        self.assertNotEqual(key(26,60),key(27,60))
        self.assertNotEqual(key(49,60),key(50,60))
        self.assertEqual(key(39,30),key(63,0))

    def test_stale_clock_or_trial_rejected(self):
        row = score.pose(41,0)
        for change in [dict(left='loose'), dict(view=15), dict(a=-40), dict(b=580), dict(style=7)]:
            with self.assertRaises(ValueError):
                sm.physics_tick(dict(row, **change),START)
        with self.assertRaises(ValueError):
            sm.cover(START,[dict(self.frames[0],physicsTick=1)])
        with self.assertRaises(ValueError):
            sm.cover(START,self.frames[:1]*2)

    def test_camera_rows_preserve_native_id_and_outfit(self):
        row = score.pose(12,30)
        cameras = [dict(frame=29,id=12,tick=30,view=3,panel=j//2,column=j%2,
                        trial='carry',time=0,skin=j==0,background=False) for j in range(4)]
        self.assertEqual(len(sm.verify_camera(row,0,29,cameras)),4)
        for change in [dict(id=13),dict(time=1),dict(skin=True),dict(background=True),dict(trial='run')]:
            altered = [cameras[0],dict(cameras[1],**change),*cameras[2:]]
            with self.assertRaises(ValueError):
                sm.verify_camera(row,0,29,altered)


if __name__ == '__main__':
    unittest.main()
