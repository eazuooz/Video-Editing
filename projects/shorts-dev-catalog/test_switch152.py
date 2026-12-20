import unittest
import json
import switch152 as s


class SwitchTests(unittest.TestCase):
    def test_scan(self):
        result=s.report()
        self.assertEqual(result,json.loads(json.dumps(result)))
        self.assertEqual(result['left']['valid'],[dict(lane=s.A,path=[3,4,5])])
        self.assertEqual(result['down']['valid'],[dict(lane=s.T,path=[1,4,7])])
        for case in ('gap','corner','back','wrong','none'):
            self.assertEqual(result[case]['valid'],[])

    def test_wrap(self):
        for pos in range(7):
            panel=[0]*9
            panel[pos:pos+3]=[s.A,s.LINK,s.UP]
            self.assertEqual(bool(s.read_routes(panel)), pos in (0,3,6))

    def test_transfer(self):
        for tick in range(181):
            f=s.sample('change',tick)
            self.assertEqual(f['output'],1 if tick<=45 else 2 if tick>=90 else 0)
            self.assertEqual(f['lifts'],[0,max(0,min(tick-100,60))])

    def test_retain_bug(self):
        stale=s.sample('fault',180)
        self.assertEqual(stale['mask'],2)
        self.assertEqual(stale['lifts'],[60,60])
        self.assertEqual(stale['valid'],s.sample('change',180)['valid'])

    def test_cross(self):
        for case,want in [('double',[60,0]),('pair',[60,60])]:
            f=s.sample(case,180)
            self.assertEqual(len(f['valid']),2)
            self.assertTrue(all(r['path'][1]==4 for r in f['valid']))
            self.assertEqual(f['lifts'],want)

    def test_bad_input(self):
        for p in ([0]*8,[0]*8+[True],[0]*8+[7]):
            with self.assertRaises(ValueError):
                s.read_routes(p)
        for t in (-1,0.1,True,181):
            with self.assertRaises(ValueError):
                s.sample('change',t)
