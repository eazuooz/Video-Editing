import json
import unittest
import flow157 as f


class TestFlow(unittest.TestCase):
    def test_gate(self):
        for tick in range(121):
            a,b=f.tank(tick),f.tank(tick,False)
            self.assertEqual(a['removed'],tick>=24)
            for i in range(4):
                self.assertGreaterEqual(a['drops'][i][1],f.RADIUS)
                if tick<=24 or i in (0,3):
                    self.assertEqual(a['drops'][i],b['drops'][i])
                else:
                    self.assertLess(a['drops'][i][1],460)
        self.assertEqual(f.tank(120)['drops'][2][1],40)

    def test_bounce(self):
        self.assertFalse(f.tank(41)['impacts'])
        self.assertTrue(f.tank(42)['impacts'])
        self.assertGreater(f.tank(44)['drops'][1][1],f.tank(42)['drops'][1][1])
        self.assertAlmostEqual(f.tank(30)['drops'][1][1],460-49.05)

    def test_sum(self):
        pair=f.pair(0)
        single=f.value([0,0],pair['drops'][:1])
        self.assertLess(single,f.LEVEL)
        self.assertAlmostEqual(pair['mid'],single*2)
        self.assertTrue(pair['linked'])
        self.assertFalse(f.pair(90)['linked'])
        self.assertEqual(f.value((400,400),pair['drops']),0)

    def test_crossing(self):
        result=f.report()
        self.assertEqual(json.loads(json.dumps(result)),result)
        end=result['lastSeparated']
        self.assertFalse(f.seam(end)['linked'])
        self.assertTrue(f.seam(end+1)['linked'])
        for i in range(61):
            self.assertEqual(f.seam(i),f.seam(120-i))

    def test_guards(self):
        for i in (-1,122,.4,True):
            with self.assertRaises(ValueError): f.seam(i)
            with self.assertRaises(ValueError): f.tank(i)
        with self.assertRaises(ValueError): f.pair(-1)
