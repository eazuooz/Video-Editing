"""Only CPU contracts. No staging, mock approvals or capture."""
import json
import unittest
from math import pi

import checks162 as checks
import guide162 as guide
import pilot162 as pilot
import return162 as model
import score162 as score


def state(i,t=60):
    return score.expected(score.pose(i,t))['lanes']


class RecallPilot(unittest.TestCase):
    def test_readonly_inputs_and_game_boundary(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],397)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(s) for s in data.splitlines()],score.poses())
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertTrue(all(s['engine']=='Unity' and 'Unreal' in s['why'] for s in spec['experiments']))
        self.assertTrue(all(not s['confirmed'] for s in spec['gameCandidates'].values()))
        self.assertEqual(spec['title'].split(' #')[0],pilot.read(pilot.P/spec['candidateFile'])['title'])
        self.assertTrue(spec['title'].endswith('#갓오브워'))

    def test_time_threshold_not_fixed(self):
        for i,ends in ((8,[15,75,135]),(14,[135,150]),(17,[30,90,150]),(20,[150,90]),
                       (23,[90,90]),(26,[90,90,90]),(29,[90,30]),(32,[30,90,90])):
            self.assertEqual([s['catchTick'] for s in state(i)],ends)
        self.assertEqual([s['z'] for s in state(11)],[7,8])
        self.assertEqual([s['z'] for s in state(20)],[4,0])
        self.assertEqual([s['boosted'] for s in state(32)],[False,False,True])
        self.assertEqual([s['caught'] for s in state(28)],[False,True])
        self.assertEqual(state(11),state(12,0))
        for i in (21,22,23):
            for t in range(61):
                upper,lower=state(i,t)
                self.assertEqual(upper['z'],lower['z'])
                self.assertEqual(upper['vz'],lower['vz'])

    def test_depth_and_separation(self):
        self.assertEqual(state(41),state(42,0))
        for v in (16,17):
            clocks={r['clock']:score.expected(r)['lanes'][0] for r in score.poses() if r['view']==v}
            self.assertEqual(sorted(clocks),list(range(91)))
            clear=[k for k,r in clocks.items() if r['separated']]
            self.assertEqual(clear,[] if v==16 else list(range(22,78)))
            self.assertEqual(clocks[90]['examined'],90)
            self.assertEqual(clocks[90]['separateCount'],len(clear))
            self.assertEqual([k for k,r in clocks.items() if r['justCaught']],[90])
            for k,f in clocks.items():
                baseline=model.frame('boost',9,k)
                self.assertEqual(f['z'],baseline['z'])
                self.assertEqual(f['vz'],baseline['vz'])
                if f['separated']:
                    self.assertGreater(f['handX']-312,2+.20*score.SCALE)
                else:
                    self.assertLess(f['handX']-312,.20*score.SCALE-2)
        self.assertEqual(checks.unoccluded(0),0)
        self.assertGreater(checks.unoccluded(.11),0)
        self.assertLess(checks.unoccluded(.11),checks.unoccluded(.2))
        self.assertAlmostEqual(checks.unoccluded(.21),pi*(.08*score.SCALE)**2)

    def test_phone_labels_and_bounds(self):
        seen=set()
        for i,v in score.VIEWS.items():
            for t in range(61):
                r=score.pose(i,t)
                data=score.expected(r)['lanes']
                for j,f in enumerate(data):
                    self.assertTrue(160<=f['sideX']<=952)
                    self.assertTrue(310<=f['sideY']<=810)
                    self.assertTrue(312<=f['handX']<=786)
                    self.assertEqual(f['handY'],735)
                for lang in ('ko','en'):
                    key=(lang,guide.words(r,lang),tuple(guide.rows(r,lang)))
                    if key in seen:
                        continue
                    seen.add(key)
                    boxes=[]
                    for word,x,y,font,_ in guide.layout(r,lang):
                        a,b,c,d=font.getbbox(word)
                        left,top,right,bottom=x+a,y+b,x+c,y+d
                        self.assertTrue(28<=left<right<=1052 and 0<=top<bottom<=1080)
                        self.assertGreaterEqual(font.size*375/1080,12.8)
                        if len(boxes)<3:
                            self.assertTrue(bottom<150 or top>930)
                        elif len(data)>1:
                            index=len(boxes)-3
                            self.assertLess(bottom,score.Y[len(data)][index]-70)
                        elif len(boxes)==3:
                            self.assertTrue(180<top<bottom<252)
                        else:
                            self.assertTrue(518<top<bottom<630)
                        for l,u,h,w in boxes:
                            self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                        boxes.append((left,top,right,bottom))
        self.assertGreater(2*42*375/1080,28)
        self.assertGreater(2*.08*score.SCALE*375/1080,35)

    def test_wrong_camera_and_readings(self):
        row=score.pose(52,30)
        rec=dict(pose=row,frame=0,parcels=1,orientation=1,cx=0,cz=0,elevation=90,span=1080,
                 seconds=row['clock']/60,state=score.expected(row),pixels=[1080**2]+[0]*39,
                 safe=[1024*780]+[0]*39,**{k:[0]*40 for k in ('paint','left','right','top','bottom')})
        rec['state']['lanes'][0]['handY']=735.
        _,flags=checks.assess(row,0,rec,model.report())
        self.assertTrue({'Mask coverage','Disc occlusion','Clear gap','Projected centre'}<={k[1] for k in flags})
        rec['state']['lanes'][0]['x']=0
        with self.assertRaises(AssertionError):
            checks.assess(row,0,rec,model.report())
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),row)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),row)

    def test_missing_samples_or_marker(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):j for j,r in enumerate(rows)}
        hashes={f'{j:05}.png':'same' for j in range(len(rows))}
        logs=[dict(state=score.expected(r),orientation=1,pixels=[0]*40) for r in rows]
        flags=[]
        checks.comparisons(ids,logs,hashes,flags)
        self.assertIn([41,42,'Missing depth control marker'],flags)
        self.assertIn([17,'Wrong disjoint frames',[]],flags)
        with self.assertRaises(AssertionError):
            checks.comparisons({k:j for k,j in ids.items() if k!=(52,30)},logs,hashes,[])

    def test_no_external_or_modified_pose(self):
        for i,t in ((1,0),(57,0),(6,False),(5,5.5),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        for change in (dict(clock=0),dict(view=15),dict(modes=[0]),dict(metres=[8])):
            with self.assertRaises(ValueError):
                score.expected(dict(score.pose(53,60),**change))


if __name__=='__main__':
    unittest.main()
