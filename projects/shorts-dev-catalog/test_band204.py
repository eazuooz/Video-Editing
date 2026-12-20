"""Evidence for pose matching, partial reuse and painter order. CPU grids only."""
import json
import unittest

import band204 as b


class Drummer(unittest.TestCase):
    def test_cadence_and_anchor(self):
        rows=[b.frame('matched',t) for t in range(96)]
        self.assertEqual([r['index'] for r in rows],sum(([i]*12 for i in range(4)),[])*2)
        self.assertEqual([r['tick'] for r in rows if r['strike']],[0,48])
        self.assertEqual([r['tick'] for r in rows if r['contact']],list(range(12))+list(range(48,60)))
        for r in rows:
            sprites,owners=b.compose(r['layers'])
            self.assertEqual(owners[30*b.SIZE+10],2)
            self.assertEqual(sum(r['visible'].values()),r['occupied'])
            self.assertIn(0,sprites)
            self.assertEqual(r['bareArm'],0)
            self.assertEqual(r['cuffError'],0)
            self.assertEqual([a['index'] for a in r['layers']],[r['index']]*4)
            l,t,u,v=b.DRUM
            self.assertFalse(any(sprites[y*b.SIZE+x] for x in range(l,u+1) for y in range(t,v+1)))

    def test_sleeve_stays_behind(self):
        self.assertEqual(b.frame('held',11)['bareArm'],0)
        a=b.frame('held',24)
        m=b.frame('matched',24)
        self.assertEqual([d['index'] for d in a['layers']],[0,2,0,0])
        self.assertEqual(a['hand'],m['hand'])
        self.assertEqual(a['armEnd'],[21,10])
        self.assertEqual(a['cuff'],[21,19])
        self.assertEqual(a['cuffError'],9)
        self.assertEqual(a['bareArm'],31)
        self.assertEqual(m['cuff'],m['armEnd'])
        self.assertEqual(m['visible']['front'],102)

    def test_order_only(self):
        for t in range(0,48,12):
            cases=[b.frame(k,t) for k in ('front_first','back_last','matched')]
            self.assertEqual([d['probes']['shin'] for d in cases],['body','back','body'])
            self.assertEqual([d['probes']['chest'] for d in cases],['body','front','front'])
            art=[]
            for f in cases:
                art.append({r['part']:b.sprite(r['part'],r['index'],r['option']) for r in f['layers']})
            self.assertEqual(art[0],art[1])
            self.assertEqual(art[1],art[2])
            self.assertEqual(cases[0]['visible']['front'],0)

    def test_switch_does_not_restart_the_motion(self):
        for case,parts,n in [('swap_hat',['hat'],52),('swap_coat',['back','front'],131)]:
            a,c=[b.frame(case,t) for t in (29,30)]
            self.assertEqual(a['index'],c['index'])
            self.assertEqual(c['index'],2)
            self.assertEqual([r['part'] for r,s in zip(a['layers'],c['layers']) if r!=s],parts)
            before,after=[b.compose(r['layers'])[0] for r in (a,c)]
            self.assertEqual(sum(x!=y for x,y in zip(before,after)),n)
            self.assertEqual(b.frame(case,36)['index'],3)
            wrapped=b.frame(case,30,4,9)
            for layer in wrapped['layers']:
                if layer['part'] in parts:
                    self.assertEqual(layer['option'],0)

    def test_counts_include_both_coat_planes(self):
        frames=set()
        layers=set()
        for i in range(4):
            for h in range(5):
                for c in range(10):
                    planes=b.layers_for('matched',i,h,c)
                    frames.add(b.compose(planes)[0])
                    for r in planes:
                        layers.add(b.sprite(r['part'],r['index'],r['option']))
        counts=b.report()['counts']
        self.assertEqual((len(frames),len(layers)),(200,104))
        self.assertEqual(counts['fullBody'],len(frames))
        self.assertEqual(counts['layerFrames'],len(layers))
        self.assertEqual((counts['addCoatFull'],counts['addCoatLayers']),(20,8))
        self.assertEqual((counts['addHatFull'],counts['addHatLayers']),(40,4))

    def test_stage_strip_roundtrip(self):
        for case in b.CASES:
            for tick in (0,12,24,30,36):
                f=b.frame(case,tick,3,7)
                packed=[[0]*1024 for _ in f['layers']]
                for d,x,y,n,c in b.runs(f['layers']):
                    self.assertTrue(0<=x<x+n<=32 and 0<=y<32 and 0<c<2**24)
                    i=y*32+x
                    self.assertFalse(any(packed[d][i:i+n]))
                    packed[d][i:i+n]=[c]*n
                for layer,plane in zip(f['layers'],packed):
                    self.assertEqual(tuple(plane),b.sprite(layer['part'],layer['index'],layer['option']))
                self.assertEqual(f,json.loads(json.dumps(f,allow_nan=False)))

    def test_isolation_and_validation(self):
        report=b.report()
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        self.assertEqual(report['raised']['bareArm'],[31,0])
        frame=b.frame('matched',24)
        frame['layers'][0]['index']=3
        frame['hand'][0]=-1
        self.assertEqual(b.frame('matched',24)['layers'][0]['index'],2)
        self.assertEqual(b.frame('matched',24)['hand'],[23,9])
        for args in [('bad',0),('body',-1),('body',96),('body',True),('body',0,5),('body',1,0,10)]:
            self.assertRaises(ValueError,b.frame,*args)
        for args in [('hat',4),('hat',1,-1),('body',1,1),('arm',0),('front',False,0)]:
            self.assertRaises(ValueError,b.sprite,*args)


if __name__=='__main__':
    unittest.main()
