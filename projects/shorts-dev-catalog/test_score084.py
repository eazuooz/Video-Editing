import unittest
import score084 as s

class Playback(unittest.TestCase):
    def end(self,i):
        return s.pose(i,s.TICKS[i])

    def test_contacts(self):
        self.assertEqual(self.end(7)['phase'],57)
        self.assertEqual(self.end(8)['opening'],1)
        self.assertEqual(self.end(19)['phase'],57)
        self.assertEqual(self.end(20)['opening'],0)
        self.assertTrue(0<self.end(42)['opening']<1)

    def test_chord(self):
        a=self.end(35)
        self.assertEqual(a['state'][1],3180)
        self.assertEqual(self.end(38)['phase'],57)
        for i in (35,36,39,40):
            for t in range(s.TICKS[i]+1):
                self.assertEqual(s.pose(i,t)['phase'],-1)

    def test_effect(self):
        self.assertEqual(self.end(50)['dots'],self.end(51)['dots'])
        self.assertEqual(self.end(51)['dots'],self.end(53)['dots'])
        self.assertEqual(len(self.end(50)['dots']),60)
        self.assertNotEqual(s.pose(52,10)['dots'],self.end(50)['dots'])

    def test_before_input(self):
        self.assertEqual(self.end(80)['state'],[-4800,480,0,0,-1])
        self.assertEqual(self.end(82)['opening'],0)
        self.assertEqual(self.end(84)['opening'],1)

    def test_echo(self):
        self.assertEqual(set(s.STEPS),set(s.VIEWS))
        self.assertEqual(len(list(s.testposes())),390)
        for i,last in s.TICKS.items():
            for t in range(last+1):
                m=s.pose(i,t)
                k=m['step']
                if i in (35,36,39,40) or (i==80 and k==0):continue
                expected=s.LOW if i in (27,28,29,30,31,81,82,83) else s.RAW
                self.assertEqual(m['state'],list(expected[k]))
                self.assertEqual(m['opening'],s.gate(k,m['phase']))
                self.assertTrue(0<=m['opening']<=1)

    def test_bad_time(self):
        for t in (-1,1.1,s.TICKS[3]+1):
            with self.assertRaises(ValueError):s.pose(3,t)
