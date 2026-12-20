"""CPU-only checks of the capture contract. No editor and no frame creation."""
from copy import deepcopy
import unittest

import checks159 as checks
import edge159 as model
import guide159 as guide
import pilot159 as pilot
import score159 as score


def reading(row,index):
    e=score.expected(row)
    blocked=row['mode']==6
    pixels=list(checks.coverage(row['clock'],blocked))
    pixels[1]-=13600
    pixels[15]=13600
    safe=pixels[:]
    safe[1]-=1080**2-1024*780
    left,top=[70]*17,[172]*17
    left[15],top[15]=810,645
    fold=any(a<=row['centre']<b for a,b in e['marks'])
    color=0x73978d
    marked=5000 if e['marks'] or row['select'] else 0
    return dict(frame=index,pose=row,orientation=-1,left=left,top=top,right=[1010]*17,
                bottom=[900]*17,pixels=pixels,safe=safe,marked=marked,unsafeInk=0,
                crates=1000*row['select'],frontColor=color,
                foldColor=checks.BLACK if fold else 0xafafaf if row['depthMap'] else color,
                depth=e['depth'][:],normal=e['normal'][:],samples=e['samples'][:],
                copy=e['copy'][:],marks=[x for pair in e['marks'] for x in pair],
                surface=[1,2,1,5,5,5,5,5]+([16,16] if blocked else [5,1]))


class ForestPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=score.poses()
        cls.trace=[reading(r,j) for j,r in enumerate(cls.rows)]
        cls.ids={(r['id'],r['tick']):j for j,r in enumerate(cls.rows)}
        cls.report=model.report()

    def test_no_capture_preflight(self):
        key,cfg,settings,lines=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],204)
        self.assertEqual(len(lines.splitlines()),204)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertEqual(cfg['model'],pilot.MODEL)

    def test_clocks_and_hold(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(set(r['id'] for r in self.rows),set(range(3,57)))
        self.assertEqual(set(r['mode'] for r in self.rows),set(range(7)))
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        for args in ((2,0),(57,0),(3,True),(3,61),(3,-1)):
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.expected,dict(score.pose(12,60),centre=539))
        for i in score.SWITCHES:
            a,b=score.pose(i,29),score.pose(i,30)
            self.assertEqual([a[k] for k in ('centre','bob','swing')],[b[k] for k in ('centre','bob','swing')])
            self.assertTrue(any(a[k]!=b[k] for k in ('mode','select','depthMap','front')))
        for t in range(61):
            for i in (3,4,51,52,53):
                r=score.pose(i,t)
                parts={s['name']:s for s in model.scene(r['clock'])}
                self.assertEqual(r['centre'],parts['coat']['xz'][2][0])
                self.assertEqual(817-r['bob']-r['swing'],parts['leftBoot']['bottom'])
                self.assertEqual(381-r['bob']+r['swing'],parts['scope']['top'])

    def test_guide_bounds(self):
        for i in score.CUES:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,face,_ in guide.layout(r,lang):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(52<=x+a<x+c<=1028,text)
                        self.assertTrue(0<=y+b<y+d<=150 or 930<=y+b<y+d<1080,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
        for x,y,w,h in guide.TARGETS.values():
            self.assertTrue(33<=x-w<x+w<=1047)
            self.assertTrue(155<=y-h<y+h<=925)
            if y==560:
                self.assertGreaterEqual(h,46)

    def test_areas_and_front(self):
        counts=checks.coverage(0,False)
        self.assertEqual(sum(counts),1080**2)
        self.assertEqual(counts[5],72352)
        self.assertEqual(counts[10:12],(9184,12464))
        self.assertEqual(counts[14],58*72)
        hidden=checks.coverage(0,True)
        self.assertEqual(hidden[14],0)
        self.assertEqual(hidden[16],130*(873-379))
        self.assertEqual(hidden[5],61002)
        for j,r in enumerate(self.rows):
            _,issues=checks.assess(r,j,self.trace[j],self.report)
            self.assertFalse(issues,(r,issues))

    def test_display_counts_and_missing_crease(self):
        def ends(i,t=60):
            return self.trace[self.ids[i,t]]
        self.assertEqual(ends(17)['depth'],[150,230,380,700])
        self.assertEqual(ends(26)['normal'],[540])
        self.assertEqual(ends(29)['marks'],[145,155,225,235,375,385,535,545,695,705])
        self.assertEqual(ends(39)['marks'],[368,712])
        self.assertEqual(ends(41)['marks'],[368,380,700,712])
        self.assertEqual(ends(42,0)['marks'],[])
        self.assertEqual(ends(42,30)['marks'],[374,380,700,706])
        self.assertEqual(ends(50)['marks'],[368,380])
        self.assertEqual(ends(50)['copy'][-4],4920)
        self.assertEqual(ends(50)['samples'][-4],2000)
        self.assertEqual(ends(39)['copy'][-1],-1000)
        self.assertEqual(ends(41)['copy'][-1],1000)

    def test_reject_bad_measurements(self):
        for i,key,k in [(17,'depth',1),(25,'normal',0),(13,'samples',8),(29,'marks',4),
                        (39,'copy',7),(50,'surface',9),(40,'top',7),(43,'safe',5)]:
            j=self.ids[i,60]
            q=deepcopy(self.trace[j])
            if key=='safe':
                q[key][1]+=3
                q[key][k]-=3
            else:
                q[key][k]=-171
            self.assertTrue(checks.assess(self.rows[j],j,q,self.report)[1],key)
        for i,key,v in ((7,'crates',0),(41,'unsafeInk',4),(39,'foldColor',123),(14,'foldColor',0)):
            j=self.ids[i,60]
            self.assertTrue(checks.assess(self.rows[j],j,dict(self.trace[j],**{key:v}),self.report)[1])

    def test_switch_evidence(self):
        hashes={f'{j:05}.png':str((q['marks'],q['crates'],q['foldColor'],q['pixels'])) for j,q in enumerate(self.trace)}
        flags=[]
        result=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertEqual(result['hiddenByPost'],[2000,4920])
        self.assertEqual(flags,[])
        hashes[f'{self.ids[40,30]:05}.png']=hashes[f'{self.ids[40,29]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([40,'No visual switch'],flags)


if __name__=='__main__':
    unittest.main()
