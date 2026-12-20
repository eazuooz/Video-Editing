from copy import deepcopy
import unittest

import assembly106 as run


class Checks(unittest.TestCase):
    def test_names_and_stages(self):
        self.assertEqual([op for _,op in run.STEPS],['','--render','preview','mix','inspection'])
        self.assertTrue(set(run.edit.SCRIPTS)<=set(run.PROGRAMS))
        self.assertEqual(len(set(run.PROGRAMS)),len(run.PROGRAMS))
        self.assertNotEqual(run.WAIT,run.base.WAIT)
        self.assertNotEqual(run.ACTIVE,run.base.ACTIVE)
        self.assertTrue(all((run.P/name).is_file() for name in run.PROGRAMS))

    def test_inputs_must_match(self):
        gate={k:k+'106' for k in ('plan','voice','audit','timing','scoreSha')}
        programs={'edit106.py':'v1'}
        x=dict(gate,programs=programs,n=106,humanApproved=False,localReviewOnly=True,
               encoded=False,publicUseConfirmed=False,voiceGate='review')
        self.assertIsNone(run.check_record(x,programs,gate,'review'))
        for field in x:
            r=deepcopy(x)
            r[field]=not r[field] if type(r[field]) is bool else 'other'
            with self.subTest(field=field),self.assertRaises(ValueError):
                run.check_record(r,programs,gate,'review')
