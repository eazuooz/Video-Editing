import copy
import unittest
from pathlib import Path

import pickup106 as pickup
from series import P,read,sha


class Retake(unittest.TestCase):
    def setUp(self):
        self.plan=read(pickup.OLD if pickup.OLD.is_file() else pickup.first.PLAN)
        self.changes={'29':['왼쪽은 삼십, 오른쪽은 오십이에요.','Left 30, right 50.']}

    def test_first_edition_and_helpers(self):
        self.assertEqual(pickup.first.digest(pickup.first.serialized(self.plan)),pickup.PLAN)
        self.assertEqual(pickup.first.sources(pickup.raw.SOURCE_SHA),pickup.PLAN)
        self.assertTrue(all(sha(P/k)==v for k,v in pickup.PINS.items()))

    def test_only_target_changes(self):
        before=copy.deepcopy(self.plan)
        after=pickup.proposal(self.plan,self.changes)
        self.assertEqual(before,self.plan)
        self.assertEqual(after['lines'][28]['shot'],'D7')
        self.assertEqual(after['lines'][28]['ko'],self.changes['29'][0])
        after['lines'][28]=before['lines'][28]
        self.assertEqual(before,after)

    def test_measurements(self):
        row=read(P/'trials/106-recovery.json')['results']['height']['examples'][1]['trace'][-1]
        self.assertEqual([row[k] for k in ('left','right','height')],[30,50,40])
        self.assertGreater(row['tilt'],18)
        self.assertLess(row['tilt'],19)

    def test_missing_values_ids_and_unchanged_text(self):
        for change in ({},{'29':['오십이에요.','Left 30, right 50.']},
                       {'29':['삼십과 오십','Only 30']},
                       {'29':[self.plan['lines'][28]['ko'],'30 to 50']},
                       {**self.changes,'2':['바꿔요.','Test']},
                       {**self.changes,'63':['바꿔요.','Test']}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                pickup.proposal(self.plan,change)


if __name__=='__main__':
    unittest.main()
