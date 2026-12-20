import json
import unittest

import beat151 as b


class TestBeat(unittest.TestCase):
    def test_integer_grid(self):
        r=b.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
        self.assertEqual((r['rate'],r['fps'],r['bpm']),(24000,60,120))
        self.assertEqual([*r['cues'],r['target']],[6000,18000,30000])
        self.assertEqual([b.display(s) for s in (*b.CUES,b.TARGET)],[15,45,75])
        self.assertEqual(b.STEP*b.FPS,b.RATE)
        self.assertEqual(b.BEAT*b.BPM,60*b.RATE)
        self.assertEqual([b.display(s) for s in (29999,30000,30001)],[75,75,76])

    def test_visible_and_hidden(self):
        for name,expected in [('watch',75),('count',75),('covered_watch',81),('covered_count',81)]:
            seq=[b.frame(name,t) for t in range(b.FRAMES)]
            self.assertEqual([f['tick'] for f in seq if f['visible']],list(range(expected,87)))
            self.assertEqual(next(f['tick'] for f in seq if f['seen']),expected)
            self.assertEqual([f['tick'] for f in seq if f['lamp']],list(range(75,87)))
            masked=[f['tick'] for f in seq if f['hidden']]
            self.assertEqual(masked,list(range(72,81)) if name.startswith('covered') else [])
        self.assertTrue(b.frame('covered_count',75)['contact'])
        self.assertFalse(b.frame('covered_count',75)['visible'])

    def test_same_key_travel(self):
        for name in b.CASES:
            data=b.plan(name)
            k=data['pressFrame']
            self.assertEqual(data['press']-data['start'],b.STROKE)
            self.assertEqual([b.frame(name,t)['travel'] for t in range(k-3,k+7)],
                             [0,400,800,1200,1000,800,600,400,200,0])
            self.assertIsNone(b.frame(name,k-1)['errorSamples'])
            self.assertEqual(b.frame(name,k)['errorSamples'],data['errorSamples'])
            self.assertTrue(b.frame(name,k+1)['pressed'])
            self.assertEqual([t for t in range(b.FRAMES) if b.frame(name,t)['contact']],[k])

    def test_signed_errors(self):
        for name,ms in dict(watch=50,count=0,covered_watch=150,covered_count=0,
                            early=-50,late=50,lag=100).items():
            d=b.plan(name)
            self.assertEqual((d['errorSamples'],d['errorMs']),(ms*24,ms))
            self.assertEqual(d['order'],'early' if ms<0 else 'late' if ms else 'on')
            self.assertEqual(d['pressFrame'],75+ms*60//1000)
        self.assertEqual(b.plan('watch')['start'],b.plan('count')['press'])
        self.assertEqual(b.plan('covered_watch')['start'],81*b.STEP)

    def test_audible_schedule(self):
        for name in b.CASES:
            r=b.plan(name)
            events=b.events(name)
            self.assertEqual([e['kind'] for e in events],['cue1','cue2','key'])
            self.assertEqual([e['sample'] for e in events],[*r['heard'],r['press']])
            self.assertEqual(r['heard'][1]-r['heard'][0],12000)
            for number,sample in enumerate(r['heard']):
                k=b.display(sample)
                self.assertEqual(b.frame(name,k-1)['heard'],number)
                self.assertEqual(b.frame(name,k)['heard'],number+1)
        self.assertEqual(b.plan('lag')['heard'],[8400,20400])
        self.assertEqual(b.trial('watch',True,2400)['press'],b.plan('covered_watch')['press'])
        subframe=b.trial('count',True,1)
        self.assertEqual((subframe['press'],subframe['errorSamples'],subframe['pressFrame']),(30001,1,76))

    def test_invalid_or_impossible(self):
        for args in [('unknown',),('count',1),('count',False,-1),('count',False,1.2),
                     ('watch',True,0,-1),('count',False,0,-10801),('count',False,24000)]:
            with self.assertRaises(ValueError):
                b.trial(*args)
        for t in (-1,120,.5,True):
            with self.assertRaises(ValueError):
                b.frame('watch',t)
        with self.assertRaises(ValueError):
            b.frame('other',0)


if __name__=='__main__':
    unittest.main()
