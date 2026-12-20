"""Lightweight ticket arithmetic, path and synthetic readback tests. No rendered media."""
from copy import deepcopy
from itertools import combinations
import json
import math
import unittest
from unittest.mock import patch

import guide121 as guide
import pilot121 as pilot
import score121 as score


def synthetic(s,serial=0):
    total=min(30000,s['used']) if s['corrected'] else s['used']
    heights=[0]*10000
    for k in range(total):
        heights[k%10000]+=1
    groups=[sum(heights[k:k+2000]) for k in range(0,10000,2000)]
    counted=dict(used=s['used'],accepted=total,rejected=s['used']-total,groups=groups,
                 layers=[sum(x>=k for x in heights) for k in range(1,5)],
                 boundary=[heights[k] for k in (0,1999,2000,2767,2768,7999,8000,9999)],
                 field=pilot.digest(bytes(heights)))
    areas=[0]*96
    areas[1]=1500
    r=dict(id=s['id'],view=s['view'],tick=s['tick'],serial=serial,areas=areas,
           states=[0]*8,sockets=[0.]*18,positions=[0.]*16,centres=[0.]*16,seated=[0]*3,
           dealt=counted,observed=deepcopy(counted),bands=[0]*5,edge=[0]*2,
           strata=[0]*20,destinations=[0]*3,routes=[0.]*6)
    if s['small']:
        compact=s['view']==17
        for n in range(6 if compact else 9):
            r['sockets'][2*n:2*n+2]=score.seat(s,n)
        areas[2:5]=[4200]*3
        for n in range(8):
            state,xy=score.marble(s,n)
            r['states'][n]=state
            r['positions'][2*n:2*n+2]=xy
            if state==score.SEATED:
                r['seated'][n%3]+=1
            if state not in (score.INSIDE,score.HIDDEN):
                areas[20+n]=4500 if compact else 6300
                r['centres'][2*n:2*n+2]=xy
    if s['large']:
        r['bands']=[2000]*5
        if s['view']==8:
            lit=100 if s['id']==34 else 0
            r['bands']=[10000-lit,lit,0,0,0]
        r['destinations']=[k%10000 if not s['corrected'] or k<30000 else -1 for k in score.TICKETS]
        if s['view']==12:
            r['edge']=heights[2767:2769]
        if s['id'] in (60,61):
            areas[30:33]=[2260]*3
            r['routes']=[v for k in score.TICKETS for v in score.number_path(k,s['branch'])]
        for j in range(5):
            for k in range(4):
                r['strata'][j*4+k]=sum(h>k for h in heights[2000*j:2000*(j+1)])
    areas[0]=1080**2-sum(areas)
    return r


class MarblePilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=list(score.pilot())

    def test_preflight_is_read_only(self):
        with patch.object(pilot.subprocess,'Popen',side_effect=AssertionError), \
             patch.object(pilot,'write_once',side_effect=AssertionError), \
             patch.object(pilot,'reserve',side_effect=AssertionError):
            key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,r'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],249)
        self.assertEqual(len(cfg['unity']),4)
        self.assertEqual(len(cfg['assets']),4)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual([json.loads(line) for line in data.splitlines()],self.rows)
        self.assertEqual(len(settings.splitlines()),2)
        self.assertTrue(settings.splitlines()[0].endswith(b'Barrel_01a.fbx'))

    def test_scope(self):
        tags=[(s['id'],s['tick']) for s in self.rows]
        self.assertTrue(set(score.KEYS)<=set(tags))
        self.assertEqual(len(score.KEYS),36)
        self.assertEqual(tags,sorted(set(tags)))
        self.assertEqual({s['id'] for s in self.rows},set(range(4,26))|set(range(28,68)))
        self.assertEqual({s['view'] for s in self.rows},set(range(1,18)))
        for args in ((1,0),(26,0),(28,True),(15,-1),(28,61),(28,1,0)):
            self.assertRaises(ValueError,score.pose,*args)

    def test_rack_paths_and_separation(self):
        self.assertEqual(len(set(score.GLASS)),8)
        self.assertFalse(set(score.GLASS)&set(score.PRIZES))
        for cue in (9,14,15,16,20,57,67):
            for t in range(61):
                s=score.pose(cue,t)
                seen=[]
                for n in range(8):
                    state,xy=score.marble(s,n)
                    if state not in (score.HIDDEN,score.INSIDE):
                        self.assertTrue(46<xy[0]<1034 and 141<=xy[1]<835)
                        seen.append(xy)
                for a,b in combinations(seen,2):
                    self.assertGreaterEqual(math.dist(a,b),99.99)
        for i,seated in ((14,[1,1,1]),(15,[2,1,1]),(16,[2,2,2]),(21,[3,3,2]),(58,[2,2,2])):
            self.assertEqual(score.small_counts(score.pose(i,60)),seated)
        for n,mid in ((6,15),(7,45)):
            self.assertEqual(score.marble(score.pose(57,mid),n),(score.RETURNING,score.EXIT))
            self.assertEqual(score.marble(score.pose(57,mid+15),n),(score.INSIDE,score.PORT))

    def test_arithmetic_and_edge(self):
        data=score.summary()
        before=score.tally(32768,False)
        after=score.tally(32768,True)
        self.assertEqual(before['layers'],[10000,10000,10000,2768])
        self.assertEqual(before['boundary'][3:5],[4,3])
        self.assertEqual(before['groups'],[8000,6768,6000,6000,6000])
        self.assertEqual(after['groups'],[6000]*5)
        self.assertEqual(after['rejected'],2768)
        self.assertEqual(after['field'],score.tally(30000,False)['field'])
        self.assertEqual(after['groups'],data['fixed']['grouped'])
        self.assertEqual(before['groups'],data['table']['grouped'])
        # These full map fingerprints were computed by the standalone C# enumerator.
        self.assertEqual(before['field'],'bfeebc018e10f50d4b63469d53a77b51d302dc1f415e3d5769e5de06a72ea347')
        self.assertEqual(after['field'],'70b9334cfc45695ab3356190024f966cc7900104f16ba672359fd0ed619dd6c7')
        self.assertEqual(score.tally(30001,True)['rejected'],1)
        self.assertEqual(synthetic(score.pose(61,29))['destinations'],[9999,0,2767])
        self.assertEqual(synthetic(score.pose(61,30))['destinations'],[9999,-1,-1])

    def test_native_contract_and_label_widths(self):
        for n,s in enumerate(self.rows):
            r=synthetic(s,n)
            pilot.check_trace(n,s,r)
            line1,line2=guide.explanation(s,r)
            for text in (line1,line2):
                self.assertLess(guide.font(35).getlength(text),1004)
            if s['id']==50:
                self.assertTrue('24.41%' in line1 and '+22.07%' in line2)
            if s['id']==53:
                self.assertTrue('18.31%' in line1 and '-8.45%' in line2)

    def test_reject_hidden_wrong_or_out_of_order(self):
        for i,key,k in ((21,'states',2),(21,'positions',2),(21,'seated',1),(23,'sockets',4),(57,'centres',2),
                        (34,'bands',1),(45,'edge',0),(48,'strata',7),(61,'routes',4),(61,'destinations',1)):
            s=score.pose(i,60)
            bad=synthetic(s)
            bad[key][k]+=1
            self.assertRaises(ValueError,pilot.check_trace,0,s,bad)
        s=score.pose(21,60)
        bad=synthetic(s)
        bad['areas'][0]+=bad['areas'][25]
        bad['areas'][25]=0
        self.assertRaises(ValueError,pilot.check_trace,0,s,bad)
        s=score.pose(64,60)
        bad=synthetic(s)
        bad['observed']['groups'][0]-=1
        self.assertRaises(ValueError,pilot.check_trace,0,s,bad)
        self.assertRaises(ValueError,pilot.check_trace,1,s,synthetic(s))

    def test_native_mesh_selection(self):
        src='mesh,lods,vertices,triangles,width,depth\nEA03_Prop_Container_Barrel_01a_LOD0,3,272,320,.874,.778'
        self.assertEqual(pilot.geometry(src)['vertices'],'272')
        self.assertRaises(ValueError,pilot.geometry,src.replace('LOD0','LOD2'))
        self.assertRaises(ValueError,pilot.geometry,src.replace('.874','nan'))


if __name__=='__main__':
    unittest.main()
