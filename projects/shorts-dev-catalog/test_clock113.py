import unittest
from copy import deepcopy
import clock113 as c


class BasinTiming(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan,cls.raw,cls.audit,cls.words=c.recordings()
        cls.job,cls.rows,_=c.build(cls.plan,cls.raw,cls.audit,cls.words)

    def test_natural_audio(self):
        n=0
        for q,item in zip(self.job['cues'],self.raw['items'],strict=True):
            self.assertEqual(n,q['start'])
            self.assertEqual(q['samples'],item['samples'])
            self.assertEqual(q['sha256'],item['sha256'])
            self.assertGreaterEqual(q['silence'],400*q['lead'])
            n+=q['count']
        self.assertEqual((n,self.job['finalClearFrames']),(5906,13))

    def test_real_sources(self):
        cuts=[q for q in self.job['cues'] if 'sourcePts'in q]
        self.assertEqual([q['window']for q in cuts],['dive']*3+['wake']*2+['turn']*2)
        pts=[p for q in cuts for p in q['sourcePts']]
        self.assertEqual(pts,sorted(set(pts)))
        self.assertEqual((len(pts),pts[117]),(569,4904704))
        self.assertTrue(all(not q['sourceAudio']for q in cuts))
        broken=deepcopy(self.plan)
        broken['gameShots']['G1']['cuts'][0]['pts'][169]+=1
        with self.assertRaises(ValueError):
            c.field(broken,'G1')

    def test_moving_holds_and_model_steps(self):
        for q in self.job['cues']:
            if 'views' not in q:
                continue
            a,b=c.score.CLOCK[q['id']]
            frames=q['clockFrames']
            self.assertEqual(frames,sorted(frames))
            self.assertEqual(set(frames),set(range(a,b+1)))
            for j,(_,slot,k)in enumerate(q['views']):
                self.assertEqual((slot,self.rows[k]['id'],self.rows[k]['frame']),(j,q['id'],frames[j]))
        self.assertEqual(len(self.rows),641)
        self.assertEqual(sum(len(x['panels'])for x in self.rows),898)

    def test_anchor_occurred_once(self):
        for i,(spoken,event)in c.LAND.items():
            q=self.job['cues'][i-1]
            edge,words=c.word_edges(self.words[i-1],q['samples'],0)
            change=q['changes']
            self.assertEqual(q['clockFrames'][change['frame']],event)
            self.assertEqual(change['text'],spoken)
            w=next(w for w in words if w[0]==change['word'])
            self.assertEqual(change['frame'],w[2])
            with self.assertRaises(ValueError):
                c.motion(i,q['count'],edge,words+[w])
        last=self.job['cues'][-1]
        self.assertEqual(set(last['clockFrames'][:68]),{45})
        self.assertIn(54,last['clockFrames'][68:])

    def test_pilot_reuse(self):
        prior=list(c.pond113.pilot())
        table={(r['id'],r['frame']):r for r in self.rows}
        self.assertEqual(len(prior),179)
        for p in prior:
            self.assertEqual(p,table[p['id'],p['frame']])

    def test_simultaneous_and_delayed_landing(self):
        at=lambda i:self.rows[self.job['cues'][i-1]['views'][-1][2]]
        self.assertEqual(at(36)['frame'],at(39)['frame'])
        self.assertEqual(at(36)['frame'],at(32)['frame'])
        self.assertAlmostEqual(at(36)['panels'][0]['centreMm'],2*at(32)['panels'][0]['centreMm'],places=8)
        self.assertLess(abs(at(39)['panels'][0]['centreMm']),.03)
        self.assertAlmostEqual(at(45)['panels'][0]['centreMm'],1.41,places=2)
        self.assertEqual(at(45)['frame'],54)
        self.assertTrue(at(47)['panels'][1]['sprayOn'])
        self.assertTrue(all(not p['sprayOn']for p in at(48)['panels']))
