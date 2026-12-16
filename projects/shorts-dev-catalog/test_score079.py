from unittest import TestCase
from score079 import *
from framefocus079 import box_for,tracks
from frames079 import validate
from paper079 import EXTENT

class Study(TestCase):
    def end(self,i):
        return pose(i,TICKS[i])

    def test_draft_and_contact(self):
        study=read(P/'drafts/079-shot-study.json')
        draft=read(P/'drafts/079-pilot.json')
        self.assertEqual({v['id']:int(v['shot'][1:])for v in draft['lines'] if v['shot'][0]=='D'},VIEWS)
        self.assertEqual(len(study['mapping']['B21']),19)
        book=read(Q/'079/contact-7cc62c5ea66ad383/frames.json')['shots']
        used=set()
        for cut in study['timing']:
            name=cut['shot']
            a=cut['sourceOffset']
            b=a+cut['frames']
            self.assertEqual(cut['ticks'],list(map(list,tracks[79][name])))
            src=book[name]['pts'][a:b]
            validate(src,range(cut['firstPts'],cut['lastPts']+256,256))
            self.assertFalse(used.intersection(src))
            used.update(src)
            for j in range(a,b):box_for(79,name,j)
        self.assertEqual(len(used),1616)

    def test_current_angle(self):
        for k in (13,15,17,18,28,29):
            for t in range(TICKS[k]+1):
                v=pose(k,t)
                x,y,_,paper,_,_=v['marks']
                self.assertAlmostEqual(x,paper)
                self.assertAlmostEqual(x*x+(y-.66)**2,1.91**2)
        self.assertAlmostEqual(self.end(29)['stats'][1],1.)

    def test_approximation(self):
        self.assertEqual(self.end(36)['stats'][1:],[ -3.64]*3)
        self.assertGreater(self.end(38)['stats'][-1],self.end(38)['stats'][-2])
        self.assertEqual(len(set(self.end(39)['stats'][1:])),1)
        a,b=self.end(42),self.end(43)
        self.assertEqual(a['stats'][1],b['stats'][1])
        self.assertGreater(b['stats'][2]-a['stats'][2],3.9)

    def test_fair_inputs(self):
        self.assertEqual(self.end(48)['quantity'],45)
        self.assertEqual(self.end(49)['quantity'],2475)
        self.assertEqual(self.end(53)['marks'],self.end(54)['marks'])
        self.assertEqual([pose(55,t)['step']for t in range(64)],list(range(64)))
        self.assertEqual(sorted(runs[0]['trials'])[15],self.end(75)['stats'][0])
        self.assertEqual([round(x) for x in self.end(79)['stats']],[6,36,54])
        self.assertEqual([round(x) for x in self.end(81)['stats']],[7,36,55])
        self.assertTrue(runs[3]['p10'] < runs[0]['p90'] < runs[3]['p90'])
        self.assertLess(self.end(92)['stats'][0],.01)

    def test_peak_positions(self):
        s=self.end(98)
        self.assertEqual(round(s['scale']*s['marks'][6]),EXTENT)
        peaks=self.end(101)['stats']
        self.assertEqual(peaks[:2],[325,39])
        self.assertEqual(peaks[3:5],[2372,54])
        self.assertAlmostEqual(peaks[2],.733429947,places=7)
        self.assertAlmostEqual(peaks[5],6.721154436,places=7)
    def test_invalid(self):
        for i,j in [(1,0),(7,-1),(2,45),(65,700),(112,0)]:
            self.assertRaises(ValueError,pose,i,j)
