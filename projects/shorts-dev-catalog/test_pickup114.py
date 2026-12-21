import copy
import unittest

import pickup114 as p
from series import read,sha


class TankPickup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=p.OLD if p.OLD.exists() else p.voice114.lesson.PLAN
        assert sha(path)==p.voice114.PLAN
        cls.plan=read(path)

    def test_preservation(self):
        source=copy.deepcopy(self.plan)
        new=p.proposal(self.plan,p.CHANGES)
        self.assertEqual(source,self.plan)
        self.assertEqual([k for k in new if new[k]!=source[k]],['lines'])
        diff=[a['id']for a,b in zip(new['lines'],source['lines'],strict=True)if a!=b]
        self.assertEqual(diff,[3,5,14,25,26,34,37,43])
        for a,b in zip(new['lines'],source['lines']):
            self.assertEqual(a['shot'],b['shot'])
            self.assertTrue(a['ko'].startswith(new['breaks'].get(str(a['id']),'')))

    def test_order(self):
        for change in [dict(reversed(list(p.CHANGES.items()))),dict(p.CHANGES,other=['x','y']),{}]:
            with self.assertRaises(ValueError):
                p.proposal(self.plan,change)

    def test_hold(self):
        altered=copy.deepcopy(self.plan)
        altered['lines'][36]['ko']=p.CHANGES['37'][0]
        with self.assertRaises(ValueError):
            p.proposal(altered,p.CHANGES)
        self.assertIn('셋 다',p.CHANGES['37'][0])
        self.assertIn('왼쪽만',p.CHANGES['37'][0])
        self.assertIn('한 칸의 사분의 삼',p.CHANGES['26'][0])

    def test_source(self):
        spec=p.voice114.recording.sources(p.SOURCE)
        self.assertEqual(spec['plan'],p.voice114.PLAN)
        self.assertEqual(spec['count'],47)
        self.assertNotEqual(p.Pickup().wait,p.voice114.recording.wait)

    def test_wrong_report(self):
        with self.assertRaises((FileNotFoundError,ValueError)):
            p.Pickup().check('0'*64)


if __name__=='__main__':
    unittest.main()
