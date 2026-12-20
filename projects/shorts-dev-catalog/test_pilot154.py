"""CPU-only contract tests. Never produce pictures, captures or acceptance records."""
import json
import unittest
import re

import checks154 as checks
import guide154 as guide
import sight154 as model
import pilot154 as pilot
import score154 as score


def end(i):
    return score.expected(score.pose(i,60))


class VillagePilot(unittest.TestCase):
    def test_inputs_and_sampling(self):
        key,cfg,settings,rows=pilot.prepare()
        self.assertRegex(key,r'^[0-9a-f]{16}$')
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['count'],210)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(r) for r in rows.splitlines()],score.poses())
        script=pilot.read(pilot.plan)
        self.assertEqual(len(script['lines']),58)
        self.assertEqual(len(script['experiments']),18)
        self.assertEqual(script['title'].count('#'),5)
        self.assertTrue(all(not s['confirmed'] for s in script['gameCandidates'].values()))
        self.assertEqual({s['id'] for s in script['lines'] if s['shot'].startswith('G')},{1,2,57,58})

    def test_csharp_index_buffers(self):
        scene=(pilot.P/'Scene154.cs.txt').read_text('utf8')
        for key,name in (('House','middle'),('Wall','wall')):
            block=re.search(r'int\[\] '+key+r'=\{([^}]+)\}',scene)
            self.assertIsNotNone(block)
            self.assertEqual(list(map(int,block[1].split(','))),
                             [v for f in model.scene(4)[name]['triangles'] for v in f])
        shader=(pilot.P/'Lens154.shader.txt').read_text('utf8')
        self.assertIn('.5625*q.z-abs(q.y)',shader)
        self.assertIn('480*p.y-100*d',shader)

    def test_stages_and_clocks(self):
        self.assertEqual([end(i)['submitted'] for i in (9,11,26,35,44,50,52,53,54)],
                         [66,0,50,34,16,16,19,16,19])
        self.assertEqual(end(26)['counts'],[66,50,34,16])
        self.assertEqual(end(56)['counts'],[66,50,50,19])
        self.assertEqual(end(26)['masks'],[3,0,65535,65535,65535])
        self.assertEqual(end(35)['masks'],[3,0,65535,0,65535])
        self.assertEqual(end(52)['masks'][3],7)
        self.assertEqual(end(53)['masks'][3],0)
        self.assertEqual(end(52),end(54))
        rows=score.poses()
        lookup={(s['id'],s['tick']):s for s in rows}
        for i,(a,b) in score.TRANSITIONS.items():
            self.assertEqual([lookup[i,t]['stage'] for t in (29,30)],[a,b])
            self.assertEqual(score.frame(lookup[i,29]),score.frame(lookup[i,30]))
        for views,stops in (((6,7,8),(6,7,36,37,44,45,76,83,84,113,114,120)),
                            ((16,17),(0,30,59,60,61,62,90,119,120))):
            times=[row['clock'] for row in rows if row['view'] in views]
            self.assertEqual(times,sorted(times))
            self.assertTrue(set(stops)<=set(times))

    def test_changing_angle_and_touch(self):
        lookup={r['clock']:r for r in score.poses() if r['view'] in (6,7,8)}
        self.assertEqual([score.expected(lookup[c])['field'][4] for c in (6,7,36,37)],[0,1,1,2])
        self.assertEqual([score.expected(lookup[c])['masks'][4] for c in (6,7,37)],[0,65535,65535])
        self.assertEqual([score.expected(lookup[c])['field'][2] for c in (83,84,113,114)],[0,1,1,2])
        for t in range(61):
            r=score.expected(score.pose(51,t))
            self.assertAlmostEqual(r['height'],3.5-t/120)
            self.assertAlmostEqual(r['topY']-r['peakY'],.8*t)
            self.assertEqual(r['hidden'][3],int(t==0))
            self.assertEqual(r['submitted'],19 if t else 16)
        self.assertEqual([end(i)['through'] for i in (50,51)],[10,8])
        self.assertEqual(end(50)['peakY'],end(50)['topY'])
        self.assertAlmostEqual((end(51)['topY']-126)*375/1080,16+2/3)

    def test_sign_only_two_sided(self):
        self.assertEqual([score.expected(score.pose(42,t))['card'] for t in (29,30,31)],[1,0,0])
        a,b=[score.expected(score.pose(46,t)) for t in (29,30)]
        self.assertEqual((a['card'],b['card']),(0,1))
        self.assertEqual(a['masks'],b['masks'])
        self.assertEqual(b['masks'],end(44)['masks'])

    def test_layout_across_all_phases(self):
        seen=set()
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                state=score.expected(row)
                self.assertEqual(state['submitted'],state['counts'][row['stage']]
                                 if row['stage']<4 else state['counts'][3]-3)
                for lang in ('ko','en'):
                    group=lang,guide.words(row,lang)
                    if group in seen:
                        continue
                    seen.add(group)
                    labels=guide.layout(row,lang)
                    self.assertEqual(len(labels),3)
                    prev=0
                    for s,x,y,font,_ in labels:
                        a,b,c,d=font.getbbox(s)
                        self.assertGreaterEqual(font.size*375/1080,12.8)
                        self.assertTrue(28<=x+a<x+c<=1052)
                        self.assertTrue(prev<=y+b<y+d<=1080)
                        self.assertTrue(y+d<=150 or y+b>=930)
                        prev=y+d

    def test_orientation_and_missing_data(self):
        row=score.pose(52,60)
        class Probe:
            def __init__(self,flip):
                self.flip=flip
            def getpixel(self,point):
                return (86,216,236) if (point[1]<250)!=self.flip else (246,136,75)
        guide.orientation(Probe(False),row)
        with self.assertRaises(ValueError):
            guide.orientation(Probe(True),row)
        record=dict(frame=0,pose=row,state=end(52),orientation=1,parcels=1,cx=0,cz=0,span=1080,
                    elevation=90,seconds=2,cameraRGB='0'*64,withoutTip='1'*64,yellow=0,
                    pixels=[1080**2]+[0]*31,safe=[1024*780]+[0]*31,
                    **{k:[0]*32 for k in ('left','right','top','bottom')})
        _,issues=checks.assess(row,0,record,model.report())
        self.assertTrue({'Coverage','Exposed triangle area','Camera coverage','Wall projection'}
                        <={line[1] for line in issues})
        record['state']['masks'][3]=0
        with self.assertRaises(AssertionError):
            checks.assess(row,0,record,model.report())

    def test_equal_placeholders_fail_native_comparison(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):n for n,r in enumerate(rows)}
        trace=[dict(orientation=1,cameraRGB='',withoutTip='',pose=r,pixels=[0]*32,state=score.expected(r))
               for r in rows]
        flags=[]
        trace[ids[53,30]]['withoutTip']='unexpected'
        trace[ids[34,30]]['cameraRGB']='mismatch'
        checks.comparisons(ids,trace,{f'{n:05}.png':None for n in range(len(rows))},flags)
        self.assertIn([53,'Changed pixels outside the gable rectangle'],flags)
        self.assertIn([46,'Missing change in native demonstration'],flags)
        self.assertIn(['Missing camera change',53,29,53,30],flags)
        self.assertTrue(any(k[0]=='Changed camera after a valid filter' for k in flags))

    def test_bad_input(self):
        for a,b in ((1,0),(57,0),(6,-1),(14,61),(15,False),(5,.2)):
            with self.assertRaises(ValueError):
                score.pose(a,b)
        row=score.pose(52,60)
        for corrupt in (dict(clock=60),dict(stage=4),dict(lower=0),dict(angle=89)):
            with self.assertRaises(ValueError):
                score.expected(dict(row,**corrupt))


if __name__=='__main__':
    unittest.main()
