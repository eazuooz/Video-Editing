from unittest import TestCase
import score068 as cue
import math

class TestFestival(TestCase):
    def end(self,i):
        return cue.pose(i,cue.TICKS[i])
    def test_coverage(self):
        self.assertEqual(len(cue.VIEWS),70)
        for row in cue.testposes():
            self.assertEqual(len(row['slots']),16)
            self.assertEqual(len(row['coords']),64)
            self.assertEqual(len(row['tiles']),32)
            self.assertTrue(all(math.isfinite(v) for v in row['tiles']+row['coords']))
            self.assertTrue(all(v in (0,1) for v in row['lit']))
    def test_remove_and_add(self):
        hole=self.end(14)
        self.assertEqual(hole['slots'][5],0)
        moved=self.end(17)
        self.assertEqual(moved['slots'][5],16)
        self.assertEqual(moved['slots'][-1],0)
        self.assertEqual(moved['coords'][5*4+3],0.)
        self.assertEqual(self.end(22)['slots'],cue.POST)
        self.assertEqual(self.end(22)['coords'][5*4+3],1.)
        self.assertEqual(self.end(22)['labels'][5],17)
        self.assertEqual(self.end(22)['labels'][15],16)
    def test_flips(self):
        self.assertEqual(sum(self.end(28)['lit']),9)
        self.assertEqual(self.end(33)['active'],4096)
        self.assertEqual(self.end(33)['count'],2037)
        a,b=self.end(75),self.end(76)
        self.assertEqual(sum(a['lit']),8)
        self.assertEqual(sum(b['lit']),8)
        self.assertTrue(all(p+q==1 for p,q in zip(a['lit'],b['lit'])))
        self.assertEqual([self.end(i)['count'] for i in (81,82)],[2048,2048])
        self.assertFalse(self.end(81)['flip'])
        self.assertTrue(self.end(82)['flip'])
    def test_shuffle(self):
        self.assertEqual(self.end(40)['slots'],[cue.POST[k]for k in cue.ORDER])
        self.assertEqual(sum(self.end(41)['lit']),8)
        self.assertEqual(self.end(43)['turns'],4085)
    def test_fifth(self):
        def grid(i):
            p=self.end(i)['tiles']
            return [(p[2*k],p[2*k+1]%4) for k in range(16)]
        for i,loc in [(53,(1,0)),(54,(0,1)),(58,(0,2)),(62,(0,1)),(63,(1,0)),(67,(1,3))]:
            self.assertEqual(grid(i)[4],loc)
            self.assertEqual(len(set(grid(i))),16)
        self.assertEqual([4*r+c for r,c in grid(67)],cue.RANKS)
        self.assertEqual(self.end(69)['lit'],self.end(74)['lit'])
        self.assertEqual(self.end(74)['lit'][4],1)
        self.assertEqual(sum(self.end(69)['lit']),8)
    def test_order(self):
        seq=list(cue.VIEWS)
        for i,j in zip(seq,seq[1:]):
            if cue.VIEWS[i]==cue.VIEWS[j]:
                a,b=self.end(i),cue.pose(j,0)
                if i!=20:self.assertEqual(a['coords'],b['coords'],(i,j))
                self.assertEqual(a['slots'],b['slots'],(i,j))
                self.assertEqual(a['tiles'],b['tiles'],(i,j))
