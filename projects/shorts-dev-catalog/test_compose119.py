"""Text, exposure and edit checks for TABS. No pictures, model or real audio."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

import clock119
import compose119 as view
from test_clock119 import simulated


class SideBySide(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = clock119.takes_plan()
        with patch.object(clock119,'native',side_effect=lambda x,r:x):
            cls.job = clock119.build(simulated(cls.plan))[0]
        cls.routes,cls.bank,cls.trials = view.resolve()

    def test_layout(self):
        widths,longest,rows = view.layout(self.plan)
        self.assertLessEqual(max(longest,*widths),884)
        self.assertEqual([42],[i for i,t in rows.items() if len(t)==2])
        self.assertEqual(rows[42],['한 단 아래에 받쳐지면서','몸이 굴러요.'])
        self.assertNotIn('래그돌',view.prompts(self.plan)['D13'])

    def test_whole_sweep(self):
        self.assertEqual(view._validate(self.job),self.plan)
        self.assertEqual((len(self.routes),len(self.bank),len(self.trials)),(3660,1377,18))
        for c in self.job['cues']:
            if c['shot'].startswith('D'):
                for k in set(c['clockFrames']):
                    row,t = view.states.prep.scheduled(c['id'],k,view.STARTS)
                    slot = self.routes[c['id'],k]
                    cams = self.bank[slot].cameras
                    self.assertEqual([p['time'] for p in cams],
                                     [0 if row['view'] in (5,10) else t,t]*2)

    def test_serial_identity_and_shoulder(self):
        for i,serial in ((18,49),(19,52)):
            self.assertEqual(self.routes[i,60],('pilot',serial))
        self.assertEqual(self.routes[52,2],('pilot',157))
        self.assertEqual(self.routes[52,30],('pilot',161))
        self.assertEqual(self.bank['pilot',159].digest,self.bank['pilot',157].digest)
        self.assertNotEqual(self.bank['pilot',157].digest,self.bank['pilot',161].digest)
        self.assertEqual(self.bank['pilot',157].cameras[1]['time'],1)
        self.assertEqual(self.bank['pilot',161].cameras[1]['time'],5)

    def test_tampered_offsets(self):
        job = deepcopy(self.job)
        job['cues'][51]['clockFrames'][0] = 30
        with self.assertRaises(ValueError):
            view._validate(job)
        job = deepcopy(self.job)
        job['cues'][1]['sourcePts'][0] += 1001
        with self.assertRaises(ValueError):
            view._validate(job)
