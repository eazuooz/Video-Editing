import copy
import unittest

import pickup113 as p
from series import read,sha


class BasinPickup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=p.OLD if p.OLD.exists() else p.voice113.lock113.PLAN
        assert sha(path)==p.PLAN
        cls.plan=read(path)

    def test_preservation(self):
        source=copy.deepcopy(self.plan)
        new=p.proposal(self.plan,p.CHANGES)
        self.assertEqual(source,self.plan)
        self.assertEqual([k for k in new if new[k]!=source[k]],['lines'])
        diff=[a['id']for a,b in zip(new['lines'],source['lines'],strict=True)if a!=b]
        self.assertEqual(diff,[1,6,11,27,29,36,48,54])
        for a,b in zip(new['lines'],source['lines']):
            self.assertEqual(a['shot'],b['shot'])
            self.assertTrue(a['ko'].startswith(new['breaks'].get(str(a['id']),'')))

    def test_order(self):
        for change in [dict(reversed(list(p.CHANGES.items()))),dict(p.CHANGES,other=['x','y']),{}]:
            with self.assertRaises(ValueError):
                p.proposal(self.plan,change)

    def test_hold(self):
        altered=copy.deepcopy(self.plan)
        altered['lines'][47]['ko']=p.CHANGES['48'][0]
        with self.assertRaises(ValueError):
            p.proposal(altered,p.CHANGES)
        self.assertIn('양쪽이 같죠',p.CHANGES['48'][0])
        self.assertIn('물 높이',p.CHANGES['48'][0])
        self.assertIn('잠깐',p.CHANGES['54'][0])
        self.assertIn('두 배',p.CHANGES['36'][0])

    def test_source(self):
        spec=p.voice113.recording.sources(p.SOURCE)
        self.assertEqual(spec['plan'],p.PLAN)
        self.assertEqual(spec['count'],54)
        self.assertNotEqual(p.Pickup().wait,p.voice113.recording.wait)

    def test_wrong_report(self):
        with self.assertRaises((FileNotFoundError,ValueError)):
            p.Pickup().check('0'*64)


if __name__=='__main__':
    unittest.main()
