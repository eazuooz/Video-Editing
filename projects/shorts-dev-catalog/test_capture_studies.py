"""Smoke tests on catalog evidence. No Unity launch, writes or media decoder."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import capture_studies as capture


class TestPatches(unittest.TestCase):
    def test_desk_input(self):
        plan = capture.prep118.plan()
        data = capture.score(118,plan,capture.prep118.desk,208)
        self.assertEqual(capture.native.digest(data),
                         '8fe11f840f322d7a258bbe58f426476351cf087a78e8c939ed37d0fae2b32656')
        rows = [json.loads(x) for x in data.splitlines()]
        self.assertEqual(len(rows),698)
        self.assertTrue(all(3<=s['id']<=65 and s['last']==60 for s in rows))
        # The pen stays put for 10..12. Do not reshoot the pilot at tick 12.
        self.assertEqual(plan['bindings'][34][10],('pilot',99))
        pilot = list(capture.prep118.desk.pilot())
        self.assertEqual(capture.prep118.state(pilot[99]),capture.prep118.state(capture.prep118.desk.pose(34,10)))
        for cue,tick in ((34,9),(38,8),(38,9)):
            kind,j = plan['bindings'][cue][tick]
            self.assertEqual(kind,'missing')
            self.assertEqual(capture.prep118.state(rows[j]),capture.prep118.state(capture.prep118.desk.pose(cue,tick)))

    def test_desk_calibration_is_not_a_missing_pose(self):
        _,spec,settings,_ = capture.prepare(118)
        rows = [json.loads(x) for x in settings['.jsonl'].splitlines()]
        self.assertEqual((spec['missingOffset'],spec['count'],len(rows)),(1,699,699))
        self.assertEqual(rows[0],capture.prep118.desk.pose(3,0))
        self.assertEqual(rows[1],capture.prep118.desk.pose(3,1))

    def test_token_panels(self):
        plan = capture.prep120.plan()
        data = capture.score(120,plan,capture.prep120.score,232)
        self.assertEqual(capture.native.digest(data),
                         'c2f6a6cb03d334fc924d7161df3f7b05c51e2efa4d6953bbe2288a3d52da051c')
        rows = [json.loads(x) for x in data.splitlines()]
        self.assertEqual(len(rows),1492)
        for j,(i,t) in enumerate(plan['toFilm']):
            self.assertEqual(rows[2*j:2*j+2],[capture.prep120.score.scene(i,t,panel) for panel in (0,1)])
        self.assertEqual(len(plan['bindings'][39]),30)
        self.assertFalse(any(i==39 and t>=30 for i,t in plan['toFilm']))

    def test_repeat_or_changed_route(self):
        tiny = dict(toFilm=[[3,1],[3,2]],bindings={3:[('pilot',0),('missing',0),('missing',1)]})
        desk = capture.prep118.desk
        with patch.dict(capture.ENTRY,{118:('test','test',2,1)}),patch.object(desk,'VIEWS',{3:1}):
            self.assertEqual(len(capture.score(118,tiny,desk,1).splitlines()),2)
            changes = [deepcopy(tiny) for _ in range(4)]
            changes[0]['toFilm'][1] = [3,1]
            changes[1]['toFilm'].reverse()
            changes[2]['bindings'][3][0] = ('pilot',1)
            changes[3]['bindings'][3][1] = ('pilot',0)
            for bad in changes:
                with self.assertRaises(ValueError):
                    capture.score(118,bad,desk,1)

    def test_foreign_attempt_and_unknown_scope(self):
        for n in (115,116,119,121,205):
            with self.assertRaises(ValueError):
                capture.scope(n)
        for n in (118,120):
            name = capture.PILOT[n][:-16]+'cafe123456789abc-attempt.json'
            with patch.object(capture.Path,'glob',return_value=[capture.Path(name)]):
                with self.assertRaises(ValueError):
                    capture.fresh(n)


if __name__=='__main__':
    unittest.main()
