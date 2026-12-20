import json
import unittest
from copy import deepcopy
from math import hypot
from unittest.mock import patch

import checks129 as checks
import flock129 as f
import guide129
import pilot129 as pilot
import score129 as s


class TestFlight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=s.poses()

    def test_measured_start_and_matching_controls(self):
        for a,b in [(1,2),(4,5),(6,7),(8,9),(10,11),(14,16)]:
            self.assertEqual(s.track(a)[0],s.track(b)[0])
            self.assertNotEqual(s.track(a)[-1],s.track(b)[-1])
        self.assertTrue(all(f.bearing(r[-1])==0 for r in s.track(3)))
        self.assertEqual([next(k for k,r in enumerate(s.track(20)) if f.bearing(r[i])>1)
                          for i in (2,3,4)],[2,15,31])

    def test_contract_and_coverage(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual([json.loads(x) for x in data.splitlines()],self.rows)
        self.assertEqual(len(self.rows),191)
        self.assertEqual(settings.count(b'Rock_3.fbx'),1)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(len(key),16)
        self.assertEqual(set(range(1,21)),{r['view'] for r in self.rows})

    def test_gate(self):
        with patch.object(pilot,'excluded',return_value={129}):
            with self.assertRaises(AssertionError):
                pilot.prepare()
        real=pilot.sha
        for name in ('queue.json','reference-survey.json','evidence.json','Rock_3.fbx'):
            with patch.object(pilot,'sha',lambda p:'bad' if p.name==name else real(p)):
                with self.assertRaises(AssertionError):
                    pilot.prepare()

    def test_motion_readback(self):
        for r in self.rows:
            checks.validate_pose(r)
            self.assertTrue(all(abs(hypot(x,z)-2)<1e-8 for x,z in zip(r['vx'],r['vz'])))
            self.assertEqual(r['historyX'][:len(r['xs'])],r['xs'])
            self.assertEqual(r['historyZ'][:len(r['zs'])],r['zs'])
        for key in ('phase','vx','zs','historyZ'):
            row=deepcopy(self.rows[-1])
            row[key][-1]+=.05
            with self.assertRaises(ValueError):
                checks.validate_pose(row)

    def test_actual_grid(self):
        r=s.pose(54,30)
        self.assertEqual([i for i,n in enumerate(r['phase']) if n],s.PROBE['candidates'])
        self.assertEqual([i for i,n in enumerate(r['phase']) if n==3],s.PROBE['neighbours'])
        self.assertEqual([len(s.PROBE[k]) for k in ('candidates','neighbours')],[15,4])

    def test_directions_and_balance(self):
        self.assertIn('92 cm',guide129.titles(s.pose(18,60))[1])
        self.assertIn('12.5',guide129.titles(s.pose(23,60))[1])
        self.assertIn('50 cm',guide129.titles(s.pose(39,60))[1])
        self.assertIn('86 cm',guide129.titles(s.pose(45,60))[1])
        self.assertIn('15.8',guide129.titles(s.pose(30,60))[1])
        self.assertIn('20.4',guide129.titles(s.pose(32,60))[1])
        for r in self.rows:
            for lang in ('ko','en'):
                self.assertEqual(len(guide129.layout(r,lang)),2)


if __name__=='__main__':
    unittest.main()
