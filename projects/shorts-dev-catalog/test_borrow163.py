import json
import unittest
import borrow163 as b


class TestCanal(unittest.TestCase):
    def test_same_signal_different_motion(self):
        ref=b.frame('turtle',60)
        own=b.frame('shared',60)
        bare=b.frame('button',60)
        self.assertEqual(ref['actor'],'turtle')
        self.assertFalse(ref['borrowed'])
        self.assertTrue(own['borrowed'])
        self.assertEqual(own['actor'],'bird')
        for f in (ref,own,bare):
            self.assertEqual(f['slot'],'ripple')
            self.assertTrue(f['wet'] and f['pressed'] and f['ripple'])
            self.assertEqual(f['actionLeft'],60)
        self.assertEqual(bare['motion'],'missing')
        for t in range(60,121):
            x=5*(t-60)
            self.assertEqual(b.frame('shared',t)['xCm'],x)
            self.assertEqual(b.frame('turtle',t)['xCm'],x)
            self.assertEqual(b.frame('button',t)['xCm'],0)

    def test_lifetime_is_independent(self):
        for t in range(241):
            f=b.frame('shared',t)
            self.assertEqual(f['borrowed'],30<=t<150)
            self.assertEqual(f['paddle'],f['borrowed'])
            self.assertEqual(f['modeLeft'],150-t if f['borrowed'] else 0)
            self.assertEqual(f['ripple'],60<=t<120)
            self.assertEqual(f['changed'],{30:'borrow',150:'restore'}.get(t,''))
            self.assertEqual(f['pressed'],t in (60,180))
        self.assertEqual(b.frame('shared',119)['xCm'],295)
        stopped=b.frame('shared',120)
        self.assertEqual((stopped['xCm'],stopped['actionLeft'],stopped['modeLeft']),(300,0,30))

    def test_environment_checked_on_every_step(self):
        self.assertEqual(b.frame('short',89)['xCm'],145)
        self.assertTrue(b.frame('short',89)['wet'])
        self.assertFalse(b.frame('short',90)['wet'])
        for t in range(90,120):
            for case,x in (('dry',0),('short',150)):
                f=b.frame(case,t)
                self.assertTrue(f['paddle'] and f['ripple'])
                self.assertEqual((f['motion'],f['stepCm'],f['xCm']),('dry',0,x))

    def test_late_ripple_is_cancelled(self):
        last=b.frame('late',149)
        self.assertEqual((last['modeLeft'],last['actionLeft'],last['xCm']),(1,31,145))
        f=b.frame('late',150)
        self.assertFalse(f['ripple'] or f['paddle'] or f['borrowed'])
        self.assertEqual((f['actionLeft'],f['cancelled'],f['xCm']),(0,30,150))
        self.assertEqual(b.frame('late',151)['cancelled'],0)
        self.assertEqual(b.frame('late',180)['motion'],'flap')

    def test_restore_the_borrower_not_the_donor(self):
        for t in range(150):
            a,c=b.frame('shared',t),b.frame('wrong',t)
            self.assertEqual(dict(a,case='wrong'),c)
        for name in ('bird','button','shared','dry','short','late'):
            self.assertEqual(b.frame(name,150)['slot'],'flap')
            f=b.frame(name,180)
            self.assertEqual(f['motion'],'flap')
            self.assertEqual(b.frame(name,210)['yCm'],100)
            self.assertEqual(b.frame(name,240)['xCm']-f['xCm'],120)
        for name in ('turtle','wrong'):
            self.assertEqual(b.frame(name,150)['slot'],'crawl')
            self.assertEqual(b.frame(name,210)['yCm'],0)
            self.assertEqual(b.frame(name,240)['xCm']-b.frame(name,180)['xCm'],60)
        self.assertEqual(b.frame('wrong',210)['actor'],'bird')

    def test_motion_integrates_and_report_recounts(self):
        report=b.report()
        self.assertEqual(json.loads(json.dumps(report,allow_nan=False)),report)
        for case in b.CASES:
            rows=[b.frame(case,t) for t in range(b.END+1)]
            for a,c in zip(rows,rows[1:]):
                self.assertEqual(a['xCm']+a['stepCm'],c['xCm'])
            self.assertEqual((rows[-1]['motion'],rows[-1]['stepCm'],rows[-1]['yCm']),('idle',0,0))
            item=report['trials'][case]
            self.assertEqual(item['xAtStopCm'],rows[150]['xCm'])
            self.assertEqual(item['paddleTicks'],sum(r['motion']=='paddle' for r in rows))
            self.assertEqual(item['rippleTicks'],sum(r['ripple'] for r in rows))

    def test_inputs_and_isolation(self):
        f=b.frame('shared',60)
        f['paddle']=False
        self.assertTrue(b.frame('shared',60)['paddle'])
        for case,tick in [('wrong',True),('button',-1),('shared',241),('frog',0),('dry',60.0)]:
            self.assertRaises(ValueError,b.frame,case,tick)


if __name__=='__main__':
    unittest.main()
