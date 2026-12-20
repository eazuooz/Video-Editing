"""No editor, media, waveform evaluation, capture or staging. Sensor fixtures only."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import beat151
import checks151 as checks
import guide151 as guide
import pilot151
import score151 as score


def sensors(row,index=0):
    f=row['clock']
    states=score.expected(row)
    r=dict(frame=index,pose=row,state=states,orientation=1,seconds=f/60,cx=0,cz=0,
           sample=f*400,span=1080,elevation=90,parcels=2,pixels=[0]*32,tips=[],pads=[],lights=[])
    for key in ('left','top','right','bottom'):
        r[key]=[0]*32
    for j,s in enumerate(states):
        base=1+15*j
        x=286+508*j
        def mark(offset,left,top,width,height,n=None):
            k=base+offset
            r['left'][k]=left
            r['right'][k]=left+width-1
            r['top'][k]=top
            r['bottom'][k]=top+height-1
            r['pixels'][k]=width*height if n is None else n
        if s['hidden']:
            mark(2,x+82,192,120,130)
            r['lights'].append(0x93adbd)
        else:
            mark(s['lamp'],x+102,217,80,80,5000)
            r['lights'].append(0xfffae7 if s['lamp'] else 0x40576e)
        for h,t in enumerate((s['first']//400,s['second']//400)):
            at=x-142*(1-h)
            mark(3+h,at-56,263,112,67,6210)
            lift=min(abs(f-t),3)*12
            mark(5+h,at-18,191,36,72-lift,1090)
        mark(7,x-210,444,116,116,5000)
        end=537+9*s['travel']//100
        mark(8,x-66,end-38,132,38)
        mark(9,x-69,645,138,38)
        r['tips'].append(base+8 if end==645 else 0)
        r['pads'].append(base+9)
        if s['pressed']:
            mark(10,x-180,623,56,56,2390)
            mark(11,x-17+s['error']*15//400,838,34,36,742)
        mark(12,x-4,752,8,82)
        mark(13,x-182,472,337,184,3910)
    r['safe']=r['pixels'][:]
    r['safe'][0]=1024*780-sum(r['safe'])
    r['pixels'][0]=1080*1080-sum(r['pixels'])
    return r


class TestPilot(unittest.TestCase):
    def test_preflight(self):
        with patch.object(score,'tap_sample',side_effect=AssertionError('sound forbidden')):
            key,proof,_,data=pilot151.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(proof['count'],227)
        self.assertFalse(proof['audioRendered'] or proof['gameplayIncluded'])
        self.assertEqual([json.loads(l) for l in data.splitlines()],score.poses())
        self.assertEqual(len(proof['soundPlans']),3)

    def test_normal_speed_mix_points_without_synthesis(self):
        for v,want in [(3,[6000,18000,30000]),(11,[6000,18000,30000]),(16,[8400,20400,32400])]:
            with patch.object(score,'tap_sample',side_effect=AssertionError):
                a=score.mix_plan(v,193)
            self.assertEqual(a['length'],36400)
            self.assertEqual([e['kind'] for e in a['events']],['cue1','cue2','key'])
            self.assertEqual([e['sample']-193 for e in a['events']],want)
            self.assertLessEqual(want[2]+1920,a['length'])
        for v in (True,0,1,13,19):
            with self.assertRaises(ValueError):
                score.mix_plan(v)

    def test_time_windows(self):
        poses=score.poses()
        keys={(r['id'],r['tick']) for r in poses}
        self.assertEqual(len(keys),len(poses))
        self.assertTrue(set(score.KEYS)<=keys)
        self.assertEqual(len(score.CUES),54)
        for v,frames in [(3,(14,15,44,45,74,75,76,77,78)), (11,(71,72,74,75,80,81,84,85,86,87)),
                         (16,(15,21,45,51,74,75,80,81,82,86,87))]:
            self.assertTrue(set(frames)<={r['clock'] for r in poses if r['view']==v})
        for view in range(1,19):
            ticks=[score.pose(i,t)['clock'] for i in score.CUES if score.VIEWS[i]==view for t in range(61)]
            self.assertEqual(sorted(set(ticks)),list(range(ticks[0],ticks[-1]+1)))
            self.assertEqual(ticks,sorted(ticks))
        for i,t in [(1,0),(57,0),(3,-1),(True,60),(3,61),(4,1.)]:
            with self.assertRaises(ValueError):
                score.pose(i,t)
        with self.assertRaises(ValueError):
            score.expected(dict(score.pose(9,0),clock=1))

    def test_guides_for_every_phase(self):
        for i in score.CUES:
            for tick in range(61):
                row=score.pose(i,tick)
                for lang in ('ko','en'):
                    taken=[]
                    for text,x,y,face,color in guide.layout(row,lang):
                        a,b,c,d=face.getbbox(text)
                        a,b,c,d=a+x,b+y,c+x,d+y
                        self.assertTrue(52<=a<c<=1028 and (0<=b<d<=150 or 930<=b<d<1080))
                        self.assertGreaterEqual(face.size*375/1080,13)
                        for l,r,t,u in taken:
                            self.assertTrue(c<=l or a>=r or b>=u or d<=t)
                        taken.append((a,c,b,d))
        self.assertIn('80가지 이상',guide.titles(score.pose(52,30),'ko')[1])
        self.assertIn('At least 80',guide.titles(score.pose(52,30),'en')[1])

    def test_all_virtual_readbacks(self):
        rows=score.poses()
        records=[sensors(r,k) for k,r in enumerate(rows)]
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        # A diagnostic signature of drawable differences, with no mock motion from time alone.
        hashes={f'{k:05}.png':(r['lights'],r['tips'],r['bottom'],r['pixels']) for k,r in enumerate(records)}
        report=beat151.report()
        for j,r in enumerate(rows):
            _,faults=checks.assess(r,j,records[j],report)
            self.assertFalse(faults,(r,faults))
        flags=[]
        result=checks.comparisons(ids,records,hashes,flags)
        self.assertFalse(flags)
        self.assertEqual(result['errorSamples'][1],[3600,0])

    def test_sensor_faults(self):
        row=next(r for r in score.poses() if r['view']==11 and r['clock']==75)
        original=sensors(row)
        for field,k in [('lights',1),('right',27),('top',25),('bottom',24),('tips',1),('pads',0)]:
            broken=deepcopy(original)
            broken[field][k]+=1
            self.assertTrue(checks.assess(row,0,broken,beat151.report())[1],field)
        for k in (2,3,24):
            broken=deepcopy(original)
            if k==2:
                broken['pixels'][k]+=1
                broken['pixels'][0]-=1
            else:
                broken['safe'][k]-=1
                broken['safe'][0]+=1
            self.assertTrue(checks.assess(row,0,broken,beat151.report())[1])
        with self.assertRaises(AssertionError):
            checks.assess(row,0,dict(original,sample=30001),beat151.report())

    def test_no_posted_result_before_contact(self):
        row=next(r for r in score.poses() if r['view']==13 and r['clock']==72)
        self.assertEqual([s['pressed'] for s in checks.expected(row)],[1,0])
        self.assertIn('빠름',guide.lanes(row,'ko')[0][1])
        self.assertNotIn('늦음',guide.lanes(row,'ko')[1][1])
        self.assertEqual([s['error'] for s in score.expected(score.pose(50,60))],[0,2400])


if __name__=='__main__':
    unittest.main()
